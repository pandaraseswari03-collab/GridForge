# ============================================================
# GridForge V2 — Application Composition Root
# ============================================================
# Author: Subhendu Mishra
# ============================================================

from __future__ import annotations

import logging
import sys
from collections.abc import Callable
from uuid import uuid4
from pathlib import Path

from core.application.bootstrap import create_application, recover_application
from core.application.recovery import ApplicationRecoveryComposition
from core.application import Application
from core.application.study_result_export import StudyResultExportService
from core.application.errors import ExecutionError
from core.application.events import ProjectLoaded
from core.application.services.sld_service import SLDService
from core.plugin_sdk import EngineeringPluginHost
from plugins.dwg_export import (
    DWGExportConfiguration,
    DWGExportPlugin,
    DWGExportWorkflow,
    DrawingPlan,
    SymbolProfile,
)
from plugins.motor_dynamics.plugin import MotorDynamicsPlugin
from plugins.generator_dynamics.solver_plugin import GeneratorSolverProviderPlugin
from plugins.load_dynamics.solver_plugin import LoadSolverProviderPlugin
from plugins.motor_dynamics.dashboard import MotorTelemetryDashboardWidget
from core.network.network import Network

from ui.canvas.canvas_composition import CanvasComposer, CanvasComposition, ReadOnlySLDViewport
from ui.control.control_surface_host import ControlSurfaceHost
from ui.control.control_workspace import ControlWorkspace
from ui.protection.protection_workspace import ProtectionWorkspace
from ui.instrumentation_wiring_navigation import InstrumentationWiringNavigator
from ui.canvas.grid_scene import GridScene
from ui.canvas.sld_canvas_projection import SLDCanvasProjection
from ui.canvas.sld_canvas_render_system import SLDCanvasRenderSystem
from ui.canvas.transient_playback_overlay import TransientSLDPlaybackOverlay
from ui.canvas.symbol_preview_item import SymbolPreviewItem
from ui.controllers.study_case_controller import StudyCaseController
from ui.panels.study_inspector import StudyInspectorWidget
from ui.core.controller import Controller
from ui.core.action_router import UIActionRouter
from ui.core.action_definition import ActionDefinition
from ui.core.action_catalog import build_action_definitions, surface_action_definitions
from ui.dialogs.command_palette import CommandPaletteDialog, GettingStartedDialog
from ui.dialogs.project_merge_head_selection import ProjectMergeHeadSelectionDialog
from ui.dialogs.project_merge_sld_comparison import ProjectMergeSLDComparisonWidget
from ui.core.tool_manager import ToolManager
from ui.bootstrap.presentation_bootstrap import PresentationBootstrap
from ui.core.qt import QApplication, QFileDialog, QMessageBox, QWidget, QGraphicsView, QVBoxLayout, QTabWidget, QTimer, Qt
from ui.events.sld_update_coordinator import SLDUpdateCoordinator
from ui.events.update_boundary import UIUpdateBoundary
from ui.lifecycle import UILifecycle
from ui.lifecycle.owned_timer_registry import OwnedTimerRegistry
from ui.lifecycle.project_close_controller import ProjectCloseController
from ui.main_window import MainWindow
from ui.panels.panel_presentation_bridge import PanelPresentationBridge
from ui.panels.messages_panel import MessagesPanelWidget
from ui.plugins.plugin_context import PluginContext
from ui.dialogs.recovery_artifact_manager import RecoveryArtifactManagerDialog
from ui.styling.style_manager import StyleManager
from ui.plugins.plugin_manager import PluginManager
from ui.projection.element_list_projection import ElementListProjection
from ui.projection.application_event_messages import ApplicationEventMessagesProjection
from ui.projection.project_hierarchy_projection import ProjectHierarchyProjection
from ui.projection.study_projection import StudyProjection
from ui.projection.ui_projection_coordinator import UIProjectionCoordinator
from ui.projection.validation_projection import ValidationProjection
from ui.projection.diagnostic_navigation import DiagnosticNavigationRouter, focus_sld_diagnostic_target
from ui.sld.sld_controller import SLDController
from ui.sld.sld_layer_manager_widget import SLDLayerManagerWidget
from ui.sld.sld_document import SLDDocument
from ui.sld.sld_projection_manager import SLDProjectionManager
from ui.sld.sld_state import SLDState
from ui.sld.selection_transform import prepare_selected_symbol_transforms
from ui.sld.sld_read_synchronizer import SLDReadSynchronizer
from ui.workspace.project_workspace import ProjectWorkspaceLifecycle
from ui.workspace.project_workspace_adapter import ProjectWorkspaceApplicationAdapter, ProjectWorkspaceChanged
from ui.workspace.workspace_controller import WorkspaceController
from ui.workspace.workspace_defaults import CONTROL_WORKSPACE_ID, LIBRARY_WORKSPACE_ID, PROTECTION_WORKSPACE_ID, SLD_WORKSPACE_ID, STUDY_WORKSPACE_ID, default_workspaces
from ui.workspace.workspace_manager import WorkspaceManager
from ui.workspace.workspace_realizer import WorkspaceRealizer
from ui.workspace.engineering_context import EngineeringContextStore
from ui.workspace.viewport_preference_store import ViewportPreferenceStore
from ui.workspace.viewport_state import ViewportState
from ui.tools.default_tool_registry import create_default_tool_factories
from ui.tools.tool_definition import contextual_tool_definitions
from ui.tools.tool_mode import ToolMode
from ui.tools.tool_settings import ToolSettings
from ui.editors.study.study_tool_runtime import StudyToolRuntime
from ui.editors.common.tool_icon_adapter import ToolIconAdapter
from ui.protection.protection_tools import ProtectionInteractionController
from core.application.commands.sld_commands import (
    AddSLDNodeCommand,
    RemoveSLDNodeCommand,
    SetSLDNodeTransformsCommand,
)
from core.application.commands.model_commands import CREATE_BUS, CreateBusCommand, CreateTransformerCommand
from core.application.commands.equipment_deletion import supports_equipment_delete
from core.application.commands.breaker_commands import CreateBreakerCommand
from core.application.commands.simple_wire_commands import CREATE_SIMPLE_WIRE
from core.application.commands.draft_commands import PasteDraftSelectionCommand
from ui.branding import BrandingService
from ui.splash_screen import StartupSplash
Cleanup = Callable[[], None]


def _append_owned_subscription_cleanup(
    operations: list[tuple[str, Cleanup]],
    resources: dict[str, object],
) -> None:
    """Detach composition-root observers before their owners are torn down."""
    engineering_context = resources.get("engineering_context")
    toolbar_observer = resources.get("engineering_context_toolbar_observer")
    action_observer = resources.get("engineering_context_action_observer")
    if engineering_context is not None:
        unsubscribe = getattr(engineering_context, "unsubscribe", None)
        if callable(unsubscribe):
            if callable(toolbar_observer):
                operations.append(("EngineeringContextStore.unsubscribe(toolbar)", lambda observer=toolbar_observer, release=unsubscribe: release(observer)))
            if callable(action_observer):
                operations.append(("EngineeringContextStore.unsubscribe(actions)", lambda observer=action_observer, release=unsubscribe: release(observer)))

    project_workspace_adapter = resources.get("project_workspace_adapter")
    workspace_observer = resources.get("project_workspace_observer")
    if project_workspace_adapter is not None:
        unsubscribe = getattr(project_workspace_adapter, "unsubscribe", None)
        if callable(unsubscribe) and callable(workspace_observer):
            operations.append(("ProjectWorkspaceApplicationAdapter.unsubscribe", lambda observer=workspace_observer, release=unsubscribe: release(observer)))

    layer_manager = resources.get("sld_layer_manager_panel")
    dispose_layer_manager = getattr(layer_manager, "dispose", None)
    if callable(dispose_layer_manager):
        operations.append(("SLDLayerManagerWidget.dispose", dispose_layer_manager))


def _run_cleanup_queue(
    owner: dict[str, object],
    *,
    key: str,
    operations: list[tuple[str, Cleanup]],
    stop_on_error: bool = False,
) -> list[tuple[str, BaseException]]:
    """Attempt pending cleanup once, retaining failures for retry only."""
    completed_key = f"{key}_completed"
    if owner.get(completed_key) is True:
        return []
    pending = owner.get(key)
    if pending is None:
        pending = list(operations)
        owner[key] = pending
    if not isinstance(pending, list):
        raise TypeError(f"Cleanup queue {key!r} is not a list.")

    errors: list[tuple[str, BaseException]] = []
    remaining: list[tuple[str, Cleanup]] = []
    for index, (context, cleanup) in enumerate(pending):
        try:
            cleanup()
        except BaseException as exc:
            try:
                exc.add_note(f"Cleanup operation: {context}")
            except BaseException:
                pass
            errors.append((context, exc))
            remaining.append((context, cleanup))
            if stop_on_error:
                remaining.extend(pending[index + 1 :])
                break

    if remaining:
        owner[key] = remaining
        owner.pop(completed_key, None)
    else:
        owner.pop(key, None)
        owner[completed_key] = True
    return errors


def _cleanup_startup_failure(resources: dict[str, object]) -> list[tuple[str, BaseException]]:
    operations: list[tuple[str, Cleanup]] = []
    for registry_key in ("ui_timer_registry", "workspace_sync_retry_registry"):
        registry = resources.get(registry_key)
        stop_all = getattr(registry, "stop_all", None)
        if callable(stop_all):
            operations.append((f"{registry_key}.stop_all", stop_all))

    ui_lifecycle = resources.get("ui_lifecycle")
    workspace_controller = resources.get("workspace_controller")
    if isinstance(ui_lifecycle, UILifecycle):
        # UILifecycle is the sole owner of WorkspaceController.close through
        # its workspace_teardown callback; stop here on failure and retain the
        # remaining cleanup operations for a later retry.
        operations.append(("UILifecycle.close", ui_lifecycle.close))
    else:
        adapter = resources.get("project_workspace_adapter")
        if isinstance(adapter, ProjectWorkspaceApplicationAdapter):
            operations.append(("ProjectWorkspaceApplicationAdapter.close_project", adapter.close_project))
        if isinstance(workspace_controller, WorkspaceController):
            operations.append(("WorkspaceController.close", workspace_controller.close))

    ui_update_boundary = resources.get("ui_update_boundary")
    if isinstance(ui_update_boundary, UIUpdateBoundary):
        operations.append(("UIUpdateBoundary.dispose", ui_update_boundary.dispose))
    _append_owned_subscription_cleanup(operations, resources)
    for key, workspace_type in (
        ("control_workspace", ControlWorkspace),
        ("protection_workspace", ProtectionWorkspace),
    ):
        workspace = resources.get(key)
        if isinstance(workspace, workspace_type):
            operations.append((f"{key}.dispose", workspace.dispose))

    canvas_composition = resources.get("canvas_composition")
    if isinstance(canvas_composition, CanvasComposition):
        operations.append(("CanvasComposition.dispose", canvas_composition.dispose))
    sld_controller = resources.get("sld_controller")
    if isinstance(sld_controller, SLDController):
        operations.append(("SLDController.dispose", sld_controller.dispose))

    window = resources.get("window")
    if isinstance(window, MainWindow):
        operations.append(("MainWindow.hide", window.hide))
    startup_splash = resources.get("startup_splash")
    if isinstance(startup_splash, StartupSplash):
        operations.append(("StartupSplash.close", startup_splash.close))
    motor_dynamics_dashboard = resources.get("motor_dynamics_dashboard")
    if isinstance(motor_dynamics_dashboard, MotorTelemetryDashboardWidget):
        # Release the exact event subscription before widget close. A failed
        # unsubscribe stops the queue here and leaves dispose() retryable.
        operations.append(("MotorTelemetryDashboardWidget.dispose", motor_dynamics_dashboard.dispose))
        operations.append(("MotorTelemetryDashboardWidget.close", motor_dynamics_dashboard.close))
    plugin_manager = resources.get("plugin_manager")
    if isinstance(plugin_manager, PluginManager):
        operations.append(("PluginManager.shutdown_all", plugin_manager.shutdown_all))
    engineering_plugin_host = resources.get("engineering_plugin_host")
    if isinstance(engineering_plugin_host, EngineeringPluginHost):
        operations.append(("EngineeringPluginHost.shutdown_all", engineering_plugin_host.shutdown_all))
    application = resources.get("application")
    if isinstance(application, Application):
        operations.append(("Application.shutdown", application.shutdown))

    errors = _run_cleanup_queue(
        resources,
        key="_gridforge_startup_cleanup_pending",
        operations=operations,
        stop_on_error=True,
    )
    logger = logging.getLogger(__name__)
    for context, error in errors:
        try:
            logger.error(
                "Startup-failure cleanup failed for %s: %s",
                context,
                error,
                exc_info=(type(error), error, error.__traceback__),
            )
        except BaseException:
            pass
    return errors


def _shutdown_components(
    *,
    ui_lifecycle: UILifecycle,
    workspace_controller: WorkspaceController,
    ui_update_boundary: UIUpdateBoundary,
    plugin_manager: PluginManager,
    engineering_plugin_host: EngineeringPluginHost | None = None,
    motor_dynamics_dashboard: MotorTelemetryDashboardWidget | None = None,
    application: Application | None = None,
    control_workspace: ControlWorkspace | None = None,
    protection_workspace: ProtectionWorkspace | None = None,
    sld_controller: SLDController | None = None,
    cleanup_state: dict[str, object] | None = None,
) -> None:
    owner = cleanup_state if cleanup_state is not None else {}
    operations: list[tuple[str, Cleanup]] = []
    for registry_key in ("ui_timer_registry", "workspace_sync_retry_registry"):
        registry = owner.get(registry_key)
        stop_all = getattr(registry, "stop_all", None)
        if callable(stop_all):
            operations.append((f"{registry_key}.stop_all", stop_all))

    # UILifecycle owns document close, workspace teardown and editor cleanup.
    # It must succeed before dependent workspace services are disposed.
    # WorkspaceController.close is not queued separately because it is already
    # the UILifecycle workspace_teardown callback.
    operations.append(("UILifecycle.close", ui_lifecycle.close))
    operations.append(("UIUpdateBoundary.dispose", ui_update_boundary.dispose))
    _append_owned_subscription_cleanup(operations, owner)
    if control_workspace is not None:
        operations.append(("ControlWorkspace.dispose", control_workspace.dispose))
    if protection_workspace is not None:
        operations.append(("ProtectionWorkspace.dispose", protection_workspace.dispose))
    if sld_controller is not None:
        operations.append(("SLDController.dispose", sld_controller.dispose))
    if motor_dynamics_dashboard is not None:
        dispose_dashboard = getattr(motor_dynamics_dashboard, "dispose", None)
        if callable(dispose_dashboard):
            operations.append(("MotorTelemetryDashboardWidget.dispose", dispose_dashboard))
        operations.append(("MotorTelemetryDashboardWidget.close", motor_dynamics_dashboard.close))
    operations.append(("PluginManager.shutdown_all", plugin_manager.shutdown_all))
    if engineering_plugin_host is not None:
        operations.append(("EngineeringPluginHost.shutdown_all", engineering_plugin_host.shutdown_all))
    if application is not None:
        operations.append(("Application.shutdown", application.shutdown))

    errors = _run_cleanup_queue(
        owner,
        key="_gridforge_shutdown_cleanup_pending",
        operations=operations,
        stop_on_error=True,
    )
    if errors:
        raise BaseExceptionGroup(
            "One or more application shell resources failed to dispose; failed operations remain retryable.",
            [error for _context, error in errors],
        )


def _build_application_impl(
    resources: dict[str, object],
    *,
    application_override: Application | None = None,
    staging_project_id: str | None = None,
    show_window: bool = True,
    dwg_export_configuration: DWGExportConfiguration | None = None,
    dwg_plan_builder_factory: Callable[[Application], Callable[[str, SymbolProfile], DrawingPlan]] | None = None,
) -> tuple[QApplication, MainWindow, PluginManager, WorkspaceController, UIUpdateBoundary, UILifecycle]:
    if (dwg_export_configuration is None) != (dwg_plan_builder_factory is None):
        raise ValueError(
            "DWG export activation requires both an explicit DWGExportConfiguration "
            "and a host-owned plan-builder factory."
        )
    if dwg_export_configuration is not None and not isinstance(
        dwg_export_configuration, DWGExportConfiguration
    ):
        raise TypeError("dwg_export_configuration must be DWGExportConfiguration or None.")
    if dwg_plan_builder_factory is not None and not callable(dwg_plan_builder_factory):
        raise TypeError("dwg_plan_builder_factory must be callable or None.")
    if dwg_export_configuration is not None:
        resources["dwg_export_configuration"] = dwg_export_configuration
        resources["dwg_plan_builder_factory"] = dwg_plan_builder_factory
    if application_override is not None and not isinstance(application_override, Application):
        raise TypeError("application_override must be an Application or None.")
    if staging_project_id is not None and (
        not isinstance(staging_project_id, str) or not staging_project_id.strip()
    ):
        raise ValueError("staging_project_id must be a non-empty string or None.")
    ui_timer_registry = resources.setdefault("ui_timer_registry", OwnedTimerRegistry())
    workspace_sync_retry_registry = resources.setdefault(
        "workspace_sync_retry_registry", OwnedTimerRegistry()
    )
    app = QApplication.instance()
    if app is None: app = QApplication(sys.argv)
    branding = BrandingService()
    resources["branding"] = branding

    # Application identity belongs to the shared QApplication. A recovery
    # candidate reuses the active shell's instance and must not mutate its
    # product metadata or global window icon before candidate validation/commit.
    # The initial visible shell establishes identity exactly once.
    if show_window:
        branding.apply_application_identity(app)
    viewport_preference_store = ViewportPreferenceStore()
    resources["viewport_preference_store"] = viewport_preference_store

    def _save_viewport_preference(view_id: str, state: ViewportState) -> None:
        viewport_preference_store.save(view_id, state)
        lifecycle = resources.get("project_workspace_lifecycle")
        view_manager = getattr(lifecycle, "views", None)
        view = view_manager.get(view_id) if callable(getattr(view_manager, "get", None)) else None
        if view is not None:
            view.viewport = state

    startup_splash = StartupSplash(app, branding)
    resources["startup_splash"] = startup_splash
    if show_window:
        startup_splash.show(f"Starting {branding.PRODUCT_NAME} {branding.version}…")
        # Give Qt a real paint cycle and enforce a short minimum splash duration
        # so the canonical logo is actually visible before startup work proceeds.
        startup_splash.hold()
    style_manager = StyleManager()
    startup_splash.status("Initializing application style…")
    # Recovery staging reuses the active shell's QApplication. Its
    # application-wide stylesheet and style-token property are already
    # authoritative; do not mutate them before the candidate is committed.
    # Candidate widgets inherit the active application's existing styling.
    if show_window:
        style_manager.apply(app)
    startup_splash.status("Initializing engineering application…")
    gridforge_application = (
        application_override
        if application_override is not None
        else create_application(Network())
    )
    resources["application"] = gridforge_application
    # Engineering plugins have a lifecycle owner separate from UI composition.
    # This composition root explicitly opts Motor Dynamics in and passes only
    # its existing Application-owned registration adapter; no services are cloned.
    engineering_plugin_host = EngineeringPluginHost(gridforge_application)
    resources["engineering_plugin_host"] = engineering_plugin_host
    if dwg_export_configuration is not None:
        # DWG export is opt-in. The caller supplies the exact ODA executable and
        # reviewed SymbolRegistry; no path, catalogue or coordinate mapping is
        # inferred by the composition root.
        dwg_export_plugin = DWGExportPlugin()
        engineering_plugin_host.activate(
            dwg_export_plugin,
            services={"dwg_export_configuration": dwg_export_configuration},
        )
        resources["dwg_export_plugin"] = dwg_export_plugin
    motor_dynamics_plugin = MotorDynamicsPlugin()
    engineering_plugin_host.activate(
        motor_dynamics_plugin,
        services={
            "motor_dynamics_composition": gridforge_application.motor_dynamics_composition,
        },
    )
    # Generator solver registration is an explicit engineering-plugin lifecycle.
    # Its provider remains independent of the legacy StudyService adapter until
    # a canonical generator transient solver and project exchange binder exist.
    generator_solver_plugin = GeneratorSolverProviderPlugin()
    engineering_plugin_host.activate(generator_solver_plugin, services={})
    # Load ZIP demand is an independent algebraic provider; other load families
    # remain unadvertised until their numerical adapters are implemented.
    load_solver_plugin = LoadSolverProviderPlugin()
    engineering_plugin_host.activate(load_solver_plugin, services={})
    startup_splash.status("Initializing SLD presentation…")
    sld_projection_manager = SLDProjectionManager(); sld_read_synchronizer = SLDReadSynchronizer(sld_projection_manager, application=gridforge_application)
    resources["sld_projection_manager"] = sld_projection_manager

    def serialize_sld(document: SLDDocument) -> dict:
        if not isinstance(document, SLDDocument): raise TypeError("Persistent presentation must be an SLDDocument")
        return document.to_dict()

    def deserialize_sld(data: dict) -> SLDDocument:
        document = SLDDocument.from_dict(
            data,
            default_symbol_presentation_factory=presentation_bootstrap.default_symbol_presentation,
        )
        if not isinstance(document, SLDDocument): raise TypeError("Persistent presentation must deserialize to an SLDDocument")
        return document

    startup_splash.status("Preparing workspaces and engineering tools…")
    workspace_manager = WorkspaceManager(definitions={definition.workspace_id: definition for definition in default_workspaces()}, default_workspace_id=SLD_WORKSPACE_ID)
    from ui.workspace.workspace_preference_store import WorkspacePreferenceStore
    workspace_preference_store = WorkspacePreferenceStore()
    presentation_bootstrap = PresentationBootstrap.create(workspace_manager=workspace_manager, application=gridforge_application, sld_read_synchronizer=sld_read_synchronizer)
    equipment_registry = presentation_bootstrap.equipment_registry
    controller = Controller(application=gridforge_application); canvas_composer = CanvasComposer(); canvas_preparation = canvas_composer.prepare(controller=controller)
    resources["controller"] = controller
    tool_registry = create_default_tool_factories(
        controller=controller,
        application=gridforge_application,
        selection_manager=canvas_preparation.selection_manager,
        snap_system=canvas_preparation.snap_system,
        preview_layer=canvas_preparation.preview_layer,
        symbol_registry=presentation_bootstrap.symbol_registry,
    )
    tool_manager = ToolManager(
        controller=controller,
        application=gridforge_application,
        selection_manager=canvas_preparation.selection_manager,
        snap_system=canvas_preparation.snap_system,
        tool_registry=tool_registry,
        preview_layer=canvas_preparation.preview_layer,
        equipment_registry=equipment_registry,
    )
    # Construct the one canonical SLD controller as soon as its authoritative
    # projection manager and shared interaction dependencies exist. The active
    # document is registered later, after project activation creates it.
    sld_state = SLDState(
        selection_manager=canvas_preparation.selection_manager,
        tool_manager=tool_manager,
    )
    sld_controller = SLDController(
        state=sld_state,
        projection_manager=sld_projection_manager,
        application=gridforge_application,
        auto_subscribe=False,
    )
    resources["sld_controller"] = sld_controller
    sld_controller.subscribe()
    sld_canvas_projection = SLDCanvasProjection(
        read_model_provider=sld_projection_manager.read_model,
    )
    sld_canvas_render_system = SLDCanvasRenderSystem(
        scene=canvas_preparation.scene,
        item_factory=presentation_bootstrap.sld_graphics_item_factory,
        semantic_realization=presentation_bootstrap.semantic_realization,
        snap_system=canvas_preparation.snap_system,
    )
    # The comparison editor owns an independent scene and renderer. It has no
    # ToolManager, selection manager, snap system, or route-edit authority.
    comparison_scene = GridScene()
    comparison_projection = SLDCanvasProjection(
        read_model_provider=sld_projection_manager.read_model,
    )
    comparison_render_system = SLDCanvasRenderSystem(
        scene=comparison_scene,
        item_factory=presentation_bootstrap.sld_graphics_item_factory,
        semantic_realization=presentation_bootstrap.semantic_realization,
    )

    def _resolve_comparison_document(document_id: str):
        try:
            document = project_workspace_lifecycle.documents.require(document_id)
        except KeyError:
            return None
        return document if isinstance(document, SLDDocument) else None

    comparison_viewport = ReadOnlySLDViewport(
        scene=comparison_scene,
        projection=comparison_projection,
        render_system=comparison_render_system,
        document_resolver=_resolve_comparison_document,
        viewport_state_loader=viewport_preference_store.load,
        viewport_state_saver=_save_viewport_preference,
    )
    canvas_composition = canvas_composer.compose(
        controller=controller,
        tool_manager=tool_manager,
        preparation=canvas_preparation,
        sld_controller=sld_controller,
        parent=None,
        sld_canvas_projection=sld_canvas_projection,
        sld_canvas_render_system=sld_canvas_render_system,
        comparison_viewport=comparison_viewport,
    )
    resources["canvas_composition"] = canvas_composition
    control_workspace = ControlWorkspace(
        application=gridforge_application,
        controller=controller,
        selection_manager=canvas_preparation.selection_manager,
        parent=None,
        auto_bind_selection=False,
    )
    resources["control_workspace"] = control_workspace
    control_workspace.bind_selection_manager()
    protection_workspace = ProtectionWorkspace(
        application=gridforge_application,
        selection_manager=canvas_preparation.selection_manager,
        parent=None,
        auto_subscribe=False,
    )
    resources["protection_workspace"] = protection_workspace
    protection_workspace.subscribe()
    sld_tool_definitions = contextual_tool_definitions(
        tool_manager.get_tool_ids(),
        editor_type="sld",
    )
    tool_manager.configure_tool_settings(sld_tool_definitions)
    control_tool_definitions = control_workspace.tool_definitions
    protection_tool_definitions = ProtectionInteractionController.TOOL_DEFINITIONS
    study_tool_runtime = StudyToolRuntime(application=gridforge_application)
    study_tool_definitions = study_tool_runtime.definitions
    contextual_tool_definitions_all = (
        *sld_tool_definitions,
        *control_tool_definitions,
        *protection_tool_definitions,
        *study_tool_definitions,
    )
    # Tool-shaft presentation is deliberately separate from the equipment
    # palette. ToolIconAdapter may reuse SymbolRegistry definitions, but
    # ToolDefinition remains the sole tool identity input.
    _tool_icon_adapter = ToolIconAdapter(presentation_bootstrap.symbol_registry)

    def _tool_icon(definition):
        return _tool_icon_adapter.icon_for(definition)

    def _selected_sld_ids() -> tuple[object, ...]:
        """Return only identities owned by the shared SLD selection domains."""
        manager = canvas_composition.selection_manager
        return tuple(dict.fromkeys(
            identity
            for domain in (manager.NODE, manager.CONNECTION, manager.TERMINAL)
            for identity in manager.get_selected_ids(domain=domain)
        ))

    def _select_library_project_object(object_id: str) -> None:
        """Resolve Library project identity into the canonical SLD Properties selection."""
        _activate_workspace(SLD_WORKSPACE_ID, "sld")
        canvas_composition.selection_manager.select_single(
            object_id,
            domain=canvas_composition.selection_manager.NODE,
        )
        engineering_context.update(selected_ids=(object_id,))

    def _activate_library_tool(tool_id: str, cancel_active_creation: bool) -> object:
        """Switch to the SLD editor before activating a catalogue placement tool."""
        _activate_workspace(SLD_WORKSPACE_ID, "sld")
        return tool_manager.activate(
            tool_id,
            cancel_active_creation=cancel_active_creation,
        )

    workspace_surface_host = ControlSurfaceHost(
        surfaces={
            "sld": canvas_composition.widget,
            "control": control_workspace.editor_canvas,
            "protection": protection_workspace.editor_canvas,
        },
        application=gridforge_application,
        tool_definitions=contextual_tool_definitions_all,
        tool_activator=controller.set_tool,
        tool_activators={
            "sld": controller.set_tool,
            "control": control_workspace.activate_tool_id,
            "protection": protection_workspace.activate_tool_id,
            "study": study_tool_runtime.activate,
        },
        tool_active_providers={
            "sld": lambda: tool_manager.active_tool_id,
            "control": lambda: control_workspace.active_tool_id,
            "protection": lambda: protection_workspace.active_tool_id,
            "study": lambda: study_tool_runtime.active_tool_id,
        },
        tool_settings_provider=lambda editor_type, tool_id: (
            tool_manager.get_existing_tool_settings(tool_id) if editor_type == "sld" else None
        ),
        icon_provider=_tool_icon,
        study_runtime=study_tool_runtime,
        equipment_registry=equipment_registry,
        tool_manager=tool_manager,
        control_explorer=control_workspace.editor_explorer,
        project_selection_handler=_select_library_project_object,
        tool_activation_handler=_activate_library_tool,
        parent=None,
    )
    resources["workspace_surface_host"] = workspace_surface_host
    plugin_manager = PluginManager(); resources["plugin_manager"] = plugin_manager; plugin_manager.define_defaults(); plugin_manager.load_all(); plugin_registry = plugin_manager.registry
    canvas_entry = plugin_registry.get_entry("canvas"); panels_entry = plugin_registry.get_entry("panels")
    if canvas_entry is None: raise RuntimeError("CanvasPlugin is not registered.")
    if panels_entry is None: raise RuntimeError("PanelsPlugin is not registered.")
    canvas_plugin = canvas_entry.plugin; panels_plugin = panels_entry.plugin; set_composition = getattr(canvas_plugin, "set_composition", None)
    if not callable(set_composition): raise RuntimeError("CanvasPlugin does not expose set_composition().")
    set_composition(canvas_composition); panel_presentation_bridge = PanelPresentationBridge(panels_plugin)
    set_workspace_surface = getattr(canvas_plugin, "set_workspace_surface", None)
    if not callable(set_workspace_surface): raise RuntimeError("CanvasPlugin does not expose set_workspace_surface().")
    set_workspace_surface(workspace_surface_host)

    # ShellPlugin owns the visible central widget composition. It requires a
    # distinct root widget so that its QVBoxLayout never becomes a child
    # layout of the GraphicsView that it is intended to contain.
    root_widget = QWidget()
    root_widget.setObjectName("GridForgeShellRoot")
    window = MainWindow(controller=controller, plugin_registry=plugin_registry, central_surface=root_widget)
    resources["window"] = window
    # The engineering plugin stays headless; the composition root explicitly
    # attaches its optional telemetry projection to the Study workspace.
    motor_dynamics_dashboard = MotorTelemetryDashboardWidget(
        motor_dynamics_plugin.read_models,
        event_bus=gridforge_application.event_bus,
        auto_subscribe=False,
    )
    # Retain the partially constructed dashboard before acquiring its external
    # Application subscription, so startup rollback can retry a failed release.
    resources["motor_dynamics_dashboard"] = motor_dynamics_dashboard
    motor_dynamics_dashboard.subscribe()
    icon = branding.icon()
    if icon is not None:
        window.setWindowIcon(icon)
    window.setWindowTitle(branding.DEFAULT_TITLE)

    action_router = UIActionRouter()
    workspace_surface_host.set_action_router(action_router)
    engineering_context = EngineeringContextStore()
    resources["engineering_context"] = engineering_context
    def _refresh_contextual_toolbar(_context: object) -> None:
        window.refresh_contextual_toolbar()

    resources["engineering_context_toolbar_observer"] = _refresh_contextual_toolbar
    engineering_context.subscribe(_refresh_contextual_toolbar)

    def _editor_context_factory(workspace_id: str, area: object, editor: object, region_id: str) -> object:
        editor_type = str(getattr(editor, "editor_type", "sld"))
        active_tool = workspace_surface_host.active_tool_id_for(editor_type)
        definition = workspace_surface_host.tool_definition_for(editor_type, active_tool)
        # The shared SelectionManager is the SLD selection authority only.
        # Other editor disciplines must not inherit hidden/late SLD selection.
        selected_ids = (
            tuple(str(value) for value in _selected_sld_ids())
            if editor_type == "sld"
            else ()
        )
        engineering = engineering_context.current.with_updates(
            project_id=getattr(getattr(gridforge_application.project_lifecycle, "context", None), "project_id", None),
            document_id=project_workspace_lifecycle.documents.active_document_id,
            discipline=editor_type,
            active_tool=active_tool,
            selected_ids=selected_ids,
        )
        mode = ToolMode.IDLE
        settings = None
        if definition is not None:
            if definition.default_mode:
                try:
                    mode = ToolMode(definition.default_mode)
                except ValueError:
                    mode = ToolMode.IDLE
            retained = tool_manager.get_existing_tool_settings(definition.tool_id) if editor_type == "sld" else None
            settings = retained if retained is not None else ToolSettings(definition.tool_id, definitions=definition.settings)
        from ui.workspace.engineering_context import EditorContext
        region = next((item for item in getattr(editor, "regions", ()) if item.region_id == region_id), None)
        return EditorContext(
            workspace=workspace_id,
            workspace_id=workspace_id,
            area=area,
            editor=editor,
            editor_id=str(getattr(editor, "editor_id", editor_type)),
            region=region,
            project_id=engineering.project_id,
            document_id=engineering.document_id,
            engineering=engineering,
            selection_context={"selected_ids": selected_ids},
            active_tool=active_tool,
            tool_mode=mode,
            tool_settings=settings,
            interaction_state={},
            view_state={},
            presentation_state={"apply_tool_settings": controller.apply_active_tool_settings},
        )

    workspace_realizer = WorkspaceRealizer(
        main_window=window,
        editor_host=workspace_surface_host,
        context_factory=_editor_context_factory,
    )
    workspace_controller = WorkspaceController(
        manager=workspace_manager,        realizer=workspace_realizer,
        preference_store=workspace_preference_store,
    )
    resources["workspace_controller"] = workspace_controller
    project_workspace_lifecycle = ProjectWorkspaceLifecycle(
        workspace_controller=workspace_controller,
    )
    resources["project_workspace_lifecycle"] = project_workspace_lifecycle
    # Complete the canonical controller/lifecycle graph now that the workspace
    # host exists. SLDController is created earlier because Canvas composition
    # depends on it, so lifecycle ownership is attached explicitly here.
    sld_controller.bind_workspace_lifecycle(project_workspace_lifecycle)
    project_workspace_adapter = ProjectWorkspaceApplicationAdapter(
        application=gridforge_application,
        lifecycle=project_workspace_lifecycle,
        default_symbol_presentation_factory=presentation_bootstrap.default_symbol_presentation,
        viewport_preference_store=viewport_preference_store,
    )
    resources["project_workspace_adapter"] = project_workspace_adapter

    def _open_drawing_source_document(
        project_id: str,
        activation_generation: int,
        document_id: str,
    ) -> None:
        """Resolve a recorded source identity and activate it through the canonical workspace transaction."""
        # The adapter verifies project identity, activation generation and
        # the exact SLDDocument identity before invoking the guarded transition.
        project_workspace_adapter.activate_document_for_project(
            project_id,
            activation_generation,
            document_id,
        )

    workspace_surface_host.set_drawing_source_document_navigation_handler(
        _open_drawing_source_document
    )

    if dwg_export_configuration is not None:
        dwg_export_plugin = resources.get("dwg_export_plugin")
        if not isinstance(dwg_export_plugin, DWGExportPlugin):
            raise RuntimeError("Configured DWG export plugin was not activated by the engineering host.")
        plan_builder = dwg_plan_builder_factory(gridforge_application)
        if not callable(plan_builder):
            raise TypeError("dwg_plan_builder_factory must return a callable plan builder.")
        resources["dwg_export_workflow"] = DWGExportWorkflow(
            plan_builder,
            dwg_export_plugin.export_service.export,
        )

    def _configured_dwg_export_handler():
        workflow = resources.get("dwg_export_workflow")
        if workflow is None:
            return None
        from ui.plugins.dwg_export_actions import create_dwg_export_workflow_handler
        return create_dwg_export_workflow_handler(workflow, application=gridforge_application)

    workspace_surface_host.set_drawing_export_handler(_configured_dwg_export_handler())

    def _open_comparison_document_for_editing(document_id: str) -> None:
        """Promote the comparison document through canonical workspace activation."""
        try:
            project_workspace_adapter.activate_document(document_id)
        except Exception as exc:
            QMessageBox.critical(window, "Open SLD for Editing", str(exc))

    comparison_viewport.set_document_activator(_open_comparison_document_for_editing)

    def _capture_active_viewport() -> None:
        document_id = canvas_composition.surface.document_id
        if not isinstance(document_id, str) or not document_id:
            return
        center = canvas_composition.view.mapToScene(
            canvas_composition.view.viewport().rect().center()
        )
        state = ViewportState(
            center_x=float(center.x()),
            center_y=float(center.y()),
            zoom=canvas_composition.navigation_controller.get_zoom_level(),
        )
        _save_viewport_preference(f"{document_id}:sld", state)

    def _restore_document_viewport(document: object | None) -> None:
        document_id = getattr(document, "document_id", None)
        if not isinstance(document_id, str) or not document_id:
            return
        state = viewport_preference_store.load(f"{document_id}:sld")
        if state is None:
            return
        canvas_composition.navigation_controller.set_zoom_level(state.zoom)
        canvas_composition.view.centerOn(state.center_x, state.center_y)

    pending_viewport_restore: dict[str, str | None] = {"document_id": None}

    def _activate_sld_presentation(document: object | None) -> None:
        # Capture the outgoing view before the editor host replaces its document.
        # Restore is deferred until after the next complete canvas snapshot has
        # reconciled; otherwise the surface's session-local fallback can overwrite
        # the persistent preference during that reconciliation.
        _capture_active_viewport()
        viewport_preference_store.sync()
        workspace_surface_host.set_sld_document(document)
        document_id = getattr(document, "document_id", None)
        canvas_composition.selection_projection.on_document_activated(
            document_id if isinstance(document_id, str) and document_id else None
        )
        pending_viewport_restore["document_id"] = (
            document_id if isinstance(document_id, str) and document_id else None
        )
        valid_document_ids = {
            item.document_id
            for item in project_workspace_lifecycle.documents.documents()
            if isinstance(getattr(item, "document_id", None), str)
        }
        tool_manager.prune_suspended_creation_documents(valid_document_ids)
        if isinstance(document_id, str) and document_id:
            tool_manager.restore_suspended_creation_for_document(document_id)

    def _persist_viewport_change(*_args: object) -> None:
        _capture_active_viewport()

    canvas_composition.navigation_controller.add_zoom_changed_listener(
        _persist_viewport_change
    )
    canvas_composition.view.horizontalScrollBar().valueChanged.connect(
        _persist_viewport_change
    )
    canvas_composition.view.verticalScrollBar().valueChanged.connect(
        _persist_viewport_change
    )
    project_workspace_adapter.configure_presentation_activation_bridge(
        _activate_sld_presentation
    )
    def _guard_document_switch_with_pending_draft():
        # Already-placed equipment belongs to the per-document DraftNetwork.
        # Preserve the separate in-progress CreationDraft (configuration,
        # acquired endpoints, placement and preview identity) before ending
        # its pointer interaction. The presentation bridge restores it when
        # this document becomes active again.
        tool_manager.suspend_active_creation_for_document_switch()

    project_workspace_adapter.configure_document_transition_guard(
        _guard_document_switch_with_pending_draft
    )
    # All SLDController document activation requests must pass through the same
    # workspace transaction used by the document tabs and lifecycle guards.
    sld_controller.bind_document_activation_handler(project_workspace_adapter.activate_document)

    def _reset_interaction_for_project_transition():
        # Project replacement is not a document switch: discard suspended
        # in-memory CreationDrafts rather than carrying them into another project.
        tool_manager.clear_suspended_creation_states()
        # Project replacement discards transient placement state; unlike a
        # document switch, it must not persist that state into the old project.
        controller.clear_tool()
        controller.set_tool("select")

        # If the Application/lifecycle transition fails, leave the still-active
        # old project in a deterministic safe interaction mode. Never recreate
        # the discarded creation session or its stale preview.
        def restore_safe_interaction() -> None:
            controller.set_tool("select")

        return restore_safe_interaction

    project_workspace_adapter.configure_project_transition_guard(
        _reset_interaction_for_project_transition
    )

    status_plugin = None

    def _refresh_status() -> None:
        project_context = getattr(gridforge_application.project_lifecycle, "context", None)
        project_name = getattr(project_context, "name", None)
        active_document = project_workspace_lifecycle.documents.active_document
        document_name = getattr(active_document, "name", None)
        title = f"{branding.PRODUCT_NAME} — {project_name}" if project_name else branding.DEFAULT_TITLE
        if document_name:
            title += f" — {document_name}"
        window.setWindowTitle(title)
        canvas_composition.surface.set_document_title(document_name or project_name)
        workspace_surface_host.refresh_sld_document_tabs()
        project_revision = gridforge_application.revision
        revision = (
            f"M{project_revision.model_revision}/T{project_revision.topology_revision}/"
            f"P{project_revision.presentation_revision} · saved#{project_revision.persisted_revision}"
        )
        window.refresh_engineering_chrome(
            project_name=project_name,
            project_id=getattr(project_context, "project_id", None),
            revision=revision if project_context is not None else None,
            dirty=project_workspace_adapter.is_dirty,
            active_workspace_id=workspace_controller.active_workspace_id,
        )
        if status_plugin is not None:
            status_plugin.refresh_authoritative_state()

    def _new_project() -> None:
        project_workspace_adapter.new_project(name="Untitled Project")
        _refresh_status()

    def _open_project() -> None:
        path, _ = QFileDialog.getOpenFileName(window, "Open GridForge Project", "", "GridForge Project (*.gridforge);;All Files (*)")
        if path:
            project_workspace_adapter.open_project(path)
            _refresh_status()

    def _save_project() -> None:
        context = gridforge_application.project_lifecycle.context
        path = str(context.path) if context is not None and context.path is not None else ""
        if not path:
            _save_project_as()
            return
        project_workspace_adapter.save_project()
        _refresh_status()

    def _choose_save_as_path(context: object) -> str | None:
        path, _ = QFileDialog.getSaveFileName(
            window,
            "Save GridForge Project",
            "",
            "GridForge Project (*.gridforge)",
        )
        return path or None

    def _save_project_as() -> None:
        path = _choose_save_as_path(gridforge_application.project_lifecycle.context)
        if path:
            project_workspace_adapter.save_project_as(path)
            _refresh_status()

    def _open_project_merge_preview() -> None:
        """Open a read-only selector for the active project's persisted revision DAG."""
        records = gridforge_application.project_merge_revision_records
        if len(records) < 2:
            QMessageBox.information(
                window,
                "Compare Project Revisions",
                "At least two persisted branch heads are required. Save revisions and "
                "import or create a second branch before comparing.",
            )
            return

        def _create_merge_comparison_widget(preview):
            def _viewport_factory(parent):
                scene = GridScene()
                projection = SLDCanvasProjection(
                    read_model_provider=sld_projection_manager.read_model,
                )
                renderer = SLDCanvasRenderSystem(
                    scene=scene,
                    item_factory=presentation_bootstrap.sld_graphics_item_factory,
                    semantic_realization=presentation_bootstrap.semantic_realization,
                )
                return ReadOnlySLDViewport(
                    scene=scene,
                    projection=projection,
                    render_system=renderer,
                    document_resolver=lambda _document_id: None,
                    parent=parent,
                )

            return ProjectMergeSLDComparisonWidget(
                baseline_snapshot=preview.baseline_snapshot,
                incoming_snapshot=preview.incoming_snapshot,
                viewport_factory=_viewport_factory,
                default_symbol_presentation_factory=presentation_bootstrap.default_symbol_presentation,
                parent=None,
            )

        def _validate_and_activate_merge(resolved_candidate):
            from core.application.project_merge_validation import ProjectMergeCandidateValidator

            validated = ProjectMergeCandidateValidator.validate(resolved_candidate)
            gridforge_application.activate_project_merge(validated)
            _refresh_status()

        ProjectMergeHeadSelectionDialog(
            application=gridforge_application,
            revision_records=records,
            comparison_widget_factory=_create_merge_comparison_widget,
            on_apply_merge=_validate_and_activate_merge,
            parent=window,
        ).exec()

    def _duplicate_project(mode: str) -> None:
        context = gridforge_application.project_lifecycle.context
        if context is None or context.path is None:
            QMessageBox.warning(
                window,
                "Duplicate Project",
                "Save the active project before creating a clone or fork.",
            )
            return
        if project_workspace_adapter.is_dirty:
            QMessageBox.warning(
                window,
                "Duplicate Project",
                "Save the active project before creating a clone or fork. "
                "The duplicate is created from the saved package.",
            )
            return
        action_label = "Clone" if mode == "clone" else "Fork"
        default_path = str(
            Path(str(context.path)).with_name(
                f"{Path(str(context.path)).stem} {action_label}.gridforge"
            )
        )
        target_path, _ = QFileDialog.getSaveFileName(
            window,
            f"{action_label} GridForge Project",
            default_path,
            "GridForge Project (*.gridforge)",
        )
        if not target_path:
            return
        target = Path(target_path)
        if target.suffix.lower() != ".gridforge":
            target = target.with_suffix(".gridforge")
        try:
            duplicate = project_workspace_adapter.duplicate_project(
                str(target),
                mode=mode,
                name=target.stem,
            )
        except (OSError, RuntimeError, TypeError, ValueError) as exc:
            QMessageBox.critical(
                window,
                f"{action_label} Project Failed",
                str(exc),
            )
            return
        result_label = "Cloned" if mode == "clone" else "Forked"
        QMessageBox.information(
            window,
            f"Project {result_label}",
            f"{duplicate.name} was created at {target}. "
            "The currently open project and workspace were not changed.",
        )

    def _close_project() -> None:
        close_controller.request_close()
        _refresh_status()

    explorer_tabs: QTabWidget | None = None
    layer_manager_panel: SLDLayerManagerWidget | None = None

    def _show_layer_manager() -> None:
        # Layer management is a tab in the canonical SLD Explorer Region.
        # The menu action reveals that region rather than constructing a
        # second panel or a parallel layer-management surface.
        _activate_workspace(SLD_WORKSPACE_ID, "sld")
        if explorer_tabs is not None and layer_manager_panel is not None:
            explorer_tabs.setCurrentWidget(layer_manager_panel)
        workspace_surface_host.set_region_visible("sld", "explorer", True)
        if layer_manager_panel is not None:
            layer_manager_panel.refresh()

    def _show_equipment_browser() -> None:
        # Open the Explorer Region and focus its Equipment tab. This is an
        # explicit show operation, not a toggle that could hide an already
        # visible engineering panel.
        _activate_workspace(SLD_WORKSPACE_ID, "sld")
        if explorer_tabs is not None and detached.get("equipment") is not None:
            explorer_tabs.setCurrentWidget(detached["equipment"])
        workspace_surface_host.set_region_visible("sld", "explorer", True)

    def _show_study_cases() -> None:
        # The Study editor has a timeline region, not the SLD-only explorer.
        # Activate its main area instead of requesting a nonexistent Region.
        _activate_workspace(STUDY_WORKSPACE_ID, "study")
        workspace_controller.realizer.focus_area("main-study")

    def _show_unconfigured_surface(title: str) -> None:
        QMessageBox.information(window, title, f"{title} presentation is not configured in the current workspace.")

    commit_future = None
    commit_scope: tuple[str, int, str] | None = None

    def _active_commit_scope() -> tuple[str, int, str] | None:
        """Capture the active project activation and SLD document for async UI fencing."""
        try:
            lifecycle = gridforge_application.project_lifecycle
            context = lifecycle.context
            generation = lifecycle.activation_generation
            document_id = getattr(gridforge_application.presentation, "document_id", None)
            project_id = getattr(context, "project_id", None)
            if (
                lifecycle.state != "ACTIVE"
                or not lifecycle.has_project
                or not isinstance(project_id, str)
                or not project_id.strip()
                or isinstance(generation, bool)
                or not isinstance(generation, int)
                or generation < 1
                or not isinstance(document_id, str)
                or not document_id.strip()
            ):
                return None
            return project_id.strip(), generation, document_id.strip()
        except (AttributeError, RuntimeError, TypeError, ValueError):
            return None

    commit_poll_timer = QTimer(window)
    commit_poll_timer.setInterval(16)
    ui_timer_registry.register(commit_poll_timer)

    def _show_commit_error(error: BaseException) -> None:
        if isinstance(error, ExecutionError):
            diagnostic = f"{error.code}: {error.message}"
            if error.details:
                diagnostic += f"\nDetails: {dict(error.details)!r}"
            if error.cause is not None:
                diagnostic += f"\nCause: {error.cause}"
        else:
            diagnostic = str(error)
        QMessageBox.critical(window, "Commit Network", diagnostic)

    def _poll_async_commit() -> None:
        nonlocal commit_future, commit_scope
        future = commit_future
        if future is None or not future.done():
            return
        commit_poll_timer.stop()
        commit_future = None
        submitted_scope = commit_scope
        commit_scope = None
        scope_is_current = (
            submitted_scope is not None
            and _active_commit_scope() == submitted_scope
        )
        try:
            result = future.result()
        except Exception as exc:
            if scope_is_current:
                _show_commit_error(exc)
            return

        try:
            # Application validates the captured project activation and SLD
            # document identity here before publishing semantic completion.
            # This callback runs from the window-owned Qt timer on the UI thread.
            result = gridforge_application.complete_async_commit(result)
        except Exception as exc:
            # A project/document transition between the preflight and this
            # completion is a stale callback, not an error for the new workspace.
            if _active_commit_scope() == submitted_scope:
                _show_commit_error(exc)
            return

        if not scope_is_current:
            return
        if not result.success:
            QMessageBox.critical(
                window,
                "Commit Network",
                result.message or "The network commit failed without a diagnostic message.",
            )
            return
        _refresh_status()

    commit_poll_timer.timeout.connect(_poll_async_commit)

    def _commit_network() -> None:
        """Commit DraftNetwork off-thread and publish completion on the UI thread."""
        nonlocal commit_future, commit_scope
        if commit_future is not None:
            return
        scope = _active_commit_scope()
        if scope is None:
            _show_commit_error(RuntimeError(
                "Cannot commit DraftNetwork without an active project and SLD document."
            ))
            return
        try:
            commit_future = gridforge_application.commit_draft_network_async()
            commit_scope = scope
        except Exception as exc:
            _show_commit_error(exc)
            return
        commit_poll_timer.start()

    # Clipboard contains semantic Application read data plus the authored SLD
    # presentation payload. QGraphicsItems are never copied as project truth.
    sld_clipboard: list[dict[str, object]] = []

    def _find_sld_node(selected_id: object) -> object | None:
        model = getattr(gridforge_application.presentation, "model", None)
        if model is None:
            return None
        getter = getattr(model, "get_node_by_equipment_id_optional", None)
        if callable(getter):
            node = getter(str(selected_id))
            if node is not None:
                return node
        getter = getattr(model, "get_node_optional", None)
        if callable(getter):
            return getter(str(selected_id))
        return None

    def _search_equipment(query: str) -> tuple[dict[str, str], ...]:
        """Search the active project's Application network read model."""
        normalized = " ".join(str(query).casefold().split())
        if not normalized or gridforge_application.project_lifecycle.context is None:
            return ()
        try:
            network = gridforge_application.read_network()
        except (RuntimeError, ValueError, TypeError):
            return ()
        matches: list[dict[str, str]] = []
        for element in getattr(network, "elements", ()):
            labels = getattr(element, "labels", {})
            name = labels.get("name") if hasattr(labels, "get") else None
            if not isinstance(name, str) or not name.strip():
                name = str(getattr(element, "element_type", "Equipment"))
            equipment_id = str(getattr(element, "object_id", "")).strip()
            element_type = str(getattr(element, "element_type", "Equipment")).strip()
            corpus = f"{name} {equipment_id} {element_type}".casefold()
            if equipment_id and all(term in corpus for term in normalized.split()):
                matches.append({
                    "id": equipment_id,
                    "name": name.strip(),
                    "type": element_type,
                })
        return tuple(sorted(matches, key=lambda row: (row["name"].casefold(), row["id"])))

    def _navigate_to_equipment(equipment_id: str) -> None:
        """Navigate to the SLD and select an exact active-project equipment ID."""
        element = _find_network_element(equipment_id)
        if element is None:
            messages_panel.append_message(
                f"Equipment search result is no longer available: {equipment_id}"
            )
            return
        _activate_workspace(SLD_WORKSPACE_ID, "sld")
        canvas_composition.selection_manager.select_single(
            equipment_id,
            domain=canvas_composition.selection_manager.NODE,
        )
        workspace_surface_host.set_region_visible("sld", "explorer", True)
        canvas_composition.refresh_active_document()

    def _open_command_palette() -> None:
        CommandPaletteDialog(
            action_router,
            parent=window,
            equipment_search=_search_equipment,
            on_equipment_selected=_navigate_to_equipment,
        ).exec()

    def _find_network_element(selected_id: object) -> object | None:
        try:
            network = gridforge_application.read_network()
        except RuntimeError:
            return None
        return next(
            (element for element in network.elements if str(getattr(element, "object_id", "")) == str(selected_id)),
            None,
        )

    def _select_all() -> None:
        scene = canvas_composition.view.scene()
        manager = canvas_composition.selection_manager
        if scene is None:
            return
        for domain in (manager.NODE, manager.CONNECTION, manager.TERMINAL):
            manager.clear(domain=domain)
        for item in tuple(scene.items()):
            object_id = getattr(item, "object_id", None)
            if object_id is not None:
                manager.add_to_selection(object_id, domain=manager.NODE)

    def _selection_supports(operation: str) -> bool:
        """Return whether the complete SLD selection has a safe semantic operation."""
        selected_ids = _selected_sld_ids()
        if not selected_ids or operation not in {"copy", "delete"}:
            return False
        try:
            draft_snapshot = gridforge_application.read_draft_network()
        except (RuntimeError, ValueError, TypeError):
            return False
        draft_snapshot = draft_snapshot if isinstance(draft_snapshot, dict) else {}
        draft_equipment = {
            str(item.get("draft_id", ""))
            for item in draft_snapshot.get("equipment", ())
            if isinstance(item, dict)
        }
        draft_connections = {
            str(item.get("connection_id", ""))
            for item in draft_snapshot.get("connections", ())
            if isinstance(item, dict)
        }
        for selected_id in selected_ids:
            element = _find_network_element(selected_id)
            if element is not None:
                element_type = str(element.element_type).strip().lower()
                if (operation == "delete" and not supports_equipment_delete(element_type)) or (operation == "copy" and element_type not in {"bus", "transformer", "breaker"}):
                    return False
                if operation == "copy" and _find_sld_node(selected_id) is None:
                    return False
                if operation == "copy" and element_type == "transformer":
                    read_model = gridforge_application.read_element(
                        str(element.element_type), str(element.object_id)
                    )
                    if not bool(getattr(read_model, "attributes", {}).get("in_service", True)):
                        return False
                continue
            try:
                wire = gridforge_application.read_simple_wire(str(selected_id))
            except (KeyError, RuntimeError):
                wire = None
            if wire is not None:
                if operation == "copy":
                    return False
                continue
            if str(selected_id) in draft_equipment or str(selected_id) in draft_connections:
                if operation == "copy":
                    return False
                continue
            if operation == "delete":
                presentation_model = getattr(gridforge_application.presentation, "model", None)
                if presentation_model is not None:
                    connection = presentation_model.get_connection_optional(str(selected_id))
                    if connection is None:
                        matches = tuple(
                            item for item in presentation_model.connections
                            if str(item.properties.get("core_connection_id") or "") == str(selected_id)
                            or str(item.properties.get("draft_connection_id") or "") == str(selected_id)
                        )
                        connection = matches[0] if len(matches) == 1 else None
                    if connection is not None:
                        properties = connection.properties
                        layer = next(
                            (item for item in gridforge_application.presentation.layers if item.layer_id == connection.layer_id),
                            None,
                        )
                        if (
                            properties.get("presentation_owner") == "engineer"
                            and properties.get("projection_source") is None
                            and not properties.get("core_connection_id")
                            and properties.get("connection_kind") != "SIMPLE_WIRE"
                            and layer is not None
                            and not layer.locked
                        ):
                            continue
                        return False
            node = _find_sld_node(selected_id)
            if node is not None and getattr(node, "equipment_id", None) is not None:
                element = _find_network_element(node.equipment_id)
                if element is None or ((operation == "delete" and not supports_equipment_delete(element.element_type)) or (operation == "copy" and str(element.element_type).strip().lower() not in {"bus", "transformer", "breaker"})):
                    return False
                if operation == "copy" and str(element.element_type).strip().lower() == "transformer":
                    read_model = gridforge_application.read_element(
                        str(element.element_type), str(element.object_id)
                    )
                    if not bool(getattr(read_model, "attributes", {}).get("in_service", True)):
                        return False
                continue
            if node is not None and getattr(node, "equipment_id", None) is None:
                if operation == "copy":
                    return False
                continue
            return False
        return True

    def _copy_selection() -> None:
        sld_clipboard.clear()
        selected_ids = tuple(str(value) for value in _selected_sld_ids())
        selected = set(selected_ids)
        copied_ids: set[str] = set()
        for selected_id in selected_ids:
            element = _find_network_element(selected_id)
            node = _find_sld_node(selected_id)
            if element is None and node is not None and getattr(node, "equipment_id", None):
                element = _find_network_element(node.equipment_id)
            if element is None or node is None:
                continue
            read_model = gridforge_application.read_element(
                str(element.element_type),
                str(element.object_id),
            )
            element_type = str(read_model.element_type).strip().lower()
            if element_type not in {"bus", "transformer", "breaker"}:
                messages_panel.append_message(
                    f"Copy skipped: semantic paste is not defined for {element_type}."
                )
                continue
            if element_type == "transformer" and not bool(
                getattr(read_model, "attributes", {}).get("in_service", True)
            ):
                messages_panel.append_message(
                    "Copy skipped: Transformer service state cannot yet be preserved "
                    "by the canonical create command."
                )
                continue
            copied_ids.add(str(element.object_id))
            sld_clipboard.append({
                "source_id": str(element.object_id),
                "element_type": element_type,
                "attributes": dict(getattr(read_model, "attributes", {}) or {}),
                "engineering_parameters": {item.parameter_id: item.value for item in getattr(read_model, "engineering_parameters", ())},
                "labels": dict(getattr(read_model, "labels", {}) or {}),
                "position": (float(node.x), float(node.y)),
                "presentation": None if node.presentation is None else node.presentation.to_dict(),
            })

        # Preserve only relationships touching the copied selection. Endpoints
        # outside the selection remain explicit Core references at paste time.
        network_snapshot = gridforge_application.read_network()
        clipboard_connections = []
        for wire in tuple(getattr(network_snapshot, "simple_wires", ())):
            endpoint_a = dict(wire.endpoint_a)
            endpoint_b = dict(wire.endpoint_b)
            def endpoint_object_id(endpoint):
                nested = endpoint.get("endpoint", endpoint)
                return str(nested.get("object_id", "")) if hasattr(nested, "get") else ""
            if not ({endpoint_object_id(endpoint_a), endpoint_object_id(endpoint_b)} & copied_ids):
                continue
            clipboard_connections.append({
                "endpoint_a": endpoint_a,
                "endpoint_b": endpoint_b,
            })
        if sld_clipboard:
            sld_clipboard[0]["connections"] = clipboard_connections

    def _paste_selection() -> None:
        if not sld_clipboard:
            return
        offset_x, offset_y = 40.0, 40.0
        source_items = tuple(sld_clipboard)
        source_to_draft_id = {
            str(source["source_id"]): f"paste-{uuid4().hex}"
            for source in source_items
        }
        equipment_payload = []
        preview_items = []
        preview_positions = []
        symbol_registry = presentation_bootstrap.symbol_registry

        try:
            for source in source_items:
                element_type = str(source["element_type"]).strip().lower()
                contract = gridforge_application.creation_contract_registry.resolve(element_type)
                parameter_mapping = dict(contract["parameter_mapping"])
                attributes = dict(source.get("attributes", {}))
                engineering_data = {}
                parameter_defaults = {
                    str(item["parameter_id"]): item.get("default_value")
                    for item in contract.get("parameter_contract", ())
                }
                parameter_values = dict(source.get("engineering_parameters", {}))
                for parameter_id, command_field in parameter_mapping.items():
                    value = parameter_values.get(
                        parameter_id,
                        attributes.get(command_field, parameter_defaults.get(parameter_id)),
                    )
                    if value is not None:
                        engineering_data[str(parameter_id)] = value
                labels = dict(source.get("labels", {}))
                source_x, source_y = source["position"]
                placement = (float(source_x) + offset_x, float(source_y) + offset_y)
                presentation = dict(source.get("presentation") or {})
                equipment_payload.append({
                    "draft_id": source_to_draft_id[str(source["source_id"])],
                    "equipment_type": element_type,
                    "display_name": str(
                        labels.get("name") or attributes.get("name") or element_type.title()
                    ),
                    "terminal_contract": tuple(contract["terminal_contract"]),
                    "engineering_data": engineering_data,
                    "endpoints": {},
                    "placement": placement,
                    "presentation": presentation,
                    "validation_state": {},
                    "command_type": str(contract["command_type"]),
                    "id_field": str(contract["id_field"]),
                    "parameter_mapping": parameter_mapping,
                    "endpoint_mapping": dict(contract["endpoint_mapping"]),
                    "required_connection_terminals": tuple(
                        contract.get("required_connection_terminals", ())
                    ),
                    "parameter_contract": tuple(
                        dict(item) for item in contract.get("parameter_contract", ())
                    ),
                    "conditional_requirements": tuple(
                        dict(item) for item in contract.get("conditional_requirements", ())
                    ),
                    "command_field_dispositions": {
                        str(field_name): dict(disposition)
                        for field_name, disposition in contract.get("command_field_dispositions", {}).items()
                    },
                })
                # A preview has no draft/Core identity and cannot participate
                # in snapping, selection, or electrical topology before accept.
                definition = symbol_registry.require(element_type)
                preview = SymbolPreviewItem(
                    definition,
                    position=placement,
                    rotation=float(presentation.get("rotation", 0.0)),
                    presentation_state=presentation,
                    draft_id=None,
                    terminal_names=(),
                    element_type=element_type,
                )
                preview_items.append(preview)
                preview_positions.append(placement)
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            messages_panel.append_message(f"Paste preview unavailable: {exc}")
            return

        def remap_endpoint(raw):
            endpoint = dict(raw)
            nested = dict(endpoint.get("endpoint", endpoint))
            kind = str(endpoint.get("kind", nested.get("kind", ""))).strip().lower()
            source_id = str(nested.get("object_id", ""))
            scope = "draft" if source_id in source_to_draft_id else "core"
            object_id = source_to_draft_id[source_id] if scope == "draft" else source_id
            if kind == "bus":
                return {
                    "kind": "bus", "object_id": object_id,
                    "attachment_id": str(nested["attachment_id"]),
                    "scope": scope,
                }
            if kind == "terminal":
                return {
                    "kind": "terminal", "object_id": object_id,
                    "terminal_role": str(nested["terminal_role"]),
                    "equipment_type": str(nested["equipment_type"]).strip().lower(),
                    "scope": scope,
                }
            if kind == "junction":
                junction_id = str(nested.get("junction_id", nested.get("object_id", "")))
                if not junction_id:
                    raise ValueError("Clipboard Junction endpoint has no canonical junction_id.")
                return {
                    "kind": "junction",
                    "object_id": junction_id,
                    "scope": "core",
                }
            raise ValueError(
                f"Clipboard cannot preserve unsupported topology endpoint kind {kind!r}."
            )

        try:
            connection_payload = tuple({
                "connection_id": f"paste-wire-{uuid4().hex}",
                "source": remap_endpoint(wire["endpoint_a"]),
                "target": remap_endpoint(wire["endpoint_b"]),
                "connection_kind": "simple_wire",
                "route": {},
                "validation_state": {},
            } for wire in tuple(source_items[0].get("connections", ())))
        except (KeyError, TypeError, ValueError) as exc:
            messages_panel.append_message(f"Paste preview unavailable: {exc}")
            return

        # Position the group by its centre. The preview remains presentation-
        # only until the accepting mouse release submits one atomic command.
        origin = (
            sum(point[0] for point in preview_positions) / len(preview_positions),
            sum(point[1] for point in preview_positions) / len(preview_positions),
        )

        document_id = getattr(gridforge_application.presentation, "document_id", None)
        if not isinstance(document_id, str) or not document_id.strip():
            messages_panel.append_message("Paste unavailable: there is no active SLD document identity.")
            return

        def accept_paste(delta):
            dx, dy = float(delta[0]), float(delta[1])
            shifted_equipment = tuple({
                **item,
                "placement": (
                    float(item["placement"][0]) + dx,
                    float(item["placement"][1]) + dy,
                ),
            } for item in equipment_payload)
            try:
                result = gridforge_application.execute(
                    PasteDraftSelectionCommand(
                        equipment=shifted_equipment,
                        connections=connection_payload,
                        document_id=document_id,
                    )
                )
            except Exception as exc:
                messages_panel.append_message(f"Paste rejected; no draft items were added: {exc}")
                return False
            if not result.success:
                messages_panel.append_message(
                    f"Paste rejected; no draft items were added: {result.message}"
                )
                return False

            selection = canvas_composition.selection_manager
            selection.clear()
            for draft_id in result.value.get("draft_ids", ()):
                selection.add_to_selection(str(draft_id))
            messages_panel.append_message(
                "Clipboard selection added to DraftNetwork. Use Commit Network to commit the drawing."
            )
            return True

        try:
            started = tool_manager.begin_clipboard_paste(
                preview_items=tuple(preview_items),
                origin=origin,
                on_accept=accept_paste,
            )
        except (RuntimeError, TypeError, ValueError) as exc:
            messages_panel.append_message(f"Paste preview could not start: {exc}")
            return
        if not started:
            messages_panel.append_message(
                "Paste preview could not start: another canvas interaction is active."
            )
            return
        messages_panel.append_message(
            "Paste preview active. Move the selection and click to accept, or press Escape to cancel."
        )

    def _delete_selection() -> bool:
        selected_ids = _selected_sld_ids()
        if not selected_ids:
            return False
        if not _selection_supports("delete"):
            messages_panel.append_message(
                "Delete canceled: the complete selection contains an object without a supported semantic delete command. Nothing was deleted."
            )
            return False
        try:
            deleted = bool(sld_controller.delete_selection())
        except Exception as exc:
            messages_panel.append_message(
                f"Delete failed; the Application transaction was rolled back: {exc}"
            )
            return False
        # SLDController clears the authoritative typed selection only after
        # the single Application batch command commits successfully.
        return deleted

    def _cut_selection() -> None:
        selected_ids = _selected_sld_ids()
        if not selected_ids:
            return
        if not _selection_supports("copy") or not _selection_supports("delete"):
            messages_panel.append_message(
                "Cut canceled: the complete selection does not support both "
                "semantic copy and delete. Nothing was changed."
            )
            return

        previous_clipboard = list(sld_clipboard)
        _copy_selection()
        if len(sld_clipboard) != len(selected_ids):
            sld_clipboard[:] = previous_clipboard
            messages_panel.append_message(
                "Cut canceled: one or more selected items cannot be copied "
                "as semantic equipment. Nothing was deleted."
            )
            return

        if not _delete_selection():
            sld_clipboard[:] = previous_clipboard

    def _selected_symbol_transform_payload(
        *, rotation_delta: float = 0.0, mirror: str | None = None
    ) -> tuple[dict[str, object], ...] | None:
        return prepare_selected_symbol_transforms(
            _selected_sld_ids(),
            _find_sld_node,
            rotation_delta=rotation_delta,
            mirror=mirror,
        )

    def _transform_selected_symbols(
        *, rotation_delta: float = 0.0, mirror: str | None = None
    ) -> bool:
        transforms = _selected_symbol_transform_payload(
            rotation_delta=rotation_delta,
            mirror=mirror,
        )
        if transforms is None:
            messages_panel.append_message(
                "Mirror canceled: every selected item must resolve to an editable SLD symbol "
                "with a valid presentation. Nothing was changed."
            )
            return False
        try:
            result = gridforge_application.execute(
                SetSLDNodeTransformsCommand(transforms=list(transforms))
            )
        except (ExecutionError, KeyError, RuntimeError, TypeError, ValueError) as exc:
            messages_panel.append_message(
                f"Mirror failed; the group command did not complete: {exc}"
            )
            return False
        if not getattr(result, "success", False):
            messages_panel.append_message(
                "Mirror failed; the Application rejected the atomic group transform: "
                f"{getattr(result, 'message', 'no diagnostic supplied')}"
            )
            return False
        return True

    def _activate_select_for_editing() -> None:
        controller.set_tool("select", cancel_active_creation=True)

    def _activate_workspace(
        workspace_id: str,
        surface_id: str,
        *,
        preserve_sld_selection: bool = False,
    ) -> None:
        # Publish context only after the canonical workspace transition succeeds.
        # The visible editor and action router must share one active discipline.
        workspace_controller.activate(workspace_id)

        # Ordinary workspace changes clear outgoing SLD selection. A navigation
        # request originating from the Element List is the exception: its exact
        # SLD node identity must survive activation of the SLD editor.
        if not preserve_sld_selection:
            for selection_domain in (
                canvas_composition.selection_manager.NODE,
                canvas_composition.selection_manager.CONNECTION,
                canvas_composition.selection_manager.TERMINAL,
            ):
                canvas_composition.selection_manager.clear(domain=selection_domain)
        active_tool = workspace_surface_host.active_tool_id_for(surface_id)
        engineering_context.update(
            discipline=surface_id,
            active_tool=active_tool,
            selected_ids=(),
        )
        window.set_active_workspace(workspace_id)

    workspace_navigation_targets = {
        "sld": (SLD_WORKSPACE_ID, "sld"),
        "control": (CONTROL_WORKSPACE_ID, "control"),
        "protection": (PROTECTION_WORKSPACE_ID, "protection"),
        "studies": (STUDY_WORKSPACE_ID, "study"),
        "libraries": (LIBRARY_WORKSPACE_ID, "libraries"),
    }

    def _navigate_from_application_chrome(workspace_id: str) -> None:
        # Project remains a focused SLD Explorer surface. Libraries now owns
        # an independent canonical WorkspaceDefinition and LibraryEditor.
        if workspace_id == "project":
            _activate_workspace(SLD_WORKSPACE_ID, "sld")
            target_panel = detached.get("project")
            if explorer_tabs is not None and target_panel is not None:
                explorer_tabs.setCurrentWidget(target_panel)
            workspace_surface_host.set_region_visible("sld", "explorer", True)
            return
        if workspace_id == "reports":
            # Published Study Results and report/export actions are owned by
            # the Study workspace. Refresh the existing result projection
            # before focusing it; never construct a second result registry.
            _activate_workspace(STUDY_WORKSPACE_ID, "study")
            workspace_controller.realizer.focus_area("main-study")
            refresh_results = getattr(
                workspace_surface_host, "refresh_study_results", None
            )
            if callable(refresh_results):
                refresh_results()
            focus_engineering_reports = getattr(
                workspace_surface_host, "focus_engineering_report_catalog", None
            )
            if callable(focus_engineering_reports):
                focus_engineering_reports()
            else:
                # Older host compositions retain the execution-catalog route.
                focus_reports = getattr(
                    workspace_surface_host, "focus_reports_catalog", None
                )
                if callable(focus_reports):
                    focus_reports()
            return
        target = workspace_navigation_targets.get(workspace_id)
        if target is None:
            return
        _activate_workspace(*target)

    window.configure_engineering_chrome(
        (
            ("project", "Project"),
            ("sld", "SLD"),
            ("control", "Control"),
            ("protection", "Protection"),
            ("studies", "Studies"),
            ("libraries", "Libraries"),
            ("reports", "Reports"),
        ),
        activate_workspace=_navigate_from_application_chrome,
        active_workspace_id=workspace_controller.active_workspace_id,
        navigation_workspace_ids={
            "project": SLD_WORKSPACE_ID,
            "libraries": LIBRARY_WORKSPACE_ID,
            "studies": STUDY_WORKSPACE_ID,
            "reports": STUDY_WORKSPACE_ID,
        },
    )

    def _activate_surface(surface_id: str) -> None:
        # Topology and Map are compatibility surfaces outside WorkspaceController.
        # Keep their context transition explicit so SLD-only actions are disabled.
        workspace_surface_host.activate(surface_id)
        # These surfaces do not own SLD selection. Clear only SLD domains;
        # preserve any transient selection owned by another discipline.
        for selection_domain in (
            canvas_composition.selection_manager.NODE,
            canvas_composition.selection_manager.CONNECTION,
            canvas_composition.selection_manager.TERMINAL,
        ):
            canvas_composition.selection_manager.clear(domain=selection_domain)
        engineering_context.update(
            discipline=surface_id,
            active_tool=None,
            selected_ids=(),
        )

    # Cross-canvas navigation is a UI composition service. The same
    # Application endpoint identities drive Control/Protection -> SLD route
    # highlighting and SLD -> exact consumer navigation; no canvas owns wiring.
    def _activate_instrumentation_consumer(editor_id: str) -> None:
        if editor_id == "control":
            _activate_workspace(CONTROL_WORKSPACE_ID, "control")
        elif editor_id == "protection":
            _activate_workspace(PROTECTION_WORKSPACE_ID, "protection")
        else:
            raise ValueError(f"Unsupported instrumentation consumer editor: {editor_id!r}")

    def _refresh_instrumentation_consumer(editor_id: str) -> None:
        if editor_id == "control":
            control_workspace.refresh()
        elif editor_id == "protection":
            protection_workspace.refresh()
        else:
            raise ValueError(f"Unsupported instrumentation consumer editor: {editor_id!r}")

    instrumentation_wiring_navigator = InstrumentationWiringNavigator(
        application=gridforge_application,
        activate_sld=lambda: _activate_workspace(SLD_WORKSPACE_ID, "sld"),
        refresh_sld=canvas_composition.refresh_active_document,
        surface=canvas_composition.surface,
        activate_editor=_activate_instrumentation_consumer,
        refresh_editor=_refresh_instrumentation_consumer,
        select_object=lambda editor_type, object_id: (
            canvas_composition.selection_manager.select_single(
                object_id,
                domain=(
                    "control.component"
                    if editor_type == "control"
                    else canvas_composition.selection_manager.PROTECTION
                ),
            )
            if editor_type in {"control", "protection"}
            else False
        ),
    )
    canvas_composition.sld_canvas_render_system.set_signal_provenance_provider(
        instrumentation_wiring_navigator.provenance_targets
    )
    canvas_composition.sld_canvas_render_system.set_provenance_navigation_callback(
        instrumentation_wiring_navigator.navigate_to_consumer
    )
    control_workspace.bind_instrumentation_navigator(instrumentation_wiring_navigator)
    protection_workspace.bind_instrumentation_navigator(instrumentation_wiring_navigator)
    resources["instrumentation_wiring_navigator"] = instrumentation_wiring_navigator

    def _active_workspace_area_id() -> str | None:
        layout = workspace_controller.realized_layout
        if layout is None:
            return None
        focused = workspace_controller.realizer.focused_area_id
        if focused is not None and layout.get_area(focused) is not None:
            return focused
        main_area = next(
            (area for area in layout.areas if area.metadata.get("role") == "main"),
            None,
        )
        return None if main_area is None else main_area.area_id

    def _active_workspace_has_region(region_id: str) -> bool:
        layout = workspace_controller.realized_layout
        if layout is None:
            return False
        area_id = _active_workspace_area_id()
        area = layout.get_area(area_id) if area_id is not None else None
        if area is None:
            return False
        editor = workspace_surface_host.editor_host.widget(area.editor.editor_id)
        if editor is None:
            return False
        region = getattr(editor, "region_widget", lambda _id: None)(region_id)
        return region is not None

    def _toggle_active_region(region_id: str) -> None:
        workspace_id = workspace_controller.active_workspace_id
        if workspace_id is None or not _active_workspace_has_region(region_id):
            messages_panel.append_message(
                f"{region_id.title()} is not available in the active workspace."
            )
            return
        workspace_surface_host.toggle_region(workspace_id, region_id)

    def _toggle_active_editor_maximize() -> None:
        area_id = _active_workspace_area_id()
        if area_id is None:
            return
        maximized = workspace_surface_host.editor_host.maximized_area_id == area_id
        workspace_surface_host.editor_host.set_area_maximized(area_id, not maximized)

    def _rotate_sld_selection(rotation_degrees: float) -> bool:
        """Rotate only a complete, preflighted active SLD selection."""
        return bool(canvas_composition.view.apply_selection_rotation(rotation_degrees))

    def _open_recovery_artifacts() -> None:
        """Open the operator catalog; never apply or replay a recovery artifact."""
        dialog = resources.get("recovery_artifact_dialog")
        if not isinstance(dialog, RecoveryArtifactManagerDialog):
            dialog = RecoveryArtifactManagerDialog(
                gridforge_application.recovery_artifact_store,
                parent=window,
            )
            resources["recovery_artifact_dialog"] = dialog
        dialog.refresh()
        dialog.exec()

    action_router.register_many({
        "project.new": _new_project,
        "project.open": _open_project,
        "project.save": _save_project,
        "project.save_as": _save_project_as,
        "project.merge_preview": _open_project_merge_preview,
        "project.close": _close_project,
        "project.clone": lambda: _duplicate_project("clone"),
        "project.fork": lambda: _duplicate_project("fork"),
        "application.exit": window.close,
        "edit.select_all": _select_all,
        "edit.cut": _cut_selection,
        "edit.box_select": _activate_select_for_editing,
        "edit.move": _activate_select_for_editing,
        "edit.drag_move": _activate_select_for_editing,
        "edit.rotate": lambda: _rotate_sld_selection(90.0),
        "edit.rotate_ccw": lambda: _rotate_sld_selection(-90.0),
        "sld.rotate_symbol_cw": lambda: canvas_composition.view.apply_selection_rotation(90.0, single_symbol_only=True),
        "sld.rotate_symbol_ccw": lambda: canvas_composition.view.apply_selection_rotation(-90.0, single_symbol_only=True),
        "edit.mirror_horizontal": lambda: _transform_selected_symbols(mirror="horizontal"),
        "edit.mirror_vertical": lambda: _transform_selected_symbols(mirror="vertical"),
        "network.commit_draft": _commit_network,
        "view.sld_workspace": lambda: _activate_workspace(SLD_WORKSPACE_ID, "sld"),
        "view.control_workspace": lambda: _activate_workspace(CONTROL_WORKSPACE_ID, "control"),
        "view.protection_workspace": lambda: _activate_workspace(PROTECTION_WORKSPACE_ID, "protection"),
        "view.study_workspace": lambda: _activate_workspace(STUDY_WORKSPACE_ID, "study"),
        "view.libraries_workspace": lambda: _activate_workspace(LIBRARY_WORKSPACE_ID, "libraries"),
        "view.topology": lambda: _activate_surface("topology"),
        "view.map": lambda: _activate_surface("map"),
        "view.reports": lambda: _navigate_from_application_chrome("reports"),
        "view.maximize_editor": _toggle_active_editor_maximize,
        "view.toggle_explorer": lambda: _toggle_active_region("explorer"),
        "view.toggle_inspector": lambda: _toggle_active_region("sidebar"),
        "view.toggle_messages": lambda: _toggle_active_region("diagnostics"),
        "view.toggle_tool_settings": lambda: _toggle_active_region("tool_settings"),
        "view.equipment_browser": _show_equipment_browser,
        "view.layers": _show_layer_manager,
        "study.cases": _show_study_cases,
        "protection.panel": lambda: _activate_workspace(PROTECTION_WORKSPACE_ID, "protection"),
        "control.panel": lambda: _activate_workspace(CONTROL_WORKSPACE_ID, "control"),
        "help.command_palette": _open_command_palette,
        "help.getting_started": lambda: GettingStartedDialog(action_router, parent=window).exec(),
        "help.recovery_artifacts": _open_recovery_artifacts,
        "help.about": lambda: QMessageBox.information(window, "About GridForge", "GridForge V2 — power-system engineering platform."),
    })

    def _open_dwg_drawing_manager() -> None:
        from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog
        dialog = DrawingManagerDialog(
            gridforge_application,
            source_document_navigation_handler=_open_drawing_source_document,
            export_handler=_configured_dwg_export_handler(),
            parent=window,
        )
        dialog.exec()

    from ui.plugins.dwg_export_actions import register_dwg_export_action
    register_dwg_export_action(action_router, _open_dwg_drawing_manager)

    # The action catalog is the sole source of canonical presentation metadata.
    # main.py only composes runtime handlers and compatibility aliases.
    canonical_definitions = {
        definition.action_id: definition
        for definition in build_action_definitions(contextual_tool_definitions_all)
    }
    def _activate_workspace_tool(activation, tool_id: str) -> object:
        result = activation(tool_id)
        if result is not False:
            # Runtime activation remains authoritative. Mirror only the active
            # editor's selected tool into the shared presentation context so
            # checkable contextual actions and menus show the same state.
            current_context = engineering_context.current
            if current_context.discipline in {"control", "protection", "study"}:
                engineering_context.update(active_tool=tool_id)
            workspace_surface_host.refresh_tool_shelves()
        return result

    canonical_handlers = {
        "select": lambda: controller.set_tool("select", cancel_active_creation=True),
        "move": _activate_select_for_editing,
        "pan": lambda: canvas_composition.view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag),
        "zoom_in": lambda: canvas_composition.navigation_controller.zoom_in(1),
        "zoom_out": lambda: canvas_composition.navigation_controller.zoom_out(1),
        "fit_view": lambda: canvas_composition.navigation_controller.fit_content(50.0),
        "copy": _copy_selection,
        "paste": _paste_selection,
        "delete": _delete_selection,
        "undo": controller.undo,
        "redo": controller.redo,
        "undo_project": controller.undo_project,
        "redo_project": controller.redo_project,
        "sld_select": lambda: controller.set_tool("select", cancel_active_creation=True),
        "sld_move": _activate_select_for_editing,
        "sld_wire": lambda: controller.set_tool("wire", cancel_active_creation=True),
    }
    for action_id, handler in canonical_handlers.items():
        definition = canonical_definitions.get(action_id)
        if definition is None:
            raise RuntimeError(f"Canonical action definition is missing: {action_id!r}")
        if not action_router.has(action_id):
            action_router.register_definition(definition, handler)
        else:
            action_router.set_definition(definition)

    # Register one routed action per editor/tool pair. Runtime ownership is
    # selected from the definition editor scope, never from a coincidentally
    # matching tool ID in another editor registry.
    _tool_definitions = tuple(
        definition
        for definition in build_action_definitions(contextual_tool_definitions_all)
        if definition.action_id.startswith("tool.")
    )
    _tool_action_ids_by_id: dict[str, list[str]] = {}
    for definition in _tool_definitions:
        if definition.tool_id is not None:
            _tool_action_ids_by_id.setdefault(definition.tool_id, []).append(definition.action_id)
    for definition in _tool_definitions:
        action_id = definition.action_id
        if action_router.has(action_id):
            continue
        tool_id = definition.tool_id
        if tool_id is None:
            continue
        editor_type = definition.metadata.get("editor_type") or definition.scope
        if editor_type == "sld" and tool_manager.has_tool(tool_id):
            handler = lambda tool_id=tool_id: controller.set_tool(
                tool_id,
                cancel_active_creation=True,
            )
        elif editor_type == "control":
            handler = lambda tool_id=tool_id: _activate_workspace_tool(control_workspace.activate_tool_id, tool_id)
        elif editor_type == "protection":
            handler = lambda tool_id=tool_id: _activate_workspace_tool(protection_workspace.activate_tool_id, tool_id)
        elif editor_type == "study" and tool_id == "export":
            handler = workspace_surface_host.export_selected_study_comparison
        elif editor_type == "study":
            handler = lambda tool_id=tool_id: _activate_workspace_tool(study_tool_runtime.activate, tool_id)
        elif editor_type == "editor" and tool_manager.has_tool(tool_id):
            # Editor-agnostic legacy definitions are permitted only when the
            # canonical SLD runtime actually owns the requested tool.
            handler = lambda tool_id=tool_id: controller.set_tool(
                tool_id,
                cancel_active_creation=True,
            )
        else:
            # No concrete owner means no registered route; the shelf remains
            # disabled under the fail-closed ToolShelf contract.
            continue
        action_router.register_definition(definition, handler)

    # Keep unscoped tool aliases only when the full catalogue proves the tool
    # ID is unique. A colliding ID such as "select" has no ambiguous alias.
    for tool_id, scoped_action_ids in _tool_action_ids_by_id.items():
        if len(scoped_action_ids) == 1 and action_router.has(scoped_action_ids[0]):
            alias = f"tool.{tool_id}"
            if not action_router.has(alias):
                action_router.register_alias(alias, scoped_action_ids[0])

    # Existing surface IDs are compatibility aliases only.
    for alias, canonical in {
        "edit.undo": "undo", "edit.redo": "redo",
        "edit.undo_project": "undo_project", "edit.redo_project": "redo_project",
        "edit.delete_selection": "delete", "edit.copy": "copy", "edit.paste": "paste",
        "view.zoom_in": "zoom_in", "view.zoom_out": "zoom_out",
        "view.fit": "fit_view", "view.pan": "pan",
    }.items():
        if not action_router.has(alias):
            action_router.register_alias(alias, canonical)

    # Canonical non-tool surface metadata is owned by the action catalog.
    # The composition root binds those definitions to already-registered routes;
    # it does not maintain a second metadata table.
    for definition in surface_action_definitions():
        if action_router.has(definition.action_id):
            action_router.set_definition(definition)

    def _action_enabled(action_id: str) -> bool:
        context = engineering_context.current
        project_active = context.project_id is not None and gridforge_application.project_lifecycle.context is not None
        selected = bool(context.selected_ids)
        active_tool = context.active_tool
        discipline = context.discipline
        # These routed handlers operate on the SLD canvas/selection manager.
        # Do not advertise them as available while another editor owns focus;
        # otherwise a shortcut or menu action can mutate the hidden SLD.
        sld_only_actions = {
            "select", "move", "pan", "zoom_in", "zoom_out", "fit_view",
            "copy", "paste", "delete", "sld_select", "sld_move", "sld_wire",
            "edit.select_all", "edit.cut", "edit.box_select", "edit.move",
            "edit.drag_move", "edit.rotate", "edit.rotate_ccw",
            "sld.rotate_symbol_cw", "sld.rotate_symbol_ccw", "edit.mirror_horizontal",
            "edit.mirror_vertical",
        }
        if action_id in sld_only_actions and (not project_active or discipline != "sld"):
            return False

        if action_id in {"view.toggle_explorer", "view.toggle_inspector",
                         "view.toggle_messages", "view.toggle_tool_settings"}:
            region_id = {
                "view.toggle_explorer": "explorer",
                "view.toggle_inspector": "sidebar",
                "view.toggle_messages": "diagnostics",
                "view.toggle_tool_settings": "tool_settings",
            }[action_id]
            return project_active and _active_workspace_has_region(region_id)
        if action_id in {"project.clone", "project.fork"}:
            active_context = gridforge_application.project_lifecycle.context
            return (
                project_active
                and active_context is not None
                and active_context.path is not None
                and not project_workspace_adapter.is_dirty
            )
        if action_id == "view.libraries_workspace":
            return True
        if action_id in {"project.save", "project.save_as", "project.close", "project.merge_preview",
                         "study.cases", "view.sld_workspace", "view.control_workspace",
                         "view.protection_workspace", "view.study_workspace",
                         "view.topology", "view.map", "view.reports",
                         "view.equipment_browser", "view.layers",
                         "control.panel", "protection.panel",
                         "view.maximize_editor"}:
            if action_id == "project.merge_preview":
                return project_active and len(gridforge_application.project_merge_revision_records) > 1
            return project_active and (
                action_id != "view.maximize_editor" or _active_workspace_area_id() is not None
            )
        if action_id.startswith("tool."):
            try:
                definition = action_router.definition(action_id)
            except (KeyError, RuntimeError, ValueError):
                return False
            if definition.tool_id == "bus" and definition.scope == "sld":
                return project_active and discipline == "sld" and gridforge_application.supports(CREATE_BUS)
            if definition.tool_id == "wire" and definition.scope == "sld":
                return project_active and discipline == "sld" and gridforge_application.supports(CREATE_SIMPLE_WIRE)
            if definition.tool_id is None:
                return project_active
            allowed_editors = tuple(definition.metadata.get("editor_types", ()))
            if not allowed_editors:
                allowed_editors = (definition.scope,) if definition.scope in {"sld", "control", "protection", "study"} else ()
            return project_active and (not allowed_editors or discipline in allowed_editors)
        if action_id in {"undo", "edit.undo"}:
            return project_active and bool(getattr(controller, "can_undo", lambda: False)())
        if action_id in {"redo", "edit.redo"}:
            return project_active and bool(getattr(controller, "can_redo", lambda: False)())
        if action_id in {"undo_project", "edit.undo_project"}:
            return project_active and bool(getattr(controller, "can_undo_project", lambda: False)())
        if action_id in {"redo_project", "edit.redo_project"}:
            return project_active and bool(getattr(controller, "can_redo_project", lambda: False)())
        if action_id == "network.commit_draft":
            if not project_active or discipline != "sld":
                return False
            # Do not advertise Commit when the authoritative draft is empty.
            # Read the Application snapshot rather than inferring draft state
            # from canvas items, selection, or Qt presentation objects.
            try:
                draft_snapshot = gridforge_application.read_draft_network()
            except (RuntimeError, ValueError, TypeError):
                return False
            if not isinstance(draft_snapshot, dict):
                return False
            draft_equipment = draft_snapshot.get("equipment", ())
            draft_connections = draft_snapshot.get("connections", ())
            return bool(draft_equipment or draft_connections)
        if action_id in {"delete", "edit.delete_selection"}:
            return (
                project_active and discipline == "sld" and selected
                and _selection_supports("delete")
            )
        if action_id in {"copy", "edit.copy"}:
            return project_active and discipline == "sld" and selected and _selection_supports("copy")
        if action_id == "edit.cut":
            return (
                project_active and discipline == "sld" and selected
                and _selection_supports("copy") and _selection_supports("delete")
            )
        if action_id in {"edit.rotate", "edit.rotate_ccw"}:
            return (
                project_active and discipline == "sld"
                and canvas_composition.view.can_rotate_selection()
            )
        if action_id in {"sld.rotate_symbol_cw", "sld.rotate_symbol_ccw"}:
            return (
                project_active and discipline == "sld"
                and canvas_composition.view.can_rotate_single_selection()
            )
        if action_id == "edit.mirror_horizontal":
            return (
                project_active and discipline == "sld"
                and _selected_symbol_transform_payload(mirror="horizontal") is not None
            )
        if action_id == "edit.mirror_vertical":
            return (
                project_active and discipline == "sld"
                and _selected_symbol_transform_payload(mirror="vertical") is not None
            )
        if action_id in {"paste", "edit.paste"}:
            return project_active and bool(sld_clipboard) and discipline == "sld"
        if action_id in {"edit.box_select", "edit.move", "edit.drag_move"}:
            return project_active and discipline == "sld" and active_tool in {None, "select"}
        return True

    def _action_checked(action_id: str) -> bool:
        context = engineering_context.current
        if action_id.startswith("tool."):
            try:
                definition = action_router.definition(action_id)
            except (KeyError, RuntimeError, ValueError):
                return False
            editor_type = definition.metadata.get("editor_type")
            return (
                definition.tool_id is not None
                and editor_type == context.discipline
                and context.active_tool == definition.tool_id
            )
        region_by_action = {
            "view.toggle_explorer": "explorer",
            "view.toggle_inspector": "sidebar",
            "view.toggle_messages": "diagnostics",
            "view.toggle_tool_settings": "tool_settings",
        }
        region_id = region_by_action.get(action_id)
        project_active = (
            context.project_id is not None
            and gridforge_application.project_lifecycle.context is not None
        )
        workspace_id = workspace_controller.active_workspace_id
        if region_id is None or not project_active or workspace_id is None:
            return False
        if not _active_workspace_has_region(region_id):
            return False
        try:
            visible = workspace_surface_host.region_visibility(workspace_id, region_id)
        except (AttributeError, KeyError, RuntimeError, TypeError, ValueError):
            return False
        return bool(visible)

    action_router.set_checked_provider(_action_checked)
    action_router.set_enabled_provider(_action_enabled)

    # The contextual toolbar is a projection of canonical ActionDefinitions.
    # Every visible command dispatches through UIActionRouter, and each editor
    # receives only actions declared for its own discipline.
    shared_contextual_actions = (
        "undo_project", "redo_project",
        "view.maximize_editor",
        "view.toggle_explorer", "view.toggle_inspector",
        "view.toggle_messages", "view.toggle_tool_settings",
    )
    contextual_actions_by_workspace: dict[str, tuple[str, ...]] = {
        "sld": (
            "select", "move", "sld_wire", "zoom_in", "zoom_out", "fit_view",
            "copy", "paste", "delete", "undo", "redo",
            "edit.rotate", "edit.rotate_ccw",
            "sld.rotate_symbol_cw", "sld.rotate_symbol_ccw",
            *shared_contextual_actions,
        ),
        "control": shared_contextual_actions,
        "protection": shared_contextual_actions,
        "studies": shared_contextual_actions,
    }
    for workspace_id, editor_type in (
        ("control", "control"),
        ("protection", "protection"),
        ("studies", "study"),
    ):
        workspace_tool_actions = tuple(
            action_id
            for action_id, definition in action_router.definitions.items()
            if definition.metadata.get("editor_type") == editor_type
            and definition.tool_id is not None
        )
        contextual_actions_by_workspace[workspace_id] = (
            *workspace_tool_actions,
            *shared_contextual_actions,
        )
    window.configure_contextual_toolbar(
        action_router,
        contextual_actions_by_workspace,
        active_workspace_id=workspace_controller.active_workspace_id,
    )

    # Install editor-owned shortcuts only after the complete canonical action
    # catalogue and its enabled-state provider are available.
    canvas_composition.view.bind_action_router(action_router)

    # The lifecycle service starts with an internal bootstrap context, but the
    # composition root must not materialize a presentation for that transient
    # context and then immediately replace it with a second project activation.
    # Configure the presentation factory first, then perform exactly one explicit
    # initial project activation; that activation creates the authoritative SLD
    # document for the project that the UI actually opens.
    project_id = staging_project_id or "gridforge-project"
    project_context = project_workspace_adapter.new_project(
        name="GridForge Project",
        project_id=project_id,
        activate_workspace=False,
    )
    engineering_context.update(project_id=project_context.project_id, project_name=project_context.name, discipline="sld")
    sld_document = gridforge_application.presentation
    if not isinstance(sld_document, SLDDocument):
        raise RuntimeError("Application did not establish an SLDDocument for the active project.")
    gridforge_application.attach_sld_service(
        SLDService(
            sld_document,
            symbol_presentation_factory=presentation_bootstrap.default_symbol_presentation,
            endpoint_anchor_resolver=presentation_bootstrap.resolve_sld_endpoint_anchor,
        )
    )
    gridforge_application.configure_project_presentation(
        presentation=sld_document,
        serializer=serialize_sld,
        deserializer=deserialize_sld,
    )
    if application_override is not None:
        # Recovery opens the package directly through Application after this
        # shell has been staged. Reinstall the composite SLD + workspace
        # activator because attach_sld_service() otherwise leaves only the
        # SLD binding active.
        project_workspace_adapter.configure_recovery_activation()
    sld_controller.register_document(sld_document)
    sld_controller.reconcile_presentation()

    # Resolve the canonical canvas synchronization callable before registering
    # lifecycle callbacks that may invoke it. This removes the composition-order
    # dependency on a later local binding.
    _refresh_active_canvas = getattr(canvas_plugin, "refresh_canvas", None)
    if not callable(_refresh_active_canvas):
        raise RuntimeError("CanvasPlugin does not expose refresh_canvas().")

    sld_update_coordinator_ref: dict[str, object | None] = {"value": None}

    def synchronize_canvas():
        """Audit background SLD topology before refreshing active/comparison projections."""
        coordinator = sld_update_coordinator_ref["value"]
        if isinstance(coordinator, SLDUpdateCoordinator):
            coordinator.reconcile_background_documents()
        snapshot = _refresh_active_canvas()
        active_document_id = project_workspace_lifecycle.documents.active_document_id
        if pending_viewport_restore["document_id"] == active_document_id:
            _restore_document_viewport(
                project_workspace_lifecycle.documents.active_document
            )
            pending_viewport_restore["document_id"] = None
        canvas_composition.surface.set_comparison_documents(
            project_workspace_lifecycle.documents.documents(),
            active_document_id=active_document_id,
        )
        if isinstance(coordinator, SLDUpdateCoordinator):
            comparison_document_id = comparison_viewport.document_id
            diagnostics = (
                coordinator.background_reconciliation_diagnostics.get(
                    comparison_document_id,
                    (),
                )
                if comparison_document_id
                else ()
            )
            if coordinator.background_reconciliation_error is not None:
                comparison_viewport.set_reconciliation_error(
                    coordinator.background_reconciliation_error
                )
            else:
                comparison_viewport.set_reconciliation_diagnostics(diagnostics)
        return snapshot

    # Post-commit workspace projections are recoverable, but never replay the
    # committed Application transition. A retry always reads the current
    # lifecycle state and is invalidated by any newer workspace event.
    workspace_sync_generation = 0
    workspace_sync_failures: dict[str, str] = {}
    workspace_sync_retry_timers: list[QTimer] = []
    workspace_sync_max_retries = 3
    workspace_sync_retry_delays_ms = (250, 1000, 3000)

    def _publish_workspace_sync_health() -> None:
        status_bar = window.statusBar()
        if workspace_sync_failures:
            failed = ", ".join(sorted(workspace_sync_failures))
            status_bar.showMessage(
                "Workspace projection needs reconciliation: " + failed
            )
        elif status_bar.currentMessage().startswith("Workspace projection needs reconciliation:"):
            status_bar.clearMessage()

    def _attempt_workspace_sync_step(
        step: str,
        operation: Callable[[], None],
        change: ProjectWorkspaceChanged,
    ) -> bool:
        try:
            operation()
        except Exception as exc:
            workspace_sync_failures[step] = f"{type(exc).__name__}: {exc}"
            logging.getLogger(__name__).exception(
                "Project workspace projection step failed: operation=%s project_id=%s step=%s",
                change.operation,
                change.project_id,
                step,
            )
            return False
        workspace_sync_failures.pop(step, None)
        return True

    def _workspace_sync_operations(change: ProjectWorkspaceChanged) -> tuple[tuple[str, Callable[[], None]], ...]:
        document = change.state.document
        project = change.state.project
        next_document_id = document.document_id if isinstance(document, SLDDocument) else None

        def clear_previous_canvas_state() -> None:
            # New/open/close project boundaries are cleared by the canonical
            # Application-event projection before its canvas refresh. This
            # handler owns only in-project document close/replacement cleanup.
            if change.operation in {"new", "open", "close"}:
                return
            current_context = engineering_context.current
            if (
                current_context.document_id != next_document_id
                or current_context.project_id != getattr(project, "project_id", None)
                or change.operation == "replace_document"
            ):
                next_project_id = getattr(project, "project_id", None)
                if (
                    current_context.project_id is not None
                    and current_context.project_id == next_project_id
                ):
                    canvas_composition.clear_document_interaction_state()
                else:
                    canvas_composition.clear_project_state()

        def update_context() -> None:
            current_context = engineering_context.current
            engineering_context.update(
                project_id=getattr(project, "project_id", None),
                project_name=getattr(project, "name", None),
                document_id=next_document_id,
                discipline=(
                    "sld"
                    if change.operation in {"new", "open"}
                    else current_context.discipline
                ),
                selected_ids=tuple(str(value) for value in _selected_sld_ids()),
            )
            # Re-project aggregate validation after document activation. Only
            # diagnostics carrying this exact document identity are navigable.
            for projection_key in ("validation_projection", "library_validation_projection"):
                projection = resources.get(projection_key)
                refresh = getattr(projection, "refresh_from_application", None)
                if callable(refresh):
                    refresh()

        def update_properties_panel() -> None:
            properties_panel = panels_plugin.get_panel("properties")
            if isinstance(document, SLDDocument):
                document_changed = getattr(properties_panel, "handle_sld_document_changed", None)
                if callable(document_changed):
                    document_changed()
            else:
                clear_annotations = getattr(properties_panel, "clear_sld_annotation_controls", None)
                if callable(clear_annotations):
                    clear_annotations()

        operations: list[tuple[str, Callable[[], None]]] = [
            ("previous canvas document state", clear_previous_canvas_state),
            ("engineering context", update_context),
        ]
        if isinstance(document, SLDDocument):
            operations.append(("SLD presentation reconciliation", sld_controller.reconcile_presentation))
        # The adapter's presentation-activation bridge already adopted this
        # document (or None on close) before publishing the committed change.
        # Do not call set_sld_document() here: it is a transactional participant.
        operations.extend((
            ("SLD document tabs", workspace_surface_host.refresh_sld_document_tabs),
            ("canvas synchronization", synchronize_canvas),
            ("properties panel", update_properties_panel),
        ))
        return tuple(operations)

    def _run_workspace_sync(
        change: ProjectWorkspaceChanged,
        generation: int,
        retry_number: int,
    ) -> None:
        operations = _workspace_sync_operations(change)
        available_steps = {step for step, _operation in operations}
        # If the current authoritative document no longer has a failed
        # surface (for example, an SLD reconciliation after a close), that
        # failure is obsolete and must not keep the workspace degraded.
        for obsolete_step in set(workspace_sync_failures) - available_steps:
            workspace_sync_failures.pop(obsolete_step, None)
        pending_steps = set(workspace_sync_failures) if retry_number else available_steps
        for step, operation in operations:
            if step not in pending_steps:
                continue
            _attempt_workspace_sync_step(step, operation, change)
        _publish_workspace_sync_health()
        if not workspace_sync_failures or retry_number >= workspace_sync_max_retries:
            return

        delay = workspace_sync_retry_delays_ms[retry_number]

        def retry_from_authoritative_state() -> None:
            if generation != workspace_sync_generation:
                return
            current_state = project_workspace_adapter.state
            current_project = current_state.project
            current_project_id = (
                current_project.project_id
                if current_project is not None
                else change.project_id
            )
            retry_change = ProjectWorkspaceChanged(
                operation=change.operation,
                state=current_state,
                project_id=current_project_id,
            )
            # The Application transition is already committed. Reconcile
            # projections from the latest adapter state; never replay commands.
            _run_workspace_sync(retry_change, generation, retry_number + 1)

        retry_timer = QTimer(window)
        retry_timer.setSingleShot(True)
        retry_timer.setInterval(delay)
        workspace_sync_retry_timers.append(retry_timer)
        ui_timer_registry.register(retry_timer)
        workspace_sync_retry_registry.register(retry_timer)

        def _run_scheduled_retry() -> None:
            if retry_timer in workspace_sync_retry_timers:
                workspace_sync_retry_timers.remove(retry_timer)
            ui_timer_registry.discard(retry_timer)
            workspace_sync_retry_registry.discard(retry_timer)
            retry_timer.deleteLater()
            retry_from_authoritative_state()

        retry_timer.timeout.connect(_run_scheduled_retry)
        retry_timer.start()

    initial_workspace_state = project_workspace_adapter.state
    _selection_scope = {
        "project_id": (
            initial_workspace_state.project.project_id
            if initial_workspace_state.project is not None
            else None
        ),
        "document_id": (
            initial_workspace_state.document.document_id
            if initial_workspace_state.document is not None
            else None
        ),
    }

    def handle_project_workspace_changed(change: ProjectWorkspaceChanged) -> None:
        nonlocal workspace_sync_generation
        workspace_sync_generation += 1
        generation = workspace_sync_generation
        next_project_id = (
            change.state.project.project_id
            if change.state.project is not None
            else None
        )
        next_document_id = (
            change.state.document.document_id
            if change.state.document is not None
            else None
        )
        # Selection identities are scoped to the active project/document.
        # Clear them only after a committed scope change; rollback events that
        # restore the same scope retain the user's prior selection.
        if (
            next_project_id != _selection_scope["project_id"]
            or next_document_id != _selection_scope["document_id"]
        ):
            canvas_composition.selection_manager.clear()
            _selection_scope["project_id"] = next_project_id
            _selection_scope["document_id"] = next_document_id
        # A newer committed workspace transition invalidates and cancels
        # every delayed projection retry from the previous transition.
        for retry_timer in tuple(workspace_sync_retry_timers):
            try:
                retry_timer.stop()
            except Exception:
                logging.getLogger(__name__).exception(
                    "Failed to stop an obsolete workspace projection retry timer."
                )
                continue
            workspace_sync_retry_registry.discard(retry_timer)
            ui_timer_registry.discard(retry_timer)
            retry_timer.deleteLater()
            workspace_sync_retry_timers.remove(retry_timer)
        workspace_sync_failures.clear()
        _publish_workspace_sync_health()
        _run_workspace_sync(change, generation, 0)

    resources["project_workspace_observer"] = handle_project_workspace_changed
    project_workspace_adapter.subscribe(handle_project_workspace_changed)

    def _new_sld_document() -> None:
        # The adapter publishes ProjectWorkspaceChanged after activation;
        # handle_project_workspace_changed is the sole UI synchronization path.
        project_workspace_adapter.new_sld_document()

    def _close_sld_document(document_id: str) -> None:
        document = project_workspace_adapter.documents.require(document_id)
        if project_workspace_adapter.is_document_dirty(document_id):
            box = QMessageBox(window)
            box.setWindowTitle("Close SLD Document")
            box.setAccessibleName("Confirm closing an SLD document with unsaved changes")
            box.setAccessibleDescription(
                f"Document {document.name} contains unsaved changes. Choose Save to persist them, "
                "Don't Save to discard them, or Cancel to keep the document open."
            )
            box.setText("Save changes to " + str(document.name) + "?")
            save_button = box.addButton("Save", QMessageBox.ButtonRole.AcceptRole)
            discard_button = box.addButton("Don't Save", QMessageBox.ButtonRole.DestructiveRole)
            cancel_button = box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
            for button, name, description in (
                (save_button, "Save SLD document changes", "Save the current document before closing it."),
                (discard_button, "Discard SLD document changes", "Discard unsaved changes and close the document."),
                (cancel_button, "Cancel SLD document closure", "Keep the document open without changing its saved state."),
            ):
                button.setAccessibleName(name)
                button.setAccessibleDescription(description)
                button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            QWidget.setTabOrder(save_button, discard_button)
            QWidget.setTabOrder(discard_button, cancel_button)
            box.setDefaultButton(save_button)
            box.exec()
            clicked = box.clickedButton()
            if clicked is cancel_button:
                return
            decision = "save" if clicked is save_button else "discard"
        else:
            decision = "discard"
        try:
            # Successful transitions publish once through the adapter. The
            # subscribed handler refreshes tabs, context, canvas and inspector.
            project_workspace_adapter.close_document(document_id, decision=decision)
        except BaseException as exc:
            QMessageBox.critical(window, "Close SLD Document", str(exc))

    workspace_surface_host.configure_sld_document_lifecycle(
        project_workspace_lifecycle.documents,
        activate=project_workspace_adapter.activate_document,
        new_document=_new_sld_document,
        close_document=_close_sld_document,
    )
    workspace_surface_host.refresh_sld_document_tabs()
    sld_canvas_snapshot = sld_canvas_projection.project(sld_document.model)
    context = PluginContext(main_window=window, parent=window, application=gridforge_application, root_widget=root_widget, controller=controller, action_router=action_router, equipment_registry=equipment_registry, symbol_registry=presentation_bootstrap.symbol_registry, sld_document=sld_document, sld_canvas_projection=sld_canvas_projection, sld_canvas_render_system=sld_canvas_render_system, tool_manager=tool_manager, services={"motor_dynamics_composition": getattr(gridforge_application, "motor_dynamics_composition", None), "recovery_artifact_store": gridforge_application.recovery_artifact_store}, metadata={"sld_canvas_snapshot": sld_canvas_snapshot, "engineering_context_store": engineering_context, "project_id": project_context.project_id, "project_workspace_adapter": project_workspace_adapter, "panel_presentation_bridge": panel_presentation_bridge, "workspace_controller": workspace_controller, "selection_manager": canvas_composition.selection_manager, "graphics_view": canvas_composition.view})
    contexts = {plugin_id: context for plugin_id in plugin_manager.plugin_ids}; plugin_manager.set_contexts(contexts); plugin_manager.initialize_all()
    # Menu and toolbar enabled states are projections of the canonical action
    # router. Refresh them whenever selection, workspace, project, or tool
    # context changes outside an action-trigger callback.
    def _refresh_action_presentations(_context: object) -> None:
        # All action surfaces are projections of the same canonical router.
        # Selection/tool/project changes must refresh the contextual toolbar
        # as well as menu and primary-toolbar enabled/checked state.
        window.refresh_contextual_toolbar()
        for plugin_id in ("menu", "toolbar"):
            entry = plugin_registry.get_entry(plugin_id)
            plugin = entry.plugin if entry is not None else None
            refresh = getattr(plugin, "refresh_enabled_states", None)
            if callable(refresh):
                refresh()

    resources["engineering_context_action_observer"] = _refresh_action_presentations
    engineering_context.subscribe(_refresh_action_presentations)
    workspace_surface_host.region_visibility_changed.connect(
        lambda *_: _refresh_action_presentations(engineering_context.current)
    )
    # Command-history availability can change without an engineering-context
    # update (for example, a canvas command). Refresh menu/toolbar QAction state
    # whenever the canonical Controller reports a state transition.
    controller.state_changed.connect(
        lambda: _refresh_action_presentations(engineering_context.current)
    )
    _refresh_action_presentations(engineering_context.current)
    status_plugin = plugin_registry.get_entry("status").plugin if plugin_registry.get_entry("status") is not None else None
    properties_panel = panels_plugin.get_panel("properties"); project_panel = panels_plugin.get_panel("project"); equipment_panel = panels_plugin.get_panel("equipment"); element_list_panel = panels_plugin.get_panel("element_list"); messages_panel = panels_plugin.get_panel("messages"); study_cases_panel = panels_plugin.get_panel("study_cases")
    for panel_id, panel in (("properties", properties_panel), ("project", project_panel), ("equipment", equipment_panel), ("element_list", element_list_panel), ("messages", messages_panel), ("study_cases", study_cases_panel)):
        if panel is None: raise RuntimeError(f"PanelsPlugin did not create required {panel_id!r} presentation.")
    library_messages_panel = MessagesPanelWidget(parent=window)
    resources["library_messages_panel"] = library_messages_panel
    workspace_surface_host.bind_library_diagnostics(library_messages_panel)

    properties_panel.bind_instrumentation_wiring_navigator(instrumentation_wiring_navigator)
    # Preserve transient tool/status feedback in the persistent engineering diagnostics region.
    def _report_engineering_feedback(message: str) -> None:
        messages_panel.append_message(f"Engineering feedback: {message}")
        library_messages_panel.append_message(f"Engineering feedback: {message}")

    controller.status_message_reported.connect(_report_engineering_feedback)

    def _report_action_failure(action_id: str, error: Exception) -> None:
        """Surface routed UI/Application failures in the persistent Messages panel."""
        code = str(getattr(error, "code", "") or type(error).__name__)
        message = str(getattr(error, "message", "") or error)
        details = getattr(error, "details", None)
        diagnostic = f"Action failed [{action_id}] — {code}: {message}"
        if details:
            diagnostic += f" | Details: {dict(details)!r}"
        cause = getattr(error, "cause", None)
        if cause is not None:
            diagnostic += f" | Cause: {cause}"
        messages_panel.append_message(diagnostic)
        library_messages_panel.append_message(diagnostic)

    action_router.set_error_handler(_report_action_failure)
    # Utility panels are physically re-homed into editor Regions. Their
    # QDockWidget wrappers remain compatibility-only.
    detached = {}
    for panel_id in ("project", "equipment", "properties", "element_list", "messages", "study_cases"):
        widget = panels_plugin.detach_panel(panel_id)
        if widget is not None:
            detached[panel_id] = widget
    explorer_tabs = QTabWidget(window)
    explorer_tabs.setObjectName("GridForgeExplorerTabs")
    explorer_tabs.setDocumentMode(True)
    explorer_tabs.setMovable(False)
    explorer_tabs.setTabsClosable(False)
    layer_manager_panel = SLDLayerManagerWidget(
        sld_controller=sld_controller,
        parent=explorer_tabs,
        auto_subscribe=False,
    )
    resources["sld_layer_manager_panel"] = layer_manager_panel
    layer_manager_panel.subscribe()
    layer_manager_panel.setObjectName("SLDLayerManagerPanel")
    canvas_composition.view.layers_requested.connect(_show_layer_manager)
    if "project" in detached:
        explorer_tabs.addTab(detached["project"], "Project")
    if "equipment" in detached:
        explorer_tabs.addTab(detached["equipment"], "Equipment")
    if "element_list" in detached:
        explorer_tabs.addTab(detached["element_list"], "Elements")
    explorer_tabs.addTab(layer_manager_panel, "Layers")
    workspace_surface_host.set_region_widgets(
        "sld",
        explorer=explorer_tabs,
        inspector=detached.get("properties"),
        diagnostics=detached.get("messages"),
    )
    workspace_surface_host.validate_required_region_widgets(
        "sld",
        ("tool_shelf", "explorer", "canvas", "sidebar", "diagnostics"),
    )
    workspace_surface_host.set_region_widgets(
        "control",
        inspector=control_workspace.editor_inspector,
        status=control_workspace.editor_status,
    )
    workspace_surface_host.validate_required_region_widgets(
        "control",
        ("explorer", "sidebar", "status"),
    )
    workspace_surface_host.set_region_widgets(
        "protection",
        explorer=protection_workspace.editor_explorer,
        inspector=protection_workspace.editor_inspector,
        diagnostics=protection_workspace.editor_diagnostics,
        status=protection_workspace.editor_status,
    )
    workspace_surface_host.validate_required_region_widgets(
        "protection",
        ("explorer", "sidebar", "diagnostics", "status"),
    )
    study_inspector = StudyInspectorWidget(
        dashboard=motor_dynamics_dashboard,
        authoring_widget=study_cases_panel.authoring_widget(),
        command_widget=study_cases_panel.command_widget(),
        parent=window,
    )
    workspace_surface_host.set_region_widgets(
        "study",
        explorer=detached.get("study_cases"),
        inspector=study_inspector,
    )
    # Study Cases is the Explorer; the Inspector owns New Case authoring, lifecycle commands and contextual diagnostics.
    workspace_surface_host.validate_required_region_widgets(
        "study",
        ("explorer", "sidebar"),
    )

    def _on_render_diagnostic(diagnostic: object) -> None:
        message = (
            "SLD rendering failure: "
            f"node={getattr(diagnostic, 'node_id', '<unknown>')} "
            f"equipment={getattr(diagnostic, 'equipment_id', None) or '<none>'} "
            f"symbol={getattr(diagnostic, 'symbol_id', None) or '<none>'} "
            f"{getattr(diagnostic, 'message', diagnostic)}"
        )
        # Rendering failures are engineering diagnostics, not just log rows.
        # Route failures with a canonical scene identity through the same
        # Messages -> SelectionManager -> Inspector navigation path used by
        # rejected wire/insertion gestures. Keep unidentifiable failures
        # visible as ordinary messages rather than inventing a target.
        target_identity = getattr(diagnostic, "target_identity", None)
        target_domain = getattr(diagnostic, "target_domain", "node")
        equipment_id = getattr(diagnostic, "equipment_id", None)
        if isinstance(target_identity, str) and target_identity.strip():
            controller.show_targeted_diagnostic(
                message, target_identity.strip(), str(target_domain or "node")
            )
        elif isinstance(equipment_id, str) and equipment_id.strip():
            controller.show_targeted_diagnostic(
                message, equipment_id.strip(), "node"
            )
        else:
            messages_panel.append_message(message)

    sld_canvas_render_system.bind_diagnostic_sink(_on_render_diagnostic)
    for diagnostic in sld_canvas_render_system.render_diagnostics:        _on_render_diagnostic(diagnostic)
    def study_case_error_handler(error: BaseException) -> None:
        QMessageBox.critical(window, "Study Case", str(error))

    study_case_controller = StudyCaseController(
        application=gridforge_application,
        error_handler=study_case_error_handler,
    )
    study_tool_runtime.bind_study_case_controller(study_case_controller)
    study_tool_runtime.bind_study_case_selection_provider(study_cases_panel.selected_case_id)
    workspace_surface_host.bind_study_case_panel(study_cases_panel)
    study_result_export_service = StudyResultExportService()
    def export_selected_study_result(result: object, destination: str) -> object:
        """Use typed Application JSON for live/archive records and the shared CSV exporter."""
        is_archived = getattr(result, "record_id", None) is not None
        if is_archived:
            record_id = getattr(result, "record_id", None)
            if record_id is None:
                raise ValueError("The selected archived Study Result has no archive record identity.")
            if str(destination).lower().endswith(".json"):
                payload = gridforge_application.export_archived_study_result(record_id)
                if not isinstance(payload, str) or not payload:
                    raise RuntimeError("Application returned an empty archived Study Result export.")
                # ControlSurfaceHost provides a same-directory temporary destination
                # and atomically replaces the requested file only after this returns.
                with open(destination, "w", encoding="utf-8") as stream:
                    stream.write(payload)
                    stream.write(chr(10))
                return destination

            # CSV must use the same fresh, project-scoped archive lookup as JSON;
            # never serialize a potentially stale Reports list projection.
            archived_result = gridforge_application.read_archived_study_result(record_id)
            if getattr(archived_result, "record_id", None) != record_id:
                raise RuntimeError("Application resolved a different archived execution identity.")
            return study_result_export_service.export_to_path(archived_result, destination)

        if str(destination).lower().endswith(".json"):
            study_id = getattr(result, "study_id", None)
            if study_id is None:
                raise ValueError("The selected live Study Result has no Study Case identity.")
            payload = study_case_controller.export_study_result(study_id)
            if not isinstance(payload, str) or not payload:
                raise RuntimeError("Application returned an empty typed Study Result export.")
            # ControlSurfaceHost provides a same-directory temporary destination
            # and atomically replaces the requested file only after this returns.
            with open(destination, "w", encoding="utf-8") as stream:
                stream.write(payload)
                stream.write(chr(10))
            return destination
        return study_result_export_service.export_to_path(result, destination)

    workspace_surface_host.bind_study_result_export_handler(
        export_selected_study_result
    )
    study_cases_panel.set_export_handler(study_result_export_service.export_to_path)
    study_cases_panel.set_run_handler(study_case_controller.run_study)
    study_cases_panel.set_run_draft_handler(study_case_controller.run_draft_study)
    study_cases_panel.set_cancel_handler(study_case_controller.cancel_study)
    study_cases_panel.set_run_error_handler(study_case_controller.handle_async_error)
    study_cases_panel.set_create_handler(study_case_controller.create_study_case)
    study_cases_panel.set_applicability_provider(study_case_controller.study_applicability_report)
    study_cases_panel.set_protection_catalog_handler(
        study_case_controller.read_protection_authoring_catalog
    )
    def _study_case_selection_changed(row: object | None) -> None:
        study_inspector.set_study_case(row)
        workspace_surface_host.select_study_result(
            getattr(row, "study_id", None) if row is not None else None
        )

    study_cases_panel.set_selection_changed_handler(_study_case_selection_changed)
    resources["study_case_controller"] = study_case_controller

    canvas_composer.bind_selection_projection(composition=canvas_composition, properties_panel=properties_panel); selection_projection = canvas_composition.selection_projection
    if selection_projection is None: raise RuntimeError("CanvasComposer did not create the canonical SelectionProjectionCoordinator.")
    def _activate_diagnostic_document(
        document_id: str,
        expected_project_id: str,
        expected_activation_generation: int,
    ) -> bool:
        """Activate only the exact document in the originating project activation."""
        if (
            not isinstance(document_id, str)
            or not document_id.strip()
            or not isinstance(expected_project_id, str)
            or not expected_project_id.strip()
            or isinstance(expected_activation_generation, bool)
            or not isinstance(expected_activation_generation, int)
            or expected_activation_generation < 1
        ):
            return False
        lifecycle = project_workspace_adapter.project_lifecycle
        document = project_workspace_adapter.documents.get(document_id.strip())
        active_context = lifecycle.context
        if (
            lifecycle.state != "ACTIVE"
            or active_context is None
            or active_context.project_id != expected_project_id
            or lifecycle.activation_generation != expected_activation_generation
            or not isinstance(document, SLDDocument)
            or document.project_id != expected_project_id
        ):
            return False
        try:
            _activate_workspace(SLD_WORKSPACE_ID, "sld")
            # Workspace activation must not replace the project activation;
            # recheck before changing the active document.
            if (
                lifecycle.state != "ACTIVE"
                or lifecycle.context is not active_context
                or lifecycle.activation_generation != expected_activation_generation
            ):
                return False
            if project_workspace_adapter.active_document_id != document.document_id:
                project_workspace_adapter.activate_document(document.document_id)
        except Exception:
            return False
        return (
            lifecycle.state == "ACTIVE"
            and lifecycle.context is active_context
            and lifecycle.activation_generation == expected_activation_generation
            and project_workspace_adapter.active_document_id == document.document_id
        )

    def _focus_draft_diagnostic_target(identity: object, domain: str) -> bool | tuple[str, str]:
        """Focus a canonical SLD object or its exact electrical endpoint anchor."""
        return focus_sld_diagnostic_target(
            identity,
            domain,
            selection_manager=canvas_composition.selection_manager,
            scene=canvas_composition.view.graphics_scene(),
            view=canvas_composition.view,
        )

    diagnostic_navigation_router = DiagnosticNavigationRouter(
        application=gridforge_application,
        activate_workspace=_activate_workspace,
    )
    resources["diagnostic_navigation_router"] = diagnostic_navigation_router
    control_workspace.bind_diagnostic_navigation_router(diagnostic_navigation_router)
    protection_workspace.bind_diagnostic_navigation_router(diagnostic_navigation_router)
    messages_panel.bind_diagnostic_navigation_router(diagnostic_navigation_router)
    library_messages_panel.bind_diagnostic_navigation_router(diagnostic_navigation_router)
    def _publish_shared_diagnostics(source: str, entries: object) -> None:
        messages_panel.set_routed_diagnostics(source, entries)
        library_messages_panel.set_routed_diagnostics(source, entries)

    control_workspace.bind_diagnostic_sink(_publish_shared_diagnostics)
    protection_workspace.bind_diagnostic_sink(_publish_shared_diagnostics)
    for diagnostic_panel in (messages_panel, library_messages_panel):
        diagnostic_panel.bind_routed_diagnostic_handler(
            "control", control_workspace.navigate_diagnostic_target
        )
        diagnostic_panel.bind_routed_diagnostic_handler(
            "protection", protection_workspace.navigate_diagnostic_target
        )

    properties_panel.bind_diagnostic_locator(_focus_draft_diagnostic_target)
    messages_panel.bind_diagnostic_navigation(
        canvas_composition.selection_manager,
        _focus_draft_diagnostic_target,
        document_activator=_activate_diagnostic_document,
    )

    def _focus_library_diagnostic_target(identity: object, domain: str) -> bool | tuple[str, str]:
        """Navigate from Libraries to the canonical SLD target before selection."""
        _activate_workspace(SLD_WORKSPACE_ID, "sld")
        return _focus_draft_diagnostic_target(identity, domain)

    library_messages_panel.bind_diagnostic_navigation(
        canvas_composition.selection_manager,
        _focus_library_diagnostic_target,
        document_activator=_activate_diagnostic_document,
    )
    controller.targeted_diagnostic_reported.connect(messages_panel.append_targeted_diagnostic)
    controller.targeted_diagnostic_reported.connect(library_messages_panel.append_targeted_diagnostic)
    workspace_controller.activate_default()
    _refresh_action_presentations(engineering_context.current)
    # Initial workspace activation may not publish a ProjectWorkspaceChanged
    # event; explicitly synchronize the annotation inspector after binding.
    active_sld_document = project_workspace_lifecycle.documents.active_document
    if isinstance(active_sld_document, SLDDocument):
        properties_panel.handle_sld_document_changed()
    else:
        properties_panel.clear_sld_annotation_controls()
    sld_update_coordinator = SLDUpdateCoordinator(
        application=gridforge_application,
        synchronizer=sld_read_synchronizer,
        canvas_refresh=synchronize_canvas,
        draft_projection=canvas_composition.draft_sld_projection,
        project_state_clear=canvas_composition.clear_project_state,
        document_interaction_clear=canvas_composition.clear_document_interaction_state,
        documents_provider=lambda: project_workspace_lifecycle.documents.documents(),
        active_document_provider=lambda: project_workspace_lifecycle.documents.active_document,
    )
    sld_update_coordinator_ref["value"] = sld_update_coordinator
    bind_refresh_metrics = getattr(
        canvas_plugin, "bind_application_refresh_metrics_provider", None
    )
    if not callable(bind_refresh_metrics):
        raise RuntimeError(
            "CanvasPlugin does not expose application refresh metrics binding."
        )
    bind_refresh_metrics(lambda: sld_update_coordinator.last_refresh_metrics)

    def _comparison_diagnostics_for_document(document_id: str):
        if sld_update_coordinator.background_reconciliation_error is not None:
            return ({
                "code": "BACKGROUND_RECONCILIATION_FAILED",
                "message": str(sld_update_coordinator.background_reconciliation_error),
            },)
        return sld_update_coordinator.background_reconciliation_diagnostics.get(
            document_id,
            (),
        )

    comparison_viewport.set_reconciliation_diagnostics_provider(
        _comparison_diagnostics_for_document
    )
    # The workspace and central UI boundary share one coordinator. The
    # coordinator owns event projection; its callback refreshes only the
    # inspector/status presentation, never a second canvas projection.
    control_update_coordinator = control_workspace.update_coordinator
    element_list_panel.bind_selection_manager(canvas_composition.selection_manager)
    bind_project_selection = getattr(project_panel, "bind_selection_manager", None)
    if callable(bind_project_selection):
        bind_project_selection(canvas_composition.selection_manager)
    bind_project_document_navigation = getattr(project_panel, "bind_document_navigation", None)
    if callable(bind_project_document_navigation):
        bind_project_document_navigation(_activate_diagnostic_document)
    def _on_selection_changed(_selection_state: object) -> None:
        # Resolve the owning discipline from canonical selection domains. A
        # non-additive selection belongs to one domain group; mixed-domain
        # additive selections are deliberately not allowed to switch editors.
        manager = canvas_composition.selection_manager
        selected_sld_ids = tuple(dict.fromkeys(
            identity
            for domain in (manager.NODE, manager.CONNECTION, manager.TERMINAL)
            for identity in manager.get_selected_ids(domain=domain)
        ))
        selected_control_ids = tuple(dict.fromkeys(
            identity
            for domain in ("control.component", "control.connection")
            for identity in manager.get_selected_ids(domain=domain)
        ))
        selected_protection_ids = manager.get_selected_ids(domain=manager.PROTECTION)
        active_groups = sum(bool(items) for items in (
            selected_sld_ids,
            selected_control_ids,
            selected_protection_ids,
        ))
        if active_groups != 1:
            return
        if selected_sld_ids and engineering_context.current.discipline != "sld":
            _activate_workspace(
                SLD_WORKSPACE_ID,
                "sld",
                preserve_sld_selection=True,
            )
        elif selected_control_ids and engineering_context.current.discipline != "control":
            _activate_workspace(CONTROL_WORKSPACE_ID, "control")
        elif selected_protection_ids and engineering_context.current.discipline != "protection":
            _activate_workspace(PROTECTION_WORKSPACE_ID, "protection")

        # Only SLD-owned identities may enter SLD action/toolbar context.
        if engineering_context.current.discipline != "sld":
            return
        engineering_context.update(selected_ids=selected_sld_ids)
        workspace_surface_host.refresh_selection_context(selected_sld_ids)

    canvas_composition.selection_manager.selection_state_changed.connect(_on_selection_changed)

    def _on_controller_tool_changed(current: object, previous: object) -> None:
        # This Controller owns SLD tool state. Do not let a hidden SLD tool
        # change overwrite the active Control/Protection/Study tool context.
        if engineering_context.current.discipline == "sld":
            engineering_context.update(active_tool=current)
        workspace_surface_host.refresh_tool_shelves()

    if callable(getattr(controller, "tool_changed", None).connect if getattr(controller, "tool_changed", None) is not None else None):
        controller.tool_changed.connect(_on_controller_tool_changed)
    def _playback_frame_is_current(frame: object) -> bool:
        """Revalidate the complete Application project scope for every UI frame."""
        lifecycle = getattr(gridforge_application, "project_lifecycle", None)
        context = getattr(lifecycle, "context", None)
        generation = getattr(lifecycle, "activation_generation", None)
        revision = getattr(gridforge_application, "revision", None)
        active_document = project_workspace_lifecycle.documents.active_document
        active_project = project_workspace_lifecycle.project
        matches_revision = getattr(
            getattr(frame, "source_revision", None),
            "matches_study_state",
            None,
        )
        return bool(
            context is not None
            and active_project is not None
            and active_document is not None
            and getattr(context, "project_id", None) == getattr(frame, "project_id", None)
            and getattr(active_project, "project_id", None) == getattr(frame, "project_id", None)
            and getattr(active_document, "project_id", None) == getattr(frame, "project_id", None)
            and generation == getattr(frame, "activation_generation", None)
            and callable(matches_revision)
            and matches_revision(revision)
        )

    transient_sld_playback_overlay = TransientSLDPlaybackOverlay(
        scene=canvas_composition.view.graphics_scene,
        selection_manager=canvas_composition.selection_manager,
        frame_is_current=_playback_frame_is_current,
    )
    def _apply_transient_playback_frame(frame: object | None) -> bool:
        """Update read-only equipment annotations and branch/switch playback labels."""
        current = transient_sld_playback_overlay.apply_frame(frame)
        sld_canvas_render_system.set_transient_playback_frame(frame if current else None)
        return current

    study_cases_panel.set_transient_playback_frame_handler(
        _apply_transient_playback_frame
    )
    resources["transient_sld_playback_overlay"] = transient_sld_playback_overlay

    def _update_study_result_overlay(result: object | None) -> None:
        """Refresh the SLD only when the selected result snapshot changes."""
        if sld_canvas_projection.set_study_result(result):
            synchronize_canvas()

    def _navigate_contingency_to_sld(element_ids: tuple[str, ...]) -> None:
        """Select the clicked contingency's affected equipment in the canonical SLD."""
        _activate_workspace(SLD_WORKSPACE_ID, "sld")
        manager = canvas_composition.selection_manager
        manager.clear(domain="node")
        manager.clear(domain="connection")
        document_model = getattr(gridforge_application.presentation, "model", None)
        targets: list[tuple[str, str]] = []
        for element_id in element_ids:
            node = None
            if document_model is not None:
                node_getter = getattr(document_model, "get_node_by_equipment_id_optional", None)
                if callable(node_getter):
                    node = node_getter(str(element_id))
                if node is None:
                    node_getter = getattr(document_model, "get_node_optional", None)
                    if callable(node_getter):
                        node = node_getter(str(element_id))
            if node is not None:
                targets.append((str(getattr(node, "equipment_id", None) or element_id), "node"))
                continue
            if document_model is not None:
                connection = next((
                    item for item in getattr(document_model, "connections", ())
                    if str(getattr(item, "properties", {}).get("core_connection_id", "")) == str(element_id)
                ), None)
                if connection is not None:
                    targets.append((str(getattr(connection, "connection_id", "")), "connection"))
        targets = [(identity, domain) for identity, domain in targets if identity]
        if not targets:
            messages_panel.append_message(
                "Contingency navigation: none of the selected violation/outage equipment "
                "has a symbol or Core connection in the active SLD document."
            )
            return
        first_id, first_domain = targets[0]
        manager.select_single(first_id, domain=first_domain)
        for identity, domain in targets[1:]:
            manager.add_to_selection(identity, domain=domain)
        synchronize_canvas()
        canvas_composition.view.setFocus()

    bind_element_document_activator = getattr(element_list_panel, "bind_document_activator", None)
    if callable(bind_element_document_activator):
        bind_element_document_activator(_activate_diagnostic_document)
    element_list_projection = ElementListProjection(application=gridforge_application, panel=element_list_panel); event_messages_projection = ApplicationEventMessagesProjection(
        panel=messages_panel,
        project_id_provider=lambda: getattr(
            getattr(gridforge_application.project_lifecycle, "context", None),
            "project_id",
            None,
        ),
        activation_generation_provider=lambda: getattr(
            gridforge_application.project_lifecycle,
            "activation_generation",
            None,
        ),
    ); library_event_messages_projection = ApplicationEventMessagesProjection(
        panel=library_messages_panel,
        project_id_provider=lambda: getattr(getattr(gridforge_application.project_lifecycle, "context", None), "project_id", None),
        activation_generation_provider=lambda: getattr(gridforge_application.project_lifecycle, "activation_generation", None),
    ); project_hierarchy_projection = ProjectHierarchyProjection(adapter=project_workspace_adapter, panel=project_panel, application=gridforge_application); validation_projection = ValidationProjection(application=gridforge_application, panel=messages_panel); library_validation_projection = ValidationProjection(application=gridforge_application, panel=library_messages_panel)
    resources["validation_projection"] = validation_projection
    resources["library_validation_projection"] = library_validation_projection
    study_projection = StudyProjection(
        application=gridforge_application,
        panel=study_cases_panel,
        result_changed=_update_study_result_overlay,
        results_changed=workspace_surface_host.refresh_study_results,
    )

    def _transient_result_for_study(study_id: object) -> object | None:
        """Project the selected live transient result before Reports reads its immutable series."""
        study_projection.select_result(study_id)
        return study_cases_panel.transient_result_model

    workspace_surface_host.bind_transient_result_provider(_transient_result_for_study)
    study_cases_panel.set_contingency_navigation_handler(_navigate_contingency_to_sld)
    projection_coordinator = UIProjectionCoordinator(projections=(sld_update_coordinator, control_update_coordinator, selection_projection, element_list_projection, event_messages_projection, library_event_messages_projection, project_hierarchy_projection, validation_projection, library_validation_projection, study_projection)); resources["ui_projection_coordinator"] = projection_coordinator
    ui_update_boundary = UIUpdateBoundary(event_bus=gridforge_application.event_bus, projection_coordinator=projection_coordinator, queued=True); resources["ui_update_boundary"] = ui_update_boundary; ui_update_boundary.subscribe()
    bind_event_delivery_metrics = getattr(
        canvas_plugin, "bind_ui_event_delivery_metrics_provider", None
    )
    if not callable(bind_event_delivery_metrics):
        raise RuntimeError(
            "CanvasPlugin does not expose UI event delivery metrics binding."
        )
    bind_event_delivery_metrics(lambda: ui_update_boundary.delivery_metrics)
    sld_update_coordinator.reconcile_current_state()
    control_workspace.refresh()
    element_list_projection.refresh(ProjectLoaded(metadata={"project_id": project_context.project_id, "operation": "initial"})); event_messages_projection.refresh(ProjectLoaded(metadata={"project_id": project_context.project_id, "operation": "initial"})); library_event_messages_projection.refresh(ProjectLoaded(metadata={"project_id": project_context.project_id, "operation": "initial"})); validation_projection.refresh_from_application(); library_validation_projection.refresh_from_application(); selection_projection.refresh()
    # Project close is already completed by MainWindow.closeEvent before
    # UILifecycle.shutdown. Shutdown must only release remaining presentation
    # document state; it must never re-run the Application project transition
    # and accidentally prompt/save a dirty project a second time.
    def _dispose_sld_editor() -> None:
        # Workspace teardown deactivates the retained editor first. Permanent
        # unregistration then invokes SLDEditor.dispose_editor(), which releases
        # the CanvasComposition and its renderer/navigation/interaction owners.
        workspace_surface_host.editor_host.unregister_editor("sld-editor")

    def _dispose_library_editor() -> None:
        # The LibraryEditor owns the LibraryWorkspaceView subscription
        # lifecycle. unregister_editor retains the widget if disposal fails,
        # allowing the composition-root cleanup queue to retry it.
        workspace_surface_host.editor_host.unregister_editor("library-editor")

    def _cleanup_presentation() -> None:
        # Playback labels are transient child items; release them before the
        # canonical SLD scene and its equipment items are disposed.
        transient_sld_playback_overlay.clear()
        # UILifecycle owns presentation teardown only. Application executors
        # remain alive until EngineeringPluginHost has unregistered every
        # plugin-owned study handler and event-bus callback.
        _dispose_sld_editor()
        _dispose_library_editor()

    ui_lifecycle = UILifecycle(
        workspace_ready=lambda: project_workspace_adapter.state.workspace_id is not None,
        document_ready=lambda: project_workspace_adapter.state.document is not None,
        document_close=project_workspace_lifecycle.close_document,
        workspace_teardown=workspace_controller.close,
        cleanup=_cleanup_presentation,
    ); resources["ui_lifecycle"] = ui_lifecycle

    def project_transition_decision(context: object) -> object:
        project_name = getattr(context, "name", "the active project")
        box = QMessageBox(window)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("Unsaved Project Changes")
        box.setAccessibleName("Confirm project transition with unsaved changes")
        box.setAccessibleDescription(
            f"{project_name} has unsaved changes. Save before closing, discard the changes, "
            "or cancel the project transition."
        )
        box.setText(f"{project_name} has unsaved changes. Do you want to save before closing?")
        box.setStandardButtons(
            QMessageBox.StandardButton.Save
            | QMessageBox.StandardButton.Discard
            | QMessageBox.StandardButton.Cancel
        )
        box.setDefaultButton(QMessageBox.StandardButton.Save)
        transition_buttons = (
            (
                QMessageBox.StandardButton.Save,
                "Save project changes",
                "Save the active project before continuing the transition.",
            ),
            (
                QMessageBox.StandardButton.Discard,
                "Discard project changes",
                "Discard unsaved project changes and continue the transition.",
            ),
            (
                QMessageBox.StandardButton.Cancel,
                "Cancel project transition",
                "Keep the active project open and retain its unsaved changes.",
            ),
        )
        button_widgets = []
        for standard_button, name, description in transition_buttons:
            button = box.button(standard_button)
            button.setAccessibleName(name)
            button.setAccessibleDescription(description)
            button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            button_widgets.append(button)
        for previous, current in zip(button_widgets, button_widgets[1:]):
            QWidget.setTabOrder(previous, current)
        result = box.exec()
        if result == QMessageBox.StandardButton.Save:
            from core.application.project_transition import ProjectTransitionDecision
            return ProjectTransitionDecision.SAVE
        if result == QMessageBox.StandardButton.Discard:
            from core.application.project_transition import ProjectTransitionDecision
            return ProjectTransitionDecision.DISCARD
        from core.application.project_transition import ProjectTransitionDecision
        return ProjectTransitionDecision.CANCEL

    project_workspace_adapter.configure_transition_decision_provider(project_transition_decision)
    project_workspace_adapter.configure_save_as_path_provider(_choose_save_as_path)
    def project_close_failure_handler(operation: str, error: Exception) -> None:
        """Expose rejected close transitions instead of silently trapping the window."""
        QMessageBox.critical(
            window,
            "GridForge Could Not Close the Project",
            f"GridForge could not complete {operation}. The active project has been "
            f"kept open to protect unsaved work.\n\nDetails: {error}",
        )

    close_controller = ProjectCloseController(
        application=project_workspace_adapter,
        decision_provider=project_transition_decision,
        save_as_path_provider=_choose_save_as_path,
        failure_handler=project_close_failure_handler,
    )
    window.set_close_handler(close_controller.request_close)
    if status_plugin is None:
        raise RuntimeError("StatusPlugin is required for authoritative status integration.")
    status_plugin.bind_authoritative_state(
        controller=controller,
        application=gridforge_application,
        selection_manager=canvas_composition.selection_manager,
        graphics_view=canvas_composition.view,
        workspace_controller=workspace_controller,
        project_adapter=project_workspace_adapter,
    )
    controller.bind_status_plugin(status_plugin)

    startup_splash.status("GridForge is ready.")
    ui_lifecycle.start()
    ui_lifecycle.activate_document()
    if show_window:
        window.show()
        app.processEvents()
        startup_splash.finish(window)
    else:
        # A recovery candidate is fully composed and subscribed, but remains
        # invisible until recover_application() completes every validation and
        # invokes the composition's final commit callback.
        window.hide()
        startup_splash.close()
    resources.pop("startup_splash", None)
    setattr(window, "_gridforge_resources", resources)
    # Keep the established six-item build_application() return contract.
    # The engineering host is a composition-root lifecycle resource, attached
    # to the returned window for main() to shut down without changing callers.
    setattr(window, "_engineering_plugin_host", engineering_plugin_host)
    setattr(window, "_motor_dynamics_dashboard", motor_dynamics_dashboard)
    return app, window, plugin_manager, workspace_controller, ui_update_boundary, ui_lifecycle


def build_application(
    *,
    dwg_export_configuration: DWGExportConfiguration | None = None,
    dwg_plan_builder_factory: Callable[[Application], Callable[[str, SymbolProfile], DrawingPlan]] | None = None,
) -> tuple[QApplication, MainWindow, PluginManager, WorkspaceController, UIUpdateBoundary, UILifecycle]:
    resources: dict[str, object] = {}
    try:
        return _build_application_impl(
            resources,
            dwg_export_configuration=dwg_export_configuration,
            dwg_plan_builder_factory=dwg_plan_builder_factory,
        )
    except BaseException as startup_error:
        errors = _cleanup_startup_failure(resources)
        if errors:
            retry_errors = _cleanup_startup_failure(resources)
            if retry_errors:
                # Preserve every still-owned resource on the original startup
                # exception so callers/diagnostics can retry cleanup explicitly.
                setattr(startup_error, "_gridforge_cleanup_resources", resources)
                try:
                    startup_error.add_note(
                        "Startup cleanup remains incomplete; retry resources are retained "
                        "on exception._gridforge_cleanup_resources."
                    )
                except BaseException:
                    pass
        raise



def _retry_retired_shell_cleanup(active_window: MainWindow) -> None:
    """Retry cleanup retained from a replaced shell before the active shell exits."""
    retired = getattr(active_window, "_gridforge_retired_shells", [])
    if not isinstance(retired, list) or not retired:
        return
    remaining: list[tuple[MainWindow, tuple, dict[str, object]]] = []
    for old_window, old_shell, old_resources in retired:
        try:
            _old_app, _window, old_plugins, old_workspace, old_boundary, old_lifecycle = old_shell
            _shutdown_components(
                ui_lifecycle=old_lifecycle,
                workspace_controller=old_workspace,
                ui_update_boundary=old_boundary,
                plugin_manager=old_plugins,
                engineering_plugin_host=old_resources.get("engineering_plugin_host"),
                motor_dynamics_dashboard=old_resources.get("motor_dynamics_dashboard"),
                application=old_resources.get("application") if isinstance(old_resources.get("application"), Application) else None,
                control_workspace=old_resources.get("control_workspace") if isinstance(old_resources.get("control_workspace"), ControlWorkspace) else None,
                protection_workspace=old_resources.get("protection_workspace") if isinstance(old_resources.get("protection_workspace"), ProtectionWorkspace) else None,
                sld_controller=old_resources.get("sld_controller") if isinstance(old_resources.get("sld_controller"), SLDController) else None,
                cleanup_state=old_resources,
            )
            old_window.deleteLater()
        except BaseException:
            logging.getLogger(__name__).exception(
                "Retired application shell cleanup is still incomplete; retaining its resources."
            )
            remaining.append((old_window, old_shell, old_resources))
    setattr(active_window, "_gridforge_retired_shells", remaining)


def recover_application_shell(
    current_shell: tuple[QApplication, MainWindow, PluginManager, WorkspaceController, UIUpdateBoundary, UILifecycle],
    project_path: str,
) -> tuple[QApplication, MainWindow, PluginManager, WorkspaceController, UIUpdateBoundary, UILifecycle]:
    """Replace a degraded UI/Application composition from its canonical package.

    The current shell remains visible and untouched until a fully composed,
    synchronized, and identity-validated candidate is ready to be shown.
    """
    if not isinstance(current_shell, tuple) or len(current_shell) != 6:
        raise TypeError("current_shell must be the six-item build_application() result.")
    current_app, current_window, current_plugins, current_workspace, current_boundary, current_lifecycle = current_shell
    current_resources = getattr(current_window, "_gridforge_resources", None)
    if not isinstance(current_resources, dict):
        raise RuntimeError("The active shell does not expose its owned composition resources.")
    degraded_application = current_resources.get("application")
    if not isinstance(degraded_application, Application):
        raise RuntimeError("The active shell does not retain its authoritative Application.")

    candidate_resources: dict[str, object] = {}
    candidate_shell: dict[str, object] = {}

    def configure_replacement(replacement: Application) -> None:
        if not isinstance(replacement, Application):
            raise TypeError("Recovery replacement must be an Application.")
        bundle = _build_application_impl(
            candidate_resources,
            application_override=replacement,
            staging_project_id=f"recovery-staging-{uuid4().hex}",
            show_window=False,
            dwg_export_configuration=current_resources.get("dwg_export_configuration"),
            dwg_plan_builder_factory=current_resources.get("dwg_plan_builder_factory"),
        )
        if bundle[0] is not current_app:
            raise RuntimeError("Recovery candidate did not reuse the active QApplication.")
        candidate_shell["bundle"] = bundle
        adapter = candidate_resources.get("project_workspace_adapter")
        if not isinstance(adapter, ProjectWorkspaceApplicationAdapter):
            raise RuntimeError("Recovery candidate has no canonical project workspace adapter.")

    def synchronize_replacement(replacement: Application, context: object) -> None:
        if candidate_resources.get("application") is not replacement:
            raise RuntimeError("Recovery candidate resources are bound to another Application.")
        adapter = candidate_resources.get("project_workspace_adapter")
        if not isinstance(adapter, ProjectWorkspaceApplicationAdapter):
            raise RuntimeError("Recovery candidate workspace adapter is unavailable.")
        adapter.publish_recovered_project(context)

    def validate_replacement(replacement: Application, context: object) -> None:
        resources = candidate_resources
        lifecycle = resources.get("project_workspace_lifecycle")
        adapter = resources.get("project_workspace_adapter")
        sld_controller = resources.get("sld_controller")
        surface_host = resources.get("workspace_surface_host")
        canvas_composition = resources.get("canvas_composition")
        engineering_context = resources.get("engineering_context")
        if not isinstance(lifecycle, ProjectWorkspaceLifecycle):
            raise RuntimeError("Candidate ProjectWorkspaceLifecycle is unavailable.")
        if not isinstance(adapter, ProjectWorkspaceApplicationAdapter):
            raise RuntimeError("Candidate workspace adapter is unavailable.")
        if not isinstance(sld_controller, SLDController):
            raise RuntimeError("Candidate SLDController is unavailable.")
        if not isinstance(engineering_context, EngineeringContextStore):
            raise RuntimeError("Candidate engineering context is unavailable.")
        if surface_host is None:
            raise RuntimeError("Candidate workspace surface host is unavailable.")
        if canvas_composition is None or getattr(canvas_composition, "surface", None) is None:
            raise RuntimeError("Candidate SLD canvas surface is unavailable.")

        active = replacement.presentation
        documents = tuple(lifecycle.documents.documents())
        configuration = replacement.project_lifecycle.capture_presentation_configuration()
        collection_provider = configuration.collection_snapshot_provider
        if not callable(collection_provider):
            raise RuntimeError("Candidate presentation collection snapshot provider is unavailable.")
        collection = collection_provider()
        collection_documents = tuple(collection.documents)
        document_ids = tuple(document.document_id for document in documents)
        collection_ids = tuple(document.document_id for document in collection_documents)
        if not documents or document_ids != collection_ids:
            raise RuntimeError("Candidate DocumentManager does not match the restored collection order.")
        if lifecycle.documents.active_document is not active:
            raise RuntimeError("Candidate DocumentManager active document is not Application.presentation.")
        if collection.active_document is not active or collection.active_document_id != active.document_id:
            raise RuntimeError("Candidate restored collection active identity is inconsistent.")
        if any(document.project_id != context.project_id for document in documents):
            raise RuntimeError("Candidate DocumentManager retains a document from another project.")

        views = tuple(lifecycle.views.views())
        expected_view_ids = {f"{document.document_id}:sld" for document in documents}
        actual_view_ids = {view.view_id for view in views}
        if actual_view_ids != expected_view_ids:
            raise RuntimeError("Candidate logical SLD views do not exactly cover the restored documents.")
        if any(
            view.document_id not in document_ids
            or view.view_id != f"{view.document_id}:sld"
            or view.view_type != "sld"
            for view in views
        ):
            raise RuntimeError("Candidate logical SLD view references an unknown document or view type.")
        active_view = lifecycle.active_view
        if (
            active_view is None
            or active_view.view_id != f"{active.document_id}:sld"
            or active_view.document_id != active.document_id
        ):
            raise RuntimeError("Candidate active logical view does not match the restored active document.")

        if sld_controller.active_document is not active:
            raise RuntimeError("Candidate SLDController is not bound to the restored active document.")
        if replacement.sld_service.document is not active:
            raise RuntimeError("Candidate SLDService is not bound to the restored active document.")
        if getattr(surface_host, "sld_document", None) is not active:
            raise RuntimeError("Candidate workspace surface is not displaying the restored active document.")
        canvas_surface = canvas_composition.surface
        if getattr(canvas_surface, "document_id", None) != active.document_id:
            raise RuntimeError("Candidate SLD canvas surface is not displaying the restored active document.")
        canvas_snapshot = getattr(canvas_surface, "sld_canvas_snapshot", None)
        projected_node_ids = tuple(node.node_id for node in canvas_snapshot.nodes) if canvas_snapshot is not None else ()
        projected_connection_ids = tuple(connection.connection_id for connection in canvas_snapshot.connections) if canvas_snapshot is not None else ()
        model_node_ids = tuple(node.node_id for node in active.model.nodes)
        model_connection_ids = tuple(connection.connection_id for connection in active.model.connections)
        if (
            canvas_snapshot is None
            or projected_node_ids != model_node_ids
            or projected_connection_ids != model_connection_ids
        ):
            raise RuntimeError("Candidate SLD canvas projection does not match the restored document model.")

        current = engineering_context.current
        if current.project_id != context.project_id or current.document_id != active.document_id:
            raise RuntimeError("Candidate engineering context does not match the restored project/document.")
        state = adapter.state
        if state.project is None or state.project.project_id != context.project_id or state.document is not active:
            raise RuntimeError("Candidate workspace adapter state does not match the restored project/document.")
        if state.view_id != active_view.view_id or state.workspace_id is None:
            raise RuntimeError("Candidate workspace state has no matching active view/workspace.")

    def commit_replacement(_replacement: Application) -> None:
        bundle = candidate_shell.get("bundle")
        if not isinstance(bundle, tuple) or len(bundle) != 6:
            raise RuntimeError("Recovery candidate shell was not completely constructed.")
        candidate_app, candidate_window = bundle[0], bundle[1]
        candidate_window.show()
        candidate_app.processEvents()
        if not candidate_window.isVisible():
            raise RuntimeError("Recovery candidate window did not become visible; retaining the old shell.")
        current_window.hide()

    def dispose_replacement(_replacement: Application) -> None:
        # Startup cleanup owns only candidate resources and never shuts down
        # QApplication, which is shared with the still-active old shell.
        errors = _cleanup_startup_failure(candidate_resources)
        if errors:
            retry_errors = _cleanup_startup_failure(candidate_resources)
            if retry_errors:
                failure = BaseExceptionGroup(
                    "Recovery candidate cleanup remains incomplete; resources retained for retry.",
                    [error for _context, error in retry_errors],
                )
                setattr(failure, "_gridforge_cleanup_resources", candidate_resources)
                raise failure

    composition = ApplicationRecoveryComposition(
        configure_replacement=configure_replacement,
        synchronize_replacement=synchronize_replacement,
        validate_replacement=validate_replacement,
        commit_replacement=commit_replacement,
        dispose_replacement=dispose_replacement,
    )
    replacement = recover_application(
        degraded_application,
        project_path,
        recovery_composition=composition,
    )
    bundle = candidate_shell.get("bundle")
    if not isinstance(bundle, tuple) or len(bundle) != 6:
        raise RuntimeError("Recovery returned without a candidate shell bundle.")

    # Preserve the degraded Application as a read-only diagnostic reference;
    # dispose only its UI resources after the candidate has been revealed.
    setattr(bundle[1], "_recovered_from_application", degraded_application)
    old_sld_controller = current_resources.get("sld_controller")
    old_shell_cleanup_complete = False
    try:
        _shutdown_components(
            ui_lifecycle=current_lifecycle,
            workspace_controller=current_workspace,
            ui_update_boundary=current_boundary,
            plugin_manager=current_plugins,
            engineering_plugin_host=current_resources.get("engineering_plugin_host"),
            motor_dynamics_dashboard=current_resources.get("motor_dynamics_dashboard"),
            application=current_resources.get("application") if isinstance(current_resources.get("application"), Application) else None,
            control_workspace=current_resources.get("control_workspace") if isinstance(current_resources.get("control_workspace"), ControlWorkspace) else None,
            protection_workspace=current_resources.get("protection_workspace") if isinstance(current_resources.get("protection_workspace"), ProtectionWorkspace) else None,
            sld_controller=old_sld_controller if isinstance(old_sld_controller, SLDController) else None,
            cleanup_state=current_resources,
        )
        old_shell_cleanup_complete = True
    except BaseException:
        logging.getLogger(__name__).exception(
            "Recovered shell is active; retrying failed old-shell cleanup operations."
        )
        try:
            _shutdown_components(
                ui_lifecycle=current_lifecycle,
                workspace_controller=current_workspace,
                ui_update_boundary=current_boundary,
                plugin_manager=current_plugins,
                engineering_plugin_host=current_resources.get("engineering_plugin_host"),
                motor_dynamics_dashboard=current_resources.get("motor_dynamics_dashboard"),
                application=current_resources.get("application") if isinstance(current_resources.get("application"), Application) else None,
                control_workspace=current_resources.get("control_workspace") if isinstance(current_resources.get("control_workspace"), ControlWorkspace) else None,
                protection_workspace=current_resources.get("protection_workspace") if isinstance(current_resources.get("protection_workspace"), ProtectionWorkspace) else None,
                sld_controller=old_sld_controller if isinstance(old_sld_controller, SLDController) else None,
                cleanup_state=current_resources,
            )
            old_shell_cleanup_complete = True
        except BaseException:
            logging.getLogger(__name__).exception(
                "Old-shell cleanup remains incomplete; retaining its window and resource owners."
            )

    if old_shell_cleanup_complete:
        current_window.deleteLater()
    else:
        retired = getattr(bundle[1], "_gridforge_retired_shells", [])
        if not isinstance(retired, list):
            retired = []
        retired.append((current_window, current_shell, current_resources))
        setattr(bundle[1], "_gridforge_retired_shells", retired)
    return bundle


def main(
    *,
    dwg_export_configuration: DWGExportConfiguration | None = None,
    dwg_plan_builder_factory: Callable[[Application], Callable[[str, SymbolProfile], DrawingPlan]] | None = None,
) -> int:
    app, window, plugin_manager, workspace_controller, ui_update_boundary, ui_lifecycle = build_application(
        dwg_export_configuration=dwg_export_configuration,
        dwg_plan_builder_factory=dwg_plan_builder_factory,
    )
    resources = getattr(window, "_gridforge_resources", {})
    if not isinstance(resources, dict):
        resources = {}
    # Resolve lifecycle resources from the authoritative composition registry
    # as well as the compatibility attributes on MainWindow. Keep invariant
    # checks inside the shutdown guard so a degraded composition cannot bypass
    # teardown merely because one retained UI attribute is missing.
    engineering_plugin_host = getattr(
        window, "_engineering_plugin_host", resources.get("engineering_plugin_host")
    )
    motor_dynamics_dashboard = getattr(
        window, "_motor_dynamics_dashboard", resources.get("motor_dynamics_dashboard")
    )
    try:
        if not isinstance(engineering_plugin_host, EngineeringPluginHost):
            raise RuntimeError("EngineeringPluginHost was not retained by the composition root.")
        if not isinstance(motor_dynamics_dashboard, MotorTelemetryDashboardWidget):
            raise RuntimeError("Motor Dynamics dashboard was not retained by the composition root.")
        return int(app.exec())
    finally:
        _retry_retired_shell_cleanup(window)
        try:
            _shutdown_components(
                ui_lifecycle=ui_lifecycle,
                workspace_controller=workspace_controller,
                ui_update_boundary=ui_update_boundary,
                plugin_manager=plugin_manager,
                engineering_plugin_host=(
                    engineering_plugin_host
                    if isinstance(engineering_plugin_host, EngineeringPluginHost)
                    else None
                ),
                motor_dynamics_dashboard=(
                    motor_dynamics_dashboard
                    if isinstance(motor_dynamics_dashboard, MotorTelemetryDashboardWidget)
                    else None
                ),
                application=resources.get("application") if isinstance(resources.get("application"), Application) else None,
                control_workspace=resources.get("control_workspace") if isinstance(resources.get("control_workspace"), ControlWorkspace) else None,
                protection_workspace=resources.get("protection_workspace") if isinstance(resources.get("protection_workspace"), ProtectionWorkspace) else None,
                sld_controller=resources.get("sld_controller") if isinstance(resources.get("sld_controller"), SLDController) else None,
                cleanup_state=resources,
            )
        except BaseException:
            logging.getLogger(__name__).exception(
                "Application shell teardown reported failures; retrying retained cleanup operations."
            )
            _shutdown_components(
                ui_lifecycle=ui_lifecycle,
                workspace_controller=workspace_controller,
                ui_update_boundary=ui_update_boundary,
                plugin_manager=plugin_manager,
                engineering_plugin_host=(
                    engineering_plugin_host
                    if isinstance(engineering_plugin_host, EngineeringPluginHost)
                    else None
                ),
                motor_dynamics_dashboard=(
                    motor_dynamics_dashboard
                    if isinstance(motor_dynamics_dashboard, MotorTelemetryDashboardWidget)
                    else None
                ),
                application=resources.get("application") if isinstance(resources.get("application"), Application) else None,
                control_workspace=resources.get("control_workspace") if isinstance(resources.get("control_workspace"), ControlWorkspace) else None,
                protection_workspace=resources.get("protection_workspace") if isinstance(resources.get("protection_workspace"), ProtectionWorkspace) else None,
                sld_controller=resources.get("sld_controller") if isinstance(resources.get("sld_controller"), SLDController) else None,
                cleanup_state=resources,
            )


if __name__ == "__main__": raise SystemExit(main())