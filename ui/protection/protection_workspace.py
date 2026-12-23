# ============================================================
# File: ui/protection/protection_workspace.py
# GridForge V2 — Protection Engineering Workspace
# Author: Subhendu Mishra
# ============================================================
"""Protection engineering workstation over Application read models."""

from __future__ import annotations

import math
from threading import Lock, get_ident
from typing import Any
from uuid import uuid4

from core.protection import (
    ProtectionFunctionStatus,
    get_protection_function,
    list_protection_functions,
)
from core.protection.project_configuration import ProtectionFunctionConfiguration
from core.application.commands.protection_configuration_commands import (
    CreateProtectionConfigurationCommand,
)
from core.application.events import (
    ElementCreated, ElementRemoved, ElementUpdated, NetworkChanged,
    ProtectionChanged, MeasurementChannelChanged, InstrumentationWiringChanged,
    TopologyChanged, NetworkCommitted, ProjectClosed, ProjectLoaded,
    StudyStarted, StudyCompleted, StudyFailed, StudyCancelled,
)
from ui.canvas.canvas_framework import CanvasStateMachine
from ui.canvas.engineering_canvas_contract import CanvasFeedback, CanvasInteractionAdapter
from ui.core.qt import (
    QAction, QGraphicsLineItem, QGraphicsRectItem, QGraphicsScene, QGraphicsTextItem,
    QGraphicsView, QGroupBox, QLabel, QListWidget, QPen, QSplitter, QTabWidget, QToolBar,
    QVBoxLayout, QWidget, QComboBox, QLineEdit, QPushButton, QFormLayout, QCheckBox, QDoubleValidator,
    QDialog, QDialogButtonBox, QIntValidator, Qt, Signal,
)
from ui.core.selection_manager import SelectionManager
from ui.instrumentation_wiring_provenance import instrumentation_wiring_provenance_lines
from .protection_presentation import ProtectionPresentationDocument
from .protection_tools import ProtectionInteractionController
from .protection_engineering_panels import (
    ProtectionAnalysisCoveragePanel,
    ProtectionFunctionCatalogPanel,
    ProtectionTCCPanel,
    ProtectionCoordinationStudyPanel,
)
from .protection_measurement_binding_editor import ProtectionMeasurementBindingEditor
from .protection_workbench_status import ProtectionDiagnosticsPanel, ProtectionStatusPanel


def _active_protection_project_scope(application: Any) -> tuple[str, int] | None:
    """Capture the active project identity for a Protection read projection."""
    try:
        lifecycle = application.project_lifecycle
        context = lifecycle.context
        if not lifecycle.has_project or lifecycle.state != "ACTIVE" or context is None:
            return None
        generation = int(lifecycle.activation_generation)
        if generation <= 0:
            return None
        return str(context.project_id), generation
    except (AttributeError, RuntimeError, TypeError, ValueError):
        return None


class ProtectionGraphicsNode(QGraphicsRectItem):
    """Selectable presentation node carrying canonical identity plus presentation role."""

    def __init__(self, object_id: str, title: str, x: float, y: float,
                 width: float = 150.0, *, kind: str = "object",
                 relay_id: str | None = None, input_name: str | None = None,
                 channel_id: str | None = None, element_id: str | None = None) -> None:
        super().__init__(0.0, 0.0, width, 52.0)
        self.setPos(float(x), float(y))
        self.object_id = str(object_id)
        self.title = str(title)
        self.kind = str(kind)
        self.relay_id = relay_id
        self.input_name = input_name
        self.channel_id = channel_id
        self.element_id = element_id
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setToolTip(f"{self.title}\nID: {self.object_id}")


class ProtectionGraphicsSurface(QGraphicsView):
    """Projection-only Protection canvas; no Core mutation or persistence authority."""

    def __init__(self, *, application: Any, selection_manager: SelectionManager,
                 adapter: CanvasInteractionAdapter, interaction: ProtectionInteractionController,
                 presentation: ProtectionPresentationDocument, parent: QWidget | None = None) -> None:
        self._scene = QGraphicsScene()
        super().__init__(self._scene, parent)
        self.setObjectName("ProtectionEngineeringCanvas")
        self.setMouseTracking(True)
        self._application = application
        self._selection_manager = selection_manager
        self._adapter = adapter
        self._interaction = interaction
        self._presentation = presentation
        self._nodes: dict[str, ProtectionGraphicsNode] = {}
        self._preview_line: QGraphicsLineItem | None = None
        self._scene.selectionChanged.connect(self._on_scene_selection)
        self._selection_bound = False
        self._disposed = False
        self.setMinimumHeight(360)

    def bind_selection_manager(self) -> None:
        if self._disposed or self._selection_bound:
            return
        self._selection_manager.selection_state_changed.connect(self._on_canonical_selection)
        self._selection_bound = True

    def dispose(self) -> None:
        if self._disposed:
            return
        self._disposed = True
        if self._selection_bound:
            try:
                self._selection_manager.selection_state_changed.disconnect(self._on_canonical_selection)
            except (RuntimeError, TypeError):
                pass
            self._selection_bound = False

    @property
    def presentation(self) -> ProtectionPresentationDocument:
        return self._presentation

    def refresh(self) -> None:
        self._scene.clear()
        self._nodes.clear()
        self._preview_line = None
        project_scope = _active_protection_project_scope(self._application)
        if project_scope is None:
            self._draw_message("No active project; Protection canvas is unavailable.")
            return
        try:
            protection = self._application.read_protection()
            configurations = self._application.read_protection_function_configurations()
        except RuntimeError:
            self._draw_message("Protection read boundary unavailable.")
            return
        if _active_protection_project_scope(self._application) != project_scope:
            self._draw_message("Project activation changed during refresh; Protection canvas withheld.")
            return

        configuration_by_relay: dict[str, list[Any]] = {}
        for configuration in configurations:
            configuration_by_relay.setdefault(str(configuration.relay_id), []).append(configuration)

        next_relay_y = 30.0
        for relay in protection.relays:
            relay_id = str(relay.object_id)
            relay_configs = tuple(sorted(
                configuration_by_relay.get(relay_id, ()),
                key=lambda item: str(item.element_id),
            ))
            base_y = next_relay_y
            relay_block_height = sum(
                max(145.0, 80.0 + len(item.input_channel_ids) * 62.0)
                for item in relay_configs
            ) if relay_configs else 145.0
            next_relay_y = base_y + relay_block_height + 80.0
            if not relay_configs:
                relay_node = self._add_node(
                    relay_id,
                    f"RELAY\n{relay.name}\n{relay.function_type}",
                    510.0, base_y + 30.0, 175.0,
                    kind="relay",
                )
                status_node = self._add_node(
                    f"{relay_id}:configuration",
                    "PROTECTION NOT COMMISSIONED\nNO FUNCTION CONFIGURATION",
                    735.0, base_y + 30.0, 260.0,
                    kind="configuration_status",
                    relay_id=relay_id,
                )
                self._link(
                    relay_node,
                    status_node,
                    connection_id=f"{relay_id}->configuration",
                )
                continue

            decisions_by_element = {
                str(decision.element_id): decision
                for decision in getattr(relay, "element_decisions", ())
                if str(decision.relay_id) == relay_id
            }
            legacy_decision = getattr(relay, "decision", None)
            if (
                not decisions_by_element
                and len(relay_configs) == 1
                and legacy_decision is not None
                and str(getattr(legacy_decision, "element_id", "")) == str(relay_configs[0].element_id)
            ):
                decisions_by_element[str(relay_configs[0].element_id)] = legacy_decision

            total_height = sum(
                max(145.0, 80.0 + len(configuration.input_channel_ids) * 62.0)
                for configuration in relay_configs
            )
            relay_node_y = base_y + max(30.0, (total_height - 52.0) / 2.0)
            relay_node = self._add_node(
                relay_id,
                f"RELAY\n{relay.name}\n{relay.function_type}",
                510.0, relay_node_y, 175.0,
                kind="relay",
            )

            row_y = base_y
            for configuration in relay_configs:
                element_id = str(configuration.element_id)
                row_height = max(145.0, 80.0 + len(configuration.input_channel_ids) * 62.0)
                for input_index, (input_name, channel_id) in enumerate(
                    sorted(configuration.input_channel_ids.items())
                ):
                    input_y = row_y + 20.0 + input_index * 58.0
                    input_node_id = f"{relay_id}:element:{element_id}:input:{input_name}"
                    input_node = self._add_node(
                        input_node_id,
                        f"RELAY INPUT\n{input_name}\n{channel_id}",
                        285.0, input_y, 170.0,
                        kind="relay_input",
                        relay_id=relay_id,
                        element_id=element_id,
                        input_name=str(input_name),
                        channel_id=str(channel_id),
                    )
                    source_node = self._nodes.get(str(channel_id))
                    if source_node is None:
                        source_node = self._add_node(
                            str(channel_id),
                            f"MEASUREMENT CHANNEL\n{channel_id}",
                            30.0, input_y, 190.0,
                            kind="measurement_channel",
                            channel_id=str(channel_id),
                        )
                    self._link(
                        source_node,
                        input_node,
                        connection_id=f"{channel_id}->{relay_id}:element:{element_id}:{input_name}",
                    )
                    self._link(
                        input_node,
                        relay_node,
                        connection_id=f"{relay_id}:element:{element_id}:{input_name}->{relay_id}",
                    )

                function_y = row_y + max(30.0, (row_height - 52.0) / 2.0)
                function_node = self._add_node(
                    f"{relay_id}:element:{element_id}:function",
                    f"PROTECTION ELEMENT\n{configuration.function_code}\n{element_id}",
                    735.0, function_y, 190.0,
                    kind="function",
                    relay_id=relay_id,
                    element_id=element_id,
                )
                decision = decisions_by_element.get(element_id)
                if decision is not None:
                    decision_text = self._decision_text(decision)
                elif not bool(getattr(configuration, "enabled", True)):
                    decision_text = "DISABLED — NOT EVALUATED"
                else:
                    decision_text = "NOT EVALUATED"
                decision_node = self._add_node(
                    f"{relay_id}:element:{element_id}:decision",
                    f"DECISION\n{decision_text}",
                    980.0, function_y, 165.0,
                    kind="decision",
                    relay_id=relay_id,
                    element_id=element_id,
                )
                trip_node = self._add_node(
                    f"{relay_id}:element:{element_id}:trip",
                    "TRIP REQUEST\nAPPLICATION BOUNDARY",
                    1210.0, function_y, 190.0,
                    kind="trip_output",
                    relay_id=relay_id,
                    element_id=element_id,
                )
                self._link(
                    relay_node,
                    function_node,
                    connection_id=f"{relay_id}->element:{element_id}:function",
                )
                self._link(
                    function_node,
                    decision_node,
                    connection_id=f"{relay_id}:element:{element_id}:decision",
                )
                self._link(
                    decision_node,
                    trip_node,
                    connection_id=f"{relay_id}:element:{element_id}:trip",
                )
                row_y += row_height

        if self._scene.items():
            self.fitInView(self._scene.itemsBoundingRect().adjusted(-30, -30, 30, 30))

    def _add_node(self, object_id: str, title: str, x: float, y: float, width: float = 150.0,
                  **metadata: Any) -> ProtectionGraphicsNode:
        stored = self._presentation.node(object_id, default_x=x, default_y=y)
        node = ProtectionGraphicsNode(
            object_id, title.replace("\n", " | "),
            float(stored.get("x", x)), float(stored.get("y", y)), width, **metadata,
        )
        self._scene.addItem(node)
        self._nodes[object_id] = node
        text = QGraphicsTextItem(title, node)
        text.setPos(8.0, 7.0)
        return node

    def _link(self, source: ProtectionGraphicsNode, target: ProtectionGraphicsNode, *, connection_id: str) -> None:
        stored = self._presentation.connections.get(connection_id)
        route = stored.get("route", ()) if isinstance(stored, dict) else ()
        if len(route) >= 2:
            start, end = route[0], route[-1]
            line = QGraphicsLineItem(float(start[0]), float(start[1]), float(end[0]), float(end[1]))
        else:
            a = source.sceneBoundingRect().center()
            b = target.sceneBoundingRect().center()
            line = QGraphicsLineItem(a.x(), a.y(), b.x(), b.y())
            self._presentation.set_connection_route(connection_id, [(a.x(), a.y()), (b.x(), b.y())])
        line.setPen(QPen())
        line.setZValue(-1)
        self._scene.addItem(line)

    def fit_to_content(self) -> None:
        items = self._scene.itemsBoundingRect()
        if not items.isNull():
            self.fitInView(items.adjusted(-30, -30, 30, 30))

    def show_diagnostics(self) -> None:
        """Project Protection dependency integrity and durable cycle evidence."""
        try:
            lifecycle = self._application.project_lifecycle
            project = lifecycle.context
            if project is None or not lifecycle.has_project:
                self._adapter.feedback(
                    CanvasFeedback.NONE,
                    "Protection diagnostics unavailable: no active project.",
                )
                return

            lines = [f"Protection diagnostics — project {project.project_id}"]
            dependency_reader = getattr(
                self._application, "read_protection_dependency_registry", None
            )
            if not callable(dependency_reader):
                lines.append("Dependency integrity: NOT EXPOSED by the Application.")
            else:
                try:
                    registry = dependency_reader()
                except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
                    lines.append(
                        f"Dependency integrity: UNAVAILABLE — {type(exc).__name__}: {exc}"
                    )
                else:
                    lines.extend([
                        "Dependency integrity: "
                        + ("COMPLETE" if registry.complete else "INCOMPLETE"),
                        f"Dependency snapshot activation: {registry.activation_generation}",
                    ])
                    for element_id, descriptor in sorted(registry.descriptors.items()):
                        state = "COMPLETE" if descriptor.complete else "INCOMPLETE"
                        lines.append(
                            f"  {element_id} / ANSI {descriptor.function_code}: {state}"
                        )
                        lines.extend(
                            f"    - {diagnostic}"
                            for diagnostic in descriptor.diagnostics
                        )
                    lines.extend(
                        f"  Registry diagnostic: {diagnostic}"
                        for diagnostic in registry.diagnostics
                    )

            recent = self._application.read_protection_execution_audit(
                project_id=str(project.project_id), limit=500
            )
            if not recent:
                lines.append(
                    "Execution audit: no durable Protection execution cycle has been recorded."
                )
            else:
                latest_cycle_id = recent[0].cycle_id
                cycle_records = self._application.read_protection_execution_audit_cycle(
                    project_id=str(project.project_id), cycle_id=latest_cycle_id
                )
                element_records = tuple(
                    record for record in cycle_records
                    if record.record_type == "ELEMENT_CYCLE_OUTCOME"
                )
                current_dependency_registry = None
                dependency_reader = getattr(self._application, "read_protection_dependency_registry", None)
                if callable(dependency_reader):
                    try:
                        current_dependency_registry = dependency_reader()
                    except (AttributeError, RuntimeError, TypeError, ValueError):
                        current_dependency_registry = None
                if not element_records:
                    lines.append(
                        f"Execution audit: latest cycle {latest_cycle_id} has no per-element outcomes."
                    )
                else:
                    first_record = element_records[0]
                    generation = getattr(first_record, "activation_generation", None)
                    provenance = f"cycle {latest_cycle_id}"
                    if generation is not None:
                        provenance += f", activation {generation}"
                    lines.append(f"Execution audit — {provenance} (durable outcomes):")
                    for record in element_records:
                        payload = record.payload or {}
                        element_id = record.element_id or record.record_key
                        function_code = (
                            payload.get("function_code")
                            or record.function_code
                            or "unknown"
                        )
                        status = record.status or "unknown"
                        evaluated_fingerprint = payload.get("dependency_fingerprint")
                        current_descriptor = (
                            current_dependency_registry.descriptors.get(str(element_id))
                            if current_dependency_registry is not None else None
                        )
                        if not isinstance(evaluated_fingerprint, str) or not evaluated_fingerprint:
                            dependency_state = "DEPENDENCY PROVENANCE UNAVAILABLE"
                        elif current_descriptor is None:
                            dependency_state = "STALE — ELEMENT DEPENDENCY DESCRIPTOR REMOVED"
                        elif current_descriptor.fingerprint != evaluated_fingerprint:
                            dependency_state = "STALE — DEPENDENCIES CHANGED; RE-EVALUATION REQUIRED"
                        else:
                            dependency_state = "CURRENT — DEPENDENCY FINGERPRINT MATCHES"
                        category = payload.get("failure_category", "none")
                        details = tuple(payload.get("diagnostics", ()))
                        if not details:
                            abort_reason = payload.get("cycle_abort_reason")
                            if abort_reason and abort_reason != "not_applicable":
                                details = (str(abort_reason),)
                        detail_text = "; ".join(
                            str(item) for item in details if item
                        )[:500]
                        line = (
                            f"  {element_id} / ANSI {function_code}: "
                            f"{status} [{category}]"
                        )
                        if detail_text:
                            line += f" — {detail_text}"
                        lines.append(line)
                        lines.append(f"    Evaluation evidence: {dependency_state}")

            self._adapter.feedback(CanvasFeedback.NONE, "\n".join(lines))
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            self._adapter.feedback(
                CanvasFeedback.NONE,
                f"Protection diagnostics unavailable: {type(exc).__name__}: {exc}",
            )

    def mousePressEvent(self, event: Any) -> None:
        item = self.itemAt(event.position().toPoint())
        if isinstance(item, QGraphicsTextItem):
            item = item.parentItem()
        if isinstance(item, ProtectionGraphicsNode):
            result = self._interaction.click_node(item)
            if not self._interaction.session.connection_source_id:
                self._clear_preview()
            if result == "fit":
                self.fitInView(self._scene.itemsBoundingRect().adjusted(-30, -30, 30, 30))
            elif result == "diagnostics":
                self._adapter.feedback(CanvasFeedback.NONE, "Protection diagnostics are read-side only.")
            event.accept()
            return
        if self._interaction.active_tool == "select":
            self._selection_manager.clear(domain=self._selection_manager.PROTECTION)
        super().mousePressEvent(event)

    def _on_scene_selection(self) -> None:
        selected = [item for item in self._scene.selectedItems() if isinstance(item, ProtectionGraphicsNode)]
        if selected and self._interaction.active_tool == "select":
            self._selection_manager.select_single(selected[0].object_id, domain=self._selection_manager.PROTECTION)

    def _on_canonical_selection(self, _selection_state: object) -> None:
        selected = {
            str(value)
            for value in self._selection_manager.get_selected_ids(
                domain=self._selection_manager.PROTECTION
            )
        }
        for object_id, node in self._nodes.items():
            node.setSelected(object_id in selected)

    def _draw_message(self, message: str) -> None:
        text = QGraphicsTextItem(message)
        self._scene.addItem(text)
        text.setPos(20.0, 20.0)

    @staticmethod
    def _decision_text(decision: Any) -> str:
        if decision is None:
            return "NOT EVALUATED"
        if decision.blocked:
            return "BLOCKED"
        if not decision.valid:
            return "INVALID"
        if decision.trip_request:
            return "TRIP REQUEST"
        if decision.operate:
            return "OPERATING"
        if decision.pickup:
            return "PICKUP"
        return "NO OPERATION"


class ProtectionExplorer(QListWidget):
    """Read-side relay explorer with configuration/evaluation summaries."""

    _OBJECT_ID_ROLE = 256

    def __init__(self, application: Any, selection_manager: SelectionManager, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("ProtectionExplorer")
        self.setAccessibleName("Protection relay explorer")
        self.setAccessibleDescription(
            "Project-scoped list of Protection relays. Use Up and Down arrows to review relays; "
            "select a relay to synchronize the Protection Inspector."
        )
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._application = application
        self._selection_manager = selection_manager
        self.currentRowChanged.connect(self._selection_changed)
        self._selection_bound = False
        self._disposed = False
        self._refreshing = False

    def bind_selection_manager(self) -> None:
        if self._disposed or self._selection_bound:
            return
        self._selection_manager.selection_state_changed.connect(self._selection_changed_from_manager)
        self._selection_bound = True

    def dispose(self) -> None:
        if self._disposed:
            return
        self._disposed = True
        if self._selection_bound:
            try:
                self._selection_manager.selection_state_changed.disconnect(self._selection_changed_from_manager)
            except (RuntimeError, TypeError):
                pass
            self._selection_bound = False

    def refresh(self) -> None:
        if self._disposed:
            return
        selected_ids = {str(value) for value in (self._selection_manager.get_selected_ids(domain=self._selection_manager.PROTECTION))}
        self._refreshing = True
        self.blockSignals(True)
        self.clear()
        project_scope = _active_protection_project_scope(self._application)
        if project_scope is None:
            self.addItem("No active Protection project")
            self.setCurrentRow(-1)
            self.blockSignals(False)
            self._refreshing = False
            return
        try:
            protection = self._application.read_protection()
            configurations = self._application.read_protection_function_configurations()
        except (RuntimeError, AttributeError):
            self.addItem("No active Protection project")
            self.setCurrentRow(-1)
            self.blockSignals(False)
            self._refreshing = False
            return
        if _active_protection_project_scope(self._application) != project_scope:
            self.addItem("Project activation changed; Protection inventory withheld.")
            self.setCurrentRow(-1)
            self.blockSignals(False)
            self._refreshing = False
            return

        configurations_by_relay: dict[str, list[Any]] = {}
        for configuration in configurations:
            configurations_by_relay.setdefault(str(configuration.relay_id), []).append(configuration)

        row_to_restore = -1
        relays = sorted(
            protection.relays,
            key=lambda relay: (
                not bool(configurations_by_relay.get(str(relay.object_id))),
                str(relay.name).casefold(),
                str(relay.object_id),
            ),
        )
        for relay in relays:
            relay_id = str(relay.object_id)
            relay_configurations = tuple(sorted(
                configurations_by_relay.get(relay_id, ()),
                key=lambda item: (str(item.function_code), str(item.element_id)),
            ))
            decisions = {
                str(decision.element_id): decision
                for decision in (getattr(relay, "element_decisions", ()) or ())
                if str(decision.relay_id) == relay_id
            }
            if not decisions:
                legacy_decision = getattr(relay, "decision", None)
                if legacy_decision is not None:
                    decisions[str(getattr(legacy_decision, "element_id", ""))] = legacy_decision

            if not relay_configurations:
                state = "NOT COMMISSIONED"
            else:
                element_states = [
                    ProtectionGraphicsSurface._decision_text(
                        decisions.get(str(configuration.element_id))
                    )
                    for configuration in relay_configurations
                ]
                if any(value == "INVALID" for value in element_states):
                    state = "INVALID"
                elif any(value == "BLOCKED" for value in element_states):
                    state = "BLOCKED"
                elif any(value == "TRIP REQUEST" for value in element_states):
                    state = "TRIP REQUEST"
                elif any(value == "NOT EVALUATED" for value in element_states):
                    state = "CONFIGURED · NOT EVALUATED"
                else:
                    state = "CONFIGURED"

            function_summary = ", ".join(
                f"{configuration.function_code} ({configuration.element_id})"
                for configuration in relay_configurations
            )
            if not function_summary:
                function_summary = "No configured protection function"
            label = (
                f"{relay.name}  |  {relay.function_type}  |  "
                f"{len(relay_configurations)} function(s)  |  {state}\n"
                f"  {function_summary}"
            )
            self.addItem(label)
            row = self.count() - 1
            self.item(row).setData(self._OBJECT_ID_ROLE, relay_id)
            self.item(row).setData(Qt.ItemDataRole.AccessibleTextRole, f"Relay {relay.name}, {relay.function_type}, {state}")
            self.item(row).setData(
                Qt.ItemDataRole.AccessibleDescriptionRole,
                f"Relay identity {relay_id}; {len(relay_configurations)} configured Protection function(s). "
                "Select to synchronize the Protection Inspector.",
            )
            if relay_id in selected_ids:
                row_to_restore = row

        if not relays:
            self.addItem("No relays registered in the active Protection project.")
        self.setCurrentRow(row_to_restore)
        self.blockSignals(False)
        self._refreshing = False

    def _selection_changed(self, row: int) -> None:
        if self._refreshing or row < 0:
            return
        item = self.item(row)
        object_id = item.data(self._OBJECT_ID_ROLE) if item is not None else None
        if object_id:
            self._selection_manager.select_single(str(object_id), domain=self._selection_manager.PROTECTION)

    def _selection_changed_from_manager(self, _selection_state: object) -> None:
        selected = {
            str(value)
            for value in self._selection_manager.get_selected_ids(
                domain=self._selection_manager.PROTECTION
            )
        }
        if not selected:
            self.blockSignals(True)
            self.setCurrentRow(-1)
            self.blockSignals(False)
            return
        for row in range(self.count()):
            item = self.item(row)
            if item is not None and str(item.data(self._OBJECT_ID_ROLE)) in selected:
                self.blockSignals(True)
                self.setCurrentRow(row)
                self.blockSignals(False)
                return


class ProtectionFunctionAuthoringDialog(QDialog):
    """Create one relay function from canonical input/settings contracts."""

    _RESIDUAL_FUNCTIONS = frozenset({"50N", "51N", "64"})

    def __init__(self, *, application: Any, relay_id: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Add Protection Function")
        self.setAccessibleName("Add Protection function dialog")
        self.setAccessibleDescription("Configure one supported ANSI Protection function for the selected physical relay.")
        self._application = application
        self._relay_id = str(relay_id)
        self.created_element_id: str | None = None
        self._specifications: dict[str, Any] = {}
        self._input_controls: dict[str, QComboBox] = {}
        self._setting_controls: dict[str, Any] = {}
        self._setting_definitions: dict[str, Any] = {}
        self._channels = tuple(application.read_measurement_channel_configurations())

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"Physical relay: {self._relay_id}", self))
        self._function = QComboBox(self)
        self._function.setObjectName("ProtectionFunctionAuthoringCode")
        self._function.setAccessibleName("ANSI Protection function")
        self._function.setAccessibleDescription("Choose a supported Protection function to configure.")
        for code in list_protection_functions():
            specification = get_protection_function(code)
            if (
                specification.status is not ProtectionFunctionStatus.IMPLEMENTED
                or specification.input_contract is None
                or not specification.input_contract.supported
                or specification.settings_contract is None
                or code in self._RESIDUAL_FUNCTIONS
            ):
                continue
            self._specifications[code] = specification
            self._function.addItem(f"ANSI {code} — {specification.name}", code)
        layout.addWidget(QLabel("Protection function", self))
        layout.addWidget(self._function)
        self._form = QFormLayout()
        layout.addLayout(self._form)
        self._status = QLabel("", self)
        self._status.setWordWrap(True)
        self._status.setAccessibleName("Protection function authoring status")
        layout.addWidget(self._status)
        self._buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        self._buttons.button(QDialogButtonBox.StandardButton.Ok).setAccessibleName("Create Protection function")
        self._buttons.button(QDialogButtonBox.StandardButton.Cancel).setAccessibleName("Cancel Protection function creation")
        self._buttons.accepted.connect(self._commit)
        self._buttons.rejected.connect(self.reject)
        layout.addWidget(self._buttons)
        self._function.currentIndexChanged.connect(self._rebuild_contract_fields)
        self._rebuild_contract_fields()

    @staticmethod
    def _enum_value(value: Any) -> str:
        return str(getattr(value, "value", value)).strip().upper()

    def _compatible_channels(self, contract: Any) -> tuple[Any, ...]:
        allowed_signals = {self._enum_value(item) for item in contract.signal_types}
        allowed_phases = {self._enum_value(item) for item in contract.phases}
        allowed_units = {str(item).strip().upper() for item in contract.compatible_units}
        compatible = []
        for channel in self._channels:
            if self._enum_value(channel.signal_type) not in allowed_signals:
                continue
            if self._enum_value(channel.phase) not in allowed_phases:
                continue
            unit = str(getattr(channel, "unit", "") or "").strip().upper()
            if contract.require_unit and unit not in allowed_units:
                continue
            compatible.append(channel)
        return tuple(sorted(compatible, key=lambda item: str(item.channel_id)))

    def _rebuild_contract_fields(self, *_: Any) -> None:
        while self._form.rowCount():
            self._form.removeRow(0)
        self._input_controls.clear()
        self._setting_controls.clear()
        self._setting_definitions.clear()
        code = self._function.currentData()
        specification = self._specifications.get(str(code)) if code else None
        if specification is None:
            self._status.setText("No implemented Protection function has a complete authoring contract.")
            self._buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)
            return
        for input_name, contract in specification.input_contract.inputs.items():
            combo = QComboBox(self)
            combo.setObjectName(f"ProtectionInput_{input_name}")
            combo.setAccessibleName(f"Measurement channel for {input_name}")
            combo.setAccessibleDescription(f"Select a compatible measurement channel for the {input_name} input of ANSI {code}.")
            combo.addItem("Select compatible MeasurementChannel…", None)
            compatible = self._compatible_channels(contract)
            for channel in compatible:
                label = (
                    f"{channel.channel_id} | {channel.name} | "
                    f"{self._enum_value(channel.signal_type)} / "
                    f"{self._enum_value(channel.phase)} / {channel.unit} | {channel.source_id}"
                )
                combo.addItem(label, str(channel.channel_id))
            self._input_controls[input_name] = combo
            self._form.addRow(f"{input_name} ({contract.representation})", combo)

        defaults = specification.settings_contract.default_values
        for definition in specification.settings_contract.fields:
            self._setting_definitions[definition.key] = definition
            default = defaults.get(definition.key)
            if definition.choices or definition.choices_by_value is not None:
                control = QComboBox(self)
                control.setObjectName(f"ProtectionSetting_{definition.key}")
                control.setAccessibleName(definition.label)
                control.setAccessibleDescription(
                    f"ANSI {code} setting {definition.label}. "
                    f"{'Required.' if definition.required else 'Optional.'}"
                )
                control.addItem("Select explicitly…", None)
                options = definition.choices
                if definition.choices_by_value is not None:
                    options = tuple(sorted({
                        option
                        for values in definition.choices_by_value.values()
                        for option in values
                    }))
                for option in options:
                    control.addItem(str(option), str(option))
                if default is not None:
                    control.setCurrentText(str(default))
            else:
                control = QLineEdit(self)
                control.setObjectName(f"ProtectionSetting_{definition.key}")
                control.setAccessibleName(definition.label)
                control.setAccessibleDescription(
                    f"ANSI {code} setting {definition.label}. "
                    f"{'Required.' if definition.required else 'Optional.'}"
                )
                if default is not None:
                    control.setText(str(default))
                if definition.datatype == "number":
                    control.setValidator(QDoubleValidator(-1.0e15, 1.0e15, 9, self))
                elif definition.datatype == "integer":
                    control.setValidator(QIntValidator(-2147483647, 2147483647, self))
                control.setPlaceholderText(
                    "Required by the function settings contract" if definition.required else "Optional"
                )
            self._setting_controls[definition.key] = control
            label = f"{definition.label} ({definition.unit})" if definition.unit else definition.label
            self._form.addRow(label, control)

        for key, definition in self._setting_definitions.items():
            if definition.choices_by is not None:
                selector = self._setting_controls.get(definition.choices_by)
                if isinstance(selector, QComboBox):
                    selector.currentIndexChanged.connect(self._refresh_conditional_choices)
        self._refresh_conditional_choices()
        missing_inputs = [
            name for name, control in self._input_controls.items()
            if control.count() <= 1
        ]
        self._status.setText(
            "Select a compatible channel for every required input. "
            + (
                "No compatible channel exists for: " + ", ".join(missing_inputs) + "."
                if missing_inputs else
                "Settings are initialized only from catalog-declared defaults; required values without defaults must be entered."
            )
            + " ANSI 50N/51N/64 remain unavailable in this authoring dialog until their dedicated residual-current source configuration is completed."
        )
        self._buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(not missing_inputs)

    def _refresh_conditional_choices(self, *_: Any) -> None:
        for key, definition in self._setting_definitions.items():
            if definition.choices_by is None or definition.choices_by_value is None:
                continue
            selector = self._setting_controls.get(definition.choices_by)
            control = self._setting_controls.get(key)
            if not isinstance(selector, QComboBox) or not isinstance(control, QComboBox):
                continue
            selected = selector.currentData()
            previous = control.currentData()
            options = definition.choices_by_value.get(str(selected), ())
            control.blockSignals(True)
            control.clear()
            control.addItem("Select explicitly…", None)
            for option in options:
                control.addItem(str(option), str(option))
            if previous is not None and previous in options:
                control.setCurrentText(str(previous))
            control.blockSignals(False)

    def _collect_settings(self) -> dict[str, Any]:
        values: dict[str, Any] = {}
        for key, definition in self._setting_definitions.items():
            control = self._setting_controls[key]
            if isinstance(control, QComboBox):
                value = control.currentData()
                if value is None:
                    if definition.required:
                        raise ValueError(f"Protection setting {key!r} requires an explicit selection.")
                    continue
            else:
                text = control.text().strip()
                if not text:
                    if definition.required:
                        raise ValueError(f"Protection setting {key!r} is required.")
                    continue
                if definition.datatype == "number":
                    value = float(text)
                    if not math.isfinite(value):
                        raise ValueError(f"Protection setting {key!r} must be finite.")
                elif definition.datatype == "integer":
                    value = int(text)
                else:
                    value = text
            values[key] = value
        return values

    def _commit(self) -> None:
        specification = self._specifications.get(str(self._function.currentData()))
        if specification is None:
            self._status.setText("Select an implemented Protection function.")
            return
        try:
            input_channel_ids = {
                name: str(control.currentData())
                for name, control in self._input_controls.items()
                if control.currentData() is not None
            }
            missing = set(specification.input_contract.inputs) - set(input_channel_ids)
            if missing:
                raise ValueError("Select a compatible channel for: " + ", ".join(sorted(missing)))
            settings = self._collect_settings()
            configuration = ProtectionFunctionConfiguration(
                element_id=str(uuid4()),
                relay_id=self._relay_id,
                function_code=specification.code,
                settings=settings,
                input_channel_ids=input_channel_ids,
                enabled=True,
                blocked=False,
                priority=0,
                name=specification.name,
            )
            result = self._application.execute(
                CreateProtectionConfigurationCommand(configuration=configuration)
            )
            if not getattr(result, "success", False):
                raise RuntimeError(
                    getattr(result, "message", "Application rejected Protection function configuration.")
                )
        except (KeyError, RuntimeError, TypeError, ValueError, OverflowError) as exc:
            self._status.setText(f"Protection function creation rejected: {type(exc).__name__}: {exc}")
            return
        self.created_element_id = configuration.element_id
        self.accept()


class ProtectionInspector(QGroupBox):
    """Dedicated Protection configuration editor over Application commands."""

    def __init__(self, *, application: Any, selection_manager: SelectionManager, parent: QWidget | None = None) -> None:
        super().__init__("Protection Inspector", parent)
        self._application = application
        self._selection_manager = selection_manager
        self.setObjectName("ProtectionInspector")
        self.setAccessibleName("Protection relay and function inspector")
        self.setAccessibleDescription(
            "Inspect the selected relay, navigate its elements, edit supported ANSI function settings, "
            "review dependency baselines and locate physical wiring in the SLD."
        )
        self._label = QLabel("Select a protection object.", self)
        self._label.setWordWrap(True)
        self._label.setAccessibleName("Selected Protection object details")
        self._element_navigator = QComboBox(self)
        self._element_navigator.setAccessibleName("Navigate Protection relay element")
        self._element_navigator.setAccessibleDescription("Choose a relay element to inspect its associated Protection function.")
        self._element_navigator.setObjectName("ProtectionInspectorElementNavigator")
        self._element_navigator.addItem("Relay overview", None)
        self._navigator_relay_id: str | None = None
        self._navigator_refreshing = False
        self._element_navigator.currentIndexChanged.connect(self._navigate_to_element)
        self._add_function_button = QPushButton("Add Protection Function to Selected Relay", self)
        self._add_function_button.setObjectName("AddProtectionFunctionConfiguration")
        self._add_function_button.setAccessibleName("Add Protection function to selected relay")
        self._add_function_button.setAccessibleDescription("Open the supported ANSI function authoring dialog for the selected relay.")
        self._add_function_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._add_function_button.setEnabled(False)
        self._add_function_button.clicked.connect(lambda _checked=False: self._create_function_configuration())
        self._editor_host = QWidget(self)
        self._editor_form = QFormLayout(self._editor_host)
        self._apply_button = QPushButton("Apply Function Settings", self)
        self._apply_button.setEnabled(False)
        self._apply_button.setAccessibleName("Apply Protection function settings")
        self._apply_button.setAccessibleDescription("Submit the edited settings through the canonical Application command.")
        self._apply_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._discard_button = QPushButton("Discard Changes", self)
        self._discard_button.setEnabled(False)
        self._discard_button.setAccessibleName("Discard Protection setting changes")
        self._discard_button.setAccessibleDescription("Discard the uncommitted settings in this Inspector form.")
        self._discard_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._editor_status = QLabel("", self)
        self._setting_controls: dict[str, Any] = {}
        self._active_element_id: str | None = None
        self._active_relay_id: str | None = None
        self._active_setting_snapshot: tuple[Any, ...] = ()
        self._relay_setting_snapshot: dict[str, Any] = {}
        self._instrumentation_navigator: Any | None = None
        self._visible_element_ids: tuple[str, ...] = ()
        self._dependency_baseline_registry: Any | None = None
        self._dependency_baseline_button = QPushButton("Rebase Dependency Baseline", self)
        self._dependency_baseline_button.setAccessibleName("Rebase Protection dependency baseline")
        self._dependency_baseline_button.setAccessibleDescription("Capture the current dependency configuration as the new comparison baseline.")
        self._dependency_baseline_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._dependency_baseline_status = QLabel("Dependency baseline is captured on first Inspector read.", self)
        self._locate_wiring_button = QPushButton("Locate physical wiring in SLD", self)
        self._locate_wiring_button.setAccessibleName("Locate Protection physical wiring in SLD")
        self._locate_wiring_button.setAccessibleDescription("Navigate to the selected relay's exact physical wiring in the SLD workspace.")
        self._locate_wiring_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._locate_wiring_button.setEnabled(False)
        self._locate_wiring_status = QLabel("", self)
        layout = QVBoxLayout(self)
        layout.addWidget(self._element_navigator)
        layout.addWidget(self._add_function_button)
        layout.addWidget(self._label)
        layout.addWidget(self._dependency_baseline_button)
        layout.addWidget(self._dependency_baseline_status)
        layout.addWidget(self._locate_wiring_button)
        layout.addWidget(self._locate_wiring_status)
        layout.addWidget(self._editor_host)
        layout.addWidget(self._apply_button)
        layout.addWidget(self._discard_button)
        layout.addWidget(self._editor_status)
        self._apply_button.clicked.connect(self._apply_settings)
        self._discard_button.clicked.connect(self._discard_changes)
        self._dependency_baseline_button.clicked.connect(self._capture_dependency_baseline)
        self._locate_wiring_button.clicked.connect(
            lambda _checked=False: self._locate_selected_wiring()
        )
        self._selection_bound = False
        self.refresh()

    def bind_selection_manager(self) -> None:
        if self._selection_bound:
            return
        self._selection_manager.selection_state_changed.connect(self._on_selection_changed)
        self._selection_bound = True

    def _on_selection_changed(self, _ids: Any) -> None:
        self.refresh()

    def _create_function_configuration(self) -> None:
        relay_id = self._active_relay_id
        if not relay_id:
            self._editor_status.setText("Select a physical relay before adding a Protection function.")
            return
        try:
            dialog = ProtectionFunctionAuthoringDialog(
                application=self._application,
                relay_id=relay_id,
                parent=self,
            )
            if dialog.exec() != QDialog.DialogCode.Accepted or not dialog.created_element_id:
                return
            self._selection_manager.select_single(
                f"{relay_id}:element:{dialog.created_element_id}:function",
                domain=self._selection_manager.PROTECTION,
            )
        except (KeyError, RuntimeError, TypeError, ValueError) as exc:
            self._editor_status.setText(
                f"Protection function authoring unavailable: {type(exc).__name__}: {exc}"
            )

    def _navigate_to_element(self, index: int) -> None:
        if self._navigator_refreshing or index < 0:
            return
        element_id = self._element_navigator.itemData(index)
        if not element_id or not self._navigator_relay_id:
            return
        # Select the existing canonical canvas function node; no new selection
        # identity or UI-owned Protection object is introduced.
        self._selection_manager.select_single(
            f"{self._navigator_relay_id}:element:{element_id}:function",
            domain=self._selection_manager.PROTECTION,
        )

    def bind_instrumentation_navigator(self, navigator: Any | None) -> None:
        """Bind the composition-root-owned cross-canvas navigation service."""
        if navigator is not None and not callable(
            getattr(navigator, "locate_protection_elements", None)
        ):
            raise TypeError("navigator must expose locate_protection_elements().")
        self._instrumentation_navigator = navigator
        self._update_locate_wiring_state()

    def _update_locate_wiring_state(self) -> None:
        self._locate_wiring_button.setEnabled(
            self._instrumentation_navigator is not None and bool(self._visible_element_ids)
        )
        if not self._visible_element_ids:
            self._locate_wiring_status.setText("")

    def _locate_selected_wiring(self) -> None:
        navigator = self._instrumentation_navigator
        if navigator is None or not self._visible_element_ids:
            return
        result = navigator.locate_protection_elements(self._visible_element_ids)
        self._locate_wiring_status.setText(str(getattr(result, "message", result)))

    def dispose(self) -> None:
        self._instrumentation_navigator = None
        self._visible_element_ids = ()
        self._update_locate_wiring_state()
        if self._selection_bound:
            try:
                self._selection_manager.selection_state_changed.disconnect(self._on_selection_changed)
            except (RuntimeError, TypeError):
                pass
            self._selection_bound = False

    def _clear_editor(self) -> None:
        while self._editor_form.count():
            item = self._editor_form.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._setting_controls.clear()
        self._active_element_id = None
        self._active_relay_id = None
        self._add_function_button.setEnabled(False)
        self._active_setting_snapshot = ()
        self._relay_setting_snapshot = {}
        self._apply_button.setEnabled(False)
        self._discard_button.setEnabled(False)
        self._editor_status.setText("")

    def _discard_changes(self) -> None:
        """Abandon staged edits and reload the latest Application read model."""
        self.refresh()
        self._editor_status.setText("Staged changes discarded; latest Protection configuration reloaded.")

    def _build_settings_editor(self, configuration: Any) -> None:
        self._clear_editor()
        is_ansi67 = str(configuration.function_code).strip().upper() == "67"
        if (not configuration.settings_editable and not is_ansi67) or (not configuration.settings and not is_ansi67):
            self._editor_status.setText(
                "No implemented typed settings contract is available for this function."
            )
            return

        self._active_element_id = str(configuration.element_id)
        self._active_relay_id = str(configuration.relay_id)
        self._add_function_button.setEnabled(True)
        self._active_setting_snapshot = tuple(configuration.settings)
        for setting in configuration.settings:
            label = f"{setting.label} ({setting.unit})" if setting.unit else setting.label
            if setting.choices or setting.choices_by_value:
                control = QComboBox(self._editor_host)
                if setting.choices:
                    control.addItems(list(setting.choices))
                    if setting.value is not None and str(setting.value) in setting.choices:
                        control.setCurrentText(str(setting.value))
                else:
                    control.addItem("Select a curve…")
                self._setting_controls[setting.key] = control
            else:
                control = QLineEdit(
                    "" if setting.value is None else str(setting.value),
                    self._editor_host,
                )
                if setting.datatype == "number":
                    control.setValidator(QDoubleValidator(self._editor_host))
                    control.setPlaceholderText("Enter a finite numeric value")
                else:
                    control.setPlaceholderText("Enter text")
                self._setting_controls[setting.key] = control
            self._editor_form.addRow(label, control)

        if is_ansi67:
            polarization = configuration.unmodeled_settings.get("directional_polarization", {})
            if not isinstance(polarization, dict):
                polarization = dict(polarization) if hasattr(polarization, "items") else {}
            current_phase = QComboBox(self._editor_host)
            current_phase.addItem("Select current phase")
            current_phase.addItems(["A", "B", "C"])
            configured_current = str(polarization.get("current_phase", "")).upper()
            if configured_current in {"A", "B", "C"}:
                current_phase.setCurrentText(configured_current)
            voltage_pair = QComboBox(self._editor_host)
            voltage_pair.addItem("Select voltage pair")

            def update_directional_voltage_pair(phase: str) -> None:
                expected_pair = {"A": "BC", "B": "CA", "C": "AB"}.get(str(phase).strip().upper())
                voltage_pair.blockSignals(True)
                voltage_pair.clear()
                voltage_pair.addItem("Select voltage pair")
                if expected_pair:
                    voltage_pair.addItem(expected_pair)
                    voltage_pair.setCurrentText(expected_pair)
                voltage_pair.blockSignals(False)

            current_phase.currentTextChanged.connect(update_directional_voltage_pair)
            update_directional_voltage_pair(current_phase.currentText())
            characteristic = QComboBox(self._editor_host)
            characteristic.addItem("PHASE_ANGLE_COMPARATOR")
            characteristic.setCurrentText(str(polarization.get("characteristic", "PHASE_ANGLE_COMPARATOR")))
            forward_angle = QLineEdit(str(polarization.get("forward_angle_deg", "")), self._editor_host)
            forward_angle.setValidator(QDoubleValidator(-180.0, 179.999999, 6, self._editor_host))
            forward_angle.setPlaceholderText("Required signed reference angle (-180 to <180)")
            tolerance = QLineEdit(str(polarization.get("operating_tolerance_deg", "")), self._editor_host)
            tolerance.setValidator(QDoubleValidator(0.000001, 89.999999, 6, self._editor_host))
            tolerance.setPlaceholderText("Required angular operating tolerance (0 to <90)")
            self._setting_controls["__directional_current_phase"] = current_phase
            self._setting_controls["__directional_voltage_phase_pair"] = voltage_pair
            self._setting_controls["__directional_characteristic"] = characteristic
            self._setting_controls["__directional_forward_angle"] = forward_angle
            self._setting_controls["__directional_tolerance"] = tolerance
            self._editor_form.addRow("ANSI 67 current phase", current_phase)
            self._editor_form.addRow("ANSI 67 90-degree polarizing pair", voltage_pair)
            self._editor_form.addRow("ANSI 67 characteristic", characteristic)
            self._editor_form.addRow("Forward reference angle (deg)", forward_angle)
            self._editor_form.addRow("Operating tolerance (deg)", tolerance)

        # Curve options depend on the selected characteristic standard.
        for setting in configuration.settings:
            if not setting.choices_by or not setting.choices_by_value:
                continue
            selector = self._setting_controls.get(setting.choices_by)
            dependent = self._setting_controls.get(setting.key)
            if not isinstance(selector, QComboBox) or not isinstance(dependent, QComboBox):
                continue
            current_value = None if setting.value is None else str(setting.value)

            def refresh_choices(
                selected_standard: str,
                *,
                target: Any = dependent,
                definition: Any = setting,
                selected_value: str | None = current_value,
            ) -> None:
                options = tuple(definition.choices_by_value.get(selected_standard, ()))
                target.blockSignals(True)
                target.clear()
                target.addItem("Select a curve…")
                for option in options:
                    target.addItem(option)
                if selected_value in options:
                    target.setCurrentText(selected_value)
                target.blockSignals(False)

            selector.currentTextChanged.connect(refresh_choices)
            refresh_choices(selector.currentText())

        self._apply_button.setText("Apply Function Settings")
        self._apply_button.setEnabled(bool(self._setting_controls))
        self._discard_button.setEnabled(bool(self._setting_controls))

    def _build_physical_relay_editor(self, configuration: Any) -> None:
        self._clear_editor()
        self._active_relay_id = str(configuration.relay_id)
        self._add_function_button.setEnabled(True)
        self._relay_setting_snapshot = {
            "name": str(configuration.name),
            "enabled": bool(configuration.enabled),
            "blocked": bool(configuration.blocked),
            "in_service": bool(configuration.in_service),
        }
        name_control = QLineEdit(self._relay_setting_snapshot["name"], self._editor_host)
        self._setting_controls["name"] = name_control
        self._editor_form.addRow("Relay name", name_control)
        for key, label in (("in_service", "In service"), ("enabled", "Enabled"), ("blocked", "Blocked")):
            control = QCheckBox(self._editor_host)
            control.setChecked(self._relay_setting_snapshot[key])
            self._setting_controls[key] = control
            self._editor_form.addRow(label, control)
        self._apply_button.setText("Apply Physical Relay Configuration")
        self._apply_button.setEnabled(True)
        self._discard_button.setEnabled(True)
        self._editor_status.setText(
            "Only Relay identity and lifecycle flags are editable here. "
            "Plugin-specific settings remain read-only without a typed plugin schema."
        )

    def _apply_physical_relay_settings(self) -> None:
        relay_id = self._active_relay_id
        if not relay_id:
            return
        name_control = self._setting_controls.get("name")
        if not isinstance(name_control, QLineEdit):
            return
        values = {
            "name": name_control.text(),
            "in_service": bool(self._setting_controls["in_service"].isChecked()),
            "enabled": bool(self._setting_controls["enabled"].isChecked()),
            "blocked": bool(self._setting_controls["blocked"].isChecked()),
        }
        try:
            result = self._application.update_physical_relay_configuration(
                relay_id=relay_id, **values
            )
        except Exception as exc:
            self._editor_status.setText(f"Relay configuration update rejected: {exc}")
            return
        if not getattr(result, "success", False):
            self._editor_status.setText(
                getattr(result, "message", "Relay configuration update was rejected.")
            )
            return
        self.refresh()
        self._editor_status.setText(
            getattr(result, "message", "Physical Relay configuration updated.")
        )

    def _apply_settings(self) -> None:
        if self._active_relay_id:
            self._apply_physical_relay_settings()
            return
        if not self._active_element_id:
            return
        updates: dict[str, Any] = {}
        for setting in self._active_setting_snapshot:
            control = self._setting_controls.get(setting.key)
            if isinstance(control, QComboBox):
                value = control.currentText()
                if value.startswith("Select a curve"):
                    value = ""
            elif isinstance(control, QLineEdit):
                value = control.text().strip()
            else:
                continue
            if not value:
                if setting.required or setting.choices_by:
                    self._editor_status.setText(
                        f"Select or enter a value for {setting.label}."
                    )
                    return
                continue
            if setting.datatype == "number" and not setting.choices and not setting.choices_by_value:
                try:
                    numeric_value = float(value)
                except (TypeError, ValueError):
                    self._editor_status.setText(f"{setting.label} must be a valid number.")
                    return
                if not math.isfinite(numeric_value):
                    self._editor_status.setText(f"{setting.label} must be finite.")
                    return
                updates[setting.key] = numeric_value
            else:
                updates[setting.key] = value

        current_phase_control = self._setting_controls.get("__directional_current_phase")
        voltage_pair_control = self._setting_controls.get("__directional_voltage_phase_pair")
        characteristic_control = self._setting_controls.get("__directional_characteristic")
        forward_angle_control = self._setting_controls.get("__directional_forward_angle")
        tolerance_control = self._setting_controls.get("__directional_tolerance")
        if all(isinstance(control, QComboBox) for control in (current_phase_control, voltage_pair_control, characteristic_control)):
            expected_pair = {"A": "BC", "B": "CA", "C": "AB"}.get(current_phase_control.currentText())
            if current_phase_control.currentText() not in {"A", "B", "C"} or voltage_pair_control.currentText() != expected_pair:
                self._editor_status.setText("ANSI 67 uses 90-degree cross-phase polarization: A-BC, B-CA, C-AB.")
                return
            try:
                forward_angle_value = float(forward_angle_control.text().strip())
                tolerance_value = float(tolerance_control.text().strip())
            except (AttributeError, TypeError, ValueError):
                self._editor_status.setText("Enter a forward reference angle and operating tolerance.")
                return
            if not math.isfinite(forward_angle_value) or not -180.0 <= forward_angle_value < 180.0:
                self._editor_status.setText("Forward reference angle must be finite and in [-180, 180).")
                return
            if not math.isfinite(tolerance_value) or not 0.0 < tolerance_value < 90.0:
                self._editor_status.setText("Operating tolerance must be greater than 0 and less than 90 degrees.")
                return
            updates["directional_polarization"] = {
                "schema": 2,
                "current_phase": current_phase_control.currentText(),
                "voltage_phase_pair": voltage_pair_control.currentText(),
                "characteristic": characteristic_control.currentText(),
                "forward_angle_deg": forward_angle_value,
                "operating_tolerance_deg": tolerance_value,
            }

        try:
            result = self._application.update_protection_function_settings(
                element_id=self._active_element_id,
                settings=updates,
            )
        except Exception as exc:
            self._editor_status.setText(f"Settings update rejected: {exc}")
            return
        if not getattr(result, "success", False):
            self._editor_status.setText(
                getattr(result, "message", "Protection settings update was rejected.")
            )
            return
        self.refresh()
        self._editor_status.setText(
            getattr(result, "message", "Protection function settings updated.")
        )

    def _capture_dependency_baseline(self) -> None:
        """Explicitly rebase session-local dependency comparison to current project state."""
        reader = getattr(self._application, "read_protection_dependency_registry", None)
        if not callable(reader):
            self._dependency_baseline_status.setText("Dependency baseline unavailable: Application read contract is not exposed.")
            return
        try:
            self._dependency_baseline_registry = reader()
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            self._dependency_baseline_status.setText(f"Dependency baseline unavailable: {type(exc).__name__}: {exc}")
            return
        self._dependency_baseline_status.setText(
            f"Baseline captured for project {self._dependency_baseline_registry.project_id}, "
            f"activation {self._dependency_baseline_registry.activation_generation}."
        )

    def _dependency_integrity_lines(
        self, configurations: tuple[Any, ...]
    ) -> list[str]:
        """Render current integrity and baseline-relative dependency changes."""
        if not configurations:
            return []
        reader = getattr(self._application, "read_protection_dependency_registry", None)
        comparator = getattr(self._application, "read_protection_dependency_changes", None)
        if not callable(reader):
            return ["Protection Dependency Integrity", "  NOT EXPOSED — Application dependency snapshot is unavailable."]
        try:
            if self._dependency_baseline_registry is None:
                self._dependency_baseline_registry = reader()
            if callable(comparator):
                registry, changes = comparator(self._dependency_baseline_registry)
            else:
                registry = reader()
                changes = ()
        except ValueError as exc:
            # A new project activation is not comparable with the old baseline.
            try:
                registry = reader()
            except (AttributeError, RuntimeError, TypeError, ValueError) as read_exc:
                return ["Protection Dependency Integrity", f"  UNAVAILABLE — {type(read_exc).__name__}: {read_exc}"]
            self._dependency_baseline_registry = registry
            changes = ()
            self._dependency_baseline_status.setText(
                "Project activation changed; dependency baseline was reset to the new activation."
            )
        except (AttributeError, RuntimeError, TypeError) as exc:
            return ["Protection Dependency Integrity", f"  UNAVAILABLE — {type(exc).__name__}: {exc}"]

        lines = [
            "Protection Dependency Integrity (Application snapshot)",
            f"  Project: {registry.project_id}",
            f"  Activation Generation: {registry.activation_generation}",
            f"  Registry: {'COMPLETE' if registry.complete else 'INCOMPLETE'}",
            "  Comparison: Inspector session baseline",
        ]
        impact_keys: set[tuple[str, str]] = set()
        for configuration in configurations:
            element_id = str(configuration.element_id)
            lines.append(f"  Element {element_id} / ANSI {configuration.function_code}")
            try:
                descriptor = registry.descriptor_for(element_id)
            except (AttributeError, KeyError, TypeError):
                lines.append("    Descriptor: NOT AVAILABLE")
                continue
            lines.append(f"    Dependency Integrity: {'COMPLETE' if descriptor.complete else 'INCOMPLETE'}")
            for dependency in descriptor.dependencies:
                key = (dependency.kind, dependency.identity)
                impact_keys.add(key)
                consumers = registry.consumers_for(*key)
                lines.append(
                    f"      {dependency.kind}: {dependency.identity} "
                    f"(consumers: {', '.join(consumers) if consumers else 'none'})"
                )
            if descriptor.diagnostics:
                lines.append("    Dependency Diagnostics:")
                lines.extend(f"      - {item}" for item in descriptor.diagnostics)

        lines.append("Dependency Change Impact")
        if not changes:
            lines.append("  No dependency fingerprint changes detected against the Inspector session baseline.")
        for change in changes:
            lines.append(f"  {change.change_type}: {change.kind}:{change.identity}")
            if not change.affected_element_ids:
                lines.append("    No Protection consumers in either snapshot.")
            for consumer_id in change.affected_element_ids:
                try:
                    consumer = registry.descriptor_for(consumer_id)
                    state = "COMPLETE" if consumer.complete else "INCOMPLETE"
                    function_code = consumer.function_code
                except (AttributeError, KeyError, TypeError):
                    state, function_code = "REMOVED / NOT PRESENT", "unknown"
                lines.append(f"    Affected: {consumer_id} / ANSI {function_code} — {state}")

        lines.append("Dependency Consumer Impact (current registry)")
        for kind, identity in sorted(impact_keys):
            consumers = registry.consumers_for(kind, identity)
            lines.append(f"  {kind}: {identity} — {len(consumers)} consumer(s)")
            for consumer_id in consumers:
                consumer = registry.descriptor_for(consumer_id)
                lines.append(f"    {consumer_id} / ANSI {consumer.function_code} — {'COMPLETE' if consumer.complete else 'INCOMPLETE'}")
        if registry.diagnostics:
            lines.append("  Registry Diagnostics:")
            lines.extend(f"    - {item}" for item in registry.diagnostics)
        lines.append(
            "  Change scope: fingerprint differences against the Inspector session baseline. "
            "This does not automatically revalidate Protection decisions or establish live-sample freshness / trip-dispatch readiness."
        )
        return lines

    def refresh(self) -> None:
        self._clear_editor()
        self._locate_wiring_status.setText("")
        self._visible_element_ids = ()
        self._update_locate_wiring_state()
        selected = self._selection_manager.get_selected_ids(domain=self._selection_manager.PROTECTION)
        if not selected:
            self._label.setText("Select a relay or a specific Protection function element.")
            self._update_locate_wiring_state()
            return
        object_id = str(selected[0])
        project_scope = _active_protection_project_scope(self._application)
        if project_scope is None:
            self._label.setText("No active project; Protection details are unavailable.")
            self._update_locate_wiring_state()
            return
        try:
            protection = self._application.read_protection()
            configurations = self._application.read_protection_function_configurations()
        except RuntimeError:
            self._label.setText("Protection read boundary unavailable.")
            self._update_locate_wiring_state()
            return
        if _active_protection_project_scope(self._application) != project_scope:
            self._label.setText("Project activation changed during refresh; Protection details withheld.")
            self._update_locate_wiring_state()
            return
        relay_id = object_id.split(":", 1)[0]
        relay = next((item for item in protection.relays if str(item.object_id) == relay_id), None)
        if relay is None:
            self._label.setText(f"Protection presentation object: {object_id}")
            self._update_locate_wiring_state()
            return

        relay_configurations = tuple(
            sorted(
                (item for item in configurations if str(item.relay_id) == relay_id),
                key=lambda item: str(item.element_id),
            )
        )
        self._navigator_relay_id = relay_id
        self._navigator_refreshing = True
        self._element_navigator.blockSignals(True)
        self._element_navigator.clear()
        self._element_navigator.addItem("Relay overview", None)
        for item in relay_configurations:
            self._element_navigator.addItem(
                f"ANSI {item.function_code} · {item.element_id}", str(item.element_id)
            )
        self._element_navigator.setCurrentIndex(0)
        self._element_navigator.blockSignals(False)
        self._navigator_refreshing = False
        selected_configuration = next(
            (
                item for item in relay_configurations
                if object_id.startswith(f"{relay_id}:element:{item.element_id}:")
            ),
            None,
        )
        if selected_configuration is not None:
            self._navigator_refreshing = True
            self._element_navigator.setCurrentIndex(
                self._element_navigator.findData(str(selected_configuration.element_id))
            )
            self._navigator_refreshing = False
        visible_configurations = (
            (selected_configuration,)
            if selected_configuration is not None
            else relay_configurations
        )
        self._visible_element_ids = tuple(
            str(configuration.element_id) for configuration in visible_configurations
        )
        self._update_locate_wiring_state()
        decision_by_element = {
            str(item.element_id): item
            for item in getattr(relay, "element_decisions", ())
            if str(item.relay_id) == relay_id
        }
        legacy_decision = getattr(relay, "decision", None)
        if (
            not decision_by_element
            and len(relay_configurations) == 1
            and legacy_decision is not None
            and str(getattr(legacy_decision, "element_id", "")) == str(relay_configurations[0].element_id)
        ):
            decision_by_element[str(relay_configurations[0].element_id)] = legacy_decision

        physical_state = (
            "DISABLED" if not bool(getattr(relay, "enabled", True))
            else "BLOCKED" if bool(getattr(relay, "blocked", False))
            else "TRIPPED" if bool(getattr(relay, "tripped", False))
            else "PICKED UP" if bool(getattr(relay, "picked_up", False))
            else "NO ACTIVE DEVICE STATE"
        )
        try:
            physical_configuration = self._application.read_physical_relay_configuration(relay_id)
        except (RuntimeError, KeyError):
            self._visible_element_ids = ()
            self._label.setText("Physical Relay configuration is no longer available; refresh the selection.")
            self._update_locate_wiring_state()
            return
        lifecycle = self._application.project_lifecycle
        project_context = lifecycle.context
        project_id = str(project_context.project_id) if project_context is not None else "unavailable"
        activation_generation = int(lifecycle.activation_generation)
        lines = [
            "ENGINEERING CONTEXT",
            f"  Project: {project_id} · Activation: {activation_generation}",
            f"  Selected view: {selected_configuration.element_id if selected_configuration is not None else 'Relay overview'}",
            "RELAY IDENTITY & CONFIGURATION",
            "Identity", f"  {relay.object_id}",
            "Relay", f"  {physical_configuration.name} ({physical_configuration.relay_type})",
            "Physical Relay Function Label", f"  {relay.function_type}",
            "Plugin", f"  {physical_configuration.plugin_id or 'n/a'}",
            "Physical Relay Settings (read-only)", f"  {dict(physical_configuration.settings)}",
            f"  {physical_configuration.settings_editability_reason}",
            "Configured Protection Elements", f"  {len(relay_configurations)}",
            "Physical Relay Inputs", f"  {len(relay.input_channel_bindings)}",
            "Physical Relay State", f"  {physical_state}",
            "In Service", f"  {physical_configuration.in_service}",
            "Enabled", f"  {physical_configuration.enabled}",
            "Blocked", f"  {physical_configuration.blocked}",
        ]
        # Read persisted binding and audit evidence through Application only.
        inspector_scope = (
            (project_id, activation_generation)
            if lifecycle.has_project and lifecycle.state == "ACTIVE" and project_context is not None
            else None
        )
        persisted_bindings: tuple[Any, ...] = ()
        audit_records: tuple[Any, ...] = ()
        latest_cycle_id: str | None = None
        if inspector_scope is None:
            lines.append("Inspection evidence unavailable: no active project activation.")
        else:
            try:
                persisted_bindings = tuple(self._application.read_protection_measurement_bindings())
            except (AttributeError, RuntimeError, TypeError):
                lines.append("Measurement provenance: unavailable from the Application read model.")
            try:
                recent_audit = self._application.read_protection_execution_audit(
                    project_id=project_id, limit=500
                )
                if recent_audit:
                    latest_cycle_id = str(recent_audit[0].cycle_id)
                    audit_records = tuple(self._application.read_protection_execution_audit_cycle(
                        project_id=project_id, cycle_id=latest_cycle_id
                    ))
            except (AttributeError, RuntimeError, TypeError, ValueError):
                audit_records = ()
            current_lifecycle = self._application.project_lifecycle
            current_context = current_lifecycle.context
            current_scope = (
                (str(current_context.project_id), int(current_lifecycle.activation_generation))
                if current_lifecycle.has_project and current_lifecycle.state == "ACTIVE" and current_context is not None
                else None
            )
            if current_scope != inspector_scope:
                persisted_bindings = ()
                audit_records = ()
                latest_cycle_id = None
                lines.append("Inspection evidence withheld: active project changed during read.")

        if selected_configuration is None and audit_records:
            relay_rows = tuple(
                record for record in audit_records
                if str(getattr(record, "relay_id", "") or "") == relay_id
            )
            relay_command_ids = {
                str(record.command_id) for record in relay_rows
                if getattr(record, "command_id", None)
            }
            relay_rows += tuple(
                record for record in audit_records
                if str(getattr(record, "record_type", "")) == "FIELD_FEEDBACK"
                and str(getattr(record, "command_id", "")) in relay_command_ids
                and record not in relay_rows
            )
            relay_rows = tuple(sorted(relay_rows, key=lambda record: int(record.sequence)))
            lines.append("RELAY-WIDE EXECUTION AUDIT · DURABLE APPEND ORDER")
            cycle_rows = tuple(
                record for record in audit_records
                if str(getattr(record, "record_type", "")) in {"CYCLE_STARTED", "CYCLE_COMPLETED"}
            )
            for record in sorted(cycle_rows, key=lambda item: int(item.sequence)):
                payload = record.payload or {}
                metadata = payload.get("metadata") or {}
                lines.append(
                    f"  #{record.sequence} {record.record_type} · {record.status or 'n/a'} "
                    f"· recorded {record.recorded_at} · cycle {record.cycle_id}"
                )
                if metadata:
                    lines.append("    Cycle metadata: " + str(dict(metadata))[:350])
            if relay_rows:
                for record in relay_rows[-40:]:
                    identity = (
                        f" · element {record.element_id}" if record.element_id else ""
                    )
                    if record.command_id:
                        identity += f" · command {record.command_id}"
                    if record.target_type or record.target_id:
                        identity += f" · target {record.target_type or 'n/a'}:{record.target_id or 'n/a'}"
                    lines.append(
                        f"  #{record.sequence} {record.record_type} · {record.status or 'n/a'}"
                        f" · {record.recorded_at}{identity}"
                    )
                    if record.record_type == "FIELD_FEEDBACK":
                        payload = record.payload or {}
                        lines.append(
                            "    Feedback " + str(payload.get("delivery_status", "n/a"))
                            + " · acknowledgement " + str(payload.get("acknowledgement_status", "n/a"))
                            + " · quality " + str(payload.get("quality_status", "n/a"))
                            + " · authenticity " + str(payload.get("authenticity_status", "n/a"))
                        )
            else:
                lines.append("  No durable audit rows are associated with this Relay in the latest cycle.")

        lines.extend(self._dependency_integrity_lines(visible_configurations))
        for configuration in visible_configurations:
            element_id = str(configuration.element_id)
            lines.extend([
                f"Protection Element: {element_id}",
                f"  ANSI Function: {configuration.function_code}",
                f"  Input / Measurement Bindings: {dict(configuration.input_channel_ids)}",
                f"  Residual Current Source Configuration: {dict(configuration.residual_current_input) if configuration.residual_current_input is not None else 'n/a'}",
                f"  Settings: {', '.join(f'{item.label} ({item.key}) = {item.value!r} {item.unit}' for item in configuration.settings) or 'No typed settings metadata'}",
                f"  Unmodelled Settings (read-only): {dict(configuration.unmodeled_settings)}",
                f"  Enabled: {configuration.enabled}",
                f"  Blocked: {configuration.blocked}",
            ])
            try:
                specification = get_protection_function(configuration.function_code)
                lines.append(f"  Implementation Status: {specification.status.value}")
                if specification.input_contract is not None and not specification.input_contract.supported:
                    lines.append(
                        f"  Input Contract: FAIL-CLOSED — {specification.input_contract.unsupported_reason}"
                    )
            except (KeyError, TypeError, ValueError):
                lines.append("  Implementation Status: catalogue entry unavailable")

            decision = decision_by_element.get(element_id)
            if decision is None:
                if not bool(getattr(configuration, "enabled", True)):
                    lines.append("  Decision: DISABLED — this element was not evaluated.")
                else:
                    lines.append("  Decision: No evaluated ProtectionDecision is available for this element.")
            else:
                lines.extend([
                    f"  Decision: {ProtectionGraphicsSurface._decision_text(decision)}",
                    f"  Pickup: {decision.pickup}",
                    f"  Operate: {decision.operate}",
                    f"  Trip Request: {decision.trip_request}",
                    f"  Valid: {decision.valid}",
                    f"  Reason: {decision.reason or 'n/a'}",
                    f"  Operating Time: {decision.operating_time if decision.operating_time is not None else 'n/a'}",
                    f"  Timestamp: {decision.timestamp if decision.timestamp is not None else 'n/a'}",
                ])

            element_bindings = tuple(
                binding for binding in persisted_bindings
                if str(getattr(binding, "protection_element_id", "")) == element_id
            )
            lines.append("  MEASUREMENT INPUT PROVENANCE")
            if element_bindings:
                for binding in element_bindings:
                    lines.append(
                        f"    {binding.relay_input_id} ← {binding.measurement_type} "
                        f"{binding.result_quantity} · instrument {binding.instrument_id} "
                        f"ratio {binding.instrument_ratio} · channel {binding.channel_id} "
                        f"· phase {binding.phase_or_sequence} · source {binding.source_equipment_id} "
                        f"({binding.electrical_side})"
                    )
            else:
                lines.append("    No persisted physical measurement binding is associated with this element.")

            # Audit rows carry a durable append sequence. Display that order
            # verbatim; do not infer a relay operating sequence from decisions.
            element_rows = tuple(
                record for record in audit_records
                if str(getattr(record, "element_id", "") or "") == element_id
            )
            element_command_ids = {
                str(record.command_id) for record in element_rows
                if getattr(record, "command_id", None)
            }
            element_rows += tuple(
                record for record in audit_records
                if str(getattr(record, "record_type", "")) == "FIELD_FEEDBACK"
                and str(getattr(record, "command_id", "")) in element_command_ids
                and record not in element_rows
            )
            element_rows = tuple(sorted(element_rows, key=lambda record: int(record.sequence)))
            lines.append("  DURABLE EXECUTION AUDIT")
            if element_rows:
                lines.append(f"    Latest cycle: {latest_cycle_id or 'n/a'} · append order (not inferred operation order):")
                for record in element_rows[-20:]:
                    detail = (
                        f" · target {record.target_type or 'n/a'}:{record.target_id or 'n/a'}"
                        if record.target_type or record.target_id else ""
                    )
                    if record.command_id:
                        detail += f" · command {record.command_id}"
                    lines.append(
                        f"    #{record.sequence} {record.record_type} · {record.status or 'n/a'} "
                        f"· occurred {record.occurred_at:g} [{record.timestamp_domain}] "
                        f"· recorded {record.recorded_at}{detail}"
                    )
                    payload = record.payload or {}
                    if record.record_type == "ELEMENT_CYCLE_OUTCOME":
                        lines.append(
                            "      Configuration revision "
                            + str(payload.get("configuration_revision", "n/a"))
                            + " · evaluation time "
                            + str(payload.get("evaluation_time", "n/a"))
                        )
                    if record.record_type == "FIELD_FEEDBACK":
                        lines.append(
                            "      Feedback source " + str(payload.get("source_id", "n/a"))
                            + " · delivery " + str(payload.get("delivery_status", "n/a"))
                            + " · acknowledgement " + str(payload.get("acknowledgement_status", "n/a"))
                            + " · quality " + str(payload.get("quality_status", "n/a"))
                            + " · authenticity " + str(payload.get("authenticity_status", "n/a"))
                        )
                    elif record.record_type == "OUTCOME":
                        result = payload.get("application_result") or {}
                        postcondition = payload.get("postcondition") or {}
                        lines.append(
                            "      Core observation " + str(payload.get("core_state_observation", "n/a"))
                            + " · physical acknowledgement "
                            + str(payload.get("physical_acknowledgement", "unknown/unavailable"))
                        )
                        if result:
                            lines.append(
                                "      Application result "
                                + str(result.get("success", "n/a")) + " · "
                                + str(result.get("message", ""))[:240]
                            )
                        if postcondition:
                            lines.append(
                                "      Postcondition " + str(postcondition.get("status", "n/a"))
                                + " · expected " + str(postcondition.get("expected_state", "n/a"))
                                + " · observed " + str(postcondition.get("observed_state", "n/a"))
                            )
                    diagnostics = tuple(payload.get("diagnostics", ()))
                    if diagnostics:
                        lines.append("      " + "; ".join(str(value) for value in diagnostics if value)[:350])
            else:
                lines.append("    No durable per-element execution audit rows are available in the latest cycle.")

        if not relay_configurations:
            lines.extend([
                "Commissioning Status",
                "  NOT COMMISSIONED — no ProtectionFunctionConfiguration is associated with this Relay.",
                "  Protection evaluation is not implied by the physical Relay function label or its settings.",
            ])

        lines.append("Physical Wiring Provenance")
        provenance_owner_ids = tuple(
            str(configuration.element_id) for configuration in visible_configurations
        )
        if provenance_owner_ids:
            lines.extend(
                f"  {line}"
                for line in instrumentation_wiring_provenance_lines(
                    self._application,
                    endpoint_kind="PROTECTION_INPUT",
                    owner_ids=provenance_owner_ids,
                )
            )
        else:
            lines.append("  No configured Protection input endpoints for this Relay.")
        self._label.setText("\n".join(lines))
        if selected_configuration is not None:
            self._build_settings_editor(selected_configuration)
        elif object_id == relay_id:
            self._build_physical_relay_editor(physical_configuration)


class ProtectionToolbar(QToolBar):
    """Canonical Protection tool activation surface."""

    def __init__(self, interaction: ProtectionInteractionController, *, on_fit: Any = None, on_diagnostics: Any = None, parent: QWidget | None = None) -> None:
        super().__init__("Protection Engineering", parent)
        self._actions: dict[str, QAction] = {}
        self._on_fit = on_fit
        self._on_diagnostics = on_diagnostics
        for tool_id, text in (
            ("select", "Select"),
            ("connect_measurement", "Connect Measurement"),
            ("inspect", "Inspect"),
            ("fit", "Fit"),
            ("diagnostics", "Diagnostics"),
        ):
            action = self.addAction(text)
            action.setCheckable(tool_id in {"select", "connect_measurement", "inspect"})
            if tool_id in {"select", "connect_measurement", "inspect"}:
                action.triggered.connect(lambda _checked=False, value=tool_id: interaction.activate(value))
            elif tool_id == "fit" and callable(on_fit):
                action.triggered.connect(lambda _checked=False: on_fit())
            elif tool_id == "diagnostics" and callable(on_diagnostics):
                action.triggered.connect(lambda _checked=False: on_diagnostics())
            self._actions[tool_id] = action
        self._actions["select"].setChecked(True)

    def set_active(self, tool_id: str) -> None:
        for key, action in self._actions.items():
            action.setChecked(key == tool_id)


def _study_event_matches_active_project(application: Any, payload: Any) -> bool:
    """Reject lifecycle events emitted by a different project activation."""
    if not hasattr(payload, "get"):
        return False
    project_id = payload.get("project_id")
    generation = payload.get("activation_generation")
    if (
        not isinstance(project_id, str)
        or not project_id.strip()
        or isinstance(generation, bool)
        or not isinstance(generation, int)
        or generation <= 0
    ):
        return False
    try:
        lifecycle = application.project_lifecycle
        context = lifecycle.context
        live_project_id = getattr(context, "project_id", None)
        live_generation = lifecycle.activation_generation
        active = (
            lifecycle.state == "ACTIVE"
            and lifecycle.has_project
            and context is not None
        )
        return bool(
            active
            and isinstance(live_project_id, str)
            and project_id.strip() == live_project_id.strip()
            and isinstance(live_generation, int)
            and not isinstance(live_generation, bool)
            and live_generation > 0
            and generation == live_generation
        )
    except (AttributeError, RuntimeError, TypeError, ValueError):
        return False


class ProtectionWorkspace(QWidget):
    # Application events remain headless; this UI-owned signal is the only
    # boundary that transfers worker-published study events to Qt's thread.
    _queued_study_event = Signal(object)
    _queued_application_event = Signal(object)
    workspace_id = "protection"
    _EVENT_TYPES = (
        ElementCreated, ElementRemoved, ElementUpdated, NetworkChanged,
        ProtectionChanged, MeasurementChannelChanged, InstrumentationWiringChanged, TopologyChanged, NetworkCommitted,
        ProjectLoaded, ProjectClosed,
        StudyStarted, StudyCompleted, StudyFailed, StudyCancelled,
    )

    def __init__(self, *, application: Any, selection_manager: SelectionManager | None = None,
                 parent: QWidget | None = None, auto_subscribe: bool = True) -> None:
        super().__init__(parent)
        if application is None:
            raise ValueError("application is required.")
        if selection_manager is None:
            raise ValueError("ProtectionWorkspace requires the canonical SelectionManager.")
        self._application = application
        self._selection_manager = selection_manager
        self._disposed = False
        self._owner_thread_id = get_ident()
        self._queued_application_event.connect(
            self._apply_queued_application_event,
            Qt.ConnectionType.QueuedConnection,
        )
        self._study_event_lock = Lock()
        # Sequence state is activation-scoped: a reused Study Case ID in a
        # reopened/replaced project must not inherit the prior event clock.
        self._study_event_sequences: dict[tuple[str, int, str], int] = {}
        self._applied_study_event_sequences: dict[tuple[str, int, str], int] = {}
        self._queued_study_event.connect(
            self._apply_queued_study_event,
            Qt.ConnectionType.QueuedConnection,
        )
        self._state_machine = CanvasStateMachine(workspace_id=self.workspace_id)
        self._adapter = CanvasInteractionAdapter(workspace_id=self.workspace_id, discipline=self.workspace_id)
        self._interaction = ProtectionInteractionController(
            application=application,
            selection_manager=selection_manager,
            adapter=self._adapter,
        )
        existing = getattr(application, "protection_presentation", None)
        self._presentation = (
            existing if isinstance(existing, ProtectionPresentationDocument)
            else ProtectionPresentationDocument.from_dict(existing)
            if isinstance(existing, dict) else ProtectionPresentationDocument()
        )
        application.protection_presentation = self._presentation
        self._explorer = ProtectionExplorer(application, selection_manager, self)
        self._canvas = ProtectionGraphicsSurface(
            application=application,
            selection_manager=selection_manager,
            adapter=self._adapter,
            interaction=self._interaction,
            presentation=self._presentation,
            parent=self,
        )
        self._inspector = ProtectionInspector(application=application, selection_manager=selection_manager, parent=self)
        self._diagnostics = ProtectionDiagnosticsPanel(
            application=application,
            selection_manager=selection_manager,
            parent=self,
        )
        self._status = ProtectionStatusPanel(
            application=application, selection_manager=selection_manager, parent=self
        )

        # Engineer-facing navigation exposes the canonical function catalogue
        # alongside live relay objects; analysis remains a read-only projection.
        self._explorer_tabs = QTabWidget(self)
        self._explorer_tabs.setAccessibleName("Protection explorer views")
        self._explorer_tabs.setAccessibleDescription("Switch between the relay inventory and the canonical ANSI function catalogue.")
        self._explorer_tabs.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._explorer_tabs.tabBar().setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._explorer_tabs.addTab(self._explorer, "Relays")
        self._function_catalog = ProtectionFunctionCatalogPanel(self)
        self._explorer_tabs.addTab(self._function_catalog, "ANSI Catalogue")

        self._inspector_tabs = QTabWidget(self)
        self._inspector_tabs.setAccessibleName("Protection inspector views")
        self._inspector_tabs.setAccessibleDescription("Switch between relay details, measurement bindings, TCC, analysis coverage and coordination study.")
        self._inspector_tabs.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._inspector_tabs.tabBar().setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._inspector_tabs.addTab(self._inspector, "Relay Details")
        self._binding_editor = ProtectionMeasurementBindingEditor(
            application=application, parent=self
        )
        self._inspector_tabs.addTab(self._binding_editor, "Measurement Bindings")
        self._tcc_panel = ProtectionTCCPanel(
            application=application, selection_manager=selection_manager, parent=self
        )
        self._inspector_tabs.addTab(self._tcc_panel, "TCC")
        self._analysis_coverage = ProtectionAnalysisCoveragePanel(self)
        self._inspector_tabs.addTab(self._analysis_coverage, "Analysis Coverage")
        self._coordination_study = ProtectionCoordinationStudyPanel(
            application=application, parent=self
        )
        self._inspector_tabs.addTab(self._coordination_study, "Coordination Study")

        self._toolbar = ProtectionToolbar(
            self._interaction,
            on_fit=self._canvas.fit_to_content,
            on_diagnostics=self._canvas.show_diagnostics,
            parent=self,
        )
        self._subscriptions: list[tuple[Any, Any]] = []
        self._dispose_pending_steps: list[tuple[str, Any]] | None = None
        self._toolbar.setVisible(False)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._canvas, 1)
        self._canvas.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._explorer.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._inspector.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._diagnostics.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._status.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        focus_sequence = (self._explorer_tabs, self._canvas, self._inspector_tabs, self._diagnostics, self._status)
        for previous, current in zip(focus_sequence, focus_sequence[1:]):
            QWidget.setTabOrder(previous, current)
        # Realize initial read models before external observer acquisition.
        self.refresh()
        if not isinstance(auto_subscribe, bool):
            raise TypeError("auto_subscribe must be bool.")
        if auto_subscribe:
            self.subscribe()

    def subscribe(self) -> None:
        """Acquire child signal and Application observers after owner registration."""
        if self._disposed:
            raise RuntimeError("A disposed ProtectionWorkspace cannot subscribe.")
        if self._subscriptions:
            return
        try:
            self._canvas.bind_selection_manager()
            self._explorer.bind_selection_manager()
            self._inspector.bind_selection_manager()
            for event_type in self._EVENT_TYPES:
                # Track attempted ownership before acquisition so partial
                # subscribe failures are included in retryable disposal.
                self._subscriptions.append((event_type, self._on_application_event))
                self._application.event_bus.subscribe(event_type, self._on_application_event)
        except BaseException as exc:
            try:
                self.dispose()
            except BaseException as cleanup_exc:
                raise BaseExceptionGroup(
                    "ProtectionWorkspace subscription acquisition and rollback failed.",
                    [exc, cleanup_exc],
                ) from exc
            raise

    def bind_diagnostic_sink(self, sink: Any) -> None:
        """Mirror current Protection diagnostics into the shared Messages projection."""
        self._diagnostics.bind_diagnostic_sink(sink)

    def navigate_diagnostic_target(self, target: dict[str, Any]) -> bool:
        """Resolve a shared Messages target and restore focus to the selected Protection canvas item."""
        if not self._diagnostics.navigate_target(target):
            return False
        self._canvas.setFocus()
        return True

    def bind_diagnostic_navigation_router(self, router: Any) -> None:
        """Route Protection diagnostic activation through the shared shell boundary."""
        self._diagnostics.bind_diagnostic_navigation_router(router)

    @property
    def selection_manager(self) -> SelectionManager:
        return self._selection_manager

    @property
    def active_tool_id(self) -> str:
        return self._interaction.active_tool

    def activate_tool_id(self, tool_id: str) -> None:
        """Activate a Protection tool by its canonical ToolDefinition ID."""
        normalized = str(tool_id).strip().lower().replace(" ", "_")
        self._interaction.activate(normalized)
        if normalized == "fit":
            self._canvas.fit_to_content()
        elif normalized == "diagnostics":
            self._canvas.show_diagnostics()
        self._toolbar.set_active(self._interaction.active_tool)

    @property
    def editor_canvas(self) -> QWidget:
        return self._canvas

    @property
    def editor_explorer(self) -> QWidget:
        return self._explorer_tabs

    @property
    def editor_inspector(self) -> QWidget:
        return self._inspector_tabs

    @property
    def editor_diagnostics(self) -> QWidget:
        return self._diagnostics

    @property
    def editor_status(self) -> QWidget:
        return self._status

    def bind_instrumentation_navigator(self, navigator: Any | None) -> None:
        """Bind the shared Application-backed SLD wiring navigator."""
        self._inspector.bind_instrumentation_navigator(navigator)

    @property
    def canvas_state(self):
        return self._state_machine.state

    @property
    def presentation(self) -> ProtectionPresentationDocument:
        return self._presentation

    def refresh(self) -> None:
        self._explorer.refresh()
        self._canvas.refresh()
        self._inspector.refresh()
        self._binding_editor.refresh()
        self._function_catalog.refresh()
        self._tcc_panel.refresh()
        self._analysis_coverage.refresh()
        self._coordination_study.refresh()
        self._diagnostics.refresh()
        self._status.refresh()
        self._toolbar.set_active(self._interaction.active_tool)

    def _on_application_event(self, event: Any) -> None:
        """Receive Application events without touching widgets on worker threads."""
        if self._disposed:
            return
        if isinstance(event, (StudyStarted, StudyCompleted, StudyFailed, StudyCancelled)):
            # Assign a per-study sequence before queueing. This prevents an
            # older start from being applied after a newer terminal event even
            # if publishers race from different worker threads.
            payload = getattr(event, "payload", {})
            study_id = str(payload.get("study_id", "")).strip() if hasattr(payload, "get") else ""
            if not study_id:
                return
            project_id, activation_generation = self._capture_project_activation()
            if project_id is None or activation_generation <= 0:
                return
            event_project_id = payload.get("project_id") if hasattr(payload, "get") else None
            event_generation = payload.get("activation_generation") if hasattr(payload, "get") else None
            try:
                if (
                    event_project_id is None
                    or str(event_project_id) != project_id
                    or int(event_generation) != activation_generation
                ):
                    return
            except (TypeError, ValueError):
                return
            sequence_key = (project_id, activation_generation, study_id)
            with self._study_event_lock:
                sequence = self._study_event_sequences.get(sequence_key, 0) + 1
                self._study_event_sequences[sequence_key] = sequence
            # Carry the ingress activation across Qt's queued delivery boundary;
            # the receiver rechecks it before changing any workspace projection.
            self._queued_study_event.emit((
                event, study_id, sequence, project_id, activation_generation
            ))
            return
        if get_ident() == self._owner_thread_id:
            self._apply_application_event(event)
        else:
            project_id, activation_generation = self._capture_project_activation()
            self._queued_application_event.emit(
                (event, project_id, activation_generation)
            )

    def _capture_project_activation(self) -> tuple[str | None, int]:
        """Capture the Application project identity at the event ingress boundary."""
        try:
            lifecycle = self._application.project_lifecycle
            context = lifecycle.context
            generation = lifecycle.activation_generation
            if (
                isinstance(generation, bool)
                or not isinstance(generation, int)
                or generation < 0
            ):
                return None, -1
            if (
                lifecycle.state == "ACTIVE"
                and lifecycle.has_project
                and context is not None
            ):
                project_id = getattr(context, "project_id", None)
                if not isinstance(project_id, str) or not project_id.strip() or generation <= 0:
                    return None, -1
                return project_id.strip(), generation
            return None, generation
        except (AttributeError, RuntimeError, TypeError, ValueError):
            return None, -1

    def _project_closed_matches_current_activation(self, event: Any) -> bool:
        """Accept only the close event for the immediately preceding activation.

        ProjectClosed is published after ProjectLifecycleService advances to its
        projectless generation. Its payload therefore names the outgoing
        activation (N), while the current NO_PROJECT lifecycle is generation
        N+1. A delayed close from any earlier activation must be inert.
        """
        payload = getattr(event, "payload", {})
        if not hasattr(payload, "get"):
            return False
        project_id = payload.get("project_id")
        closed_generation = payload.get("activation_generation")
        if (
            not isinstance(project_id, str)
            or not project_id.strip()
            or isinstance(closed_generation, bool)
            or not isinstance(closed_generation, int)
            or closed_generation < 1
        ):
            return False
        try:
            lifecycle = self._application.project_lifecycle
            return (
                lifecycle.state == "NO_PROJECT"
                and not lifecycle.has_project
                and lifecycle.context is None
                and lifecycle.activation_generation == closed_generation + 1
            )
        except (AttributeError, RuntimeError, TypeError, ValueError):
            return False

    def _apply_queued_application_event(self, queued: Any) -> None:
        """Apply only events still belonging to the activation captured at ingress."""
        if (
            self._disposed
            or get_ident() != self._owner_thread_id
            or not isinstance(queued, tuple)
            or len(queued) != 3
        ):
            return
        event, queued_project_id, queued_generation = queued
        current_project_id, current_generation = self._capture_project_activation()
        if (
            queued_generation != current_generation
            or queued_project_id != current_project_id
        ):
            return
        payload = getattr(event, "payload", {})
        if isinstance(event, ProjectClosed):
            if not self._project_closed_matches_current_activation(event):
                return
        else:
            if hasattr(payload, "get"):
                event_project_id = payload.get("project_id")
                event_generation = payload.get("activation_generation")
                if event_project_id is not None and str(event_project_id) != str(queued_project_id):
                    return
                if event_generation is not None:
                    try:
                        if int(event_generation) != queued_generation:
                            return
                    except (TypeError, ValueError):
                        return
            # A model/network event without an active project cannot mutate the
            # Protection presentation.
            if queued_project_id is None:
                return
        self._apply_application_event(event)

    def _apply_queued_study_event(self, queued: Any) -> None:
        """Apply an ordered study event on the workspace's Qt thread."""
        if (
            self._disposed
            or get_ident() != self._owner_thread_id
            or not isinstance(queued, tuple)
            or len(queued) != 5
        ):
            return
        event, study_id, sequence, queued_project_id, queued_generation = queued
        if not isinstance(event, (StudyStarted, StudyCompleted, StudyFailed, StudyCancelled)):
            return
        if not isinstance(sequence, int) or isinstance(sequence, bool):
            return
        current_project_id, current_generation = self._capture_project_activation()
        if (
            queued_project_id != current_project_id
            or queued_generation != current_generation
            or not _study_event_matches_active_project(
                self._application, getattr(event, "payload", {})
            )
        ):
            return
        sequence_key = (queued_project_id, queued_generation, study_id)
        previous = self._applied_study_event_sequences.get(sequence_key, 0)
        if sequence <= previous:
            return
        self._applied_study_event_sequences[sequence_key] = sequence
        self._apply_application_event(event)

    def _apply_application_event(self, event: Any) -> None:
        """Apply an Application event; callers must be on the UI thread."""
        if self._disposed:
            return
        # Enforce provenance at the final UI mutation boundary as well as at
        # worker-thread ingress. This covers direct owner-thread delivery and
        # queued delivery uniformly; only ProjectClosed belongs to the
        # deliberately projectless activation.
        if isinstance(event, ProjectClosed):
            if not self._project_closed_matches_current_activation(event):
                return
        elif not _study_event_matches_active_project(
            self._application, getattr(event, "payload", {})
        ):
            return
        if isinstance(event, ProjectClosed):
            with self._study_event_lock:
                self._study_event_sequences.clear()
                self._applied_study_event_sequences.clear()
            self._coordination_study.clear_in_progress()
            self._interaction.cancel()
            self._presentation.clear()
            self._selection_manager.clear(domain=self._selection_manager.PROTECTION)
        elif isinstance(event, (StudyStarted, StudyCompleted, StudyFailed, StudyCancelled)):
            payload = getattr(event, "payload", {})
            # Study execution is scoped to a project activation. A late event
            # from a closed/replaced project must never clear or create the
            # active project's in-progress marker for a reused Study Case ID.
            if not _study_event_matches_active_project(self._application, payload):
                return
            study_id = payload.get("study_id")
            if study_id is not None:
                self._coordination_study.set_study_in_progress(
                    study_id, isinstance(event, StudyStarted)
                )
        elif isinstance(event, ProjectLoaded):
            with self._study_event_lock:
                self._study_event_sequences.clear()
                self._applied_study_event_sequences.clear()
            self._coordination_study.clear_in_progress()
            loaded = getattr(self._application, "protection_presentation", None)
            if isinstance(loaded, dict):
                restored = ProtectionPresentationDocument.from_dict(loaded)
                self._presentation.clear()
                self._presentation.nodes.update(restored.nodes)
                self._presentation.connections.update(restored.connections)
                self._application.protection_presentation = self._presentation
        self.refresh()
    @staticmethod
    def _disconnect_owned_signal(signal: Any, callback: Any) -> None:
        try:
            signal.disconnect(callback)
        except (RuntimeError, TypeError):
            # Qt uses these exceptions when the connection is already absent.
            return

    def _unsubscribe_application_subscription(self, event_type: Any, handler: Any) -> None:
        self._application.event_bus.unsubscribe(event_type, handler)
        try:
            self._subscriptions.remove((event_type, handler))
        except ValueError:
            pass

    def dispose(self) -> None:
        """Release workspace observers and children, retaining failed steps for retry."""
        if self._disposed and self._dispose_pending_steps == []:
            return
        self._disposed = True

        if self._dispose_pending_steps is None:
            operations: list[tuple[str, Any]] = [
                (
                    "queued Study event bridge",
                    lambda: self._disconnect_owned_signal(
                        self._queued_study_event, self._apply_queued_study_event,
                    ),
                ),
                (
                    "queued Application event bridge",
                    lambda: self._disconnect_owned_signal(
                        self._queued_application_event, self._apply_queued_application_event,
                    ),
                ),
                ("instrumentation navigator binding", lambda: self.bind_instrumentation_navigator(None)),
            ]
            operations.extend(
                (
                    f"Application event subscription {getattr(event_type, '__name__', event_type)}",
                    lambda event_type=event_type, handler=handler: self._unsubscribe_application_subscription(
                        event_type, handler,
                    ),
                )
                for event_type, handler in tuple(self._subscriptions)
            )
            operations.extend((
                ("Protection explorer", self._explorer.dispose),
                ("Protection canvas", self._canvas.dispose),
                ("Protection inspector", self._inspector.dispose),
                ("Protection status", self._status.dispose),
                ("Protection diagnostics", self._diagnostics.dispose),
                ("Protection TCC panel", self._tcc_panel.dispose),
                ("Protection interaction", self._interaction.dispose),
                ("Protection state machine", self._state_machine.cancel),
            ))
            self._dispose_pending_steps = operations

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
                "ProtectionWorkspace disposal incomplete; failed cleanup steps remain retryable.",
                [exc for _label, exc in failures],
            )


__all__ = [
    "ProtectionWorkspace", "ProtectionExplorer", "ProtectionGraphicsSurface",
    "ProtectionInspector", "ProtectionToolbar",
]
