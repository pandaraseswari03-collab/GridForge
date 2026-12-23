"""First-class Control/Ladder engineering workspace.

Author: Subhendu Mishra

The workspace owns UI selection/tool state only. Persistent Control state is
projected from the Application read model and mutated only by Application
commands.
"""

from __future__ import annotations

import math
from typing import Any
from uuid import uuid4

from ui.core.qt import (
    QDoubleValidator, QGraphicsView, QHBoxLayout, QLabel, QLineEdit,
    QPlainTextEdit, QListWidget, QPushButton, QTimer, QVBoxLayout, QWidget, Qt,
)
from core.application.errors import ApplicationError
from core.application.commands.control_commands import (
    AddLadderRung,
    InsertLadderRung,
    DisconnectControlSignals,
    MoveLadderRung,
    RemoveControlComponent,
    RemoveLadderRung,
    SetLadderRungEnabled,
)
from ui.canvas.control_canvas import ControlCanvas
from ui.canvas.navigation_controller import NavigationController
from .control_tool_palette import ControlToolDescriptor, ControlToolRegistry
from .control_inspector import ControlInspector
from .control_status_bar import ControlStatusBar
from .ladder.ladder_interaction import LadderInteraction
from ui.events.control_update_coordinator import ControlUpdateCoordinator
from ui.core.selection_manager import SelectionManager
from .control_toolbar import ControlToolbar
from .control_explorer import ControlExplorer


class _LadderView(QGraphicsView):
    def __init__(self, *, interaction: LadderInteraction, scene: ControlCanvas, parent: QWidget | None = None) -> None:
        super().__init__(scene, parent)
        self.setObjectName("ControlLadderView")
        self._interaction = interaction
        self._navigation = NavigationController(self)
        self.setMouseTracking(True)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def showEvent(self, event) -> None:
        super().showEvent(event)
        scene = self.scene()
        if scene is not None and scene.items():
            self._navigation.fit_content()

    def wheelEvent(self, event) -> None:
        if self._navigation.handle_wheel(event):
            return
        super().wheelEvent(event)

    def zoom_in(self) -> None:
        self._navigation.zoom_in()

    def zoom_out(self) -> None:
        self._navigation.zoom_out()

    def fit_content(self) -> None:
        self._navigation.fit_content()

    def dispose(self) -> None:
        self._navigation.dispose()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MiddleButton:
            self._navigation.start_pan(event.position())
            event.accept()
            return
        if event.button() == Qt.LeftButton:
            point = self.mapToScene(event.position().toPoint())
            if self._interaction.active_tool is not None:
                self._interaction.place(point.x(), point.y())
            else:
                self._interaction.select_at(point.x(), point.y())
                self._interaction.begin_rung_reorder(point.x(), point.y())
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self._navigation.is_panning:
            self._navigation.update_pan(event.position())
            event.accept()
            return
        point = self.mapToScene(event.position().toPoint())
        if self._interaction.rung_reorder_active and event.buttons() & Qt.LeftButton:
            self._interaction.preview_rung_reorder(point.y())
            event.accept()
            return
        self._interaction.preview(point.x(), point.y())
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MiddleButton and self._navigation.is_panning:
            self._navigation.end_pan()
            event.accept()
            return
        if event.button() == Qt.LeftButton and self._interaction.rung_reorder_active:
            self._interaction.commit_rung_reorder()
            event.accept()
            return
        super().mouseReleaseEvent(event)


class ControlWorkspace(QWidget):
    """Engineer-facing Control workspace assembled from one Application boundary."""

    workspace_id = "control"

    def __init__(self, *, application: Any, controller: Any = None, selection_manager: SelectionManager | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        if application is None:
            raise ValueError("application is required.")
        self._disposed = False
        self._dispose_pending_steps: list[tuple[str, Any]] | None = None
        self._application = application
        self._controller = controller
        self._diagnostic_navigation_router: Any | None = None
        self._diagnostic_sink: Any | None = None
        if selection_manager is None:
            raise ValueError("ControlWorkspace requires the canonical SelectionManager.")
        self._selection_manager = selection_manager
        self._canvas = ControlCanvas()
        self._explorer = ControlExplorer(parent=self)
        self._explorer.selection_requested.connect(self._on_explorer_selection_requested)
        self._inspector = ControlInspector(application=application)
        self._status = ControlStatusBar()
        self._cycle_time_input = QLineEdit(self)
        self._cycle_time_input.setObjectName("ControlCycleTimeStep")
        self._cycle_time_input.setText("0.01")
        self._cycle_time_input.setMaximumWidth(120)
        self._cycle_time_input.setAccessibleName("Control cycle time step")
        self._cycle_time_input.setAccessibleDescription("Control execution cycle integration step in seconds; minimum one nanosecond.")
        self._cycle_time_input.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._cycle_time_input.setValidator(
            QDoubleValidator(0.000000001, 1e12, 9, self._cycle_time_input)
        )
        self._cycle_period_input = QLineEdit(self)
        self._cycle_period_input.setObjectName("ControlCyclePeriod")
        self._cycle_period_input.setText("0.1")
        self._cycle_period_input.setMaximumWidth(100)
        self._cycle_period_input.setAccessibleName("Control scheduler period")
        self._cycle_period_input.setAccessibleDescription("Requested interval between scheduled Control execution cycles in seconds.")
        self._cycle_period_input.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._cycle_period_input.setValidator(
            QDoubleValidator(0.02, 86400.0, 3, self._cycle_period_input)
        )
        self._manual_cycle_future: Any | None = None
        self._manual_cycle_activation: tuple[str, int] | None = None
        self._scheduler_activation: tuple[str, int] | None = None
        self._scheduler_session_pending = False
        self._scheduler_timer = QTimer(self)
        self._scheduler_timer.setObjectName("ControlSchedulerWakeup")
        self._scheduler_timer.setInterval(20)
        self._scheduler_timer.timeout.connect(self._poll_scheduler)
        self._last_cycle_result: Any | None = None
        self._execution_report = QPlainTextEdit(self)
        self._execution_report.setObjectName("ControlExecutionReport")
        self._execution_report.setReadOnly(True)
        self._execution_report.setAccessibleName("Control execution report")
        self._execution_report.setAccessibleDescription("Read-only result and engineering feedback from the latest Control execution cycle.")
        self._execution_report.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._execution_report.setPlaceholderText(
            "Control execution results and diagnostics will appear here."
        )
        self._execution_report.setMaximumHeight(190)
        self._diagnostic_list = QListWidget(self)
        self._diagnostic_list.setObjectName("ControlDiagnosticNavigationList")
        self._diagnostic_list.setMaximumHeight(110)
        self._diagnostic_list.setToolTip(
            "Select a structured execution diagnostic to locate its exact Control component."
        )
        self._diagnostic_list.setAccessibleName("Control execution diagnostics")
        self._diagnostic_list.setAccessibleDescription(
            "Execution, interlock and signal diagnostics. Activate a navigable row "
            "to select its exact Control component and focus the matching Inspector mapping."
        )
        self._diagnostic_list.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._diagnostic_records: tuple[Any, ...] = ()
        self._locate_diagnostic_button = QPushButton("Locate selected diagnostic", self)
        self._locate_diagnostic_button.setObjectName("LocateControlDiagnostic")
        self._locate_diagnostic_button.setAccessibleName("Locate selected Control diagnostic")
        self._locate_diagnostic_button.setAccessibleDescription("Resolve the selected structured diagnostic against the current Control cycle and select its exact component.")
        self._locate_diagnostic_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._locate_diagnostic_button.setEnabled(False)
        self._locate_diagnostic_button.clicked.connect(self._locate_selected_diagnostic)
        self._diagnostic_list.currentItemChanged.connect(
            lambda *_: self._update_diagnostic_navigation_state()
        )
        self._diagnostic_list.itemActivated.connect(
            lambda *_: self._locate_selected_diagnostic()
        )
        self._interaction = LadderInteraction(
            application=application,
            canvas=self._canvas,
            on_rung_selected=self._on_rung_selected,
            on_component_selected=self._on_component_selected,
            on_connection_selected=self._on_connection_selected,
            on_status=self._status.set_status,
            selection_manager=selection_manager,
        )
        self._tool_registry = ControlToolRegistry.create_default(application=application)
        self._view = _LadderView(interaction=self._interaction, scene=self._canvas)
        self._toolbar = ControlToolbar(
            application=application,
            on_add_rung=self._add_rung,
            on_insert_rung=self._insert_rung_before_selected,
            on_remove_rung=self._remove_rung,
            on_toggle_rung=self._toggle_rung,
            on_move_rung_up=self._move_rung_up,
            on_move_rung_down=self._move_rung_down,
            on_remove_component=self._remove_component,
            on_remove_connection=self._remove_connection,
            on_cancel_tool=self._cancel_tool,
            on_execute_cycle=self._execute_cycle,
            on_undo_project=self._undo_project,
            on_redo_project=self._redo_project,
            parent=self,
        )
        self._editor_surface = QWidget(self)
        surface_layout = QVBoxLayout(self._editor_surface)
        surface_layout.setContentsMargins(0, 0, 0, 0)
        surface_layout.setSpacing(0)
        cycle_time_layout = QHBoxLayout()
        cycle_time_layout.setContentsMargins(6, 3, 6, 3)
        cycle_time_layout.addWidget(QLabel("Cycle step (s)", self._editor_surface))
        cycle_time_layout.addWidget(self._cycle_time_input)
        cycle_time_layout.addWidget(QLabel("Period (s)", self._editor_surface))
        cycle_time_layout.addWidget(self._cycle_period_input)
        self._scheduler_start_button = QPushButton("Start", self._editor_surface)
        self._scheduler_pause_button = QPushButton("Pause", self._editor_surface)
        self._scheduler_resume_button = QPushButton("Resume", self._editor_surface)
        self._scheduler_stop_button = QPushButton("Stop", self._editor_surface)
        for button, name, description in (
            (self._scheduler_start_button, "Start Control scheduler", "Start scheduled Control execution for the active project."),
            (self._scheduler_pause_button, "Pause Control scheduler", "Pause scheduled Control execution without discarding the current runtime state."),
            (self._scheduler_resume_button, "Resume Control scheduler", "Resume scheduled Control execution from its paused state."),
            (self._scheduler_stop_button, "Stop Control scheduler", "Stop scheduled Control execution for the active project."),
        ):
            button.setAccessibleName(name)
            button.setAccessibleDescription(description)
            button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._feedback_button = QPushButton("Evaluate Readback", self._editor_surface)
        self._feedback_button.setObjectName("ControlEvaluateReadback")
        self._feedback_button.setAccessibleName("Evaluate Control physical readback")
        self._feedback_button.setAccessibleDescription("Evaluate the latest Control cycle against available physical readback and feedback evidence.")
        self._feedback_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._feedback_button.setEnabled(False)
        self._feedback_button.clicked.connect(self._evaluate_cycle_feedback)
        self._scheduler_start_button.clicked.connect(self._start_scheduler)
        self._scheduler_pause_button.clicked.connect(self._pause_scheduler)
        self._scheduler_resume_button.clicked.connect(self._resume_scheduler)
        self._scheduler_stop_button.clicked.connect(self._stop_scheduler)
        cycle_time_layout.addWidget(self._scheduler_start_button)
        cycle_time_layout.addWidget(self._scheduler_pause_button)
        cycle_time_layout.addWidget(self._scheduler_resume_button)
        cycle_time_layout.addWidget(self._scheduler_stop_button)
        cycle_time_layout.addWidget(self._feedback_button)
        cycle_time_layout.addStretch(1)
        self._refresh_scheduler_controls("stopped")
        surface_layout.addLayout(cycle_time_layout)
        navigation_layout = QHBoxLayout()
        navigation_layout.setContentsMargins(6, 2, 6, 2)
        navigation_layout.addWidget(QLabel("Canvas navigation", self._editor_surface))
        zoom_in_button = QPushButton("Zoom In", self._editor_surface)
        zoom_in_button.setAccessibleName("Zoom in Control diagram")
        zoom_in_button.setAccessibleDescription("Increase the Control ladder canvas zoom level.")
        zoom_in_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        zoom_out_button = QPushButton("Zoom Out", self._editor_surface)
        zoom_out_button.setAccessibleName("Zoom out Control diagram")
        zoom_out_button.setAccessibleDescription("Decrease the Control ladder canvas zoom level.")
        zoom_out_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        fit_button = QPushButton("Fit", self._editor_surface)
        fit_button.setAccessibleName("Fit Control diagram to view")
        fit_button.setAccessibleDescription("Fit the complete Control ladder diagram within the visible canvas.")
        fit_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        zoom_in_button.clicked.connect(self._view.zoom_in)
        zoom_out_button.clicked.connect(self._view.zoom_out)
        fit_button.clicked.connect(self._view.fit_content)
        navigation_layout.addWidget(zoom_in_button)
        navigation_layout.addWidget(zoom_out_button)
        navigation_layout.addWidget(fit_button)
        navigation_layout.addStretch(1)
        surface_layout.addLayout(navigation_layout)
        surface_layout.addWidget(self._toolbar, 0)
        surface_layout.addWidget(self._view, 1)
        surface_layout.addWidget(self._execution_report, 0)
        surface_layout.addWidget(QLabel("Structured execution diagnostics", self._editor_surface), 0)
        surface_layout.addWidget(self._diagnostic_list, 0)
        surface_layout.addWidget(self._locate_diagnostic_button, 0)
        # ControlCanvas is the canonical QGraphicsScene; keyboard focus belongs to its view.
        self._view.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._explorer.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._inspector.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._coordinator = ControlUpdateCoordinator(
            application=application,
            canvas=self._canvas,
            canvas_refresh=self._presentation_refresh,
            history_refresh=self._refresh_history_actions,
            state_refresh=self._refresh_project_state,
            project_reset=self._reset_project_presentation,
            runtime_reset=self._reset_execution_presentation,
            execution_state_refresh=self._refresh_execution_lifecycle,
        )
        self._inspector.setMinimumWidth(280)
        self._inspector.setMaximumWidth(420)
        self._view.setMinimumWidth(500)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._editor_surface, 1)
        focus_sequence = (
            self._cycle_time_input,
            self._cycle_period_input,
            self._scheduler_start_button,
            self._scheduler_pause_button,
            self._scheduler_resume_button,
            self._scheduler_stop_button,
            self._feedback_button,
            zoom_in_button,
            zoom_out_button,
            fit_button,
            self._toolbar,
            self._view,
            self._execution_report,
            self._diagnostic_list,
            self._locate_diagnostic_button,
            self._explorer,
            self._inspector,
        )
        for previous, current in zip(focus_sequence, focus_sequence[1:]):
            QWidget.setTabOrder(previous, current)
        # ControlEditor owns the visible ToolShelf; this workspace retains only
        # registry metadata and activation, not a second tool-presentation widget.

        self.refresh()
        self._selection_manager.selection_state_changed.connect(self._on_canonical_selection)

    @property
    def update_coordinator(self) -> ControlUpdateCoordinator:
        """Return the single coordinator registered with the central UI boundary."""
        return self._coordinator

    @property
    def canvas(self) -> ControlCanvas:
        return self._canvas

    @property
    def selected_rung_id(self) -> str | None:
        return self._interaction.selected_rung_id

    @property
    def active_tool_id(self) -> str | None:
        return getattr(self._interaction.active_tool, "tool_id", None)

    def bind_diagnostic_sink(self, sink: Any) -> None:
        if not callable(sink):
            raise TypeError("diagnostic sink must be callable.")
        self._diagnostic_sink = sink
        cycle = self._last_cycle_result
        if cycle is not None:
            self._diagnostic_sink("control", tuple(
                {"workspace_id": "control", "message": str(getattr(record, "message", "Control diagnostic")), "domain": "control.component", "project_id": str(cycle.project_id), "activation_generation": cycle.activation_generation, "control_runtime_generation": cycle.control_runtime_generation, "payload": record}
                for record in self._diagnostic_records
            ))

    def navigate_diagnostic_target(self, target: dict[str, Any]) -> bool:
        """Resolve one Messages mirror against the current Control cycle and runtime."""
        if not isinstance(target, dict):
            return False
        cycle = self._last_cycle_result
        if (
            cycle is None
            or str(getattr(cycle, "project_id", "")) != target.get("project_id")
            or getattr(cycle, "activation_generation", None) != target.get("activation_generation")
            or getattr(cycle, "control_runtime_generation", None) != target.get("control_runtime_generation")
            or not self._diagnostic_cycle_is_current(cycle)
        ):
            self._status.set_status("Messages diagnostic belongs to an outdated Control cycle or runtime generation.")
            return False
        record = target.get("payload")
        index = next((i for i, value in enumerate(self._diagnostic_records) if value is record), -1)
        if index < 0:
            self._status.set_status("Messages diagnostic no longer belongs to the current Control report.")
            return False
        self._diagnostic_list.setCurrentRow(index)
        return self._locate_selected_diagnostic_local()

    def bind_diagnostic_navigation_router(self, router: Any) -> None:
        if router is None or not callable(getattr(router, "navigate", None)):
            raise TypeError("diagnostic router must provide navigate().")
        self._diagnostic_navigation_router = router

    @property
    def editor_canvas(self) -> QWidget:
        return self._editor_surface

    @property
    def editor_explorer(self) -> QWidget:
        """Return the project-scoped Control hierarchy for the shared Editor Explorer region."""
        return self._explorer

    @property
    def editor_inspector(self) -> QWidget:
        return self._inspector

    @property
    def editor_status(self) -> QWidget:
        return self._status

    @property
    def tool_definitions(self):
        """Canonical ToolDefinitions supplied to the visible Control ToolShelf."""
        return self._tool_registry.definitions()

    def activate_tool_id(self, tool_id: str) -> None:
        """Activate a Control tool by its canonical ToolDefinition ID."""
        descriptor = next(
            (item for item in self._tool_registry.descriptors() if item.tool_id == str(tool_id)),
            None,
        )
        if descriptor is None:
            raise KeyError(f"Unknown Control tool: {tool_id!r}")
        self._tool_selected(descriptor)

    def refresh(self) -> None:
        self._coordinator.refresh_current()

    def bind_instrumentation_navigator(self, navigator: Any | None) -> None:
        """Bind the composition-root-owned SLD cross-canvas navigation service."""
        self._inspector.bind_instrumentation_navigator(navigator)

    def _refresh_project_state(self) -> None:
        """Mirror canonical Application dirty state after any project event."""
        try:
            self._application.read_control()
        except RuntimeError:
            self._status.set_project_dirty(False, active=False)
            return
        self._status.set_project_dirty(bool(self._application.is_dirty), active=True)

    def _refresh_execution_lifecycle(self) -> None:
        """Reconcile UI polling after a failed transition restores the old project."""
        state = self._application.control_scheduler_state
        if state in {"stopped", "failed"}:
            pending = (
                self._manual_cycle_future is not None
                or self._scheduler_session_pending
                or self._application.control_scheduler_future_pending
            )
            if pending:
                # A cancelled transition may leave a completed or in-flight
                # Application-owned Future to collect, or a paused UI session
                # to retire. The existing poller owns that collection.
                self._scheduler_timer.start()
            else:
                self._scheduler_timer.stop()
                self._status.set_status(
                    "Project transition failed; the previous project was restored. "
                    "Control execution is stopped and can be restarted."
                )
        self._refresh_scheduler_controls(state)

    def _presentation_refresh(self) -> None:
        try:
            model = self._application.read_control()
            self._explorer.refresh(model)
            self._status.set_project_dirty(bool(self._application.is_dirty), active=True)
            self._toolbar.set_editing_enabled(True)
            self._refresh_history_actions()
            self._reconcile_selection(model)
            self._inspector.refresh_wiring_provenance(self._interaction.selected_component_id)
            self._status.set_status(
                f"Control: {len(model.rungs)} rung(s), {len(model.components)} component(s)"
            )
        except RuntimeError:
            self._reset_project_presentation()
            self._canvas.reset_scene()
            self._status.set_status("Control: no active project")
            self._status.set_project_dirty(False, active=False)
            self._toolbar.set_editing_enabled(False)
            self._toolbar.set_history_enabled(undo=False, redo=False)

    def _reset_execution_presentation(self) -> None:
        """Clear cycle output when the active project or Control program changes."""
        self._execution_report.clear()
        self._diagnostic_list.clear()
        self._diagnostic_records = ()
        if callable(self._diagnostic_sink):
            self._diagnostic_sink("control", ())
        self._locate_diagnostic_button.setEnabled(False)
        self._last_cycle_result = None
        self._feedback_button.setEnabled(False)
        self._status.set_status("Control: Ready")

    def _capture_project_activation(self) -> tuple[str, int] | None:
        """Capture the live Application project identity for async UI outcomes."""
        try:
            lifecycle = self._application.project_lifecycle
            context = lifecycle.context
            generation = lifecycle.activation_generation
            project_id = getattr(context, "project_id", None)
            if (
                lifecycle.state == "ACTIVE"
                and lifecycle.has_project
                and isinstance(project_id, str)
                and project_id.strip()
                and isinstance(generation, int)
                and not isinstance(generation, bool)
                and generation > 0
            ):
                return project_id.strip(), generation
        except (AttributeError, RuntimeError, TypeError, ValueError):
            pass
        return None

    def _activation_is_current(self, activation: tuple[str, int] | None) -> bool:
        return activation is not None and self._capture_project_activation() == activation

    def _invalidate_project_execution(self) -> None:
        """Invalidate old-project UI outcomes while retaining Application-owned Future handles."""
        self._manual_cycle_activation = None
        self._scheduler_activation = None
        if (
            self._manual_cycle_future is not None
            or self._scheduler_session_pending
            or self._application.control_scheduler_future_pending
        ):
            # The Application cancels execution during its lifecycle transaction
            # and deliberately retains Future handles for UI collection. Keep
            # polling until those handles have been collected, but never present
            # their result/error in the replacement project.
            self._scheduler_timer.start()
        self._refresh_scheduler_controls(self._application.control_scheduler_state)

    def _refresh_scheduler_controls(self, state: str) -> None:
        running = state == "running"
        paused = state == "paused"
        manual_pending = self._manual_cycle_future is not None
        manual_running = manual_pending and not self._manual_cycle_future.done()
        scheduled_future_pending = bool(
            self._application.control_scheduler_future_pending
        )
        scheduled_collect_pending = (
            self._scheduler_session_pending and state in {"stopped", "failed"}
        )
        manual_current = manual_running and self._activation_is_current(
            self._manual_cycle_activation
        )
        scheduler_current = (
            self._scheduler_activation is not None
            and self._activation_is_current(self._scheduler_activation)
        )
        busy = manual_pending or scheduled_future_pending or scheduled_collect_pending
        project_active = self._capture_project_activation() is not None
        self._scheduler_start_button.setEnabled(
            project_active and state in {"stopped", "failed"} and not busy
        )
        self._scheduler_pause_button.setEnabled(
            project_active and running and not manual_pending
        )
        self._scheduler_resume_button.setEnabled(
            project_active and paused and not manual_pending and not scheduled_future_pending
        )
        self._scheduler_stop_button.setEnabled(
            project_active and (
                running or paused or state == "failed" or manual_current
                or (scheduled_collect_pending and scheduler_current)
            )
        )
        self._cycle_time_input.setEnabled(
            project_active and not (running or paused or busy)
        )
        self._cycle_period_input.setEnabled(
            project_active and not (running or paused or busy)
        )

    def _start_scheduler(self) -> None:
        activation = self._capture_project_activation()
        if activation is None:
            self._status.set_status("Control scheduling requires an active project.")
            return
        try:
            time_step = float(self._cycle_time_input.text().strip())
            period = float(self._cycle_period_input.text().strip())
            snapshot = self._application.start_control_scheduler(
                time_step=time_step, period_seconds=period
            )
        except (ApplicationError, RuntimeError, ValueError) as exc:
            self._status.set_status(f"Control scheduler could not start: {exc}")
            return
        self._scheduler_activation = activation
        self._scheduler_session_pending = True
        self._refresh_scheduler_controls(str(snapshot["state"]))
        self._scheduler_timer.start()
        self._status.set_status(
            f"Control scheduler running: Δt={time_step:g} s, period={period:g} s"
        )

    def _pause_scheduler(self) -> None:
        try:
            snapshot = self._application.pause_control_scheduler()
        except (ApplicationError, RuntimeError, ValueError) as exc:
            self._status.set_status(f"Control scheduler could not pause: {exc}")
            return
        state = str(snapshot["state"])
        if state == "pausing":
            self._status.set_status("Pause requested; the active Control cycle will finish atomically before pausing.")
            self._scheduler_timer.start()
            return
        self._scheduler_timer.stop()
        self._refresh_scheduler_controls(state)
        self._status.set_status("Control scheduler paused; simulation state retained.")

    def _resume_scheduler(self) -> None:
        try:
            snapshot = self._application.resume_control_scheduler()
        except (ApplicationError, RuntimeError, ValueError) as exc:
            self._status.set_status(f"Control scheduler could not resume: {exc}")
            return
        self._refresh_scheduler_controls(str(snapshot["state"]))
        self._scheduler_timer.start()
        self._status.set_status("Control scheduler resumed.")

    def _stop_scheduler(self) -> None:
        manual_future = self._manual_cycle_future
        manual_activation = self._manual_cycle_activation
        scheduler_activation = self._scheduler_activation
        manual_current = self._activation_is_current(manual_activation)
        scheduler_current = self._activation_is_current(scheduler_activation)
        manual_running = manual_future is not None and not manual_future.done()
        try:
            snapshot = self._application.stop_control_scheduler()
        except (ApplicationError, RuntimeError, ValueError) as exc:
            if manual_current or scheduler_current:
                self._status.set_status(f"Control execution could not stop: {exc}")
            return
        if manual_future is not None and not manual_future.done():
            if manual_current:
                self._status.set_status("Stop requested; waiting for the Control cycle's safe cancellation boundary.")
            self._scheduler_timer.start()
            return
        if snapshot["state"] == "stopping" or self._application.control_scheduler_future_pending:
            if scheduler_current:
                self._status.set_status("Stop requested; the active scheduled cycle is finishing safely.")
            self._scheduler_timer.start()
            return
        self._scheduler_timer.stop()
        if manual_future is not None:
            self._manual_cycle_future = None
            self._manual_cycle_activation = None
            self._application.collect_manual_control_cycle_future()
            if manual_current:
                try:
                    result = manual_future.result()
                except Exception as exc:
                    self._execution_report.setPlainText(
                        f"Manual Control cycle cancelled/rejected: {type(exc).__name__}: {exc}"
                    )
                    self._status.set_status(
                        "Manual Control cycle stopped before evaluation commit."
                        if manual_running else f"Manual Control cycle failed: {exc}"
                    )
                else:
                    self._present_cycle_result(result)
                    self._status.set_status(
                        "Stop arrived after evaluation commit; the active Control cycle completed atomically."
                        if manual_running else "Manual Control cycle completed."
                    )
            else:
                try:
                    manual_future.result()
                except Exception:
                    pass
        else:
            scheduled_future = self._application.collect_control_scheduler_future()
            self._scheduler_session_pending = False
            self._scheduler_activation = None
            if scheduled_future is not None:
                if scheduler_current:
                    try:
                        result = scheduled_future.result()
                    except Exception as exc:
                        self._execution_report.setPlainText(
                            f"Periodic Control execution stopped: {type(exc).__name__}: {exc}"
                        )
                        self._status.set_status(f"Control scheduler stopped: {exc}")
                    else:
                        if result is not None:
                            self._present_cycle_result(result)
                else:
                    try:
                        scheduled_future.result()
                    except Exception:
                        pass
        self._refresh_scheduler_controls(str(snapshot["state"]))
        if manual_future is None and scheduler_current:
            self._status.set_status("Control scheduler stopped.")

    def _poll_scheduler(self) -> None:
        if self._disposed:
            self._scheduler_timer.stop()
            return
        manual_future = self._manual_cycle_future
        if manual_future is not None:
            if not manual_future.done():
                return
            activation_is_current = self._activation_is_current(
                self._manual_cycle_activation
            )
            self._manual_cycle_future = None
            self._application.collect_manual_control_cycle_future()
            self._manual_cycle_activation = None
            self._scheduler_timer.stop()
            self._refresh_scheduler_controls(self._application.control_scheduler_state)
            if not activation_is_current:
                # Consume the completed Future to release Application ownership,
                # but suppress both stale success and stale failure presentation.
                try:
                    manual_future.result()
                except Exception:
                    pass
                return
            try:
                result = manual_future.result()
            except Exception as exc:
                self._status.set_status(f"Manual Control cycle stopped: {exc}")
                self._execution_report.setPlainText(
                    f"Manual Control execution stopped: {type(exc).__name__}: {exc}"
                )
            else:
                self._present_cycle_result(result)
            return
        state = self._application.control_scheduler_state
        if state in {"stopping", "pausing", "stopped", "paused", "failed"}:
            activation_is_current = self._activation_is_current(
                self._scheduler_activation
            )
            completed = self._application.collect_control_scheduler_future()
            if completed is None and self._application.control_scheduler_future_pending:
                return
            self._scheduler_timer.stop()
            final_state = self._application.control_scheduler_state
            if final_state in {"stopped", "failed"}:
                self._scheduler_session_pending = False
                self._scheduler_activation = None
            self._refresh_scheduler_controls(str(final_state))
            if not activation_is_current:
                # Project transitions cancel execution but preserve Future
                # handles until the UI collects them. Drain without allowing an
                # outgoing project's result/error to overwrite the new project.
                if completed is not None:
                    try:
                        completed.result()
                    except Exception:
                        pass
                return
            if completed is not None:
                try:
                    result = completed.result()
                except Exception as exc:
                    self._status.set_status(f"Control scheduler stopped: {exc}")
                    self._execution_report.setPlainText(
                        f"Periodic Control execution stopped: {type(exc).__name__}: {exc}"
                    )
                else:
                    if result is not None:
                        self._present_cycle_result(result)
            error = self._application.control_scheduler_error
            if error:
                self._status.set_status(str(error))
            elif final_state == "paused":
                self._status.set_status("Control scheduler paused; simulation state retained.")
            elif final_state != "failed":
                self._status.set_status("Control scheduler stopped.")
            return
        if state != "running":
            self._scheduler_timer.stop()
            self._scheduler_session_pending = False
            self._scheduler_activation = None
            self._refresh_scheduler_controls(state)
            return
        if not self._activation_is_current(self._scheduler_activation):
            # The lifecycle transaction normally fences this state before the
            # project changes. If a race reaches the UI first, request the
            # Application-owned stop and keep polling until its Future is drained.
            try:
                self._application.stop_control_scheduler()
            except (ApplicationError, RuntimeError, ValueError):
                pass
            self._scheduler_timer.start()
            self._refresh_scheduler_controls(self._application.control_scheduler_state)
            return
        try:
            completed = self._application.poll_control_scheduler_async()
            if completed is None:
                return
            result = completed.result()
        except Exception as exc:
            if not self._activation_is_current(self._scheduler_activation):
                self._scheduler_timer.stop()
                self._scheduler_session_pending = False
                self._scheduler_activation = None
                self._refresh_scheduler_controls(self._application.control_scheduler_state)
                return
            self._scheduler_timer.stop()
            snapshot = self._application.control_scheduler_snapshot
            self._scheduler_session_pending = False
            self._scheduler_activation = None
            self._refresh_scheduler_controls(str(snapshot["state"]))
            self._status.set_status(f"Control scheduler stopped: {exc}")
            self._execution_report.setPlainText(
                f"Periodic Control execution stopped: {type(exc).__name__}: {exc}"
            )
            return
        if result is not None and self._activation_is_current(self._scheduler_activation):
            self._present_cycle_result(result)


    def _evaluate_cycle_feedback(self) -> None:
        """Evaluate only authenticated readback samples newer than the dispatched cycle."""
        result = self._last_cycle_result
        if result is None:
            self._status.set_status("Execute a Control cycle before evaluating physical readback.")
            return
        try:
            bindings = tuple(self._application.control_service.configuration.feedback_bindings)
        except (ApplicationError, RuntimeError, ValueError) as exc:
            self._status.set_status(f"Control feedback configuration unavailable: {exc}")
            return
        executed_ids = {
            decision.control_id for decision in result.execution.executed_decisions
        }
        lines = ["Physical readback evaluation"]
        if not bindings:
            lines.append("  Not configured: no Control feedback bindings exist.")
        else:
            for binding in bindings:
                control_id = binding.control_id
                if control_id not in executed_ids:
                    lines.append(
                        f"  {control_id}: NOT EVALUATED — no successfully executed decision in this cycle."
                    )
                    continue
                try:
                    feedback = self._application.evaluate_control_feedback(
                        result, control_id
                    )
                except (ApplicationError, KeyError, PermissionError, RuntimeError, ValueError) as exc:
                    lines.append(
                        f"  {control_id}: NOT ACKNOWLEDGED — "
                        f"{type(exc).__name__}: {exc}"
                    )
                    continue
                status = getattr(feedback.status, "value", feedback.status)
                lines.append(f"  {control_id}: {str(status).upper()}")
                lines.append(f"    {feedback.diagnostic}")
                if feedback.observed_state is not None:
                    lines.append(f"    Observed: {feedback.observed_state!r}")
        self._execution_report.setPlainText(
            self._format_execution_report(result) + "\n\n" + "\n".join(lines)
        )
        self._status.set_status(
            "Control physical readback evaluation completed; command dispatch remains distinct from acknowledgement."
        )

    def _present_cycle_result(self, result: Any) -> None:
        # Runtime generation fences program edits and resets; project activation
        # identity is an independent fence for a Future completed after a project
        # switch (including a switch back to a reused project identifier).
        try:
            lifecycle = self._application.project_lifecycle
            context = lifecycle.context
            active_project_id = (
                str(context.project_id)
                if lifecycle.state == "ACTIVE" and lifecycle.has_project and context is not None
                else None
            )
            active_generation = int(lifecycle.activation_generation)
        except (AttributeError, RuntimeError, TypeError, ValueError):
            active_project_id = None
            active_generation = -1
        result_project_id = getattr(result, "project_id", None)
        result_activation_generation = getattr(result, "activation_generation", None)
        if (
            active_project_id is None
            or result_project_id is None
            or str(result_project_id) != active_project_id
            or isinstance(result_activation_generation, bool)
            or not isinstance(result_activation_generation, int)
            or result_activation_generation != active_generation
        ):
            self._reset_execution_presentation()
            self._status.set_status(
                "Discarded a stale Control cycle result from a previous project activation."
            )
            return
        if getattr(result, "control_runtime_generation", None) != self._application.control_runtime_generation:
            self._reset_execution_presentation()
            self._status.set_status(
                "Discarded a stale Control cycle result from a previous program/runtime generation."
            )
            return
        self._last_cycle_result = result
        self._feedback_button.setEnabled(bool(result.execution.executed_decisions))
        execution = result.execution
        evaluation = result.evaluation
        self._status.set_status(
            f"Control cycle t={evaluation.simulation_time:g}: "
            f"{len(execution.executed_decisions)} executed, "
            f"{len(execution.failed_decisions)} failed, "
            f"{len(execution.invalid_decisions)} invalid, "
            f"{len(execution.blocked_decisions)} blocked."
        )
        self._execution_report.setPlainText(self._format_execution_report(result))
        self._diagnostic_records = tuple(getattr(result, "diagnostic_records", ()) or ())
        self._diagnostic_list.clear()
        for record in self._diagnostic_records:
            stage = str(getattr(record, "stage", "diagnostic")).upper()
            control_id = getattr(record, "control_id", None)
            interlock_id = getattr(record, "interlock_id", None)
            inputs = tuple(getattr(record, "input_names", ()) or ())
            prefix = f"{stage}"
            if control_id:
                prefix += f" | Control {control_id}"
            if interlock_id:
                prefix += f" | Interlock {interlock_id}"
            if inputs:
                prefix += f" | Inputs: {', '.join(inputs)}"
            quality = getattr(record, "quality", None)
            if quality:
                prefix += f" | Quality: {getattr(quality, 'value', quality)}"
            sources = tuple(getattr(record, "source_identities", ()) or ())
            if sources:
                source_labels = [
                    "/".join(str(part) for part in source)
                    for source in sources if len(source) == 4
                ]
                if source_labels:
                    prefix += f" | Sources: {'; '.join(source_labels)}"
            self._diagnostic_list.addItem(f"{prefix} — {record.message}")
        if callable(self._diagnostic_sink):
            self._diagnostic_sink("control", tuple(
                {
                    "workspace_id": "control",
                    "message": str(getattr(record, "message", "Control diagnostic")),
                    "domain": "control.component",
                    "project_id": str(result.project_id),
                    "activation_generation": result.activation_generation,
                    "control_runtime_generation": result.control_runtime_generation,
                    "payload": record,
                }
                for record in self._diagnostic_records
            ))
        self._update_diagnostic_navigation_state()

    def _diagnostic_cycle_is_current
(self, cycle: Any | None) -> bool:
        """Require both project activation and Control runtime generation to match."""
        if (
            cycle is None
            or not getattr(cycle, "project_id", None)
            or not getattr(cycle, "activation_generation", None)
            or not getattr(cycle, "control_runtime_generation", None)
        ):
            return False
        try:
            return (
                self._activation_is_current((
                    str(cycle.project_id), int(cycle.activation_generation)
                ))
                and cycle.control_runtime_generation
                == self._application.control_runtime_generation
            )
        except (AttributeError, RuntimeError, TypeError, ValueError):
            return False

    def _update_diagnostic_navigation_state(self) -> None:
        item = self._diagnostic_list.currentItem()
        index = self._diagnostic_list.row(item) if item is not None else -1
        record = self._diagnostic_records[index] if 0 <= index < len(self._diagnostic_records) else None
        cycle = self._last_cycle_result
        identity = (
            str(getattr(record, "control_id", None) or "").strip() or None,
            str(getattr(record, "component_id", None) or "").strip() or None,
            str(getattr(record, "interlock_id", None) or "").strip() or None,
            tuple(getattr(record, "input_names", ()) or ()),
            tuple(getattr(record, "source_identities", ()) or ()),
        ) if record is not None else (None, None, None, (), ())
        has_identity = any(identity)
        navigable = False
        if has_identity and self._diagnostic_cycle_is_current(cycle):
            try:
                resolution = self._application.resolve_control_diagnostic_navigation(
                    control_id=identity[0],
                    component_id=identity[1],
                    interlock_id=identity[2],
                    input_names=identity[3],
                    source_identities=identity[4],
                )
                navigable = bool(
                    resolution.status == "resolved"
                    and len(resolution.component_ids) == 1
                    and resolution.project_id == cycle.project_id
                    and resolution.activation_generation == cycle.activation_generation
                )
            except (ApplicationError, RuntimeError, TypeError, ValueError, AttributeError):
                navigable = False
        self._locate_diagnostic_button.setEnabled(navigable)

    def _locate_selected_diagnostic(self) -> None:
        cycle = self._last_cycle_result
        router = self._diagnostic_navigation_router
        if router is None or cycle is None:
            self._locate_selected_diagnostic_local()
            return
        success, message = router.navigate(
            "control",
            str(getattr(cycle, "project_id", "")),
            getattr(cycle, "activation_generation", None),
            self._locate_selected_diagnostic_local,
        )
        if not success:
            self._status.set_status(message)

    def _locate_selected_diagnostic_local(self) -> bool:
        item = self._diagnostic_list.currentItem()
        index = self._diagnostic_list.row(item) if item is not None else -1
        if index < 0 or index >= len(self._diagnostic_records):
            self._status.set_status("Select a structured Control diagnostic first.")
            return False
        record = self._diagnostic_records[index]
        control_id = getattr(record, "control_id", None)
        component_id = getattr(record, "component_id", None)
        interlock_id = getattr(record, "interlock_id", None)
        input_names = tuple(getattr(record, "input_names", ()) or ())
        source_identities = tuple(getattr(record, "source_identities", ()) or ())
        if not any((control_id, component_id, interlock_id, input_names, source_identities)):
            self._status.set_status(
                "This diagnostic has no structured Control/component/interlock/input/source identity."
            )
            return False
        cycle = self._last_cycle_result
        if not self._diagnostic_cycle_is_current(cycle):
            self._status.set_status(
                "Diagnostic belongs to a stale project activation or Control runtime generation; "
                "refresh the Control execution report."
            )
            self._update_diagnostic_navigation_state()
            return False
        try:
            resolution = self._application.resolve_control_diagnostic_navigation(
                control_id=str(control_id) if control_id else None,
                component_id=str(component_id) if component_id else None,
                interlock_id=str(interlock_id) if interlock_id else None,
                input_names=input_names,
                source_identities=source_identities,
            )
        except (ApplicationError, RuntimeError, TypeError, ValueError) as exc:
            self._status.set_status(f"Diagnostic navigation unavailable: {exc}")
            return False
        if (
            resolution.project_id != cycle.project_id
            or resolution.activation_generation != cycle.activation_generation
        ):
            self._status.set_status(
                "Diagnostic belongs to a previous project activation; refresh the Control execution report."
            )
            return False
        if resolution.status != "resolved" or len(resolution.component_ids) != 1:
            detail = " ".join(resolution.diagnostics)
            self._status.set_status(
                f"Diagnostic target {resolution.status}: {detail or 'no unique current component target.'}"
            )
            return False
        component_id = resolution.component_ids[0]
        try:
            current = self._application.read_control()
        except RuntimeError as exc:
            self._status.set_status(f"Diagnostic target is no longer available: {exc}")
            return False
        if (
            str(getattr(current, "project_id", "")).strip() != resolution.project_id
            or not any(str(component.component_id) == component_id for component in current.components)
        ):
            self._status.set_status(
                "Diagnostic component is no longer present in the same active Control project."
            )
            return False
        try:
            lifecycle = self._application.project_lifecycle
            active_context = lifecycle.context
            active_project_id = getattr(active_context, "project_id", None)
            active_generation = getattr(lifecycle, "activation_generation", None)
            active_state = getattr(lifecycle, "state", None)
        except (AttributeError, RuntimeError, TypeError):
            self._status.set_status(
                "Diagnostic target lost its active project context before selection."
            )
            return False
        if (
            active_project_id != resolution.project_id
            or active_generation != resolution.activation_generation
            or active_state != "ACTIVE"
            or not self._diagnostic_cycle_is_current(cycle)
        ):
            self._status.set_status(
                "Project activation changed during diagnostic navigation; no selection was applied."
            )
            return False
        self._selection_manager.select_single(
            component_id, domain="control.component"
        )
        mapping_status = self._inspector.focus_diagnostic_mapping(
            component_id=component_id,
            control_id=str(control_id) if control_id else None,
            input_names=tuple(resolution.matched_inputs),
            source_identities=tuple(resolution.matched_sources),
        )
        identity_label = control_id or component_id or interlock_id or "mapped input/source"
        details = []
        if resolution.matched_inputs:
            details.append(f"inputs: {', '.join(resolution.matched_inputs)}")
        if resolution.matched_sources:
            details.append(
                "sources: " + "; ".join(" | ".join(source) for source in resolution.matched_sources)
            )
        details.append(mapping_status)
        detail_text = f" ({'; '.join(details)})"
        self._status.set_status(
            f"Located Control component {component_id} from diagnostic {identity_label}{detail_text}."
        )
        return True

    def _execute_cycle(self) -> None:
        """Submit one manual cycle to the Application-owned worker."""
        if self._manual_cycle_future is not None:
            self._status.set_status("The previous Control cycle is still being collected; wait for its safe completion.")
            return
        activation = self._capture_project_activation()
        if activation is None:
            self._status.set_status("Control execution requires an active project.")
            return
        try:
            time_step = float(self._cycle_time_input.text().strip())
            if not math.isfinite(time_step) or time_step <= 0.0:
                raise ValueError("Cycle step must be finite and positive.")
            self._manual_cycle_future = self._application.advance_control_cycle_async(
                time_step=time_step
            )
            self._manual_cycle_activation = activation
        except (ApplicationError, RuntimeError, ValueError) as exc:
            self._manual_cycle_future = None
            self._manual_cycle_activation = None
            self._status.set_status(f"Control cycle rejected: {exc}")
            lines = [f"Cycle could not start: {type(exc).__name__}: {exc}"]
            diagnostics = getattr(exc, "diagnostics", None)
            if diagnostics is None:
                items = ()
            elif isinstance(diagnostics, (str, bytes)):
                items = (diagnostics,)
            else:
                try:
                    items = tuple(diagnostics)
                except TypeError:
                    items = (diagnostics,)
            lines.extend(f"  {item}" for item in items)
            self._execution_report.setPlainText("\n".join(lines))
            self._diagnostic_list.clear()
            self._diagnostic_records = ()
            self._locate_diagnostic_button.setEnabled(False)
            return

        self._refresh_scheduler_controls(self._application.control_scheduler_state)
        self._scheduler_timer.start()
        self._status.set_status("Manual Control cycle executing; Stop remains available.")

    @staticmethod
    def _format_execution_report(result: Any) -> str:
        """Render immutable Control cycle outcomes without retaining project state."""
        evaluation = result.evaluation
        execution = result.execution
        lines = [f"Control execution report — simulation time {evaluation.simulation_time:g}"]
        lines.append(
            "Physical feedback: Not evaluated. Application command execution is not "
            "physical readback acknowledgement."
        )
        categories = (
            ("Executed", getattr(execution, "executed_decisions", ())),
            ("Failed", getattr(execution, "failed_decisions", ())),
            ("Invalid", getattr(execution, "invalid_decisions", ())),
            ("Blocked", getattr(execution, "blocked_decisions", ())),
        )
        for title, raw_decisions in categories:
            decisions = tuple(raw_decisions or ())
            lines.append(f"\n{title} ({len(decisions)})")
            if not decisions:
                lines.append("  None")
                continue
            for decision in decisions:
                action = getattr(decision.action_type, "value", decision.action_type)
                lines.append(
                    f"  {decision.control_id}: {action} "
                    f"{decision.target_equipment_type} {decision.target_equipment_id}"
                )
                lines.append(f"    Reason: {decision.reason}")
                if decision.triggered_by:
                    lines.append(f"    Triggered by: {decision.triggered_by}")
                if decision.diagnostic:
                    lines.append(f"    Diagnostic: {decision.diagnostic}")
                interlock_id = getattr(decision, "interlock_id", None)
                input_names = tuple(getattr(decision, "interlock_input_names", ()) or ())
                interlock_quality = getattr(decision, "interlock_quality", None)
                source_identities = tuple(getattr(decision, "interlock_sources", ()) or ())
                if interlock_id or input_names or interlock_quality or source_identities:
                    lines.append("    Interlock trace:")
                    if interlock_id:
                        lines.append(f"      Interlock: {interlock_id}")
                    if input_names:
                        lines.append(f"      Blocking inputs: {', '.join(input_names)}")
                    if interlock_quality:
                        quality = getattr(interlock_quality, "value", interlock_quality)
                        lines.append(f"      Signal quality: {quality}")
                    if source_identities:
                        lines.append("      Engineering source identities:")
                        for source in source_identities:
                            if len(source) == 4:
                                domain, element_type, object_id, signal_name = source
                                lines.append(
                                    f"        {domain} | {element_type} | {object_id} | {signal_name}"
                                )
                            else:
                                lines.append(f"        Unrecognized source identity: {source!r}")
                    else:
                        lines.append("      Engineering source identity: unavailable")

        for title, raw_diagnostics in (
            ("Evaluation diagnostics", getattr(result, "evaluation_diagnostics", ())),
            ("Execution diagnostics", getattr(result, "execution_diagnostics", ())),
        ):
            diagnostics = tuple(raw_diagnostics or ())
            lines.append(f"\n{title} ({len(diagnostics)})")
            lines.extend(f"  {message}" for message in diagnostics)
            if not diagnostics:
                lines.append("  None")

        failures = tuple(getattr(result, "execution_failure_diagnostics", ()) or ())
        lines.append(f"\nAttributed failure diagnostics ({len(failures)})")
        lines.extend(f"  {control_id}: {message}" for control_id, message in failures)
        if not failures:
            lines.append("  None")
        return "\n".join(lines)

    def _reconcile_selection(self, read_model: Any) -> None:
        rung_ids = {r.rung_id for r in read_model.rungs}
        if self._interaction.selected_rung_id not in rung_ids:
            self._interaction._select_rung(None)
        component_ids = {c.component_id for c in read_model.components}
        if self._interaction.selected_component_id not in component_ids:
            self._interaction._select_component(None)
        selected_connection = self._interaction.selected_connection
        if selected_connection is not None:
            connection_identities = {
                (
                    str(item.source_component),
                    str(item.source_output),
                    str(item.target_component),
                    str(item.target_input),
                )
                for item in read_model.connections
            }
            if selected_connection not in connection_identities:
                self._interaction._select_connection(None)

    def _refresh_history_actions(self) -> None:
        controller = self._controller
        try:
            can_undo = getattr(controller, "can_undo_project", None)
            can_redo = getattr(controller, "can_redo_project", None)
            undo = bool(can_undo()) if callable(can_undo) else bool(self._application.can_undo_project())
            redo = bool(can_redo()) if callable(can_redo) else bool(self._application.can_redo_project())
        except RuntimeError:
            undo = redo = False
        self._toolbar.set_history_enabled(undo=undo, redo=redo)

    def _execute_control_command(self, command: Any) -> Any:
        result = self._application.execute(command)
        if not getattr(result, "success", True):
            self._status.set_status(getattr(result, "message", "Control command was rejected."))
        self._coordinator.refresh_current()
        return result

    def _add_rung(self) -> None:
        try:
            model = self._application.read_control()
        except RuntimeError:
            self._status.set_status("Add Rung requires an active project.")
            return
        order = max((int(rung.order) for rung in model.rungs), default=-1) + 1
        self._execute_control_command(AddLadderRung(rung_id=f"control-rung-{uuid4().hex[:12]}", order=order))

    def _insert_rung_before_selected(self) -> None:
        rung_id = self._interaction.selected_rung_id
        if rung_id is None:
            self._status.set_status("Select a ladder rung before inserting a new rung.")
            return
        try:
            model = self._application.read_control()
        except RuntimeError:
            self._status.set_status("Insert Rung requires an active project.")
            return
        selected = next((item for item in model.rungs if str(item.rung_id) == str(rung_id)), None)
        if selected is None:
            self._status.set_status("The selected rung is no longer in the active project.")
            return
        self._execute_control_command(
            InsertLadderRung(
                rung_id=f"control-rung-{uuid4().hex[:12]}",
                order=int(selected.order),
            )
        )

    def _remove_rung(self) -> None:
        rung_id = self._interaction.selected_rung_id
        if rung_id is None:
            self._status.set_status("Select a ladder rung before removing it.")
            return
        try:
            model = self._application.read_control()
        except RuntimeError:
            self._status.set_status("No active Control project.")
            return
        if not any(str(item.rung_id) == str(rung_id) for item in model.rungs):
            self._status.set_status("The selected rung is no longer in the active project.")
            self._interaction._select_rung(None)
            return
        self._execute_control_command(RemoveLadderRung(rung_id=str(rung_id)))

    def _toggle_rung(self) -> None:
        rung_id = self._interaction.selected_rung_id
        if rung_id is None:
            self._status.set_status("Select a ladder rung before changing its state.")
            return
        try:
            model = self._application.read_control()
        except RuntimeError:
            self._status.set_status("No active Control project.")
            return
        rung = next((item for item in model.rungs if str(item.rung_id) == str(rung_id)), None)
        if rung is None:
            self._status.set_status("The selected rung is no longer in the active project.")
            return
        self._execute_control_command(SetLadderRungEnabled(rung_id=str(rung_id), enabled=not bool(rung.enabled)))

    def _move_rung_up(self) -> None:
        rung_id = self._interaction.selected_rung_id
        if rung_id is None:
            self._status.set_status("Select a ladder rung before moving it.")
            return
        try:
            rungs = sorted(self._application.read_control().rungs, key=lambda item: int(item.order))
        except RuntimeError:
            self._status.set_status("No active Control project.")
            return
        index = next((i for i, rung in enumerate(rungs) if str(rung.rung_id) == str(rung_id)), None)
        if index is None:
            self._status.set_status("The selected rung is no longer in the active project.")
            return
        if index == 0:
            self._status.set_status("The selected rung is already first.")
            return
        self._execute_control_command(MoveLadderRung(rung_id=str(rung_id), order=int(rungs[index - 1].order)))

    def _remove_component(self) -> None:
        component_id = self._interaction.selected_component_id
        if component_id is None:
            self._status.set_status("Select a Ladder component before removing it.")
            return
        try:
            model = self._application.read_control()
        except RuntimeError:
            self._status.set_status("No active Control project.")
            return
        if not any(str(item.component_id) == str(component_id) for item in model.components):
            self._status.set_status("The selected component is no longer in the active project.")
            self._interaction._select_component(None)
            return
        self._execute_control_command(RemoveControlComponent(component_id=str(component_id)))

    def _remove_connection(self) -> None:
        identity = self._interaction.selected_connection
        if identity is None:
            self._status.set_status("Select a Control signal connection before removing it.")
            return
        if not self._canvas.connection_identity_exists(identity):
            self._status.set_status("The selected connection is no longer in the active project.")
            self._interaction._select_connection(None)
            return
        self._execute_control_command(
            DisconnectControlSignals(
                source_component=identity[0],
                source_output=identity[1],
                target_component=identity[2],
                target_input=identity[3],
            )
        )

    def _move_rung_down(self) -> None:
        rung_id = self._interaction.selected_rung_id
        if rung_id is None:
            self._status.set_status("Select a ladder rung before moving it.")
            return
        try:
            rungs = sorted(
                self._application.read_control().rungs,
                key=lambda item: int(item.order),
            )
        except RuntimeError:
            self._status.set_status("No active Control project.")
            return
        index = next(
            (i for i, rung in enumerate(rungs) if str(rung.rung_id) == str(rung_id)),
            None,
        )
        if index is None:
            self._status.set_status("The selected rung is no longer in the active project.")
            return
        if index >= len(rungs) - 1:
            self._status.set_status("The selected rung is already last.")
            return
        self._execute_control_command(
            MoveLadderRung(
                rung_id=str(rung_id),
                order=int(rungs[index + 1].order),
            )
        )

    def _cancel_tool(self) -> None:
        self._interaction.cancel()
        self._status.set_status("Control tool cancelled.")

    def _apply_project_history_transition(self, *, redo: bool) -> None:
        """Apply project-scoped history and refresh every dependent Control projection."""
        operation = "redo" if redo else "undo"
        action_name = "redo_project" if redo else "undo_project"
        action = getattr(self._controller, action_name, None)
        if not callable(action):
            action = getattr(self._application, action_name)

        # A history transition can replace the active Control program. Retire
        # the current scheduler and its readback presentation before replay so
        # no subsequent poll can execute against the pre-transition program.
        try:
            # Request cancellation before any blocking history lock acquisition.
            # This path must not read control_scheduler_snapshot: that property
            # waits on the worker-held execution lock and would prevent Stop from
            # reaching an active or queued manual/scheduled cycle.
            self._application.stop_control_scheduler()
            self._scheduler_timer.stop()
            self._refresh_scheduler_controls("stopped")
            self._reset_execution_presentation()
            result = action()
            if result is None:
                self._status.set_status(
                    f"Control {operation}: no project-scoped history entry is available."
                )
            elif not bool(getattr(result, "success", False)):
                self._status.set_status(
                    f"Control {operation} was not applied: "
                    f"{getattr(result, 'message', '') or 'Application history operation failed.'}"
                )
            else:
                self._status.set_status(
                    str(getattr(result, "message", "") or f"Control project {operation} completed.")
                )
        except (ApplicationError, RuntimeError, ValueError) as exc:
            self._status.set_status(
                f"Control {operation} failed: {type(exc).__name__}: {exc}"
            )
        finally:
            # Re-read the Application projection even after a rejected
            # transition; preserve selection only if its identity still exists.
            self._coordinator.refresh_current()
            self._refresh_history_actions()

    def _undo_project(self) -> None:
        self._apply_project_history_transition(redo=False)

    def _redo_project(self) -> None:
        self._apply_project_history_transition(redo=True)

    def _tool_selected(self, descriptor: ControlToolDescriptor) -> None:
        if descriptor.tool_id == "action_binding":
            self._interaction.cancel()
            try:
                model = self._application.read_control()
            except RuntimeError:
                self._status.set_status("Action Binding requires an active project.")
                return
            self._inspector.enter_action_binding_mode(model, self._interaction.selected_component_id)
            self._status.set_status("Action Binding mode: configure the selected logic output in the Inspector.")
            return
        if descriptor.tool_id == "control.interlock":
            self._interaction.cancel()
            self._status.set_status("Control Interlock mode: configure gating in the Inspector.")
            try:
                model = self._application.read_control()
                self._inspector.enter_control_interlock_mode(
                    model,
                    self._interaction.selected_component_id,
                    self._interaction.selected_component_instance_id,
                )
            except RuntimeError:
                return
            return
        self._interaction.activate(descriptor)

    def _reset_project_presentation(self) -> None:
        """Clear only Control-owned transient selection and Inspector state."""
        self._invalidate_project_execution()
        self._explorer.clear_project_context()
        self._interaction.clear_project_state()
        self._selection_manager.clear(domain="control.component")
        self._selection_manager.clear(domain="control.connection")
        self._inspector.reset_project_context()
        self._execution_report.clear()
        self._diagnostic_list.clear()
        self._diagnostic_records = ()
        self._locate_diagnostic_button.setEnabled(False)
        self._last_cycle_result = None
        self._feedback_button.setEnabled(False)

    def _on_canonical_selection(self, selection_by_domain: object) -> None:
        """Project exact Control incarnation identities from shared selection."""
        if self._disposed or not isinstance(selection_by_domain, dict):
            return
        # Qt may deliver a cross-thread signal after a newer project/selection
        # transition has already completed. The signal payload is only a
        # transient selection snapshot, not a project-scoped event. Compare it
        # with the SelectionManager's current state before touching the active
        # project's canvas or Inspector; stale queued notifications are inert.
        if selection_by_domain != self._selection_manager.snapshot_selection():
            return
        component_selections = tuple(selection_by_domain.get("control.component", ()))
        connection_selections = tuple(selection_by_domain.get("control.connection", ()))
        try:
            model = self._application.read_control()
        except RuntimeError:
            self._reset_project_presentation()
            return

        self._canvas.clear_graphical_selection()
        if component_selections:
            identity = component_selections[-1]
            if (
                not isinstance(identity, tuple)
                or len(identity) != 2
                or any(not isinstance(value, str) or not value.strip() for value in identity)
            ):
                self._clear_canonical_control_selection()
                return
            component_id, component_instance_id = identity
            component = next(
                (item for item in model.components if str(item.component_id) == component_id),
                None,
            )
            if (
                component is None
                or str(component.component_instance_id) != component_instance_id
            ):
                self._clear_canonical_control_selection()
                return

            self._interaction._selected_component_id = component_id
            self._interaction._selected_component_instance_id = component_instance_id
            self._interaction._selected_connection = None
            self._interaction._selected_connection_instance_ids = None
            self._interaction._selected_rung_id = (
                str(component.rung_id) if component.rung_id is not None else None
            )
            item = self._canvas.find_item_by_object_id(component_id)
            if item is not None:
                item.setSelected(True)
            self._on_connection_selected(None)
            self._on_component_selected(component_id)
            self._on_rung_selected(self._interaction._selected_rung_id)
            return

        if connection_selections:
            identity = connection_selections[-1]
            if (
                not isinstance(identity, tuple)
                or len(identity) != 6
                or any(not isinstance(value, str) or not value.strip() for value in identity)
            ):
                self._clear_canonical_control_selection()
                return
            semantic_identity = identity[:4]
            expected_instances = identity[4:]
            connection = next(
                (
                    item for item in getattr(model, "connections", ())
                    if (
                        str(item.source_component),
                        str(item.source_output),
                        str(item.target_component),
                        str(item.target_input),
                    ) == semantic_identity
                ),
                None,
            )
            actual_instances = (
                (
                    str(connection.source_component_instance_id),
                    str(connection.target_component_instance_id),
                )
                if connection is not None else None
            )
            if connection is None or actual_instances != expected_instances:
                self._clear_canonical_control_selection()
                return

            self._interaction._selected_component_id = None
            self._interaction._selected_component_instance_id = None
            self._interaction._selected_rung_id = None
            self._interaction._selected_connection = semantic_identity
            self._interaction._selected_connection_instance_ids = expected_instances
            self._on_component_selected(None)
            self._on_rung_selected(None)
            self._on_connection_selected(semantic_identity)
            return

        self._clear_canonical_control_selection()

    def _clear_canonical_control_selection(self) -> None:
        """Clear every Control selection identity when shared selection is invalid or empty."""
        self._interaction._selected_component_id = None
        self._interaction._selected_component_instance_id = None
        self._interaction._selected_connection = None
        self._interaction._selected_connection_instance_ids = None
        self._interaction._selected_rung_id = None
        self._on_component_selected(None)
        self._on_connection_selected(None)
        self._on_rung_selected(None)

    def _on_explorer_selection_requested(self, kind: str, identity: str) -> None:
        """Route Explorer navigation through the existing Control selection owner."""
        if kind == "rung":
            self._interaction._select_component(None)
            self._interaction._select_rung(identity)
        elif kind == "component":
            self._interaction._select_component(identity)

    def _on_rung_selected(self, rung_id: str | None) -> None:
        self._explorer.select_identity("rung", rung_id)
        try:
            model = self._application.read_control()
        except RuntimeError:
            return
        if rung_id is None:
            self._inspector.show_rung(model, None)
            return
        self._inspector.show_rung(model, rung_id)
        self._status.set_status(f"Selected rung: {rung_id}")

    def _on_component_selected(self, component_id: str | None) -> None:
        self._explorer.select_identity("component", component_id)
        self._canvas.clear_graphical_selection()
        if component_id is not None:
            item = self._canvas.find_item_by_object_id(component_id)
            if item is not None:
                item.setSelected(True)
        try:
            model = self._application.read_control()
        except RuntimeError:
            return
        self._inspector.show_read_model(model, component_id)

    def _on_connection_selected(self, identity: tuple[str, str, str, str] | None) -> None:
        try:
            model = self._application.read_control()
        except RuntimeError:
            return
        if identity is None:
            self._inspector.show_read_model(model, None)
            return
        self._inspector.show_connection(model, identity)
        self._status.set_status(
            f"Selected connection: {identity[0]}.{identity[1]} -> {identity[2]}.{identity[3]}"
        )

    @staticmethod
    def _disconnect_owned_signal(signal: Any, callback: Any) -> None:
        try:
            signal.disconnect(callback)
        except (RuntimeError, TypeError):
            # Qt reports an already-disconnected signal with these exceptions.
            return

    def _stop_scheduler_for_disposal(self) -> None:
        try:
            self._application.stop_control_scheduler()
        except (ApplicationError, RuntimeError, ValueError):
            # An already-stopped or unavailable scheduler still needs its
            # completed Application-owned Futures collected below.
            pass

        if (
            self._application.control_scheduler_future_pending
            or self._application.control_manual_cycle_future_pending
        ):
            # Disposal is synchronous and must not block the UI waiting for a
            # cooperative cancellation boundary. Keep this cleanup step
            # retryable; a later disposal pass will collect the completed Future.
            raise RuntimeError(
                "Control execution is still cancelling; retry workspace disposal "
                "after the Application-owned cycle reaches its completion boundary."
            )

        for collect in (
            self._application.collect_manual_control_cycle_future,
            self._application.collect_control_scheduler_future,
        ):
            future = collect()
            if future is None:
                continue
            try:
                future.result()
            except BaseException:
                # The workspace is being disposed: consume the outcome to
                # release Future ownership, but do not present stale UI feedback.
                pass

    def dispose(self) -> None:
        """Release Control workspace resources and retain failed steps for retry."""
        if self._disposed and self._dispose_pending_steps == []:
            return
        self._disposed = True

        if self._dispose_pending_steps is None:
            self._dispose_pending_steps = [
                ("scheduler timer", self._scheduler_timer.stop),
                ("Application control scheduler", self._stop_scheduler_for_disposal),
                ("instrumentation navigator binding", lambda: self.bind_instrumentation_navigator(None)),
                (
                    "canonical selection observer",
                    lambda: self._disconnect_owned_signal(
                        self._selection_manager.selection_state_changed,
                        self._on_canonical_selection,
                    ),
                ),
                ("Control interaction state", self._interaction.clear_project_state),
                ("Control view", self._view.dispose),
                ("Control projection coordinator", self._coordinator.dispose),
            ]

        failures: list[tuple[str, BaseException]] = []
        remaining: list[tuple[str, Any]] = []
        for label, operation in self._dispose_pending_steps:
            try:
                operation()
            except BaseException as exc:
                failures.append((label, exc))
                remaining.append((label, operation))
        self._dispose_pending_steps = remaining

        if failures:
            raise BaseExceptionGroup(
                "ControlWorkspace disposal incomplete; failed cleanup steps remain retryable.",
                [exc for _label, exc in failures],
            )


__all__ = ["ControlWorkspace"]
