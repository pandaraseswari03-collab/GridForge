"""Project-aware Equipment and Model Library workspace projection.

The registry remains the sole authority for type definitions. Project instances
are read from Application read models; this widget never mutates Core or edits
shared catalogue definitions in place.
"""
from __future__ import annotations

from collections.abc import Mapping
import math
from types import SimpleNamespace
from typing import Any

from ui.core.qt import (
    QLabel,
    QCheckBox,
    QFormLayout,
    QLineEdit,
    QListWidget,
    QPushButton,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    Qt,
    Signal,
)
from core.application.errors import ApplicationError
from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog
from core.application.events import (
    ElementCreated, ElementRemoved, ElementUpdated, NetworkChanged, NetworkCommitted,
    ProjectClosed, ProjectLoaded, DrawingRegisterChanged,
)


class LibraryWorkspaceView(QWidget):
    """Search canonical equipment/model definitions and inspect project instances."""

    _refresh_requested = Signal(object)

    def __init__(
        self,
        *,
        application: Any,
        equipment_registry: Any,
        tool_manager: Any,
        project_selection_handler: Any | None = None,
        tool_activation_handler: Any | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        if application is None or not callable(getattr(application, "read_network", None)):
            raise TypeError("application must provide read_network().")
        if equipment_registry is None or not callable(getattr(equipment_registry, "catalogue", None)):
            raise TypeError("equipment_registry must provide catalogue().")
        if tool_manager is None or not callable(getattr(tool_manager, "activate", None)):
            raise TypeError("tool_manager must provide activate().")
        self._application = application
        self._equipment_registry = equipment_registry
        self._tool_manager = tool_manager
        if project_selection_handler is not None and not callable(project_selection_handler):
            raise TypeError("project_selection_handler must be callable or None.")
        self._project_selection_handler = project_selection_handler
        if tool_activation_handler is not None and not callable(tool_activation_handler):
            raise TypeError("tool_activation_handler must be callable or None.")
        self._tool_activation_handler = tool_activation_handler
        self._drawing_source_document_navigation_handler: Any | None = None
        self._drawing_export_handler: Any | None = None
        self._refreshing_project_inventory = False
        self._event_bus = getattr(application, "event_bus", None)
        self._event_types = (ProjectLoaded, ProjectClosed, ElementCreated, ElementRemoved, ElementUpdated, NetworkChanged, NetworkCommitted, DrawingRegisterChanged)
        self._event_callback = self._on_application_event
        self._refresh_requested.connect(self._refresh_from_event)
        self._subscriptions: list[tuple[type, Any]] = []
        self._disposed = False
        self._disposing = False
        self._definitions: tuple[Any, ...] = ()
        self._selected_definition_type: str | None = None
        self._selected_model_type: str | None = None
        self._selected_project_object_id: str | None = None
        self._project_scope: tuple[str | None, int | None] = (None, None)

        self._search = QLineEdit(self)
        self._search.setObjectName("LibrarySearch")
        self._search.setPlaceholderText("Search equipment, model, parameter or type…")
        self._search.setAccessibleName("Search engineering libraries")
        self._search.setAccessibleDescription("Filter equipment definitions, engineering models, simulation providers and project equipment.")
        self._search.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._tabs = QTabWidget(self)
        self._tabs.setAccessibleName("Engineering library sections")
        self._tabs.setAccessibleDescription("Switch between Equipment Library, Model Library, Simulation Providers and Project Equipment.")
        self._tabs.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._equipment_table = QTableWidget(0, 5, self)
        self._equipment_table.setAccessibleName("Equipment library definitions")
        self._equipment_table.setAccessibleDescription("Read-only equipment catalogue with equipment type, name, category, terminal roles and placement tool.")
        self._equipment_table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._equipment_table.setHorizontalHeaderLabels(
            ("Equipment Type", "Name", "Category", "Terminals", "Placement Tool")
        )
        self._equipment_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._equipment_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._equipment_details = QListWidget(self)
        self._equipment_details.setAccessibleName("Selected equipment definition details")
        self._equipment_details.setAccessibleDescription("Engineering parameters, terminal requirements and creation metadata for the selected equipment definition.")
        self._equipment_details.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._equipment_activate = QPushButton("Use Selected Equipment in SLD", self)
        self._equipment_activate.setAccessibleName("Use selected equipment in SLD")
        self._equipment_activate.setAccessibleDescription("Dispatch the selected catalogue equipment through the existing SLD placement workflow.")
        self._equipment_activate.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        equipment_split = QSplitter(Qt.Orientation.Horizontal, self)
        equipment_split.addWidget(self._equipment_table)
        equipment_split.addWidget(self._equipment_details)
        equipment_split.setStretchFactor(0, 3)
        equipment_split.setStretchFactor(1, 2)
        equipment_page = QWidget(self)
        equipment_layout = QVBoxLayout(equipment_page)
        equipment_layout.addWidget(equipment_split)
        equipment_layout.addWidget(self._equipment_activate)
        self._tabs.addTab(equipment_page, "Equipment Library")

        self._model_table = QTableWidget(0, 4, self)
        self._model_table.setAccessibleName("Engineering model definitions")
        self._model_table.setAccessibleDescription("Read-only model catalogue with equipment type, category, parameters and terminal roles.")
        self._model_table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._model_table.setHorizontalHeaderLabels(
            ("Model / Equipment Type", "Category", "Parameters", "Terminal Roles")
        )
        self._model_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._model_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._model_details = QListWidget(self)
        self._model_details.setAccessibleName("Selected model definition details")
        self._model_details.setAccessibleDescription("Engineering model parameters, validation and terminal metadata for the selected model.")
        self._model_details.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._model_activate = QPushButton("Create from Selected Model", self)
        self._model_activate.setAccessibleName("Create from selected engineering model")
        self._model_activate.setAccessibleDescription("Dispatch creation of the selected project model through the existing Application workflow.")
        self._model_activate.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._model_inspect_instances = QPushButton("Inspect Existing Project Instances", self)
        self._model_inspect_instances.setAccessibleName("Inspect existing project instances")
        self._model_inspect_instances.setAccessibleDescription("Show existing project equipment instances for the selected model type.")
        self._model_inspect_instances.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        model_split = QSplitter(Qt.Orientation.Horizontal, self)
        model_split.addWidget(self._model_table)
        model_split.addWidget(self._model_details)
        model_split.setStretchFactor(0, 3)
        model_split.setStretchFactor(1, 2)
        model_page = QWidget(self)
        model_layout = QVBoxLayout(model_page)
        model_layout.addWidget(model_split)
        model_layout.addWidget(self._model_activate)
        model_layout.addWidget(self._model_inspect_instances)
        self._tabs.addTab(model_page, "Model Library")

        # Solver providers are executable plugin implementations, not authored
        # equipment-model schemas. Discover them through the Application-owned
        # registry and keep them in a separate read-only catalogue.
        self._provider_table = QTableWidget(0, 5, self)
        self._provider_table.setAccessibleName("Simulation provider catalogue")
        self._provider_table.setAccessibleDescription("Read-only registered solver provider identities, plugin versions, backends and supported workloads.")
        self._provider_table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._provider_table.setHorizontalHeaderLabels(
            ("Provider ID", "Plugin", "Version", "Backends", "Workloads")
        )
        self._provider_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._provider_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._provider_details = QListWidget(self)
        self._provider_details.setAccessibleName("Selected simulation provider details")
        self._provider_details.setAccessibleDescription("Details of the selected registered simulation provider.")
        self._provider_details.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        provider_split = QSplitter(Qt.Orientation.Horizontal, self)
        provider_split.addWidget(self._provider_table)
        provider_split.addWidget(self._provider_details)
        provider_split.setStretchFactor(0, 3)
        provider_split.setStretchFactor(1, 2)
        provider_page = QWidget(self)
        provider_layout = QVBoxLayout(provider_page)
        provider_layout.addWidget(QLabel(
            "Simulation providers are plugin-owned solver implementations. "
            "This catalogue is descriptive only; provider selection and execution "
            "remain owned by Application simulation services.",
            provider_page,
        ))
        provider_layout.addWidget(provider_split)
        self._tabs.addTab(provider_page, "Simulation Providers")

        self._project_type_filter: str | None = None
        self._project_filter_label = QLabel("Showing all project equipment.", self)
        self._project_filter_label.setAccessibleName("Project equipment filter status")
        self._project_filter_label.setAccessibleDescription("Indicates whether all project equipment or a filtered equipment type is displayed.")
        self._project_filter_label.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._project_show_all = QPushButton("Show All Project Equipment", self)
        self._project_show_all.setAccessibleName("Show all project equipment")
        self._project_show_all.setAccessibleDescription("Clear the current equipment type filter and show all project equipment.")
        self._project_show_all.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._project_table = QTableWidget(0, 4, self)
        self._project_table.setAccessibleName("Project equipment inventory")
        self._project_table.setAccessibleDescription("Application read-model projection of project equipment. Select a row to inspect its stable object identity and attributes.")
        self._project_table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._project_table.setHorizontalHeaderLabels(
            ("Project Object ID", "Equipment Type", "Status", "Attribute Count")
        )
        self._project_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._project_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._project_details = QListWidget(self)
        self._project_details.setAccessibleName("Selected project equipment details")
        self._project_details.setAccessibleDescription("Read-only details for the selected project equipment object.")
        self._project_details.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        project_split = QSplitter(Qt.Orientation.Horizontal, self)
        project_split.addWidget(self._project_table)
        project_split.addWidget(self._project_details)
        project_split.setStretchFactor(0, 3)
        project_split.setStretchFactor(1, 2)
        project_page = QWidget(self)
        project_layout = QVBoxLayout(project_page)
        project_layout.addWidget(QLabel(
            "Project equipment is an Application read-model projection. Select an object "
            "to inspect its stable identity and model attributes; edit it through the "
            "canonical Properties Inspector.",
            project_page,
        ))
        project_layout.addWidget(self._project_filter_label)
        project_layout.addWidget(self._project_show_all)
        project_layout.addWidget(project_split)
        self._branch_editor = QWidget(project_page)
        # This form is nested in the branch editor's vertical layout below;
        # do not parent it here or Qt will attempt to install a second layout.
        self._branch_editor_form = QFormLayout()
        self._branch_editor_fields: dict[str, QLineEdit] = {}
        self._branch_editor_target: tuple[tuple[str | None, int | None], str, str] | None = None
        self._branch_editor_status = QLabel(
            "Select a Line or Cable project object to edit its engineering data.",
            self._branch_editor,
        )
        self._branch_clear_conductor_system = QCheckBox(
            "Clear optional physical conductor inventory",
            self._branch_editor,
        )
        self._branch_clear_conductor_system.setAccessibleName("Clear optional physical conductor inventory")
        self._branch_clear_conductor_system.setAccessibleDescription("Explicitly remove attached conductor material and section inventory only; does not change electrical R/X/B parameters or conductor count.")
        self._branch_clear_conductor_system.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._branch_clear_conductor_system.setToolTip(
            "Explicitly remove the attached conductor material/section inventory. "
            "This does not change the electrical R/X/B parameters or conductor count."
        )
        self._branch_editor_save = QPushButton("Apply Line/Cable Engineering Data", self._branch_editor)
        self._branch_editor_save.setAccessibleName("Apply Line/Cable engineering data")
        self._branch_editor_save.setAccessibleDescription("Submit the displayed Line or Cable engineering fields through the existing Application update command.")
        self._branch_editor_save.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._branch_editor_save.clicked.connect(self._save_branch_engineering_data)
        branch_editor_layout = QVBoxLayout(self._branch_editor)
        branch_editor_layout.addLayout(self._branch_editor_form)
        branch_editor_layout.addWidget(self._branch_clear_conductor_system)
        branch_editor_layout.addWidget(self._branch_editor_save)
        branch_editor_layout.addWidget(self._branch_editor_status)
        self._branch_editor.setVisible(False)
        project_layout.addWidget(self._branch_editor)
        self._tabs.addTab(project_page, "Project Equipment")

        self._drawing_register_table = QTableWidget(0, 8, self)
        self._drawing_register_table.setAccessibleName("Project Drawing Register")
        self._drawing_register_table.setAccessibleDescription(
            "Read-only Application projection of issued drawings, revisions, issue status and source provenance."
        )
        self._drawing_register_table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._drawing_register_table.setHorizontalHeaderLabels(
            ("Drawing Number", "Title", "Discipline", "Revision", "Status", "Type", "Source", "Format")
        )
        self._drawing_register_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._drawing_register_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._drawing_register_details = QListWidget(self)
        self._drawing_register_details.setAccessibleName("Selected drawing issue details")
        self._drawing_register_details.setAccessibleDescription(
            "Read-only title-block, source-document, export and artifact-integrity provenance for the selected drawing."
        )
        self._drawing_register_details.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._open_drawing_source_document = QPushButton("Open Source SLD", self)
        self._open_drawing_source_document.setAccessibleName("Open source SLD document")
        self._open_drawing_source_document.setAccessibleDescription(
            "Activate the exact source SLD document recorded by the selected Drawing Register entry."
        )
        self._open_drawing_source_document.setEnabled(False)
        self._open_drawing_manager = QPushButton("Open Drawing Manager…", self)
        self._open_drawing_manager.setAccessibleName("Open project Drawing Manager")
        self._open_drawing_manager.setAccessibleDescription(
            "Open the project-scoped Drawing Manager to inspect and maintain issued drawing records."
        )
        self._open_drawing_manager.setEnabled(False)
        drawing_register_split = QSplitter(Qt.Orientation.Horizontal, self)
        drawing_register_split.addWidget(self._drawing_register_table)
        drawing_register_split.addWidget(self._drawing_register_details)
        drawing_register_split.setStretchFactor(0, 3)
        drawing_register_split.setStretchFactor(1, 2)
        drawing_register_page = QWidget(self)
        drawing_register_layout = QVBoxLayout(drawing_register_page)
        drawing_register_layout.addWidget(QLabel(
            "Issued drawing records are owned by the active project and exposed through the Application read model. "
            "This workspace is read-only; issue, revision and approval changes must use governed Application workflows.",
            drawing_register_page,
        ))
        drawing_register_layout.addWidget(drawing_register_split)
        drawing_register_layout.addWidget(self._open_drawing_source_document)
        drawing_register_layout.addWidget(self._open_drawing_manager)
        self._tabs.addTab(drawing_register_page, "Drawing Register")

        self._status = QLabel("Library definitions are project-independent; project models are project-scoped.", self)
        self._status.setWordWrap(True)
        self._status.setAccessibleName("Engineering library status")
        self._status.setAccessibleDescription("Reports library refresh, project scope and engineering edit outcomes.")
        root = QVBoxLayout(self)
        root.addWidget(self._search)
        root.addWidget(self._tabs, 1)
        root.addWidget(self._status)
        QWidget.setTabOrder(self._search, self._tabs)
        for previous, current in (
            (self._equipment_table, self._equipment_details),
            (self._equipment_details, self._equipment_activate),
            (self._model_table, self._model_details),
            (self._model_details, self._model_activate),
            (self._model_activate, self._model_inspect_instances),
            (self._provider_table, self._provider_details),
            (self._project_show_all, self._project_table),
            (self._project_table, self._project_details),
        ):
            if previous.window() is current.window():
                QWidget.setTabOrder(previous, current)
        self._search.textChanged.connect(self.refresh)
        self._equipment_table.itemSelectionChanged.connect(self._show_equipment_details)
        self._model_table.itemSelectionChanged.connect(self._show_model_details)
        self._provider_table.itemSelectionChanged.connect(self._show_provider_details)
        self._project_table.itemSelectionChanged.connect(self._show_project_details)
        self._drawing_register_table.itemSelectionChanged.connect(self._show_drawing_register_details)
        self._open_drawing_source_document.clicked.connect(self.open_selected_drawing_source_document)
        self._open_drawing_manager.clicked.connect(self.open_drawing_manager)
        self._equipment_activate.clicked.connect(self.activate_selected_equipment)
        self._model_activate.clicked.connect(self.activate_selected_model)
        self._model_inspect_instances.clicked.connect(self.inspect_selected_model_instances)
        self._project_show_all.clicked.connect(self.clear_project_type_filter)
        # Install the final safety net before acquiring any external
        # subscription so partial-construction rollback also has an owner.
        self.destroyed.connect(self._dispose_event_subscriptions_on_destroyed)
        if self._event_bus is not None:
            subscribe = getattr(self._event_bus, "subscribe", None)
            unsubscribe = getattr(self._event_bus, "unsubscribe", None)
            if callable(subscribe):
                if not callable(unsubscribe):
                    raise TypeError("Library Application event bus must provide unsubscribe().")
                try:
                    for event_type in self._event_types:
                        # Track the attempted acquisition before calling out:
                        # a custom bus may register and then raise.
                        self._subscriptions.append((event_type, self._event_callback))
                        subscribe(event_type, self._event_callback)
                except BaseException as subscribe_error:
                    try:
                        self._dispose_event_subscriptions()
                    except BaseException as cleanup_error:
                        raise BaseExceptionGroup(
                            "Library event subscription failed and rollback remains pending.",
                            [subscribe_error, cleanup_error],
                        ) from subscribe_error
                    raise
        # Explicit owner teardown is authoritative; the Qt callback above
        # remains a non-throwing final safety net.
        self.refresh()

    @staticmethod
    def _definition_text(definition: Any) -> tuple[str, ...]:
        values = [
            f"Type identity: {definition.equipment_type}",
            f"Display name: {definition.display_name}",
            f"Category: {definition.category}",
            f"Placement tool: {definition.tool_id}",
            f"Symbol identity: {definition.symbol_id}",
            f"Terminal roles: {', '.join(definition.terminal_names) or 'Not declared'}",
        ]
        for parameter in tuple(getattr(definition, "engineering_parameters", ()) or ()):
            values.append(
                f"Parameter {parameter.parameter_id}: {parameter.display_name}; "
                f"unit={parameter.unit}; datatype={parameter.datatype}; "
                f"required_before_create={parameter.required_before_create}; "
                f"editable={parameter.editable}; derived={parameter.derived}; "
                f"default={parameter.default_value!r}; choices={tuple(parameter.choices)!r}; "
                f"min={parameter.minimum}; max={parameter.maximum}; "
                f"validation={dict(parameter.validation)!r}"
            )
        creation = getattr(definition, "creation_definition", None)
        if creation is not None:
            values.extend((
                f"Creation command: {creation.command_type}",
                f"Creation identity field: {creation.id_field}",
                f"Parameter mapping: {dict(creation.parameter_mapping)!r}",
                f"Endpoint mapping: {dict(creation.endpoint_mapping)!r}",
                f"Placement required: {creation.placement_required}",
                f"Preview supported: {creation.preview_supported}",
                f"Configuration required: {creation.configuration_required}",
            ))
            for requirement in creation.terminal_requirements:
                values.append(
                    f"Terminal requirement {requirement.terminal_name}: "
                    f"required={requirement.required}; cardinality={requirement.cardinality}; "
                    f"acquisition_state={requirement.acquisition_state}; "
                    f"initial_endpoint_required={requirement.initial_endpoint_required}; "
                    f"allowed_connections={tuple(requirement.allowed_connection_types)!r}"
                )
            for requirement in creation.topology_requirements:
                values.append(
                    f"Topology requirement {requirement.name}: "
                    f"required={requirement.required}; cardinality={requirement.cardinality}; "
                    f"allowed_connections={tuple(requirement.allowed_connection_types)!r}"
                )
            for requirement in creation.conditional_requirements:
                values.append(
                    f"Conditional requirement {requirement.label}: "
                    f"require_any={tuple(requirement.require_any)!r}; "
                    f"require_all={tuple(requirement.require_all)!r}"
                )
        return tuple(values)

    def refresh(self, _query: str | None = None) -> None:
        query = self._search.text().strip().casefold()
        self._definitions = tuple(self._equipment_registry.catalogue())
        self._equipment_table.setRowCount(0)
        self._model_table.setRowCount(0)
        self._provider_table.setRowCount(0)
        for definition in self._definitions:
            searchable = " ".join((
                str(definition.equipment_type), str(definition.display_name),
                str(definition.category), str(definition.tool_id),
                " ".join(map(str, definition.terminal_names)),
                " ".join(str(item.parameter_id) for item in definition.engineering_parameters),
            )).casefold()
            if query and query not in searchable:
                continue
            row = self._equipment_table.rowCount()
            self._equipment_table.insertRow(row)
            values = (
                definition.equipment_type, definition.display_name, definition.category,
                ", ".join(definition.terminal_names), definition.tool_id,
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column == 0:
                    item.setData(Qt.ItemDataRole.UserRole, definition.equipment_type)
                self._equipment_table.setItem(row, column, item)

            if definition.engineering_parameters or definition.creation_definition is not None:
                model_row = self._model_table.rowCount()
                self._model_table.insertRow(model_row)
                model_values = (
                    definition.display_name,
                    definition.category,
                    len(definition.engineering_parameters),
                    len(definition.terminal_names),
                )
                for column, value in enumerate(model_values):
                    item = QTableWidgetItem(str(value))
                    if column == 0:
                        item.setData(Qt.ItemDataRole.UserRole, definition.equipment_type)
                    self._model_table.setItem(model_row, column, item)

        self._refresh_solver_provider_catalogue(query)
        self._equipment_table.resizeColumnsToContents()
        self._model_table.resizeColumnsToContents()
        self._provider_table.resizeColumnsToContents()
        self._refresh_project_inventory()
        self._refresh_drawing_register(query)
        self._status.setText(
            f"{len(self._definitions)} registered equipment definitions; "
            f"{self._model_table.rowCount()} expose engineering/model schemas; "
            f"{self._provider_table.rowCount()} simulation providers are registered. "
            "Definitions and provider metadata are read-only; project instance edits use Application commands."
        )

    def _refresh_drawing_register(self, query: str) -> None:
        self._open_drawing_source_document.setEnabled(False)
        self._open_drawing_manager.setEnabled(False)
        self._drawing_register_table.setRowCount(0)
        self._drawing_register_details.clear()
        scope = self._current_project_scope()
        if scope[0] is None or scope[1] is None:
            self._drawing_register_details.addItem("Open a project to inspect its Drawing Register.")
            return
        reader = getattr(self._application, "read_drawing_register", None)
        if not callable(reader):
            self._drawing_register_details.addItem("Application Drawing Register read projection is unavailable.")
            return
        try:
            snapshot = reader()
        except (ApplicationError, RuntimeError, TypeError, ValueError) as exc:
            self._drawing_register_details.addItem(f"Drawing Register read failed: {exc}")
            return
        if (
            getattr(snapshot, "project_id", None) != scope[0]
            or getattr(snapshot, "activation_generation", None) != scope[1]
        ):
            self._drawing_register_details.addItem(
                "The project changed while the Drawing Register was being read. Refresh to inspect the active project."
            )
            return
        entries = tuple(getattr(snapshot, "entries", ()) or ())
        self._open_drawing_manager.setEnabled(True)
        for entry in entries:
            searchable = " ".join((
                entry.record_id, entry.drawing_number, entry.title, entry.discipline,
                entry.revision, entry.status, entry.drawing_type, entry.source_kind or "",
                entry.source_id or "", entry.source_document_id or "", entry.output_location,
            )).casefold()
            if query and query not in searchable:
                continue
            row = self._drawing_register_table.rowCount()
            self._drawing_register_table.insertRow(row)
            values = (
                entry.drawing_number, entry.title, entry.discipline, entry.revision,
                entry.status, entry.drawing_type.upper(),
                entry.source_document_id or entry.source_id or "—", entry.format.upper(),
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column == 0:
                    item.setData(Qt.ItemDataRole.UserRole, entry.record_id)
                self._drawing_register_table.setItem(row, column, item)
        self._drawing_register_table.resizeColumnsToContents()
        if not entries:
            self._drawing_register_details.addItem("No issued drawings are recorded for this project.")
        elif self._drawing_register_table.rowCount() == 0:
            self._drawing_register_details.addItem("No drawing records match the current search.")
        self._drawing_register_details.addItem(
            f"Project: {snapshot.project_id} | Activation: {snapshot.activation_generation} | "
            f"Records: {len(entries)}"
        )

    def open_drawing_manager(self) -> None:
        """Open the project-scoped manager over the canonical Application read model."""
        if self._current_project_scope()[0] is None:
            self._drawing_register_details.addItem("Open a project before launching Drawing Manager.")
            return
        dialog = DrawingManagerDialog(
            self._application,
            source_document_navigation_handler=self._drawing_source_document_navigation_handler,
            export_handler=self._drawing_export_handler,
            parent=self,
        )
        dialog.exec()
        self.refresh()

    def set_drawing_source_document_navigation_handler(self, handler: Any | None) -> None:
        """Install the composition-owned canonical SLD document activation callback."""
        if handler is not None and not callable(handler):
            raise TypeError("drawing source document navigation handler must be callable or None.")
        self._drawing_source_document_navigation_handler = handler
        self._open_drawing_source_document.setEnabled(False)
        if self._drawing_register_table.currentRow() >= 0:
            self._show_drawing_register_details()

    def set_drawing_export_handler(self, handler: Any | None) -> None:
        """Install the host-configured, Application-compensated DWG export callback."""
        if handler is not None and not callable(handler):
            raise TypeError("drawing export handler must be callable or None.")
        self._drawing_export_handler = handler

    def open_selected_drawing_source_document(self) -> None:
        """Navigate only to the exact source document identity recorded by the selected issue."""
        self._open_drawing_source_document.setEnabled(False)
        scope = self._current_project_scope()
        if scope[0] is None or scope[1] is None:
            self._drawing_register_details.addItem("Cannot open source document: no active project.")
            return
        reader = getattr(self._application, "read_drawing_register", None)
        if not callable(reader) or self._drawing_source_document_navigation_handler is None:
            self._drawing_register_details.addItem("Canonical source-document navigation is unavailable.")
            return
        try:
            snapshot = reader()
            if (snapshot.project_id, snapshot.activation_generation) != scope:
                raise RuntimeError("The active project changed before source-document navigation.")
            row = self._drawing_register_table.currentRow()
            item = self._drawing_register_table.item(row, 0) if row >= 0 else None
            record_id = None if item is None else item.data(Qt.ItemDataRole.UserRole)
            entry = next((value for value in snapshot.entries if value.record_id == record_id), None)
            if entry is None:
                raise RuntimeError("The selected Drawing Register record is no longer available.")
            document_id = entry.source_document_id
            if not isinstance(document_id, str) or not document_id.strip():
                raise RuntimeError("This drawing record does not contain an explicit source_document_id.")
            if self._current_project_scope() != scope:
                raise RuntimeError("The active project changed before source-document navigation.")
            self._drawing_source_document_navigation_handler(scope[0], scope[1], document_id.strip())
            if self._current_project_scope() != scope:
                raise RuntimeError("The active project changed during source-document navigation.")
            self._drawing_register_details.addItem(f"Opened source SLD document: {document_id.strip()}")
        except Exception as exc:
            self._drawing_register_details.addItem(f"Could not open source SLD document: {exc}")

    def _show_drawing_register_details(self) -> None:
        self._open_drawing_source_document.setEnabled(False)
        self._drawing_register_details.clear()
        scope = self._current_project_scope()
        if scope[0] is None or scope[1] is None:
            self._drawing_register_details.addItem("No active project.")
            return
        reader = getattr(self._application, "read_drawing_register", None)
        if not callable(reader):
            self._drawing_register_details.addItem("Application Drawing Register read projection is unavailable.")
            return
        try:
            snapshot = reader()
        except (ApplicationError, RuntimeError, TypeError, ValueError) as exc:
            self._drawing_register_details.addItem(f"Drawing Register read failed: {exc}")
            return
        if (snapshot.project_id, snapshot.activation_generation) != scope:
            self._drawing_register_details.addItem("The active project changed. Refresh before inspecting this record.")
            return
        row = self._drawing_register_table.currentRow()
        item = self._drawing_register_table.item(row, 0) if row >= 0 else None
        record_id = None if item is None else item.data(Qt.ItemDataRole.UserRole)
        entry = next((value for value in snapshot.entries if value.record_id == record_id), None)
        if entry is None:
            self._drawing_register_details.addItem("Select a drawing issue to inspect its provenance.")
            return
        values = (
            ("Record identity", entry.record_id),
            ("Drawing number", entry.drawing_number),
            ("Title", entry.title),
            ("Discipline", entry.discipline),
            ("Revision / issue status", f"{entry.revision} / {entry.status}"),
            ("Drawing type / format", f"{entry.drawing_type.upper()} / {entry.format.upper()}"),
            ("Sheet / scale", f"{entry.sheet_size} / {entry.scale}"),
            ("Source revision", entry.source_revision),
            ("Source kind", entry.source_kind or "Not recorded"),
            ("Source ID", entry.source_id or "Not recorded"),
            ("Source document", entry.source_document_id or "Not recorded"),
            ("Export identity", entry.export_id),
            ("Output artifact", entry.output_location),
            ("Artifact size (bytes)", entry.artifact_size if entry.artifact_size is not None else "Not recorded"),
            ("SHA-256", entry.artifact_sha256 or "Not recorded"),
            ("Entity count", entry.entity_count),
            ("Export backend", entry.backend_id),
        )
        self._drawing_register_details.addItems([f"{label}: {value}" for label, value in values])
        self._open_drawing_source_document.setEnabled(
            bool(entry.source_document_id) and callable(self._drawing_source_document_navigation_handler)
        )
        if not entry.source_document_id:
            self._drawing_register_details.addItem(
                "Source navigation unavailable: this record has no explicit source_document_id."
            )

    def _refresh_solver_provider_catalogue(self, query: str) -> None:
        self._provider_details.clear()
        registry = getattr(self._application, "solver_provider_registry", None)
        descriptors = getattr(registry, "descriptors", None)
        if not callable(descriptors):
            self._provider_details.clear()
            self._provider_details.addItem(
                "Application does not expose the canonical SolverProviderRegistry."
            )
            return
        try:
            providers = tuple(descriptors())
        except (RuntimeError, TypeError, ValueError) as exc:
            self._provider_details.clear()
            self._provider_details.addItem(f"Provider discovery failed: {exc}")
            return
        if not providers:
            self._provider_details.addItem("No solver providers are currently registered with Application.")
        for descriptor in providers:
            provider_id = str(getattr(descriptor, "provider_id", ""))
            plugin_id = str(getattr(descriptor, "plugin_id", ""))
            version = str(getattr(descriptor, "provider_version", ""))
            backends = tuple(getattr(descriptor, "supported_backends", ()) or ())
            workloads = tuple(getattr(descriptor, "workloads", ()) or ())
            searchable = " ".join((
                provider_id, plugin_id, version,
                *(str(getattr(value, "value", value)) for value in backends),
                *map(str, workloads),
                *map(str, getattr(descriptor, "precisions", ()) or ()),
                *map(str, getattr(descriptor, "coupling_modes", ()) or ()),
            )).casefold()
            if query and query not in searchable:
                continue
            row = self._provider_table.rowCount()
            self._provider_table.insertRow(row)
            values = (
                provider_id, plugin_id, version,
                ", ".join(sorted(str(getattr(value, "value", value)) for value in backends)),
                ", ".join(sorted(map(str, workloads))),
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column == 0:
                    item.setData(Qt.ItemDataRole.UserRole, provider_id)
                self._provider_table.setItem(row, column, item)

    def _show_provider_details(self) -> None:
        self._provider_details.clear()
        row = self._provider_table.currentRow()
        if row < 0:
            return
        item = self._provider_table.item(row, 0)
        provider_id = None if item is None else item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(provider_id, str) or not provider_id:
            return
        registry = getattr(self._application, "solver_provider_registry", None)
        descriptor_getter = getattr(registry, "descriptor", None)
        if not callable(descriptor_getter):
            self._provider_details.addItem("Canonical provider descriptor lookup is unavailable.")
            return
        try:
            descriptor = descriptor_getter(provider_id)
        except (KeyError, RuntimeError, TypeError, ValueError) as exc:
            self._provider_details.addItem(f"Provider identity is no longer registered: {exc}")
            return
        values = (
            ("Provider identity", getattr(descriptor, "provider_id", provider_id)),
            ("Plugin identity", getattr(descriptor, "plugin_id", "Unavailable")),
            ("Provider version", getattr(descriptor, "provider_version", "Unavailable")),
            ("Contract version", getattr(descriptor, "contract_version", "Unavailable")),
            ("Available", getattr(descriptor, "available", False)),
            ("Deterministic", getattr(descriptor, "deterministic", False)),
            ("Backends", tuple(sorted(str(getattr(value, "value", value)) for value in getattr(descriptor, "supported_backends", ())))),
            ("Workloads", tuple(sorted(getattr(descriptor, "workloads", ())))),
            ("Precisions", tuple(sorted(getattr(descriptor, "precisions", ())))),
            ("Coupling modes", tuple(sorted(getattr(descriptor, "coupling_modes", ())))),
            ("Checkpoint support", getattr(descriptor, "supports_checkpoint", False)),
            ("Rollback support", getattr(descriptor, "supports_rollback", False)),
            ("Numerical contract", getattr(descriptor, "numerical_contract_id", None) or "Not declared"),
            ("Equivalence tolerance", getattr(descriptor, "numerical_equivalence_tolerance", None) or "Not declared"),
        )
        self._provider_details.addItems([f"{label}: {value}" for label, value in values])
        self._provider_details.addItem(
            "Execution boundary: Application resolves and orchestrates providers. "
            "This view does not instantiate a solver or claim hardware execution."
        )

    def _selected_type(self, table: QTableWidget) -> str | None:
        row = table.currentRow()
        if row < 0:
            return None
        item = table.item(row, 0)
        value = None if item is None else item.data(Qt.ItemDataRole.UserRole)
        return value if isinstance(value, str) and value.strip() else None

    def _show_equipment_details(self) -> None:
        equipment_type = self._selected_type(self._equipment_table)
        self._selected_definition_type = equipment_type
        self._equipment_details.clear()
        if equipment_type is None:
            return
        definition = self._equipment_registry.require(equipment_type)
        self._equipment_details.addItems(self._definition_text(definition))

    def _show_model_details(self) -> None:
        equipment_type = self._selected_type(self._model_table)
        self._selected_model_type = equipment_type
        self._model_details.clear()
        if equipment_type is None:
            return
        definition = self._equipment_registry.require(equipment_type)
        self._model_details.addItems(self._definition_text(definition))
        self._model_details.addItem(
            "Editing boundary: this is a shared type/model definition. "
            "Project-specific values are edited on the selected project instance."
        )
        family_routes = {
            "transformer": (
                "Winding, vector-group, zero-sequence test and multiport configuration "
                "are edited by the existing TransformerConfigurationEditor in the SLD Properties Inspector."
            ),
            "generator": (
                "Generator engineering values use the typed SLD Properties Inspector. "
                "Dynamic model families remain independently plugin-owned."
            ),
            "motor": (
                "Motor engineering values use the typed SLD Properties Inspector. "
                "Dynamic model families remain independently plugin-owned."
            ),
            "current_transformer": (
                "CT transient/excitation and secondary-channel editors are in the SLD Inspector; "
                "commissioning and relay-input binding are in Protection → Measurement Bindings."
            ),
            "potential_transformer": (
                "PT secondary-circuit editing is in the SLD Inspector; commissioning and "
                "relay-input binding are in Protection → Measurement Bindings."
            ),
            "cvt": (
                "CVT secondary-circuit editing is in the SLD Inspector; commissioning and "
                "relay-input binding are in Protection → Measurement Bindings."
            ),
            "relay": (
                "Relay functions, settings and measurement bindings are owned by the Protection workspace; "
                "the shared catalogue exposes only the relay creation contract."
            ),
        }
        route = family_routes.get(equipment_type)
        if route:
            self._model_details.addItem(f"Model editor route: {route}")

    def _current_project_scope(self) -> tuple[str | None, int | None]:
        lifecycle = getattr(self._application, "project_lifecycle", None)
        context = getattr(lifecycle, "context", None)
        project_id = getattr(context, "project_id", None)
        generation = getattr(lifecycle, "activation_generation", None)
        if (
            getattr(lifecycle, "state", None) != "ACTIVE"
            or not bool(getattr(lifecycle, "has_project", False))
            or not isinstance(project_id, str)
            or not project_id.strip()
            or isinstance(generation, bool)
            or not isinstance(generation, int)
            or generation < 1
        ):
            return None, None
        return project_id.strip(), generation

    def _refresh_project_inventory(self) -> None:
        scope = self._current_project_scope()
        if scope != self._project_scope:
            self._selected_project_object_id = None
            self._project_details.clear()
            self._branch_editor_target = None
            self._branch_editor.setVisible(False)
            self._project_scope = scope
        selected = self._selected_project_object_id
        if scope[0] is None or scope[1] is None:
            self._project_table.setRowCount(0)
            self._selected_project_object_id = None
            self._project_details.clear()
            self._branch_editor_target = None
            self._branch_editor.setVisible(False)
            return
        network = self._application.read_network()
        elements = tuple(getattr(network, "elements", ()) or ())
        if self._current_project_scope() != scope:
            self._project_table.setRowCount(0)
            self._selected_project_object_id = None
            self._project_details.clear()
            self._branch_editor_target = None
            self._branch_editor.setVisible(False)
            self._project_scope = self._current_project_scope()
            return
        self._refreshing_project_inventory = True
        self._project_table.setRowCount(0)
        selected_row = -1
        for element in elements:
            object_id = str(getattr(element, "object_id", ""))
            element_type = str(getattr(element, "element_type", ""))
            attributes = getattr(element, "attributes", {}) or {}
            searchable = f"{object_id} {element_type} {attributes}".casefold()
            normalized_type = element_type.strip().casefold().replace(" ", "_").replace("-", "_")
            normalized_aliases = {
                "ct": "current_transformers",
                "current_transformer": "current_transformers",
                "pt": "potential_transformers",
                "potential_transformer": "potential_transformers",
                "cvt": "capacitive_voltage_transformers",
                "capacitive_voltage_transformer": "capacitive_voltage_transformers",
            }
            normalized_type = normalized_aliases.get(normalized_type, normalized_type)
            requested_type = normalized_aliases.get(self._project_type_filter, self._project_type_filter)
            if requested_type and normalized_type != requested_type:
                continue
            if self._search.text().strip().casefold() not in searchable:
                continue
            row = self._project_table.rowCount()
            self._project_table.insertRow(row)
            status = attributes.get("in_service")
            status_text = "In Service" if status is True else "Out of Service" if status is False else "Status unavailable"
            parameter_count = len(attributes)
            values = (object_id, element_type, status_text, parameter_count)
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column == 0:
                    item.setData(Qt.ItemDataRole.UserRole, object_id)
                    item.setData(Qt.ItemDataRole.UserRole + 1, self._project_scope)
                    item.setData(Qt.ItemDataRole.UserRole + 2, dict(attributes) if isinstance(attributes, Mapping) else {})
                self._project_table.setItem(row, column, item)
            if object_id == selected:
                selected_row = row
        if selected_row >= 0:
            self._project_table.blockSignals(True)
            self._project_table.selectRow(selected_row)
            self._project_table.blockSignals(False)
        else:
            self._selected_project_object_id = None
            self._project_details.clear()
            self._branch_editor_target = None
            self._branch_editor.setVisible(False)
        self._project_table.resizeColumnsToContents()
        self._refreshing_project_inventory = False

    def _show_project_details(self) -> None:
        row = self._project_table.currentRow()
        if row < 0:
            self._selected_project_object_id = None
            self._project_details.clear()
            self._branch_editor_target = None
            self._branch_editor.setVisible(False)
            return
        item = self._project_table.item(row, 0)
        object_id = None if item is None else item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(object_id, str) or not object_id:
            return
        row_scope = item.data(Qt.ItemDataRole.UserRole + 1)
        if row_scope != self._current_project_scope():
            self._selected_project_object_id = None
            self._project_details.clear()
            self._branch_editor_target = None
            self._branch_editor.setVisible(False)
            self.refresh()
            return
        self._selected_project_object_id = object_id
        self._project_details.clear()
        self._project_details.addItem(f"Project scope: {self._project_scope[0] or 'unbound'}")
        self._project_details.addItem(f"Activation generation: {self._project_scope[1] if self._project_scope[1] is not None else 'unbound'}")
        self._project_details.addItem(f"Stable project object identity: {object_id}")
        self._project_details.addItem(f"Equipment type: {self._project_table.item(row, 1).text()}")
        attributes = item.data(Qt.ItemDataRole.UserRole + 2) or {}
        if isinstance(attributes, Mapping):
            for key, value in sorted(attributes.items(), key=lambda pair: str(pair[0]).casefold())[:40]:
                self._project_details.addItem(f"{key}: {value!r}")
        self._project_details.addItem(
            "Select this project object to open its canonical SLD Properties Inspector; "
            "edits continue through Application commands."
        )
        element_type = str(self._project_table.item(row, 1).text()).strip().casefold()
        self._configure_branch_engineering_editor(element_type, object_id, attributes, row_scope)
        if not self._refreshing_project_inventory and self._project_selection_handler is not None:
            self._project_selection_handler(object_id)

    def _configure_branch_engineering_editor(
        self,
        element_type: str,
        object_id: str,
        attributes: Mapping[str, Any],
        scope: tuple[str | None, int | None],
    ) -> None:
        """Present typed Line/Cable fields without mutating shared library definitions."""
        while self._branch_editor_form.rowCount():
            self._branch_editor_form.removeRow(0)
        self._branch_editor_fields.clear()
        self._branch_editor_target = None
        self._branch_clear_conductor_system.setChecked(False)
        field_specs = {
            "line": (
                ("name", "Name", "text"),
                ("resistance_ohm", "Positive-sequence resistance (ohm)", "number"),
                ("reactance_ohm", "Positive-sequence reactance (ohm)", "number"),
                ("shunt_susceptance_siemens", "Shunt susceptance (S)", "number"),
                ("zero_sequence_resistance_ohm", "Zero-sequence resistance (ohm)", "number"),
                ("zero_sequence_reactance_ohm", "Zero-sequence reactance (ohm)", "number"),
                ("rate_mva", "Continuous rating (MVA)", "number"),
            ),
            "cable": (
                ("name", "Name", "text"),
                ("length_km", "Length (km)", "number"),
                ("r1_ohm_per_km", "Positive-sequence resistance (ohm/km)", "number"),
                ("x1_ohm_per_km", "Positive-sequence reactance (ohm/km)", "number"),
                ("b1_us_per_km", "Positive-sequence charging susceptance (uS/km)", "number"),
                ("r0_ohm_per_km", "Zero-sequence resistance (ohm/km)", "number"),
                ("x0_ohm_per_km", "Zero-sequence reactance (ohm/km)", "number"),
                ("b0_us_per_km", "Zero-sequence charging susceptance (uS/km)", "number"),
                ("rated_voltage_kv", "Rated voltage (kV)", "number"),
                ("rated_current_a", "Rated current / ampacity (A)", "number"),
                ("thermal_limit_mva", "Thermal limit (MVA)", "number"),
                ("conductor_count", "Conductor count", "integer"),
            ),
        }
        specs = field_specs.get(element_type)
        if specs is None:
            self._branch_editor.setVisible(False)
            self._branch_editor_status.setText(
                "Dedicated engineering editor is currently available for Line and Cable objects."
            )
            return
        aliases = {
            "r1_ohm_per_km": "r1", "x1_ohm_per_km": "x1", "b1_us_per_km": "b1",
            "r0_ohm_per_km": "r0", "x0_ohm_per_km": "x0", "b0_us_per_km": "b0",
        }
        for field_name, label, _kind in specs:
            editor = QLineEdit(self._branch_editor)
            current = attributes.get(field_name)
            if current is None and field_name in aliases:
                current = attributes.get(aliases[field_name])
            editor.setText("" if current is None else str(current))
            editor.setObjectName(f"BranchEngineering_{field_name}")
            editor.setAccessibleName(label)
            editor.setAccessibleDescription(
                f"Edit {label} for project {element_type.upper()} object {object_id}. "
                "Blank optional values are left unchanged; changes are applied through the Application."
            )
            editor.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            self._branch_editor_form.addRow(label, editor)
            self._branch_editor_fields[field_name] = editor
        self._branch_editor_target = (scope, object_id, element_type)
        branch_focus_widgets = [
            *self._branch_editor_fields.values(),
            self._branch_clear_conductor_system,
            self._branch_editor_save,
        ]
        for previous, current in zip(branch_focus_widgets, branch_focus_widgets[1:]):
            if previous.window() is current.window():
                QWidget.setTabOrder(previous, current)
        self._branch_editor_status.setText(
            "Blank optional fields are left unchanged. Use the explicit checkbox to clear the optional "
            "physical conductor inventory; zero-sequence R/X must be supplied as a pair."
        )
        self._branch_editor.setVisible(True)

    def _save_branch_engineering_data(self) -> None:
        """Commit Line/Cable edits through the Application's immutable update command."""
        target = self._branch_editor_target
        if target is None:
            self._branch_editor_status.setText("Select a Line or Cable project object first.")
            return
        scope, object_id, element_type = target
        if scope != self._current_project_scope():
            self._branch_editor_status.setText("Project identity changed; reselect the equipment before editing.")
            self._branch_editor_target = None
            self._branch_editor.setVisible(False)
            self.refresh()
            return
        try:
            network = self._application.read_network()
            matches = tuple(
                element for element in (getattr(network, "elements", ()) or ())
                if str(getattr(element, "object_id", "")) == object_id
                and str(getattr(element, "element_type", "")).strip().casefold() == element_type
            )
            if len(matches) != 1:
                raise ValueError("The selected equipment identity is missing or ambiguous in the active project.")
            field_kinds = {
                "line": {
                    "name": "text", "resistance_ohm": "number", "reactance_ohm": "number",
                    "shunt_susceptance_siemens": "number", "zero_sequence_resistance_ohm": "number",
                    "zero_sequence_reactance_ohm": "number", "rate_mva": "number",
                },
                "cable": {
                    "name": "text", "length_km": "number", "r1_ohm_per_km": "number",
                    "x1_ohm_per_km": "number", "b1_us_per_km": "number", "r0_ohm_per_km": "number",
                    "x0_ohm_per_km": "number", "b0_us_per_km": "number", "rated_voltage_kv": "number",
                    "rated_current_a": "number", "thermal_limit_mva": "number", "conductor_count": "integer",
                },
            }[element_type]
            values: dict[str, Any] = {}
            for field_name, kind in field_kinds.items():
                raw = self._branch_editor_fields[field_name].text().strip()
                if kind == "text":
                    if raw:
                        values[field_name] = raw
                elif raw:
                    numeric = int(raw) if kind == "integer" else float(raw)
                    if kind != "integer" and not math.isfinite(numeric):
                        raise ValueError(f"{field_name} must be finite.")
                    values[field_name] = numeric
            pair = (
                ("zero_sequence_resistance_ohm", "zero_sequence_reactance_ohm")
                if element_type == "line" else ("r0_ohm_per_km", "x0_ohm_per_km")
            )
            if any(key in values for key in pair) and not all(key in values for key in pair):
                raise ValueError("Zero-sequence resistance and reactance must be entered together.")
            clear_conductor_system = self._branch_clear_conductor_system.isChecked()
            if clear_conductor_system:
                values["clear_conductor_system"] = True
            if not values:
                raise ValueError("Enter at least one engineering value before applying.")
            intent = SimpleNamespace(element_type=element_type, element_id=object_id, values=values)
            command = self._application.prepare_engineering_update(intent)
            result = self._application.execute(command)
            if getattr(result, "success", True) is False:
                raise ValueError(getattr(result, "message", None) or "Application rejected the engineering update.")
            self._branch_editor_status.setText("Engineering data update committed through Application.")
            self.refresh()
        except (ApplicationError, KeyError, RuntimeError, TypeError, ValueError) as exc:
            self._branch_editor_status.setText(f"Engineering data update rejected: {exc}")

    def inspect_selected_model_instances(self) -> None:
        """Route a catalogue model to its project-scoped instances and canonical Inspector."""
        equipment_type = self._selected_model_type
        if not isinstance(equipment_type, str) or not equipment_type.strip():
            self._status.setText("Select a model definition before inspecting project instances.")
            return
        self._project_type_filter = equipment_type.strip().casefold()
        self._selected_project_object_id = None
        self._project_details.clear()
        self._branch_editor_target = None
        self._branch_editor.setVisible(False)
        definition = self._equipment_registry.require(equipment_type)
        self._project_filter_label.setText(
            f"Showing project instances of {definition.display_name} ({equipment_type}). "
            "Select a row to open its canonical Properties Inspector."
        )
        self._tabs.setCurrentIndex(3)
        self._refresh_project_inventory()
        if self._project_table.rowCount() == 0:
            self._project_details.addItem(
                f"No {definition.display_name} instances are present in the active project."
            )
            self._status.setText(
                f"No project instances of {definition.display_name} were found; the shared model definition remains read-only."
            )
        else:
            self._status.setText(
                f"Found {self._project_table.rowCount()} {definition.display_name} project instance(s). "
                "Select one to edit through the canonical Properties Inspector."
            )

    def clear_project_type_filter(self) -> None:
        """Return the project inventory to its unfiltered read-model projection."""
        self._project_type_filter = None
        self._selected_project_object_id = None
        self._project_details.clear()
        self._branch_editor_target = None
        self._branch_editor.setVisible(False)
        self._project_filter_label.setText("Showing all project equipment.")
        self._refresh_project_inventory()

    def activate_selected_equipment(self) -> None:
        self._activate_type(self._selected_definition_type)

    def activate_selected_model(self) -> None:
        self._activate_type(self._selected_model_type)

    def _activate_type(self, equipment_type: str | None) -> None:
        if equipment_type is None:
            self._status.setText("Select a registered equipment/model definition first.")
            return
        definition = self._equipment_registry.require(equipment_type)
        active_tool_id = getattr(self._tool_manager, "active_tool_id", None)
        cancel_active_creation = active_tool_id is not None and active_tool_id != definition.tool_id
        if self._tool_activation_handler is not None:
            tool = self._tool_activation_handler(definition.tool_id, cancel_active_creation)
        else:
            tool = self._tool_manager.activate(
                definition.tool_id,
                cancel_active_creation=cancel_active_creation,
            )
        self._status.setText(
            f"Activated {definition.display_name} through the canonical ToolManager "
            f"({getattr(tool, 'tool_id', definition.tool_id)})."
        )

    def _on_application_event(self, event: object) -> None:
        """Marshal project/network lifecycle refreshes onto this widget thread."""
        if self._disposed or self._disposing:
            return
        self._refresh_requested.emit(event)

    def _refresh_from_event(self, _event: object) -> None:
        if self._disposed or self._disposing:
            return
        self.refresh()

    def dispose(self) -> None:
        """Release Application subscriptions; failed removals remain retryable."""
        if self._disposed:
            return
        self._disposing = True
        self._dispose_event_subscriptions()
        self._disposed = True
        self._disposing = False

    def _dispose_event_subscriptions(self) -> None:
        unsubscribe = getattr(self._event_bus, "unsubscribe", None)
        if self._subscriptions and not callable(unsubscribe):
            raise RuntimeError("Library Application event subscriptions cannot be released.")
        failures: list[BaseException] = []
        for event_type, callback in tuple(reversed(self._subscriptions)):
            try:
                unsubscribe(event_type, callback)
            except BaseException as exc:
                # Continue releasing independent subscriptions. Retain only
                # failed pairs so a later dispose() retries the exact remainder.
                failures.append(exc)
            else:
                self._subscriptions.remove((event_type, callback))
        if failures:
            raise BaseExceptionGroup(
                "Library Application event subscriptions remain pending disposal.",
                failures,
            )

    def _dispose_event_subscriptions_on_destroyed(self, _object: object | None = None) -> None:
        # Qt destruction callbacks must never propagate an exception. A normal
        # owner calls dispose() first and retains the widget if retry is needed.
        try:
            self.dispose()
        except BaseException:
            # QObject destruction is a last-resort safety net; explicit owner
            # teardown is responsible for retaining and retrying failed cleanup.
            return

    def activate_tab(self, tab_id: str) -> None:
        """Select one stable library navigation destination."""
        indices = {"equipment": 0, "models": 1, "providers": 2, "project": 3, "drawing_register": 4}
        if tab_id not in indices:
            raise KeyError(f"Unknown library destination: {tab_id!r}")
        self._tabs.setCurrentIndex(indices[tab_id])

    def set_navigation_bar_visible(self, visible: bool) -> None:
        """Show or hide the internal tab bar when an external canonical navigator owns page selection."""
        if not isinstance(visible, bool):
            raise TypeError("visible must be bool.")
        self._tabs.tabBar().setVisible(visible)

    def set_editor_context(self, context: object | None) -> None:
        """Refresh project-scoped inventory when the workspace context changes."""
        self.refresh()
