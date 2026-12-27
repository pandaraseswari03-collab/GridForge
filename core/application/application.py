# ============================================================
# File: core/application/application.py
# GridForge V2 — Headless Application Facade
# Author: Subhendu Mishra
# ============================================================

"""Stable public Application facade for commands, reads, events, history, project lifecycle, and studies."""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import replace
import json
from threading import Event, RLock
from types import MappingProxyType
from typing import Any, Mapping
from uuid import UUID, uuid4

from core.control.context import ControlExecutionContext
from core.control.decision import ControlActionType, ControlDecision
from core.control.engine import ControlEngine
from core.control.component_capabilities import control_component_capability
from core.model import EndpointReference, Terminal
from core.model.instrument_wiring import SignalEndpointBinding, SignalEndpointKind
from core.model.endpoint_reference import EquipmentType
from core.network import TopologyEndpointReference
from core.network.topology_snapshot import CTFeederSequence, TopologySnapshot
from core.network.phase_domain_conductor_network import PhaseDomainConductorNetwork

from .command import Command
from .configuration_review import ConfigurationReviewRecord
from core.measurement.project_instrumentation import ProjectInstrumentationCollection
from .services.project_instrumentation_service import ProjectInstrumentationService
from .creation import CreationCommitIntent, CreationCommandPreparer, CreationContractRegistry
from .engineering_configuration import EngineeringUpdatePreparer
from .command_manager import CommandManager
from .commands.sld_commands import AddSLDNodeCommand, AddSLDConnectionCommand, RemoveSLDNodeCommand, RemoveSLDConnectionCommand
from .commands.draft_commands import CommitNetworkCommand, UpdateDraftEquipmentCommand
from .commands.selection_commands import EngineeringUpdateBatchCommand
from .draft.network import DraftNetwork
from .draft.collection import DraftNetworkCollection
from .draft.study_snapshot import DraftStudyNetworkBuilder
from .commands.insertion_commands import INSERT_EQUIPMENT_INTO_CONNECTION, ATTACH_VOLTAGE_INSTRUMENT_SHUNT
from .commands.instrumentation_wiring_commands import (
    SET_INSTRUMENTATION_WIRING_INVENTORY, SetControlSignalEndpointBindingCommand,
)
from .commands.control_commands import (
    ADD_CONTROL_COMPONENT, REMOVE_CONTROL_COMPONENT,
    CONNECT_CONTROL_SIGNALS, DISCONNECT_CONTROL_SIGNALS,
    ADD_LADDER_RUNG, REMOVE_LADDER_RUNG, MOVE_LADDER_ELEMENT,
    ADD_LOGIC_DEPENDENCY, REMOVE_LOGIC_DEPENDENCY,
    ADD_CONTROL_ACTION_BINDING, REMOVE_CONTROL_ACTION_BINDING, ADD_CONTROL_INTERLOCK, REMOVE_CONTROL_INTERLOCK,
    ADD_DYNAMIC_CONTROL_ASSOCIATION, REMOVE_DYNAMIC_CONTROL_ASSOCIATION,
    SetControlSignalMapping,
)
from .dynamic_control_cycle import DynamicControlCycleResult, DynamicControlCycleService
from core.control.dynamic.runtime import DynamicControlRuntime, GlobalStateLayout
from .control_cycle import ControlCycleCancelled, ControlCycleResult, ControlCycleService
from .report_document import (
    EngineeringReportDocument,
    build_control_cycle_report as _build_control_cycle_report,
    build_protection_cycle_report as _build_protection_cycle_report,
    build_sld_document_report as _build_sld_document_report,
    build_study_result_report as _build_study_result_report,
)
from .report_package import (
    EngineeringReportPackage,
    build_engineering_report_package as _build_engineering_report_package,
)
from .control_signal_mapping import (
    ControlSignalMapping, ControlSignalResolutionError, ControlSignalDestination,
)
from .control_diagnostic_navigation import (
    ControlDiagnosticNavigationResolution,
    resolve_control_diagnostic_navigation,
)
from .control_dispatch import ControlCommandDispatcher
from .control_execution import ControlExecutionService
from .control_events import (
    ControlComponentCreated, ControlComponentRemoved,
    ControlConnectionCreated, ControlConnectionRemoved,
    ControlProgramChanged, ControlExecutionStarted, ControlExecutionCompleted, ControlExecutionFailed, ControlStateChanged,
)
from .event_bus import ApplicationEventBus
from .events import (
    ElementCreated, ElementRemoved, ElementUpdated, NetworkCommitted,
    NetworkChanged, ProjectClosed, ProjectLoaded, ProjectSaved, ProjectTransitionFailed,
    SLDPresentationChanged, TopologyChanged, ProtectionChanged, DrawingRegisterChanged,
    MeasurementChannelChanged, CTTransientModelChanged, InstrumentationWiringChanged,
    ValidationChanged, DraftChanged, StudyCaseCreated, StudyCaseUpdated,
    SimpleWireConnectionCreated, SimpleWireConnectionRemoved,
    JunctionCreated, JunctionRemoved,
)
from .project import ProjectContext, ProjectSnapshot
from .project_lifecycle import ProjectLifecycleService
from .project_transition import ProjectTransitionDecision, ProjectTransitionRequired
from .recovery import ApplicationRecoveryStatus
from .recovery_artifacts import RecoveryArtifactStore
from .read_models import (DrawingRegisterEntryReadModel, DrawingRegisterReadModel, ConfigurationReviewReadModel, ElementReadModel, MeasurementChannelReadModel, MeasurementChannelBindingCommissioningReadModel, MeasurementChannelConfigurationReadModel, NetworkReadModel, PhaseDomainEndpointCatalog, ProtectionReadModel, RelayReadModel, SimpleWireReadModel, InstrumentationWiringReadModel, SignalEndpointResolutionReadModel, PhysicalRelayConfigurationReadModel, ProtectionSettingValueReadModel, ProtectionFunctionConfigurationReadModel, ProtectionMeasurementBindingReadModel, ProtectionTCCCurveReadModel)
from .read_service import MeasurementChannelReadService, ProtectionReadService, ReadService, StudyReadService
from .study_result_export import StudyResultExportService
from .results import ApplicationResult
from core.persistence.network_serializer import deserialize_network, serialize_network
from core.persistence.study_result_archive import _encode_value, StudyResultArchiveError
from .revision import ProjectRevision
from .revision_service import RevisionService
from .sld_command_handlers import SLDCommandHandlers
from .services.sld_service import SLDService
from .services.electrical_insertion_service import ElectricalInsertionService
from .services.measurement_channel_service import MeasurementChannelService
from .services.instrumentation_wiring_service import InstrumentationWiringService
from .instrumentation_wiring_endpoint_resolver import resolve_signal_endpoint_bindings
from .services.temperature_instrument_service import TemperatureInstrumentService
from .protection_dependency import build_protection_dependency_registry
from .protection_execution import (
    ProtectionExecutionResult,
    ProtectionElementCycleOutcome,
    ProtectionElementCycleStatus,
    ProtectionExecutionService,
    ProtectionTargetUnavailableError,
    PostconditionStatus,
    ProtectionPostconditionVerification,
    StaleProtectionExecutionError,
    StaleProtectionDecisionError,
)
from .protection_execution_audit import ProtectionExecutionAuditStore, ProtectionExecutionAuditRecord
from core.protection.context import ProtectionContext
from core.protection.runtime import ProtectionRuntime
from core.protection.input_contracts import APPLICATION_MEASUREMENT_SNAPSHOT_AUTHORITY, validate_protection_input_contracts, validate_directional_context, validate_sample_representation, input_contract_for, normalize_protection_input_unit
from core.measurement.measurement_channel import MeasurementQuality, MeasurementValidity
from math import isfinite
from time import monotonic
from pathlib import Path
from .services.control_service import ControlApplicationService
from .services.validation_service import ValidationService
from .study import StudyCaseDefinition, StudyExecutionContext, StudyRequest, StudyResult, StudyService
from .protection_study import ProtectionStudyConfiguration, ProtectionStudyHandler
from .validation import ValidationResult
from .solver_provider import MultiPluginSolverOrchestrator, SolverProviderRegistry
from .study_solver_runtime import StudySolverComposition, StudySolverScope
from .simulation_session import SimulationSessionService


class Application:
    """Public headless GridForge Application facade."""

    _NETWORK_ELEMENT_CREATE_DELETE_TYPES = frozenset({
        "bus", "line", "cable", "transformer", "switch", "breaker", "disconnector", "fuse", "load",
        "generator", "synchronous_machine", "motor", "shunt", "capacitor", "reactor", "solar", "battery", "grid",
    })
    _STATE_CHANGE_FIELDS = frozenset({"closed", "in_service", "tripped", "blown", "status"})
    POST_NETWORK_ACTIVATION_READ_ONLY_AUDIT = "READ_ONLY_ACTIVATION_AUDIT"

    # Immutable Application exposure derived from the Core Terminal contract.
    # UI/bootstrap consumers receive values only; no live Core objects cross this boundary.
    TERMINAL_ROLES_BY_TYPE = Terminal.ROLE_CONTRACT_BY_TYPE

    def __init__(self, command_manager: CommandManager, read_service: ReadService | None = None,
                 event_bus: ApplicationEventBus | None = None,
                 protection_read_service: ProtectionReadService | None = None,
                 validation_service: ValidationService | None = None,
                 sld_service: SLDService | None = None,
                 measurement_channel_service: MeasurementChannelService | None = None,
                 control_service: ControlApplicationService | None = None,
                 control_signal_mapping: ControlSignalMapping | None = None,
                 protection_execution_audit_store: ProtectionExecutionAuditStore | None = None,
                 instrumentation_wiring_service: InstrumentationWiringService | None = None,
                 temperature_instrument_service: TemperatureInstrumentService | None = None,
                 project_instrumentation_service: ProjectInstrumentationService | None = None) -> None:
        if not isinstance(command_manager, CommandManager): raise TypeError("Application command_manager must be a CommandManager.")
        if read_service is not None and not isinstance(read_service, ReadService): raise TypeError("Application read_service must implement ReadService.")
        if control_signal_mapping is not None and not isinstance(control_signal_mapping, ControlSignalMapping): raise TypeError("Application control_signal_mapping must be a ControlSignalMapping or None.")
        if control_signal_mapping is not None and not isinstance(read_service, ReadService): raise TypeError("Application read_service is required when control_signal_mapping is configured.")
        if event_bus is not None and not isinstance(event_bus, ApplicationEventBus): raise TypeError("Application event_bus must be an ApplicationEventBus.")
        if protection_read_service is not None and not isinstance(protection_read_service, ProtectionReadService): raise TypeError("Application protection_read_service must be a ProtectionReadService.")
        if validation_service is not None and not isinstance(validation_service, ValidationService): raise TypeError("Application validation_service must be a ValidationService.")
        if sld_service is not None and not isinstance(sld_service, SLDService): raise TypeError("Application sld_service must be an SLDService.")
        if measurement_channel_service is not None and not isinstance(measurement_channel_service, MeasurementChannelService): raise TypeError("Application measurement_channel_service must be a MeasurementChannelService.")
        if instrumentation_wiring_service is not None and not isinstance(instrumentation_wiring_service, InstrumentationWiringService):
            raise TypeError("instrumentation_wiring_service must be an InstrumentationWiringService or None.")
        if temperature_instrument_service is not None and not isinstance(temperature_instrument_service, TemperatureInstrumentService):
            raise TypeError("temperature_instrument_service must be a TemperatureInstrumentService or None.")
        if project_instrumentation_service is not None and not isinstance(
            project_instrumentation_service, ProjectInstrumentationService
        ):
            raise TypeError("project_instrumentation_service must be a ProjectInstrumentationService or None.")
        if protection_execution_audit_store is not None and not isinstance(protection_execution_audit_store, ProtectionExecutionAuditStore):
            raise TypeError("protection_execution_audit_store must be a ProtectionExecutionAuditStore or None.")
        self._protection_execution_audit_store = protection_execution_audit_store
        # Opaque capability retained only by this Application and injected into its active runtimes.
        self._directional_snapshot_issuance_capability = object()
        self._command_manager = command_manager
        self._command_manager.set_history_scope_provider(self._command_history_scope)
        self._read_service = read_service
        self._protection_read_service = protection_read_service
        self._validation_service = validation_service
        self._sld_service = sld_service
        self._control_service = control_service
        self._control_signal_mapping = control_signal_mapping
        self._control_signal_mapping_project_id = (
            control_service.configuration.project_id
            if control_signal_mapping is not None and control_service is not None
            else None
        )
        if control_signal_mapping is not None and control_service is not None:
            self._validate_control_signal_mapping(control_signal_mapping, control_service.configuration)
        self._instrumentation_wiring_service = instrumentation_wiring_service
        self._temperature_instrument_service = temperature_instrument_service
        self._project_instrumentation_service = project_instrumentation_service
        self._project_instrumentation = ProjectInstrumentationCollection("unbound")
        self._measurement_channel_service = measurement_channel_service
        self._measurement_channel_read_service = (
            MeasurementChannelReadService(
                measurement_channel_service,
                commissioning_qualification_provider=self._measurement_channel_commissioning_qualification,
            )
            if measurement_channel_service is not None else None
        )
        self._dynamic_control_signal_mapping: ControlSignalMapping | None = None
        self._dynamic_control_signal_mapping_project_id: str | None = None
        self._dynamic_control_runtime: DynamicControlRuntime | None = None
        self._dynamic_control_cycle: DynamicControlCycleService | None = None
        self._sld_activation_diagnostics: tuple[dict[str, Any], ...] = ()
        self._event_bus = event_bus if event_bus is not None else ApplicationEventBus()
        self._project_lifecycle: ProjectLifecycleService | None = None
        self._measurement_lifecycle_service: ProjectLifecycleService | None = None
        self._lifecycle_callback_owner = object()
        self._lifecycle_callbacks_attached = False
        self._shutdown_lock = RLock()
        self._shutdown_in_progress = False
        self._shutdown_complete = False
        self._workspace_dirty_provider: Callable[[], bool] | None = None
        self._draft_network: Any | None = None
        self._draft_network_collection: DraftNetworkCollection | None = None
        self._execution_lock = RLock()
        # Session-scoped immutable report catalog; source snapshots remain detached.
        self._engineering_report_documents: dict[str, EngineeringReportDocument] = {}
        self._commit_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="gridforge-network-commit")
        self._control_scheduler_executor = ThreadPoolExecutor(
            max_workers=1,
            thread_name_prefix="gridforge-control-cycle",
        )
        self._commit_state_lock = RLock()
        self._commit_in_flight = False
        self._save_in_progress = False
        self._pending_async_commit_command: CommitNetworkCommand | None = None
        # Recovery artifacts live outside the project file and preserve the
        # Application-owned draft separately from authoritative Core state.
        recovery_directory = Path.home() / ".gridforge" / "recovery"
        self._command_manager.configure_recovery(
            snapshot_provider=self._recovery_snapshot,
            recovery_directory=recovery_directory,
        )
        self._recovery_artifact_store = RecoveryArtifactStore(recovery_directory)
        self._creation_contract_registry = CreationContractRegistry()
        # Solver plugins own their physics and numerical methods; Application owns
        # provider discovery, lifecycle, synchronization and exchange routing.
        self._solver_provider_registry = SolverProviderRegistry()
        self._multi_plugin_solver_orchestrator = MultiPluginSolverOrchestrator(
            self._solver_provider_registry
        )
        self._simulation_session_service: SimulationSessionService | None = None
        # A committed project transition may leave plugin solver instances
        # whose close() failed. Retain that disposal obligation and retry it
        # before allowing another project activation.
        self._project_scope_cleanup_pending = False
        # Extension factories are durable across project-runtime replacement.
        # Each factory must bind handlers to the candidate CommandManager rather
        # than retaining handlers that capture the previous project's runtime.
        self._extension_handler_factories: dict[str, Callable[[CommandManager], Mapping[str, Any]]] = {}
        self._extension_handler_command_types: dict[str, tuple[str, ...]] = {}
        # Keep exact handler identities so teardown cannot remove a replacement
        # installed by another owner under a command type we originally owned.
        self._extension_handler_handlers: dict[str, dict[str, Any]] = {}
        # Exact command-handler identities installed by the composition root
        # and by this Application. Shutdown detaches only bindings still owned.
        self._bootstrap_handler_bindings: dict[str, Any] = {}
        self._sld_handler_bindings: dict[str, Any] = {}
        self._revision_service = RevisionService()
        self._configuration_reviews: dict[str, ConfigurationReviewRecord] = {}
        self._study_service = StudyService(self._event_bus)
        self._study_service.set_result_scope_validator(self._study_result_scope_is_current)
        self._study_service.register("protection", ProtectionStudyHandler(self))
        self._study_cases: dict[UUID, StudyCaseDefinition] = {}
        self._study_result_archive: Any | None = None
        self._study_read_service = StudyReadService(
            self._study_service,
            draft_version_provider=self._draft_version_token_for_document,
            study_case_provider=self._study_cases.get,
        )
        self._control_execution = ControlExecutionService(ControlCommandDispatcher(command_manager, command_executor=self.execute))
        self._control_engine: ControlEngine | None = None
        self._control_cycle: ControlCycleService | None = None
        # Simulation time is an Application-owned, project/runtime-scoped clock.
        # It is deliberately ephemeral: project files persist Control logic and
        # configuration, not a live execution session.
        self._control_clock_scope: tuple[str, int, int] | None = None
        self._control_simulation_time = 0.0
        self._control_runtime_generation = 1
        # Scheduling policy and deadlines are Application-owned. The UI may
        # poll this state, but it does not choose cycle deadlines or advance time.
        self._control_scheduler_state = "stopped"
        self._control_scheduler_scope: tuple[str, int, int] | None = None
        self._control_scheduler_step = 0.0
        self._control_scheduler_period = 0.0
        self._control_scheduler_next_due: float | None = None
        self._control_scheduler_remaining = 0.0
        self._control_scheduler_error: str | None = None
        self._control_scheduler_cycle_in_flight = False
        self._control_scheduler_cancel = Event()
        self._control_scheduler_pause_requested = Event()
        self._control_scheduler_future_lock = RLock()
        self._control_scheduler_future: Future[ControlCycleResult | None] | None = None
        self._control_manual_cancel = Event()
        self._control_manual_future: Future[ControlCycleResult] | None = None
        if control_service is not None:
            self._control_engine = ControlEngine(control_service.program.engine, control_service.configuration)
            self._control_cycle = ControlCycleService(
                self._control_engine,
                self._control_execution,
                signal_mapping=self._control_signal_mapping,
                read_service=read_service,
                measurement_read_service=self._measurement_channel_read_service,
            )
        self._command_manager.set_pre_commit_hook(self._coordinate_pre_commit)
        if self._sld_service is not None:
            self._register_sld_handlers(self._sld_service)

    @property
    def solver_provider_registry(self) -> SolverProviderRegistry:
        """Return the Application-owned registry for versioned solver providers."""
        return self._solver_provider_registry

    @property
    def multi_plugin_solver_orchestrator(self) -> MultiPluginSolverOrchestrator:
        """Return the Application-owned multi-plugin solver coordinator."""
        return self._multi_plugin_solver_orchestrator

    @property
    def simulation_session_service(self) -> SimulationSessionService:
        """Return the Application-owned project/revision-scoped solver session."""
        if self._simulation_session_service is None:
            raise RuntimeError("Application simulation session is not configured.")
        return self._simulation_session_service

    @property
    def terminal_roles_by_type(self) -> Mapping[str, tuple[str, ...]]:
        """Return the immutable Core-derived terminal-role contract."""
        return self.TERMINAL_ROLES_BY_TYPE

    @property
    def integrity_state(self) -> str:
        """Expose the command/Core consistency state for a read-only degraded workspace."""
        return self._command_manager.integrity_state

    @property
    def is_read_only_degraded(self) -> bool:
        """Return whether mutations are blocked pending explicit project recovery."""
        return self._command_manager.integrity_state != "CLEAN"

    @property
    def recovery_record(self) -> Mapping[str, Any] | None:
        """Return recovery diagnostics without exposing mutable internal state."""
        return self._command_manager.recovery_record

    @property
    def recovery_artifact_store(self) -> RecoveryArtifactStore:
        """Return the Application-owned store for detached recovery evidence."""
        return self._recovery_artifact_store

    @property
    def recovery_status(self) -> ApplicationRecoveryStatus:
        """Return a read-only summary of command and project-lifecycle recovery state.

        This status never resets either state machine. Recovery must replace this
        Application through fresh composition rather than mutating degraded services.
        """
        lifecycle = self._project_lifecycle
        lifecycle_state = lifecycle.state if lifecycle is not None else "UNCONFIGURED"
        context = lifecycle.context if lifecycle is not None else None
        record = self._command_manager.recovery_record
        command_state = self._command_manager.integrity_state
        recovery_required = command_state != "CLEAN" or lifecycle_state == "ROLLBACK_FAILED"
        return ApplicationRecoveryStatus(
            command_integrity_state=command_state,
            project_lifecycle_state=lifecycle_state,
            project_id=context.project_id if context is not None else None,
            activation_generation=lifecycle.activation_generation if lifecycle is not None else 0,
            recovery_artifact_available=bool(
                record
                and record.get("artifact_path")
                and Path(str(record["artifact_path"])).is_file()
            ),
            recovery_required=recovery_required,
        )

    @property
    def draft_network_collection(self) -> DraftNetworkCollection | None:
        """Return a detached document-scoped draft collection snapshot."""
        with self._execution_lock:
            collection = self._draft_network_collection
            if collection is None:
                return None
            return collection.detached_copy()

    def set_draft_network_collection(self, collection: DraftNetworkCollection | None) -> None:
        """Replace the complete document-scoped draft collection atomically."""
        self._ensure_active()
        if collection is not None and not isinstance(collection, DraftNetworkCollection):
            raise TypeError("collection must be a DraftNetworkCollection or None.")
        with self._execution_lock:
            self._reject_during_async_commit()
            if collection is None:
                self._draft_network_collection = None
                self._draft_network = None
                return
            previous_collection = self._draft_network_collection
            if previous_collection is not None and (
                previous_collection.project_id != collection.project_id
                or previous_collection.activation_generation != collection.activation_generation
            ):
                previous_collection = None
            self._draft_network_collection = collection.detached_copy(
                invalidate_snapshots=True,
                previous=previous_collection,
            )
            self._draft_network = None

    @property
    def draft_network(self) -> DraftNetwork | None:
        """Return a detached snapshot for the Application-active SLD document."""
        with self._execution_lock:
            active = self.presentation
            document_id = getattr(active, "document_id", None) if active is not None else None
            draft = (
                self._draft_network_collection.get(document_id)
                if self._draft_network_collection is not None and document_id
                else self._draft_network
            )
            if draft is None:
                return None
            return DraftNetwork.from_dict(
                draft.to_dict(),
                project_id=draft.project_id,
                activation_generation=draft.activation_generation,
                revision=draft.revision,
                snapshot_id=draft.snapshot_id,
            )

    def _draft_network_for_command(self, document_id: str | None = None) -> DraftNetwork | None:
        """Resolve the mutable draft only for the captured Application-active SLD document."""
        with self._execution_lock:
            active = self.presentation
            active_id = getattr(active, "document_id", None) if active is not None else None
            if not active_id:
                raise RuntimeError("Draft command requires an active SLD document identity.")
            if not isinstance(document_id, str) or not document_id.strip():
                raise ValueError("Draft command requires a captured document_id.")
            if document_id != active_id:
                raise RuntimeError(
                    f"Draft command targets SLD document {document_id!r}, "
                    f"but active document is {active_id!r}."
                )
            if self._draft_network_collection is not None:
                return self._draft_network_collection.get(active_id, create=True)
            return self._draft_network

    def capture_draft_network_snapshot(self, document_id: str) -> DraftNetwork:
        """Capture a detached DraftNetwork copy for one active SLD document."""
        with self._execution_lock:
            draft = self._draft_network_for_command(document_id)
            if draft is None:
                raise RuntimeError("The active SLD document has no Application DraftNetwork.")
            return DraftNetwork.from_dict(
                draft.to_dict(),
                project_id=draft.project_id,
                activation_generation=draft.activation_generation,
                revision=draft.revision,
                snapshot_id=draft.snapshot_id,
            )

    def preflight_connection_candidate(
        self,
        *,
        document_id: str,
        source: Any,
        target: Any,
        expected_snapshot_id: str | None = None,
        expected_revision: int | None = None,
        connection_kind: str = "simple_wire",
        layer_id: str = "default",
    ):
        """Validate a Simple Wire candidate against the active SLD document without mutation.

        The returned document and DraftNetwork token fences a UI preview. The
        final draft command invokes the same validator again inside its command
        transaction; preview acceptance is never mutation authority.
        """
        from .draft.network import DraftConnection, DraftEndpointReference
        from .draft.connection_preflight import (
            ConnectionCandidateFinding,
            ConnectionCandidatePreflightResult,
            validate_connection_candidate,
        )

        with self._execution_lock:
            lifecycle = self.project_lifecycle
            active = self.presentation
            active_id = getattr(active, "document_id", None) if active is not None else None
            if (
                not isinstance(document_id, str)
                or not document_id.strip()
                or active_id != document_id
            ):
                return ConnectionCandidatePreflightResult(
                    False,
                    (ConnectionCandidateFinding(
                        "stale_document",
                        "The connection preview belongs to an inactive or changed SLD document.",
                    ),),
                    str(document_id or ""),
                    str(getattr(lifecycle.context, "project_id", "")),
                    int(lifecycle.activation_generation),
                    "",
                    -1,
                )

            if self._draft_network_collection is not None:
                draft = self._draft_network_collection.get(document_id)
            else:
                draft = self._draft_network
            if draft is None:
                return ConnectionCandidatePreflightResult(
                    False,
                    (ConnectionCandidateFinding(
                        "draft_unavailable",
                        "The active SLD document has no Application DraftNetwork.",
                    ),),
                    document_id,
                    str(getattr(lifecycle.context, "project_id", "")),
                    int(lifecycle.activation_generation),
                    "",
                    -1,
                )

            context = lifecycle.context
            if (
                context is None
                or not lifecycle.has_project
                or draft.project_id != context.project_id
                or draft.activation_generation != lifecycle.activation_generation
            ):
                return ConnectionCandidatePreflightResult(
                    False,
                    (ConnectionCandidateFinding(
                        "stale_project_activation",
                        "The DraftNetwork no longer belongs to the active project activation.",
                    ),),
                    document_id,
                    draft.project_id,
                    draft.activation_generation,
                    draft.snapshot_id,
                    draft.revision,
                )

            if (
                expected_snapshot_id is not None
                and expected_snapshot_id != draft.snapshot_id
            ) or (
                expected_revision is not None
                and expected_revision != draft.revision
            ):
                return ConnectionCandidatePreflightResult(
                    False,
                    (ConnectionCandidateFinding(
                        "stale_draft_snapshot",
                        "The DraftNetwork changed while this connection preview was active. Reselect the target.",
                    ),),
                    document_id,
                    draft.project_id,
                    draft.activation_generation,
                    draft.snapshot_id,
                    draft.revision,
                )

            try:
                source_ref = DraftEndpointReference.from_value(source)
                target_ref = DraftEndpointReference.from_value(target)
                candidate = DraftConnection(
                    connection_id=f"preflight-{uuid4().hex}",
                    source=source_ref,
                    target=target_ref,
                    connection_kind=connection_kind,
                    route={},
                    layer_id=layer_id or "default",
                )
                findings = validate_connection_candidate(
                    draft,
                    candidate,
                    network=lifecycle.network,
                )
            except (TypeError, ValueError, RuntimeError, KeyError) as exc:
                findings = (ConnectionCandidateFinding(
                    "invalid_candidate",
                    str(exc).strip() or "Connection candidate is invalid.",
                ),)

            return ConnectionCandidatePreflightResult(
                not findings,
                tuple(findings),
                document_id,
                draft.project_id,
                draft.activation_generation,
                draft.snapshot_id,
                draft.revision,
            )

    def _draft_version_token_for_document(self, document_id: str) -> tuple[str, int] | None:
        """Return the active SLD document's draft token; inactive documents are not projectable."""
        if not isinstance(document_id, str) or not document_id.strip():
            return None
        document_id = document_id.strip()
        with self._execution_lock:
            active = self.presentation
            active_id = getattr(active, "document_id", None) if active is not None else None
            if active_id != document_id:
                return None
            if self._draft_network_collection is not None:
                draft = self._draft_network_collection.get(document_id)
            else:
                draft = self._draft_network
            return draft.version_token if draft is not None else None

    def _draft_study_request_is_current(self, request: StudyRequest) -> bool:
        """Check project electrical revision and the exact document draft token."""
        if request.draft_snapshot_id is None:
            return True
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if (
                context is None
                or not lifecycle.has_project
                or lifecycle.state != "ACTIVE"
                or context.project_id != request.project_id
                or lifecycle.activation_generation != request.activation_generation
                or not request.source_revision.matches_study_state(self.revision)
            ):
                return False
            return self._draft_version_token_for_document(request.draft_document_id) == (
                request.draft_snapshot_id,
                request.draft_revision,
            )

    def _study_result_scope_is_current(
        self,
        request: StudyRequest,
        execution_context: StudyExecutionContext,
    ) -> bool:
        """Fail closed when a draft-scoped numerical result no longer matches its source."""
        if request.draft_snapshot_id is None:
            return True
        if (
            execution_context.draft_document_id != request.draft_document_id
            or execution_context.draft_snapshot_id != request.draft_snapshot_id
            or execution_context.draft_revision != request.draft_revision
        ):
            return False
        return self._draft_study_request_is_current(request)

    def draft_document_has_pending(self, document_id: str) -> bool:
        """Return whether the specified SLD document has uncommitted draft authoring."""
        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("draft_document_has_pending requires a persistent document_id.")
        with self._execution_lock:
            collection = self._draft_network_collection
            if collection is not None:
                return collection.has_pending(document_id.strip())
            active = self.presentation
            return bool(
                getattr(active, "document_id", None) == document_id
                and self._draft_network is not None
                and (self._draft_network.equipment or self._draft_network.connections)
            )

    def remove_draft_document(self, document_id: str) -> None:
        """Discard only the transient draft owned by an explicitly closed SLD document."""
        self._ensure_active()
        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("remove_draft_document requires a persistent document_id.")
        with self._execution_lock:
            self._reject_during_async_commit()
            if self._draft_network_collection is not None:
                self._draft_network_collection.discard_document(document_id.strip())
            lifecycle = self._project_lifecycle
            context = lifecycle.context if lifecycle is not None else None
            project_id = getattr(context, "project_id", None) or "legacy"
            generation = int(lifecycle.activation_generation) if lifecycle is not None else 0
            self._command_manager.purge_document_history(
                project_id,
                generation,
                document_id.strip(),
            )

    def set_draft_network(self, draft_network: DraftNetwork | None) -> None:
        """Install a detached draft snapshot for the active document or pre-document activation."""
        self._ensure_active()
        if draft_network is not None and not isinstance(draft_network, DraftNetwork):
            raise TypeError("draft_network must be a DraftNetwork or None.")
        with self._execution_lock:
            self._reject_during_async_commit()
            active = self.presentation
            document_id = getattr(active, "document_id", None) if active is not None else None
            if self._draft_network_collection is not None and document_id:
                self._draft_network_collection.set(document_id, draft_network)
                return
            if draft_network is None:
                self._draft_network = None
                return
            current = (
                self._draft_network_collection.get(document_id)
                if self._draft_network_collection is not None and document_id
                else self._draft_network
            )
            revision = draft_network.revision + 1
            if (
                current is not None
                and current.project_id == draft_network.project_id
                and current.activation_generation == draft_network.activation_generation
                and current.snapshot_id == draft_network.snapshot_id
            ):
                revision = max(revision, current.revision + 1)
            self._draft_network = DraftNetwork.from_dict(
                draft_network.to_dict(),
                project_id=draft_network.project_id,
                activation_generation=draft_network.activation_generation,
                revision=revision,
                snapshot_id=draft_network.snapshot_id,
            )

    def _recovery_snapshot(self) -> Mapping[str, Any]:
        """Return project/document-scoped volatile authoring state, never Core state."""
        with self._execution_lock:
            collection = self._draft_network_collection
            draft_network = self._draft_network
            lifecycle = self._project_lifecycle
            context = lifecycle.context if lifecycle is not None else None
            active_document = self.presentation
            return {
                "schema": "gridforge.application-draft-recovery.v1",
                "kind": "application-draft-networks",
                "project_id": context.project_id if context is not None else None,
                "project_path": str(context.path) if context is not None and context.path is not None else None,
                "activation_generation": lifecycle.activation_generation if lifecycle is not None else 0,
                "active_document_id": (
                    getattr(active_document, "document_id", None)
                    if active_document is not None else None
                ),
                "draft_networks": collection.to_dict() if collection is not None else None,
                "draft_network": None if draft_network is None else draft_network.to_dict(),
            }

    @property
    def creation_contract_registry(self) -> CreationContractRegistry:
        """Return the Application-owned registry of trusted creation contracts."""
        return self._creation_contract_registry

    def configure_creation_contracts(self, contracts: Mapping[str, Mapping[str, Any]]) -> None:
        """Inject validated catalogue contracts at the composition boundary."""
        self._creation_contract_registry.configure(contracts)

    @property
    def event_bus(self) -> ApplicationEventBus: return self._event_bus
    @property
    def control_execution(self) -> ControlExecutionService: return self._control_execution

    @property
    def control_engine(self) -> ControlEngine:
        if self._control_engine is None:
            raise RuntimeError("Application Control runtime is not configured.")
        return self._control_engine

    @property
    def control_cycle(self) -> ControlCycleService:
        if self._control_cycle is None:
            raise RuntimeError("Application Control-cycle runtime is not configured.")
        return self._control_cycle

    def build_control_cycle_report(self, cycle_result: ControlCycleResult) -> EngineeringReportDocument:
        """Build a detached report for a cycle from the currently active project generation."""
        if not isinstance(cycle_result, ControlCycleResult):
            raise TypeError("cycle_result must be a ControlCycleResult.")
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("An active project is required to build a Control report.")
            if (
                cycle_result.project_id != context.project_id
                or cycle_result.activation_generation != lifecycle.activation_generation
            ):
                raise RuntimeError("Control cycle belongs to a stale or different project activation.")
            return self.publish_engineering_report_document(
                _build_control_cycle_report(cycle_result)
            )

    def export_control_cycle_report(self, cycle_result: ControlCycleResult) -> str:
        """Return the canonical JSON representation of one active-generation Control report."""
        return self.build_control_cycle_report(cycle_result).to_json()

    def build_sld_report(self, document_id: str | None = None) -> EngineeringReportDocument:
        """Build a project-scoped SLD snapshot with fresh Application validation evidence."""
        if document_id is not None and (
            not isinstance(document_id, str) or not document_id.strip()
        ):
            raise ValueError("document_id must be a non-empty string when supplied.")
        if document_id is not None:
            document_id = document_id.strip()
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("An active project is required to build an SLD report.")
            activation_generation = lifecycle.activation_generation
            source_revision = self.revision
            active_document = self.presentation
            diagnostics: list[str] = []
            network_diagnostics: list[str] = []
            collection_documents: tuple[Any, ...] = ()
            collection_snapshot_available = False

            try:
                presentation_configuration = lifecycle.capture_presentation_configuration()
                collection_provider = presentation_configuration.collection_snapshot_provider
                if callable(collection_provider):
                    collection = collection_provider()
                    collection_documents = tuple(getattr(collection, "documents", ()))
                    if active_document is None:
                        active_document = getattr(collection, "active_document", None)
                    collection_snapshot_available = True
                    if not collection_documents and active_document is not None:
                        diagnostics.append(
                            "Project presentation collection is empty while an active SLD document exists."
                        )
                else:
                    diagnostics.append(
                        "Project presentation collection snapshot provider is unavailable; only the active document can be reported."
                    )
            except Exception as exc:
                diagnostics.append(
                    f"Project presentation collection snapshot failed: {type(exc).__name__}: {exc}"
                )

            documents = collection_documents
            if not documents and active_document is not None:
                documents = (active_document,)

            if document_id is None:
                target_document = active_document
            else:
                target_document = next(
                    (
                        item for item in documents
                        if getattr(item, "document_id", None) == document_id
                    ),
                    active_document
                    if getattr(active_document, "document_id", None) == document_id
                    else None,
                )
            if target_document is None:
                raise KeyError(f"SLD document {document_id!r} is not available in the active project.")
            if getattr(target_document, "project_id", None) != context.project_id:
                raise RuntimeError("SLD document project identity does not match the active project.")
            collection_member = collection_snapshot_available and any(
                item is target_document for item in collection_documents
            )
            if not collection_member:
                diagnostics.append(
                    "Selected SLD document is not confirmed as a member of the project presentation collection snapshot."
                )

            network_elements: dict[str, Any] = {}
            network_available = False
            try:
                network_snapshot = self.read_network()
                network_elements = {
                    item.object_id: item for item in network_snapshot.elements
                }
                network_available = True
            except Exception as exc:
                message = (
                    f"Application Core network read model unavailable: {type(exc).__name__}: {exc}"
                )
                diagnostics.append(message)
                network_diagnostics.append(message)

            validation: ValidationResult | None
            try:
                validation = self.validate_project()
            except Exception as exc:
                validation = None
                diagnostics.append(
                    f"Application project/SLD validation unavailable: {type(exc).__name__}: {exc}"
                )

            if (
                lifecycle.context is not context
                or lifecycle.activation_generation != activation_generation
                or self.revision != source_revision
            ):
                raise RuntimeError("Project or source revision changed while the SLD report snapshot was being captured.")

            return self.publish_engineering_report_document(
                _build_sld_document_report(
                    project_id=context.project_id,
                    activation_generation=activation_generation,
                    source_revision=source_revision,
                    document=target_document,
                    network_elements=network_elements,
                    validation=validation,
                    diagnostics=tuple(diagnostics),
                    network_available=network_available,
                    network_diagnostics=tuple(network_diagnostics),
                    collection_member=collection_member,
                )
            )

    def export_sld_report(self, document_id: str | None = None) -> str:
        """Return canonical JSON for one project-scoped SLD document report."""
        return self.build_sld_report(document_id).to_json()

    def build_study_report(
        self, record_id: UUID, *, source: str = "live"
    ) -> EngineeringReportDocument:
        """Build a report from an existing live or archived Study result without rerunning it."""
        if not isinstance(record_id, UUID):
            raise TypeError("Study report record identity must be a UUID.")
        if not isinstance(source, str) or source.strip().lower() not in {"live", "archive"}:
            raise ValueError("source must be 'live' or 'archive'.")
        normalized_source = source.strip().lower()
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("An active project is required to build a Study report.")
            activation_generation = lifecycle.activation_generation
            if normalized_source == "live":
                record = self._study_read_service.result(
                    record_id,
                    project_id=context.project_id,
                    activation_generation=activation_generation,
                    current_revision=self.revision,
                )
                if record is None:
                    raise KeyError(f"Live Study result {record_id} is unavailable in the active project generation.")
                if (
                    record.project_id != context.project_id
                    or record.activation_generation != activation_generation
                ):
                    raise RuntimeError("Live Study result belongs to a different project activation.")
                payload = json.loads(self.export_study_result(record_id))
            else:
                record = self._study_read_service.archived_result(
                    record_id,
                    project_id=context.project_id,
                )
                if record is None:
                    raise KeyError(f"Archived Study result {record_id} is unavailable in the active project.")
                payload = json.loads(self.export_archived_study_result(record_id))

            if (
                lifecycle.context is not context
                or lifecycle.activation_generation != activation_generation
            ):
                raise RuntimeError("Project activation changed while the Study report snapshot was being captured.")
            return self.publish_engineering_report_document(
                _build_study_result_report(
                    record=record,
                    source=normalized_source,
                    export_payload=payload,
                    execution_record_id=record_id,
                )
            )

    def export_study_report(self, record_id: UUID, *, source: str = "live") -> str:
        """Return canonical JSON for one existing live or archived Study report."""
        return self.build_study_report(record_id, source=source).to_json()

    def build_protection_cycle_report(
        self, execution_result: ProtectionExecutionResult
    ) -> EngineeringReportDocument:
        """Build a detached report and re-read its exact durable audit evidence."""
        if not isinstance(execution_result, ProtectionExecutionResult):
            raise TypeError("execution_result must be a ProtectionExecutionResult.")
        if not isinstance(execution_result.cycle_id, str) or not execution_result.cycle_id.strip():
            raise ValueError("Protection report generation requires a canonical cycle identity.")
        if (
            execution_result.source_revision is None
            or execution_result.evaluation_time is None
            or execution_result.timestamp_domain is None
        ):
            raise ValueError("Protection report generation requires captured revision and evaluation-time provenance.")
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("An active project is required to build a Protection report.")
            if (
                execution_result.project_id != context.project_id
                or execution_result.activation_generation != lifecycle.activation_generation
            ):
                raise RuntimeError("Protection cycle belongs to a stale or different project activation.")

            audit_records: tuple[ProtectionExecutionAuditRecord, ...] = ()
            audit_integrity_status = "not_configured"
            audit_integrity_diagnostics: tuple[str, ...] = ()
            if self._protection_execution_audit_store is None:
                audit_integrity_diagnostics = (
                    "Protection execution audit storage is not configured.",
                )
            else:
                if execution_result.audit_persistence_status != "duplicate":
                    try:
                        audit_records = self.read_protection_execution_audit_cycle(
                            project_id=context.project_id,
                            cycle_id=execution_result.cycle_id,
                        )
                    except Exception as exc:
                        audit_integrity_diagnostics += (
                            f"Exact-cycle audit read failed: {type(exc).__name__}: {exc}",
                        )
                else:
                    audit_integrity_diagnostics += (
                        "Duplicate cycle identity was suppressed; existing records are not attributed to this duplicate attempt.",
                    )
                try:
                    valid, first_invalid_sequence = self.verify_protection_execution_audit_integrity()
                    audit_integrity_status = "verified" if valid else "failed"
                    if not valid:
                        audit_integrity_diagnostics += (
                            f"Audit hash-chain integrity failed at sequence {first_invalid_sequence}.",
                        )
                except Exception as exc:
                    audit_integrity_status = "unavailable"
                    audit_integrity_diagnostics += (
                        f"Audit hash-chain verification unavailable: {type(exc).__name__}: {exc}",
                    )
            return self.publish_engineering_report_document(
                _build_protection_cycle_report(
                    execution_result,
                    audit_records=audit_records,
                    audit_integrity_status=audit_integrity_status,
                    audit_integrity_diagnostics=audit_integrity_diagnostics,
                )
            )

    def export_protection_cycle_report(self, execution_result: ProtectionExecutionResult) -> str:
        """Return canonical JSON for one active-generation Protection report."""
        return self.build_protection_cycle_report(execution_result).to_json()

    def publish_engineering_report_document(
        self, document: EngineeringReportDocument
    ) -> EngineeringReportDocument:
        """Publish one immutable report snapshot into this Application session catalog."""
        if not isinstance(document, EngineeringReportDocument):
            raise TypeError("document must be an EngineeringReportDocument.")
        with self._execution_lock:
            lifecycle = self._project_lifecycle
            context = lifecycle.context if lifecycle is not None else None
            if (
                lifecycle is None
                or context is None
                or not lifecycle.has_project
                or lifecycle.state != "ACTIVE"
            ):
                raise RuntimeError("An active project is required to publish an engineering report.")
            if (
                document.project_id != context.project_id
                or document.activation_generation != lifecycle.activation_generation
            ):
                raise RuntimeError("Engineering report belongs to a stale or different project activation.")
            identity = document.to_json()
            self._engineering_report_documents[identity] = document
            return document

    def snapshot_engineering_report_catalog(self) -> tuple[EngineeringReportDocument, ...]:
        """Capture the complete immutable report catalog for lifecycle compensation."""
        with self._execution_lock:
            return tuple(self._engineering_report_documents.values())

    def restore_project_engineering_reports(
        self, project_id: str, documents: tuple[EngineeringReportDocument, ...] = ()
    ) -> None:
        """Replace one project's persisted report snapshots without rebinding provenance."""
        if not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("project_id must be a non-empty string.")
        if not isinstance(documents, (tuple, list)):
            raise TypeError("documents must be a sequence of EngineeringReportDocument values.")
        if any(not isinstance(item, EngineeringReportDocument) for item in documents):
            raise TypeError("documents contains an invalid EngineeringReportDocument.")
        if any(item.project_id != project_id for item in documents):
            raise ValueError("Every restored report must belong to the requested project.")
        identities = [item.to_json() for item in documents]
        if len(identities) != len(set(identities)):
            raise ValueError("Restored report catalog contains duplicate report identities.")
        with self._execution_lock:
            self._engineering_report_documents = {
                identity: item
                for identity, item in self._engineering_report_documents.items()
                if item.project_id != project_id
            }
            self._engineering_report_documents.update(
                (item.to_json(), item) for item in documents
            )

    def restore_engineering_report_catalog(
        self, documents: tuple[EngineeringReportDocument, ...]
    ) -> None:
        """Restore an exact catalog snapshot after a failed project transition."""
        if not isinstance(documents, (tuple, list)):
            raise TypeError("documents must be a sequence of EngineeringReportDocument values.")
        if any(not isinstance(item, EngineeringReportDocument) for item in documents):
            raise TypeError("documents contains an invalid EngineeringReportDocument.")
        identities = [item.to_json() for item in documents]
        if len(identities) != len(set(identities)):
            raise ValueError("Report catalog snapshot contains duplicate identities.")
        with self._execution_lock:
            self._engineering_report_documents = dict(zip(identities, documents))
    def read_engineering_report_catalog(
        self, *, include_stale: bool = False
    ) -> tuple[EngineeringReportDocument, ...]:
        """Return active-project reports, including historical activation snapshots.

        ``include_stale`` additionally exposes reports retained for other projects
        in this Application session.
        """
        if not isinstance(include_stale, bool):
            raise TypeError("include_stale must be a boolean.")
        with self._execution_lock:
            documents = tuple(self._engineering_report_documents.values())
            if include_stale:
                selected = documents
            else:
                lifecycle = self._project_lifecycle
                context = lifecycle.context if lifecycle is not None else None
                if (
                    lifecycle is None
                    or context is None
                    or not lifecycle.has_project
                    or lifecycle.state != "ACTIVE"
                ):
                    return ()
                selected = tuple(
                    item for item in documents
                    if item.project_id == context.project_id
                )
            return tuple(sorted(
                selected,
                key=lambda item: (
                    item.discipline,
                    item.title,
                    item.source_identity,
                    item.to_json(),
                ),
            ))

    def export_engineering_report_document(
        self, document: EngineeringReportDocument
    ) -> str:
        """Export one catalog report after rechecking its active project generation."""
        self.publish_engineering_report_document(document)
        return document.to_json()

    def build_engineering_report_package(
        self,
        documents: tuple[EngineeringReportDocument, ...] | list[EngineeringReportDocument],
        *,
        title: str = "Engineering Evidence Package",
        allow_partial: bool = False,
    ) -> EngineeringReportPackage:
        """Build a project-scoped package from already captured discipline reports.

        The Application boundary rejects stale or cross-project snapshots before
        the package builder checks discipline coverage and engineering revision
        compatibility. No discipline is recalculated here.
        """
        if not isinstance(documents, (tuple, list)) or len(documents) < 2:
            raise ValueError("A cross-discipline package requires at least two report documents.")
        if any(not isinstance(item, EngineeringReportDocument) for item in documents):
            raise TypeError("documents must contain only EngineeringReportDocument values.")
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("An active project is required to build a report package.")
            generation = lifecycle.activation_generation
            for document in documents:
                if (
                    document.project_id != context.project_id
                    or document.activation_generation != generation
                ):
                    raise RuntimeError(
                        "Report package contains a stale or different project activation."
                    )
            return _build_engineering_report_package(
                tuple(documents),
                title=title,
                allow_partial=allow_partial,
            )

    def export_engineering_report_package(
        self,
        documents: tuple[EngineeringReportDocument, ...] | list[EngineeringReportDocument],
        *,
        title: str = "Engineering Evidence Package",
        allow_partial: bool = False,
    ) -> str:
        """Return canonical JSON for a validated cross-discipline report package."""
        return self.build_engineering_report_package(
            documents,
            title=title,
            allow_partial=allow_partial,
        ).to_json()

    @property
    def control_runtime_generation(self) -> int:
        """Return the lock-free generation fencing stale Control cycle results."""
        return self._control_runtime_generation

    @property
    def control_simulation_time(self) -> float | None:
        """Return the active project's Application-owned Control simulation time."""
        with self._execution_lock:
            lifecycle = self._project_lifecycle
            context = lifecycle.context if lifecycle is not None else None
            if (
                lifecycle is None
                or context is None
                or not lifecycle.has_project
                or lifecycle.state != "ACTIVE"
                or self._control_service is None
            ):
                return None
            configuration = self.control_service.configuration
            scope = (
                context.project_id,
                lifecycle.activation_generation,
                id(configuration),
            )
            if self._control_clock_scope != scope:
                self._control_clock_scope = scope
                self._control_simulation_time = 0.0
            return self._control_simulation_time

    @property
    def control_signal_mapping(self) -> ControlSignalMapping | None:
        """Return only the mapping scoped to the currently active project."""
        lifecycle = self._project_lifecycle
        context = lifecycle.context if lifecycle is not None else None
        if context is None or self._control_signal_mapping_project_id != context.project_id:
            return None
        return self._control_signal_mapping

    def _validate_control_signal_mapping(self, mapping: ControlSignalMapping, configuration: Any) -> None:
        """Validate source and destination contracts against the active project Control graph."""
        if self._control_service is None:
            raise RuntimeError("Control service is required to validate signal mapping destinations.")
        if configuration is not self._control_service.configuration:
            raise ValueError("Signal mapping must be validated against the active Control configuration.")
        records = {record.component_id: record.component for record in configuration.program.engine.records()}
        action_bindings = {binding.control_id: binding for binding in configuration.action_bindings}
        action_ids = set(action_bindings)
        interlock_input_destinations: dict[tuple[str, str], str] = {}
        for binding in mapping.bindings:
            source = binding.source
            destination = binding.destination
            if source.domain not in {"core", "measurement"}:
                raise ValueError(f"Unsupported signal domain {source.domain!r} for {source.element_type}:{source.object_id}:{source.signal}.")
            if source.domain == "core":
                if not isinstance(self._read_service, ReadService):
                    raise RuntimeError("Application ReadService is required for Core-domain Control bindings.")
                source_model = self._read_service.element(source.element_type, source.object_id)
                source_attributes = source_model.attributes
                if source.signal not in source_attributes:
                    raise ValueError(
                        f"Signal mapping references unavailable Core source signal "
                        f"{source.element_type}:{source.object_id}.{source.signal}."
                    )
                source_value = source_attributes[source.signal]
                if source.expected_type is not None:
                    accepted_source_types = (
                        source.expected_type
                        if isinstance(source.expected_type, tuple)
                        else (source.expected_type,)
                    )
                    if not isinstance(source_value, accepted_source_types):
                        raise TypeError(
                            f"Core source {source.element_type}:{source.object_id}.{source.signal} "
                            "does not satisfy its declared expected_type."
                        )
            else:
                if self._measurement_channel_read_service is None:
                    raise ValueError("MeasurementChannelReadService is required for measurement-domain Control bindings.")
                measurement = self._measurement_channel_read_service.channel(source.object_id)
                if source.signal not in {"value", "engineering_value", measurement.signal_type.lower()}:
                    raise ValueError(
                        f"Signal mapping references unavailable MeasurementChannel signal "
                        f"{source.object_id}.{source.signal}."
                    )
                instrument_backed = measurement.source_equipment_type in {
                    "ct", "current_transformer", "current_transformers",
                    "pt", "potential_transformer", "potential_transformers",
                    "cvt", "capacitive_voltage_transformer", "capacitive_voltage_transformers",
                }
                if instrument_backed and measurement.commissioning_status != "QUALIFIED":
                    detail = "; ".join(measurement.commissioning_diagnostics)
                    raise ValueError(
                        f"Control cannot bind instrument-backed MeasurementChannel {source.object_id!r}: "
                        f"commissioning status is {measurement.commissioning_status}."
                        + (f" {detail}" if detail else "")
                    )
                if source.expected_type is not None:
                    accepted_source_types = (
                        source.expected_type
                        if isinstance(source.expected_type, tuple)
                        else (source.expected_type,)
                    )
                    source_value_type = bool if measurement.signal_type.upper() == "DIGITAL" else float
                    if source_value_type not in accepted_source_types:
                        raise TypeError(
                            f"MeasurementChannel source {source.object_id!r} "
                            "does not satisfy its declared expected_type."
                        )
            component = records.get(destination.component_id)
            if component is None:
                raise ValueError(f"Signal mapping destination component {destination.component_id!r} does not exist.")
            if destination.control_id not in action_ids:
                raise ValueError(f"Signal mapping control/action identity {destination.control_id!r} does not exist.")
            action_binding = action_bindings[destination.control_id]
            if action_binding.interlock_id is not None:
                destination_key = (destination.control_id, destination.input_name)
                previous_component = interlock_input_destinations.get(destination_key)
                if previous_component is not None and previous_component != destination.component_id:
                    raise ValueError(
                        f"Interlock input {destination.input_name!r} for action "
                        f"{destination.control_id!r} is mapped from multiple Control components "
                        f"({previous_component!r}, {destination.component_id!r}); the interlock input identity is ambiguous."
                    )
                interlock_input_destinations[destination_key] = destination.component_id
            input_definition = next(
                (item for item in component.input_definition() if item.name == destination.input_name),
                None,
            )
            if input_definition is None:
                raise ValueError(
                    f"Signal mapping destination input {destination.component_id}.{destination.input_name} does not exist."
                )
            expected = source.expected_type
            if expected is not None:
                accepted = expected if isinstance(expected, tuple) else (expected,)
                if input_definition.value_type not in accepted:
                    names = ", ".join(item.__name__ for item in accepted)
                    raise TypeError(
                        f"Signal mapping type constraint for {destination.component_id}.{destination.input_name} "
                        f"({input_definition.value_type.__name__}) is incompatible with {names}."
                    )

    def configure_control_signal_mapping(
        self,
        mapping: ControlSignalMapping | None,
        *,
        project_id: str | None = None,
    ) -> None:
        """Configure or clear project-scoped signal bindings through Application.

        UI edits use SetControlSignalMappingCommand so configuration participates
        in command history and dirty-state revision tracking. This direct setter
        is reserved for composition and transactional project activation/rollback.
        """
        self._ensure_active()
        if mapping is not None and not isinstance(mapping, ControlSignalMapping):
            raise TypeError("mapping must be a ControlSignalMapping or None.")
        if mapping is not None and not isinstance(self._read_service, ReadService):
            raise TypeError("Application read_service is required when control signal mapping is configured.")
        if mapping is not None and self._control_service is not None:
            self._validate_control_signal_mapping(mapping, self._control_service.configuration)
        next_cycle = None
        if self._control_engine is not None:
            next_cycle = ControlCycleService(
                self._control_engine,
                self._control_execution,
                signal_mapping=mapping,
                read_service=self._read_service,
                measurement_read_service=self._measurement_channel_read_service,
            )
        if mapping is not None:
            lifecycle = self._project_lifecycle
            active_context = lifecycle.context if lifecycle is not None else None
            resolved_project_id = (
                project_id
                if project_id is not None
                else (
                    active_context.project_id if active_context is not None
                    else self._control_service.configuration.project_id if self._control_service is not None
                    else None
                )
            )
            if not isinstance(resolved_project_id, str) or not resolved_project_id.strip():
                raise RuntimeError("Control signal mapping requires an identifiable project owner.")
            if (
                self._control_service is not None
                and self._control_service.configuration.project_id != resolved_project_id
            ):
                raise ValueError(
                    "Control signal mapping project_id does not match the active Control configuration."
                )
        else:
            resolved_project_id = None
        self._control_signal_mapping = mapping
        self._control_signal_mapping_project_id = resolved_project_id
        if next_cycle is not None:
            self._control_cycle = next_cycle

    def _restore_control_signal_mapping_snapshot(
        self,
        mapping: ControlSignalMapping | None,
        project_id: str | None,
    ) -> None:
        """Restore trusted project mapping provenance during lifecycle compensation.

        This deliberately does not rebuild ControlCycleService or validate against
        the current ReadService: the network activation rollback owns restoration
        of those runtime dependencies immediately after project-state compensation.
        """
        if mapping is not None and not isinstance(mapping, ControlSignalMapping):
            raise TypeError("mapping must be a ControlSignalMapping or None.")
        if mapping is None:
            if project_id is not None:
                raise ValueError("A cleared Control signal mapping cannot retain a project owner.")
        elif not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("A restored Control signal mapping requires its captured project owner.")
        self._control_signal_mapping = mapping
        self._control_signal_mapping_project_id = project_id

    def configure_dynamic_control_runtime(
        self,
        runtime: DynamicControlRuntime | None,
        mapping: ControlSignalMapping | None = None,
    ) -> None:
        """Bind plugin adapters and measurement mappings to active project associations."""
        self._ensure_active()
        if runtime is None:
            self._dynamic_control_runtime = None
            self._dynamic_control_signal_mapping = None
            self._dynamic_control_signal_mapping_project_id = None
            self._dynamic_control_cycle = None
            return
        if not isinstance(runtime, DynamicControlRuntime):
            raise TypeError("runtime must be a DynamicControlRuntime or None.")
        if not isinstance(mapping, ControlSignalMapping):
            raise TypeError("A ControlSignalMapping is required with DynamicControlRuntime.")
        if not isinstance(self._read_service, ReadService):
            raise RuntimeError("Application ReadService is required for dynamic Control input resolution.")
        if self._control_service is None:
            raise RuntimeError("Application Control service is required for dynamic Control associations.")
        associations = self._control_service.dynamic_control_associations
        adapters = runtime.adapters
        for binding in mapping.bindings:
            source, destination = binding.source, binding.destination
            if source.domain not in {"core", "measurement"}:
                raise ValueError(f"Unsupported dynamic Control source domain {source.domain!r}.")
            association = next(
                (item for item in associations if item.association_id == destination.control_id),
                None,
            )
            if association is None or association.controller_id != destination.component_id:
                raise ValueError(
                    f"Dynamic Control destination {destination.control_id!r}/"
                    f"{destination.component_id!r} does not identify an active controller association."
                )
            adapter = adapters.get(association.controller_id)
            if adapter is None:
                raise KeyError(f"No DynamicControlAdapter is registered for controller {association.controller_id!r}.")
            if adapter.component_type.casefold() != association.controller_type.casefold():
                raise TypeError(
                    f"Dynamic controller adapter type {adapter.component_type!r} does not match "
                    f"persisted association type {association.controller_type!r}."
                )
            if adapter.plugin_id != association.plugin_id:
                raise TypeError(
                    f"Dynamic controller adapter plugin {adapter.plugin_id!r} does not match "
                    f"persisted association plugin {association.plugin_id!r}."
                )
            if association.plugin_version is not None and adapter.plugin_version != association.plugin_version:
                raise TypeError(
                    f"Dynamic controller adapter version {adapter.plugin_version!r} does not match "
                    f"persisted association version {association.plugin_version!r}."
                )
            input_definition = next(
                (item for item in adapter.input_definition() if item.name == destination.input_name),
                None,
            )
            if input_definition is None:
                raise ValueError(
                    f"Dynamic controller input {destination.component_id}.{destination.input_name} does not exist."
                )
            expected = source.expected_type
            if expected is None:
                raise TypeError(
                    f"Dynamic controller source {source.object_id}.{source.signal} must declare expected_type."
                )
            accepted = expected if isinstance(expected, tuple) else (expected,)
            if input_definition.value_type not in accepted:
                raise TypeError(
                    f"Dynamic controller input {destination.component_id}.{destination.input_name} "
                    "is incompatible with its source expected_type."
                )
            if source.domain == "measurement":
                if self._measurement_channel_read_service is None:
                    raise RuntimeError("MeasurementChannelReadService is required for dynamic measurement bindings.")
                self._measurement_channel_read_service.channel(source.object_id)
        cycle = DynamicControlCycleService(
            runtime,
            mapping,
            read_service=self._read_service,
            measurement_read_service=self._measurement_channel_read_service,
        )
        self._dynamic_control_runtime = runtime
        self._dynamic_control_signal_mapping = mapping
        self._dynamic_control_signal_mapping_project_id = self._control_service.configuration.project_id
        self._dynamic_control_cycle = cycle

    def execute_dynamic_control_cycle(
        self,
        global_state: Any,
        layout: GlobalStateLayout,
        *,
        simulation_time: float,
        timestamp_domain: str | None = None,
    ) -> DynamicControlCycleResult:
        """Resolve fresh external inputs and evaluate active dynamic controllers."""
        self._ensure_active()
        lifecycle = self.project_lifecycle
        active_context = lifecycle.context
        if active_context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Dynamic Control cycle execution requires an active project.")
        if self._dynamic_control_cycle is None or self._dynamic_control_runtime is None:
            raise RuntimeError("Dynamic Control runtime and signal mapping are not configured.")
        configuration = self.control_service.configuration
        if configuration.project_id != active_context.project_id:
            raise RuntimeError("Dynamic Control associations do not belong to the active project.")
        if self._dynamic_control_signal_mapping_project_id != active_context.project_id:
            raise RuntimeError("Dynamic Control signal mapping belongs to a different project; reconfigure it for the active project.")
        self.configure_dynamic_control_runtime(self._dynamic_control_runtime, self._dynamic_control_signal_mapping)
        associations = configuration.dynamic_control_associations
        expected_layout = self._dynamic_control_runtime.layout(layout.machine_slices, associations)
        if expected_layout != layout:
            raise ValueError("Dynamic Control state layout is stale or does not match active associations.")
        return self._dynamic_control_cycle.derivatives(
            global_state, layout, associations,
            simulation_time=simulation_time, timestamp_domain=timestamp_domain,
        )

    def initialize_dynamic_control_state(
        self, *, simulation_time: float, timestamp_domain: str | None = None,
    ) -> Mapping[str, tuple[float, ...]]:
        """Initialize active dynamic controllers from freshness-validated inputs."""
        self._ensure_active()
        lifecycle = self.project_lifecycle
        active_context = lifecycle.context
        if active_context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Dynamic Control initialization requires an active project.")
        if self._dynamic_control_cycle is None or self._dynamic_control_runtime is None:
            raise RuntimeError("Dynamic Control runtime and signal mapping are not configured.")
        configuration = self.control_service.configuration
        if configuration.project_id != active_context.project_id:
            raise RuntimeError("Dynamic Control associations do not belong to the active project.")
        self.configure_dynamic_control_runtime(self._dynamic_control_runtime, self._dynamic_control_signal_mapping)
        return self._dynamic_control_cycle.initial_controller_state(
            configuration.dynamic_control_associations,
            simulation_time=simulation_time, timestamp_domain=timestamp_domain,
        )

    @property
    def control_service(self) -> ControlApplicationService:
        if self._control_service is None: raise RuntimeError("Application Control service is not configured.")
        return self._control_service
    @property
    def study_service(self) -> StudyService: return self._study_service

    @property
    def study_result_archive(self) -> Any | None:
        """Return the configured durable Study Result archive, when enabled."""
        return self._study_result_archive

    def configure_study_result_archive(self, archive: Any | None) -> None:
        """Attach the Persistence-owned archive to the Application study boundary."""
        self._ensure_active()
        if archive is None:
            self._study_service.set_result_persister(None)
            self._study_result_archive = None
            self._study_read_service.configure_archive(None)
            return
        persister = getattr(archive, "save", None)
        if not callable(persister) or not callable(getattr(archive, "load_all", None)):
            raise TypeError("archive must expose callable save() and load_all() operations.")
        if not callable(getattr(archive, "load_record", None)):
            raise TypeError("archive must expose load_record() for exact execution retrieval.")
        self._study_service.set_result_persister(persister)
        self._study_read_service.configure_archive(archive)
        self._study_result_archive = archive

    @property
    def study_cases(self) -> tuple[StudyCaseDefinition, ...]:
        """Return runnable Study Cases scoped to the active project generation."""
        lifecycle = self._project_lifecycle
        if lifecycle is None:
            return ()
        context = lifecycle.context
        if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
            return ()
        generation = lifecycle.activation_generation
        return tuple(
            case for case in self._study_cases.values()
            if case.project_id == context.project_id
            and case.activation_generation == generation
        )

    def create_study_case(
        self,
        *,
        study_type: str,
        configuration: Mapping[str, Any],
        display_name: str = "",
    ) -> StudyCaseDefinition:
        """Register a validated Study Case without executing its solver."""
        self._ensure_active()
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Cannot create a Study Case without a valid active project.")
            if study_type == "protection":
                typed_configuration = configuration.get("configuration") if isinstance(configuration, Mapping) else None
                if not isinstance(typed_configuration, ProtectionStudyConfiguration):
                    raise TypeError("Protection Study Cases require a typed ProtectionStudyConfiguration.")
                snapshot = typed_configuration.protection_configuration
                if not isinstance(snapshot, Mapping) or str(snapshot.get("project_id", "")).strip() != str(context.project_id):
                    raise RuntimeError("Protection Study configuration snapshot does not belong to the active project.")
            request = StudyRequest(
                study_id=uuid4(),
                project_id=context.project_id,
                activation_generation=lifecycle.activation_generation,
                source_revision=self.revision,
                study_type=study_type,
                configuration=configuration,
            )
            registered_types = self._study_service.registered_study_types
            if request.study_type not in registered_types:
                raise ValueError(
                    f"No study handler is registered for {request.study_type!r}; "
                    f"available study types: {', '.join(registered_types)}."
                )
            case = StudyCaseDefinition(
                study_id=request.study_id,
                project_id=request.project_id,
                activation_generation=request.activation_generation,
                source_revision=request.source_revision,
                study_type=request.study_type,
                configuration=request.configuration,
                display_name=display_name,
                case_revision=1,
            )
            self._study_cases[case.study_id] = case
            self._event_bus.publish(StudyCaseCreated(metadata={
                "study_id": str(case.study_id),
                "study_type": case.study_type,
                "display_name": case.display_name,
                "project_id": case.project_id,
                "activation_generation": case.activation_generation,
                "case_revision": case.case_revision,
                "case_fingerprint": case.case_fingerprint,
            }))
            return case
    
    def update_study_case(
        self,
        study_id: UUID,
        *,
        study_type: str,
        configuration: Mapping[str, Any],
        display_name: str = "",
    ) -> StudyCaseDefinition:
        """Replace an existing Study Case definition within its active project scope.

        Editing is an explicit re-authoring operation: the Study Case identity is
        preserved, while its source revision is advanced to the current project
        revision so the edited definition is evaluated against the state it was
        authored for. Historical executions remain immutable and independently
        addressable through the Study result/archive services.
        """
        self._ensure_active()
        if not isinstance(study_id, UUID):
            try:
                study_id = UUID(str(study_id))
            except (TypeError, ValueError) as exc:
                raise ValueError("study_id must be a valid UUID.") from exc
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Cannot update a Study Case without a valid active project.")
            existing = self._study_cases.get(study_id)
            if existing is None:
                raise KeyError(f"Study Case {study_id} is not registered.")
            if str(study_type).strip() != existing.study_type:
                raise ValueError("A Study Case cannot change study type while retaining its identity.")
            if (
                existing.project_id != context.project_id
                or existing.activation_generation != lifecycle.activation_generation
            ):
                raise ValueError("Study Case project scope does not match the active project generation.")
            if study_type == "protection":
                typed_configuration = configuration.get("configuration") if isinstance(configuration, Mapping) else None
                if not isinstance(typed_configuration, ProtectionStudyConfiguration):
                    raise TypeError("Protection Study Cases require a typed ProtectionStudyConfiguration.")
                snapshot = typed_configuration.protection_configuration
                if not isinstance(snapshot, Mapping) or str(snapshot.get("project_id", "")).strip() != str(context.project_id):
                    raise RuntimeError("Protection Study configuration snapshot does not belong to the active project.")
            request = StudyRequest(
                study_id=existing.study_id,
                project_id=context.project_id,
                activation_generation=lifecycle.activation_generation,
                source_revision=self.revision,
                study_type=study_type,
                configuration=configuration,
            )
            if request.study_type not in self._study_service.registered_study_types:
                raise ValueError(
                    f"No study handler is registered for {request.study_type!r}; "
                    f"available study types: {', '.join(self._study_service.registered_study_types)}."
                )
            updated = StudyCaseDefinition(
                study_id=existing.study_id,
                project_id=request.project_id,
                activation_generation=request.activation_generation,
                source_revision=request.source_revision,
                study_type=request.study_type,
                configuration=request.configuration,
                display_name=display_name,
                case_revision=existing.case_revision + 1,
            )
            self._study_cases[study_id] = updated
            self._event_bus.publish(StudyCaseUpdated(metadata={
                "study_id": str(updated.study_id),
                "study_type": updated.study_type,
                "display_name": updated.display_name,
                "project_id": updated.project_id,
                "activation_generation": updated.activation_generation,
                "case_revision": updated.case_revision,
                "case_fingerprint": updated.case_fingerprint,
                "source_revision": updated.source_revision.to_dict()
                if callable(getattr(updated.source_revision, "to_dict", None))
                else str(updated.source_revision),
            }))
            return updated

    def study_case(self, study_id: UUID) -> StudyCaseDefinition:
        """Resolve one structured Study Case without exposing Core state to UI."""
        if not isinstance(study_id, UUID):
            try:
                study_id = UUID(str(study_id))
            except (TypeError, ValueError) as exc:
                raise ValueError("study_id must be a valid UUID.") from exc
        try:
            return self._study_cases[study_id]
        except KeyError as exc:
            raise KeyError(f"Study Case {study_id} is not registered.") from exc

    def _remember_study_case(self, request: StudyRequest) -> None:
        """Capture a validated request as the Application-owned runnable Study Case."""
        try:
            case = StudyCaseDefinition.from_request(request)
            existing = self._study_cases.get(case.study_id)
            if (
                existing is not None
                and existing.project_id == case.project_id
                and existing.activation_generation == case.activation_generation
            ):
                # Preserve the revision at which an unchanged Study Case was
                # configured. Presentation/persistence edits do not change its
                # numerical input identity and must not rewrite provenance.
                if (
                    existing.study_type == case.study_type
                    and existing.configuration == case.configuration
                    and existing.source_revision.matches_study_state(request.source_revision)
                ):
                    case = replace(
                        case,
                        source_revision=existing.source_revision,
                        display_name=existing.display_name,
                    )
                else:
                    case = replace(case, display_name=existing.display_name)
        except (TypeError, ValueError):
            # Existing non-UI callers retain the StudyService contract; only
            # requests that satisfy the structured Study Case contract become
            # re-runnable presentation cases.
            return
        self._study_cases[case.study_id] = case

    def execute_study_case(self, study_id: UUID) -> StudyResult:
        """Rebuild an immutable StudyRequest from an Application-owned Study Case."""
        self._ensure_active()
        case = self.study_case(study_id)
        lifecycle = self.project_lifecycle
        context = lifecycle.context
        if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Cannot run a Study Case without a valid active project activation.")
        if case.project_id != context.project_id or case.activation_generation != lifecycle.activation_generation:
            raise ValueError("Study Case project scope does not match the active project generation.")
        # Do not silently bless a configuration after electrical inputs change.
        if not case.source_revision.matches_study_state(self.revision):
            raise ValueError(
                "Study Case configuration is stale for the active electrical model/topology. "
                "Reconfigure or recreate the Study Case before execution."
            )
        request = StudyRequest(
            study_id=case.study_id,
            project_id=context.project_id,
            activation_generation=lifecycle.activation_generation,
            source_revision=self.revision,
            study_type=case.study_type,
            configuration=case.configuration,
            case_revision=case.case_revision,
            case_fingerprint=case.case_fingerprint,
        )
        return self.execute_study(request)
    def submit_study_case(self, study_id: UUID):
        """Prepare a Study Case synchronously and queue numerical work asynchronously."""
        self._ensure_active()
        case = self.study_case(study_id)
        lifecycle = self.project_lifecycle
        context = lifecycle.context
        if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Cannot run a Study Case without a valid active project activation.")
        if case.project_id != context.project_id or case.activation_generation != lifecycle.activation_generation:
            raise ValueError("Study Case project scope does not match the active project generation.")
        if not case.source_revision.matches_study_state(self.revision):
            raise ValueError(
                "Study Case configuration is stale for the active electrical model/topology. "
                "Reconfigure or recreate the Study Case before execution."
            )
        request = StudyRequest(
            study_id=case.study_id,
            project_id=context.project_id,
            activation_generation=lifecycle.activation_generation,
            source_revision=self.revision,
            study_type=case.study_type,
            configuration=case.configuration,
            case_revision=case.case_revision,
            case_fingerprint=case.case_fingerprint,
        )
        return self.submit_study(request)

    def submit_draft_study_case(self, study_id: UUID):
        """Queue Power Flow/Short-Circuit against one atomic active-document draft capture."""
        self._ensure_active()
        case = self.study_case(study_id)
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Cannot run a draft study without a valid active project activation.")
            if case.project_id != context.project_id or case.activation_generation != lifecycle.activation_generation:
                raise ValueError("Study Case project scope does not match the active project generation.")
            if case.study_type not in {"power_flow", "short_circuit"}:
                raise ValueError("Draft studies support Power Flow and Short-Circuit only.")
            if not case.source_revision.matches_study_state(self.revision):
                raise ValueError(
                    "Study Case configuration is stale for the active electrical model/topology. "
                    "Reconfigure or recreate the Study Case before execution."
                )
            presentation = self.presentation
            document_id = getattr(presentation, "document_id", None) if presentation is not None else None
            if not isinstance(document_id, str) or not document_id.strip():
                raise RuntimeError("Draft study requires an active SLD document identity.")
            live_draft = self._draft_network_for_command(document_id)
            if live_draft is None:
                raise RuntimeError("The active SLD document has no Application DraftNetwork.")
            if not live_draft.equipment and not live_draft.connections:
                raise ValueError("The active SLD document has no pending draft equipment or connections.")
            draft = DraftNetwork.from_dict(
                live_draft.to_dict(),
                project_id=live_draft.project_id,
                activation_generation=live_draft.activation_generation,
                revision=live_draft.revision,
                snapshot_id=live_draft.snapshot_id,
            )
            request = StudyRequest(
                study_id=case.study_id,
                project_id=context.project_id,
                activation_generation=lifecycle.activation_generation,
                source_revision=self.revision,
                study_type=case.study_type,
                configuration=case.configuration,
                draft_document_id=document_id,
                draft_snapshot_id=draft.snapshot_id,
                draft_revision=draft.revision,
                case_revision=case.case_revision,
                case_fingerprint=case.case_fingerprint,
            )
        return self.submit_study(request)

    @property
    def project_lifecycle(self) -> ProjectLifecycleService:
        if self._project_lifecycle is None: raise RuntimeError("Application project lifecycle is not configured.")
        return self._project_lifecycle
    def configure_workspace_dirty_provider(self, provider: Callable[[], bool]) -> None:
        """Register the workspace's existing dirty projection for transition protection."""
        if not callable(provider):
            raise TypeError("provider must be callable.")
        self._workspace_dirty_provider = provider

    def _has_persistent_workspace_changes(self) -> bool:
        provider = self._workspace_dirty_provider
        return bool(provider is not None and provider())

    @property
    def configuration_reviews(self) -> tuple[ConfigurationReviewRecord, ...]:
        """Return the active project's immutable configuration-review register."""
        with self._execution_lock:
            return tuple(
                self._configuration_reviews[key]
                for key in sorted(self._configuration_reviews)
            )

    @property
    def revision(self) -> ProjectRevision: return self._revision_service.revision
    @property
    def is_dirty(self) -> bool:
        lifecycle = self._project_lifecycle
        return bool(
            self._revision_service.is_dirty
            or (lifecycle is not None and lifecycle.protection_configuration_dirty)
        )
    @property
    def revision_service(self) -> RevisionService: return self._revision_service
    @property
    def validation_service(self) -> ValidationService:
        if self._validation_service is None: raise RuntimeError("Application validation service is not configured.")
        return self._validation_service
    @property
    def sld_service(self) -> SLDService:
        if self._sld_service is None: raise RuntimeError("Application SLD service is not configured.")
        return self._sld_service
    def activate_presentation(self, presentation: Any) -> Any:
        """Make an already-open project presentation the Application-active presentation."""
        if presentation is None:
            raise TypeError("presentation must not be None.")
        lifecycle = self.project_lifecycle
        previous_collection = self.draft_network_collection
        previous_legacy_draft = self._draft_network
        previous = lifecycle.activate_presentation(presentation)
        try:
            document_id = getattr(presentation, "document_id", None)
            context = lifecycle.context
            if not isinstance(document_id, str) or not document_id.strip():
                raise ValueError("Active SLD presentation requires a persistent document_id.")
            if context is not None:
                if self._draft_network_collection is None:
                    collection = DraftNetworkCollection(
                        context.project_id,
                        lifecycle.activation_generation,
                    )
                    legacy = self._draft_network
                    if legacy is not None:
                        if legacy.project_id != context.project_id:
                            raise ValueError("Legacy DraftNetwork belongs to a different project.")
                        collection.set(document_id, DraftNetwork.from_dict(
                            legacy.to_dict(),
                            project_id=context.project_id,
                            activation_generation=lifecycle.activation_generation,
                        ))
                    self._draft_network_collection = collection
                    self._draft_network = None
                elif (
                    self._draft_network_collection.project_id != context.project_id
                    or self._draft_network_collection.activation_generation != lifecycle.activation_generation
                ):
                    raise ValueError("DraftNetworkCollection scope does not match the active project lifecycle.")
                self._draft_network_collection.get(document_id, create=True)
            if self._sld_service is not None:
                self._sld_service.bind_document(presentation)
        except BaseException:
            self._draft_network_collection = previous_collection
            self._draft_network = previous_legacy_draft
            lifecycle.activate_presentation(previous)
            if previous is not None and self._sld_service is not None:
                try:
                    self._sld_service.bind_document(previous)
                except BaseException:
                    pass
            raise
        return presentation

    @property
    def presentation(self) -> Any: return self.project_lifecycle.presentation
    @property
    def measurement_channel_service(self) -> MeasurementChannelService:
        if self._measurement_channel_service is None: raise RuntimeError("Application measurement channel service is not configured.")
        return self._measurement_channel_service

    @property
    def project_instrumentation(self) -> ProjectInstrumentationCollection:
        """Current immutable project-scoped physical measurement source inventory."""
        if self._project_instrumentation_service is not None:
            return self._project_instrumentation_service.collection
        return self._project_instrumentation

    @property
    def project_instrumentation_service(self) -> ProjectInstrumentationService:
        if self._project_instrumentation_service is None:
            raise RuntimeError("Application project instrumentation service is not configured.")
        return self._project_instrumentation_service

    def evaluate_protection_cycle(
        self,
        evaluation_time: float,
        *,
        evaluation_time_domain: str,
        evaluation_metadata: Mapping[str, Any] | None = None,
        evaluation_timestep: float | None = None,
        event_id: str | None = None,
        event_type: str | None = None,
        supervision: Mapping[str, Any] | None = None,
        network_state: TopologySnapshot | None = None,
    ) -> ProtectionExecutionResult:
        """Execute one Protection cycle and durably correlate its evidence.

        Audit persistence is best-effort for operational continuity: a storage
        outage is returned as an explicit diagnostic and never suppresses a
        Protection trip. A cycle is claimed before evaluation/dispatch whenever
        a valid evaluation timestamp and active project are available.
        """
        self._ensure_active()
        with self._execution_lock:
            trusted_clock_domain = self.measurement_channel_service.clock_domain
            if not isinstance(trusted_clock_domain, str) or not trusted_clock_domain.strip():
                raise RuntimeError(
                    "Live Protection evaluation requires a configured trusted MeasurementChannel clock domain."
                )
            if (
                not isinstance(evaluation_time_domain, str)
                or not evaluation_time_domain.strip()
                or evaluation_time_domain != evaluation_time_domain.strip()
            ):
                raise ValueError("evaluation_time_domain must be a canonical non-empty string.")
            if evaluation_time_domain != trusted_clock_domain:
                raise ValueError(
                    "Protection evaluation_time_domain does not match the trusted MeasurementChannel clock domain."
                )
            cycle_id = (
                event_id.strip()
                if isinstance(event_id, str) and event_id.strip()
                else str(uuid4())
            )
            lifecycle = self.project_lifecycle
            project = lifecycle.context
            generation = lifecycle.activation_generation
            cycle_source_revision = self.revision if project is not None else None
            audit_time: float | None = None
            try:
                candidate_time = float(evaluation_time)
                if not isinstance(evaluation_time, bool) and isfinite(candidate_time) and candidate_time >= 0.0:
                    audit_time = candidate_time
            except (TypeError, ValueError, OverflowError):
                audit_time = None

            configuration_service = getattr(self, "protection_configuration_service", None)
            configuration = getattr(configuration_service, "configuration", None)
            configuration_snapshot = None
            if configuration is not None:
                try:
                    configuration_snapshot = configuration.create_snapshot(generation)
                except Exception:
                    configuration_snapshot = None
            audit_errors: list[str] = []
            measurement_sample_provenance = []
            try:
                configured_channel_ids = set()
                if configuration is not None:
                    for element in configuration.elements:
                        if element.enabled:
                            configured_channel_ids.update(element.input_channel_ids.values())
                active_channels = (
                    self._measurement_channel_service.channels
                    if self._measurement_channel_service is not None else {}
                )
                for channel_id in sorted(configured_channel_ids):
                    channel = active_channels.get(channel_id)
                    if channel is None:
                        measurement_sample_provenance.append({
                            "channel_id": channel_id, "sample_state": "unavailable"
                        })
                        continue
                    source_terminal = getattr(channel, "source_terminal", None)
                    measurement_sample_provenance.append({
                        "channel_id": channel_id,
                        "producer_id": getattr(channel, "producer_id", None),
                        "source_equipment_id": getattr(getattr(channel, "source", None), "id", None),
                        "source_terminal": (
                            {
                                "equipment_id": getattr(source_terminal, "equipment_id", None),
                                "terminal_role": getattr(source_terminal, "terminal_role", None),
                                "equipment_type": getattr(
                                    getattr(source_terminal, "equipment_type", None),
                                    "value",
                                    getattr(source_terminal, "equipment_type", None),
                                ),
                            } if source_terminal is not None else None
                        ),
                        "signal_type": getattr(getattr(channel, "signal_type", None), "value", getattr(channel, "signal_type", None)),
                        "phase": getattr(getattr(channel, "phase", None), "value", getattr(channel, "phase", None)),
                        "unit": getattr(channel, "unit", None),
                        "raw_value": getattr(channel, "raw_value", None),
                        "timestamp": getattr(channel, "timestamp", None),
                        "timestamp_domain": getattr(channel, "timestamp_domain", None),
                        "sample_sequence": getattr(channel, "sample_sequence", None),
                        "quality": getattr(getattr(channel, "quality", None), "value", getattr(channel, "quality", None)),
                        "available": getattr(channel, "available", None),
                    })
            except Exception as exc:
                audit_errors.append(
                    f"Protection measurement provenance capture failed: {type(exc).__name__}: {exc}"
                )
            try:
                configuration_payload = (
                    configuration_snapshot.to_dict() if configuration_snapshot is not None else None
                )
            except Exception as exc:
                configuration_payload = None
                audit_errors.append(
                    f"Protection configuration snapshot audit capture failed: {type(exc).__name__}: {exc}"
                )
            audit_metadata = {
                "project_id": None if project is None else str(project.project_id),
                "activation_generation": generation,
                "evaluation_time": audit_time,
                "evaluation_time_domain": evaluation_time_domain,
                "event_id": event_id,
                "event_type": event_type,
                "configuration_revision": getattr(configuration_snapshot, "revision", None),
                "configuration_content_identity": getattr(configuration_snapshot, "content_identity", None),
                "configuration_snapshot": configuration_payload,
                "measurement_sample_provenance": tuple(measurement_sample_provenance),
            }
            dependency_fingerprints: dict[str, str] = {}
            dependency_snapshot_status = "unavailable"
            if project is not None and configuration is not None:
                try:
                    dependency_registry = self.read_protection_dependency_registry()
                    dependency_fingerprints = {
                        element_id: descriptor.fingerprint
                        for element_id, descriptor in dependency_registry.descriptors.items()
                    }
                    dependency_snapshot_status = ("complete" if dependency_registry.complete else "incomplete")
                except Exception as exc:
                    audit_errors.append(f"Protection dependency provenance capture failed: {type(exc).__name__}: {exc}")
            audit_metadata = {
                "project_id": None if project is None else str(project.project_id),
                "activation_generation": generation,
                "evaluation_time": audit_time,
                "evaluation_time_domain": evaluation_time_domain,
                "event_id": event_id,
                "event_type": event_type,
                "configuration_revision": getattr(configuration_snapshot, "revision", None),
                "configuration_content_identity": getattr(configuration_snapshot, "content_identity", None),
                "configuration_snapshot": configuration_payload,
                "protection_dependency_fingerprints": dependency_fingerprints,
                "protection_dependency_snapshot_status": dependency_snapshot_status,
                "measurement_sample_provenance": tuple(measurement_sample_provenance),
            }
            audit_status = "not_configured"
            audit_store = self._protection_execution_audit_store
            if audit_store is not None and project is not None and audit_time is not None:
                try:
                    claimed = audit_store.begin_cycle(
                        project_id=str(project.project_id),
                        activation_generation=generation,
                        cycle_id=cycle_id,
                        occurred_at=audit_time,
                        metadata=audit_metadata,
                    )
                    if not claimed:
                        duplicate_result = ProtectionExecutionResult(
                            diagnostics=(
                                f"Duplicate Protection cycle identity {cycle_id!r} "
                                "was already claimed; redispatch was suppressed.",
                            ),
                            cycle_id=cycle_id,
                            audit_persistence_status="duplicate",
                            project_id=str(project.project_id),
                            activation_generation=generation,
                            source_revision=cycle_source_revision,
                            evaluation_time=audit_time,
                            timestamp_domain=(evaluation_time_domain if audit_time is not None else None),
                            configuration_revision=getattr(configuration_snapshot, "revision", None),
                            configuration_content_identity=getattr(configuration_snapshot, "content_identity", None),
                        )
                        self._event_bus.publish(ProtectionChanged(
                            operation="cycle_evaluated",
                            metadata={
                                "project_id": str(project.project_id),
                                "activation_generation": generation,
                                "evaluation_time": audit_time,
                                "cycle_id": cycle_id,
                                "audit_persistence_status": "duplicate",
                                "decision_count": 0,
                                "command_count": 0,
                                "outcome_statuses": (),
                                "physical_acknowledgement": "unknown/unavailable",
                            },
                        ))
                        return duplicate_result
                    audit_status = "claimed"
                except Exception as exc:
                    audit_status = "claim_failed"
                    audit_errors.append(
                        f"Protection audit cycle claim failed: {type(exc).__name__}: {exc}"
                    )
            audit_metadata["audit_claim_status"] = audit_status
            audit_metadata["audit_claim_diagnostics"] = tuple(audit_errors)

            try:
                result = self._evaluate_protection_cycle_unlocked(
                    evaluation_time,
                    evaluation_time_domain=evaluation_time_domain,
                    evaluation_metadata=evaluation_metadata,
                    evaluation_timestep=evaluation_timestep,
                    event_id=event_id,
                    event_type=event_type,
                    supervision=supervision,
                    network_state=network_state,
                    audit_cycle_id=cycle_id if audit_status == "claimed" else None,
                    audit_error_sink=audit_errors,
                )
            except Exception as exc:
                if (
                    audit_status == "claimed"
                    and audit_store is not None
                    and project is not None
                    and audit_time is not None
                ):
                    try:
                        audit_store.append_failure(
                            project_id=str(project.project_id),
                            activation_generation=generation,
                            cycle_id=cycle_id,
                            occurred_at=audit_time,
                            diagnostic=f"{type(exc).__name__}: {exc}",
                            metadata=audit_metadata,
                        )
                    except Exception as audit_exc:
                        audit_errors.append(
                            f"Protection audit failure-record write failed: {type(audit_exc).__name__}: {audit_exc}"
                        )
                raise

            if (
                audit_status == "claimed"
                and audit_store is not None
                and project is not None
                and audit_time is not None
            ):
                try:
                    audit_store.append_cycle(
                        project_id=str(project.project_id),
                        activation_generation=generation,
                        cycle_id=cycle_id,
                        occurred_at=audit_time,
                        metadata=audit_metadata,
                        result=result,
                    )
                    audit_status = "persisted" if not audit_errors else "partial"
                except Exception as exc:
                    audit_status = "failed"
                    audit_errors.append(
                        f"Protection audit result write failed: {type(exc).__name__}: {exc}"
                    )

            result = replace(
                result,
                cycle_id=cycle_id,
                audit_persistence_status=audit_status,
                diagnostics=(
                    tuple(result.diagnostics) + tuple(audit_errors)
                ),
                project_id=None if project is None else str(project.project_id),
                activation_generation=generation if project is not None else None,
                source_revision=cycle_source_revision,
                evaluation_time=audit_time,
                timestamp_domain=evaluation_time_domain if audit_time is not None else None,
                configuration_revision=getattr(configuration_snapshot, "revision", None),
                configuration_content_identity=getattr(configuration_snapshot, "content_identity", None),
            )

            # Protection evaluation can be invoked by non-project tooling, but
            # ApplicationEvent consumers are project-scoped. Do not emit an
            # unscoped event or attach a stale activation after a transition.
            if (
                project is not None
                and lifecycle.state == "ACTIVE"
                and lifecycle.has_project
                and isinstance(project.project_id, str)
                and project.project_id.strip()
                and isinstance(generation, int)
                and not isinstance(generation, bool)
                and generation >= 1
                and lifecycle.context is project
                and lifecycle.activation_generation == generation
            ):
                self._event_bus.publish(ProtectionChanged(
                    operation="cycle_evaluated",
                    metadata={
                        "project_id": str(project.project_id),
                        "activation_generation": generation,
                        "evaluation_time": float(evaluation_time),
                        "cycle_id": cycle_id,
                        "audit_persistence_status": audit_status,
                        "audit_diagnostics": tuple(audit_errors),
                        "decision_count": len(result.decisions),
                        "command_count": len(result.commands),
                        "outcome_statuses": tuple(item.status for item in result.outcomes),
                        "physical_acknowledgement": "unknown/unavailable",
                    },
                ))
            # Capture the exact cycle/audit evidence into the session report
            # catalog at the Application execution boundary. Report failures
            # remain visible but do not alter Protection dispatch outcomes.
            if (
                project is not None
                and lifecycle.state == "ACTIVE"
                and lifecycle.context is project
                and lifecycle.activation_generation == generation
            ):
                try:
                    self.build_protection_cycle_report(result)
                except Exception as report_exc:
                    self._event_bus.publish(ProtectionChanged(
                        operation="report_generation_failed",
                        metadata={
                            "project_id": str(project.project_id),
                            "activation_generation": generation,
                            "cycle_id": cycle_id,
                            "audit_persistence_status": audit_status,
                            "diagnostic": (
                                f"{type(report_exc).__name__}: {report_exc}"
                            ),
                        },
                    ))
            return result

    def read_protection_execution_audit(
        self,
        *,
        project_id: str,
        start_time: float | None = None,
        end_time: float | None = None,
        relay_id: str | None = None,
        element_id: str | None = None,
        command_id: str | None = None,
        cycle_id: str | None = None,
        timestamp_domain: str | None = None,
        limit: int = 500,
    ) -> tuple[ProtectionExecutionAuditRecord, ...]:
        """Read detached durable Protection audit records through Application."""
        if self._protection_execution_audit_store is None:
            raise RuntimeError("Protection execution audit storage is not configured.")
        return self._protection_execution_audit_store.query(
            project_id=project_id, start_time=start_time, end_time=end_time,
            relay_id=relay_id, element_id=element_id, command_id=command_id,
            cycle_id=cycle_id, timestamp_domain=timestamp_domain, limit=limit,
        )

    def verify_protection_execution_audit_integrity(self) -> tuple[bool, int | None]:
        """Verify the durable audit hash chain without mutating stored records."""
        if self._protection_execution_audit_store is None:
            raise RuntimeError("Protection execution audit storage is not configured.")
        return self._protection_execution_audit_store.verify_integrity()

    def read_protection_execution_audit_cycle(
        self, *, project_id: str, cycle_id: str
    ) -> tuple[ProtectionExecutionAuditRecord, ...]:
        """Read the complete correlated record set for one Protection cycle."""
        if self._protection_execution_audit_store is None:
            raise RuntimeError("Protection execution audit storage is not configured.")
        return self._protection_execution_audit_store.read_cycle(
            project_id=project_id, cycle_id=cycle_id
        )

    def record_protection_field_feedback(
        self,
        *,
        project_id: str,
        activation_generation: int,
        cycle_id: str,
        feedback_id: str,
        command_id: str,
        source_id: str,
        source_timestamp: float,
        correlation_id: str,
        delivery_status: str,
        acknowledgement_status: str,
        quality_status: str,
        authenticity_status: str,
        timestamp_domain: str,
        delivery_id: str | None = None,
        acknowledgement_id: str | None = None,
        payload: Mapping[str, Any] | None = None,
    ) -> bool:
        """Append independently sourced field feedback; never infer it from Core."""
        if self._protection_execution_audit_store is None:
            raise RuntimeError("Protection execution audit storage is not configured.")
        return self._protection_execution_audit_store.append_field_feedback(
            project_id=project_id, activation_generation=activation_generation,
            cycle_id=cycle_id, feedback_id=feedback_id, command_id=command_id,
            source_id=source_id, source_timestamp=source_timestamp,
            correlation_id=correlation_id, delivery_status=delivery_status,
            acknowledgement_status=acknowledgement_status,
            quality_status=quality_status, authenticity_status=authenticity_status,
            timestamp_domain=timestamp_domain, delivery_id=delivery_id,
            acknowledgement_id=acknowledgement_id, payload=payload,
        )

    def seal_protection_audit_checkpoint(self) -> Mapping[str, Any]:
        """Create, sign and independently retain the active project's audit-chain anchor."""
        lifecycle = self._project_lifecycle
        if lifecycle is None or lifecycle.state != "ACTIVE" or lifecycle.context is None:
            raise PermissionError("Protection audit checkpointing requires an active project.")
        audit_store = getattr(self, "protection_operator_authorization_audit_sink", None)
        service = getattr(self, "protection_audit_checkpoint_service", None)
        create_checkpoint = getattr(audit_store, "create_integrity_checkpoint", None)
        if not callable(create_checkpoint) or service is None:
            raise PermissionError("Project audit storage and trusted checkpoint signing/retention are not configured.")
        stream_id = str(lifecycle.context.project_id)
        checkpoint = create_checkpoint(stream_id)
        return service.seal_checkpoint(checkpoint)

    def verify_protection_audit_integrity(self) -> Mapping[str, Any]:
        """Verify the active project's local chain against its independently retained signed anchor."""
        lifecycle = self._project_lifecycle
        if lifecycle is None or lifecycle.state != "ACTIVE" or lifecycle.context is None:
            raise PermissionError("Protection audit verification requires an active project.")
        audit_store = getattr(self, "protection_operator_authorization_audit_sink", None)
        service = getattr(self, "protection_audit_checkpoint_service", None)
        verify_integrity = getattr(audit_store, "verify_integrity", None)
        if not callable(verify_integrity) or service is None:
            raise PermissionError("Project audit storage and trusted checkpoint signing/retention are not configured.")
        stream_id = str(lifecycle.context.project_id)
        checkpoint = service.read_verified_checkpoint(stream_id)
        if checkpoint is None:
            raise PermissionError("No independently retained trusted checkpoint exists for the active project.")
        return verify_integrity(checkpoint, audit_stream_id=stream_id)

    def request_protection_operator_authorization(
        self, action: str, request: Mapping[str, Any]
    ) -> Any:
        """Request a signed, scoped authorization from the composed trusted operator provider."""
        if action not in {"producer_epoch_transition", "runtime_snapshot_disposition"}:
            raise ValueError("Unsupported Protection operator authorization action.")
        if not isinstance(request, Mapping):
            raise TypeError("request must be a mapping.")
        lifecycle = self._project_lifecycle
        if lifecycle is None or lifecycle.state != "ACTIVE" or not lifecycle.has_project:
            raise PermissionError("Protection operator authorization requires an active project.")
        context = lifecycle.context
        if context is None:
            raise PermissionError("Active project context is unavailable.")
        if (
            str(request.get("project_id", "")) != str(context.project_id)
            or request.get("activation_generation") != lifecycle.activation_generation
        ):
            raise PermissionError("Operator authorization request belongs to a stale project activation.")
        provider = getattr(self, "protection_operator_authorization_provider", None)
        if provider is None:
            raise PermissionError("A trusted Protection operator authorization provider is not configured.")
        from core.application.protection_runtime_state import ProtectionRuntimeDispositionAuthorization
        from core.application.services.measurement_channel_service import ProducerClockEpochTransitionAuthorization
        immutable_request = MappingProxyType(dict(request))
        if action == "producer_epoch_transition":
            authorize = getattr(provider, "authorize_producer_epoch_transition", None)
            expected_type = ProducerClockEpochTransitionAuthorization
        else:
            authorize = getattr(provider, "authorize_runtime_snapshot_disposition", None)
            expected_type = ProtectionRuntimeDispositionAuthorization
        if not callable(authorize):
            raise PermissionError("The trusted operator provider does not support this authorization action.")
        authorization = authorize(immutable_request)
        if not isinstance(authorization, expected_type):
            raise PermissionError("The trusted operator provider did not return the required signed authorization type.")
        if (
            authorization.project_id != context.project_id
            or authorization.activation_generation != lifecycle.activation_generation
        ):
            raise PermissionError("Trusted operator authorization is bound to a different project activation.")
        audit_sink = getattr(self, "protection_operator_authorization_audit_sink", None)
        if audit_sink is None:
            raise PermissionError("A durable Protection operator authorization audit sink is not configured.")
        append_record = getattr(audit_sink, "append_authorization_record", None)
        if not callable(append_record):
            raise PermissionError("The configured Protection authorization audit sink is invalid.")
        signed_payload = authorization.signed_payload
        audit_record = MappingProxyType({
            "schema": "gridforge.protection-operator-authorization-audit.v1",
            "authorization_id": authorization.authorization_id,
            "action": action,
            "project_id": authorization.project_id,
            "activation_generation": authorization.activation_generation,
            "authorized_by": authorization.authorized_by,
            "reason": authorization.reason,
            "signed_payload_digest": authorization.signed_payload_digest,
            "signed_payload": MappingProxyType(dict(signed_payload)),
        })
        # The signature is deliberately not copied into the audit projection;
        # the sink records the signed-payload digest and authorization identity.
        append_record(audit_record)
        return authorization

    def authorize_measurement_producer_epoch_transition(self, authorization: Any) -> None:
        """Stage one externally authenticated producer restart authorization for the active project."""
        lifecycle = self._project_lifecycle
        service = self._measurement_channel_service
        if lifecycle is None or lifecycle.state != "ACTIVE" or not lifecycle.has_project:
            raise PermissionError("Producer recommissioning requires an active project.")
        if service is None or service.activation_generation != lifecycle.activation_generation:
            raise PermissionError("Measurement service does not match the active project activation.")
        from core.application.services.measurement_channel_service import ProducerClockEpochTransitionAuthorization
        if not isinstance(authorization, ProducerClockEpochTransitionAuthorization):
            raise TypeError("authorization must be ProducerClockEpochTransitionAuthorization.")
        context = lifecycle.context
        if (
            context is None
            or authorization.project_id != context.project_id
            or authorization.activation_generation != lifecycle.activation_generation
        ):
            raise PermissionError("Producer recommissioning authorization belongs to a different project activation.")
        service.authorize_producer_clock_epoch_transition(authorization)
        self._event_bus.publish(MeasurementChannelChanged(
            operation="producer_clock_epoch_reauthorized",
            channel_id=authorization.channel_id,
            metadata={
                "project_id": authorization.project_id,
                "activation_generation": authorization.activation_generation,
                "producer_id": authorization.producer_id,
                "authorized_by": authorization.authorized_by,
                "authorization_id": authorization.authorization_id,
                "previous_epoch": authorization.previous_epoch,
                "new_epoch": authorization.new_epoch,
                "previous_sample_sequence": authorization.previous_sample_sequence,
                "first_sample_sequence": authorization.first_sample_sequence,
                "minimum_timestamp": float(authorization.minimum_timestamp),
                "authorization_payload_digest": authorization.signed_payload_digest,
            },
        ))

    def disposition_incompatible_protection_runtime_state(self, authorization: Any) -> str:
        """Apply an explicit signed operator decision to incompatible saved Protection timers."""
        lifecycle = self._project_lifecycle
        if lifecycle is None or lifecycle.state != "ACTIVE" or not lifecycle.has_project:
            raise PermissionError("Protection runtime disposition requires an active project.")
        handler = getattr(self, "discard_incompatible_protection_runtime_state", None)
        if not callable(handler):
            raise PermissionError("Protection runtime disposition service is not composed.")
        return handler(authorization)

    def _on_measurement_sample_published(
        self,
        channel_id: str,
        sample_timestamp: float,
        trusted_evaluation_time: float,
        acquisition_frame_id: str = "",
    ) -> ProtectionExecutionResult | None:
        """Drive protection using trusted time, not the source sample's age-zero timestamp."""
        lifecycle = self._project_lifecycle
        if lifecycle is None or lifecycle.state != "ACTIVE" or not lifecycle.has_project:
            return None
        if (
            isinstance(trusted_evaluation_time, bool)
            or not isinstance(trusted_evaluation_time, (int, float))
            or not isfinite(trusted_evaluation_time)
        ):
            raise ValueError("Trusted protection evaluation time must be finite.")
        configuration_service = getattr(self, "protection_configuration_service", None)
        configuration = getattr(configuration_service, "configuration", None)
        if configuration is None:
            return None
        if not any(
            element.enabled and channel_id in element.input_channel_ids.values()
            for element in configuration.elements
        ):
            return None
        try:
            pending_runtime_state = tuple(getattr(self, "_pending_protection_runtime_state", ()))
            if pending_runtime_state:
                if str(getattr(self, "protection_runtime_restore_status", "")).startswith("REJECTED_"):
                    return None
                from core.application.protection_runtime_state import ProtectionRuntimeRestorePending
                try:
                    restore_status = self.restore_pending_protection_runtime_state()
                except ProtectionRuntimeRestorePending:
                    return None
                if restore_status != "RESTORED":
                    return None
            measurement_service = self._measurement_channel_service
            active_channels = measurement_service.channels if measurement_service is not None else {}
            sample = active_channels.get(channel_id)
            sample_sequence = getattr(sample, "sample_sequence", None)
            sample_event_id = (
                f"measurement:{channel_id}:{sample_sequence}"
                if isinstance(sample_sequence, int) and not isinstance(sample_sequence, bool)
                and sample_sequence >= 0 else None
            )
            if measurement_service is None:
                raise RuntimeError("MeasurementChannelService is unavailable for live Protection evaluation.")
            return self.evaluate_protection_cycle(
                float(trusted_evaluation_time),
                evaluation_time_domain=measurement_service.clock_domain,
                event_id=sample_event_id,
                event_type="measurement_sample",
            )
        except Exception as exc:
            if tuple(getattr(self, "_pending_protection_runtime_state", ())):
                self.protection_runtime_restore_status = "REJECTED_INCOMPATIBLE_SNAPSHOT"
            project = lifecycle.context
            generation = lifecycle.activation_generation
            if (
                project is not None
                and lifecycle.state == "ACTIVE"
                and lifecycle.has_project
                and isinstance(project.project_id, str)
                and project.project_id.strip()
                and isinstance(generation, int)
                and not isinstance(generation, bool)
                and generation >= 1
                and lifecycle.context is project
                and lifecycle.activation_generation == generation
            ):
                self._event_bus.publish(ProtectionChanged(
                    operation="cycle_failed",
                    metadata={
                        "project_id": str(project.project_id),
                        "activation_generation": generation,
                        "channel_id": channel_id,
                        "acquisition_frame_id": acquisition_frame_id,
                        "sample_timestamp": float(sample_timestamp),
                        "evaluation_time": float(trusted_evaluation_time),
                        "diagnostic": f"{type(exc).__name__}: {exc}",
                        "physical_acknowledgement": "unknown/unavailable",
                    },
                ))
            return ProtectionExecutionResult(
                diagnostics=(f"Measurement-triggered protection cycle failed: {type(exc).__name__}: {exc}",)
            )

    @staticmethod
    def _protection_measurement_source_diagnostic(
        network: Any,
        channel: Any,
        prefix: str,
    ) -> str | None:
        """Fail closed when a physical CT/PT/CVT source is stale or unavailable."""
        source = getattr(channel, "source", None)
        if source is None:
            return None

        source_type = getattr(source, "element_type", None)
        source_type = getattr(source_type, "value", source_type)
        if not isinstance(source_type, str) or not source_type.strip():
            source_type = type(source).__name__
        source_type = source_type.strip().lower()
        source_type = {
            "currenttransformer": "current_transformer",
            "capacitivevoltagetransformer": "capacitive_voltage_transformer",
            "potentialtransformer": "potential_transformer",
        }.get(source_type, source_type)
        if source_type not in {
            "ct",
            "cvt",
            "pt",
            "current_transformer",
            "capacitive_voltage_transformer",
            "potential_transformer",
        }:
            return None

        source_id = getattr(source, "id", None)
        if not isinstance(source_id, str) or not source_id.strip():
            return f"{prefix}: configured CT/PT/CVT source has no canonical equipment identity."
        try:
            active_source = network.get_by_identity(source_id)
        except (KeyError, TypeError, ValueError):
            return f"{prefix}: configured CT/PT/CVT source is absent from the active canonical Network."
        if active_source is not source:
            return f"{prefix}: MeasurementChannel does not reference the active canonical CT/PT/CVT object."

        source_terminal = getattr(channel, "source_terminal", None)
        if (
            source_terminal is None
            or getattr(source_terminal, "equipment_id", None) != source_id
        ):
            return f"{prefix}: MeasurementChannel source terminal does not match its canonical instrument identity."

        # Protection measurements must originate from the instrument's
        # secondary winding. Matching only equipment_id would also accept a
        # primary terminal descriptor for the same CT/PT/CVT.
        terminal_role = getattr(source_terminal, "terminal_role", None)
        normalized_role = terminal_role.strip().upper() if isinstance(terminal_role, str) else ""
        allowed_secondary_roles = {
            "ct": frozenset({"S1", "S2"}),
            "current_transformer": frozenset({"S1", "S2"}),
            "cvt": frozenset({"X1", "X2"}),
            "capacitive_voltage_transformer": frozenset({"X1", "X2"}),
            "pt": frozenset({"SECONDARY_A", "SECONDARY_B"}),
            "potential_transformer": frozenset({"SECONDARY_A", "SECONDARY_B"}),
        }[source_type]
        if normalized_role not in allowed_secondary_roles:
            expected = ", ".join(sorted(allowed_secondary_roles))
            return f"{prefix}: CT/PT/CVT measurement source must use a secondary terminal ({expected}); received {terminal_role!r}."
        if getattr(source, "in_service", None) is not True:
            return f"{prefix}: configured CT/PT/CVT source is out of service or unavailable."
        return None

    def _evaluate_protection_cycle_unlocked(
        self,
        evaluation_time: float,
        *,
        evaluation_time_domain: str,
        evaluation_metadata: Mapping[str, Any] | None = None,
        evaluation_timestep: float | None = None,
        event_id: str | None = None,
        event_type: str | None = None,
        supervision: Mapping[str, Any] | None = None,
        network_state: TopologySnapshot | None = None,
        audit_cycle_id: str | None = None,
        audit_error_sink: list[str] | None = None,
        dispatch_enabled: bool = True,
        runtime_override: ProtectionRuntime | None = None,
    ) -> ProtectionExecutionResult:
        """Evaluate the active project's protection system at an explicit time.

        Required configured inputs fail closed before any protection element
        executes. With dispatch_enabled=True, live action dispatch is authorized
        only by the active project persisted element/function-to-target mapping.
        With dispatch_enabled=False, decisions are returned without action
        resolution or dispatch; the Study wrapper supplies an isolated runtime.
        This method never accepts a caller-supplied action resolver.
        """
        lifecycle = self.project_lifecycle
        project = lifecycle.context
        if project is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Protection evaluation requires an active project.")
        if isinstance(evaluation_time, bool):
            raise TypeError("evaluation_time must be an explicit finite numeric timestamp.")
        try:
            evaluation_time = float(evaluation_time)
        except (TypeError, ValueError) as exc:
            raise TypeError("evaluation_time must be an explicit finite numeric timestamp.") from exc
        if not isfinite(evaluation_time) or evaluation_time < 0:
            raise ValueError("evaluation_time must be finite and non-negative.")

        service = self.measurement_channel_service
        trusted_clock_domain = service.clock_domain
        if not isinstance(trusted_clock_domain, str) or not trusted_clock_domain.strip():
            raise RuntimeError(
                "Live Protection evaluation requires a configured trusted MeasurementChannel clock domain."
            )
        if evaluation_time_domain != trusted_clock_domain:
            raise ValueError(
                "Protection evaluation_time_domain does not match the trusted MeasurementChannel clock domain."
            )
        active_runtime = getattr(self, "protection_runtime", None)
        runtime = active_runtime if runtime_override is None else runtime_override
        configuration = getattr(self, "protection_configuration_service", None)
        active_configuration = getattr(configuration, "configuration", None)

        def cycle_abort_result(reason: str) -> ProtectionExecutionResult:
            """Return a fail-closed result with one outcome for each known enabled element."""
            candidate_configuration = active_configuration
            if candidate_configuration is None and runtime is not None:
                candidate_configuration = getattr(runtime, "configuration", None)
            revision_value = getattr(candidate_configuration, "revision", 0)
            try:
                configuration_revision = int(revision_value)
            except (TypeError, ValueError, OverflowError):
                configuration_revision = 0
            if configuration_revision < 0:
                configuration_revision = 0
            diagnostics = [reason]
            outcomes = []
            for element in tuple(getattr(candidate_configuration, "elements", ())):
                if not getattr(element, "enabled", False):
                    continue
                element_id = str(getattr(element, "element_id", "")).strip()
                if not element_id:
                    diagnostics.append(
                        "An enabled Protection element has no stable element identity; "
                        "a per-element outcome cannot be assigned."
                    )
                    continue
                function_code = str(getattr(element, "function_code", "unknown")).strip() or "unknown"
                relay_value = getattr(element, "relay_id", None)
                outcomes.append(ProtectionElementCycleOutcome(
                    element_id=element_id,
                    relay_id=str(relay_value) if relay_value is not None else None,
                    function_code=function_code,
                    status=ProtectionElementCycleStatus.READY_NOT_EVALUATED_CYCLE_ABORTED,
                    diagnostics=(reason,),
                    cycle_abort_reason=reason,
                    project_id=str(project.project_id),
                    activation_generation=int(lifecycle.activation_generation),
                    configuration_revision=configuration_revision,
                    evaluation_time=float(evaluation_time),
                    timestamp_domain=str(evaluation_time_domain),
                    failure_category="cycle_integrity",
                ))
            return ProtectionExecutionResult(
                diagnostics=tuple(diagnostics),
                element_cycle_outcomes=tuple(outcomes),
                cycle_id=audit_cycle_id,
            )

        if configuration is None:
            return cycle_abort_result("Active project Protection configuration service is unavailable.")
        if active_configuration is None:
            return cycle_abort_result("Active project Protection configuration is unavailable.")
        if active_runtime is None:
            return cycle_abort_result("Active project Protection runtime is unavailable.")
        if runtime is None:
            return cycle_abort_result("Protection evaluation runtime is unavailable.")

        def runtime_matches_active_project(candidate: Any) -> bool:
            return (
                candidate.network is lifecycle.network
                and candidate.project_id == project.project_id
                and candidate.activation_generation == lifecycle.activation_generation
                and candidate.configuration is active_configuration
                and candidate.configuration.project_id == project.project_id
                and candidate.configuration_matches_composition
                and candidate.equipment_state_matches_composition
            )

        if not runtime_matches_active_project(active_runtime):
            return cycle_abort_result("Live Protection runtime is stale for the active project configuration or equipment state.")
        if not runtime_matches_active_project(runtime):
            return cycle_abort_result("Protection evaluation runtime is stale for the active project configuration or equipment state.")
        if service.project_id != project.project_id:
            return cycle_abort_result("Measurement channel registry belongs to a different project.")
        if service.activation_generation != lifecycle.activation_generation:
            return cycle_abort_result("Measurement channel registry activation generation is stale.")
        if service.network is not lifecycle.network:
            return cycle_abort_result("Measurement channel registry is provisioned against a stale network.")

        channels = service.channels

        def runtime_uses_active_channel_objects(runtime_candidate: Any, active_channels: Mapping[str, Any]) -> bool:
            runtime_channels = runtime_candidate.channels
            return (
                runtime_channels.keys() == active_channels.keys()
                and all(runtime_channels[channel_id] is channel for channel_id, channel in active_channels.items())
            )

        if not runtime_uses_active_channel_objects(active_runtime, channels):
            return cycle_abort_result("Live Protection runtime channel objects are stale for the active measurement-channel registry.")
        if not runtime_uses_active_channel_objects(runtime, channels):
            return cycle_abort_result("Protection evaluation runtime channel objects are stale for the active measurement-channel registry.")

        # Capture the live Application runtime separately from the evaluation
        # runtime. A Study uses a private ProtectionSystem cache and must never
        # replace or mutate the active runtime latest decision state.
        captured_project = project
        captured_network = lifecycle.network
        captured_generation = lifecycle.activation_generation
        captured_active_runtime = active_runtime
        captured_runtime = runtime
        captured_configuration_service = configuration
        captured_configuration = active_configuration
        captured_channel_service = service
        captured_revision = self.revision
        captured_topology_revision = int(captured_network.state.topology_revision)

        def relay_state_fingerprint(network: Any) -> tuple[tuple[Any, ...], ...]:
            """Capture mutable Relay equipment state without treating it as topology."""
            relays = getattr(network, "relays", ())
            return tuple(sorted((
                (
                    str(getattr(relay, "id", "")),
                    str(getattr(relay, "relay_type", "")),
                    str(getattr(relay, "type", "")),
                    str(getattr(relay, "function_type", "")),
                    getattr(relay, "plugin_id", None),
                    repr(getattr(relay, "settings", {})),
                    bool(getattr(relay, "in_service", False)),
                    bool(getattr(relay, "enabled", False)),
                    bool(getattr(relay, "blocked", False)),
                    bool(getattr(relay, "picked_up", False)),
                    bool(getattr(relay, "tripped", False)),
                )
                for relay in relays
            ), key=lambda item: item[0]))

        captured_relay_state = relay_state_fingerprint(captured_network)

        def instrumentation_state_fingerprint(network: Any) -> tuple[tuple[Any, ...], ...]:
            """Capture CT/CVT/PT state independently from physical topology."""
            specifications = (
                (
                    "ct", getattr(network, "current_transformers", ()),
                    ("name", "primary_rated_current_a", "secondary_rated_current_a", "burden_va", "accuracy_class", "frequency_hz", "polarity", "in_service"),
                    ("p1_endpoint", "p2_endpoint", "s1_endpoint", "s2_endpoint"),
                ),
                (
                    "cvt", getattr(network, "capacitive_voltage_transformers", ()),
                    ("name", "rated_primary_voltage_kv", "rated_secondary_voltage_v", "accuracy_class", "rated_burden_va", "polarity", "frequency_hz", "in_service"),
                    ("h1_endpoint", "h2_endpoint", "x1_endpoint", "x2_endpoint"),
                ),
                (
                    "pt", getattr(network, "potential_transformers", ()),
                    ("name", "primary_voltage_kv", "secondary_voltage_v", "accuracy_class", "burden_va", "phase_displacement_deg", "in_service"),
                    ("primary_a_endpoint", "primary_b_endpoint", "secondary_a_endpoint", "secondary_b_endpoint"),
                ),
            )
            captured: list[tuple[Any, ...]] = []
            for kind, equipment, fields, endpoint_fields in specifications:
                for item in equipment:
                    values = tuple((field, repr(getattr(item, field, None))) for field in fields)
                    endpoints = tuple(
                        (
                            field,
                            None if (endpoint := getattr(item, field, None)) is None
                            else (type(endpoint).__name__, getattr(endpoint, "id", None), id(endpoint)),
                        )
                        for field in endpoint_fields
                    )
                    captured.append((kind, str(getattr(item, "id", "")), values, endpoints))
            return tuple(sorted(captured, key=lambda item: (item[0], item[1])))

        captured_instrumentation_state = instrumentation_state_fingerprint(captured_network)

        def ensure_current_protection_provenance() -> None:
            current_lifecycle = self.project_lifecycle
            current_project = current_lifecycle.context
            current_runtime = getattr(self, "protection_runtime", None)
            current_configuration_service = getattr(self, "protection_configuration_service", None)
            current_channels = self.measurement_channel_service
            if (
                current_lifecycle.state != "ACTIVE"
                or not current_lifecycle.has_project
                or current_project is not captured_project
                or current_project is None
                or current_project.project_id != captured_project.project_id
                or current_lifecycle.network is not captured_network
                or current_lifecycle.activation_generation != captured_generation
                or current_runtime is not captured_active_runtime
                or current_configuration_service is not captured_configuration_service
                or current_configuration_service.configuration is not captured_configuration
                or current_runtime is None
                or current_runtime.network is not captured_network
                or current_runtime.project_id != captured_project.project_id
                or current_runtime.activation_generation != captured_generation
                or current_runtime.configuration is not captured_configuration
                or not current_runtime.configuration_matches_composition
                or captured_runtime.network is not captured_network
                or captured_runtime.project_id != captured_project.project_id
                or captured_runtime.activation_generation != captured_generation
                or captured_runtime.configuration is not captured_configuration
                or not captured_runtime.configuration_matches_composition
                or current_channels is not captured_channel_service
                or current_channels.project_id != captured_project.project_id
                or current_channels.activation_generation != captured_generation
                or current_channels.network is not captured_network
                or not runtime_uses_active_channel_objects(current_runtime, current_channels.channels)
                or not runtime_uses_active_channel_objects(captured_runtime, current_channels.channels)
                or (
                    (captured_dependency_registry.diagnostics or network_state is not None)
                    and (
                        not current_runtime.equipment_state_matches_composition
                        or not captured_runtime.equipment_state_matches_composition
                        or relay_state_fingerprint(captured_network) != captured_relay_state
                        or instrumentation_state_fingerprint(captured_network) != captured_instrumentation_state
                        or self.revision.instrumentation_revision != captured_revision.instrumentation_revision
                        or self.revision.protection_equipment_revision != captured_revision.protection_equipment_revision
                    )
                )
                or self.revision.protection_configuration_revision != captured_revision.protection_configuration_revision
            ):
                raise StaleProtectionExecutionError(
                    "active project, network, activation generation, protection runtime/configuration, "
                    "measurement-channel authority, instrumentation equipment state, Relay equipment state, "
                    "or Protection configuration/revision changed after evaluation."
                )

        def ensure_current_protection_topology() -> None:
            """Reject an action based on a topology snapshot changed during evaluation."""
            if not captured_dependency_registry.diagnostics and network_state is None:
                # Registry-level diagnostics indicate an unclassifiable or
                # incoherent capture and remain batch-wide fail-closed. An
                # incomplete individual descriptor is rejected by that
                # decision's guard; it must not downgrade complete siblings.
                # Component and conductive-equipment fingerprints provide
                # per-decision topology invalidation for live evaluations.
                return
            current_state = getattr(captured_network, "state", None)
            current_revision = getattr(current_state, "topology_revision", None)
            if current_revision != captured_topology_revision:
                raise StaleProtectionExecutionError(
                    "electrical topology changed after Protection evaluation; "
                    "the pending Protection action was rejected before dispatch."
                )

        def ensure_current_protection_dispatch_provenance() -> None:
            """Apply both equipment/configuration and topology fences before dispatch."""
            ensure_current_protection_provenance()
            ensure_current_protection_topology()

        if evaluation_metadata is not None and not isinstance(evaluation_metadata, Mapping):
            raise TypeError("evaluation_metadata must be a mapping of explicit protection evaluation inputs.")
        diagnostics: list[str] = []
        validated_sample_values: dict[tuple[str, str], tuple[Any, Any, float]] = {}
        validated_measurement_snapshots: dict[tuple[str, str], Mapping[str, Any]] = {}
        captured_channel_samples: dict[str, Mapping[str, Any]] = {}
        diagnostics.extend(
            f"project={project.project_id!r}: {message}"
            for message in validate_protection_input_contracts(runtime.configuration, channels)
        )
        # CT/PT/CVT source-to-primary topology associations are classified
        # per Protection element by the dependency registry below. Do not
        # turn one stale binding into a project-wide evaluation rejection.
        for element in runtime.configuration.elements:
            if not element.enabled:
                continue
            for input_name, channel_id in element.input_channel_ids.items():
                prefix = (
                    f"project={project.project_id!r}, element={element.element_id!r}, "
                    f"input={input_name!r}, channel={channel_id!r}"
                )
                channel = channels.get(channel_id)
                if channel is None:
                    diagnostics.append(f"{prefix}: required measurement channel is missing.")
                    continue
                if getattr(channel, "id", None) != channel_id:
                    diagnostics.append(f"{prefix}: channel identity does not match its registry key.")
                    continue
                # Physical instrument/source identity and service-state are
                # checked per element by the dependency registry. Capture the
                # shared channel once and reuse its immutable raw sample and
                # provenance for every consuming Protection element.
                sample_snapshot = captured_channel_samples.get(channel_id)
                if sample_snapshot is None:
                    sequence_before = getattr(channel, "sample_sequence", None)
                    domain_before = getattr(channel, "timestamp_domain", None)
                    producer_epoch_before = getattr(channel, "producer_clock_epoch", None)
                    timestamp = getattr(channel, "timestamp", None)
                    raw_value = channel.engineering_value
                    quality = getattr(channel, "quality", None)
                    available = bool(getattr(channel, "available", False))
                    usable = bool(getattr(channel, "is_usable", False))
                    stale_after = getattr(channel, "stale_after", None)
                    validity = channel.validity(current_time=evaluation_time)
                    producer_id = getattr(channel, "producer_id", None)
                    acquisition_frame_id = getattr(channel, "acquisition_frame_id", None)
                    sequence_after = getattr(channel, "sample_sequence", None)
                    stable = (
                        channel.engineering_value == raw_value
                        and getattr(channel, "timestamp", None) == timestamp
                        and getattr(channel, "quality", None) is quality
                        and bool(getattr(channel, "available", False)) is available
                        and bool(getattr(channel, "is_usable", False)) is usable
                        and sequence_before == sequence_after
                        and domain_before == getattr(channel, "timestamp_domain", None)
                        and producer_epoch_before == getattr(channel, "producer_clock_epoch", None)
                        and producer_id == getattr(channel, "producer_id", None)
                        and acquisition_frame_id == getattr(channel, "acquisition_frame_id", None)
                    )
                    sample_snapshot = MappingProxyType({
                        "raw_value": raw_value,
                        "timestamp": timestamp,
                        "timestamp_domain": domain_before,
                        "producer_clock_epoch": producer_epoch_before,
                        "quality": quality,
                        "available": available,
                        "usable": usable,
                        "stale_after": stale_after,
                        "validity": validity,
                        "sample_sequence": sequence_after,
                        "producer_id": producer_id,
                        "acquisition_frame_id": acquisition_frame_id,
                        "stable": stable,
                    })
                    captured_channel_samples[channel_id] = sample_snapshot
                if not sample_snapshot["stable"]:
                    diagnostics.append(
                        f"{prefix}: measurement changed during capture; a coherent per-cycle sample snapshot could not be established."
                    )
                    continue
                sample_domain = sample_snapshot["timestamp_domain"]
                if sample_domain != evaluation_time_domain:
                    diagnostics.append(
                        f"{prefix}: sample timestamp domain is absent or differs from the live Protection evaluation clock domain."
                    )
                    continue
                timestamp = sample_snapshot["timestamp"]
                if timestamp is None:
                    diagnostics.append(f"{prefix}: sample timestamp is missing; freshness cannot be established.")
                    continue
                try:
                    if isinstance(timestamp, bool):
                        raise TypeError("boolean timestamp is not valid")
                    timestamp = float(timestamp)
                    raw_value = sample_snapshot["raw_value"]
                    requirement = input_contract_for(runtime.configuration, element, input_name)
                    value = (
                        normalize_protection_input_unit(
                            raw_value, getattr(channel, "unit", ""),
                            "voltage" if getattr(channel, "signal_type", None) is MeasurementSignalType.VOLTAGE else
                            "current" if getattr(channel, "signal_type", None) is MeasurementSignalType.CURRENT else
                            str(getattr(channel, "signal_type", "")).lower(),
                        )
                        if requirement is not None
                        and getattr(channel, "signal_type", None) in {
                            MeasurementSignalType.VOLTAGE, MeasurementSignalType.CURRENT
                        }
                        else raw_value
                    )
                    if requirement is not None:
                        rejected_representation = validate_sample_representation(value, requirement)
                        if rejected_representation is not None:
                            diagnostics.append(
                                f"{prefix}, function={element.function_code!r}: "
                                f"engineering sample representation rejected: {rejected_representation}"
                            )
                            continue
                    elif element.function_code == "67":
                        diagnostics.append(
                            f"{prefix}, function='67': no supported canonical input representation "
                            "is available for this configured directional input."
                        )
                        continue
                    finite_value = (
                        isfinite(float(value.real)) and isfinite(float(value.imag))
                        if isinstance(value, complex) else isfinite(float(value))
                    )
                except (TypeError, ValueError, OverflowError, AttributeError):
                    diagnostics.append(
                        f"{prefix}: live sample value or timestamp violates the numeric representation contract."
                    )
                    continue
                if not isfinite(timestamp) or timestamp > evaluation_time:
                    diagnostics.append(f"{prefix}: sample timestamp is non-finite or later than evaluation time.")
                    continue
                quality = sample_snapshot["quality"]
                if quality is not MeasurementQuality.GOOD:
                    diagnostics.append(
                        f"{prefix}: quality {getattr(quality, 'value', quality)!r} is not permitted; "
                        "only GOOD quality is accepted by the protection evaluation policy."
                    )
                    continue
                available = sample_snapshot["available"]
                usable = sample_snapshot["usable"]
                if not available:
                    diagnostics.append(f"{prefix}: measurement channel is unavailable.")
                    continue
                if not usable:
                    diagnostics.append(f"{prefix}: measurement channel is not usable.")
                    continue
                if not finite_value:
                    diagnostics.append(f"{prefix}: engineering sample is non-finite.")
                    continue
                if sample_snapshot["stale_after"] is None:
                    diagnostics.append(f"{prefix}: stale_after freshness limit is not configured.")
                    continue
                validity = sample_snapshot["validity"]
                if validity is not MeasurementValidity.VALID:
                    diagnostics.append(f"{prefix}: measurement validity is {getattr(validity, 'value', validity)!r}.")
                    continue
                if runtime.channels.get(channel_id) is not channel:
                    diagnostics.append(f"{prefix}: protection runtime retains a stale channel object.")
                    continue
                validated_sample_values[(element.element_id, input_name)] = (channel, value, timestamp)
                validated_measurement_snapshots[(element.element_id, input_name)] = MappingProxyType({
                    "channel_id": channel_id,
                    "channel_identity": id(channel),
                    "raw_value": raw_value,
                    "value": value,
                    "timestamp": timestamp,
                    "timestamp_domain": sample_domain,
                    "producer_clock_epoch": sample_snapshot["producer_clock_epoch"],
                    "quality": quality,
                    "available": available,
                    "usable": usable,
                    "validity": validity,
                    "sample_sequence": sample_snapshot["sample_sequence"],
                    "producer_id": sample_snapshot["producer_id"],
                    "acquisition_frame_id": sample_snapshot["acquisition_frame_id"],
                })

        if (
            any(element.enabled and str(element.function_code).strip().upper() == "67" for element in runtime.configuration.elements)
            and getattr(self, "protection_runtime", None) is not runtime
        ):
            diagnostics.append(
                f"project={project.project_id!r}: directional snapshot issuance refused because ProtectionRuntime is not the active Application runtime."
            )
        directional_snapshots: dict[str, Any] = {}
        for element in runtime.configuration.elements:
            if not element.enabled or str(element.function_code).strip().upper() != "67":
                continue
            prefix = f"project={project.project_id!r}, element={element.element_id!r}, function='67'"
            voltage_id = element.input_channel_ids.get("voltage")
            current_id = element.input_channel_ids.get("current")
            voltage_sample = validated_sample_values.get((element.element_id, "voltage"))
            current_sample = validated_sample_values.get((element.element_id, "current"))
            if voltage_sample is None or current_sample is None:
                diagnostics.append(
                    f"{prefix}: validated voltage/current samples are unavailable; directional evaluation is refused."
                )
                continue
            voltage_channel, voltage_value, voltage_timestamp = voltage_sample
            current_channel, current_value, current_timestamp = current_sample
            if runtime.channels.get(voltage_id) is not voltage_channel or channels.get(voltage_id) is not voltage_channel:
                diagnostics.append(f"{prefix}: configured voltage channel object changed after validation.")
                continue
            if runtime.channels.get(current_id) is not current_channel or channels.get(current_id) is not current_channel:
                diagnostics.append(f"{prefix}: configured current channel object changed after validation.")
                continue
            if voltage_channel is current_channel or voltage_id == current_id:
                diagnostics.append(f"{prefix}: voltage and current must be distinct configured channel identities.")
                continue
            polarization = element.settings.get("directional_polarization")
            if not isinstance(polarization, Mapping) or polarization.get("schema") != 2:
                diagnostics.append(f"{prefix}: explicit persisted schema-2 ANSI 67 directional_polarization is required; legacy phase-only configuration is refused.")
                continue
            current_phase = str(getattr(current_channel.phase, "value", current_channel.phase)).strip().upper()
            voltage_pair = str(getattr(voltage_channel.phase, "value", voltage_channel.phase)).strip().upper()
            if (
                current_phase != polarization.get("current_phase")
                or voltage_pair != polarization.get("voltage_phase_pair")
                or voltage_pair != {"A": "BC", "B": "CA", "C": "AB"}.get(current_phase)
            ):
                diagnostics.append(
                    f"{prefix}: CT phase {current_phase!r} and PT/CVT voltage pair {voltage_pair!r} do not match the persisted ANSI 67 convention."
                )
                continue
            if voltage_timestamp != current_timestamp:
                diagnostics.append(
                    f"{prefix}: voltage/current sample timestamps differ; a coherent phasor evaluation cycle is required."
                )
                continue
            if not isinstance(voltage_value, complex) or not isinstance(current_value, complex):
                diagnostics.append(
                    f"{prefix}: voltage and current must both be complex phasor samples; scalar magnitudes cannot establish phase angle."
                )
                continue
            if abs(voltage_value) == 0.0 or abs(current_value) == 0.0:
                diagnostics.append(
                    f"{prefix}: zero-magnitude voltage/current phasor has no defined phase angle."
                )
                continue
            # Runtime binds validated samples to its own composed identities.
            try:
                directional_snapshots[element.element_id] = runtime.issue_directional_snapshot(
                    capability=self._directional_snapshot_issuance_capability,
                    element_id=element.element_id,
                    voltage_value=voltage_value,
                    current_value=current_value,
                    voltage_channel_id=voltage_id,
                    current_channel_id=current_id,
                    voltage_channel=voltage_channel,
                    current_channel=current_channel,
                    sample_timestamp=voltage_timestamp,
                    sample_timestamp_domain=validated_measurement_snapshots[(element.element_id, "voltage")]["timestamp_domain"],
                    voltage_sample_sequence=validated_measurement_snapshots[(element.element_id, "voltage")]["sample_sequence"],
                    current_sample_sequence=validated_measurement_snapshots[(element.element_id, "current")]["sample_sequence"],
                )
            except (PermissionError, RuntimeError, TypeError, ValueError) as exc:
                diagnostics.append(f"{prefix}: authoritative directional snapshot issuance refused: {exc}")

        if diagnostics:
            # Keep the established atomic fail-closed policy. Classify each
            # enabled element explicitly; never imply that a healthy sibling
            # was evaluated when the cycle was rejected.
            global_diagnostics = tuple(
                message for message in diagnostics if "element=" not in message
            )
            element_outcomes = []
            for element in runtime.configuration.elements:
                if not element.enabled:
                    continue
                marker = f"element={element.element_id!r}"
                element_specific_diagnostics = tuple(
                    message for message in diagnostics if marker in message
                )
                element_diagnostics = element_specific_diagnostics + global_diagnostics
                status = (
                    ProtectionElementCycleStatus.INPUT_INVALID
                    if element_specific_diagnostics
                    else ProtectionElementCycleStatus.READY_NOT_EVALUATED_CYCLE_ABORTED
                )
                directional_markers = (
                    "phase",
                    "timestamps differ",
                    "phasor",
                    "directional snapshot",
                    "zero-magnitude",
                    "voltage and current must be distinct",
                )
                is_directional_coherence_failure = (
                    str(element.function_code).strip().upper() == "67"
                    and any(
                        token in message.lower()
                        for message in element_specific_diagnostics
                        for token in directional_markers
                    )
                )
                element_outcomes.append(ProtectionElementCycleOutcome(
                    element_id=str(element.element_id),
                    relay_id=str(element.relay_id) if getattr(element, "relay_id", None) is not None else None,
                    function_code=str(element.function_code),
                    status=status,
                    diagnostics=element_diagnostics,
                    cycle_abort_reason="Protection cycle rejected before evaluation because one or more input or cycle-integrity diagnostics were present.",
                    project_id=str(project.project_id),
                    activation_generation=int(lifecycle.activation_generation),
                    configuration_revision=int(runtime.configuration.revision),
                    evaluation_time=float(evaluation_time),
                    timestamp_domain=str(evaluation_time_domain),
                    failure_category=(
                        "directional_coherence"
                        if is_directional_coherence_failure
                        else "measurement_input" if element_specific_diagnostics else "cycle_integrity"
                    ),
                ))
            return ProtectionExecutionResult(
                diagnostics=tuple(diagnostics),
                element_cycle_outcomes=tuple(element_outcomes),
                cycle_id=audit_cycle_id,
            )

        # Capture the exact dependency identities that produced this cycle.
        # Incomplete element descriptors remain non-dispatchable; they do not
        # authorize a project-wide fallback to guessed ownership.
        captured_dependency_registry = build_protection_dependency_registry(
            captured_network,
            runtime.configuration,
            channels,
            activation_generation=captured_generation,
            runtime=runtime,
            runtime_channels=runtime.channels,
        )

        def invalidate_rejected_element(message: str, decision: Any) -> None:
            """Remove only the stale element's decision from the Core decision cache."""
            try:
                captured_runtime.system.invalidate_element_decision(
                    decision.element_id,
                    expected_decision=decision,
                )
            except Exception as exc:
                raise StaleProtectionExecutionError(
                    f"{message}; per-element decision-cache invalidation failed: {exc}"
                ) from exc
            raise StaleProtectionDecisionError(message)

        def ensure_current_protection_decision_dependency(
            decision: Any,
            control_decision: Any | None = None,
        ) -> None:
            """Require one decision's dependencies and resolved target to remain unchanged."""
            if captured_dependency_registry.diagnostics:
                raise StaleProtectionExecutionError(
                    "Protection dependency registry contains duplicate or unclassifiable binding identities."
                )
            try:
                cached_element = captured_runtime.system.get_element(str(decision.element_id))
            except (KeyError, LookupError, ValueError):
                raise StaleProtectionDecisionError(
                    f"Protection element {decision.element_id!r} is no longer present in the captured runtime."
                )
            if (
                cached_element.last_decision is not decision
                or not any(
                    cached is decision
                    for cached in captured_runtime.system.last_decisions
                )
            ):
                # A re-entrant cycle may have replaced this decision. Reject
                # the old action without invalidating a newer cached decision.
                raise StaleProtectionDecisionError(
                    f"Protection decision for element {decision.element_id!r} is no longer the current cached decision."
                )
            if str(getattr(cached_element.state, "value", cached_element.state)).upper() == "FAILED":
                invalidate_rejected_element(
                    f"Protection element {decision.element_id!r} entered FAILED state after decision evaluation.",
                    decision,
                )
            try:
                captured_descriptor = captured_dependency_registry.descriptor_for(
                    str(decision.element_id)
                )
            except KeyError:
                invalidate_rejected_element(
                    f"No captured dependency descriptor exists for element {decision.element_id!r}.",
                    decision,
                )
            if not captured_descriptor.complete:
                invalidate_rejected_element(
                    "; ".join(captured_descriptor.diagnostics)
                    or "Captured element dependency descriptor is incomplete.",
                    decision,
                )

            # Measurement samples have a separate freshness contract from
            # equipment/configuration dependencies. A newer or mutated sample
            # supersedes this decision but must not advance equipment revisions
            # or force runtime recomposition.
            for (sample_element_id, input_name), sample_snapshot in validated_measurement_snapshots.items():
                if sample_element_id != str(decision.element_id):
                    continue
                channel_id = sample_snapshot.get("channel_id")
                sample_channel = captured_channel_service.channels.get(channel_id)
                if (
                    sample_channel is None
                    or id(sample_channel) != sample_snapshot.get("channel_identity")
                ):
                    invalidate_rejected_element(
                        f"Validated sample channel for input {input_name!r} is no longer the captured channel object.",
                        decision,
                    )
                try:
                    current_timestamp = float(sample_channel.timestamp)
                    current_validity = sample_channel.validity(current_time=evaluation_time)
                    sample_unchanged = (
                        sample_channel.engineering_value == sample_snapshot.get("raw_value")
                        and current_timestamp == sample_snapshot.get("timestamp")
                        and sample_channel.quality is sample_snapshot.get("quality")
                        and bool(sample_channel.available) is sample_snapshot.get("available")
                        and bool(sample_channel.is_usable) is sample_snapshot.get("usable")
                        and getattr(sample_channel, "sample_sequence", None)
                        == sample_snapshot.get("sample_sequence")
                        and getattr(sample_channel, "timestamp_domain", None)
                        == sample_snapshot.get("timestamp_domain")
                        and getattr(sample_channel, "producer_id", None)
                        == sample_snapshot.get("producer_id")
                        and getattr(sample_channel, "acquisition_frame_id", None)
                        == sample_snapshot.get("acquisition_frame_id")
                        and current_validity is sample_snapshot.get("validity")
                    )
                except (AttributeError, TypeError, ValueError, OverflowError):
                    sample_unchanged = False
                if not sample_unchanged:
                    invalidate_rejected_element(
                        f"Validated measurement sample for input {input_name!r} changed or became invalid after Protection evaluation.",
                        decision,
                    )

            current_lifecycle = self.project_lifecycle
            current_project = current_lifecycle.context
            current_runtime = getattr(self, "protection_runtime", None)
            current_configuration_service = getattr(self, "protection_configuration_service", None)
            current_channel_service = self.measurement_channel_service
            if (
                current_lifecycle.state != "ACTIVE"
                or current_project is None
                or current_project.project_id != captured_dependency_registry.project_id
                or current_lifecycle.activation_generation != captured_dependency_registry.activation_generation
                or current_runtime is None
                or current_runtime.network is not captured_network
                or current_runtime.configuration is not captured_configuration
                or current_configuration_service is not captured_configuration_service
                or current_configuration_service.configuration is not captured_configuration
                or current_channel_service is not captured_channel_service
                or current_channel_service.network is not captured_network
            ):
                raise StaleProtectionExecutionError(
                    "Active project, runtime, configuration, channel registry or activation generation changed."
                )
            current_registry = build_protection_dependency_registry(
                captured_network,
                current_configuration_service.configuration,
                current_channel_service.channels,
                activation_generation=current_lifecycle.activation_generation,
                runtime=current_runtime,
                runtime_channels=current_runtime.channels,
            )
            if current_registry.diagnostics:
                raise StaleProtectionExecutionError(
                    "Current Protection dependency registry contains duplicate or unclassifiable binding identities."
                )
            try:
                current_descriptor = current_registry.descriptor_for(
                    str(decision.element_id)
                )
            except KeyError:
                invalidate_rejected_element(
                    f"Current dependency descriptor is unavailable for element {decision.element_id!r}.",
                    decision,
                )
            if (
                not current_descriptor.complete
                or current_descriptor.fingerprint != captured_descriptor.fingerprint
            ):
                invalidate_rejected_element(
                    "; ".join(current_descriptor.diagnostics)
                    or f"Protection dependencies changed for element {decision.element_id!r}.",
                    decision,
                )
            if control_decision is not None:
                resolved_target_type = str(
                    getattr(control_decision, "target_equipment_type", "")
                ).strip().lower()
                resolved_target_id = str(
                    getattr(control_decision, "target_equipment_id", "")
                ).strip()
                resolved_action_type = str(
                    getattr(
                        getattr(control_decision, "action_type", None),
                        "value",
                        getattr(control_decision, "action_type", ""),
                    )
                ).strip().lower()
                target_dependency_key = f"{resolved_target_type}:{resolved_target_id}"
                if not any(
                    dependency.kind == "action_target"
                    and dependency.identity == target_dependency_key
                    for dependency in captured_descriptor.dependencies
                ):
                    invalidate_rejected_element(
                        "Resolved action target is not part of the persisted Protection element dependency contract.",
                        decision,
                    )
                try:
                    configured_element = captured_configuration.get(str(decision.element_id))
                except KeyError:
                    invalidate_rejected_element(
                        "Resolved action has no active persisted Protection element configuration.",
                        decision,
                    )
                if (
                    configured_element.action_target_type != resolved_target_type
                    or configured_element.action_target_id != resolved_target_id
                    or configured_element.action_type != resolved_action_type
                ):
                    invalidate_rejected_element(
                        "Resolved action target/type differs from the persisted Protection function-to-target mapping.",
                        decision,
                    )

        context_metadata = dict(evaluation_metadata or {})
        context_metadata.update({
            "project_id": project.project_id,
            "activation_generation": lifecycle.activation_generation,
            "evaluation_time_domain": evaluation_time_domain,
        })
        # RelayInput bindings consume these immutable Application-validated
        # samples for this cycle instead of rereading mutable channels while
        # individual protection elements execute.
        snapshots_by_element: dict[str, Mapping[str, Any]] = {
            element.element_id: MappingProxyType({})
            for element in runtime.configuration.elements
            if element.enabled
        }
        for (element_id, input_name), snapshot in validated_measurement_snapshots.items():
            per_element = dict(snapshots_by_element.get(element_id, {}))
            per_element[input_name] = snapshot
            snapshots_by_element[element_id] = MappingProxyType(per_element)
        context_metadata["validated_measurement_snapshots_by_element"] = MappingProxyType(snapshots_by_element)
        context_metadata["validated_measurement_snapshot_authority"] = APPLICATION_MEASUREMENT_SNAPSHOT_AUTHORITY
        context_metadata["directional_snapshot_issuance_capability"] = runtime.snapshot_issuer
        # Only Application-created sealed snapshots authorize ANSI 67. Caller
        # metadata remains ordinary context and cannot supply phasors or provenance.
        for element in runtime.configuration.elements:
            if element.enabled and str(element.function_code).strip().upper() == "67":
                if element.element_id not in directional_snapshots:
                    diagnostic = (
                        f"project={project.project_id!r}, element={element.element_id!r}: "
                        "authoritative directional phasor snapshot is unavailable."
                    )
                    cycle_abort_reason = "Protection cycle rejected because a required directional snapshot is unavailable."
                    outcomes = tuple(
                        ProtectionElementCycleOutcome(
                            element_id=str(candidate.element_id),
                            relay_id=str(candidate.relay_id) if getattr(candidate, "relay_id", None) is not None else None,
                            function_code=str(candidate.function_code),
                            status=(
                                ProtectionElementCycleStatus.INPUT_INVALID
                                if str(candidate.element_id) == str(element.element_id)
                                else ProtectionElementCycleStatus.READY_NOT_EVALUATED_CYCLE_ABORTED
                            ),
                            diagnostics=(diagnostic,) if str(candidate.element_id) == str(element.element_id) else (),
                            cycle_abort_reason=cycle_abort_reason,
                            project_id=str(project.project_id),
                            activation_generation=int(lifecycle.activation_generation),
                            configuration_revision=int(runtime.configuration.revision),
                            evaluation_time=float(evaluation_time),
                            timestamp_domain=str(evaluation_time_domain),
                            failure_category=(
                                "directional_coherence"
                                if str(candidate.element_id) == str(element.element_id)
                                else "cycle_integrity"
                            ),
                        )
                        for candidate in runtime.configuration.elements if candidate.enabled
                    )
                    return ProtectionExecutionResult(
                        diagnostics=(diagnostic,),
                        element_cycle_outcomes=outcomes,
                        cycle_id=audit_cycle_id,
                    )
        if directional_snapshots:
            context_metadata["directional_measurement_snapshots_by_element"] = directional_snapshots
        if network_state is not None and not isinstance(network_state, TopologySnapshot):
            raise TypeError("network_state must be a canonical TopologySnapshot or None.")
        context = ProtectionContext(
            time=evaluation_time,
            timestep=evaluation_timestep,
            event_id=event_id,
            event_type=event_type,
            network_state=network_state,
            supervision=supervision if supervision is not None else {},
            metadata=context_metadata,
        )
        # Materialize once: the same immutable decision batch is consumed by
        # audit, dispatch and per-element outcome correlation.
        decisions = tuple(runtime.system.evaluate(context))
        audit_store = self._protection_execution_audit_store
        if audit_store is not None and audit_cycle_id is not None and audit_error_sink is not None:
            try:
                audit_store.append_decisions(
                    project_id=str(project.project_id),
                    activation_generation=lifecycle.activation_generation,
                    cycle_id=audit_cycle_id,
                    occurred_at=evaluation_time,
                    decisions=tuple(decisions),
                    metadata={
                        "configuration_revision": captured_configuration.revision,
                        "topology_revision": captured_topology_revision,
                    },
                )
            except Exception as exc:
                audit_error_sink.append(
                    f"Protection decision audit write failed: {type(exc).__name__}: {exc}"
                )

        def resolve_persisted_protection_action(decision: Any) -> ControlDecision | None:
            """Resolve only an explicit project-persisted function-to-target mapping."""
            try:
                mapping = active_configuration.get(str(decision.element_id))
            except KeyError:
                return None
            # The mapping is keyed by element identity, but function identity
            # is also part of the persisted protection-action contract. Fail
            # closed if configuration drift or malformed persisted data causes
            # a different function to inherit this target/action.
            decision_function_code = str(decision.function_code).strip().upper()
            configured_function_code = str(mapping.function_code).strip().upper()
            if not decision_function_code or configured_function_code != decision_function_code:
                raise ValueError(
                    f"Protection action mapping function mismatch for element "
                    f"{decision.element_id!r}: decision={decision_function_code!r}, "
                    f"configured={configured_function_code!r}."
                )
            if (
                mapping.action_target_type is None
                or mapping.action_target_id is None
                or mapping.action_type is None
            ):
                return None
            return ControlDecision(
                control_id=f"protection:{mapping.element_id}",
                action_type=ControlActionType(mapping.action_type),
                target_equipment_id=mapping.action_target_id,
                target_equipment_type=mapping.action_target_type,
                reason=decision.reason or f"Protection function {mapping.function_code} requested action.",
                simulation_time=evaluation_time,
                triggered_by=mapping.element_id,
            )

        def observe_protection_command_state(control_decision: Any, command: Command, result: ApplicationResult) -> ProtectionPostconditionVerification:
            """Verify the action-specific postcondition in the captured Core network.

            The result is a Core-state observation, never field-device acknowledgement.
            """
            ensure_current_protection_provenance()
            target_type = str(getattr(control_decision, "target_equipment_type", "")).strip().lower()
            target_id = getattr(control_decision, "target_equipment_id", None)
            action = str(getattr(getattr(control_decision, "action_type", None), "value", getattr(control_decision, "action_type", ""))).strip().lower()
            command_id = str(command.command_id)

            def verification(status: PostconditionStatus, expected: str | None, observed: str | None, diagnostic: str) -> ProtectionPostconditionVerification:
                return ProtectionPostconditionVerification(
                    command_id=command_id,
                    target_equipment_type=target_type or "unknown",
                    target_equipment_id=target_id if isinstance(target_id, str) and target_id else "unknown",
                    action_type=action or "unknown",
                    status=status,
                    expected_state=expected,
                    observed_state=observed,
                    diagnostic=diagnostic,
                    observed_at=evaluation_time,
                    timestamp_domain="protection_evaluation",
                )

            target_types = {
                "breaker": "breaker",
                "switch": "switch",
                "disconnector": "disconnector",
                "fuse": "fuse",
                "motor": "motor",
            }
            core_type = target_types.get(target_type)
            if core_type is None or not isinstance(target_id, str) or not target_id.strip():
                return verification(PostconditionStatus.UNAVAILABLE_UNSUPPORTED, None, None, "unsupported or missing target identity")
            contracts = {
                ("breaker", "open"): ("closed", False),
                ("breaker", "close"): ("closed", True),
                # The Core Breaker model represents the physical switching
                # result of trip() as open (closed=False). This verifies the
                # commanded state change, but deliberately does not claim a
                # separate trip-latched/cause state that the model does not store.
                ("breaker", "trip"): ("closed", False),
                ("breaker", "put_in_service"): ("in_service", True),
                ("breaker", "take_out_of_service"): ("in_service", False),
                ("switch", "open"): ("closed", False),
                ("switch", "close"): ("closed", True),
                ("switch", "put_in_service"): ("in_service", True),
                ("switch", "take_out_of_service"): ("in_service", False),
                ("disconnector", "open"): ("closed", False),
                ("disconnector", "close"): ("closed", True),
                ("disconnector", "put_in_service"): ("in_service", True),
                ("disconnector", "take_out_of_service"): ("in_service", False),
                ("fuse", "blow"): ("blown", True),
                ("fuse", "trip"): ("blown", True),
                ("fuse", "reset"): ("blown", False),
                ("fuse", "put_in_service"): ("in_service", True),
                ("fuse", "take_out_of_service"): ("in_service", False),
                ("motor", "start"): ("running", True),
                ("motor", "stop"): ("running", False),
                ("motor", "put_in_service"): ("in_service", True),
                ("motor", "take_out_of_service"): ("in_service", False),
            }
            contract = contracts.get((target_type, action))
            if contract is None:
                return verification(PostconditionStatus.UNAVAILABLE_UNSUPPORTED, None, None, "no action-specific Core postcondition contract is defined")
            field_name, expected_value = contract
            try:
                equipment = captured_network.get_by_id(core_type, target_id)
            except (KeyError, ValueError):
                equipment = None
            if equipment is None:
                return verification(PostconditionStatus.UNAVAILABLE_UNSUPPORTED, f"{field_name}={expected_value!r}", None, "target not found in the captured active Core network")
            if not hasattr(equipment, field_name):
                return verification(PostconditionStatus.UNAVAILABLE_UNSUPPORTED, f"{field_name}={expected_value!r}", None, f"target model does not expose authoritative field {field_name!r}")
            observed_value = getattr(equipment, field_name)
            if not isinstance(observed_value, bool):
                return verification(PostconditionStatus.UNAVAILABLE_UNSUPPORTED, f"{field_name}={expected_value!r}", f"{field_name}={observed_value!r}", "authoritative postcondition field is not boolean")
            observed_state = f"{field_name}={observed_value!r}"
            expected_state = f"{field_name}={expected_value!r}"
            ensure_current_protection_provenance()
            if observed_value is expected_value:
                return verification(PostconditionStatus.MATCHED, expected_state, observed_state, "authoritative Core state matches the action-specific postcondition")
            return verification(PostconditionStatus.MISMATCHED, expected_state, observed_state, "authoritative Core state does not match the action-specific postcondition")

        def validate_persisted_protection_action(decision: Any) -> ControlDecision | None:
            """Validate the persisted action mapping against captured Core authority.

            Targets are never inferred from relay identity or presentation.
            """
            ensure_current_protection_dispatch_provenance()
            resolved = resolve_persisted_protection_action(decision)
            ensure_current_protection_dispatch_provenance()
            if resolved is None:
                return None
            if not hasattr(resolved, "target_equipment_type") or not hasattr(resolved, "target_equipment_id") or not hasattr(resolved, "action_type"):
                raise TypeError("Persisted protection mapping must resolve to a typed ControlDecision or None.")
            target_type = str(resolved.target_equipment_type).strip().lower()
            target_id = resolved.target_equipment_id
            supported_target_types = {"breaker", "switch", "disconnector", "fuse", "motor"}
            if target_type not in supported_target_types or not isinstance(target_id, str) or not target_id.strip():
                raise ValueError("Persisted protection action has an unsupported target type or empty target identity.")
            try:
                target = captured_network.get_by_id(target_type, target_id)
            except (KeyError, ValueError):
                target = None
            if target is None:
                raise ProtectionTargetUnavailableError(
                    f"target {target_type}:{target_id} does not exist in the captured active Core network"
                )
            return resolved

        def persist_protection_dispatch_intent(
            decision: Any, control_decision: Any, command: Command
        ) -> None:
            if audit_store is None or audit_cycle_id is None or audit_error_sink is None:
                return
            try:
                audit_store.append_dispatch_intent(
                    project_id=str(project.project_id),
                    activation_generation=lifecycle.activation_generation,
                    cycle_id=audit_cycle_id,
                    occurred_at=evaluation_time,
                    decision=decision,
                    control_decision=control_decision,
                    command=command,
                )
            except Exception as exc:
                audit_error_sink.append(
                    f"Protection dispatch-intent audit write failed for "
                    f"command {command.command_id}: {type(exc).__name__}: {exc}"
                )

        if dispatch_enabled:
            execution = ProtectionExecutionService(
                self.control_execution.dispatcher,
                action_resolver=validate_persisted_protection_action,
                pre_dispatch_guard=ensure_current_protection_dispatch_provenance,
                decision_guard=ensure_current_protection_decision_dependency,
                state_observer=observe_protection_command_state,
                dispatch_observer=persist_protection_dispatch_intent,
            )
            execution_result = execution.execute(decisions)
        else:
            # A Study reports the engineering decision but never resolves or
            # dispatches an operational action. Recheck all captured provenance
            # before accepting the detached, non-operating result.
            ensure_current_protection_dispatch_provenance()
            execution_result = ProtectionExecutionResult(
                decisions=decisions,
                diagnostics=tuple(diagnostics),
            )
        decisions_by_element = {str(decision.element_id): decision for decision in decisions}
        action_outcomes_by_element = {
            str(outcome.protection_decision.element_id): outcome
            for outcome in execution_result.outcomes
        }
        element_cycle_outcomes = []
        for element in runtime.configuration.elements:
            if not element.enabled:
                continue
            element_id = str(element.element_id)
            decision = decisions_by_element.get(element_id)
            action_outcome = action_outcomes_by_element.get(element_id)
            element_diagnostics: tuple[str, ...] = ()
            if not dispatch_enabled:
                status = ProtectionElementCycleStatus.STUDY_EVALUATED_NO_DISPATCH
                descriptor = captured_dependency_registry.descriptors.get(element_id)
                if descriptor is not None and not descriptor.complete:
                    element_diagnostics = tuple(descriptor.diagnostics) or (
                        "Protection dependency descriptor is incomplete.",
                    )
                if decision is None and not element_diagnostics:
                    element_diagnostics = (
                        "No ProtectionDecision was produced for this configured element.",
                    )
            elif decision is None:
                status = ProtectionElementCycleStatus.EVALUATED_NO_OPERATION
            elif not decision.actionable:
                status = ProtectionElementCycleStatus.EVALUATED_NO_OPERATION
            elif action_outcome is None:
                status = ProtectionElementCycleStatus.DECISION_PENDING_DISPATCH
            elif action_outcome.status in {
                "application_command_succeeded",
                "command_accepted",
                "core_postcondition_matched",
                "core_postcondition_mismatched",
                "postcondition_unavailable_unsupported",
            }:
                status = ProtectionElementCycleStatus.DISPATCHED
            elif action_outcome.status == "application_command_failed":
                status = ProtectionElementCycleStatus.APPLICATION_COMMAND_FAILED
                element_diagnostics = (action_outcome.diagnostic or action_outcome.status,)
            elif action_outcome.status in {"dispatch_failed_or_indeterminate", "invalid_application_result"}:
                status = ProtectionElementCycleStatus.DISPATCH_FAILED
                element_diagnostics = (action_outcome.diagnostic or action_outcome.status,)
            else:
                status = ProtectionElementCycleStatus.DISPATCH_BLOCKED
                element_diagnostics = (action_outcome.diagnostic or action_outcome.status,)
            if action_outcome is not None and action_outcome.diagnostic and not element_diagnostics:
                element_diagnostics = (action_outcome.diagnostic,)
            element_cycle_outcomes.append(ProtectionElementCycleOutcome(
                element_id=element_id,
                relay_id=str(getattr(element, "relay_id")) if getattr(element, "relay_id", None) is not None else None,
                function_code=str(element.function_code),
                status=status,
                diagnostics=element_diagnostics,
                cycle_abort_reason="not_applicable",
                project_id=str(project.project_id),
                activation_generation=int(lifecycle.activation_generation),
                configuration_revision=int(runtime.configuration.revision),
                evaluation_time=float(evaluation_time),
                timestamp_domain=str(evaluation_time_domain),
                failure_category=(
                    "cycle_integrity" if (
                        not dispatch_enabled
                        and bool(element_diagnostics)
                    )
                    else "application_command" if status is ProtectionElementCycleStatus.APPLICATION_COMMAND_FAILED
                    else "dispatch" if status in {ProtectionElementCycleStatus.DISPATCH_BLOCKED, ProtectionElementCycleStatus.DISPATCH_FAILED}
                    else "none"
                ),
            ))
        return replace(
            execution_result,
            element_cycle_outcomes=tuple(element_cycle_outcomes),
            cycle_id=audit_cycle_id,
        )


    def _evaluate_protection_scenario(
        self,
        *,
        scenario_id: str,
        samples: tuple[Any, ...],
        evaluation_time: float,
        evaluation_timestep: float | None = None,
        event_id: str | None = None,
        event_type: str | None = None,
        supervision: Mapping[str, Any] | None = None,
        evaluation_metadata: Mapping[str, Any] | None = None,
        network_state: TopologySnapshot,
        protection_runtime: Any | None = None,
    ) -> ProtectionExecutionResult:
        """Evaluate one detached study scenario through Application-authorized RelayInput snapshots.

        Scenario values are calculated study quantities, not live sensor
        telemetry. Their snapshot validity is established from complete
        solver/result provenance and binding correlation; sensor quality and
        acquisition timestamps are deliberately not fabricated.
        """
        from core.measurement.protection_scenario_measurement import ProtectionScenarioMeasurementSample
        from core.protection.residual_current import (
            normalize_residual_current_source,
            resolve_residual_current,
            validate_ct_secondary_reference_basis,
        )

        if not isinstance(scenario_id, str) or not scenario_id.strip():
            raise ValueError("scenario_id must be a non-empty string.")
        if not isinstance(samples, (tuple, list)):
            raise TypeError("samples must be a tuple or list of detached scenario measurement samples.")
        if any(not isinstance(item, ProtectionScenarioMeasurementSample) for item in samples):
            raise TypeError("samples must contain only ProtectionScenarioMeasurementSample values.")
        if len({item.binding_id for item in samples}) != len(samples):
            raise ValueError("A scenario may contain only one sample per measurement binding.")
        if isinstance(evaluation_time, bool):
            raise TypeError("evaluation_time must be a finite non-negative number.")
        evaluation_time = float(evaluation_time)
        if not isfinite(evaluation_time) or evaluation_time < 0.0:
            raise ValueError("evaluation_time must be finite and non-negative.")
        if not isinstance(network_state, TopologySnapshot):
            raise TypeError("network_state must be the captured TopologySnapshot for this scenario.")
        if evaluation_metadata is not None and not isinstance(evaluation_metadata, Mapping):
            raise TypeError("evaluation_metadata must be a mapping or None.")

        lifecycle = self.project_lifecycle
        project = lifecycle.context
        service = self.measurement_channel_service
        active_runtime = getattr(self, "protection_runtime", None)
        runtime = active_runtime if protection_runtime is None else protection_runtime
        configuration_service = getattr(self, "protection_configuration_service", None)
        if (
            project is None or not lifecycle.has_project or lifecycle.state != "ACTIVE"
            or runtime is None or configuration_service is None
        ):
            raise RuntimeError("Scenario protection evaluation requires an active project and composed protection runtime.")
        configuration = configuration_service.configuration
        if (
            configuration is None or runtime.configuration is not configuration
            or runtime.network is not lifecycle.network
            or runtime.project_id != project.project_id
            or runtime.activation_generation != lifecycle.activation_generation
            or not runtime.configuration_matches_composition
            or not runtime.equipment_state_matches_composition
        ):
            raise RuntimeError("Scenario protection runtime/configuration provenance is stale.")
        if (
            service.project_id != project.project_id
            or service.activation_generation != lifecycle.activation_generation
            or service.network is not lifecycle.network
        ):
            raise RuntimeError("Scenario measurement-channel authority is stale.")
        if network_state.topology_revision != lifecycle.network.state.topology_revision:
            raise RuntimeError("Scenario topology snapshot does not match the active network revision.")

        channels = service.channels
        runtime_channels = runtime.channels
        captured_scenario_revision = self.revision
        if runtime_channels.keys() != channels.keys() or any(
            runtime_channels[channel_id] is not channel for channel_id, channel in channels.items()
        ):
            raise RuntimeError("Protection runtime retains stale MeasurementChannel objects.")

        diagnostics = list(validate_protection_input_contracts(configuration, channels))
        configuration_service = getattr(self, "protection_configuration_service", None)
        if configuration_service is None or configuration_service.configuration is not configuration:
            diagnostics.append("Scenario Protection configuration service does not own the active runtime configuration.")
        else:
            diagnostics.extend(
                configuration_service.validate_measurement_binding_associations(lifecycle.network)
            )
        samples_by_binding = {item.binding_id: item for item in samples}
        bindings_by_input: dict[tuple[str, str], list[Any]] = {}
        bindings_by_id = {
            binding.binding_id: binding
            for binding in configuration.measurement_bindings
        }
        for binding in configuration.measurement_bindings:
            bindings_by_input.setdefault(
                (binding.protection_element_id, binding.relay_input_id), []
            ).append(binding)

        expected_samples: set[str] = set()
        snapshots_by_element: dict[str, Mapping[str, Any]] = {
            item.element_id: MappingProxyType({})
            for item in configuration.elements if item.enabled
        }
        for element_configuration in configuration.elements:
            if not element_configuration.enabled:
                continue
            element_snapshots: dict[str, Any] = {}
            for input_name, channel_id in element_configuration.input_channel_ids.items():
                key = (element_configuration.element_id, input_name)
                matching_bindings = bindings_by_input.get(key, ())
                prefix = (
                    f"scenario={scenario_id!r}, element={element_configuration.element_id!r}, "
                    f"input={input_name!r}"
                )
                if len(matching_bindings) != 1:
                    diagnostics.append(
                        f"{prefix}: exactly one canonical ProtectionMeasurementBinding is required; "
                        f"found {len(matching_bindings)}."
                    )
                    continue
                binding = matching_bindings[0]
                expected_samples.add(binding.binding_id)
                sample = samples_by_binding.get(binding.binding_id)
                if sample is None:
                    diagnostics.append(f"{prefix}, binding={binding.binding_id!r}: scenario sample is missing.")
                    continue
                channel = channels.get(channel_id)
                if channel is None or runtime_channels.get(channel_id) is not channel:
                    diagnostics.append(f"{prefix}, channel={channel_id!r}: authoritative runtime channel is unavailable.")
                    continue
                source_diagnostic = self._protection_measurement_source_diagnostic(
                    lifecycle.network, channel, prefix
                )
                if source_diagnostic is not None:
                    diagnostics.append(source_diagnostic)
                    continue
                measurement_type = binding.measurement_type.strip().lower()
                expected_signal_type = {"current": "CURRENT", "voltage": "VOLTAGE"}.get(measurement_type)
                if (
                    sample.scenario_id != scenario_id
                    or sample.protection_element_id != element_configuration.element_id
                    or sample.relay_input_id != input_name
                    or sample.binding_id != binding.binding_id
                    or sample.channel_id != channel_id
                    or binding.channel_id != channel_id
                    or sample.instrument_id != binding.instrument_id
                    or expected_signal_type is None
                    or getattr(getattr(channel, "signal_type", None), "value", None) != expected_signal_type
                    or getattr(channel, "source_id", None) != binding.instrument_id
                ):
                    diagnostics.append(f"{prefix}: sample, binding, channel or physical instrument identity does not agree.")
                    continue
                try:
                    active_instrument = lifecycle.network.get_by_identity(binding.instrument_id)
                except (KeyError, TypeError, ValueError):
                    diagnostics.append(f"{prefix}: configured measurement instrument is absent from the active canonical Network.")
                    continue
                if getattr(channel, "source", None) is not active_instrument:
                    diagnostics.append(f"{prefix}: MeasurementChannel does not reference the active canonical instrument object.")
                    continue
                channel_phase = getattr(getattr(channel, "phase", None), "value", None)
                if (
                    sample.phase_or_sequence != binding.phase_or_sequence
                    or sample.phase_or_sequence != channel_phase
                    or sample.quantity_key != binding.result_quantity
                    or str(sample.unit).strip().upper() != str(getattr(channel, "unit", "")).strip().upper()
                ):
                    diagnostics.append(
                        f"{prefix}: phase/sequence, result member or engineering unit does not match the binding/channel."
                    )
                    continue
                provenance = sample.provenance
                try:
                    if measurement_type == "current":
                        source_terminal = getattr(channel, "source_terminal", None)
                        if (
                            source_terminal is None
                            or getattr(source_terminal, "equipment_id", None) != binding.instrument_id
                            or getattr(source_terminal, "terminal_role", None) not in {"S1", "S2"}
                        ):
                            raise ValueError("channel does not originate from the configured CT secondary terminal")
                        active_ratio = float(getattr(active_instrument, "ratio"))
                        active_polarity = getattr(
                            getattr(active_instrument, "polarity", None),
                            "value",
                            getattr(active_instrument, "polarity", None),
                        )
                        expected_ct_direction = {
                            "P1_P2": "P1_TO_P2",
                            "P2_P1": "P2_TO_P1",
                        }.get(active_polarity)
                        if getattr(active_instrument, "TYPE", None) != "CT" or expected_ct_direction is None:
                            raise ValueError("active canonical source is not a CT with supported primary polarity")
                        expected_provenance = {
                            "project_id": project.project_id,
                            "activation_generation": lifecycle.activation_generation,
                            "topology_revision": network_state.topology_revision,
                            "ct_topology_revision": network_state.topology_revision,
                            "ct_id": binding.instrument_id,
                            "branch_id": binding.source_equipment_id,
                            "branch_side": binding.electrical_side.strip().lower(),
                        }
                        if provenance.get("ct_positive_current_direction") != expected_ct_direction:
                            raise ValueError("detached CT polarity provenance does not match the active canonical CT")
                    else:
                        from core.network.voltage_instrument_measurement_association import (
                            VoltageInstrumentMeasurementAssociationResolver,
                        )
                        association = VoltageInstrumentMeasurementAssociationResolver(
                            lifecycle.network
                        ).resolve(active_instrument)
                        if getattr(active_instrument, "TYPE", None) not in {"PT", "CVT"}:
                            raise ValueError("active canonical source is not a PT/CVT")
                        if getattr(active_instrument, "in_service", True) is not True:
                            raise ValueError("active PT/CVT is out of service")
                        if (
                            getattr(channel, "source_terminal", None) != association.secondary_a_terminal_reference
                            or getattr(channel, "secondary_terminal", None) != association.secondary_b_terminal_reference
                        ):
                            raise ValueError("voltage channel secondary terminal pair does not match the active PT/CVT")
                        from core.network import TopologyEndpointReference
                        source_endpoint = binding.source_endpoint_reference
                        if source_endpoint.is_bus:
                            selected_endpoint = TopologyEndpointReference.from_bus(source_endpoint)
                            expected_side = "bus"
                        elif source_endpoint.is_terminal:
                            selected_endpoint = TopologyEndpointReference.from_terminal(source_endpoint)
                            expected_side = (
                                "from" if source_endpoint.terminal_role.upper() == "FROM"
                                else "to" if source_endpoint.terminal_role.upper() == "TO"
                                else "equipment"
                            )
                        else:
                            raise ValueError("voltage binding source endpoint kind is unsupported")
                        if binding.electrical_side.strip().lower() != expected_side:
                            raise ValueError("voltage binding electrical side does not match its configured source endpoint")
                        matching_primary_sides = tuple(
                            side for side, component in {
                                "primary_a": association.primary_a_component,
                                "primary_b": association.primary_b_component,
                            }.items()
                            if selected_endpoint in component
                        )
                        if len(matching_primary_sides) != 1:
                            raise ValueError("voltage binding source endpoint does not resolve to exactly one active PT/CVT primary component")
                        selected_primary_terminal = (
                            association.primary_a_terminal_reference
                            if matching_primary_sides[0] == "primary_a"
                            else association.primary_b_terminal_reference
                        )
                        active_ratio = float(getattr(active_instrument, "voltage_ratio"))
                        expected_provenance = {
                            "project_id": project.project_id,
                            "activation_generation": lifecycle.activation_generation,
                            "topology_revision": network_state.topology_revision,
                            "pt_cvt_id": binding.instrument_id,
                            "primary_terminal_role": selected_primary_terminal.terminal_role,
                            "source_equipment_id": binding.source_equipment_id,
                            "source_endpoint_reference": str(source_endpoint),
                            "electrical_side": binding.electrical_side.strip().lower(),
                            "measurement_phase_pair": binding.phase_or_sequence.strip().upper(),
                        }
                        if provenance.get("pt_cvt_type") != getattr(active_instrument, "TYPE", None):
                            raise ValueError("PT/CVT sample instrument family does not match the active source")
                    if any(provenance.get(name) != value for name, value in expected_provenance.items()):
                        raise ValueError("scenario sample provenance does not match the captured project/topology/binding")
                    ratio = float(provenance.get("instrument_ratio"))
                    if (
                        not isfinite(active_ratio) or active_ratio <= 0.0
                        or not isfinite(ratio) or ratio <= 0.0
                        or abs(active_ratio - binding.instrument_ratio) > max(1e-9, active_ratio * 1e-9)
                        or abs(ratio - binding.instrument_ratio) > max(1e-9, ratio * 1e-9)
                    ):
                        raise ValueError("sample ratio does not match the active canonical instrument and persisted binding")
                    if measurement_type == "current":
                        expected_reference_basis_id = (
                            f"CT_SECONDARY_A:{binding.instrument_id}:{channel_id}:{active_ratio:.12g}"
                        )
                        if sample.reference_basis_id != expected_reference_basis_id:
                            raise ValueError(
                                "CT sample reference basis does not match the active instrument, channel and ratio"
                            )
                except (AttributeError, TypeError, ValueError, OverflowError) as exc:
                    diagnostics.append(f"{prefix}: instrument/channel/sample validation failed: {exc}.")
                    continue
                requirement = input_contract_for(configuration, element_configuration, input_name)
                if requirement is None:
                    diagnostics.append(f"{prefix}: no supported canonical protection input contract is available.")
                    continue
                try:
                    channel_scale = float(getattr(channel, "scale"))
                    channel_polarity = float(getattr(channel, "polarity"))
                    if not isfinite(channel_scale) or not isfinite(channel_polarity):
                        raise ValueError("channel scale/polarity must be finite.")
                    if measurement_type == "voltage":
                        if (
                            provenance.get("channel_scale") != channel_scale
                            or provenance.get("channel_polarity") != channel_polarity
                        ):
                            raise ValueError(
                                "PT/CVT scenario channel scale/polarity changed after phasor capture."
                            )
                        active_instrument_polarity = str(
                            getattr(
                                getattr(active_instrument, "polarity", "NORMAL"),
                                "value",
                                getattr(active_instrument, "polarity", "NORMAL"),
                            )
                        ).strip().upper()
                        active_phase_displacement = float(
                            getattr(active_instrument, "phase_displacement_deg", 0.0)
                        )
                        if (
                            provenance.get("instrument_polarity") != active_instrument_polarity
                            or provenance.get("pt_phase_displacement_deg") != active_phase_displacement
                        ):
                            raise ValueError(
                                "PT/CVT polarity or phase-displacement metadata changed after phasor capture."
                            )
                        expected_reference_basis_id = (
                            f"PT_CVT_SECONDARY_{sample.unit}:{binding.instrument_id}:{channel_id}:"
                            f"{active_ratio:.12g}:{sample.phase_or_sequence}:S{channel_scale:.12g}:"
                            f"P{channel_polarity:+.0f}:I{active_instrument_polarity}"
                        )
                        if sample.reference_basis_id != expected_reference_basis_id:
                            raise ValueError(
                                "PT/CVT sample reference basis does not match the active instrument, channel, ratio and phase basis"
                            )
                    # Relay input contracts use canonical volts/amps even
                    # when the configured physical voltage channel is expressed in kV.
                    normalized_value = normalize_protection_input_unit(
                        sample.value, sample.unit, measurement_type
                    )
                    engineering_value = normalized_value * channel_scale * channel_polarity
                except (AttributeError, TypeError, ValueError, OverflowError) as exc:
                    diagnostics.append(f"{prefix}: channel engineering scale/polarity or unit conversion is invalid: {exc}")
                    continue
                rejected = validate_sample_representation(engineering_value, requirement)
                if rejected is not None:
                    diagnostics.append(f"{prefix}: scenario engineering value violates the protection input contract: {rejected}")
                    continue
                element_snapshots[input_name] = MappingProxyType({
                    "channel_id": channel_id,
                    "channel_identity": id(channel),
                    "value": engineering_value,
                    "source_value": sample.value,
                    "channel_scale": channel_scale,
                    "channel_polarity": channel_polarity,
                    "timestamp": None,
                    # UNKNOWN is intentional: this is a calculated study
                    # quantity, not a GOOD-quality field measurement.
                    "quality": MeasurementQuality.UNKNOWN,
                    "available": True,
                    "usable": True,
                    "validity": MeasurementValidity.VALID,
                    "sample_sequence": None,
                    "sample_origin": "PROTECTION_STUDY_SCENARIO",
                    "scenario_id": scenario_id,
                    "binding_id": binding.binding_id,
                    "reference_basis_id": sample.reference_basis_id,
                    "provenance": provenance,
                })
            if element_configuration.function_code in {"50N", "51N"}:
                residual_configuration = element_configuration.residual_current_input
                if residual_configuration is None:
                    diagnostics.append(
                        f"scenario={scenario_id!r}, element={element_configuration.element_id!r}: explicit residual-current configuration is missing."
                    )
                else:
                    expected_sources = (
                        dict(residual_configuration.phase_binding_ids or {})
                        if residual_configuration.mode == "THREE_PHASE_SUM"
                        else {"N": residual_configuration.direct_binding_id}
                    )
                    normalized_sources = {}
                    source_instrument_ids: set[str] = set()
                    three_phase_terminal_identity: tuple[str, str] | None = None
                    for phase, binding_id in expected_sources.items():
                        prefix = (
                            f"scenario={scenario_id!r}, element={element_configuration.element_id!r}, "
                            f"residual_source={phase!r}, binding={binding_id!r}"
                        )
                        binding = bindings_by_id.get(binding_id)
                        expected_samples.add(binding_id)
                        if binding is None:
                            diagnostics.append(f"{prefix}: configured residual source binding is absent from the project configuration aggregate.")
                            continue
                        sample = samples_by_binding.get(binding_id)
                        if sample is None:
                            diagnostics.append(f"{prefix}: detached scenario sample is missing.")
                            continue
                        channel = channels.get(binding.channel_id)
                        if channel is None or runtime_channels.get(binding.channel_id) is not channel:
                            diagnostics.append(f"{prefix}: authoritative physical MeasurementChannel is unavailable.")
                            continue
                        if (
                            not binding.source_endpoint_reference.is_terminal
                            or binding.source_endpoint_reference.object_id != binding.source_equipment_id
                            or binding.protection_element_id != element_configuration.element_id
                            or binding.relay_input_id != "residual_current"
                            or sample.protection_element_id != element_configuration.element_id
                            or sample.relay_input_id != "residual_current"
                            or sample.binding_id != binding_id
                            or sample.channel_id != binding.channel_id
                            or sample.instrument_id != binding.instrument_id
                            or binding.measurement_type.strip().lower() != "current"
                            or getattr(getattr(channel, "signal_type", None), "value", None) != "CURRENT"
                            or getattr(channel, "source_id", None) != binding.instrument_id
                        ):
                            diagnostics.append(f"{prefix}: residual source, binding, sample, channel or CT identity does not agree.")
                            continue
                        sample_phase = sample.phase_or_sequence.strip().upper()
                        sample_phase_valid = (
                            sample_phase == phase
                            or (
                                residual_configuration.mode == "CBCT"
                                and sample_phase == "RESIDUAL"
                            )
                        )
                        if (
                            binding.phase_or_sequence.strip().upper() != phase
                            or not sample_phase_valid
                            or getattr(getattr(channel, "phase", None), "value", None) != phase
                            or sample.quantity_key != binding.result_quantity
                            or sample.unit != "A"
                            or getattr(channel, "unit", None) != "A"
                        ):
                            diagnostics.append(f"{prefix}: source phase/sequence, result member or ampere unit is inconsistent.")
                            continue
                        source_terminal = getattr(channel, "source_terminal", None)
                        if (
                            source_terminal is None
                            or getattr(source_terminal, "equipment_id", None) != binding.instrument_id
                            or getattr(source_terminal, "terminal_role", None) not in {"S1", "S2"}
                        ):
                            diagnostics.append(f"{prefix}: channel is not sourced from the configured CT secondary terminal.")
                            continue
                        try:
                            active_instrument = lifecycle.network.get_by_identity(binding.instrument_id)
                        except (KeyError, TypeError, ValueError):
                            diagnostics.append(f"{prefix}: configured CT is absent from the active canonical Network.")
                            continue
                        if (
                            getattr(active_instrument, "TYPE", None) != "CT"
                            or getattr(channel, "source", None) is not active_instrument
                            or getattr(active_instrument, "in_service", True) is not True
                        ):
                            diagnostics.append(f"{prefix}: active source is not an in-service canonical CT referenced by the channel.")
                            continue
                        source_instrument_ids.add(binding.instrument_id)
                        provenance = sample.provenance
                        if (
                            provenance.get("terminal_current_reference_direction") != "INTO_EQUIPMENT"
                            or provenance.get("current_units") != "per_unit"
                        ):
                            diagnostics.append(f"{prefix}: source sample lacks the required terminal-current reference direction or per-unit provenance.")
                            continue
                        try:
                            active_ratio = float(active_instrument.ratio)
                            channel_scale = float(channel.scale)
                            channel_polarity = float(channel.polarity)
                        except (AttributeError, TypeError, ValueError, OverflowError):
                            active_ratio = channel_scale = channel_polarity = float("nan")
                        if (
                            not isfinite(active_ratio) or active_ratio <= 0.0
                            or abs(active_ratio - binding.instrument_ratio) > max(1e-9, active_ratio * 1e-9)
                            or not isfinite(channel_scale) or not isfinite(channel_polarity)
                        ):
                            diagnostics.append(f"{prefix}: active CT ratio or channel scale/polarity is invalid or stale.")
                            continue
                        try:
                            validate_ct_secondary_reference_basis(
                                sample,
                                instrument_id=binding.instrument_id,
                                channel_id=channel.id,
                                instrument_ratio=active_ratio,
                            )
                        except (TypeError, ValueError, OverflowError) as exc:
                            diagnostics.append(f"{prefix}: {exc}")
                            continue
                        expected_source_provenance = {
                            "project_id": project.project_id,
                            "activation_generation": lifecycle.activation_generation,
                            "topology_revision": network_state.topology_revision,
                            "ct_topology_revision": network_state.topology_revision,
                            "ct_id": binding.instrument_id,
                            "equipment_id": binding.source_equipment_id,
                            "equipment_terminal_role": binding.source_endpoint_reference.terminal_role,
                            "instrument_ratio": binding.instrument_ratio,
                            "measurement_point_id": residual_configuration.measurement_point_id,
                        }
                        if provenance.get("ct_primary_side") not in {"P1_SIDE", "P2_SIDE"}:
                            diagnostics.append(f"{prefix}: CT association provenance does not identify exactly one primary side.")
                            continue
                        if any(provenance.get(key) != value for key, value in expected_source_provenance.items()):
                            diagnostics.append(f"{prefix}: CT terminal sample provenance does not match the active project, topology, binding or measurement point.")
                            continue
                        if residual_configuration.mode == "THREE_PHASE_SUM":
                            terminal_identity = (
                                str(provenance.get("equipment_id")),
                                str(provenance.get("equipment_terminal_role")),
                            )
                            if three_phase_terminal_identity is None:
                                three_phase_terminal_identity = terminal_identity
                            elif terminal_identity != three_phase_terminal_identity:
                                diagnostics.append(
                                    f"{prefix}: A/B/C residual sources do not monitor the same canonical equipment terminal."
                                )
                                continue
                        if residual_configuration.mode in {"NEUTRAL_CT", "CBCT"}:
                            expected_direct_phase = "N" if residual_configuration.mode == "NEUTRAL_CT" else "RESIDUAL"
                            if (
                                binding.metadata.get("residual_source_mode") != residual_configuration.mode
                                or provenance.get("residual_source_mode") != residual_configuration.mode
                                or phase != "N"
                                or sample_phase != expected_direct_phase
                            ):
                                diagnostics.append(f"{prefix}: direct Neutral CT/CBCT sample must declare its configured mode and correct derived phase.")
                                continue
                        elif binding.metadata.get("residual_source_mode") is not None:
                            diagnostics.append(f"{prefix}: three-phase sum source cannot declare a direct neutral/CBCT mode.")
                            continue
                        expected_direction = {
                            "P1_P2": "P1_TO_P2",
                            "P2_P1": "P2_TO_P1",
                        }.get(getattr(getattr(active_instrument, "polarity", None), "value", getattr(active_instrument, "polarity", None)))
                        if expected_direction is None or provenance.get("ct_positive_current_direction") != expected_direction:
                            diagnostics.append(f"{prefix}: CT physical polarity provenance does not match the active CT.")
                            continue
                        normalized_sources[binding_id] = normalize_residual_current_source(
                            sample,
                            measurement_point_id=residual_configuration.measurement_point_id,
                            instrument_ratio=active_ratio,
                            channel_scale=channel_scale,
                            channel_polarity=channel_polarity,
                        )
                    if residual_configuration.mode == "THREE_PHASE_SUM" and len(source_instrument_ids) != 3:
                        diagnostics.append(
                            f"scenario={scenario_id!r}, element={element_configuration.element_id!r}: A/B/C residual summation requires three distinct in-service CT instruments."
                        )
                    if len(normalized_sources) == len(expected_sources) and (
                        residual_configuration.mode != "THREE_PHASE_SUM" or len(source_instrument_ids) == 3
                    ):
                        try:
                            residual_sample = resolve_residual_current(
                                residual_configuration,
                                normalized_sources,
                            )
                            relay_input = runtime.system.get_element(
                                element_configuration.element_id
                            ).function.get_input("residual_current")
                            derived_source = relay_input.channel
                            element_snapshots["residual_current"] = MappingProxyType({
                                "channel_id": derived_source.id,
                                "channel_identity": id(derived_source),
                                "input_kind": "DERIVED_RESIDUAL_CURRENT",
                                "value": residual_sample.value,
                                "source_value": residual_sample.value,
                                "timestamp": None,
                                "quality": MeasurementQuality.UNKNOWN,
                                "available": True,
                                "usable": True,
                                "validity": MeasurementValidity.VALID,
                                "sample_sequence": None,
                                "sample_origin": "PROTECTION_STUDY_SCENARIO",
                                "scenario_id": scenario_id,
                                "binding_id": None,
                                "source_binding_ids": residual_sample.source_binding_ids,
                                "source_mode": residual_sample.source_mode,
                                "measurement_point_id": residual_sample.measurement_point_id,
                                "reference_basis_id": residual_sample.reference_basis_id,
                                "provenance": MappingProxyType({
                                    "project_id": project.project_id,
                                    "activation_generation": lifecycle.activation_generation,
                                    "topology_revision": residual_sample.topology_revision,
                                    "scenario_id": scenario_id,
                                    "measurement_point_id": residual_sample.measurement_point_id,
                                    "source_mode": residual_sample.source_mode,
                                    "source_binding_ids": residual_sample.source_binding_ids,
                                    "reference_basis_id": residual_sample.reference_basis_id,
                                    "primary_current_basis": "PRIMARY_AMPS",
                                }),
                            })
                        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
                            diagnostics.append(
                                f"scenario={scenario_id!r}, element={element_configuration.element_id!r}: residual-current composition failed closed: {exc}"
                            )
            snapshots_by_element[element_configuration.element_id] = MappingProxyType(element_snapshots)

        unexpected = set(samples_by_binding) - expected_samples
        if unexpected:
            diagnostics.append(
                "Scenario supplied samples for bindings that are not required by enabled protection inputs: "
                + ", ".join(sorted(unexpected))
            )
        if diagnostics:
            return ProtectionExecutionResult(diagnostics=tuple(diagnostics))

        context_metadata = dict(evaluation_metadata or {})
        context_metadata.update({
            "project_id": project.project_id,
            "activation_generation": lifecycle.activation_generation,
            "study_type": "protection",
            "scenario_id": scenario_id,
            "scenario_measurement_snapshot_kind": "CALCULATED_FAULT_SCENARIO",
            "validated_measurement_snapshots_by_element": MappingProxyType(snapshots_by_element),
            "validated_measurement_snapshot_authority": APPLICATION_MEASUREMENT_SNAPSHOT_AUTHORITY,
        })
        context = ProtectionContext(
            time=evaluation_time,
            timestep=evaluation_timestep,
            event_id=event_id,
            event_type=event_type,
            network_state=network_state,
            supervision=supervision if supervision is not None else {},
            metadata=context_metadata,
        )
        decisions = tuple(runtime.system.evaluate(context))
        # Capture the validated snapshots presented to each relay input.
        # This records evidence availability, not causal reads by relay code.
        enriched_decisions = []
        for decision in decisions:
            element_snapshots = snapshots_by_element.get(
                str(decision.element_id), {}
            )
            input_evidence = {}
            for input_name, snapshot in element_snapshots.items():
                source_binding_ids = tuple(
                    snapshot.get("source_binding_ids", ()) or ()
                )
                direct_binding_id = snapshot.get("binding_id")
                binding_ids = source_binding_ids or (
                    (direct_binding_id,) if direct_binding_id else ()
                )
                source_samples = tuple(
                    samples_by_binding[binding_id]
                    for binding_id in binding_ids
                    if binding_id in samples_by_binding
                )
                sample_units = tuple(sample.unit for sample in source_samples)
                presented_unit = (
                    "A" if snapshot.get("input_kind") == "DERIVED_RESIDUAL_CURRENT"
                    else (
                        "V" if sample_units and sample_units[0] in {"V", "kV"}
                        else "A" if sample_units
                        else None
                    )
                )
                input_evidence[str(input_name)] = MappingProxyType({
                    "scenario_id": scenario_id,
                    "relay_input_id": str(input_name),
                    "input_kind": snapshot.get(
                        "input_kind", "DIRECT_MEASUREMENT"
                    ),
                    "binding_ids": binding_ids,
                    "channel_ids": tuple(
                        sample.channel_id for sample in source_samples
                    ),
                    "instrument_ids": tuple(
                        sample.instrument_id for sample in source_samples
                    ),
                    "quantity_keys": tuple(
                        sample.quantity_key for sample in source_samples
                    ),
                    "phase_or_sequences": tuple(
                        sample.phase_or_sequence for sample in source_samples
                    ),
                    "sample_values": tuple(
                        sample.value for sample in source_samples
                    ),
                    "sample_units": sample_units,
                    "source_sample_count": len(source_samples),
                    "source_binding_count": len(binding_ids),
                    "sample_provenance": tuple(
                        MappingProxyType(dict(sample.provenance))
                        for sample in source_samples
                    ),
                    # Derived residual-current inputs (including CBCT and
                    # three-phase sums) must retain their own derivation
                    # provenance in addition to the individual CT samples.
                    "presented_value": snapshot.get("value"),
                    "presented_provenance": MappingProxyType(
                        dict(snapshot.get("provenance", {}) or {})
                    ),
                    "presented_value_unit": presented_unit,
                    "presented_reference_basis_id": snapshot.get(
                        "reference_basis_id"
                    ),
                    "source_mode": snapshot.get("source_mode"),
                    "measurement_point_id": snapshot.get(
                        "measurement_point_id"
                    ),
                    "project_id": project.project_id,
                    "activation_generation": lifecycle.activation_generation,
                    "topology_revision": network_state.topology_revision,
                })

            decision_metadata = dict(decision.metadata)
            decision_metadata["scenario_input_evidence"] = MappingProxyType(
                input_evidence
            )
            decision_metadata["scenario_input_evidence_scope"] = (
                "VALIDATED_INPUT_SNAPSHOTS_PRESENTED_TO_RELAY"
            )
            enriched_decisions.append(
                replace(
                    decision,
                    metadata=MappingProxyType(decision_metadata),
                )
            )
        decisions = tuple(enriched_decisions)
        current_lifecycle = self.project_lifecycle
        current_channels = self.measurement_channel_service
        current_channel_mapping = current_channels.channels
        if (
            current_lifecycle.state != "ACTIVE"
            or current_lifecycle.context is not project
            or current_lifecycle.network is not lifecycle.network
            or current_lifecycle.activation_generation != lifecycle.activation_generation
            or getattr(self, "protection_runtime", None) is not active_runtime
            or (protection_runtime is None and active_runtime is not runtime)
            or configuration_service.configuration is not configuration
            or not runtime.configuration_matches_composition
            or not runtime.equipment_state_matches_composition
            or current_channels is not service
            or current_channels.project_id != project.project_id
            or current_channels.activation_generation != current_lifecycle.activation_generation
            or current_channels.network is not current_lifecycle.network
            or current_channel_mapping.keys() != channels.keys()
            or any(current_channel_mapping[channel_id] is not channel for channel_id, channel in channels.items())
            or self.revision.instrumentation_revision != captured_scenario_revision.instrumentation_revision
            or self.revision.protection_equipment_revision != captured_scenario_revision.protection_equipment_revision
            or self.revision.protection_configuration_revision != captured_scenario_revision.protection_configuration_revision
            or network_state.topology_revision != current_lifecycle.network.state.topology_revision
        ):
            raise StaleProtectionExecutionError(
                "Project, topology, protection runtime/configuration, equipment revisions or measurement authority changed during scenario evaluation."
            )
        return ProtectionExecutionResult(decisions=decisions)

    def _ensure_active(self) -> None:
        """Reject new work once this Application has begun disposal."""
        if self._shutdown_in_progress or self._shutdown_complete:
            raise RuntimeError("Application has been shut down and cannot accept new work.")

    def _register_sld_handlers(self, service: SLDService) -> None:
        handlers = dict(SLDCommandHandlers(service).handlers())
        for command_type, handler in handlers.items():
            self._command_manager.register_handler(command_type, handler)
        self._sld_handler_bindings.update(handlers)

    def attach_project_lifecycle(
        self,
        service: ProjectLifecycleService,
        *,
        measurement_activation_managed_by_project_state: bool = False,
    ) -> None:
        """Attach lifecycle services without duplicating composition-root activation.

        Set measurement_activation_managed_by_project_state when the supplied
        ProjectLifecycleService already has a project-state activator that
        activates MeasurementChannelService in the required dependency order.
        """
        if not isinstance(service, ProjectLifecycleService):
            raise TypeError("service must be a ProjectLifecycleService.")
        if not isinstance(measurement_activation_managed_by_project_state, bool):
            raise TypeError("measurement_activation_managed_by_project_state must be boolean.")
        self._ensure_active()
        if self._project_lifecycle is not None and self._project_lifecycle is not service: raise RuntimeError("Application project lifecycle is already configured.")
        if self._lifecycle_callbacks_attached and self._project_lifecycle is service:
            return
        self._project_lifecycle = service
        self._study_service.set_solver_composition_factory(
            lambda execution_context: StudySolverComposition(
                self._solver_provider_registry,
                scope=StudySolverScope(execution_context.project_id, execution_context.activation_generation),
                active_scope_provider=lambda: (
                    (service.context.project_id, service.activation_generation)
                    if service.context is not None and service.has_project and service.state == "ACTIVE"
                    else None
                ),
            )
        )
        self._multi_plugin_solver_orchestrator.bind_project_scope_provider(
            lambda: (
                service.context.project_id,
                service.activation_generation,
            )
            if service.context is not None and service.has_project and service.state == "ACTIVE"
            else (_ for _ in ()).throw(
                RuntimeError("Solver instances require an active Application project.")
            )
        )
        self._simulation_session_service = SimulationSessionService(
            self._multi_plugin_solver_orchestrator,
            lambda: (
                service.context.project_id,
                service.activation_generation,
                self.revision,
            )
            if service.context is not None and service.has_project and service.state == "ACTIVE"
            else (_ for _ in ()).throw(
                RuntimeError("Simulation sessions require an active Application project.")
            ),
        )

        def activate_configuration_reviews(context: ProjectContext | None, loaded: Any, network: Any, generation: int):
            previous = self._configuration_reviews
            candidate_records = (
                tuple(loaded.configuration_reviews)
                if context is not None and loaded is not None
                else ()
            )
            if context is None and candidate_records:
                raise ValueError("An empty project activation cannot carry configuration review records.")
            if context is not None and any(
                record.project_id != context.project_id for record in candidate_records
            ):
                raise ValueError("Configuration review register does not belong to the candidate project.")
            candidate = {record.element_id: record for record in candidate_records}
            if len(candidate) != len(candidate_records):
                raise ValueError("Configuration review register contains duplicate element identities.")
            self._configuration_reviews = candidate

            def rollback() -> None:
                self._configuration_reviews = previous

            return rollback

        # Mark ownership before the first registration so shutdown can detach
        # a partially attached composition if a later registration fails.
        self._lifecycle_callbacks_attached = True
        service.compose_project_state_activator(
            activate_configuration_reviews,
            owner=self._lifecycle_callback_owner,
        )

        if self._measurement_lifecycle_service is not service and self._measurement_channel_service is not None:
            measurement_service = self._measurement_channel_service
            if not measurement_activation_managed_by_project_state:
                def activate_measurement_channels(context: ProjectContext | None, loaded: Any, network: Any, generation: int):
                    definitions = loaded.measurement_definitions if context is not None and loaded is not None else ()
                    return measurement_service.activate(context, network, definitions, generation)

                service.compose_project_state_activator(
                    activate_measurement_channels,
                    owner=self._lifecycle_callback_owner,
                )
            measurement_service.bind_sample_published_handler(
                self._on_measurement_sample_published
            )
            self._measurement_lifecycle_service = service
        if self._sld_service is not None:
            service.configure_presentation_activator(
                lambda context, presentation: self._bind_sld_transactionally(self._sld_service, presentation, context),
                owner=self._lifecycle_callback_owner,
            )
            service.configure_post_network_activator(
                lambda context, loaded, network, generation: self._reconcile_sld_after_network_activation(network),
                mode=self.POST_NETWORK_ACTIVATION_READ_ONLY_AUDIT,
                owner=self._lifecycle_callback_owner,
            )
    def configure_project_presentation(self, *, presentation: Any, serializer: Any, deserializer: Any) -> None:
        self._ensure_active()
        self.project_lifecycle.configure_presentation(presentation=presentation, serializer=serializer, deserializer=deserializer)
        if self._sld_service is not None:
            self.project_lifecycle.configure_presentation_activator(
                lambda context, value: self._bind_sld_transactionally(self._sld_service, value, context),
                owner=self._lifecycle_callback_owner,
            )

    def configure_project_presentation_contract(self, *, factory: Any, serializer: Any, deserializer: Any) -> None:
        self._ensure_active()
        self.project_lifecycle.configure_presentation_contract(factory=factory, serializer=serializer, deserializer=deserializer)

    def configure_presentation_activator(self, activator: Any) -> None:
        self._ensure_active()
        if not callable(activator): raise TypeError("activator must be callable.")
        if self._sld_service is None:
            self.project_lifecycle.configure_presentation_activator(
                activator, owner=self._lifecycle_callback_owner
            )
            return
        sld_service = self._sld_service

        def composite(context: ProjectContext | None, value: Any | None):
            sld_rollback = self._bind_sld_transactionally(sld_service, value, context)
            try:
                workspace_rollback = activator(context, value)
            except BaseException:
                sld_rollback()
                raise

            def rollback() -> None:
                try:
                    if workspace_rollback is not None:
                        workspace_rollback()
                finally:
                    sld_rollback()

            return rollback

        self.project_lifecycle.configure_presentation_activator(
            composite, owner=self._lifecycle_callback_owner
        )

    @property
    def sld_activation_diagnostics(self) -> tuple[dict[str, Any], ...]:
        """Return the latest read-only SLD/Core activation audit diagnostics."""
        return self._sld_activation_diagnostics

    def _reconcile_sld_after_network_activation(self, network: Any) -> Any:
        """Audit SLD/Core projection consistency after activation without mutation.

        The historical method name is retained for compatibility with the
        lifecycle callback, but activation is strictly read-only. Persistent
        reconciliation remains an explicit Application-controlled operation.
        """
        if self._sld_service is None or not self._sld_service.is_bound:
            self._sld_activation_diagnostics = ()
            return None
        diagnostics = self._sld_service.audit_simple_wire_projection(network)
        self._sld_activation_diagnostics = tuple(dict(item) for item in diagnostics)
        return None

    def _bind_sld_transactionally(
        self,
        service: SLDService,
        value: Any,
        context: ProjectContext | None = None,
    ) -> Any:
        previous = service.document if service.is_bound else None
        if value is None:
            service.detach_document()
            return lambda: service.detach_document() if service.is_bound else None

        service.bind_document(value)

        def rollback() -> None:
            if previous is None:
                service.detach_document()
            else:
                service.bind_document(previous)
        return rollback

    def attach_sld_service(self, service: SLDService) -> None:
        self._ensure_active()
        if not isinstance(service, SLDService): raise TypeError("service must be an SLDService.")
        if self._sld_service is not None and self._sld_service is not service: raise RuntimeError("Application SLD service is already configured.")
        self._sld_service = service
        service.attach_application(self)
        self._command_manager.set_pre_commit_hook(self._coordinate_pre_commit)
        if self._project_lifecycle is not None:
            self._project_lifecycle.configure_presentation_activator(
                lambda context, value: self._bind_sld_transactionally(service, value, context)
            )
            self._project_lifecycle.configure_post_network_activator(
                lambda context, loaded, network, generation: self._reconcile_sld_after_network_activation(network),
                mode=self.POST_NETWORK_ACTIVATION_READ_ONLY_AUDIT,
            )
        self._register_sld_handlers(service)
        presentation = self.presentation if self._project_lifecycle is not None else None
        if presentation is not None: service.bind_document(presentation)

    @staticmethod
    def _coerce_transition_decision(decision: ProjectTransitionDecision | str | None) -> ProjectTransitionDecision | None:
        if decision is None: return None
        if isinstance(decision, ProjectTransitionDecision): return decision
        if isinstance(decision, str):
            try: return ProjectTransitionDecision(decision.strip().lower())
            except ValueError as exc: raise ValueError(f"Unsupported project transition decision: {decision!r}") from exc
        raise TypeError("decision must be ProjectTransitionDecision, string, or None.")

    def _prepare_project_transition(
        self,
        decision: ProjectTransitionDecision | str | None,
        *,
        discard_before_transition: bool = True,
    ) -> bool:
        normalized = self._coerce_transition_decision(decision)
        # An explicit cancellation is authoritative even when the current
        # project is clean. Do not let the clean-state fast path silently
        # turn CANCEL into permission to replace or close the project.
        if normalized is ProjectTransitionDecision.CANCEL:
            return False
        if not self.is_dirty and not self._has_persistent_workspace_changes():
            return True
        if normalized is None:
            raise ProjectTransitionRequired(
                "The active project is dirty; the transition requires SAVE, DISCARD, or CANCEL."
            )
        if normalized is ProjectTransitionDecision.SAVE:
            self.save_project()
            if self.is_dirty or self._has_persistent_workspace_changes():
                raise RuntimeError(
                    "Project save completed but persistent project or workspace content remains dirty; transition aborted."
                )
            return True
        if normalized is ProjectTransitionDecision.DISCARD:
            # Replacement/close transitions discard by replacing the outgoing
            # state transactionally. Reloading the persisted package first
            # would mutate the outgoing project before the replacement commits.
            if discard_before_transition:
                self._run_project_transition(self.project_lifecycle.discard_project_changes)
            return True
        raise RuntimeError(f"Unhandled transition decision: {normalized!r}")

    def _fence_control_execution_for_lifecycle(self, reason: str) -> None:
        """Cancel queued/in-flight Control work before changing project identity."""
        self._control_scheduler_cancel.set()
        self._control_manual_cancel.set()
        self._control_scheduler_pause_requested.clear()
        with self._execution_lock:
            self._control_runtime_generation += 1
            self._control_scheduler_state = "stopped"
            self._control_scheduler_next_due = None
            self._control_scheduler_remaining = 0.0
            self._control_scheduler_scope = None
            self._control_scheduler_error = reason
            # Preserve Future handles so the UI can collect final outcomes.
            # The worker owns this flag and clears it in its finally block.

    def _retry_project_scope_cleanup(self) -> None:
        """Retry disposal of outgoing-project solver resources before another activation."""
        if not self._project_scope_cleanup_pending:
            return
        session = self._simulation_session_service
        if session is None:
            self._project_scope_cleanup_pending = False
            return
        # MultiPluginSolverOrchestrator.close() retains failed instances and
        # removes successfully closed instances, so this retry is idempotent
        # with respect to already-released providers.
        self._multi_plugin_solver_orchestrator.close()
        session.prepare_for_new_project()
        self._project_scope_cleanup_pending = False

    def _run_project_transition(self, transition: Any, *, preserve_merge_dirty_state: bool = False, merge_topology_revision: int | None = None) -> Any:
        """Serialize lifecycle activation against all scheduled and manual Control work."""
        with self._execution_lock:
            return self._run_project_transition_locked(transition, preserve_merge_dirty_state=preserve_merge_dirty_state, merge_topology_revision=merge_topology_revision)

    def _run_project_transition_locked(self, transition: Any, *, preserve_merge_dirty_state: bool = False, merge_topology_revision: int | None = None) -> Any:
        """Coordinate revision/validation state around one lifecycle activation transaction."""
        if not callable(transition):
            raise TypeError("transition must be callable.")
        # Do not advance to another project while disposal from the previous
        # committed activation is still pending.
        self._retry_project_scope_cleanup()
        self._fence_control_execution_for_lifecycle(
            "Control execution stopped because the active project is transitioning."
        )
        revision_state = self._revision_service.snapshot_state()
        try:
            result = transition()
        except BaseException as transition_failure:
            self._revision_service.restore_state(revision_state)
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            metadata = {
                "operation": getattr(transition, "__name__", type(transition).__name__),
                "project_id": context.project_id if context is not None else None,
                "activation_generation": lifecycle.activation_generation,
                "lifecycle_state": lifecycle.state,
                "rollback_complete": lifecycle.state != "ROLLBACK_FAILED",
                "failure_type": type(transition_failure).__name__,
                "semantic_scope": "APPLICATION_PROJECT_TRANSITION",
            }
            try:
                self._event_bus.publish(ProjectTransitionFailed(metadata=metadata))
            except BaseException:
                # Failure notification must never replace the original transition error.
                pass
            raise

        # Lifecycle activation has committed. Solver instances belong to the
        # outgoing project activation and must be closed before another project
        # can register providers or advance a session under the new identity.
        transition_error: Exception | None = None
        session = self._simulation_session_service
        if session is not None:
            session.invalidate("Project activation changed; invalidating the outgoing solver session.")
            self._project_scope_cleanup_pending = True
            try:
                self._multi_plugin_solver_orchestrator.close()
                session.prepare_for_new_project()
                self._project_scope_cleanup_pending = False
            except Exception as exc:
                # The project transition is already committed. Keep the
                # outgoing solver disposal obligation explicit and retryable;
                # the next activation is blocked until it is discharged.
                transition_error = exc

        # The outgoing project's history must never be replayed against the newly authoritative network.
        # A history-clear failure must not skip revision/validation cleanup:
        # the lifecycle transition has already committed and cannot be rolled
        # back by this coordinator.
        try:
            self._command_manager.clear_history()
        except Exception as exc:
            if transition_error is None:
                transition_error = exc

        if preserve_merge_dirty_state:
            if isinstance(merge_topology_revision, bool) or not isinstance(merge_topology_revision, int) or merge_topology_revision < 0:
                raise RuntimeError("Merge topology revision must be validated before project activation.")
            self._revision_service.initialize_after_project_merge(topology_revision=merge_topology_revision)
        else:
            self._revision_service.reset_for_project()
        if self._validation_service is not None:
            self._validation_service.invalidate()
            try:
                self._event_bus.publish(
                    ValidationChanged(
                        metadata={
                            "valid": False,
                            "invalidated": True,
                            "reason": "project_transition",
                            **self._project_scope_metadata(),
                        }
                    )
                )
            except Exception as exc:
                # Preserve the first failure while still completing all
                # mandatory post-activation state reconciliation.
                if transition_error is None:
                    transition_error = exc

        if transition_error is not None:
            raise transition_error
        return result

    def discard_project_changes(self) -> ProjectContext:
        """Discard active-project changes through the existing lifecycle transaction."""
        self._ensure_active()
        self._study_service.ensure_no_active_studies()
        return self._run_project_transition(self.project_lifecycle.discard_project_changes)

    def new_project(
        self,
        name: str = "Untitled Project",
        *,
        project_id: str | None = None,
        decision: ProjectTransitionDecision | str | None = None,
    ) -> ProjectContext:
        self._ensure_active()
        self._study_service.ensure_no_active_studies()
        if not self._prepare_project_transition(decision, discard_before_transition=False):
            current = self.project_lifecycle.context
            if current is None: raise RuntimeError("Cancel cannot leave the Application without an active project.")
            return current
        context = self._run_project_transition(
            lambda: self.project_lifecycle.new_project(name, project_id=project_id)
        )
        self._event_bus.publish(ProjectLoaded(metadata={
            "project_id": context.project_id, "name": context.name, "operation": "new",
            "activation_generation": self.project_lifecycle.activation_generation,
            "semantic_scope": "APPLICATION_PROJECT_ACTIVATED", "ui_workspace_ready": False,
            "sld_projection_diagnostics": self.sld_activation_diagnostics,
        }))
        return context

    def open_project(self, path: str, *, decision: ProjectTransitionDecision | str | None = None) -> ProjectContext:
        self._ensure_active()
        self._study_service.ensure_no_active_studies()
        if not self._prepare_project_transition(decision, discard_before_transition=False):
            current = self.project_lifecycle.context
            if current is None: raise RuntimeError("Cancel cannot leave the Application without an active project.")
            return current
        context = self._run_project_transition(lambda: self.project_lifecycle.open_project(path))
        self._event_bus.publish(ProjectLoaded(metadata={
            "project_id": context.project_id, "name": context.name,
            "path": str(context.path) if context.path else None, "operation": "open",
            "activation_generation": self.project_lifecycle.activation_generation,
            "semantic_scope": "APPLICATION_PROJECT_ACTIVATED", "ui_workspace_ready": False,
            "sld_projection_diagnostics": self.sld_activation_diagnostics,
        }))
        return context

    def _save_project_scoped(self, path: str | None = None, *, save_as: bool = False, history_parent_revision_ids: tuple[str, ...] | None = None) -> ProjectContext:
        """Serialize persistence against all Application-owned network mutations."""
        with self._execution_lock:
            with self._commit_state_lock:
                if self._commit_in_flight:
                    raise RuntimeError("A DraftNetwork commit is in progress; retry project save after it completes.")
                if self._save_in_progress:
                    raise RuntimeError("A project save is already in progress.")
                self._save_in_progress = True
            try:
                return self._save_project_scoped_locked(path, save_as=save_as, history_parent_revision_ids=history_parent_revision_ids)
            finally:
                with self._commit_state_lock:
                    self._save_in_progress = False

    def _save_project_scoped_locked(self, path: str | None = None, *, save_as: bool = False, history_parent_revision_ids: tuple[str, ...] | None = None) -> ProjectContext:
        """Persist one captured project activation without contaminating a later activation.

        The lifecycle saver is synchronous today, but serializers/savers may call
        application code. Bind the revision baseline and success event to the
        project activation that entered the save; an activation change makes the
        comparison ambiguous and must never clean the newly active project.
        """
        lifecycle = self.project_lifecycle
        starting_context = lifecycle.context
        if starting_context is None:
            raise RuntimeError("Cannot save without an active project.")
        starting_project_id = starting_context.project_id
        starting_generation = lifecycle.activation_generation
        revision_snapshot = self._revision_service.revision

        context = (
            lifecycle.save_project_as(path, history_parent_revision_ids=history_parent_revision_ids) if save_as
            else lifecycle.save_project(path, history_parent_revision_ids=history_parent_revision_ids)
        )

        # Do not advance the persisted baseline if a re-entrant callback changed
        # the project while the synchronous saver was running.
        if self._revision_service.revision != revision_snapshot:
            raise RuntimeError(
                "Project revision changed during save; persisted revision baseline "
                "and ProjectSaved event were not updated."
            )

        if (
            lifecycle.context is None
            or lifecycle.context.project_id != starting_project_id
            or lifecycle.activation_generation != starting_generation
            or context.project_id != starting_project_id
        ):
            raise RuntimeError(
                "Project activation changed during save; persisted revision baseline "
                "and ProjectSaved event were not updated."
            )
        if lifecycle.protection_configuration_dirty:
            raise RuntimeError(
                "Protection configuration changed during save; persisted project baseline "
                "and ProjectSaved event were not updated."
            )

        self._revision_service.mark_persisted(revision_snapshot)
        self._event_bus.publish(ProjectSaved(metadata={
            "project_id": starting_project_id,
            "path": str(context.path) if context.path else None,
            "activation_generation": starting_generation,
        }))
        return context

    @property
    def project_merge_revision_records(self) -> tuple[Any, ...]:
        with self._execution_lock:
            archive = self.project_lifecycle.project_history_archive
            if archive is None:
                return ()
            parented = {parent for item in archive.revisions for parent in item.record.parent_revision_ids}
            return tuple(item.record for item in archive.revisions if item.record.revision_id not in parented)

    def preview_project_merge(self, baseline_revision_id: str, incoming_revision_id: str):
        if not isinstance(baseline_revision_id, str) or not baseline_revision_id.strip() or not isinstance(incoming_revision_id, str) or not incoming_revision_id.strip():
            raise ValueError("Both merge revision IDs must be non-empty strings.")
        if baseline_revision_id == incoming_revision_id:
            raise ValueError("A merge preview requires two distinct revision heads.")
        with self._execution_lock:
            self._reject_during_async_commit()
            with self._commit_state_lock:
                if self._save_in_progress:
                    raise RuntimeError("A project save is in progress; retry revision comparison afterwards.")
            return self.project_lifecycle.preview_merge_heads(baseline_revision_id, incoming_revision_id)

    def activate_project_merge(self, validated_candidate: Any) -> ProjectContext:
        self._ensure_active()
        from .project_merge_validation import ValidatedProjectMergeCandidate
        if not isinstance(validated_candidate, ValidatedProjectMergeCandidate):
            raise TypeError("validated_candidate must be a ValidatedProjectMergeCandidate.")
        candidate_state = getattr(validated_candidate.network, "state", None)
        topology_revision = getattr(candidate_state, "topology_revision", None)
        if isinstance(topology_revision, bool) or not isinstance(topology_revision, int) or topology_revision < 0:
            raise ValueError("Validated merge Network must expose a non-negative integer topology_revision.")
        self._study_service.ensure_no_active_studies()
        with self._execution_lock:
            self._reject_during_async_commit()
            with self._commit_state_lock:
                if self._save_in_progress:
                    raise RuntimeError("A project save is in progress; retry merge activation afterwards.")
            if self.is_dirty or self._has_persistent_workspace_changes():
                raise RuntimeError("Save or explicitly discard active project changes before applying a revision merge.")
            lifecycle = self.project_lifecycle
            context = self._run_project_transition(
                lambda: lifecycle.activate_merge_candidate(validated_candidate),
                preserve_merge_dirty_state=True,
                merge_topology_revision=topology_revision,
            )
            self._event_bus.publish(ProjectLoaded(metadata={
                "project_id": context.project_id, "name": context.name,
                "path": str(context.path) if context.path else None, "operation": "merge",
                "activation_generation": lifecycle.activation_generation,
                "merge_base_revision_id": validated_candidate.merge_base_revision_id,
                "merge_parent_revision_ids": (validated_candidate.baseline_revision_id, validated_candidate.incoming_revision_id),
                "semantic_scope": "APPLICATION_PROJECT_ACTIVATED", "ui_workspace_ready": False,
                "sld_projection_diagnostics": self.sld_activation_diagnostics,
            }))
            return context

    def save_project(self, path: str | None = None, *, history_parent_revision_ids: tuple[str, ...] | None = None) -> ProjectContext:
        self._ensure_active()
        return self._save_project_scoped(path, history_parent_revision_ids=history_parent_revision_ids)

    def save_project_as(self, path: str, *, history_parent_revision_ids: tuple[str, ...] | None = None) -> ProjectContext:
        self._ensure_active()
        return self._save_project_scoped(path, save_as=True, history_parent_revision_ids=history_parent_revision_ids)

    def duplicate_project(
        self,
        source_path: str,
        target_path: str,
        *,
        mode: str = "clone",
        name: str | None = None,
        project_id: str | None = None,
    ) -> ProjectContext:
        """Create a detached whole-project clone or independent fork package."""
        self._ensure_active()
        self._study_service.ensure_no_active_studies()
        return self.project_lifecycle.duplicate_project(
            source_path, target_path, mode=mode, name=name, project_id=project_id
        )


    def close_project(self, *, decision: ProjectTransitionDecision | str | None = None) -> ProjectContext | None:
        self._ensure_active()
        self._study_service.ensure_no_active_studies()
        if not self._prepare_project_transition(decision, discard_before_transition=False):
            return self.project_lifecycle.context
        previous_generation = self.project_lifecycle.activation_generation
        context = self._run_project_transition(self.project_lifecycle.close_project)
        if context is not None:
            self._event_bus.publish(ProjectClosed(metadata={
                "project_id": context.project_id, "name": context.name,
                "activation_generation": previous_generation, "operation": "close",
                "semantic_scope": "APPLICATION_PROJECT_ACTIVATED", "ui_workspace_ready": False,
            }))
        return context

    def capture_project_snapshot(self) -> ProjectSnapshot:
        """Capture a detached snapshot only if project scope and revisions stay stable."""
        lifecycle = self.project_lifecycle
        context = lifecycle.context
        if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Cannot capture a study snapshot without an active project.")
        project_id = context.project_id
        activation_generation = lifecycle.activation_generation
        revision_before = self.revision
        active_network = lifecycle.network
        network_snapshot = deserialize_network(serialize_network(active_network))
        # Project scope and activation generation are runtime provenance, not
        # persisted Network engineering state. Restore them on the detached
        # study copy before rebuilding its TopologySnapshot so phase-domain
        # preparation can verify its provenance against the captured project.
        network_snapshot.project_id = project_id
        network_snapshot.activation_generation = activation_generation
        # Canonical persistence omits runtime topology revision counters. A
        # detached study snapshot must retain the exact active Network revision;
        # reconstruction can replay attachment mutations and change its counter.
        network_snapshot.state.topology_revision = active_network.state.topology_revision
        network_snapshot.rebuild_topology()
        dynamic_models = tuple(getattr(getattr(self, "dynamic_models", None), "snapshot", lambda: ())())
        revision_after = self.revision
        current_context = lifecycle.context
        if (
            current_context is None
            or current_context.project_id != project_id
            or lifecycle.activation_generation != activation_generation
            or not lifecycle.has_project
            or lifecycle.state != "ACTIVE"
        ):
            raise RuntimeError("Project activation changed while capturing the study snapshot.")
        if revision_before != revision_after:
            raise RuntimeError("Project revision changed while capturing the study snapshot; retry study execution.")
        return ProjectSnapshot(
            project_id=project_id,
            activation_generation=activation_generation,
            revision=revision_after,
            network=network_snapshot,
            dynamic_models=dynamic_models,
        )

    def _build_draft_study_execution_context(
        self,
        request: StudyRequest,
    ) -> StudyExecutionContext:
        """Capture and compose a detached candidate Network for Power Flow/SC."""
        if request.study_type not in {"power_flow", "short_circuit"}:
            raise ValueError(
                "Draft-scoped execution currently supports Power Flow and Short-Circuit only."
            )
        if (
            request.draft_document_id is None
            or request.draft_snapshot_id is None
            or request.draft_revision is None
        ):
            raise ValueError("Draft study execution requires complete document and version provenance.")

        with self._execution_lock:
            lifecycle = self.project_lifecycle
            project_context = lifecycle.context
            if (
                project_context is None
                or not lifecycle.has_project
                or lifecycle.state != "ACTIVE"
                or project_context.project_id != request.project_id
                or lifecycle.activation_generation != request.activation_generation
            ):
                raise RuntimeError("Draft study request no longer belongs to the active project generation.")
            if request.source_revision != self.revision:
                raise ValueError("Project electrical revision changed before draft study snapshot capture.")

            active_network = lifecycle.network
            active_network.project_id = request.project_id
            active_network.activation_generation = request.activation_generation
            if active_network.state.topology_revision != request.source_revision.topology_revision:
                raise ValueError("Committed Network topology revision does not match the draft StudyRequest.")
            if active_network.state.topology_dirty or not active_network.state.topology_valid:
                active_network.rebuild_topology()
            if active_network.state.topology_dirty or not active_network.state.topology_valid:
                raise ValueError("Committed Network topology is not valid for draft study preparation.")

            base_snapshot = self.capture_project_snapshot()
            if base_snapshot.revision != request.source_revision:
                raise ValueError("Committed ProjectSnapshot changed while capturing the draft study base.")
            live_draft = self._draft_network_for_command(request.draft_document_id)
            if live_draft is None:
                raise RuntimeError("The requested SLD document has no active DraftNetwork.")
            expected_token = (request.draft_snapshot_id, request.draft_revision)
            if live_draft.version_token != expected_token:
                raise ValueError("DraftNetwork changed before candidate study preparation; refresh and retry.")
            detached_draft = DraftNetwork.from_dict(
                live_draft.to_dict(),
                project_id=live_draft.project_id,
                activation_generation=live_draft.activation_generation,
                revision=live_draft.revision,
                snapshot_id=live_draft.snapshot_id,
            )

        builder = DraftStudyNetworkBuilder(lambda: self._creation_contract_registry)
        candidate_network, candidate_topology = builder.build(
            base_snapshot.network,
            detached_draft,
            project_id=request.project_id,
            activation_generation=request.activation_generation,
        )
        candidate_snapshot = ProjectSnapshot(
            project_id=base_snapshot.project_id,
            activation_generation=base_snapshot.activation_generation,
            revision=base_snapshot.revision,
            network=candidate_network,
            dynamic_models=base_snapshot.dynamic_models,
        )
        execution_context = StudyExecutionContext(
            project_id=request.project_id,
            activation_generation=request.activation_generation,
            source_revision=request.source_revision,
            topology_snapshot=candidate_topology,
            project_snapshot=candidate_snapshot,
            draft_document_id=request.draft_document_id,
            draft_snapshot_id=request.draft_snapshot_id,
            draft_revision=request.draft_revision,
            draft_equipment=tuple(
                (str(item.equipment_type).strip().lower(), str(item.draft_id).strip())
                for item in detached_draft.equipment
            ),
        )
        if not self._study_result_scope_is_current(request, execution_context):
            raise ValueError("Project or DraftNetwork changed while preparing the candidate study snapshot; retry.")
        return execution_context

    def execute_study(self, request: StudyRequest) -> StudyResult:
        self._ensure_active()
        if not isinstance(request, StudyRequest):
            raise TypeError("request must be a StudyRequest.")
        lifecycle = self.project_lifecycle
        context = lifecycle.context
        if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Cannot start a study without a valid active project activation.")
        if request.project_id != context.project_id or request.activation_generation != lifecycle.activation_generation:
            raise ValueError("StudyRequest project scope does not match the active project generation.")
        # Project validation is an Application study gate. A study cannot
        # publish StudyStarted until authoritative project validation succeeds.
        validation = self.validate_project()
        if not validation.valid:
            raise ValueError("Project validation failed; study execution is blocked before StudyStarted.")
        if request.draft_snapshot_id is not None:
            execution_context = self._build_draft_study_execution_context(request)
            return self._study_service.execute(request, execution_context)
        if request.source_revision != self.revision:
            raise ValueError("StudyRequest source_revision does not match the active project revision.")
        network = lifecycle.network
        # Runtime-only provenance metadata; never authoritative persisted state.
        network.project_id = context.project_id
        network.activation_generation = lifecycle.activation_generation
        if network.state.topology_revision != request.source_revision.topology_revision:
            raise ValueError("Network topology revision does not match StudyRequest source revision.")
        if network.state.topology_dirty or not network.state.topology_valid:
            network.rebuild_topology()
        if network.state.topology_dirty or not network.state.topology_valid:
            raise ValueError("Topology normalization did not produce a valid study-ready state.")
        snapshot = network.topology_snapshot
        if snapshot is None:
            raise ValueError("Canonical TopologySnapshot is unavailable.")
        if snapshot.project_id != request.project_id or snapshot.activation_generation != request.activation_generation or snapshot.topology_revision != request.source_revision.topology_revision:
            raise ValueError("TopologySnapshot provenance does not match StudyRequest.")
        project_snapshot = self.capture_project_snapshot()
        # The canonical topology and detached project snapshot are captured
        # through separate boundaries. Refuse to pair them if a mutation landed
        # between those captures or if the detached network carries a different
        # topology revision than the StudyRequest.
        if self.revision != request.source_revision:
            raise ValueError("Project revision changed while preparing the study snapshot; retry study execution.")
        if (
            project_snapshot.project_id != request.project_id
            or project_snapshot.activation_generation != request.activation_generation
            or project_snapshot.revision != request.source_revision
        ):
            raise ValueError("Detached ProjectSnapshot provenance does not match StudyRequest.")
        detached_network = project_snapshot.network
        detached_state = getattr(detached_network, "state", None)
        detached_topology_revision = getattr(detached_state, "topology_revision", None)
        if detached_topology_revision != request.source_revision.topology_revision:
            raise ValueError("Detached network topology revision does not match StudyRequest.")
        execution_context = StudyExecutionContext(
            project_id=request.project_id,
            activation_generation=request.activation_generation,
            source_revision=request.source_revision,
            topology_snapshot=snapshot,
            project_snapshot=project_snapshot,
        )
        # Only register a runnable Study Case after the request has passed
        # project-generation, revision, validation, and topology provenance gates.
        self._remember_study_case(request)
        return self._study_service.execute(request, execution_context)


    def submit_study(self, request: StudyRequest):
        self._ensure_active()
        if not isinstance(request, StudyRequest):
            raise TypeError("request must be a StudyRequest.")
        lifecycle = self.project_lifecycle
        context = lifecycle.context
        if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Cannot start a study without a valid active project activation.")
        if request.project_id != context.project_id or request.activation_generation != lifecycle.activation_generation:
            raise ValueError("StudyRequest project scope does not match the active project generation.")
        # Project validation is an Application study gate. A study cannot
        # publish StudyStarted until authoritative project validation succeeds.
        validation = self.validate_project()
        if not validation.valid:
            raise ValueError("Project validation failed; study execution is blocked before StudyStarted.")
        if request.draft_snapshot_id is not None:
            execution_context = self._build_draft_study_execution_context(request)
            return self._study_service.submit(request, execution_context)
        if request.source_revision != self.revision:
            raise ValueError("StudyRequest source_revision does not match the active project revision.")
        network = lifecycle.network
        # Runtime-only provenance metadata; never authoritative persisted state.
        network.project_id = context.project_id
        network.activation_generation = lifecycle.activation_generation
        if network.state.topology_revision != request.source_revision.topology_revision:
            raise ValueError("Network topology revision does not match StudyRequest source revision.")
        if network.state.topology_dirty or not network.state.topology_valid:
            network.rebuild_topology()
        if network.state.topology_dirty or not network.state.topology_valid:
            raise ValueError("Topology normalization did not produce a valid study-ready state.")
        snapshot = network.topology_snapshot
        if snapshot is None:
            raise ValueError("Canonical TopologySnapshot is unavailable.")
        if snapshot.project_id != request.project_id or snapshot.activation_generation != request.activation_generation or snapshot.topology_revision != request.source_revision.topology_revision:
            raise ValueError("TopologySnapshot provenance does not match StudyRequest.")
        project_snapshot = self.capture_project_snapshot()
        # The canonical topology and detached project snapshot are captured
        # through separate boundaries. Refuse to pair them if a mutation landed
        # between those captures or if the detached network carries a different
        # topology revision than the StudyRequest.
        if self.revision != request.source_revision:
            raise ValueError("Project revision changed while preparing the study snapshot; retry study execution.")
        if (
            project_snapshot.project_id != request.project_id
            or project_snapshot.activation_generation != request.activation_generation
            or project_snapshot.revision != request.source_revision
        ):
            raise ValueError("Detached ProjectSnapshot provenance does not match StudyRequest.")
        detached_network = project_snapshot.network
        detached_state = getattr(detached_network, "state", None)
        detached_topology_revision = getattr(detached_state, "topology_revision", None)
        if detached_topology_revision != request.source_revision.topology_revision:
            raise ValueError("Detached network topology revision does not match StudyRequest.")
        execution_context = StudyExecutionContext(
            project_id=request.project_id,
            activation_generation=request.activation_generation,
            source_revision=request.source_revision,
            topology_snapshot=snapshot,
            project_snapshot=project_snapshot,
        )
        # Only register a runnable Study Case after the request has passed
        # project-generation, revision, validation, and topology provenance gates.
        self._remember_study_case(request)
        return self._study_service.submit(request, execution_context)

    def read_study_result(self, study_id) -> Any:
        """Return the current project-scoped study result read model."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            return None
        return self._study_read_service.result(
            study_id,
            project_id=context.project_id,
            activation_generation=self.project_lifecycle.activation_generation,
            current_revision=self.revision,
        )

    def read_study_results(self) -> tuple[Any, ...]:
        """Return all study result read models for the active project generation."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            return ()
        return self._study_read_service.results(
            project_id=context.project_id,
            activation_generation=self.project_lifecycle.activation_generation,
            current_revision=self.revision,
        )

    def read_archived_study_results(
        self, *, study_type: str | None = None, status: str | None = None,
        saved_after: str | None = None, saved_before: str | None = None,
        search: str | None = None, activation_generation: int | None = None,
        study_id: UUID | None = None,
    ) -> tuple[Any, ...]:
        """Search durable executions for the active project, including older generations."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            return ()
        return self._study_read_service.archived_results(
            project_id=context.project_id,
            activation_generation=activation_generation,
            study_id=study_id,
            study_type=study_type,
            status=status,
            saved_after=saved_after,
            saved_before=saved_before,
            search=search,
        )

    def read_archived_study_result(self, record_id: UUID, *, activation_generation: int | None = None) -> Any:
        """Load one durable execution record within the active project identity."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to read archived Study Results.")
        return self._study_read_service.archived_result(
            record_id, project_id=context.project_id,
            activation_generation=activation_generation,
        )

    def export_archived_study_result(self, record_id: UUID) -> str:
        """Return one archived execution as a versioned, provenance-preserving JSON document."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to export archived Study Results.")
        if not isinstance(record_id, UUID):
            raise TypeError("Archived Study Result record identity must be a UUID.")
        result = self._study_read_service.archived_result(
            record_id, project_id=context.project_id,
        )
        document = StudyResultExportService.build_document(result)
        document["archive_integrity"] = {
            "status": result.integrity_status,
            "message": result.integrity_message,
        }
        try:
            return json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Archived Study Result is not canonical JSON: {exc}") from exc

    def export_study_result(self, study_id: UUID) -> str:
        """Export one active-generation Study Result with lossless typed values and provenance.

        The persistence archive's explicit encoder is the serialization authority:
        registered solver result types are retained with their type tags, while
        unsupported runtime values fail closed instead of producing partial exports.
        """
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to export Study Results.")
        if not isinstance(study_id, UUID):
            raise TypeError("Study Case identity must be a UUID.")
        result = self._study_read_service.result(
            study_id, project_id=context.project_id,
            activation_generation=self.project_lifecycle.activation_generation,
            current_revision=self.revision,
        )
        if result is None:
            raise KeyError(f"Study Result '{study_id}' is unavailable in the active project generation.")
        value = result.value
        value_type = f"{type(value).__module__}.{type(value).__qualname__}"
        try:
            encoded_value = _encode_value(value)
            encoded_metadata = _encode_value(result.metadata)
            payload = {
                "schema": "gridforge.study-result",
                "schema_version": 1,
                "execution": {
                    "study_id": str(result.study_id),
                    "project_id": result.project_id,
                    "activation_generation": result.activation_generation,
                    "study_type": result.study_type,
                    "status": result.status,
                    "current": bool(result.current),
                    "evidence_eligible": bool(result.evidence_eligible),
                    "eligibility_reasons": list(result.eligibility_reasons),
                    "source_revision": _encode_value(result.source_revision),
                    "message": result.message,
                    "draft_document_id": result.draft_document_id,
                    "draft_snapshot_id": result.draft_snapshot_id,
                    "draft_revision": result.draft_revision,
                    "case_revision": result.case_revision,
                    "case_fingerprint": result.case_fingerprint,
                },
                "result": {
                    "value_type": value_type,
                    "value": encoded_value,
                    "metadata": encoded_metadata,
                },
            }
            return json.dumps(
                payload, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False, allow_nan=False,
            )
        except (StudyResultArchiveError, TypeError, ValueError) as exc:
            raise ValueError(
                f"Study Result '{study_id}' cannot be exported losslessly: {exc}"
            ) from exc

    def compare_archived_study_results(self, left_record_id: UUID, right_record_id: UUID) -> Any:
        """Compare two archived executions without silently mixing project/study types."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to compare archived Study Results.")
        return self._study_read_service.compare_archived_results(
            left_record_id, right_record_id, project_id=context.project_id,
        )

    def export_archived_transformer_earth_return_comparison(
        self, left_record_id: UUID, right_record_id: UUID,
    ) -> str:
        """Export winding-specific earth-return comparison for two verified archive records."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to export archived Study comparisons.")
        if not isinstance(left_record_id, UUID) or not isinstance(right_record_id, UUID):
            raise TypeError("Archived Study Result record identities must be UUID values.")
        return self._study_read_service.export_transformer_earth_return_comparison(
            left_record_id, right_record_id, project_id=context.project_id,
        )

    def export_archived_transformer_earth_return_comparison_csv(
        self, left_record_id: UUID, right_record_id: UUID,
    ) -> str:
        """Export a grouped CSV report for two archived transformer earth-return executions."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to export archived Study comparisons.")
        if not isinstance(left_record_id, UUID) or not isinstance(right_record_id, UUID):
            raise TypeError("Archived Study Result record identities must be UUID values.")
        return self._study_read_service.export_transformer_earth_return_comparison_csv(
            left_record_id, right_record_id, project_id=context.project_id,
        )

    def export_archived_study_comparison(self, left_record_id: UUID, right_record_id: UUID) -> str:
        """Return the Application-owned versioned JSON export for two archived transient runs."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to export archived Study Results.")
        if not isinstance(left_record_id, UUID) or not isinstance(right_record_id, UUID):
            raise TypeError("Archived Study Result record identities must be UUID values.")
        return self._study_read_service.export_study_comparison(
            left_record_id, right_record_id, project_id=context.project_id,
        )

    def export_contingency_study_result(self, study_id: UUID) -> str:
        """Export one active-generation contingency result with execution provenance."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to export Study Results.")
        if not isinstance(study_id, UUID):
            raise TypeError("Study Case identity must be a UUID.")
        result = self._study_read_service.result(
            study_id, project_id=context.project_id,
            activation_generation=self.project_lifecycle.activation_generation,
            current_revision=self.revision,
        )
        if result is None:
            raise KeyError(f"Contingency Study Result '{study_id}' is unavailable in the active project generation.")
        if str(result.study_type).strip().lower() != "contingency":
            raise ValueError("Single-result export currently supports Contingency studies only.")
        value = result.value
        cases = tuple(getattr(value, "cases", ()) or ())
        payload = {
            "schema": "gridforge.contingency-study-result",
            "schema_version": 1,
            "execution": {
                "study_id": str(result.study_id),
                "project_id": result.project_id,
                "activation_generation": result.activation_generation,
                "study_type": result.study_type,
                "status": result.status,
                "current": bool(result.current),
                "source_revision": str(result.source_revision),
                "message": result.message,
                "draft_document_id": result.draft_document_id,
                "draft_snapshot_id": result.draft_snapshot_id,
                "draft_revision": result.draft_revision,
            },
            "summary": {
                "success": bool(getattr(value, "success", False)),
                "converged": bool(getattr(value, "converged", False)),
                "case_count": len(cases),
                "failed_case_count": sum(not bool(getattr(case, "success", False)) for case in cases),
                "critical_cases": list(getattr(value, "critical_cases", ()) or ()),
            },
            "cases": [
                {
                    "case_id": str(getattr(case, "case_id", "")),
                    "outages": [str(item) for item in (getattr(case, "outages", ()) or ())],
                    "success": bool(getattr(case, "success", False)),
                    "converged": bool(getattr(case, "converged", False)),
                    "error": getattr(case, "error", None),
                    "violations": [
                        {
                            "category": str(getattr(item, "category", "")),
                            "element_id": str(getattr(item, "element_id", "")),
                            "value": getattr(item, "value", None),
                            "limit": getattr(item, "limit", None),
                            "severity": getattr(item, "severity", None),
                        }
                        for item in (getattr(case, "violations", ()) or ())
                    ],
                }
                for case in cases
            ],
            "critical_violations": [
                {
                    "category": str(getattr(item, "category", "")),
                    "element_id": str(getattr(item, "element_id", "")),
                    "value": getattr(item, "value", None),
                    "limit": getattr(item, "limit", None),
                    "severity": getattr(item, "severity", None),
                }
                for item in (getattr(value, "critical_violations", ()) or ())
            ],
        }
        try:
            return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Contingency Study Result is not canonical JSON: {exc}") from exc

    def export_study_comparison(
        self, left_source: str, left_id: UUID, right_source: str, right_id: UUID,
    ) -> str:
        """Export a comparison between live and/or archived transient executions."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to export Study comparisons.")
        def resolve(source: str, identity: UUID) -> Any:
            if not isinstance(source, str) or source not in {"live", "archive"}:
                raise ValueError("Study comparison source must be 'live' or 'archive'.")
            if not isinstance(identity, UUID):
                raise TypeError("Study execution identities must be UUID values.")
            if source == "live":
                row = self._study_read_service.result(
                    identity, project_id=context.project_id,
                    activation_generation=self.project_lifecycle.activation_generation,
                    current_revision=self.revision,
                )
                if row is None:
                    raise KeyError(f"Live Study Result '{identity}' is unavailable in the active project generation.")
                return row
            if source == "archive":
                return self._study_read_service.archived_result(identity, project_id=context.project_id)
            raise ValueError("Study comparison source must be 'live' or 'archive'.")
        left = resolve(left_source, left_id)
        right = resolve(right_source, right_id)
        return self._study_read_service.export_study_comparison(
            left, right, project_id=context.project_id,
            activation_generation=self.project_lifecycle.activation_generation,
            current_revision=self.revision,
        )

    def verify_archived_study_results(self, *, activation_generation: int | None = None) -> Any:
        """Verify active-project archive records without modifying or deleting them."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to verify archived Study Results.")
        return self._study_read_service.verify_archived_results(
            project_id=context.project_id, activation_generation=activation_generation,
        )

    def study_result(self, study_id, *, project_id: str, activation_generation: int) -> StudyResult | None:
        """Compatibility-only Application lookup retained for non-presentation callers."""
        return self._study_service.get_result(study_id, project_id=project_id, activation_generation=activation_generation)

    def shutdown_studies(self, *, wait: bool = True) -> None:
        """Shut down the Application-owned StudyService scheduler."""
        self._study_service.shutdown(wait=wait)

    def shutdown(self, *, wait: bool = True) -> None:
        """Release Application-owned execution resources and detach owned callbacks.

        Independent cleanup operations are attempted even when another owner or
        service rejects its teardown. All failures are reported after executors
        and the project lifecycle have received their shutdown attempt.
        """
        with self._shutdown_lock:
            if self._shutdown_complete or self._shutdown_in_progress:
                return
            self._shutdown_in_progress = True

        cleanup_errors: list[BaseException] = []

        def attempt_cleanup(label: str, operation: Callable[[], Any]) -> None:
            try:
                operation()
            except BaseException as error:
                failure = RuntimeError(f"{label} failed: {error!r}")
                failure.__cause__ = error
                cleanup_errors.append(failure)

        # Fence in-flight Control work before releasing its executors.
        attempt_cleanup("Control scheduler cancellation", self._control_scheduler_cancel.set)
        attempt_cleanup("Control manual cancellation", self._control_manual_cancel.set)

        command_manager = getattr(self, "_command_manager", None)
        sld_service = getattr(self, "_sld_service", None)

        if command_manager is not None:
            def detach_owned_command_handlers() -> None:
                owned_handlers = dict(self._bootstrap_handler_bindings)
                owned_handlers.update(self._sld_handler_bindings)
                for extension_handlers in self._extension_handler_handlers.values():
                    owned_handlers.update(extension_handlers)
                current_handlers = command_manager.handler_registry_snapshot()
                retained_handlers = dict(current_handlers)
                for command_type, handler in owned_handlers.items():
                    if current_handlers.get(command_type) is handler:
                        retained_handlers.pop(command_type, None)
                if retained_handlers.keys() != current_handlers.keys() or any(
                    current_handlers[key] is not retained_handlers[key]
                    for key in current_handlers.keys() & retained_handlers.keys()
                ):
                    command_manager.restore_handler_registry(retained_handlers)

            attempt_cleanup("Application-owned command-handler detachment", detach_owned_command_handlers)

            def detach_pre_commit_hook() -> None:
                if command_manager.pre_commit_hook == self._coordinate_pre_commit:
                    command_manager.set_pre_commit_hook(None)

            def detach_history_scope_provider() -> None:
                if command_manager.history_scope_provider == self._command_history_scope:
                    command_manager.set_history_scope_provider(None)

            def detach_recovery_provider() -> None:
                recovery_provider = getattr(command_manager, "recovery_snapshot_provider", None)
                if recovery_provider == self._recovery_snapshot:
                    command_manager.configure_recovery(
                        snapshot_provider=None,
                        recovery_directory=None,
                    )

            attempt_cleanup("CommandManager pre-commit hook detachment", detach_pre_commit_hook)
            attempt_cleanup("CommandManager history-scope detachment", detach_history_scope_provider)
            attempt_cleanup("CommandManager recovery-provider detachment", detach_recovery_provider)

        # SLDService can outlive this Application. Its back-reference is
        # released independently of command-registry teardown.
        if sld_service is not None:
            def detach_sld_application() -> None:
                if sld_service.application is self:
                    sld_service.detach_application(self)

            attempt_cleanup("SLDService Application detachment", detach_sld_application)

        measurement_service = getattr(self, "_measurement_channel_service", None)
        if measurement_service is not None:
            attempt_cleanup(
                "MeasurementChannel sample callback detachment",
                lambda: measurement_service.unbind_sample_published_handler(
                    self._on_measurement_sample_published
                ),
            )
            usage_validator = getattr(self, "_measurement_channel_usage_validator", None)
            if usage_validator is not None:
                attempt_cleanup(
                    "MeasurementChannel usage-validator detachment",
                    lambda: measurement_service.unbind_channel_usage_validator(usage_validator),
                )
            solver_authorizer = getattr(self, "_measurement_solver_instance_authorizer", None)
            if solver_authorizer is not None:
                attempt_cleanup(
                    "MeasurementChannel solver-authorizer detachment",
                    lambda: measurement_service.unbind_solver_instance_authorizer(solver_authorizer),
                )
            wiring_provider = getattr(self, "_measurement_wiring_inventory_provider", None)
            if wiring_provider is not None:
                attempt_cleanup(
                    "MeasurementChannel wiring-provider detachment",
                    lambda: measurement_service.unbind_instrumentation_wiring_provider(wiring_provider),
                )

        wiring_service = getattr(self, "_instrumentation_wiring_service", None)
        if wiring_service is not None:
            inventory_validator = getattr(self, "_instrumentation_inventory_validator", None)
            if inventory_validator is not None:
                attempt_cleanup(
                    "Instrumentation inventory-validator detachment",
                    lambda: wiring_service.unbind_inventory_validator(inventory_validator),
                )
            receiver_validator = getattr(self, "_instrumentation_receiver_validator", None)
            if receiver_validator is not None:
                attempt_cleanup(
                    "Instrumentation receiver-validator detachment",
                    lambda: wiring_service.unbind_receiver_validator(receiver_validator),
                )

        temperature_service = getattr(self, "_temperature_instrument_service", None)
        if temperature_service is not None:
            channels_provider = getattr(self, "_temperature_measurement_channels_provider", None)
            if channels_provider is not None:
                attempt_cleanup(
                    "Temperature measurement-channel provider detachment",
                    lambda: temperature_service.unbind_measurement_channels_provider(channels_provider),
                )

        # Executor and lifecycle cleanup is also independent: one failed
        # scheduler close must not prevent the remaining executors from stopping.
        attempt_cleanup("StudyService shutdown", lambda: self.shutdown_studies(wait=wait))
        attempt_cleanup("Multi-plugin solver orchestrator close", self._multi_plugin_solver_orchestrator.close)
        attempt_cleanup(
            "Control scheduler executor shutdown",
            lambda: self._control_scheduler_executor.shutdown(
                wait=wait,
                cancel_futures=not wait,
            ),
        )
        attempt_cleanup(
            "DraftNetwork commit executor shutdown",
            lambda: self._commit_executor.shutdown(
                wait=wait,
                cancel_futures=not wait,
            ),
        )
        lifecycle = getattr(self, "_project_lifecycle", None)
        if lifecycle is not None and self._lifecycle_callbacks_attached:
            def detach_lifecycle_callbacks() -> None:
                lifecycle.detach_application_callbacks(self._lifecycle_callback_owner)
                self._lifecycle_callbacks_attached = False

            attempt_cleanup("ProjectLifecycleService Application callback detachment", detach_lifecycle_callbacks)

        attempt_cleanup("Project lifecycle disposal", self.project_lifecycle.dispose)

        with self._shutdown_lock:
            self._shutdown_in_progress = False
            self._shutdown_complete = not cleanup_errors

        if cleanup_errors:
            raise BaseExceptionGroup(
                "Application shutdown encountered one or more cleanup failures.",
                cleanup_errors,
            )

    def cancel_study(self, study_id, *, project_id: str, activation_generation: int) -> bool:
        return self._study_service.cancel(study_id, project_id=project_id, activation_generation=activation_generation)

    @staticmethod
    def _invoke_extension_handler_factory(
        extension_id: str,
        factory: Callable[[CommandManager], Mapping[str, Any]],
        command_manager: CommandManager,
    ) -> Mapping[str, Any]:
        """Invoke a pure handler factory and reject command-registry side effects."""
        before = command_manager.handler_registry_snapshot()
        before_pre_commit_hook = command_manager.pre_commit_hook
        factory_error: BaseException | None = None
        handlers: Mapping[str, Any] | None = None
        try:
            factory_result = factory(command_manager)
            # Materialize custom/lazy mappings inside the guarded window so
            # iteration-time side effects are detected and the validated
            # handlers cannot change between validation and installation.
            handlers = (
                dict(factory_result)
                if isinstance(factory_result, Mapping)
                else factory_result
            )
        except BaseException as exc:
            factory_error = exc

        # The verification read is part of the guarded operation too: an
        # overridden snapshot/property accessor may fail after the factory has
        # already mutated the manager. In that case, restore both captured
        # composition components because the extent of mutation is unknown.
        verification_error: BaseException | None = None
        try:
            after = command_manager.handler_registry_snapshot()
            after_pre_commit_hook = command_manager.pre_commit_hook
        except BaseException as exc:
            verification_error = exc
            after = None
            after_pre_commit_hook = None

        registry_changed = (
            True
            if verification_error is not None
            else (
                before.keys() != after.keys()
                or any(before[key] is not after[key] for key in before.keys() & after.keys())
            )
        )
        hook_changed = (
            True
            if verification_error is not None
            else after_pre_commit_hook is not before_pre_commit_hook
        )

        restoration_errors: list[tuple[str, BaseException]] = []
        if registry_changed:
            # Restore additions, removals, replacements, and the original order
            # before surfacing the factory contract violation.
            try:
                command_manager.restore_handler_registry(before)
            except BaseException as exc:
                restoration_errors.append(("handler registry", exc))
        if hook_changed:
            try:
                command_manager.set_pre_commit_hook(before_pre_commit_hook)
            except BaseException as exc:
                restoration_errors.append(("pre-commit hook", exc))

        if restoration_errors:
            failed_parts = ", ".join(part for part, _ in restoration_errors)
            failure_details = "; ".join(
                f"{part}: {error!r}" for part, error in restoration_errors
            )
            factory_details = (
                f" Original factory exception: {factory_error!r}."
                if factory_error is not None
                else ""
            )
            verification_details = (
                f" Verification exception: {verification_error!r}."
                if verification_error is not None
                else ""
            )
            raise RuntimeError(
                f"Extension handler factory {extension_id!r} changed or may have "
                f"changed CommandManager composition state, and restoration failed "
                f"for {failed_parts}. The manager may remain corrupted. "
                f"Restoration errors: {failure_details}.{verification_details}"
                f"{factory_details}"
            ) from restoration_errors[0][1]

        if verification_error is not None:
            factory_details = (
                f" Original factory exception: {factory_error!r}."
                if factory_error is not None
                else ""
            )
            raise RuntimeError(
                f"Could not verify CommandManager composition after extension "
                f"factory {extension_id!r}; the captured registry and pre-commit "
                f"hook were restored, but the factory side effects could not be "
                f"reliably classified. Verification exception: {verification_error!r}."
                f"{factory_details}"
            ) from verification_error

        if factory_error is not None:
            raise factory_error
        if registry_changed or hook_changed:
            changed_state = []
            if registry_changed:
                changed_state.append("handler registry")
            if hook_changed:
                changed_state.append("pre-commit hook")
            raise RuntimeError(
                f"Extension handler factory {extension_id!r} mutated the "
                f"CommandManager {' and '.join(changed_state)}; the original "
                "composition state was restored."
            )
        # Let the standard handler validator provide the specific type error
        # if a factory returns None or another non-mapping value.
        return handlers  # type: ignore[return-value]

    def register_extension_handler_factory(
        self,
        extension_id: str,
        factory: Callable[[CommandManager], Mapping[str, Any]],
    ) -> None:
        """Register extension handlers that are rebuilt for every project runtime.

        The factory receives the candidate CommandManager and must return a
        mapping of command type to handler. It should construct project-bound
        adapters for that manager; it must not mutate Core or retain a handler
        bound to a previous project's runtime. Registration is atomic: any
        collision or factory error leaves the active command registry unchanged.
        """
        if not isinstance(extension_id, str) or not extension_id.strip():
            raise ValueError("extension_id must be a non-empty string.")
        extension_id = extension_id.strip()
        if not callable(factory):
            raise TypeError("extension handler factory must be callable.")
        if extension_id in self._extension_handler_factories:
            raise ValueError(f"Extension handler factory already registered: {extension_id!r}.")

        handlers = self._invoke_extension_handler_factory(extension_id, factory, self._command_manager)
        self._validate_extension_handlers(extension_id, handlers, self._command_manager)
        # Snapshot before installation so a manager override that mutates then
        # raises cannot leave an untracked handler behind.
        original_registry = self._command_manager.handler_registry_snapshot()
        original_pre_commit_hook = self._command_manager.pre_commit_hook
        installed: list[str] = []
        try:
            for command_type, handler in handlers.items():
                self._command_manager.register_handler(command_type, handler)
                installed.append(command_type)
        except BaseException as registration_error:
            rollback_errors: list[tuple[str, BaseException]] = []
            try:
                self._command_manager.restore_handler_registry(original_registry)
            except BaseException as rollback_error:
                rollback_errors.append(("handler registry", rollback_error))
            try:
                self._command_manager.set_pre_commit_hook(original_pre_commit_hook)
            except BaseException as rollback_error:
                rollback_errors.append(("pre-commit hook", rollback_error))
            if rollback_errors:
                failed_parts = ", ".join(part for part, _ in rollback_errors)
                details = "; ".join(
                    f"{part}: {error!r}" for part, error in rollback_errors
                )
                raise RuntimeError(
                    f"Extension handler registration for {extension_id!r} failed "
                    f"({registration_error!r}) and rollback failed for "
                    f"{failed_parts} ({details}); the active CommandManager may "
                    "remain corrupted."
                ) from rollback_errors[0][1]
            raise
        self._extension_handler_factories[extension_id] = factory
        self._extension_handler_command_types[extension_id] = tuple(installed)
        self._extension_handler_handlers[extension_id] = dict(handlers)

    def unregister_extension_handler_factory(
        self,
        extension_id: str,
        *,
        expected_factory: Callable[[CommandManager], Mapping[str, Any]] | None = None,
    ) -> bool:
        """Unregister an extension, optionally requiring ownership of its registration.

        The expected_factory guard prevents stale teardown callbacks from
        removing a later registration that reused the same extension ID.
        """
        if not isinstance(extension_id, str) or not extension_id.strip():
            raise ValueError("extension_id must be a non-empty string.")
        extension_id = extension_id.strip()
        current_factory = self._extension_handler_factories.get(extension_id)
        if current_factory is None:
            return False
        if expected_factory is not None and current_factory is not expected_factory:
            return False
        command_types = self._extension_handler_command_types.get(extension_id, ())
        expected_handlers = self._extension_handler_handlers.get(extension_id)
        if expected_handlers is None:
            raise RuntimeError(
                f"Extension {extension_id!r} has no handler-identity ownership record; "
                "refusing unsafe teardown."
            )
        current_registry = self._command_manager.handler_registry_snapshot()
        conflicts = [
            command_type for command_type in command_types
            if command_type not in expected_handlers
            or current_registry.get(command_type) is not expected_handlers.get(command_type)
        ]
        metadata_drift = set(command_types) != set(expected_handlers)
        if conflicts or metadata_drift:
            details = ", ".join(repr(command_type) for command_type in conflicts) or "ownership metadata"
            raise RuntimeError(
                f"Cannot unregister extension {extension_id!r}: handler ownership "
                f"drift detected for {details}. The active handlers were left untouched; "
                "repair or reconcile the registration before retrying teardown."
            )
        original_registry = current_registry
        original_pre_commit_hook = self._command_manager.pre_commit_hook
        try:
            for command_type in command_types:
                self._command_manager.unregister_handler(command_type)
        except BaseException as teardown_error:
            rollback_errors: list[tuple[str, BaseException]] = []
            try:
                self._command_manager.restore_handler_registry(original_registry)
            except BaseException as rollback_error:
                rollback_errors.append(("handler registry", rollback_error))
            try:
                self._command_manager.set_pre_commit_hook(original_pre_commit_hook)
            except BaseException as rollback_error:
                rollback_errors.append(("pre-commit hook", rollback_error))
            if rollback_errors:
                failed_parts = ", ".join(part for part, _ in rollback_errors)
                details = "; ".join(
                    f"{part}: {error!r}" for part, error in rollback_errors
                )
                raise RuntimeError(
                    f"Extension handler teardown for {extension_id!r} failed "
                    f"({teardown_error!r}) and rollback failed for {failed_parts} "
                    f"({details}); the active CommandManager may remain corrupted. "
                    "Extension ownership metadata was retained."
                ) from rollback_errors[0][1]
            raise
        # Publish ownership removal only after all registry mutations succeed.
        self._extension_handler_command_types.pop(extension_id, None)
        self._extension_handler_handlers.pop(extension_id, None)
        del self._extension_handler_factories[extension_id]
        return True

    @staticmethod
    def _validate_extension_handlers(
        extension_id: str,
        handlers: Mapping[str, Any],
        command_manager: CommandManager,
    ) -> None:
        """Validate a factory result without changing the target registry."""
        if not isinstance(handlers, Mapping):
            raise TypeError(
                f"Extension {extension_id!r} factory must return a command-type mapping."
            )
        seen: set[str] = set()
        for command_type, handler in handlers.items():
            if not isinstance(command_type, str) or not command_type.strip():
                raise ValueError(
                    f"Extension {extension_id!r} returned an invalid command type."
                )
            if command_type in seen:
                raise ValueError(
                    f"Extension {extension_id!r} returned duplicate command type {command_type!r}."
                )
            if not callable(handler):
                raise TypeError(
                    f"Extension {extension_id!r} handler for {command_type!r} is not callable."
                )
            if command_manager.has_handler(command_type):
                raise ValueError(
                    f"Extension {extension_id!r} conflicts with registered command {command_type!r}."
                )
            seen.add(command_type)

    def _replace_runtime(self, command_manager: CommandManager, read_service: ReadService, validation_service: ValidationService | None = None) -> None:
        if not isinstance(command_manager, CommandManager): raise TypeError("Application command_manager must be a CommandManager.")
        if not isinstance(read_service, ReadService): raise TypeError("read_service must implement ReadService.")
        if validation_service is not None and not isinstance(validation_service, ValidationService): raise TypeError("validation_service must be a ValidationService.")
        if command_manager is self._command_manager:
            raise ValueError(
                "Runtime replacement requires a distinct candidate CommandManager; "
                "the active manager cannot be mutated as a candidate."
            )

        # Snapshot the complete candidate composition before any mutation.
        # Reverse-unregister bookkeeping alone cannot restore overwritten or
        # removed entries, the original order, or the previous pre-commit hook.
        original_registry = command_manager.handler_registry_snapshot()
        original_pre_commit_hook = command_manager.pre_commit_hook
        original_history_scope_provider = command_manager.history_scope_provider
        try:
            command_manager.set_history_scope_provider(self._command_history_scope)
            next_sld_handlers: dict[str, Any] = {}
            if self._sld_service is not None:
                next_sld_handlers = dict(SLDCommandHandlers(self._sld_service).handlers())
                for command_type, handler in next_sld_handlers.items():
                    command_manager.register_handler(command_type, handler)

            next_extension_types: dict[str, tuple[str, ...]] = {}
            next_extension_handlers: dict[str, dict[str, Any]] = {}
            for extension_id, factory in self._extension_handler_factories.items():
                extension_handlers = self._invoke_extension_handler_factory(extension_id, factory, command_manager)
                self._validate_extension_handlers(extension_id, extension_handlers, command_manager)
                installed_extension_types: list[str] = []
                for command_type, handler in extension_handlers.items():
                    command_manager.register_handler(command_type, handler)
                    installed_extension_types.append(command_type)
                next_extension_types[extension_id] = tuple(installed_extension_types)
                next_extension_handlers[extension_id] = dict(extension_handlers)

            next_control_execution = ControlExecutionService(ControlCommandDispatcher(command_manager, command_executor=self.execute))
            next_control_cycle = self._control_cycle
            if self._control_engine is not None:
                next_control_cycle = ControlCycleService(
                    self._control_engine,
                    next_control_execution,
                    signal_mapping=self._control_signal_mapping,
                    read_service=read_service,
                    measurement_read_service=self._measurement_channel_read_service,
                )
            command_manager.set_pre_commit_hook(self._coordinate_pre_commit)
        except BaseException as setup_error:
            # Restore the whole captured composition, including pre-existing
            # entries and the hook. A rollback failure must not be silently
            # swallowed because the candidate may then be unsafe to reuse.
            rollback_errors: list[tuple[str, BaseException]] = []
            try:
                command_manager.restore_handler_registry(original_registry)
            except BaseException as exc:
                rollback_errors.append(("handler registry", exc))
            try:
                command_manager.set_pre_commit_hook(original_pre_commit_hook)
            except BaseException as exc:
                rollback_errors.append(("pre-commit hook", exc))
            try:
                command_manager.set_history_scope_provider(original_history_scope_provider)
            except BaseException as exc:
                rollback_errors.append(("history scope provider", exc))
            if rollback_errors:
                failed_parts = ", ".join(part for part, _ in rollback_errors)
                details = "; ".join(
                    f"{part}: {error!r}" for part, error in rollback_errors
                )
                raise RuntimeError(
                    f"Candidate runtime composition failed ({setup_error!r}) and "
                    f"rollback failed for {failed_parts}. The candidate "
                    f"CommandManager may remain corrupted. Rollback errors: {details}."
                ) from rollback_errors[0][1]
            raise

        self._command_manager, self._read_service, self._validation_service, self._control_execution = command_manager, read_service, validation_service, next_control_execution
        self._control_cycle = next_control_cycle
        self._extension_handler_command_types = next_extension_types
        self._extension_handler_handlers = next_extension_handlers
        self._sld_handler_bindings = next_sld_handlers
        # This candidate is created by the runtime factory for this
        # Application; its base registrations are part of this composition.
        self._bootstrap_handler_bindings = command_manager.handler_registry_snapshot()

    def _coordinate_pre_commit(self, command: Command, result: ApplicationResult, transaction: Any) -> None:
        """Coordinate Core and persistent SLD semantic reconciliation in one transaction.

        The originating Core command owns the history record. SLDService only
        performs the persistent presentation mutation requested by this hook;
        it never creates a second command/history boundary.
        """
        revision_state = self._revision_service.snapshot_state()
        context = self._command_manager.context
        network = getattr(context, "network", None)
        draft_equipment_types = {
            str(item.get("element_type", "")).strip().lower()
            for item in result.metadata.get("created_elements", ())
            if isinstance(item, dict)
        } if command.command_type == "network.commit_draft" else set()
        selection_batch_children = (
            tuple(command.payload.get("commands", ()))
            if command.command_type == "sld.delete_selection_batch"
            else ()
        )
        if command.command_type == "sld.delete_selection_batch":
            # Every typed equipment deletion is a Core topology mutation.
            # Keep this capability check aligned with equipment_deletion.py;
            # a hard-coded subset silently omitted CT/PT/CVT, Line/Cable and
            # other supported equipment from the selection-batch revision fence.
            has_core_mutation = any(
                str(getattr(child, "command_type", "")).startswith("model.delete_")
                or getattr(child, "command_type", None) == "connectivity.remove_simple_wire"
                for child in selection_batch_children
            )
            has_topology_mutation = any(
                self._revision_service.is_topology_command(child)
                for child in selection_batch_children
                if isinstance(child, Command)
            )
            topology_revision = None
            if has_topology_mutation:
                if network is None:
                    raise RuntimeError("A topology-changing SLD selection requires the active Network.")
                topology_revision = int(network.state.topology_revision)
            self._revision_service.record_selection_batch(
                command,
                has_core_mutation=has_core_mutation,
                has_topology_mutation=has_topology_mutation,
                topology_revision=topology_revision,
            )
        elif command.command_type.startswith("sld."):
            self._revision_service.record_presentation_change(command)
        else:
            topology_revision = None
            if self._revision_service.is_topology_command(command) and network is not None:
                topology_revision = int(network.state.topology_revision)
            if command.command_type == "network.commit_draft":
                self._revision_service.record_draft_commit(
                    command,
                    tuple(result.metadata.get("created_elements", ())),
                    topology_revision=topology_revision,
                )
            else:
                self._revision_service.record_command_success(command, topology_revision=topology_revision)
            if command.command_type == "network.commit_draft":
                lifecycle = self._project_lifecycle
                project_context = lifecycle.context if lifecycle is not None else None
                review_kinds = {
                    "later_configuration",
                    "operating_point",
                    "lifecycle_state",
                    "operational_state",
                    "measurement_association",
                    "provisional_default",
                }
                new_records = []
                for item in result.metadata.get("created_elements", ()):
                    if not isinstance(item, Mapping):
                        continue
                    dispositions = item.get("command_field_dispositions")
                    if not isinstance(dispositions, Mapping):
                        continue
                    pending = {
                        str(field_name): dict(disposition)
                        for field_name, disposition in dispositions.items()
                        if isinstance(field_name, str)
                        and isinstance(disposition, Mapping)
                        and disposition.get("kind") in review_kinds
                    }
                    if not pending:
                        continue
                    if project_context is None:
                        raise RuntimeError("Configuration review creation requires an active project.")
                    element_id = str(item.get("core_id", "")).strip()
                    element_type = str(item.get("element_type", "")).strip().lower()
                    if not element_id or not element_type:
                        raise ValueError("Committed configuration review metadata requires Core element identity and type.")
                    new_records.append(
                        ConfigurationReviewRecord(
                            record_id=f"{project_context.project_id}:{element_id}",
                            project_id=project_context.project_id,
                            element_id=element_id,
                            element_type=element_type,
                            field_dispositions=pending,
                        )
                    )
                if new_records:
                    previous_reviews = dict(self._configuration_reviews)
                    for record in new_records:
                        if record.element_id in self._configuration_reviews:
                            raise ValueError(
                                f"Configuration review record already exists for element {record.element_id!r}."
                            )
                    transaction.record_undo(
                        lambda previous=previous_reviews: setattr(self, "_configuration_reviews", previous)
                    )
                    for record in new_records:
                        self._configuration_reviews[record.element_id] = record
        # Revision snapshots are transaction-local bookkeeping. Restore the
        # exact snapshot only when pre-commit rollback succeeds; committed user
        # undo must retain the revision transition so Application.undo() can
        # advance freshness dimensions monotonically.
        transaction.record_rollback_finalizer(
            lambda state=revision_state: self._revision_service.restore_state(state)
        )

        command_type = command.command_type
        if command_type == "model.replace_branch_model":
            metadata = result.metadata
            self._sld_service.reconcile_branch_model_replacement(
                connection_id=str(metadata["branch_id"]),
                expected_kind=str(metadata["previous_type"]).upper(),
                replacement_kind=str(metadata["replacement_type"]).upper(),
                transaction=transaction,
            )
            return
        deleted_element_ids: set[str] = set()
        delete_commands = (
            tuple(
                child for child in selection_batch_children
                if str(getattr(child, "command_type", "")).startswith("model.delete_")
            )
            if command_type == "sld.delete_selection_batch"
            else (command,) if command_type.startswith("model.delete_") else ()
        )
        for delete_command in delete_commands:
            payload = delete_command.payload
            explicit_element_id = payload.get("element_id")
            identity_fields = [
                key for key in payload
                if isinstance(key, str) and key.endswith("_id")
                and key not in {"command_id", "correlation_id", "causation_id", "project_id"}
            ]
            if isinstance(explicit_element_id, str) and explicit_element_id.strip():
                deleted_element_ids.add(explicit_element_id.strip())
            elif len(identity_fields) == 1:
                value = payload.get(identity_fields[0])
                if isinstance(value, str) and value.strip():
                    deleted_element_ids.add(value.strip())
                else:
                    raise ValueError(
                        f"{delete_command.command_type} requires a non-empty canonical element identity."
                    )
            else:
                raise ValueError(
                    f"{delete_command.command_type} does not expose one unambiguous canonical element identity."
                )
        removed_reviews = {
            element_id: self._configuration_reviews[element_id]
            for element_id in deleted_element_ids
            if element_id in self._configuration_reviews
        }
        if removed_reviews:
            transaction.record_undo_first(
                lambda removed=removed_reviews: self._configuration_reviews.update(removed)
            )
            for element_id in removed_reviews:
                del self._configuration_reviews[element_id]

        if command_type == "sld.delete_selection_batch":
            if self._sld_service is not None:
                for child in selection_batch_children:
                    if child.command_type in {
                        "connectivity.remove_simple_wire",
                        "model.delete_line",
                        "model.delete_cable",
                    }:
                        identity_field = {
                            "connectivity.remove_simple_wire": "connection_id",
                            "model.delete_line": "line_id",
                            "model.delete_cable": "cable_id",
                        }[child.command_type]
                        deleted_identity = str(child.payload.get(identity_field, ""))
                        self._sld_service.reconcile_connection_delete(
                            connection_id=deleted_identity,
                            transaction=transaction,
                        )
                        if child.command_type in {"model.delete_line", "model.delete_cable"}:
                            self._sld_service.reconcile_element_delete(
                                equipment_id=deleted_identity,
                                transaction=transaction,
                            )
                # Branch deletion above also removes its two SLD lead
                # connections. Reconcile every other typed equipment deletion
                # generically so CT/PT/CVT, switchgear, machines and auxiliaries
                # cannot leave stale Core-bound SLD nodes behind.
                branch_delete_ids = {
                    str(child.payload.get(identity_field, ""))
                    for child in selection_batch_children
                    for command_type, identity_field in (
                        ("model.delete_line", "line_id"),
                        ("model.delete_cable", "cable_id"),
                    )
                    if child.command_type == command_type
                }
                for equipment_id in sorted(deleted_element_ids - branch_delete_ids):
                    self._sld_service.reconcile_element_delete(
                        equipment_id=equipment_id,
                        transaction=transaction,
                    )
            deleted_protection_equipment = {
                "model.delete_current_transformer",
                "model.delete_pt",
                "model.delete_potential_transformer",
                "model.delete_capacitive_voltage_transformer",
                "model.delete_relay",
            }
            if any(
                child.command_type in deleted_protection_equipment
                for child in selection_batch_children
            ):
                configuration_service = getattr(self, "protection_configuration_service", None)
                channel_service = self._measurement_channel_service
                if configuration_service is None or configuration_service.configuration is None:
                    raise RuntimeError(
                        "Protection configuration service is unavailable during equipment deletion."
                    )
                if channel_service is None:
                    raise RuntimeError(
                        "Measurement channel service is unavailable during equipment deletion."
                    )
                if network is None:
                    raise RuntimeError("Active Network is unavailable during Protection equipment deletion.")
                previous_runtime = getattr(self, "protection_runtime", None)
                candidate_runtime = ProtectionRuntime(
                    network,
                    configuration_service.configuration,
                    activation_generation=self.project_lifecycle.activation_generation,
                    snapshot_issuance_capability=self._directional_snapshot_issuance_capability,
                )
                candidate_runtime.compose(channel_service.channels)
                self.protection_runtime = candidate_runtime
                transaction.record_undo(
                    lambda previous=previous_runtime: setattr(self, "protection_runtime", previous)
                )
            return
        draft_protection_equipment_changed = bool(
            draft_equipment_types
            & {
                "current_transformer",
                "cvt",
                "capacitive_voltage_transformer",
                "pt",
                "potential_transformer",
                "relay",
            }
        )
        # Electrical insertion composes its equipment-creation child commands
        # inside one outer transaction. Child commands deliberately bypass the
        # pre-commit hook, so a newly inserted CT must refresh the Protection
        # runtime here, at the outer aggregate boundary.
        insertion_protection_equipment_changed = bool(
            command_type == INSERT_EQUIPMENT_INTO_CONNECTION
            and str(result.metadata.get("equipment_type", "")).strip().lower()
            == "current_transformer"
        )
        in_place_protection_equipment_commands = {
            "model.update_current_transformer",
            "model.put_current_transformer_in_service",
            "model.take_current_transformer_out_of_service",
            "model.update_capacitive_voltage_transformer",
            "model.put_capacitive_voltage_transformer_in_service",
            "model.take_capacitive_voltage_transformer_out_of_service",
            "model.update_potential_transformer",
            "model.put_potential_transformer_in_service",
            "model.take_potential_transformer_out_of_service",
            "model.update_relay",
            "model.put_relay_in_service",
            "model.take_relay_out_of_service",
        }
        protection_runtime_recomposition_commands = {
            "protection.create_configuration",
            "protection.update_configuration",
            "protection.delete_configuration",
            "protection.create_zone",
            "protection.update_zone",
            "protection.delete_zone",
            "protection.bind_measurement",
            "protection.unbind_measurement",
            "protection.create_measurement_binding",
            "protection.rebind_measurement_binding",
            "protection.commission_measurement_binding",
            "protection.set_synchronism_check_configuration",
            "protection.create_differential_scheme",
            "protection.update_differential_scheme",
            "protection.delete_differential_scheme",
            "protection.create_zone",
            "protection.update_zone",
            "protection.delete_zone",
            "measurement.create_channel",
            "measurement.update_channel",
            "measurement.delete_channel",
            "model.create_current_transformer",
            "model.delete_current_transformer",
            "model.create_capacitive_voltage_transformer",
            "model.delete_capacitive_voltage_transformer",
            "model.create_potential_transformer",
            "model.delete_potential_transformer",
            "model.delete_pt",
            "model.create_relay",
            "model.delete_relay",
        }
        if command_type in in_place_protection_equipment_commands:
            configuration_service = getattr(self, "protection_configuration_service", None)
            previous_runtime = getattr(self, "protection_runtime", None)
            if (
                configuration_service is None
                or configuration_service.configuration is None
                or network is None
                or previous_runtime is None
                or previous_runtime.network is not network
                or previous_runtime.configuration is not configuration_service.configuration
                or previous_runtime.activation_generation != self.project_lifecycle.activation_generation
            ):
                raise RuntimeError(
                    "An in-place Protection equipment mutation requires the active composed runtime and configuration."
                )
            previous_equipment_snapshot = previous_runtime.equipment_state_snapshot
            if previous_equipment_snapshot is None:
                raise RuntimeError(
                    "Active Protection runtime has no equipment-state baseline for an in-place mutation."
                )
            previous_runtime.refresh_equipment_state_snapshot()
            transaction.record_rollback_finalizer(
                lambda runtime=previous_runtime, snapshot=previous_equipment_snapshot:
                    runtime.restore_equipment_state_snapshot(snapshot)
            )
        elif (
            command_type in protection_runtime_recomposition_commands
            or (command_type == "network.commit_draft" and draft_protection_equipment_changed)
            or insertion_protection_equipment_changed
        ):
            configuration_service = getattr(self, "protection_configuration_service", None)
            channel_service = self._measurement_channel_service
            if configuration_service is None or configuration_service.configuration is None:
                raise RuntimeError("Protection configuration service is unavailable during transactional recomposition.")
            if channel_service is None:
                raise RuntimeError("Measurement channel service is unavailable during transactional recomposition.")
            if network is None:
                raise RuntimeError("Active Network is unavailable during transactional protection recomposition.")
            previous_runtime = getattr(self, "protection_runtime", None)
            candidate_runtime = ProtectionRuntime(network, configuration_service.configuration, activation_generation=self.project_lifecycle.activation_generation, snapshot_issuance_capability=self._directional_snapshot_issuance_capability)
            candidate_runtime.compose(channel_service.channels)
            self.protection_runtime = candidate_runtime
            transaction.record_undo(
                lambda previous=previous_runtime: setattr(self, "protection_runtime", previous)
            )
        if command_type == INSERT_EQUIPMENT_INTO_CONNECTION:
            if self._sld_service is not None:
                metadata = result.metadata
                self._sld_service.reconcile_insertion(
                    connection_id=str(metadata["connection_id"]),
                    equipment_id=str(metadata["equipment_id"]),
                    equipment_type=str(metadata["equipment_type"]),
                    insertion_position=tuple(metadata["insertion_position"]),
                    orientation=float(metadata["orientation"]),
                    segment_index=int(metadata["segment_index"]),
                    route_geometry=metadata["route_geometry"],
                    input_endpoint=dict(metadata["input_endpoint"]),
                    output_endpoint=dict(metadata["output_endpoint"]),
                    replacement_connection_ids=tuple(metadata["replacement_connection_ids"]),
                    terminal_anchors=metadata.get("terminal_anchors"),
                    transaction=transaction,
                )
            return
        if command_type == ATTACH_VOLTAGE_INSTRUMENT_SHUNT:
            if self._sld_service is not None:
                metadata = result.metadata
                equipment_id = str(metadata["equipment_id"])
                node_id = str(metadata["sld_node_id"])
                terminal_mapping = tuple(metadata.get("terminal_mapping", ()))
                connections = tuple(metadata.get("connections", ()))
                if (
                    metadata.get("shunt_attachment") is not True
                    or str(metadata.get("equipment_type", "")).strip().lower()
                    not in {"potential_transformer", "cvt"}
                    or len(terminal_mapping) != 2
                    or len(set(str(role) for role in terminal_mapping)) != 2
                    or len(connections) != 2
                ):
                    raise ValueError(
                        "PT/CVT SLD projection requires one shunt instrument and "
                        "exactly two distinct primary terminal mappings and leads."
                    )
                sld_connection_ids = []
                core_connection_ids = []
                projected_terminal_roles = []
                for item in connections:
                    if not isinstance(item, Mapping):
                        raise TypeError("PT/CVT projection lead metadata must be a mapping.")
                    sld_connection_id = str(item.get("sld_connection_id", "")).strip()
                    core_connection_id = str(item.get("connection_id", "")).strip()
                    if not sld_connection_id or not core_connection_id:
                        raise ValueError("PT/CVT projection leads require SLD and Core connection identities.")
                    sld_connection_ids.append(sld_connection_id)
                    core_connection_ids.append(core_connection_id)
                    endpoints = (item.get("endpoint_a"), item.get("endpoint_b"))
                    instrument_endpoints = tuple(
                        endpoint for endpoint in endpoints
                        if isinstance(endpoint, Mapping)
                        and str(endpoint.get("kind", "")).strip().lower() == "terminal"
                        and str(endpoint.get("object_id", "")).strip() == equipment_id
                    )
                    if len(instrument_endpoints) != 1:
                        raise ValueError(
                            "Each PT/CVT primary projection lead must identify exactly "
                            "one terminal on the shunt instrument."
                        )
                    role = str(instrument_endpoints[0].get("terminal_role", "")).strip()
                    if not role:
                        raise ValueError("PT/CVT primary projection lead has no terminal role.")
                    projected_terminal_roles.append(role)
                if (
                    len(set(sld_connection_ids)) != 2
                    or len(set(core_connection_ids)) != 2
                    or set(projected_terminal_roles) != set(str(role) for role in terminal_mapping)
                ):
                    raise ValueError(
                        "PT/CVT projection lead identities and terminal roles must be "
                        "unique and match the canonical two-terminal insertion contract."
                    )
                if self._sld_service.document.model.get_node_by_equipment_id_optional(equipment_id) is not None:
                    raise ValueError(f"SLD node already exists for shunt instrument {equipment_id!r}.")
                self._sld_service.execute(
                    AddSLDNodeCommand(
                        node_id=node_id, equipment_id=equipment_id,
                        x=float(metadata["insertion_position"][0]), y=float(metadata["insertion_position"][1]),
                        presentation_owner="projection", projection_source="voltage_instrument_shunt",
                        element_type=str(metadata["equipment_type"]),
                        presentation_rotation=float(metadata["orientation"]),
                        presentation_properties={"position_owner": "engineer"},
                        layer_id=str(metadata["layer_id"]),
                        correlation_id=command.correlation_id, causation_id=command.command_id,
                    ),
                    transaction,
                    authoritative_value=context.network.get_by_identity(equipment_id),
                )
                for item in connections:
                    connection_id = str(item["sld_connection_id"])
                    if self._sld_service.document.model.get_connection_optional(connection_id) is not None:
                        raise ValueError(f"SLD connection identity collision for shunt lead {connection_id!r}.")
                    source_endpoint = self._sld_endpoint_for_committed_mapping(item["endpoint_a"])
                    target_endpoint = self._sld_endpoint_for_committed_mapping(item["endpoint_b"])
                    self._sld_service.execute(
                        AddSLDConnectionCommand(
                            connection_id=connection_id,
                            source_node_id=source_endpoint["node_id"], target_node_id=target_endpoint["node_id"],
                            source_endpoint=source_endpoint, target_endpoint=target_endpoint,
                            connection_kind="SIMPLE_WIRE", presentation_owner="projection",
                            projection_source="voltage_instrument_shunt",
                            core_connection_id=str(item["connection_id"]), layer_id=str(item["layer_id"]),
                            correlation_id=command.correlation_id, causation_id=command.command_id,
                        ),
                        transaction,
                    )
            return
        if command_type == "network.commit_draft":
            if self._sld_service is not None:
                # Draft presentation is authoring state. A successful commit
                # receives one deterministic projection identity per Core
                # equipment; no sld-draft-* node survives as a second object.
                for item in tuple(result.metadata.get("created_elements", ())):
                    core_id = str(item["core_id"])
                    node_id = str(item.get("sld_node_id") or f"sld-core-{core_id}")
                    existing_by_equipment = self._sld_service.document.model.get_node_by_equipment_id_optional(core_id)
                    if existing_by_equipment is not None:
                        self._sld_service.execute(
                            RemoveSLDNodeCommand(node_id=existing_by_equipment.node_id),
                            transaction,
                        )
                    existing = self._sld_service.document.model.get_node_optional(node_id)
                    if existing is not None:
                        self._sld_service.execute(
                            RemoveSLDNodeCommand(node_id=node_id),
                            transaction,
                        )
                    x, y = item.get("x"), item.get("y")
                    draft_presentation = item.get("presentation")
                    symbol_presentation = (
                        dict(draft_presentation)
                        if isinstance(draft_presentation, Mapping)
                        and isinstance(draft_presentation.get("symbol_id"), str)
                        and draft_presentation["symbol_id"].strip()
                        else None
                    )
                    draft_rotation = (
                        draft_presentation.get(
                            "rotation",
                            draft_presentation.get("orientation"),
                        )
                        if symbol_presentation is None and isinstance(draft_presentation, Mapping)
                        else None
                    )
                    if x is not None and y is not None:
                        self._sld_service.execute(
                            AddSLDNodeCommand(
                                node_id=node_id,
                                equipment_id=core_id,
                                x=float(x),
                                y=float(y),
                                presentation_owner="projection",
                                projection_source="network.commit_draft",
                                element_type=str(item["element_type"]),
                                presentation=symbol_presentation,
                                presentation_rotation=draft_rotation,
                                presentation_properties={"position_owner": "engineer"},
                                correlation_id=command.correlation_id,
                                causation_id=command.command_id,
                            ),
                            transaction,
                            authoritative_value=context.network.get_by_identity(core_id),
                        )

                for item in tuple(result.metadata.get("committed_connections", ())):
                    connection_id = str(
                        item.get("sld_connection_id")
                        or self._sld_service.presentation_connection_id(str(item["connection_id"]))
                    )
                    source_endpoint = self._sld_endpoint_for_committed_mapping(item["endpoint_a"])
                    target_endpoint = self._sld_endpoint_for_committed_mapping(item["endpoint_b"])
                    if self._sld_service.rebind_orphaned_simple_wire(
                        core_connection_id=str(item["connection_id"]),
                        source_endpoint=source_endpoint,
                        target_endpoint=target_endpoint,
                        transaction=transaction,
                    ):
                        continue
                    existing = self._sld_service.document.model.get_connection_optional(connection_id)
                    if existing is not None:
                        raise ValueError(
                            f"SLD connection identity collision for committed connection {connection_id!r}."
                        )
                    self._sld_service.execute(
                        AddSLDConnectionCommand(
                            connection_id=connection_id,
                            source_node_id=source_endpoint["node_id"],
                            target_node_id=target_endpoint["node_id"],
                            source_endpoint=source_endpoint,
                            target_endpoint=target_endpoint,
                            connection_kind="SIMPLE_WIRE",
                            route=item.get("route") or None,
                            presentation_owner="projection",
                            projection_source="network.commit_draft",
                            core_connection_id=str(item["connection_id"]),
                            layer_id=str(item.get("layer_id") or "default"),
                            correlation_id=command.correlation_id,
                            causation_id=command.command_id,
                        ),
                        transaction,
                    )
            return

        command_type = command.command_type

        if command_type == "connectivity.reconnect_simple_wire":
            lifecycle = self.project_lifecycle
            active_context = lifecycle.context
            active_presentation = self.presentation
            if (
                active_context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE"
                or active_context.project_id != command.payload.get("project_id")
                or lifecycle.activation_generation != command.payload.get("activation_generation")
                or getattr(active_presentation, "document_id", None) != command.payload.get("document_id")
            ):
                raise RuntimeError("Committed Simple Wire reconnect belongs to a stale project activation or SLD document.")
            if self._sld_service is None:
                raise RuntimeError("Committed Simple Wire reconnect requires the active SLD presentation service.")
            metadata = result.metadata
            self._sld_service.reconcile_simple_wire_endpoint_reconnection(
                connection_id=str(metadata["connection_id"]),
                endpoint_a=metadata["endpoint_a"],
                endpoint_b=metadata["endpoint_b"],
                end=str(metadata["reconnected_end"]),
                transaction=transaction,
            )
            return

        if self._sld_service is None:
            return

        if command_type == "connectivity.replace_committed_simple_wire":
            metadata = result.metadata
            self._sld_service.reconcile_committed_branch_replacement(
                replaced_connection_id=str(metadata["replaced_connection_id"]),
                branch_id=str(metadata["branch_id"]),
                branch_kind=str(metadata["branch_kind"]),
                core_object=result.value,
                transaction=transaction,
                correlation_id=command.correlation_id,
                causation_id=command.command_id,
            )
            return

        if command_type in {
            "connectivity.create_simple_wire",
            "model.create_line",
            "model.create_cable",
        }:
            self._coordinate_connection_pre_commit(command, transaction, result)
            return

        if command_type in {
            "connectivity.remove_simple_wire",
            "model.delete_line",
            "model.delete_cable",
        }:
            connection_id = str(
                command.payload.get("connection_id")
                or command.payload.get("line_id")
                or command.payload.get("cable_id")
                or ""
            )
            if connection_id:
                self._sld_service.reconcile_connection_delete(
                    connection_id=connection_id,
                    transaction=transaction,
                )
                if command_type in {"model.delete_line", "model.delete_cable"}:
                    self._sld_service.reconcile_element_delete(
                        equipment_id=connection_id,
                        transaction=transaction,
                    )

        if not command_type.startswith("model."):
            return

        action = self._action_from_command_type(command_type)
        element_id = self._element_id(command)
        element_type = self._element_type(command)
        if element_id is None or element_type is None:
            return

        if action == "delete":
            self._sld_service.reconcile_element_delete(
                equipment_id=element_id,
                transaction=transaction,
            )
            return

        if action != "create":
            if action == "update":
                # The originating mutation handler has already changed Core
                # inside this transaction and returns the authoritative
                # transaction-visible object through ApplicationResult.value.
                # Pre-commit reconciliation must consume that result directly;
                # Application ReadModels are post-mutation read-side views and
                # are never authoritative evidence for an open transaction.
                updated_object = result.value
                if updated_object is None:
                    raise ValueError(
                        f"Update command {command_type!r} returned no "
                        "transaction-visible authoritative value."
                    )
                updated_object_id = getattr(updated_object, "id", None)
                if updated_object_id is None or str(updated_object_id) != element_id:
                    raise ValueError(
                        f"Updated equipment identity mismatch: expected {element_id!r}, "
                        f"got {updated_object_id!r}."
                    )
                self._sld_service.reconcile_element_update(
                    equipment_id=element_id,
                    element_type=element_type,
                    core_object=updated_object,
                    transaction=transaction,
                )
            return

        # Placement commands carry presentation coordinates while Core remains
        # authoritative for electrical identity. A generated SLD node is
        # projection-owned; only the explicit position field is engineer-owned.
        x = command.payload.get("presentation_x")
        y = command.payload.get("presentation_y")
        if x is None and command_type == "model.create_bus":
            x = command.payload.get("x")
        if y is None and command_type == "model.create_bus":
            y = command.payload.get("y")
        if x is None or y is None:
            return

        # Creation reconciliation runs before Transaction.commit().  The
        # handler result is the authoritative transaction-visible handoff:
        # ApplicationResult.value is the Core object returned by the mutation
        # service, while read models remain post-mutation read-side adapters.
        # Never require a read model to prove a creation here.
        created_object = result.value
        created_object_id = getattr(created_object, "id", None)
        if created_object_id is None or str(created_object_id) != element_id:
            raise ValueError(
                f"Created equipment identity mismatch: expected {element_id!r}, "
                f"got {created_object_id!r}."
            )
        source = "core_transaction"

        existing = self._sld_service.document.model.get_node_by_equipment_id_optional(element_id)
        if existing is not None:
            if existing.properties.get("presentation_owner") == "engineer" and existing.properties.get("projection_source") is None:
                # An explicitly authored presentation already exists. Preserve
                # it; semantic reconciliation remains active on later updates.
                return
            if existing.properties.get("projection_source") != source:
                raise ValueError(
                    f"Placement projection ownership collision for equipment ID: {element_id!r}"
                )
            return

        presentation_properties = dict(command.payload.get("presentation_properties", {}))
        presentation_properties["position_owner"] = "engineer"
        projection_result = self._sld_service.execute(
            AddSLDNodeCommand(
                node_id=self._new_sld_node_id(),
                equipment_id=element_id,
                x=float(x),
                y=float(y),
                presentation_owner="projection",
                projection_source=source,
                element_type=element_type,
                presentation_properties=presentation_properties,
                correlation_id=command.correlation_id,
                causation_id=command.command_id,
            ),
            transaction,
            authoritative_value=created_object,
        )
        if not projection_result.success:
            raise RuntimeError(projection_result.message)

    def _sld_endpoint_for_committed_mapping(self, mapping: Any) -> dict[str, Any]:
        """Translate DraftNetwork endpoint identity into the canonical SLD projection schema."""
        if not isinstance(mapping, Mapping):
            raise TypeError("Committed draft endpoint mapping must be a mapping.")
        kind = str(mapping.get("kind") or "")
        object_id = str(mapping.get("object_id") or "")
        if not object_id:
            raise ValueError("Committed endpoint mapping requires a non-empty object_id.")
        node_id = self._sld_node_id_for_endpoint_mapping(mapping)
        if kind == "bus":
            attachment_id = mapping.get("attachment_id")
            if not isinstance(attachment_id, str) or not attachment_id:
                raise ValueError("Committed Bus endpoint requires attachment_id.")
            return {
                "kind": "bus",
                "node_id": node_id,
                "equipment_id": None,
                "terminal_role": None,
                "bus_id": object_id,
                "attachment_id": attachment_id,
            }
        if kind == "terminal":
            terminal_role = mapping.get("terminal_role")
            if not isinstance(terminal_role, str) or not terminal_role:
                raise ValueError("Committed terminal endpoint requires terminal_role.")
            return {
                "kind": "equipment",
                "node_id": node_id,
                "equipment_id": object_id,
                "terminal_role": terminal_role,
                "bus_id": None,
                "attachment_id": None,
            }
        raise ValueError(f"Unsupported committed draft endpoint kind: {kind!r}.")

    def _sld_node_id_for_endpoint_mapping(self, mapping: Any) -> str:
        if self._sld_service is None:
            raise RuntimeError("SLD service is required for endpoint projection.")
        object_id = str(mapping.get("object_id") or "")
        if not object_id:
            raise ValueError("Committed endpoint mapping requires a non-empty object_id.")
        nodes = tuple(
            node for node in self._sld_service.document.model.nodes
            if str(getattr(node, "equipment_id", "") or "") == object_id
        )
        if not nodes:
            raise ValueError(f"No SLD presentation node exists for committed endpoint object {object_id!r}.")
        if len(nodes) != 1:
            raise ValueError(
                f"Ambiguous SLD presentation node identity for committed endpoint object {object_id!r}: "
                f"{len(nodes)} nodes match."
            )
        return str(nodes[0].node_id)

    def _new_sld_node_id(self) -> str:
        """Generate an independent persistent SLD identity.

        SLD node identity is presentation/document identity and must never be
        derived from authoritative Core equipment identity. The generated ID
        is persisted by SLDService and therefore remains stable across reloads.
        """
        if self._sld_service is None:
            raise RuntimeError("SLD service is required for SLD node identity generation.")
        model = self._sld_service.document.model
        while True:
            node_id = f"sld-node-{uuid4()}"
            if not model.has_node(node_id):
                return node_id

    def _coordinate_connection_pre_commit(self, command: Command, transaction: Any, result: ApplicationResult | None = None) -> None:
        """Create the semantic SLD connection companion before Core commit."""
        if self._sld_service is None:
            return

        if command.command_type == "connectivity.create_simple_wire":
            source_ref = command.payload["endpoint_a"]
            target_ref = command.payload["endpoint_b"]
            connection_id = str(command.payload["connection_id"])
            connection_kind = "SIMPLE_WIRE"
        else:
            source_ref = command.payload["endpoint_from"]
            target_ref = command.payload["endpoint_to"]
            connection_id = str(command.payload.get("line_id") or command.payload.get("cable_id"))
            connection_kind = "CABLE" if command.command_type == "model.create_cable" else "LINE"

        if command.command_type in {"model.create_line", "model.create_cable"}:
            if result is None or result.value is None:
                raise ValueError("Line/Cable creation projection requires its authoritative Core result.")
            if source_ref is None and target_ref is None:
                self._sld_service.reconcile_core_branch_create(
                    branch_id=connection_id,
                    branch_kind=connection_kind.lower(),
                    core_object=result.value,
                    source_endpoint=None,
                    target_endpoint=None,
                    source_node_id=None,
                    target_node_id=None,
                    transaction=transaction,
                    x=command.payload.get("presentation_x"),
                    y=command.payload.get("presentation_y"),
                    correlation_id=command.correlation_id,
                    causation_id=command.command_id,
                )
                return
            if source_ref is None or target_ref is None:
                # A branch may be authored before either or both terminals are
                # electrically connected. Preserve the equipment placement;
                # do not invent the missing endpoint or a partial lead.
                self._sld_service.reconcile_core_branch_create(
                    branch_id=connection_id,
                    branch_kind=connection_kind.lower(),
                    core_object=result.value,
                    source_endpoint=None,
                    target_endpoint=None,
                    source_node_id=None,
                    target_node_id=None,
                    transaction=transaction,
                    x=command.payload.get("presentation_x"),
                    y=command.payload.get("presentation_y"),
                    correlation_id=command.correlation_id,
                    causation_id=command.command_id,
                )
                return

            def canonical_branch_endpoint(value: Any) -> EndpointReference:
                if isinstance(value, EndpointReference):
                    return value
                if isinstance(value, TopologyEndpointReference):
                    if value.is_terminal and isinstance(value.terminal_reference, EndpointReference):
                        return value.terminal_reference
                    if value.is_bus and isinstance(value.bus_reference, EndpointReference):
                        return value.bus_reference
                raise ValueError("Line/Cable endpoints must be canonical Bus or equipment terminal references.")

            source_ref = canonical_branch_endpoint(source_ref)
            target_ref = canonical_branch_endpoint(target_ref)
            if source_ref == target_ref:
                raise ValueError("Line/Cable endpoints must be distinct.")
            source = self._sld_endpoint_for_reference(source_ref)
            target = self._sld_endpoint_for_reference(target_ref)
            self._sld_service.reconcile_core_branch_create(
                branch_id=connection_id,
                branch_kind=connection_kind.lower(),
                core_object=result.value,
                source_endpoint=source,
                target_endpoint=target,
                source_node_id=source["node_id"],
                target_node_id=target["node_id"],
                transaction=transaction,
                x=command.payload.get("presentation_x"),
                y=command.payload.get("presentation_y"),
                correlation_id=command.correlation_id,
                causation_id=command.command_id,
            )
            return

        # Simple Wire commands normalize their endpoints to topology-level
        # references before reaching Application. Unwrap only the explicitly
        # declared terminal/Bus payload; never infer an endpoint from graphics
        # coordinates or silently map a Junction to a terminal.
        def sld_endpoint_reference(value: Any) -> EndpointReference:
            if isinstance(value, EndpointReference):
                return value
            if isinstance(value, TopologyEndpointReference):
                if value.is_terminal:
                    endpoint = value.terminal_reference
                    if isinstance(endpoint, EndpointReference) and endpoint.is_terminal:
                        return endpoint
                    raise ValueError(
                        "Terminal topology endpoint does not contain a valid canonical terminal reference."
                    )
                if value.is_bus:
                    endpoint = value.bus_reference
                    if isinstance(endpoint, EndpointReference) and endpoint.is_bus:
                        return endpoint
                    raise ValueError(
                        "Bus topology endpoint does not contain a valid canonical Bus attachment reference."
                    )
                if value.is_junction:
                    raise ValueError(
                        "SLD connection projection does not support Junction endpoints; "
                        "a dedicated Junction presentation contract is required."
                    )
                raise ValueError(
                    f"Unsupported topology endpoint kind for SLD projection: {value.kind!r}."
                )
            raise ValueError(
                "Connection commands require canonical EndpointReference or "
                "TopologyEndpointReference endpoints."
            )

        source_ref = sld_endpoint_reference(source_ref)
        target_ref = sld_endpoint_reference(target_ref)
        if source_ref == target_ref:
            raise ValueError("Connection endpoints must be distinct.")

        source = self._sld_endpoint_for_reference(source_ref)
        target = self._sld_endpoint_for_reference(target_ref)

        # Core connection identity and persistent SLD presentation identity
        # are separate contracts. Draft commit already uses this mapping; direct
        # Simple Wire commands must use it too so activation audits, deletion,
        # undo/redo, and draft-commit projection resolve the same companion.
        sld_connection_id = (
            self._sld_service.presentation_connection_id(connection_id)
            if command.command_type == "connectivity.create_simple_wire"
            else connection_id
        )
        if command.command_type == "connectivity.create_simple_wire" and self._sld_service.rebind_orphaned_simple_wire(
            core_connection_id=connection_id,
            source_endpoint=source,
            target_endpoint=target,
            transaction=transaction,
        ):
            return

        projection_result = self._sld_service.execute(
            AddSLDConnectionCommand(
                connection_id=sld_connection_id,
                source_node_id=source["node_id"],
                target_node_id=target["node_id"],
                source_endpoint=source,
                target_endpoint=target,
                route=command.payload.get("presentation_route") or {
                    "routing_mode": "orthogonal",
                    "ownership": "auto",
                    "points": [],
                },
                connection_kind=connection_kind,
                presentation_owner="projection",
                projection_source="core_transaction",
                core_connection_id=connection_id,
                layer_id=str(command.payload.get("presentation_layer_id") or "default"),
                correlation_id=command.correlation_id,
                causation_id=command.command_id,
            ),
            transaction,
        )
        if not projection_result.success:
            raise RuntimeError(projection_result.message)

    def _sld_endpoint_for_reference(self, reference: EndpointReference) -> dict[str, Any]:
        """Resolve an immutable Core endpoint reference to semantic SLD identity only."""
        if self._sld_service is None:
            raise RuntimeError("SLD service is required for endpoint presentation coordination.")

        nodes = tuple(
            node for node in self._sld_service.document.model.nodes
            if str(getattr(node, "equipment_id", "") or "") == str(reference.object_id)
        )
        if not nodes:
            raise ValueError(
                f"No SLD presentation node exists for endpoint object {reference.object_id!r}."
            )
        if len(nodes) != 1:
            raise ValueError(
                f"Ambiguous SLD presentation node identity for endpoint object {reference.object_id!r}: "
                f"{len(nodes)} nodes match."
            )
        node = nodes[0]

        if reference.is_bus:
            attachment_id = getattr(reference, "attachment_id", None)
            if not isinstance(attachment_id, str) or not attachment_id:
                raise ValueError("Bus connection endpoints require attachment_id.")
            return {
                "kind": "bus",
                "node_id": str(node.node_id),
                "equipment_id": None,
                "terminal_role": None,
                "bus_id": str(reference.object_id),
                "attachment_id": attachment_id,
            }

        return {
            "kind": "equipment",
            "node_id": str(node.node_id),
            "equipment_id": str(reference.object_id),
            "terminal_role": str(reference.terminal_role),
            "bus_id": None,
            "attachment_id": None,
        }

    def mark_project_persisted(self) -> ProjectRevision: return self._revision_service.mark_persisted()
    def record_presentation_change(self) -> ProjectRevision: return self._revision_service.record_presentation_change()

    def validate_project(self) -> ValidationResult:
        context = self.project_lifecycle.context
        if context is None: raise RuntimeError("Validation requires an active project.")

        sld_connection_diagnostics: list[dict[str, Any]] = []
        presentation_configuration = self.project_lifecycle.capture_presentation_configuration()
        collection_provider = presentation_configuration.collection_snapshot_provider
        if callable(collection_provider):
            try:
                collection = collection_provider()
                presentation_documents = tuple(getattr(collection, "documents", ()))
                if not presentation_documents and self.presentation is not None:
                    sld_connection_diagnostics.append({
                        "code": "SLD_PRESENTATION_COLLECTION_UNAVAILABLE",
                        "reason": "The presentation collection is empty while an active presentation exists.",
                    })
                    presentation_documents = (self.presentation,)
                if self.presentation is not None and not any(
                    document is self.presentation for document in presentation_documents
                ):
                    sld_connection_diagnostics.append({
                        "code": "SLD_ACTIVE_PRESENTATION_NOT_IN_COLLECTION",
                        "document_id": str(getattr(self.presentation, "document_id", "")),
                        "reason": "Application.presentation is not a member of the project presentation collection.",
                    })
                    presentation_documents = (*presentation_documents, self.presentation)
                collection_active = getattr(collection, "active_document", None)
                if self.presentation is not None and collection_active is not self.presentation:
                    sld_connection_diagnostics.append({
                        "code": "SLD_ACTIVE_PRESENTATION_COLLECTION_MISMATCH",
                        "document_id": str(getattr(self.presentation, "document_id", "")),
                        "reason": "The collection active document does not match Application.presentation.",
                    })
            except Exception as exc:
                presentation_documents = (self.presentation,) if self.presentation is not None else ()
                sld_connection_diagnostics.append({
                    "code": "SLD_PRESENTATION_COLLECTION_AUDIT_FAILED",
                    "reason": f"{type(exc).__name__}: {exc}",
                })
        else:
            presentation_documents = (self.presentation,) if self.presentation is not None else ()
            if self.presentation is not None:
                sld_connection_diagnostics.append({
                    "code": "SLD_PRESENTATION_COLLECTION_UNAVAILABLE",
                    "document_id": str(getattr(self.presentation, "document_id", "")),
                    "reason": "The Application presentation contract has no collection snapshot provider.",
                })

        valid_presentation_documents: list[Any] = []
        seen_document_ids: set[str] = set()
        for document in presentation_documents:
            document_id = str(getattr(document, "document_id", "") or "")
            if not document_id:
                sld_connection_diagnostics.append({
                    "code": "SLD_DOCUMENT_ID_INVALID",
                    "reason": "A project presentation document has no stable document_id.",
                })
                continue
            if document_id in seen_document_ids:
                sld_connection_diagnostics.append({
                    "code": "SLD_PRESENTATION_DOCUMENT_ID_DUPLICATE",
                    "document_id": document_id,
                    "reason": "The project presentation collection contains duplicate document identities.",
                })
            else:
                seen_document_ids.add(document_id)
            if getattr(document, "project_id", None) != context.project_id:
                sld_connection_diagnostics.append({
                    "code": "SLD_DOCUMENT_PROJECT_MISMATCH",
                    "document_id": document_id,
                    "reason": "Presentation document belongs to a different project identity.",
                })
                continue
            valid_presentation_documents.append(document)
        presentation_documents = tuple(valid_presentation_documents)

        sld_service = getattr(self, "_sld_service", None)
        if presentation_documents:
            if sld_service is None or not bool(getattr(sld_service, "is_bound", False)):
                for document in presentation_documents:
                    sld_connection_diagnostics.append({
                        "code": "SLD_CONNECTION_AUDIT_UNAVAILABLE",
                        "document_id": str(document.document_id),
                        "reason": "No bound Application SLDService is available for the presentation collection.",
                    })
            else:
                try:
                    sld_connection_diagnostics.extend(
                        sld_service.audit_simple_wire_projection(
                            self.project_lifecycle.network,
                            documents=presentation_documents,
                        )
                    )
                except Exception as exc:
                    sld_connection_diagnostics.append({
                        "code": "SLD_CONNECTION_AUDIT_FAILED",
                        "reason": f"{type(exc).__name__}: {exc}",
                    })
        elif self.presentation is None:
            sld_connection_diagnostics.append({
                "code": "SLD_PRESENTATION_COLLECTION_UNAVAILABLE",
                "reason": "The active project has no presentation document to validate.",
            })

        result = self.validation_service.validate_project(
            context=context,
            presentation=self.presentation,
            presentation_documents=tuple(presentation_documents),
            sld_connection_diagnostics=tuple(sld_connection_diagnostics),
        )
        scoped = replace(result, project_id=context.project_id, activation_generation=self.project_lifecycle.activation_generation)
        self._event_bus.publish(ValidationChanged(metadata={
            "valid": scoped.valid,
            "errors": scoped.summary.errors,
            "warnings": scoped.summary.warnings,
            "model_revision": scoped.model_revision,
            "topology_revision": scoped.topology_revision,
            "project_id": scoped.project_id,
            "activation_generation": scoped.activation_generation,
        }))
        return scoped

    def read_validation(self) -> ValidationResult | None:
        result = self.validation_service.read_validation()
        if result is None: return None
        context = self.project_lifecycle.context
        if context is None: return None
        return replace(result, project_id=context.project_id, activation_generation=self.project_lifecycle.activation_generation)

    def execute_control_cycle(
        self,
        *,
        simulation_time: float | None = None,
        external_inputs: Mapping[str, Mapping[str, Any]] | None = None,
        context: ControlExecutionContext | None = None,
        timestamp_domain: str | None = None,
        interlock_inputs: Mapping[str, Mapping[str, Any]] | None = None,
        cancellation_event: Event | None = None,
    ) -> ControlCycleResult:
        """Execute one Control cycle through the canonical Application-owned runtime.

        When project MeasurementChannels feed Control, the cycle domain is
        anchored to the configured MeasurementChannelService clock domain.
        The supplied simulation_time must be expressed in that same domain.
        """
        self._ensure_active()
        # Hold the same re-entrant boundary used by Application.execute() for
        # the entire read/evaluate/interlock/dispatch sequence. Control dispatch
        # re-enters Application.execute on this thread; external user/script
        # commands must not mutate switching state between permissive evaluation
        # and the resulting canonical switching command(s).
        with self._execution_lock:
            if (
                self._control_scheduler_state == "running"
                and not self._control_scheduler_cycle_in_flight
            ):
                raise RuntimeError(
                    "The periodic Control scheduler owns cycle execution; stop or pause it before manual execution."
                )
            lifecycle = self.project_lifecycle
            active_context = lifecycle.context
            if active_context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Control cycle execution requires an active project.")
            runtime_generation = self._control_runtime_generation
            cycle_source_revision = self.revision
            configuration = self.control_service.configuration
            if configuration.project_id != active_context.project_id:
                raise RuntimeError("Control configuration project_id does not match the active project.")
            if (
                self._control_signal_mapping is not None
                and self._control_signal_mapping_project_id != active_context.project_id
            ):
                raise RuntimeError("Control signal mapping belongs to a different project; reconfigure it for the active project.")
            engine = self.control_engine
            if engine.configuration is not configuration:
                raise RuntimeError("ControlEngine configuration is not the active Application Control configuration.")
            if engine.logic_engine is not self.control_service.program.engine:
                raise RuntimeError("ControlEngine LogicEngine is not the active LadderProgram.engine.")
            if engine.activation_generation != lifecycle.activation_generation:
                raise RuntimeError("ControlEngine activation generation is stale for the active project.")
            t = context.simulation_time if context is not None else simulation_time
            clock_scope = (
                active_context.project_id,
                lifecycle.activation_generation,
                id(configuration),
            )
            if self._control_clock_scope != clock_scope:
                self._control_clock_scope = clock_scope
                self._control_simulation_time = 0.0
            if t is not None:
                if isinstance(t, bool) or not isinstance(t, (int, float)) or not isfinite(t):
                    raise ValueError("Control simulation_time must be a finite numeric value.")
                if float(t) < self._control_simulation_time:
                    raise ValueError(
                        "Control simulation time cannot move backwards within the active "
                        f"project/runtime clock (current={self._control_simulation_time:g}, requested={float(t):g})."
                    )
                t = float(t)
            measurement_bound = (
                self._control_signal_mapping is not None
                and any(binding.source.domain == "measurement" for binding in self._control_signal_mapping.bindings)
            )
            if measurement_bound:
                trusted_domain = self.measurement_channel_service.clock_domain
                if not isinstance(trusted_domain, str) or not trusted_domain.strip():
                    raise RuntimeError("Measurement-backed Control requires a configured trusted MeasurementChannel clock domain.")
                if timestamp_domain is not None and timestamp_domain != trusted_domain:
                    raise ValueError("Control timestamp_domain does not match the Application MeasurementChannel clock domain.")
                if t is None:
                    raise ValueError("Measurement-backed Control requires an explicit cycle time in the trusted clock domain.")
                timestamp_domain = trusted_domain
            scope = self._project_scope_metadata()
            self._event_bus.publish(ControlExecutionStarted(metadata={**scope, "simulation_time": t}))
            try:
                result = self.control_cycle.execute(
                    simulation_time=simulation_time,
                    external_inputs=external_inputs,
                    context=context,
                    timestamp_domain=timestamp_domain,
                    interlock_inputs=interlock_inputs,
                    cancellation_event=cancellation_event,
                )
            except ControlCycleCancelled:
                raise
            except Exception as exc:
                failure_metadata = {
                    **scope,
                    "simulation_time": t,
                    "error": str(exc),
                    "error_type": type(exc).__name__,
                }
                if isinstance(exc, ControlSignalResolutionError):
                    # Keep per-source resolution failures machine-readable at the
                    # established Application event boundary; re-raise unchanged
                    # so callers retain the original exception and traceback.
                    failure_metadata["diagnostics"] = exc.diagnostics
                self._event_bus.publish(ControlExecutionFailed(metadata=failure_metadata))
                raise
            self._control_simulation_time = result.simulation_time
            feedback_not_before = None
            feedback_timestamp_domain = None
            if configuration.feedback_bindings and self._measurement_channel_service is not None:
                try:
                    feedback_not_before, feedback_timestamp_domain = (
                        self._measurement_channel_service.trusted_time()
                    )
                except PermissionError:
                    # Control execution remains valid, but no physical
                    # acknowledgement can be issued without a trusted fence.
                    pass
            self._event_bus.publish(ControlExecutionCompleted(metadata={
                **scope,
                "simulation_time": result.simulation_time,
                "executed_count": len(result.execution.executed_decisions),
                "blocked_count": len(result.execution.blocked_decisions),
                "failed_count": len(result.execution.failed_decisions),
            }))
            self._event_bus.publish(ControlStateChanged(metadata={
                **scope,
                "simulation_time": result.simulation_time,
                "state": "completed" if not result.execution.failed_decisions else "completed_with_failures",
            }))
            cycle_result = replace(
                result,
                project_id=active_context.project_id,
                activation_generation=lifecycle.activation_generation,
                feedback_not_before=feedback_not_before,
                feedback_timestamp_domain=feedback_timestamp_domain,
                control_runtime_generation=runtime_generation,
                source_revision=cycle_source_revision,
                cycle_id=uuid4(),
            )
            # Report publication is downstream evidence capture: it must never
            # suppress or roll back a successfully completed Control cycle.
            try:
                self.build_control_cycle_report(cycle_result)
            except Exception as report_exc:
                self._event_bus.publish(ControlStateChanged(metadata={
                    **scope,
                    "simulation_time": cycle_result.simulation_time,
                    "report_status": "unavailable",
                    "report_diagnostic": (
                        f"{type(report_exc).__name__}: {report_exc}"
                    ),
                }))
            return cycle_result

    def _control_scheduler_snapshot_unlocked(self) -> Mapping[str, Any]:
        return MappingProxyType({
            "state": self._control_scheduler_state,
            "time_step": self._control_scheduler_step,
            "period_seconds": self._control_scheduler_period,
            "next_due_in": (
                max(0.0, self._control_scheduler_next_due - monotonic())
                if self._control_scheduler_next_due is not None else None
            ),
            "error": self._control_scheduler_error,
            "project_id": (
                self._control_scheduler_scope[0]
                if self._control_scheduler_scope is not None else None
            ),
            "activation_generation": (
                self._control_scheduler_scope[1]
                if self._control_scheduler_scope is not None else None
            ),
        })

    @property
    def control_scheduler_state(self) -> str:
        """Return scheduler state without waiting for an active cycle."""
        if self._control_scheduler_state == "running":
            if self._control_scheduler_cancel.is_set() and self._control_scheduler_cycle_in_flight:
                return "stopping"
            if self._control_scheduler_pause_requested.is_set():
                return "pausing"
        return self._control_scheduler_state

    @property
    def control_scheduler_error(self) -> str | None:
        """Return the latest scheduler error without waiting for an active cycle."""
        return self._control_scheduler_error

    @property
    def control_scheduler_snapshot(self) -> Mapping[str, Any]:
        """Return detached status for the active Application-owned cycle scheduler."""
        with self._execution_lock:
            return self._control_scheduler_snapshot_unlocked()

    def start_control_scheduler(
        self, *, time_step: float, period_seconds: float
    ) -> Mapping[str, Any]:
        """Start periodic Control stepping; the caller only supplies policy values."""
        self._ensure_active()
        for name, value in (("time_step", time_step), ("period_seconds", period_seconds)):
            if (
                isinstance(value, bool) or not isinstance(value, (int, float))
                or not isfinite(value) or value <= 0.0
            ):
                raise ValueError(f"Control scheduler {name} must be finite and positive.")
        with self._execution_lock:
            if self._control_scheduler_state == "running":
                raise RuntimeError(
                    "Manual Control stepping is unavailable while the periodic scheduler is running."
                )
            with self._control_scheduler_future_lock:
                if self._control_manual_future is not None:
                    raise RuntimeError(
                        "Collect the previous manual Control cycle result before starting the scheduler."
                    )
                if self._control_scheduler_future is not None:
                    raise RuntimeError(
                        "Collect the previous scheduled Control cycle result before restarting the scheduler."
                    )
            current_time = self.control_simulation_time
            if current_time is None:
                raise RuntimeError("Control scheduling requires an active project runtime.")
            if self._control_scheduler_state in {"running", "paused"}:
                raise RuntimeError(
                    f"Control scheduler is already {self._control_scheduler_state}."
                )
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            assert context is not None
            self._control_scheduler_scope = (
                context.project_id, lifecycle.activation_generation,
                id(self.control_service.configuration),
            )
            self._control_scheduler_step = float(time_step)
            self._control_scheduler_period = float(period_seconds)
            self._control_scheduler_next_due = monotonic()
            self._control_scheduler_remaining = 0.0
            self._control_scheduler_error = None
            self._control_scheduler_cancel.clear()
            self._control_scheduler_pause_requested.clear()
            with self._control_scheduler_future_lock:
                self._control_scheduler_future = None
            self._control_scheduler_state = "running"
            return self._control_scheduler_snapshot_unlocked()

    def pause_control_scheduler(self) -> Mapping[str, Any]:
        self._ensure_active()
        if self._control_scheduler_state != "running":
            raise RuntimeError("Only a running Control scheduler can be paused.")
        self._control_scheduler_pause_requested.set()
        with self._control_scheduler_future_lock:
            future = self._control_scheduler_future
            pending_worker = future is not None and not future.done()
            if self._control_scheduler_cycle_in_flight or pending_worker:
                snapshot = dict(self._control_scheduler_snapshot_unlocked())
                snapshot["state"] = "pausing"
                return MappingProxyType(snapshot)
            due = self._control_scheduler_next_due
            self._control_scheduler_remaining = (
                max(0.0, due - monotonic()) if due is not None else self._control_scheduler_period
            )
            self._control_scheduler_next_due = None
            self._control_scheduler_state = "paused"
            self._control_scheduler_pause_requested.clear()
            return self._control_scheduler_snapshot_unlocked()

    def resume_control_scheduler(self) -> Mapping[str, Any]:
        self._ensure_active()
        with self._execution_lock:
            if self._control_scheduler_state != "paused":
                raise RuntimeError("Only a paused Control scheduler can be resumed.")
            with self._control_scheduler_future_lock:
                if self._control_manual_future is not None:
                    raise RuntimeError(
                        "Collect the manual Control cycle result before resuming the scheduler."
                    )
                if self._control_scheduler_future is not None:
                    raise RuntimeError(
                        "Collect the paused scheduler cycle result before resuming."
                    )
            self._assert_control_scheduler_scope_unlocked()
            self._control_scheduler_pause_requested.clear()
            self._control_scheduler_next_due = monotonic() + self._control_scheduler_remaining
            self._control_scheduler_remaining = 0.0
            self._control_scheduler_state = "running"
            return self._control_scheduler_snapshot_unlocked()

    def _assert_control_scheduler_scope_unlocked(self) -> None:
        lifecycle = self.project_lifecycle
        context = lifecycle.context
        current = (
            context.project_id, lifecycle.activation_generation,
            id(self.control_service.configuration),
        ) if context is not None and lifecycle.has_project and lifecycle.state == "ACTIVE" else None
        if current is None or current != self._control_scheduler_scope:
            self._control_scheduler_cancel.set()
            self._control_manual_cancel.set()
            self._control_scheduler_state = "stopped"
            self._control_scheduler_next_due = None
            self._control_scheduler_remaining = 0.0
            self._control_scheduler_error = (
                "Control scheduler stopped because the active project/runtime changed."
            )
            raise RuntimeError(self._control_scheduler_error)

    def stop_control_scheduler(self) -> Mapping[str, Any]:
        """Request a non-blocking stop for scheduled or manual Control execution."""
        self._ensure_active()
        self._control_scheduler_cancel.set()
        self._control_scheduler_pause_requested.clear()
        self._control_manual_cancel.set()
        # If no scheduler cycle currently owns execution, stopping can be
        # finalized immediately. Otherwise the worker finalizes state after
        # its cooperative cancellation checkpoint or atomic dispatch boundary.
        if (
            self._control_scheduler_state != "running"
            or not self._control_scheduler_cycle_in_flight
        ):
            self._control_scheduler_state = "stopped"
            self._control_scheduler_next_due = None
            self._control_scheduler_remaining = 0.0
            self._control_scheduler_error = None
        snapshot = dict(self._control_scheduler_snapshot_unlocked())
        snapshot["state"] = self.control_scheduler_state
        return MappingProxyType(snapshot)

    def poll_control_scheduler_async(self) -> Future[ControlCycleResult | None] | None:
        """Submit one due scheduler cycle to the Application-owned worker.

        A completed Future is returned once to the UI poller for result
        collection. The worker publishes only canonical Application events;
        UIUpdateBoundary is responsible for queued projection delivery.
        """
        # This poll path must never acquire the execution lock: the worker
        # owns that lock for the atomic evaluate/dispatch sequence. The small
        # Future lock protects submission/collection without blocking the UI.
        with self._control_scheduler_future_lock:
            if self._control_scheduler_state != "running":
                return None
            future = self._control_scheduler_future
            if future is not None:
                if not future.done():
                    return None
                self._control_scheduler_future = None
                return future
            if self._control_scheduler_cancel.is_set() or self._control_scheduler_pause_requested.is_set():
                return None
            due = self._control_scheduler_next_due
            if due is None or monotonic() < due:
                return None
            self._control_scheduler_future = self._control_scheduler_executor.submit(
                self.poll_control_scheduler
            )
            return None

    def collect_manual_control_cycle_future(self) -> Future[ControlCycleResult] | None:
        """Take a completed manual cycle Future once its UI outcome can be presented."""
        with self._control_scheduler_future_lock:
            future = self._control_manual_future
            if future is None or not future.done():
                return None
            self._control_manual_future = None
            return future

    @property
    def control_manual_cycle_future_pending(self) -> bool:
        """Return whether a manual Control cycle Future is still running."""
        with self._control_scheduler_future_lock:
            future = self._control_manual_future
            return future is not None and not future.done()

    @property
    def control_scheduler_future_pending(self) -> bool:
        """Return whether a scheduler Future is still running without taking the execution lock."""
        with self._control_scheduler_future_lock:
            future = self._control_scheduler_future
            return future is not None and not future.done()

    def collect_control_scheduler_future(self) -> Future[ControlCycleResult | None] | None:
        """Take a completed scheduler Future without waiting for cycle execution."""
        with self._control_scheduler_future_lock:
            future = self._control_scheduler_future
            if future is None or not future.done():
                return None
            self._control_scheduler_future = None
            if (
                self._control_scheduler_state == "running"
                and self._control_scheduler_pause_requested.is_set()
            ):
                self._control_scheduler_state = "paused"
                self._control_scheduler_next_due = None
                self._control_scheduler_remaining = self._control_scheduler_period
                self._control_scheduler_pause_requested.clear()
            return future

    def poll_control_scheduler(self) -> ControlCycleResult | None:
        """Execute at most one due cycle; the Application owns cadence and overlap fencing.

        UI timers may call this as a lightweight wake-up. Deadlines, simulation
        stepping, project scope and the single-cycle gate remain here.
        """
        with self._execution_lock:
            if self._control_scheduler_state != "running":
                return None
            self._assert_control_scheduler_scope_unlocked()
            due = self._control_scheduler_next_due
            if due is None or monotonic() < due:
                return None
            if self._control_scheduler_cycle_in_flight:
                return None
            if self._control_scheduler_pause_requested.is_set():
                self._control_scheduler_state = "paused"
                self._control_scheduler_next_due = None
                self._control_scheduler_remaining = self._control_scheduler_period
                self._control_scheduler_pause_requested.clear()
                return None
            self._control_scheduler_cycle_in_flight = True
            try:
                result = self.execute_control_cycle(
                    simulation_time=self._control_simulation_time + self._control_scheduler_step,
                    cancellation_event=self._control_scheduler_cancel,
                )
            except ControlCycleCancelled as exc:
                self._control_scheduler_state = "stopped"
                self._control_scheduler_next_due = None
                self._control_scheduler_error = str(exc)
                return None
            except Exception as exc:
                self._control_scheduler_state = "failed"
                self._control_scheduler_next_due = None
                self._control_scheduler_error = (
                    f"{type(exc).__name__}: {str(exc).strip() or 'Control cycle failed.'}"
                )
                raise
            else:
                if self._control_scheduler_cancel.is_set():
                    # A Stop racing after the evaluation commit boundary lets
                    # this cycle's command dispatch complete atomically.
                    self._control_scheduler_state = "stopped"
                    self._control_scheduler_next_due = None
                    self._control_scheduler_remaining = 0.0
                    return result
                if self._control_scheduler_pause_requested.is_set():
                    # Pause takes effect after the current cycle commits and
                    # dispatches; Resume waits one full configured period.
                    self._control_scheduler_state = "paused"
                    self._control_scheduler_next_due = None
                    self._control_scheduler_remaining = self._control_scheduler_period
                    self._control_scheduler_pause_requested.clear()
                    return result
                # Skip missed wall-clock periods instead of replaying a burst of
                # stale cycles after a slow evaluation or a blocked UI thread.
                self._control_scheduler_next_due = monotonic() + self._control_scheduler_period
                return result
            finally:
                self._control_scheduler_cycle_in_flight = False

    def advance_control_cycle_async(
        self,
        *,
        time_step: float,
        external_inputs: Mapping[str, Mapping[str, Any]] | None = None,
        timestamp_domain: str | None = None,
        interlock_inputs: Mapping[str, Mapping[str, Any]] | None = None,
    ) -> Future[ControlCycleResult]:
        """Execute one manual Control step on the Application-owned worker."""
        self._ensure_active()
        if (
            isinstance(time_step, bool)
            or not isinstance(time_step, (int, float))
            or not isfinite(time_step)
            or time_step <= 0.0
        ):
            raise ValueError("Control time_step must be a finite positive number.")
        with self._execution_lock:
            if self._control_scheduler_state == "running":
                raise RuntimeError("Manual Control stepping is unavailable while the periodic scheduler is running.")
            with self._control_scheduler_future_lock:
                current = self._control_manual_future
                if current is not None:
                    raise RuntimeError(
                        "Collect the previous manual Control cycle result before submitting another cycle."
                    )
                if self._control_scheduler_future is not None:
                    raise RuntimeError(
                        "Collect the scheduled Control cycle result before manual stepping while paused."
                    )
                self._control_manual_cancel.clear()
                future = self._control_scheduler_executor.submit(
                    self.advance_control_cycle,
                    time_step=float(time_step),
                    external_inputs=external_inputs,
                    timestamp_domain=timestamp_domain,
                    interlock_inputs=interlock_inputs,
                    cancellation_event=self._control_manual_cancel,
                )
                self._control_manual_future = future
                return future

    def advance_control_cycle(
        self,
        *,
        time_step: float,
        external_inputs: Mapping[str, Mapping[str, Any]] | None = None,
        timestamp_domain: str | None = None,
        interlock_inputs: Mapping[str, Mapping[str, Any]] | None = None,
        cancellation_event: Event | None = None,
    ) -> ControlCycleResult:
        """Advance the active Control simulation clock and execute exactly one cycle.

        The Application serializes clock advancement with project transitions,
        runtime reset, evaluation and command dispatch. A failed cycle does not
        advance the Application clock; an evaluated cycle advances it even when
        individual action dispatches report failures.
        """
        self._ensure_active()
        if (
            isinstance(time_step, bool)
            or not isinstance(time_step, (int, float))
            or not isfinite(time_step)
            or time_step <= 0.0
        ):
            raise ValueError("Control time_step must be a finite positive number.")
        with self._execution_lock:
            current_time = self.control_simulation_time
            if current_time is None:
                raise RuntimeError("Control clock advancement requires an active project runtime.")
            next_time = current_time + float(time_step)
            if not isfinite(next_time):
                raise ValueError("Advanced Control simulation time must remain finite.")
            return self.execute_control_cycle(
                simulation_time=next_time,
                external_inputs=external_inputs,
                timestamp_domain=timestamp_domain,
                interlock_inputs=interlock_inputs,
                cancellation_event=cancellation_event,
            )

    def prepare_creation_command(self, intent: CreationCommitIntent) -> Command:
        """Translate intent using the trusted Application creation contract."""
        if not isinstance(intent, CreationCommitIntent):
            raise TypeError("intent must be a CreationCommitIntent.")
        canonical_contract = self._creation_contract_registry.resolve(intent.equipment_type)
        return CreationCommandPreparer.prepare(intent, canonical_contract=canonical_contract)

    def prepare_engineering_update(self, intent: Any) -> Command:
        """Translate typed engineering intent into the authoritative update command."""
        return EngineeringUpdatePreparer.prepare(intent)

    def prepare_engineering_update_batch(self, intents: Any) -> Command:
        """Prepare every canonical child update before creating one aggregate command."""
        values = tuple(intents)
        if len(values) < 2:
            raise ValueError("Engineering update batch requires at least two typed intents.")
        element_types = {
            str(getattr(intent, "element_type", "")).strip().lower()
            for intent in values
        }
        element_ids = tuple(
            str(getattr(intent, "element_id", "")).strip()
            for intent in values
        )
        if len(element_types) != 1 or not next(iter(element_types), ""):
            raise ValueError("Engineering update batch requires one compatible equipment type.")
        if any(not identity for identity in element_ids) or len(set(element_ids)) != len(element_ids):
            raise ValueError("Engineering update batch requires distinct non-empty equipment identities.")
        if any(str(getattr(intent, "identity_kind", "element")).strip().lower() != "element" for intent in values):
            raise ValueError("Engineering update batch supports committed equipment only.")
        for intent in values:
            element_type = str(getattr(intent, "element_type", "")).strip().lower()
            element_id = str(getattr(intent, "element_id", "")).strip()
            read_model = self.read_element(element_type, element_id)
            parameters = {
                item.parameter_id: item
                for item in getattr(read_model, "engineering_parameters", ())
            }
            for parameter_id in dict(getattr(intent, "values", {}) or {}):
                parameter = parameters.get(parameter_id)
                if parameter is None or not parameter.editable or parameter.derived:
                    raise ValueError(
                        f"Engineering batch parameter {parameter_id!r} is not editable "
                        f"for {element_type} {element_id}."
                    )
                if parameter.topology_impact:
                    raise ValueError(
                        f"Engineering batch does not permit topology-impacting parameter "
                        f"{parameter_id!r} on {element_type} {element_id}."
                    )
        commands = EngineeringUpdatePreparer.prepare_batch(values)
        return EngineeringUpdateBatchCommand(commands=commands)

    def prepare_draft_engineering_update(self, intent: Any) -> Command:
        """Prepare an immutable DraftNetwork engineering-data update command."""
        if str(getattr(intent, "identity_kind", "")).strip().lower() != "draft":
            raise ValueError("Draft engineering update requires a draft projection identity.")
        draft_id = str(getattr(intent, "element_id", "")).strip()
        if not draft_id:
            raise ValueError("Draft engineering update requires draft_id.")
        values = dict(getattr(intent, "values", {}) or {})
        if not values:
            raise ValueError("Draft engineering update requires at least one engineering value.")
        document_id = getattr(self.presentation, "document_id", None)
        if not document_id:
            raise RuntimeError("Draft engineering update requires an active SLD document identity.")
        draft = self._draft_network_for_command(document_id)
        if draft is None:
            raise RuntimeError("Application DraftNetwork is not configured.")
        current = draft.require_equipment(draft_id)
        requested_type = str(getattr(intent, "element_type", "")).strip().lower()
        if requested_type and requested_type != str(current.equipment_type).strip().lower():
            raise ValueError(
                f"Draft engineering update type mismatch for {draft_id!r}: "
                f"expected {current.equipment_type!r}, got {requested_type!r}."
            )
        engineering_data = dict(current.engineering_data)
        engineering_data.update(values)
        return UpdateDraftEquipmentCommand(
            draft_id=draft_id,
            changes={"engineering_data": engineering_data},
            document_id=document_id,
        )

    def commit_draft_network(self) -> ApplicationResult:
        """Commit one lock-consistent snapshot of the Application-owned DraftNetwork.

        Capture the draft payload while holding the same execution lock used by
        all Application commands. This prevents a concurrent authoring command
        from changing the live draft between snapshot capture and commit.
        """
        self._ensure_active()
        with self._execution_lock:
            self._reject_during_async_commit()
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            document_id = getattr(self.presentation, "document_id", None)
            draft = self._draft_network_for_command(document_id)
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Cannot commit DraftNetwork without an active project.")
            if draft is None:
                raise RuntimeError("Application DraftNetwork is not configured.")
            if draft.project_id != context.project_id:
                raise ValueError("DraftNetwork project_id does not match the active project.")
            if draft.activation_generation != lifecycle.activation_generation:
                raise ValueError("DraftNetwork activation_generation does not match the active project.")
            if not document_id:
                raise RuntimeError("Cannot commit DraftNetwork without an active SLD document identity.")
            command = CommitNetworkCommand(
                project_id=context.project_id,
                activation_generation=lifecycle.activation_generation,
                draft_network=draft.to_dict(),
                document_id=document_id,
            )
            return self.execute(command)

    def commit_draft_network_async(self) -> Future[ApplicationResult]:
        """Execute one lock-consistent DraftNetwork snapshot off-thread.

        Capture the active document, project generation, revision, and complete
        draft payload while holding the same execution lock used by authoring,
        undo/redo, and project persistence. Mark the commit in flight before
        releasing that lock so no command can slip between snapshot capture and
        the asynchronous commit guard.
        """
        self._ensure_active()
        with self._execution_lock:
            self._reject_during_async_commit()
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            document_id = getattr(self.presentation, "document_id", None)
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Cannot commit DraftNetwork without an active project.")
            if not isinstance(document_id, str) or not document_id.strip():
                raise RuntimeError("Cannot commit DraftNetwork without an active SLD document identity.")
            draft = self._draft_network_for_command(document_id)
            if draft is None:
                raise RuntimeError("Application DraftNetwork is not configured.")
            if draft.project_id != context.project_id:
                raise ValueError("DraftNetwork project_id does not match the active project.")
            if draft.activation_generation != lifecycle.activation_generation:
                raise ValueError("DraftNetwork activation_generation does not match the active project.")

            project_id = context.project_id
            activation_generation = lifecycle.activation_generation
            draft_payload = draft.to_dict()
            source_revision = self.revision
            command = CommitNetworkCommand(
                project_id=project_id,
                activation_generation=activation_generation,
                draft_network=draft_payload,
                document_id=document_id,
            )
            # Keep lock ordering consistent with execute/undo/redo and project
            # save: execution lock first, then commit-state lock.
            with self._commit_state_lock:
                if self._commit_in_flight:
                    raise RuntimeError("A DraftNetwork commit is already in progress.")
                if self._save_in_progress:
                    raise RuntimeError("Project persistence is in progress; retry the DraftNetwork commit afterward.")
                self._commit_in_flight = True
                self._pending_async_commit_command = command

        def execute_captured_commit() -> ApplicationResult:
            try:
                with self._execution_lock:
                    current_lifecycle = self.project_lifecycle
                    current_context = current_lifecycle.context
                    current_draft = self._draft_network_for_command(document_id)
                    if (
                        current_lifecycle.state != "ACTIVE"
                        or not current_lifecycle.has_project
                        or current_context is None
                        or current_context.project_id != project_id
                        or current_lifecycle.activation_generation != activation_generation
                        or self.revision != source_revision
                        or current_draft is not draft
                        or current_draft is None
                        or current_draft.to_dict() != draft_payload
                    ):
                        raise RuntimeError("DraftNetwork commit became stale before execution; the project, revision, or draft changed.")
                    # Core mutation/history runs on the worker; synchronous Application
                    # events are deliberately published by complete_async_commit().
                    return self._command_manager.execute(command)
            except BaseException:
                self.abort_async_commit()
                raise

        try:
            return self._commit_executor.submit(execute_captured_commit)
        except BaseException:
            self.abort_async_commit()
            raise

    def complete_async_commit(self, result: ApplicationResult) -> ApplicationResult:
        """Publish semantic events after worker completion on the caller/UI thread."""
        self._ensure_active()
        with self._commit_state_lock:
            command = self._pending_async_commit_command
            if not self._commit_in_flight or command is None:
                raise RuntimeError("No asynchronous DraftNetwork commit awaits completion.")
        try:
            # The worker may finish, then a project/document transition may
            # complete before this UI-thread callback is delivered. Never
            # publish the captured command's semantic events into that newer
            # activation (even when the same project ID has been reopened).
            with self._execution_lock:
                lifecycle = self.project_lifecycle
                context = lifecycle.context
                payload = getattr(command, "payload", {})
                command_project_id = payload.get("project_id") if hasattr(payload, "get") else None
                command_generation = payload.get("activation_generation") if hasattr(payload, "get") else None
                command_document_id = payload.get("document_id") if hasattr(payload, "get") else None
                active_document_id = getattr(self.presentation, "document_id", None)
                if (
                    lifecycle.state != "ACTIVE"
                    or not lifecycle.has_project
                    or context is None
                    or command_project_id != context.project_id
                    or isinstance(command_generation, bool)
                    or not isinstance(command_generation, int)
                    or command_generation != lifecycle.activation_generation
                    or not isinstance(command_document_id, str)
                    or not command_document_id.strip()
                    or command_document_id != active_document_id
                ):
                    raise RuntimeError(
                        "DraftNetwork commit completed for a stale project activation or SLD document; "
                        "its semantic events were not published into the active workspace."
                    )
                if result.success:
                    if self._validation_service is not None:
                        self._validation_service.invalidate()
                        self._event_bus.publish(ValidationChanged(metadata={"valid": False, "invalidated": True, **self._project_scope_metadata()}))
                    self._publish_semantic_events(command, result, operation="execute")
            return result
        finally:
            self.abort_async_commit()

    def abort_async_commit(self) -> None:
        """Release the single-flight guard after failure or completion."""
        self._ensure_active()
        with self._commit_state_lock:
            self._pending_async_commit_command = None
            self._commit_in_flight = False

    def _reject_during_async_commit(self) -> None:
        with self._commit_state_lock:
            if self._commit_in_flight:
                raise RuntimeError("Another DraftNetwork commit is in progress; retry after it completes.")
            if self._save_in_progress:
                raise RuntimeError("Project persistence is in progress; retry the mutation after save completes.")

    def read_draft_network(self, document_id: str | None = None) -> Mapping[str, Any] | None:
        """Return a lock-consistent draft snapshot for the active or named SLD document.

        An explicit document_id may identify an inactive document in the current
        project's DraftNetworkCollection. This is a read-only projection path;
        mutation commands remain fenced to the active presentation.
        """
        from copy import deepcopy
        with self._execution_lock:
            active = self.presentation
            active_id = getattr(active, "document_id", None) if active is not None else None
            if document_id is not None and (
                not isinstance(document_id, str) or not document_id.strip()
            ):
                raise ValueError("Draft read document_id must be a non-empty string.")
            target_id = active_id if document_id is None else document_id.strip()
            if self._draft_network_collection is not None:
                draft = self._draft_network_collection.get(target_id) if target_id else None
            else:
                # Legacy single-document state has no safe inactive-document
                # lookup because it carries no independent document key.
                draft = self._draft_network if target_id == active_id else None
            if draft is None:
                return None
            return deepcopy(draft.to_dict())

    def read_draft_validation_diagnostics(
        self,
        document_id: str | None = None,
    ) -> tuple[Any, ...]:
        """Return immutable, document-scoped DraftNetwork diagnostics for fast UI preflight.

        This read path and CommitNetworkHandler share the same DraftNetwork
        diagnostic contract. Core-network-dependent checks remain authoritative
        in the commit handler and may add further diagnostics at commit time.
        """
        with self._execution_lock:
            active = self.presentation
            active_id = getattr(active, "document_id", None) if active is not None else None
            if document_id is not None and document_id != active_id:
                raise RuntimeError(
                    f"Draft diagnostics target SLD document {document_id!r}, "
                    f"but active document is {active_id!r}."
                )
            draft = (
                self._draft_network_collection.get(active_id)
                if self._draft_network_collection is not None and active_id
                else self._draft_network
            )
            if draft is None:
                return ()
            snapshot = DraftNetwork.from_dict(
                draft.to_dict(),
                project_id=draft.project_id,
                activation_generation=draft.activation_generation,
                revision=draft.revision,
                snapshot_id=draft.snapshot_id,
            )
            return (
                *snapshot.validation_diagnostics(document_id=active_id),
                *snapshot.required_connection_diagnostics(document_id=active_id),
            )


    def resolve_electrical_insertion_preview(
        self, connection_id: str, equipment_type: str,
    ) -> tuple[str, str]:
        """Return the authoritative terminal mapping used by SLD insertion preview.

        The UI receives only detached role values. Core endpoint resolution and
        CT polarity decisions remain inside the Application boundary.
        """
        self._ensure_active()
        network = getattr(self._read_service, "_network", None)
        if network is None:
            raise RuntimeError("Electrical insertion preview requires the active Core Network.")
        return ElectricalInsertionService.resolve_preview(
            network, connection_id, equipment_type
        )

    def resolve_ct_feeder_sequence(
        self, root_endpoint: TopologyEndpointReference,
    ) -> CTFeederSequence:
        """Resolve physical CT order from an explicit, current Core feeder-root anchor.

        The Application boundary validates project activation and topology
        freshness before exposing the detached Core sequence to SLD consumers.
        It does not infer the root from insertion ancestry or presentation.
        """
        self._ensure_active()
        if not isinstance(root_endpoint, TopologyEndpointReference):
            raise TypeError("root_endpoint must be a canonical TopologyEndpointReference.")
        network = getattr(self._read_service, "_network", None)
        if network is None:
            raise RuntimeError("CT feeder ordering requires the active Core Network.")
        state = getattr(network, "state", None)
        if state is None or bool(getattr(state, "topology_dirty", True)) or not bool(
            getattr(state, "topology_valid", False)
        ):
            raise RuntimeError("CT feeder ordering requires a current, valid Core topology snapshot.")
        snapshot = getattr(network, "topology_snapshot", None)
        if not isinstance(snapshot, TopologySnapshot):
            raise RuntimeError("CT feeder ordering requires the canonical TopologySnapshot.")
        lifecycle = self.project_lifecycle
        context = lifecycle.context
        if (
            context is None
            or snapshot.project_id != context.project_id
            or snapshot.activation_generation != lifecycle.activation_generation
            or snapshot.topology_revision != state.topology_revision
        ):
            raise RuntimeError("CT feeder topology provenance does not match the active project generation.")
        return snapshot.resolve_ct_feeder_sequence(root_endpoint)

    def execute(self, command: Command) -> ApplicationResult:
        self._ensure_active()
        if not isinstance(command, Command):
            raise TypeError("Application.execute requires a Command.")
        # Check the commit gate before waiting for the execution lock. The
        # worker intentionally holds that lock for the full Core transaction;
        # without this preflight, UI-originated commands would block behind it
        # and only discover the in-flight commit after the worker had finished.
        self._reject_during_async_commit()
        with self._execution_lock:
            # Recheck under the execution boundary to close the race with a
            # commit that became active after the preflight check.
            self._reject_during_async_commit()
            result = self._command_manager.execute(command)
            if result.success:
                if self._validation_service is not None:
                    self._validation_service.invalidate()
                    self._event_bus.publish(ValidationChanged(metadata={"valid": False, "invalidated": True, **self._project_scope_metadata()}))
                self._publish_semantic_events(command, result, operation="execute")
            return result

    def supports(self, command_type: str) -> bool: return isinstance(command_type, str) and self._command_manager.is_registered(command_type)

    def supports_control_component(self, component_type: str) -> bool:
        """Return whether the canonical component contract is executable and persistable."""
        if not isinstance(component_type, str) or not component_type.strip():
            return False
        capability = control_component_capability(component_type)
        return (
            self._control_service is not None
            and self.supports(ADD_CONTROL_COMPONENT)
            and capability is not None
            and capability.execution_supported
            and capability.persistence_supported
        )

    def command_types(self) -> tuple[str, ...]: return self._command_manager.registered_commands

    def _reconcile_protection_runtime_after_history(
        self,
        command: Command,
        network: Any,
    ) -> str | None:
        """Refresh or recompose Protection runtime after a committed undo."""
        command_type = command.command_type
        in_place_equipment_commands = {
            "model.update_current_transformer",
            "model.put_current_transformer_in_service",
            "model.take_current_transformer_out_of_service",
            "model.update_capacitive_voltage_transformer",
            "model.put_capacitive_voltage_transformer_in_service",
            "model.take_capacitive_voltage_transformer_out_of_service",
            "model.update_potential_transformer",
            "model.put_potential_transformer_in_service",
            "model.take_potential_transformer_out_of_service",
            "model.update_relay",
            "model.put_relay_in_service",
            "model.take_relay_out_of_service",
        }
        recompose_commands = {
            "protection.create_configuration",
            "protection.update_configuration",
            "protection.delete_configuration",
            "protection.bind_measurement",
            "protection.unbind_measurement",
            "protection.create_measurement_binding",
            "protection.rebind_measurement_binding",
            "protection.commission_measurement_binding",
            "protection.set_synchronism_check_configuration",
            "protection.create_differential_scheme",
            "protection.update_differential_scheme",
            "protection.delete_differential_scheme",
            "protection.create_zone",
            "protection.update_zone",
            "protection.delete_zone",
            "measurement.create_channel",
            "measurement.update_channel",
            "measurement.delete_channel",
            "model.create_current_transformer",
            "model.delete_current_transformer",
            "model.create_capacitive_voltage_transformer",
            "model.delete_capacitive_voltage_transformer",
            "model.create_potential_transformer",
            "model.delete_potential_transformer",
            "model.delete_pt",
            "model.create_relay",
            "model.delete_relay",
            "network.commit_draft",
        }
        if command_type == "sld.delete_selection_batch":
            batch_child_types = {
                str(child.command_type)
                for child in tuple(command.payload.get("commands", ()))
            }
            affected_recomposition_types = batch_child_types & recompose_commands
            if not affected_recomposition_types:
                return None
            command_type = sorted(affected_recomposition_types)[0]
        elif command_type not in in_place_equipment_commands | recompose_commands:
            return None

        configuration_service = getattr(self, "protection_configuration_service", None)
        channel_service = self.measurement_channel_service
        if configuration_service is None or configuration_service.configuration is None:
            self.protection_runtime = None
            return "Protection configuration service is unavailable after history operation."
        if channel_service is None or network is None:
            self.protection_runtime = None
            return "Protection channel service or active Network is unavailable after history operation."

        try:
            runtime = getattr(self, "protection_runtime", None)
            if (
                command_type in in_place_equipment_commands
                and runtime is not None
                and runtime.network is network
                and runtime.configuration is configuration_service.configuration
                and runtime.configuration_matches_composition
                and runtime.activation_generation == self.project_lifecycle.activation_generation
            ):
                runtime.refresh_equipment_state_snapshot()
                return None

            candidate = ProtectionRuntime(
                network,
                configuration_service.configuration,
                activation_generation=self.project_lifecycle.activation_generation,
                snapshot_issuance_capability=self._directional_snapshot_issuance_capability,
            )
            candidate.compose(channel_service.channels)
            self.protection_runtime = candidate
            return None
        except Exception as exc:
            # The Core history operation has already committed. Do not leave a
            # stale Protection runtime available for evaluation or dispatch.
            self.protection_runtime = None
            return (
                "Protection runtime reconciliation after history operation failed: "
                f"{type(exc).__name__}: {exc}"
            )

    def _command_history_scope(self, command: Command | None = None) -> Mapping[str, Any]:
        """Capture project activation and active SLD document ownership for history."""
        lifecycle = self._project_lifecycle
        context = lifecycle.context if lifecycle is not None else None
        project_id = getattr(context, "project_id", None)
        generation = int(lifecycle.activation_generation) if lifecycle is not None else 0
        presentation = lifecycle.presentation if lifecycle is not None else None
        active_document_id = getattr(presentation, "document_id", None) if presentation is not None else None
        # Headless compositions may bind an SLDService without a lifecycle
        # presentation; use that bound document as the history ownership scope.
        if active_document_id is None and self._sld_service is not None and self._sld_service.is_bound:
            active_document_id = getattr(self._sld_service.document, "document_id", None)
        payload = getattr(command, "payload", {}) if command is not None else {}
        command_document_id = payload.get("document_id") if isinstance(payload, Mapping) else None
        if isinstance(command_document_id, str):
            command_document_id = command_document_id.strip()
        # Draft editing belongs to one SLD document, but committing that
        # draft mutates the shared Core network and therefore remains a
        # deliberate project-scoped history operation.
        is_project_core_commit = (
            command is not None
            and (
                str(command.command_type) == "network.commit_draft"
                or self._selection_batch_contains_core_mutation(command)
            )
        )
        command_type = str(command.command_type) if command is not None else ""
        has_sld_presentation_geometry = (
            command is not None
            and isinstance(payload, Mapping)
            and payload.get("presentation_x") is not None
            and payload.get("presentation_y") is not None
        )
        sld_connection_commands = {
            "connectivity.create_simple_wire",
            "connectivity.remove_simple_wire",
            "connectivity.reconnect_simple_wire",
            "model.create_line",
            "model.create_cable",
            "model.delete_line",
            "model.delete_cable",
        }
        has_sld_connection_projection = (
            command_type in sld_connection_commands
            and self._sld_service is not None
            and self._sld_service.is_bound
        )
        is_document_command = not is_project_core_commit and (
            isinstance(command_document_id, str) and bool(command_document_id.strip())
            or command_type.startswith(("sld.", "draft.", "electrical_insertion."))
            or has_sld_connection_projection
            or has_sld_presentation_geometry
            or (
                command is None and isinstance(active_document_id, str) and bool(active_document_id.strip())
            )
        )
        document_id = command_document_id if isinstance(command_document_id, str) and command_document_id.strip() else active_document_id
        if is_project_core_commit and command is not None:
            if not isinstance(command_document_id, str) or not command_document_id:
                raise RuntimeError("Project-scoped SLD/Core history requires its originating document_id.")
            if active_document_id != command_document_id:
                raise RuntimeError("Project-scoped SLD/Core history does not target the active document.")
        if is_document_command:
            if not isinstance(document_id, str) or not document_id.strip():
                raise RuntimeError("SLD history mutation requires an active persistent document_id.")
            if active_document_id != document_id:
                raise RuntimeError("SLD history mutation does not target the active document.")
            return {
                "scope_kind": "document",
                "project_id": project_id or "legacy",
                "activation_generation": generation,
                "document_id": document_id,
            }
        return {
            "scope_kind": "project",
            "project_id": project_id or "legacy",
            "activation_generation": generation,
            "document_id": command_document_id if is_project_core_commit else None,
        }

    def _history_scope_key(self, scope_kind: str) -> str:
        scope = dict(self._command_history_scope(None))
        if scope_kind == "document":
            if scope["scope_kind"] != "document":
                raise RuntimeError("No active SLD document is available for document-scoped history.")
            return (
                f"document:{scope['project_id']}:{scope['activation_generation']}:"
                f"{scope['document_id']}"
            )
        if scope_kind == "project":
            return f"project:{scope['project_id']}:{scope['activation_generation']}"
        raise ValueError("scope_kind must be 'document' or 'project'.")

    def undo(self, *, scope_kind: str = "document") -> ApplicationResult | None:
        # Fail fast while an asynchronous DraftNetwork commit owns the
        # execution lock; retain the in-lock check for race-safe serialization.
        self._reject_during_async_commit()
        with self._execution_lock:
            self._reject_during_async_commit()
            try:
                scope_key = self._history_scope_key(scope_kind)
            except RuntimeError:
                if scope_kind == "document":
                    return None
                raise
            records = self._command_manager.undo_commands(scope_key=scope_key)
            record = records[-1] if records else None
            command = record.command if record is not None else None
            active_document_id = getattr(self.presentation, "document_id", None) if self.presentation is not None else None
            if record is not None and record.document_id and record.document_id != active_document_id:
                return None
            result = self._command_manager.undo(scope_key=scope_key)
            if result is not None and result.success:
                network = getattr(self._command_manager.context, "network", None)
                if command is not None and self._revision_service.has_undo_transition_for(command):
                    self._revision_service.record_undo(
                        topology_revision=int(network.state.topology_revision) if network is not None else None
                    )
                if command is not None:
                    reconciliation_diagnostic = self._reconcile_protection_runtime_after_history(
                        command,
                        network,
                    )
                    if reconciliation_diagnostic is not None:
                        result = ApplicationResult.success_result(
                            value=result.value,
                            message=result.message,
                            metadata={
                                **dict(result.metadata),
                                "protection_runtime_status": "unavailable",
                                "protection_runtime_diagnostic": reconciliation_diagnostic,
                            },
                        )
                if self._validation_service is not None and command is not None and (
                    not command.command_type.startswith("sld.")
                    or self._selection_batch_contains_core_mutation(command)
                ):
                    self._validation_service.invalidate()
                    self._event_bus.publish(ValidationChanged(metadata={"valid": False, "invalidated": True, **self._project_scope_metadata()}))
                self._publish_history_events(command, result, operation="undo")
            return result


    def redo(self, *, scope_kind: str = "document") -> ApplicationResult | None:
        # Fail fast while an asynchronous DraftNetwork commit owns the
        # execution lock; retain the in-lock check for race-safe serialization.
        self._reject_during_async_commit()
        with self._execution_lock:
            self._reject_during_async_commit()
            try:
                scope_key = self._history_scope_key(scope_kind)
            except RuntimeError:
                if scope_kind == "document":
                    return None
                raise
            records = self._command_manager.redo_commands(scope_key=scope_key)
            record = records[-1] if records else None
            command = record.command if record is not None else None
            active_document_id = getattr(self.presentation, "document_id", None) if self.presentation is not None else None
            if record is not None and record.document_id and record.document_id != active_document_id:
                return None
            result = self._command_manager.redo(scope_key=scope_key)
            if result is not None and result.success and command is not None:
                network = getattr(self._command_manager.context, "network", None)
                if command is not None and self._revision_service.has_redo_transition_for(command):
                    self._revision_service.record_redo(
                        topology_revision=int(network.state.topology_revision)
                        if network is not None and self._revision_service.is_topology_command(command)
                        else None
                    )
                reconciliation_diagnostic = self._reconcile_protection_runtime_after_history(
                    command,
                    network,
                )
                if reconciliation_diagnostic is not None:
                    result = ApplicationResult.success_result(
                        value=result.value,
                        message=result.message,
                        metadata={
                            **dict(result.metadata),
                            "protection_runtime_status": "unavailable",
                            "protection_runtime_diagnostic": reconciliation_diagnostic,
                        },
                    )
                if self._validation_service is not None and (
                    not command.command_type.startswith("sld.")
                    or self._selection_batch_contains_core_mutation(command)
                ):
                    self._validation_service.invalidate()
                    self._event_bus.publish(ValidationChanged(metadata={"valid": False, "invalidated": True, **self._project_scope_metadata()}))
                self._publish_semantic_events(command, result, operation="redo")
            return result


    def undo_project(self) -> ApplicationResult | None:
        """Undo only project-scoped Core/Application mutations."""
        self._ensure_active()
        return self.undo(scope_kind="project")

    def redo_project(self) -> ApplicationResult | None:
        """Redo only project-scoped Core/Application mutations."""
        self._ensure_active()
        return self.redo(scope_kind="project")

    def can_undo(self) -> bool:
        try:
            return self._command_manager.can_undo(scope_key=self._history_scope_key("document"))
        except RuntimeError:
            return False

    def can_redo(self) -> bool:
        try:
            return self._command_manager.can_redo(scope_key=self._history_scope_key("document"))
        except RuntimeError:
            return False

    def _can_project_history(self, *, redo: bool) -> bool:
        scope_key = self._history_scope_key("project")
        records = (
            self._command_manager.redo_commands(scope_key=scope_key)
            if redo
            else self._command_manager.undo_commands(scope_key=scope_key)
        )
        if not records:
            return False
        owner_document_id = records[-1].document_id
        active_document_id = getattr(self.presentation, "document_id", None) if self.presentation is not None else None
        if owner_document_id and owner_document_id != active_document_id:
            return False
        return (
            self._command_manager.can_redo(scope_key=scope_key)
            if redo
            else self._command_manager.can_undo(scope_key=scope_key)
        )

    def can_undo_project(self) -> bool:
        return self._can_project_history(redo=False)

    def can_redo_project(self) -> bool:
        return self._can_project_history(redo=True)

    def undo_count(self) -> int:
        try:
            return self._command_manager.undo_count(scope_key=self._history_scope_key("document"))
        except RuntimeError:
            return 0

    def redo_count(self) -> int:
        try:
            return self._command_manager.redo_count(scope_key=self._history_scope_key("document"))
        except RuntimeError:
            return 0

    def undo_commands(self) -> tuple:
        try:
            return self._command_manager.undo_commands(scope_key=self._history_scope_key("document"))
        except RuntimeError:
            return ()

    def redo_commands(self) -> tuple:
        try:
            return self._command_manager.redo_commands(scope_key=self._history_scope_key("document"))
        except RuntimeError:
            return ()
    def clear_history(self) -> None:
        """Clear command and revision journals while preserving project revisions."""
        self._command_manager.clear_history()
        self._revision_service.clear_transitions()

    def _active_instrumentation_wiring_service(self) -> InstrumentationWiringService:
        """Resolve the wiring mutation authority for the exact active project generation."""
        lifecycle = self.project_lifecycle
        if (
            not lifecycle.has_project
            or lifecycle.state != "ACTIVE"
            or lifecycle.context is None
            or lifecycle.network is None
        ):
            raise RuntimeError("Instrumentation wiring mutations require an active project.")
        service = self._instrumentation_wiring_service
        if service is None:
            raise RuntimeError("Application instrumentation wiring service is not configured.")
        state = service.snapshot_state()
        if (
            state.project_id != lifecycle.context.project_id
            or state.activation_generation != lifecycle.activation_generation
            or state.network is not lifecycle.network
        ):
            raise RuntimeError(
                "Instrumentation wiring authority is stale for the active project generation."
            )
        if not self.supports("instrumentation_wiring.set_inventory"):
            raise RuntimeError(
                "Instrumentation wiring mutation command is not registered in the active Application runtime."
            )
        return service

    def allocate_instrumentation_wiring_tag(self, record_kind: str):
        """Prepare a project-policy tag and candidate inventory without mutating the project."""
        with self._execution_lock:
            return self._active_instrumentation_wiring_service().allocate_tag(record_kind)

    def add_instrumentation_wiring_record(
        self, record: Any, *, tag_policy_inventory: Any | None = None
    ) -> ApplicationResult:
        """Add one typed physical-wiring record through the canonical Application command path."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_add_record_command(
                record, tag_policy_inventory=tag_policy_inventory,
            )
            return self.execute(command)

    def add_control_signal_endpoint_binding(
        self, mapping: ControlSignalMapping, endpoint_record: Any
    ) -> ApplicationResult:
        """Atomically commit a Control measurement mapping and its physical endpoint."""
        if not isinstance(mapping, ControlSignalMapping):
            raise TypeError("mapping must be a ControlSignalMapping.")
        if not isinstance(endpoint_record, SignalEndpointBinding):
            raise TypeError("endpoint_record must be a SignalEndpointBinding.")
        if endpoint_record.endpoint.kind is not SignalEndpointKind.CONTROL_INPUT:
            raise ValueError("Control endpoint creation requires a CONTROL_INPUT endpoint.")
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            mapping_command = SetControlSignalMapping(mapping=mapping.to_dict())
            endpoint_command = service.create_add_record_command(endpoint_record)
            command = SetControlSignalEndpointBindingCommand(
                mapping_command=mapping_command,
                endpoint_command=endpoint_command,
            )
            return self.execute(command)

    def remove_control_signal_endpoint_binding(self, binding_id: str) -> ApplicationResult:
        """Atomically remove a Control endpoint and its exact canonical signal mapping."""
        if not isinstance(binding_id, str) or not binding_id.strip() or binding_id != binding_id.strip():
            raise ValueError("binding_id must be a canonical non-empty string.")
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            inventory = service.read_model()
            matches = tuple(item for item in inventory.endpoint_bindings if item.get("id") == binding_id)
            if len(matches) != 1:
                raise KeyError(f"Control endpoint binding {binding_id!r} does not exist uniquely.")
            endpoint = matches[0].get("endpoint", {})
            if endpoint.get("kind") != SignalEndpointKind.CONTROL_INPUT.value:
                raise ValueError("This operation only removes Control input endpoint bindings.")
            destination = ControlSignalDestination(
                control_id=str(endpoint.get("owner_id", "")),
                component_id=str(endpoint.get("endpoint_id", "")),
                input_name=str(endpoint.get("port", "")),
            )
            current_mapping = self.control_signal_mapping or ControlSignalMapping()
            mapping_matches = tuple(item for item in current_mapping.bindings if item.destination == destination)
            if len(mapping_matches) != 1:
                raise ValueError(
                    "The selected Control endpoint must resolve to exactly one canonical mapping; "
                    "no partial endpoint-only removal is permitted."
                )
            replacement_mapping = ControlSignalMapping(
                bindings=tuple(item for item in current_mapping.bindings if item.destination != destination)
            )
            mapping_command = SetControlSignalMapping(mapping=replacement_mapping.to_dict())
            endpoint_command = service.create_remove_record_command(SignalEndpointBinding, binding_id)
            return self.execute(SetControlSignalEndpointBindingCommand(
                mapping_command=mapping_command, endpoint_command=endpoint_command,
            ))

    def revise_control_signal_endpoint_binding(
        self, binding_id: str, terminal_point_id: str, direction: str
    ) -> ApplicationResult:
        """Revise a Control endpoint's physical sink/direction without changing its logical identity."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_revise_control_endpoint_binding_command(
                binding_id, terminal_point_id, direction,
            )
            return self.execute(command)

    def remove_protection_signal_endpoint_binding(self, binding_id: str) -> ApplicationResult:
        """Remove only the physical endpoint after reconciling its exact Protection source binding."""
        if not isinstance(binding_id, str) or not binding_id.strip() or binding_id != binding_id.strip():
            raise ValueError("binding_id must be a canonical non-empty string.")
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            inventory = service.read_model()
            matches = tuple(item for item in inventory.endpoint_bindings if item.get("id") == binding_id)
            if len(matches) != 1:
                raise KeyError(f"Protection endpoint binding {binding_id!r} does not exist uniquely.")
            endpoint = matches[0].get("endpoint", {})
            if endpoint.get("kind") != SignalEndpointKind.PROTECTION_INPUT.value:
                raise ValueError("This operation only removes Protection input endpoint bindings.")
            owner_id = str(endpoint.get("owner_id", ""))
            protection_binding_id = str(endpoint.get("endpoint_id", ""))
            relay_input_id = str(endpoint.get("port", ""))
            canonical = tuple(
                item for item in self.read_protection_measurement_bindings(protection_element_id=owner_id)
                if item.binding_id == protection_binding_id and item.relay_input_id == relay_input_id
            )
            if len(canonical) != 1:
                raise ValueError(
                    "Protection endpoint must resolve to exactly one active ProtectionMeasurementBinding "
                    "with the same element and relay-input identity; no partial removal is permitted."
                )
            return self.execute(service.create_remove_record_command(SignalEndpointBinding, binding_id))

    def revise_protection_signal_endpoint_binding(
        self, binding_id: str, terminal_point_id: str, direction: str
    ) -> ApplicationResult:
        """Revise a Protection endpoint's physical sink while preserving exact relay-input identity."""
        if not isinstance(binding_id, str) or not binding_id.strip() or binding_id != binding_id.strip():
            raise ValueError("binding_id must be a canonical non-empty string.")
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            inventory = service.read_model()
            matches = tuple(item for item in inventory.endpoint_bindings if item.get("id") == binding_id)
            if len(matches) != 1:
                raise KeyError(f"Protection endpoint binding {binding_id!r} does not exist uniquely.")
            endpoint = matches[0].get("endpoint", {})
            if endpoint.get("kind") != SignalEndpointKind.PROTECTION_INPUT.value:
                raise ValueError("This operation only revises Protection input endpoint bindings.")
            owner_id = str(endpoint.get("owner_id", ""))
            protection_binding_id = str(endpoint.get("endpoint_id", ""))
            relay_input_id = str(endpoint.get("port", ""))
            canonical = tuple(
                item for item in self.read_protection_measurement_bindings(protection_element_id=owner_id)
                if item.binding_id == protection_binding_id and item.relay_input_id == relay_input_id
            )
            if len(canonical) != 1:
                raise ValueError(
                    "Protection endpoint must resolve to exactly one active ProtectionMeasurementBinding "
                    "with the same element and relay-input identity."
                )
            command = service.create_revise_protection_endpoint_binding_command(
                binding_id, terminal_point_id, direction,
            )
            return self.execute(command)

    def add_instrumentation_wiring_records(
        self, records: tuple[Any, ...] | list[Any], *, tag_policy_inventory: Any | None = None
    ) -> ApplicationResult:
        """Atomically add a related cable/core/wire route through one command."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_add_records_command(
                records, tag_policy_inventory=tag_policy_inventory,
            )
            return self.execute(command)

    def update_instrumentation_wiring_record(self, record: Any) -> ApplicationResult:
        """Update a wiring record while preserving its stable identity and revision rules."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_update_record_command(record)
            return self.execute(command)

    def remove_instrumentation_wiring_record(self, record_type: type, record_id: str) -> ApplicationResult:
        """Remove one dependency-free wiring record through the canonical Application command path."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_remove_record_command(record_type, record_id)
            return self.execute(command)

    def revise_instrumentation_carrier_route(
        self, carrier_kind: Any, carrier_id: str, terminal_path: tuple[Any, ...] | list[Any]
    ) -> ApplicationResult:
        """Revise one physical carrier route with retained-hop identity and hop lineage."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_update_carrier_route_command(
                carrier_kind, carrier_id, terminal_path,
            )
            return self.execute(command)

    def read_instrumentation_receiver_reconciliation(self) -> tuple[Any, ...]:
        """Read validated Control/Protection consumers of canonical instrumentation signals."""
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            return service.read_receiver_reconciliation()

    def remove_instrumentation_signal_carrier_binding(self, binding_id: str) -> ApplicationResult:
        """Explicitly remove one signal-to-carrier binding through Application."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_remove_signal_carrier_binding_command(binding_id)
            return self.execute(command)

    def retire_instrumentation_carrier(self, carrier_kind: Any, carrier_id: str) -> ApplicationResult:
        """Retire a physical cable core or panel wire through one atomic inventory command."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_retire_carrier_command(carrier_kind, carrier_id)
            return self.execute(command)

    def retire_instrumentation_terminal_point(self, terminal_point_id: str) -> ApplicationResult:
        """Retire one terminal point after canonical dependency and lifecycle validation."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_retire_terminal_point_command(terminal_point_id)
            return self.execute(command)

    def retire_instrumentation_terminal_block(self, terminal_block_id: str) -> ApplicationResult:
        """Atomically retire a terminal block and all active points through Application."""
        self._ensure_active()
        with self._execution_lock:
            service = self._active_instrumentation_wiring_service()
            command = service.create_retire_terminal_block_command(terminal_block_id)
            return self.execute(command)

    def read_instrumentation_wiring(self) -> InstrumentationWiringReadModel:
        """Return the detached physical wiring inventory for the active project."""
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Instrumentation wiring reads require an active project.")
        service = self._instrumentation_wiring_service
        if service is None:
            raise RuntimeError("Application instrumentation wiring service is not configured.")
        return service.read_model()

    def read_instrumentation_wiring_schedules(self):
        """Build schedules from one locked active-project wiring snapshot."""
        from core.application.instrumentation_wiring_schedules import (
            build_instrumentation_wiring_schedules,
        )

        with self._execution_lock:
            wiring = self.read_instrumentation_wiring()
            resolutions = self.resolve_instrumentation_signal_endpoints()
            return build_instrumentation_wiring_schedules(wiring, resolutions)

    def export_instrumentation_wiring_schedules(self) -> dict[str, str]:
        """Serialize one canonical active-project schedule snapshot to CSV documents."""
        from core.application.instrumentation_wiring_schedule_export import (
            export_instrumentation_wiring_schedules,
        )

        schedules = self.read_instrumentation_wiring_schedules()
        return export_instrumentation_wiring_schedules(schedules)

    def resolve_instrumentation_signal_endpoints(self) -> tuple[SignalEndpointResolutionReadModel, ...]:
        """Resolve persisted wiring endpoints against one active project snapshot.

        This read-side operation does not mutate wiring, Control or Protection
        configuration. The Application execution lock prevents project or
        configuration replacement while the authorities are captured.
        Missing authorities produce unresolved endpoint diagnostics;
        project-generation mismatches are rejected.
        """
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            if (
                not lifecycle.has_project
                or lifecycle.state != "ACTIVE"
                or lifecycle.context is None
            ):
                raise RuntimeError("Signal endpoint resolution requires an active project.")
            project_id = lifecycle.context.project_id
            generation = lifecycle.activation_generation

            wiring_service = self._instrumentation_wiring_service
            if wiring_service is None:
                raise RuntimeError("Application instrumentation wiring service is not configured.")
            if (
                wiring_service.project_id != project_id
                or wiring_service.activation_generation != generation
            ):
                raise RuntimeError("Instrumentation wiring inventory is stale for the active project generation.")

            channel_configurations = None
            channel_samples = None
            if self._measurement_channel_read_service is not None:
                channel_service = self._measurement_channel_service
                if (
                    channel_service is None
                    or channel_service.project_id != project_id
                    or channel_service.activation_generation != generation
                ):
                    raise RuntimeError("MeasurementChannel registry is stale for the active project generation.")
                channel_configurations = self.read_measurement_channel_configurations()
                channel_samples = self.read_measurement_channels()

            protection_service = getattr(self, "protection_configuration_service", None)
            protection_configuration = (
                getattr(protection_service, "configuration", None)
                if protection_service is not None else None
            )
            if protection_configuration is not None:
                if getattr(protection_configuration, "project_id", None) != project_id:
                    raise RuntimeError("Protection configuration belongs to a different project.")
                protection_runtime = getattr(self, "protection_runtime", None)
                if (
                    protection_runtime is None
                    or protection_runtime.configuration is not protection_configuration
                    or protection_runtime.project_id != project_id
                    or protection_runtime.activation_generation != generation
                    or protection_runtime.network is not lifecycle.network
                    or not protection_runtime.configuration_matches_composition
                    or not protection_runtime.equipment_state_matches_composition
                ):
                    # A stale or uncomposed Protection runtime must not make
                    # an endpoint appear active merely because its config ID matches.
                    protection_configuration = None

            control_mapping = self.control_signal_mapping
            if control_mapping is not None:
                control_cycle = self._control_cycle
                if (
                    self._control_service is None
                    or control_cycle is None
                    or control_cycle.signal_mapping is not control_mapping
                ):
                    control_mapping = None
                elif getattr(self._control_service.configuration, "project_id", None) != project_id:
                    raise RuntimeError("Control configuration belongs to a different project.")

            return resolve_signal_endpoint_bindings(
                wiring_service.inventory,
                project_id=project_id,
                activation_generation=generation,
                measurement_channel_configurations=channel_configurations,
                measurement_channels=channel_samples,
                control_signal_mapping=control_mapping,
                protection_configuration=protection_configuration,
            )

    def read_temperature_instruments(self):
        """Return the immutable BTD/OTD/WTD inventory for the active project."""
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Temperature instrument reads require an active project.")
        service = self._temperature_instrument_service
        if service is None:
            raise RuntimeError("Application temperature instrument service is not configured.")
        if service.project_id != lifecycle.context.project_id or service.activation_generation != lifecycle.activation_generation:
            raise RuntimeError("Temperature instrument inventory is stale for the active project generation.")
        return service.inventory

    def read_measurement_channel_configurations(self) -> tuple[MeasurementChannelConfigurationReadModel, ...]:
        """Return detached project configuration, separate from live telemetry."""
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("MeasurementChannel configuration reads require an active project.")
        service = self._measurement_channel_read_service
        if service is None:
            raise RuntimeError("Application MeasurementChannel read service is not configured.")
        return service.configurations()

    @property
    def measurement_clock_domain(self) -> str | None:
        """Expose only the configured trusted clock-domain identity."""
        service = self._measurement_channel_service
        return service.clock_domain if service is not None else None

    def read_measurement_channels(self) -> tuple[MeasurementChannelReadModel, ...]:
        """Return immutable snapshots of the active project's MeasurementChannels."""
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("MeasurementChannel reads require an active project.")
        service = self._measurement_channel_read_service
        if service is None:
            raise RuntimeError("Application MeasurementChannel read service is not configured.")
        return service.channels()

    def read_measurement_channel_binding_commissioning(
        self, channel_id: str, binding_id: str
    ) -> MeasurementChannelBindingCommissioningReadModel:
        """Return Core-validated commissioning evidence for one persisted binding."""
        normalized_channel_id = str(channel_id).strip()
        normalized_binding_id = str(binding_id).strip()
        if not normalized_channel_id or not normalized_binding_id:
            raise ValueError("channel_id and binding_id must be non-empty.")
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            if not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Binding commissioning reads require an active project.")
            measurement_service = self._measurement_channel_service
            if measurement_service is None:
                raise RuntimeError("Application MeasurementChannel service is not configured.")
            channel = measurement_service.get(normalized_channel_id)
            if channel is None:
                raise KeyError(f"MeasurementChannel '{normalized_channel_id}' is not available.")
            if str(getattr(channel, "id", "")) != normalized_channel_id:
                raise RuntimeError("MeasurementChannel identity changed during binding commissioning read.")
            status, diagnostics = self._measurement_channel_commissioning_qualification(
                channel, binding_id=normalized_binding_id
            )
            return MeasurementChannelBindingCommissioningReadModel(
                channel_id=normalized_channel_id,
                binding_id=normalized_binding_id,
                status=status,
                diagnostics=tuple(diagnostics),
            )

    def resolve_control_diagnostic_navigation(
        self,
        *,
        control_id: str | None,
        component_id: str | None = None,
        interlock_id: str | None = None,
        input_names: tuple[str, ...] = (),
        source_identities: tuple[tuple[str, str, str, str], ...] = (),
    ) -> ControlDiagnosticNavigationResolution:
        """Resolve diagnostic targets against one current project activation.

        This read-only API intentionally returns values rather than UI objects.
        It rejects a missing/stale project scope and never searches other projects.
        """
        with self._execution_lock:
            lifecycle = self._project_lifecycle
            context = lifecycle.context if lifecycle is not None else None
            generation = getattr(lifecycle, "activation_generation", None)
            if (
                context is None
                or not isinstance(context.project_id, str)
                or not context.project_id.strip()
                or lifecycle.state != "ACTIVE"
                or isinstance(generation, bool)
                or not isinstance(generation, int)
                or generation < 1
            ):
                raise RuntimeError(
                    "Control diagnostic navigation requires a valid active project activation."
                )
            read_model = self.read_control()
            if str(getattr(read_model, "project_id", "")).strip() != context.project_id:
                raise RuntimeError(
                    "Control diagnostic navigation read model does not belong to the active project."
                )
            mapping = self.control_signal_mapping
            if mapping is None:
                mapping = ControlSignalMapping()
            return resolve_control_diagnostic_navigation(
                read_model=read_model,
                signal_mapping=mapping,
                project_id=context.project_id,
                activation_generation=generation,
                control_id=control_id,
                component_id=component_id,
                interlock_id=interlock_id,
                input_names=input_names,
                source_identities=source_identities,
            )

    def read_control(self):
        service = getattr(self, "control_service", None)
        if service is None:
            raise RuntimeError("Application Control service is not configured.")
        return service.read(getattr(self, "_control_fbd_layout", None))

    def describe_control_function_block(
        self, component_type: str, configuration: Mapping[str, Any] | None = None
    ):
        """Read the canonical Core Control port contract for FBD authoring."""
        service = getattr(self, "control_service", None)
        if service is None:
            raise RuntimeError("Application Control service is not configured.")
        return service.describe_function_block(component_type, configuration)

    def list_control_function_block_types(self) -> tuple[str, ...]:
        """Return function-block types supported by the canonical Control service."""
        service = getattr(self, "control_service", None)
        if service is None:
            raise RuntimeError("Application Control service is not configured.")
        return service.supported_component_types

    def describe_control_function_block(
        self, component_type: str, configuration: Mapping[str, Any] | None = None
    ):
        """Read the canonical Core Control port contract for FBD authoring."""
        service = getattr(self, "control_service", None)
        if service is None:
            raise RuntimeError("Application Control service is not configured.")
        return service.describe_function_block(component_type, configuration)

    def list_control_function_block_types(self) -> tuple[str, ...]:
        """Return function-block types supported by the canonical Control service."""
        service = getattr(self, "control_service", None)
        if service is None:
            raise RuntimeError("Application Control service is not configured.")
        return service.supported_component_types

    def _with_configuration_review(self, element: ElementReadModel) -> ElementReadModel:
        """Enrich a Core-derived element snapshot with its Application review state."""
        record = self._configuration_reviews.get(element.object_id)
        if record is None:
            return element
        review = ConfigurationReviewReadModel(
            record_id=record.record_id,
            status=record.status,
            field_dispositions=record.field_dispositions,
            completion_command_id=record.completion_command_id,
            completion_command_type=record.completion_command_type,
        )
        return replace(element, configuration_reviews=(review,))

    def read_network(self) -> NetworkReadModel:
        self._require_read_service()
        with self._execution_lock:
            network = self._read_service.network()  # type: ignore[union-attr]
            return replace(
                network,
                elements=tuple(self._with_configuration_review(item) for item in network.elements),
            )

    def read_drawing_register(self) -> DrawingRegisterReadModel:
        """Return a detached immutable snapshot of the active project's Drawing Register."""
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Drawing Register reads require an active project.")
        with self._execution_lock:
            context = lifecycle.context
            register = lifecycle.drawing_register
            generation = lifecycle.activation_generation
            if context is None or register is None or register.project_id != context.project_id:
                raise RuntimeError("The active project's Drawing Register is unavailable or mismatched.")
            entries = tuple(
                DrawingRegisterEntryReadModel(
                    record_id=item.record_id,
                    project_id=item.project_id,
                    drawing_type=item.drawing_type,
                    drawing_number=item.drawing_number,
                    title=item.title,
                    discipline=item.discipline,
                    revision=item.revision,
                    status=item.status,
                    sheet_size=item.sheet_size,
                    scale=item.scale,
                    export_id=item.export_id,
                    source_revision=item.source_revision,
                    output_location=item.output_location,
                    format=item.format,
                    entity_count=item.entity_count,
                    backend_id=item.backend_id,
                    artifact_size=item.artifact_size,
                    artifact_sha256=item.artifact_sha256,
                    source_kind=item.source_kind,
                    source_id=item.source_id,
                    source_document_id=item.source_document_id,
                )
                for item in sorted(register.entries, key=lambda value: value.record_id)
            )
            return DrawingRegisterReadModel(
                project_id=context.project_id,
                activation_generation=generation,
                entries=entries,
            )

    def read_phase_domain_conductor_graph(self) -> PhaseDomainConductorNetwork:
        """Return an immutable, project-scoped snapshot of the physical conductor graph.

        The UI receives detached graph records through this query and must use
        typed Application commands for every mutation. No live Network object
        crosses the Application boundary.
        """
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Phase-domain conductor reads require an active project.")
        with self._execution_lock:
            context = lifecycle.context
            network = lifecycle.network
            if context is None or network is None:
                raise RuntimeError("The active project Network is unavailable.")
            return PhaseDomainConductorNetwork(
                project_id=context.project_id,
                activation_generation=lifecycle.activation_generation,
                topology_revision=network.topology_revision,
                nodes=network.phase_domain_nodes,
                connections=network.phase_domain_connections,
            )

    def execute_phase_domain_command(
        self,
        command: Command,
        *,
        project_id: str,
        activation_generation: int,
        topology_revision: int,
    ) -> ApplicationResult:
        """Execute a phase-domain edit only against the exact previewed graph scope."""
        self._ensure_active()
        allowed = {
            "connectivity.create_phase_domain_node",
            "connectivity.update_phase_domain_node",
            "connectivity.remove_phase_domain_node",
            "connectivity.create_phase_domain_connection",
            "connectivity.update_phase_domain_connection",
            "connectivity.remove_phase_domain_connection",
            "connectivity.set_phase_domain_earth_domain",
        }
        if not isinstance(command, Command) or command.command_type not in allowed:
            raise TypeError("Only canonical phase-domain conductor commands are accepted.")
        if not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("project_id must be a non-empty string.")
        if isinstance(activation_generation, bool) or not isinstance(activation_generation, int) or activation_generation < 1:
            raise ValueError("activation_generation must be a positive integer.")
        if isinstance(topology_revision, bool) or not isinstance(topology_revision, int) or topology_revision < 0:
            raise ValueError("topology_revision must be a non-negative integer.")
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            network = lifecycle.network
            if not lifecycle.has_project or lifecycle.state != "ACTIVE" or context is None or network is None:
                raise RuntimeError("Phase-domain edits require an active project.")
            if (
                context.project_id != project_id.strip()
                or lifecycle.activation_generation != activation_generation
                or network.topology_revision != topology_revision
            ):
                raise RuntimeError("Phase-domain edit rejected: project activation or topology revision changed after preview.")
            return self.execute(command)

    def read_phase_domain_endpoint_catalog(self) -> PhaseDomainEndpointCatalog:
        """Return canonical terminal and Bus choices for phase-domain authoring.

        The catalog is a detached snapshot scoped to the active project and
        topology revision. It exposes identities only, never live Core
        equipment or Terminal objects.
        """
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Phase-domain endpoint choices require an active project.")
        with self._execution_lock:
            context = lifecycle.context
            network = lifecycle.network
            if context is None or network is None:
                raise RuntimeError("The active project Network is unavailable.")
            collections = (
                "batteries", "breakers", "cables", "capacitors",
                "capacitive_voltage_transformers", "current_transformers",
                "disconnectors", "fuses", "generators", "grids", "lines",
                "loads", "motors", "potential_transformers", "reactors",
                "relays", "shunts", "solar", "switches",
                "synchronous_machines", "transformers", "rtds", "thermocouples",
            )
            terminal_references = []
            for collection_name in collections:
                for element in getattr(network, collection_name, ()):
                    equipment_type = EquipmentType(str(element.element_type).strip().lower())
                    for terminal in tuple(getattr(element, "terminals", ())):
                        endpoint = EndpointReference.terminal(
                            equipment_type=equipment_type,
                            equipment_id=element.id,
                            terminal_role=terminal.role,
                        )
                        terminal_references.append(TopologyEndpointReference.from_terminal(endpoint))
            return PhaseDomainEndpointCatalog(
                project_id=context.project_id,
                activation_generation=lifecycle.activation_generation,
                topology_revision=network.topology_revision,
                terminal_references=tuple(terminal_references),
                bus_ids=tuple(bus.id for bus in network.buses),
            )

    def read_study_applicability(self, study_id: str) -> Mapping[str, Any]:
        """Read one equipment-data applicability report through the Application boundary."""
        self._require_read_service()
        with self._execution_lock:
            reader = getattr(self._read_service, "study_applicability", None)
            if not callable(reader):
                raise RuntimeError(
                    "Application read service does not provide study applicability diagnostics."
                )
            return reader(study_id)

    def read_element(self, element_type: str, object_id: str) -> ElementReadModel:
        self._require_read_service()
        with self._execution_lock:
            element = self._read_service.element(element_type, object_id)  # type: ignore[union-attr]
            return self._with_configuration_review(element)
    def read_simple_wire(self, connection_id: str) -> SimpleWireReadModel:
        network = self.read_network()
        for connection in network.simple_wires:
            if connection.connection_id == connection_id:
                return connection
        raise KeyError(f"Simple Wire connection '{connection_id}' is not represented by the Application read model.")

    def build_protection_study_configuration(
        self,
        *,
        evaluation_time: float,
        timestep: float | None = None,
        fault_scenarios: tuple[Any, ...] = (),
        coordination_pairs: tuple[Any, ...] = (),
    ) -> ProtectionStudyConfiguration:
        """Capture the active project's Protection configuration for a non-operating Study Case."""
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            project = lifecycle.context
            if project is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Protection Study configuration requires an active project.")
            generation = lifecycle.activation_generation
            source_revision = self.revision
            configuration_service = getattr(self, "protection_configuration_service", None)
            project_configuration = (
                getattr(configuration_service, "configuration", None)
                if configuration_service is not None else None
            )
            if project_configuration is None:
                raise RuntimeError("The active project has no Protection configuration aggregate.")
            if project_configuration.project_id != project.project_id:
                raise RuntimeError("Protection configuration belongs to a different active project.")
            study_configuration = ProtectionStudyConfiguration.from_project_configuration(
                project_configuration,
                evaluation_time=evaluation_time,
                timestep=timestep,
                fault_scenarios=fault_scenarios,
                coordination_pairs=coordination_pairs,
            )
            current_lifecycle = self.project_lifecycle
            if (
                current_lifecycle.state != "ACTIVE"
                or current_lifecycle.context is not project
                or current_lifecycle.activation_generation != generation
                or getattr(configuration_service, "configuration", None) is not project_configuration
                or self.revision != source_revision
            ):
                raise RuntimeError(
                    "Project, Protection configuration, or source revision changed while capturing the Study configuration."
                )
            return study_configuration

    def read_protection_runtime_restore_status(self) -> dict[str, Any]:
        """Return a detached, project-scoped view of saved Protection timer restoration."""
        lifecycle = self.project_lifecycle
        if lifecycle.state != "ACTIVE" or not lifecycle.has_project:
            raise RuntimeError("Protection runtime status requires an active project.")
        context = lifecycle.context
        if context is None:
            raise RuntimeError("Active Protection runtime status has no project context.")
        status = str(getattr(self, "protection_runtime_restore_status", "NO_PENDING_RUNTIME_STATE"))
        pending = tuple(getattr(self, "_pending_protection_runtime_state", ()) or ())
        element_ids = []
        for payload in pending:
            identity = payload.get("identity") if isinstance(payload, Mapping) else None
            element_id = identity.get("element_id") if isinstance(identity, Mapping) else None
            if isinstance(element_id, str) and element_id.strip():
                element_ids.append(element_id)
        return {
            "project_id": str(context.project_id),
            "activation_generation": int(lifecycle.activation_generation),
            "status": status,
            "pending_snapshot_count": len(pending),
            "element_ids": tuple(dict.fromkeys(element_ids)),
        }

    def read_protection(self) -> ProtectionReadModel:
        self._require_protection_read_service(); return self._protection_read_service.protection()  # type: ignore[union-attr]
    def read_protection_dependency_registry(self):
        """Return a coherent Application-owned dependency-integrity snapshot.

        This is configuration/topology dependency readiness only. It does not
        inspect live sample quality, impose freshness limits, or assert that a
        Protection trip is operationally dispatchable.
        """
        from .protection_dependency import build_protection_dependency_registry

        with self._execution_lock:
            lifecycle = self.project_lifecycle
            if not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError(
                    "Protection dependency reads require an active project."
                )
            context = lifecycle.context
            if context is None:
                raise RuntimeError(
                    "Protection dependency reads require an active project context."
                )
            service = getattr(self, "protection_configuration_service", None)
            configuration = (
                getattr(service, "configuration", None)
                if service is not None else None
            )
            runtime = getattr(self, "protection_runtime", None)
            if configuration is None or runtime is None:
                raise RuntimeError(
                    "Active Protection configuration/runtime is unavailable."
                )
            generation = int(lifecycle.activation_generation)
            if (
                configuration.project_id != str(context.project_id)
                or runtime.configuration is not configuration
                or runtime.network is not lifecycle.network
                or runtime.project_id != str(context.project_id)
                or runtime.activation_generation != generation
            ):
                raise RuntimeError(
                    "Protection configuration/runtime does not belong to the active project generation."
                )
            channels = runtime.channels
            registry = build_protection_dependency_registry(
                lifecycle.network,
                configuration,
                channels,
                activation_generation=generation,
                runtime=runtime,
                runtime_channels=channels,
            )
            current_context = lifecycle.context
            if (
                not lifecycle.has_project
                or lifecycle.state != "ACTIVE"
                or current_context is None
                or str(current_context.project_id) != str(context.project_id)
                or int(lifecycle.activation_generation) != generation
                or getattr(self, "protection_runtime", None) is not runtime
            ):
                raise RuntimeError(
                    "Protection project activation changed while dependency evidence was being captured."
                )
            return registry

    def read_protection_dependency_changes(self, baseline):
        """Compare a caller-held Protection dependency baseline with the active snapshot."""
        from .protection_dependency import (
            ProtectionDependencyRegistry,
            compare_protection_dependency_registries,
        )

        if not isinstance(baseline, ProtectionDependencyRegistry):
            raise TypeError("baseline must be a ProtectionDependencyRegistry snapshot.")
        current = self.read_protection_dependency_registry()
        changes = compare_protection_dependency_registries(baseline, current)
        return current, changes

    def read_protection_configuration(self) -> tuple[Any, ...]:
        """Return the immutable project-scoped function configuration."""
        service = getattr(self, "protection_configuration_service", None)
        configuration = getattr(service, "configuration", None) if service is not None else None
        if configuration is None:
            return ()
        return tuple(configuration.elements)

    def read_protection_zones(self) -> tuple[Any, ...]:
        """Return immutable Protection zones from the active project's configuration."""
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Protection zone reads require an active project.")
        service = getattr(self, "protection_configuration_service", None)
        configuration = getattr(service, "configuration", None) if service is not None else None
        if configuration is None:
            return ()
        return tuple(configuration.zones)


    def _measurement_channel_commissioning_qualification(
        self, channel: Any, *, binding_id: str | None = None
    ) -> tuple[str, tuple[str, ...]]:
        """Resolve commissioning only within one active Application project activation."""
        try:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            generation = lifecycle.activation_generation
            if (
                lifecycle.state != "ACTIVE"
                or not lifecycle.has_project
                or context is None
                or not isinstance(getattr(context, "project_id", None), str)
                or not context.project_id.strip()
                or isinstance(generation, bool)
                or not isinstance(generation, int)
                or generation < 1
            ):
                return "NOT COMMISSIONED", ("Commissioning qualification requires an active project activation.",)
            scope = (context.project_id.strip(), generation)
        except (AttributeError, RuntimeError, TypeError, ValueError):
            return "NOT COMMISSIONED", ("Active project commissioning scope is unavailable.",)

        def scoped_result(status: str, diagnostics: tuple[str, ...]) -> tuple[str, tuple[str, ...]]:
            try:
                current = self.project_lifecycle
                current_context = current.context
                current_generation = current.activation_generation
                current_scope = (
                    current_context.project_id.strip(),
                    current_generation,
                ) if (
                    current.state == "ACTIVE"
                    and current.has_project
                    and current_context is not None
                    and isinstance(getattr(current_context, "project_id", None), str)
                    and current_context.project_id.strip()
                    and isinstance(current_generation, int)
                    and not isinstance(current_generation, bool)
                    and current_generation > 0
                ) else None
            except (AttributeError, RuntimeError, TypeError, ValueError):
                current_scope = None
            if current_scope != scope:
                return "INVALID", ("Project activation changed during commissioning qualification; evidence was withheld.",)
            return status, diagnostics

        reference = getattr(channel, "source_terminal", None)
        equipment_type = getattr(getattr(reference, "equipment_type", None), "value", None)
        normalized_type = str(equipment_type or "").strip().casefold()
        instrument_kind = {
            "ct": "CT", "current_transformer": "CT", "current_transformers": "CT",
            "pt": "PT", "potential_transformer": "PT", "potential_transformers": "PT",
            "cvt": "CVT", "capacitive_voltage_transformer": "CVT",
            "capacitive_voltage_transformers": "CVT",
        }.get(normalized_type)
        if instrument_kind is None:
            return scoped_result("NOT_REQUIRED", ())
        service = getattr(self, "protection_configuration_service", None)
        configuration = getattr(service, "configuration", None) if service is not None else None
        if configuration is None:
            return scoped_result("NOT COMMISSIONED", ("Active Protection configuration is unavailable.",))
        bindings = tuple(
            item for item in configuration.measurement_bindings
            if item.channel_id == str(getattr(channel, "id", ""))
            and (binding_id is None or item.binding_id == binding_id)
        )
        if not bindings:
            if binding_id is not None:
                return scoped_result("NOT COMMISSIONED", (
                    f"Persisted Protection binding {binding_id!r} is not present for this MeasurementChannel.",
                ))
            return scoped_result("NOT COMMISSIONED", (
                "No persisted Protection measurement binding carries commissioning evidence for this instrument channel.",
            ))
        failures: list[str] = []
        statuses: list[str] = []
        expected_unit = "A" if instrument_kind == "CT" else "V"
        for binding in bindings:
            prefix = f"binding {binding.binding_id!r}"
            if binding.instrument_id != getattr(channel, "source_id", None):
                statuses.append("INVALID")
                failures.append(f"{prefix}: instrument identity does not match the MeasurementChannel source.")
                continue
            if binding.measurement_type.strip().casefold() != ("current" if instrument_kind == "CT" else "voltage"):
                statuses.append("INVALID")
                failures.append(f"{prefix}: measurement family does not match {instrument_kind}.")
                continue
            if getattr(channel, "unit", None) != expected_unit:
                statuses.append("INVALID")
                failures.append(f"{prefix}: channel unit must be canonical {expected_unit}.")
                continue
            try:
                record = binding.commissioning_record
            except (TypeError, ValueError, KeyError) as exc:
                statuses.append("INVALID")
                failures.append(f"{prefix}: commissioning evidence cannot be decoded: {exc}.")
                continue
            if record is None:
                statuses.append("NOT COMMISSIONED")
                failures.append(f"{prefix}: commissioning evidence is missing.")
                continue
            if record.schema_version == 1:
                statuses.append("LEGACY-UNQUALIFIED")
                failures.append(f"{prefix}: schema-v1 commissioning evidence is legacy-unqualified.")
                continue
            if (
                record.instrument_type != instrument_kind
                or record.instrument_id != binding.instrument_id
                or record.channel_id != binding.channel_id
                or record.binding_id != binding.binding_id
                or record.primary_unit != expected_unit
                or record.secondary_unit != expected_unit
            ):
                statuses.append("INVALID")
                failures.append(f"{prefix}: commissioning identity or canonical unit basis is inconsistent.")
                continue
            diagnostics = record.validate_binding(binding, channel)
            if diagnostics:
                statuses.append("INVALID")
                failures.extend(f"{prefix}: {item}" for item in diagnostics)
            else:
                statuses.append("QUALIFIED")
        if statuses and all(item == "QUALIFIED" for item in statuses):
            return scoped_result("QUALIFIED", ())
        if "INVALID" in statuses:
            return scoped_result("INVALID", tuple(failures))
        if "LEGACY-UNQUALIFIED" in statuses:
            return scoped_result("LEGACY-UNQUALIFIED", tuple(failures))
        return scoped_result("NOT COMMISSIONED", tuple(failures))

    def read_protection_measurement_bindings(
        self, *, protection_element_id: str | None = None, relay_id: str | None = None
    ) -> tuple[ProtectionMeasurementBindingReadModel, ...]:
        """Return detached physical-source-to-RelayInput binding snapshots."""
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Protection measurement binding reads require an active project.")
        for name, value in (("protection_element_id", protection_element_id), ("relay_id", relay_id)):
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be a non-empty string or None.")
        service = getattr(self, "protection_configuration_service", None)
        configuration = getattr(service, "configuration", None) if service is not None else None
        if configuration is None:
            return ()
        elements_by_id = {item.element_id: item for item in configuration.elements}
        result = []
        for binding in sorted(configuration.measurement_bindings, key=lambda item: item.binding_id):
            element = elements_by_id.get(binding.protection_element_id)
            if element is None:
                continue
            if protection_element_id is not None and binding.protection_element_id != protection_element_id.strip():
                continue
            if relay_id is not None and element.relay_id != relay_id.strip():
                continue
            result.append(ProtectionMeasurementBindingReadModel(
                binding_id=binding.binding_id,
                protection_element_id=binding.protection_element_id,
                source_equipment_id=binding.source_equipment_id,
                source_endpoint_reference=dict(binding.source_endpoint_reference.to_mapping()),
                electrical_side=binding.electrical_side,
                measurement_type=binding.measurement_type,
                phase_or_sequence=binding.phase_or_sequence,
                result_quantity=binding.result_quantity,
                instrument_id=binding.instrument_id,
                instrument_ratio=binding.instrument_ratio,
                channel_id=binding.channel_id,
                relay_input_id=binding.relay_input_id,
                metadata=dict(binding.metadata),
                instrument_primary_side=binding.instrument_primary_side,
                instrument_primary_component_fingerprint=binding.instrument_primary_component_fingerprint,
            ))
        return tuple(result)

    def evaluate_differential_protection(self, *, scheme_id: str, samples: Mapping[str, Any]):
        """Return an Application-validated, non-actuating ANSI 87 report."""
        lifecycle = self.project_lifecycle
        if not lifecycle.has_project or lifecycle.state != "ACTIVE":
            raise RuntimeError("Differential protection evaluation requires an active project.")
        service = getattr(self, "protection_configuration_service", None)
        if service is None or service.configuration is None:
            raise RuntimeError("Protection configuration service is unavailable.")
        report = service.evaluate_differential_scheme(scheme_id=scheme_id, samples=samples)
        if (
            lifecycle.state != "ACTIVE"
            or getattr(self, "protection_configuration_service", None) is not service
            or service.configuration is None
        ):
            raise RuntimeError("Project protection context changed during differential evaluation.")
        return report

    def read_protection_function_configurations(
        self, *, relay_id: str | None = None
    ) -> tuple[ProtectionFunctionConfigurationReadModel, ...]:
        """Return detached, metadata-backed function configuration snapshots."""
        from core.protection.function_catalog import (
            ProtectionFunctionStatus,
            get_protection_function,
        )

        service = getattr(self, "protection_configuration_service", None)
        project_configuration = getattr(service, "configuration", None) if service is not None else None
        if project_configuration is None:
            return ()
        if relay_id is not None and (not isinstance(relay_id, str) or not relay_id.strip()):
            raise ValueError("relay_id must be a non-empty string or None.")

        result = []
        for configuration in sorted(project_configuration.elements, key=lambda item: str(item.element_id)):
            if relay_id is not None and str(configuration.relay_id) != relay_id.strip():
                continue
            try:
                specification = get_protection_function(configuration.function_code)
            except (KeyError, TypeError, ValueError):
                specification = None
            contract = (
                specification.settings_contract
                if specification is not None
                and specification.status is ProtectionFunctionStatus.IMPLEMENTED
                else None
            )
            defaults = contract.default_values if contract is not None else {}
            setting_models = []
            modeled_keys = set()
            if contract is not None:
                for definition in contract.fields:
                    modeled_keys.add(definition.key)
                    configured = definition.key in configuration.settings
                    has_default = definition.key in defaults
                    value = (
                        configuration.settings[definition.key]
                        if configured
                        else defaults.get(definition.key)
                    )
                    setting_models.append(ProtectionSettingValueReadModel(
                        key=definition.key,
                        label=definition.label,
                        datatype=definition.datatype,
                        unit=definition.unit,
                        value=value,
                        required=definition.required,
                        configured=configured,
                        default_value=defaults.get(definition.key),
                        has_default=has_default,
                        choices=definition.choices,
                        choices_by=definition.choices_by,
                        choices_by_value=definition.choices_by_value or {},
                        editable=True,
                    ))
            residual_input = (
                configuration.residual_current_input.to_dict()
                if configuration.residual_current_input is not None
                else None
            )
            result.append(ProtectionFunctionConfigurationReadModel(
                element_id=str(configuration.element_id),
                relay_id=str(configuration.relay_id),
                function_code=str(configuration.function_code),
                name=str(configuration.name),
                settings=tuple(setting_models),
                input_channel_ids=dict(configuration.input_channel_ids),
                enabled=bool(configuration.enabled),
                blocked=bool(configuration.blocked),
                priority=int(configuration.priority),
                action_target_type=configuration.action_target_type,
                action_target_id=configuration.action_target_id,
                action_type=configuration.action_type,
                residual_current_input=residual_input,
                metadata=dict(configuration.metadata),
                unmodeled_settings={
                    key: value for key, value in configuration.settings.items()
                    if key not in modeled_keys
                },
                settings_editable=contract is not None,
                implementation_status=(
                    specification.status.value if specification is not None else "UNKNOWN"
                ),
            ))
        return tuple(result)

    def read_protection_tcc_curves(
        self, *, relay_id: str | None = None
    ) -> tuple[ProtectionTCCCurveReadModel, ...]:
        """Return Application-owned IEC/IEEE inverse-time TCC snapshots."""
        from core.protection.tcc_read_model import build_protection_tcc_read_model

        if relay_id is not None and (
            not isinstance(relay_id, str) or not relay_id.strip()
        ):
            raise ValueError("relay_id must be a non-empty string or None.")

        configurations = self.read_protection_function_configurations(
            relay_id=relay_id
        )
        result: list[ProtectionTCCCurveReadModel] = []
        for configuration in configurations:
            element_id = configuration.element_id
            owner_relay_id = configuration.relay_id
            function_code = configuration.function_code.strip().upper()
            if function_code not in {"51", "51N"}:
                result.append(ProtectionTCCCurveReadModel(
                    element_id=element_id,
                    relay_id=owner_relay_id,
                    function_code=function_code,
                    curve=None,
                    diagnostic=(
                        f"ANSI {function_code} does not use an inverse-time TCC in this view."
                    ),
                ))
                continue

            settings = {item.key: item.value for item in configuration.settings}
            pickup = settings.get("pickup")
            curve = settings.get("curve")
            time_dial = settings.get("TMS", settings.get("time_dial"))
            curve_standard = settings.get("curve_standard", "IEC")
            missing = [
                name for name, value in (
                    ("pickup", pickup),
                    ("curve", curve),
                    ("TMS/time_dial", time_dial),
                )
                if value is None
            ]
            if missing:
                result.append(ProtectionTCCCurveReadModel(
                    element_id=element_id,
                    relay_id=owner_relay_id,
                    function_code=function_code,
                    curve=None,
                    diagnostic="TCC unavailable; missing " + ", ".join(missing) + ".",
                ))
                continue
            try:
                model = build_protection_tcc_read_model(
                    pickup,
                    curve_standard=curve_standard,
                    curve=curve,
                    time_dial=time_dial,
                    points=31,
                )
            except (KeyError, TypeError, ValueError, ArithmeticError) as exc:
                result.append(ProtectionTCCCurveReadModel(
                    element_id=element_id,
                    relay_id=owner_relay_id,
                    function_code=function_code,
                    curve=None,
                    diagnostic=f"TCC refused: {type(exc).__name__}: {exc}",
                ))
                continue
            result.append(ProtectionTCCCurveReadModel(
                element_id=element_id,
                relay_id=owner_relay_id,
                function_code=function_code,
                curve=model,
            ))
        return tuple(result)

    def read_physical_relay_configuration(
        self, relay_id: str
    ) -> PhysicalRelayConfigurationReadModel:
        """Return physical Relay configuration separately from runtime telemetry.

        Raw plugin settings remain inspectable but read-only until the plugin
        declares a typed setting schema.
        """
        relay = self.read_relay(relay_id)
        return PhysicalRelayConfigurationReadModel(
            relay_id=relay.object_id,
            name=relay.name,
            relay_type=relay.relay_type,
            plugin_id=relay.plugin_id,
            settings=relay.settings,
            in_service=relay.in_service,
            enabled=relay.enabled,
            blocked=relay.blocked,
            settings_editable=False,
            settings_editability_reason=(
                "No plugin-declared setting schema is currently exposed through the Application read contract."
                if relay.settings else
                "No plugin-specific setting fields are declared in the Application read contract."
            ),
        )


    def update_physical_relay_configuration(
        self, *, relay_id: str, name: str, enabled: bool,
        blocked: bool, in_service: bool,
    ) -> ApplicationResult:
        """Update supported physical Relay fields through UpdateRelayCommand.

        Opaque plugin settings are intentionally excluded until a plugin-owned
        typed setting schema is available. Only changed fields are submitted,
        avoiding unnecessary device lifecycle transitions.
        """
        if not isinstance(relay_id, str) or not relay_id.strip():
            raise ValueError("relay_id must be a non-empty string.")
        if not isinstance(name, str):
            raise TypeError("Relay name must be a string.")
        for key, value in (("enabled", enabled), ("blocked", blocked), ("in_service", in_service)):
            if not isinstance(value, bool):
                raise TypeError(f"{key} must be bool.")

        current = self.read_physical_relay_configuration(relay_id.strip())
        updates: dict[str, Any] = {}
        if name != current.name:
            updates["name"] = name
        if enabled != current.enabled:
            updates["enabled"] = enabled
        if blocked != current.blocked:
            updates["blocked"] = blocked
        if in_service != current.in_service:
            updates["in_service"] = in_service
        if not updates:
            raise ValueError("No physical Relay configuration changes were supplied.")

        from core.application.commands.relay_commands import UpdateRelayCommand
        return self.execute(UpdateRelayCommand(relay_id=relay_id.strip(), **updates))

    def update_protection_function_settings(
        self, *, element_id: str, settings: Mapping[str, Any]
    ) -> ApplicationResult:
        """Update one function's settings through the canonical Protection command.

        The Application merges submitted fields into the existing immutable
        project configuration and delegates value validation, transaction,
        undo and event behavior to the existing command/service.
        """
        if not isinstance(element_id, str) or not element_id.strip():
            raise ValueError("element_id must be a non-empty string.")
        if not isinstance(settings, Mapping) or not settings:
            raise ValueError("settings must be a non-empty mapping.")

        service = getattr(self, "protection_configuration_service", None)
        project_configuration = getattr(service, "configuration", None) if service is not None else None
        if project_configuration is None:
            raise RuntimeError("No active project Protection configuration is available.")
        current = project_configuration.get(element_id.strip())
        merged_settings = dict(current.settings)
        for key, value in settings.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError("Protection setting keys must be non-empty strings.")
            merged_settings[key.strip()] = value

        from dataclasses import replace
        from core.application.commands.protection_configuration_commands import (
            UpdateProtectionConfigurationCommand,
        )

        replacement = replace(current, settings=merged_settings)
        return self.execute(
            UpdateProtectionConfigurationCommand(configuration=replacement)
        )

    def read_relay(self, relay_id: str) -> RelayReadModel:
        self._require_protection_read_service(); return self._protection_read_service.relay(relay_id)  # type: ignore[union-attr]

    def _project_scope_metadata(self) -> dict[str, object]:
        context = self.project_lifecycle.context
        return {"project_id": context.project_id if context is not None else None,
                "activation_generation": self.project_lifecycle.activation_generation}

    @staticmethod
    def _selection_batch_contains_core_mutation(command: Command | None) -> bool:
        if command is None or command.command_type != "sld.delete_selection_batch":
            return False
        return any(
            str(getattr(child, "command_type", "")).startswith("model.delete_")
            or getattr(child, "command_type", None) == "connectivity.remove_simple_wire"
            for child in tuple(command.payload.get("commands", ()))
        )

    @staticmethod
    def _selection_batch_contains_topology_mutation(command: Command | None) -> bool:
        if command is None or command.command_type != "sld.delete_selection_batch":
            return False
        return any(
            RevisionService.is_topology_command(child)
            for child in tuple(command.payload.get("commands", ()))
            if isinstance(child, Command)
        )

    def _publish_semantic_events(self, command: Command, result: ApplicationResult, *, operation: str) -> None:
        project_scope = self._project_scope_metadata()
        project_id = project_scope.get("project_id")
        activation_generation = project_scope.get("activation_generation")
        if not isinstance(project_id, str) or not project_id.strip():
            raise RuntimeError("Application semantic event cannot be published without an active project identity.")
        if (
            isinstance(activation_generation, bool)
            or not isinstance(activation_generation, int)
            or activation_generation < 1
        ):
            raise RuntimeError("Application semantic event cannot be published without a positive activation generation.")
        result_project_id = result.metadata.get("project_id")
        result_generation = result.metadata.get("activation_generation")
        if result_project_id is not None and result_project_id != project_id:
            raise RuntimeError("Application result provenance belongs to a different project than the active semantic-event scope.")
        if result_generation is not None and (
            isinstance(result_generation, bool)
            or not isinstance(result_generation, int)
            or result_generation != activation_generation
        ):
            raise RuntimeError("Application result provenance belongs to a different activation generation than the active semantic-event scope.")
        metadata = {
            **dict(result.metadata),
            "command_id": str(command.command_id),
            "message": result.message,
            "operation": operation,
            **project_scope,
        }
        command_document_id = command.payload.get("document_id") if isinstance(command.payload, Mapping) else None
        if isinstance(command_document_id, str) and command_document_id.strip():
            metadata["document_id"] = command_document_id.strip()
        elif str(command.command_type).startswith(("sld.", "draft.")):
            active_presentation = self.presentation
            active_document_id = getattr(active_presentation, "document_id", None) if active_presentation is not None else None
            if isinstance(active_document_id, str) and active_document_id.strip():
                metadata["document_id"] = active_document_id.strip()
        if command.command_type in {
            "measurement.create_channel",
            "measurement.update_channel",
            "measurement.delete_channel",
        }:
            definition = command.payload.get("definition", {})
            channel_id = str(
                result.metadata.get("channel_id")
                or command.payload.get("channel_id")
                or (definition.get("channel_id") if isinstance(definition, Mapping) else "")
            ).strip()
            source_id = result.metadata.get("source_id")
            terminal_role = result.metadata.get("terminal_role")
            if isinstance(definition, Mapping):
                source_id = source_id or definition.get("source") or definition.get("source_id")
                terminal = definition.get("source_terminal", {})
                if isinstance(terminal, Mapping):
                    terminal_role = terminal_role or terminal.get("terminal_role")
            if not channel_id:
                raise RuntimeError("Measurement channel semantic event lacks a stable channel identity.")
            self._event_bus.publish(MeasurementChannelChanged(
                operation=operation,
                channel_id=channel_id,
                source_id=str(source_id) if source_id is not None else None,
                terminal_role=str(terminal_role) if terminal_role is not None else None,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                metadata=metadata,
            ))
            return
        if command.command_type in {
            "measurement.configure_ct_transient_model",
            "measurement.remove_ct_transient_model",
        }:
            ct_id = str(
                result.metadata.get("ct_id")
                or command.payload.get("ct_id")
                or ""
            ).strip()
            project_id = metadata.get("project_id")
            activation_generation = metadata.get("activation_generation")
            if not ct_id:
                raise RuntimeError("CT transient model event lacks a stable CT identity.")
            if not isinstance(project_id, str) or not project_id.strip():
                raise RuntimeError("CT transient model event lacks the active project identity.")
            if (
                isinstance(activation_generation, bool)
                or not isinstance(activation_generation, int)
                or activation_generation < 1
            ):
                raise RuntimeError("CT transient model event lacks the active generation.")
            self._event_bus.publish(CTTransientModelChanged(
                operation=operation,
                ct_id=ct_id,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                metadata=metadata,
            ))
            return
        if command.command_type == SET_INSTRUMENTATION_WIRING_INVENTORY:
            expected_inventory = command.payload.get("expected_inventory")
            replacement_inventory = command.payload.get("replacement_inventory")
            if expected_inventory is None or replacement_inventory is None:
                raise RuntimeError("Instrumentation wiring semantic event lacks inventory snapshots.")
            collection_names = (
                "cables", "cores", "panel_wires", "signals",
                "signal_bindings", "connection_hops", "tag_policy",
                "terminal_blocks", "terminal_points", "terminal_accessories",
                "endpoint_bindings", "ct_secondary_circuits",
                "voltage_transformer_secondary_circuits",
            )
            changed_collections = tuple(
                name for name in collection_names
                if getattr(expected_inventory, name, None)
                != getattr(replacement_inventory, name, None)
            )
            if not changed_collections:
                raise RuntimeError("Instrumentation wiring command changed no canonical inventory collection.")
            project_id = metadata.get("project_id")
            activation_generation = metadata.get("activation_generation")
            if not isinstance(project_id, str) or not project_id.strip():
                raise RuntimeError("Instrumentation wiring semantic event lacks the active project identity.")
            if (
                isinstance(activation_generation, bool)
                or not isinstance(activation_generation, int)
                or activation_generation < 1
            ):
                raise RuntimeError("Instrumentation wiring semantic event lacks the active generation.")
            self._event_bus.publish(InstrumentationWiringChanged(
                operation=operation,
                project_id=project_id,
                activation_generation=activation_generation,
                changed_collections=changed_collections,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                metadata=metadata,
            ))
            return
        if command.command_type == "application.drawing_register.replace":
            expected_register = command.payload.get("expected_register")
            replacement_register = command.payload.get("replacement_register")
            if expected_register is None or replacement_register is None:
                raise RuntimeError("Drawing Register semantic event lacks immutable before/after snapshots.")
            expected_entries = {item.record_id: item for item in expected_register.entries}
            replacement_entries = {item.record_id: item for item in replacement_register.entries}
            changed_record_ids = tuple(sorted(
                record_id
                for record_id in expected_entries.keys() | replacement_entries.keys()
                if expected_entries.get(record_id) != replacement_entries.get(record_id)
            ))
            resulting_register = expected_register if operation == "undo" else replacement_register
            self._event_bus.publish(DrawingRegisterChanged(
                operation=operation,
                project_id=project_id,
                activation_generation=activation_generation,
                entry_count=len(resulting_register.entries),
                changed_record_ids=changed_record_ids,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                metadata=metadata,
            ))
            return
        if command.command_type in {
            "protection.create_configuration",
            "protection.update_configuration",
            "protection.delete_configuration",
            "protection.bind_measurement",
            "protection.unbind_measurement",
            "protection.create_measurement_binding",
            "protection.rebind_measurement_binding",
            "protection.commission_measurement_binding",
        }:
            self._event_bus.publish(ProtectionChanged(
                operation=operation,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                metadata=metadata,
            ))
            return
        if command.command_type in {
            "draft.add_equipment", "draft.update_equipment", "draft.remove_equipment",
            "draft.add_connection", "draft.create_connection", "draft.remove_connection",
            "draft.reconnect_connection", "draft.paste_selection",
            "draft.replace_connection_with_branch",
        }:
            self._event_bus.publish(DraftChanged(
                operation=operation,
                metadata=metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            return
        if command.command_type == "connectivity.reconnect_simple_wire":
            event_metadata = {
                **metadata,
                "connection_id": str(result.metadata.get("connection_id") or ""),
                "reconnected_end": str(result.metadata.get("reconnected_end") or ""),
                "identity_preserved": result.metadata.get("identity_preserved") is True,
                "presentation_operation": "simple_wire_endpoint_reconnection",
                "atomic": True,
            }
            if not event_metadata["connection_id"] or not event_metadata["identity_preserved"]:
                raise RuntimeError("Simple Wire reconnection event lacks canonical connection identity.")
            self._event_bus.publish(TopologyChanged(
                operation=operation,
                metadata=event_metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            self._event_bus.publish(NetworkChanged(
                operation=operation,
                metadata=event_metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            self._event_bus.publish(SLDPresentationChanged(
                operation=operation,
                metadata=event_metadata,
                correlation_id=command.correlation_id,
                causation_id=command.command_id,
            ))
            return
        if command.command_type == "connectivity.replace_committed_simple_wire":
            branch_id = str(result.metadata.get("branch_id") or command.payload.get("branch_id") or "").strip()
            branch_kind = str(result.metadata.get("branch_kind") or command.payload.get("branch_kind") or "").lower()
            if not branch_id or branch_kind not in {"line", "cable"}:
                raise RuntimeError("Committed branch replacement semantic event lacks canonical branch identity/type.")
            event_metadata = {
                **metadata,
                "element_id": branch_id,
                "element_type": branch_kind,
                "replaced_connection_id": str(
                    result.metadata.get("replaced_connection_id")
                    or command.payload.get("connection_id")
                    or ""
                ),
                "presentation_operation": "committed_branch_replacement",
                "atomic": True,
            }
            effective_action = "remove" if operation == "undo" else "create"
            event_type = ElementRemoved if effective_action == "remove" else ElementCreated
            self._event_bus.publish(event_type(
                element_id=branch_id,
                element_type=branch_kind,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                metadata=event_metadata,
            ))
            self._event_bus.publish(TopologyChanged(
                operation=operation,
                metadata=event_metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            self._event_bus.publish(NetworkChanged(
                operation=operation,
                metadata=event_metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            self._event_bus.publish(SLDPresentationChanged(
                operation=operation,
                metadata=event_metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            return
        if command.command_type == INSERT_EQUIPMENT_INTO_CONNECTION:
            payload = dict(metadata)
            command_payload = command.payload
            payload.setdefault("connection_id", str(command_payload["connection_id"]))
            payload.setdefault("equipment_type", str(command_payload["equipment_type"]))
            payload.setdefault(
                "equipment_id",
                str(
                    command_payload.get("equipment_id")
                    or f"insert-{command.command_id.hex}"
                ),
            )
            payload.setdefault("insertion_position", tuple(command_payload["insertion_position"]))
            payload.setdefault("orientation", float(command_payload["orientation"]))
            payload.setdefault("segment_index", int(command_payload["segment_index"]))
            payload.setdefault(
                "replacement_connection_ids",
                (
                    f"{command_payload['connection_id']}-A",
                    f"{command_payload['connection_id']}-B",
                ),
            )
            effective_action = "remove" if operation == "undo" else "create"
            if effective_action == "remove":
                self._event_bus.publish(ElementRemoved(
                    element_id=str(payload["equipment_id"]),
                    element_type=str(payload["equipment_type"]),
                    correlation_id=command.correlation_id,
                    causation_id=command.causation_id,
                    metadata=payload,
                ))
            else:
                self._event_bus.publish(ElementCreated(
                    element_id=str(payload["equipment_id"]),
                    element_type=str(payload["equipment_type"]),
                    correlation_id=command.correlation_id,
                    causation_id=command.causation_id,
                    metadata=payload,
                ))
            self._event_bus.publish(TopologyChanged(operation=operation, metadata=payload, correlation_id=command.correlation_id, causation_id=command.causation_id))
            self._event_bus.publish(NetworkChanged(operation=operation, metadata=payload, correlation_id=command.correlation_id, causation_id=command.causation_id))
            self._event_bus.publish(SLDPresentationChanged(operation=operation, metadata={**payload, "presentation_operation": "electrical_insertion"}, correlation_id=command.correlation_id, causation_id=command.causation_id))
            return
        if command.command_type == "network.commit_draft":
            if operation == "execute":
                commit_metadata = {
                    **metadata,
                    "presentation_operation": "network_commit_draft",
                }
                self._event_bus.publish(NetworkCommitted(
                    metadata=commit_metadata,
                    correlation_id=command.correlation_id,
                    causation_id=command.causation_id,
                ))
            else:
                # Undo/redo of a Draft→Core commit changes the authoritative
                # network and its persistent SLD companion state together.
                # Mark the network event as one half of the same projection
                # boundary so the UI coordinator can defer its canvas refresh
                # until the matching SLDPresentationChanged event.
                self._event_bus.publish(NetworkChanged(
                    operation=operation,
                    metadata={
                        **metadata,
                        "presentation_operation": "network_commit_draft",
                    },
                    correlation_id=command.correlation_id,
                    causation_id=command.causation_id,
                ))
            # The persistent SLD mutation is part of the same originating
            # Application transaction. This event is emitted only after the
            # transaction has committed (or an undo/redo journal has completed),
            # and therefore never advertises an uncommitted presentation state.
            self._event_bus.publish(SLDPresentationChanged(
                operation=operation,
                metadata={
                    **metadata,
                    "presentation_operation": "network_commit_draft",
                },
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            return
        if command.command_type in {"connectivity.create_junction", "connectivity.remove_junction"}:
            action = "create" if command.command_type == "connectivity.create_junction" else "remove"
            if operation == "undo":
                action = "remove" if action == "create" else "create"
            junction_id = str(metadata.get("junction_id") or command.payload.get("junction_id"))
            event_type = JunctionCreated if action == "create" else JunctionRemoved
            self._event_bus.publish(event_type(
                junction_id=junction_id, correlation_id=command.correlation_id,
                causation_id=command.causation_id, metadata=metadata,
            ))
            self._event_bus.publish(TopologyChanged(operation=operation, metadata=metadata,
                correlation_id=command.correlation_id, causation_id=command.causation_id))
            self._event_bus.publish(NetworkChanged(operation=operation, metadata=metadata,
                correlation_id=command.correlation_id, causation_id=command.causation_id))
        elif command.command_type in {"connectivity.create_simple_wire", "connectivity.remove_simple_wire"}:
            action = "create" if command.command_type.endswith("create_simple_wire") else "remove"
            if operation == "undo":
                action = "remove" if action == "create" else "create"
            event_type = SimpleWireConnectionCreated if action == "create" else SimpleWireConnectionRemoved
            endpoint_a = metadata.get("endpoint_a") or getattr(command, "payload", {}).get("endpoint_a")
            endpoint_b = metadata.get("endpoint_b") or getattr(command, "payload", {}).get("endpoint_b")
            if endpoint_a is None or endpoint_b is None:
                raise RuntimeError(
                    f"Simple Wire semantic event lacks endpoint snapshots for {metadata.get('connection_id')!r}."
                )
            if hasattr(endpoint_a, "to_mapping"):
                endpoint_a = endpoint_a.to_mapping()
            if hasattr(endpoint_b, "to_mapping"):
                endpoint_b = endpoint_b.to_mapping()
            self._event_bus.publish(event_type(
                connection_id=str(metadata.get("connection_id") or getattr(command, "payload", {}).get("connection_id")),
                endpoint_a=endpoint_a,
                endpoint_b=endpoint_b,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                metadata=metadata,
            ))
            self._event_bus.publish(TopologyChanged(operation=operation, metadata=metadata, correlation_id=command.correlation_id, causation_id=command.causation_id))
            self._event_bus.publish(NetworkChanged(operation=operation, metadata=metadata, correlation_id=command.correlation_id, causation_id=command.causation_id))
        elif command.command_type in {"model.connect_terminal", "model.disconnect_terminal", "model.reconnect_terminal"}:
            self._event_bus.publish(TopologyChanged(operation=operation, metadata=metadata, correlation_id=command.correlation_id, causation_id=command.causation_id))
            self._event_bus.publish(NetworkChanged(operation=operation, metadata=metadata, correlation_id=command.correlation_id, causation_id=command.causation_id))
        elif command.command_type == "control.execute_trip_batch":
            breaker_ids = tuple(command.payload.get("breaker_ids", ()))
            batch_metadata = {
                **metadata,
                "breaker_ids": breaker_ids,
                "atomic": True,
                "command_type": command.command_type,
            }
            self._event_bus.publish(TopologyChanged(
                operation=operation,
                metadata=batch_metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            self._event_bus.publish(NetworkChanged(
                operation=operation,
                metadata=batch_metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
        elif command.command_type == "model.update_batch":
            children = tuple(command.payload.get("commands", ()))
            batch_metadata = {
                **metadata,
                "command_type": command.command_type,
                "child_command_ids": tuple(str(child.command_id) for child in children),
                "equipment_count": len(children),
                "atomic": True,
            }
            for child in children:
                child_metadata = {
                    **batch_metadata,
                    "batch_command_id": str(command.command_id),
                    "child_command_id": str(child.command_id),
                }
                self._publish_model_event(child, child_metadata, operation=operation)
            self._event_bus.publish(NetworkChanged(
                operation=operation,
                metadata=batch_metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            return
        elif command.command_type.startswith("model."):
            self._publish_model_event(command, metadata, operation=operation); self._publish_network_changed(command, metadata)
        elif command.command_type.startswith("control."): self._publish_control_event(command, result, metadata, operation=operation)
        elif command.command_type == "sld.delete_selection_batch":
            children = tuple(command.payload.get("commands", ()))
            deleted_equipment = tuple(
                {
                    "element_id": str(child.payload.get(identity_fields[0], "")),
                    "element_type": child.command_type.removeprefix("model.delete_"),
                }
                for child in children
                if str(child.command_type).startswith("model.delete_")
                for identity_fields in (tuple(
                    key for key in child.payload
                    if isinstance(key, str) and key.endswith("_id")
                    and key not in {"command_id", "correlation_id", "causation_id", "project_id"}
                ),)
                if len(identity_fields) == 1
            )
            removed_wire_ids = tuple(
                str(child.payload.get("connection_id", ""))
                for child in children
                if child.command_type == "connectivity.remove_simple_wire"
            )
            deleted_branch_ids = tuple(
                str(child.payload.get("line_id" if child.command_type == "model.delete_line" else "cable_id", ""))
                for child in children
                if child.command_type in {"model.delete_line", "model.delete_cable"}
            )
            payload = {
                **metadata,
                "command_type": command.command_type,
                "document_id": str(command.payload.get("document_id", "")),
                "child_command_ids": tuple(str(child.command_id) for child in children),
                "deleted_equipment": deleted_equipment,
                "removed_simple_wire_ids": removed_wire_ids,
                "deleted_branch_ids": deleted_branch_ids,
                "presentation_operation": "selection_delete_batch",
                "atomic": True,
            }
            if self._selection_batch_contains_topology_mutation(command):
                self._event_bus.publish(TopologyChanged(operation=operation, metadata=payload, correlation_id=command.correlation_id, causation_id=command.causation_id))
            if self._selection_batch_contains_core_mutation(command):
                self._event_bus.publish(NetworkChanged(operation=operation, metadata=payload, correlation_id=command.correlation_id, causation_id=command.causation_id))
            self._event_bus.publish(SLDPresentationChanged(
                operation=operation,
                metadata={**payload, "presentation_operation": "selection_delete_batch"},
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
            return
        elif command.command_type.startswith("sld."):
            payload = dict(result.metadata)
            payload.update(metadata)
            # SLD commands mutate the Application-active presentation. Publish
            # its canonical document identity so projection subscribers never
            # infer event ownership from whichever editor currently has focus.
            document_id = getattr(self.presentation, "document_id", None)
            if isinstance(document_id, str) and document_id.strip():
                payload["document_id"] = document_id
            self._event_bus.publish(SLDPresentationChanged(operation=operation, metadata=payload,
                                                          correlation_id=command.correlation_id,
                                                          causation_id=command.causation_id))

    def _publish_control_event(self, command: Command, result: ApplicationResult, metadata: dict[str, object], *, operation: str) -> None:
        command_type=command.command_type; payload=dict(result.metadata); payload.update(metadata); cid,caid=command.correlation_id,command.causation_id
        effective=command_type if operation!="undo" else {ADD_CONTROL_COMPONENT:REMOVE_CONTROL_COMPONENT,REMOVE_CONTROL_COMPONENT:ADD_CONTROL_COMPONENT,CONNECT_CONTROL_SIGNALS:DISCONNECT_CONTROL_SIGNALS,DISCONNECT_CONTROL_SIGNALS:CONNECT_CONTROL_SIGNALS,ADD_LADDER_RUNG:REMOVE_LADDER_RUNG,REMOVE_LADDER_RUNG:ADD_LADDER_RUNG,ADD_LOGIC_DEPENDENCY:REMOVE_LOGIC_DEPENDENCY,REMOVE_LOGIC_DEPENDENCY:ADD_LOGIC_DEPENDENCY,ADD_CONTROL_ACTION_BINDING:REMOVE_CONTROL_ACTION_BINDING,REMOVE_CONTROL_ACTION_BINDING:ADD_CONTROL_ACTION_BINDING,ADD_CONTROL_INTERLOCK:REMOVE_CONTROL_INTERLOCK,REMOVE_CONTROL_INTERLOCK:ADD_CONTROL_INTERLOCK,ADD_DYNAMIC_CONTROL_ASSOCIATION:REMOVE_DYNAMIC_CONTROL_ASSOCIATION,REMOVE_DYNAMIC_CONTROL_ASSOCIATION:ADD_DYNAMIC_CONTROL_ASSOCIATION}.get(command_type,command_type)
        # Any persistent Control graph/configuration mutation invalidates
        # queued as well as active work, including undo/redo and action bindings.
        self._control_scheduler_cancel.set()
        self._control_manual_cancel.set()
        self._control_scheduler_pause_requested.clear()
        self._control_runtime_generation += 1
        self._control_scheduler_state = "stopped"
        self._control_scheduler_next_due = None
        self._control_scheduler_remaining = 0.0
        self._control_scheduler_scope = None
        self._control_scheduler_error = (
            "Control scheduler stopped because the Control program changed."
        )
        if effective==ADD_CONTROL_COMPONENT: self._event_bus.publish(ControlComponentCreated(component_id=str(payload["component_id"]),component_type=str(payload.get("component_type","")),metadata=payload,correlation_id=cid,causation_id=caid))
        elif effective==REMOVE_CONTROL_COMPONENT: self._event_bus.publish(ControlComponentRemoved(component_id=str(payload["component_id"]),metadata=payload,correlation_id=cid,causation_id=caid))
        elif effective==CONNECT_CONTROL_SIGNALS: self._event_bus.publish(ControlConnectionCreated(source_id=str(command.payload["source_component"]),target_id=str(command.payload["target_component"]),metadata=payload,correlation_id=cid,causation_id=caid))
        elif effective==DISCONNECT_CONTROL_SIGNALS: self._event_bus.publish(ControlConnectionRemoved(source_id=str(command.payload["source_component"]),target_id=str(command.payload["target_component"]),metadata=payload,correlation_id=cid,causation_id=caid))
        elif command_type.startswith("control."):
            self._event_bus.publish(ControlProgramChanged(metadata={**payload,"command_type":command_type,"effective_event":effective},correlation_id=cid,causation_id=caid))

    def _publish_history_events(self, command: Command | None, result: ApplicationResult, *, operation: str) -> None:
        if command is not None: self._publish_semantic_events(command, result, operation=operation)

    def _publish_model_event(self, command: Command, metadata: dict[str, object], *, operation: str) -> None:
        action = self._action_from_command_type(command.command_type); element_type = self._element_type(command); element_id = self._element_id(command)
        if element_type is None or element_id is None: return
        effective_action = {"create": "delete", "delete": "create"}.get(action, action) if operation == "undo" else action
        if effective_action == "create":
            self._event_bus.publish(ElementCreated(
                element_id=element_id,
                element_type=element_type,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                metadata=metadata,
            ))
        elif effective_action == "delete":
            self._event_bus.publish(ElementRemoved(
                element_id=element_id,
                element_type=element_type,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                metadata=metadata,
            ))
        elif effective_action in {"update", "open", "close", "reset", "blow", "trip", "put_in_service", "take_out_of_service"}:
            self._event_bus.publish(ElementUpdated(
                element_id=element_id,
                element_type=element_type,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
                changes=metadata,
                metadata=metadata,
            ))

    def _publish_network_changed(self, command: Command, metadata: dict[str, object]) -> None:
        if not self._is_network_change_command(command): return
        operation = str(metadata.get("operation", "execute"))
        if self._is_topology_command(command):
            self._event_bus.publish(TopologyChanged(
                operation=operation,
                metadata=metadata,
                correlation_id=command.correlation_id,
                causation_id=command.causation_id,
            ))
        self._event_bus.publish(NetworkChanged(
            operation=operation,
            metadata=metadata,
            correlation_id=command.correlation_id,
            causation_id=command.causation_id,
        ))

    @classmethod
    def _is_network_change_command(cls, command: Command) -> bool:
        if not command.command_type.startswith("model."): return False
        if cls._is_topology_command(command): return True
        action = cls._action_from_command_type(command.command_type)
        if action not in {"create", "delete"}: return False
        return cls._element_type(command) in cls._NETWORK_ELEMENT_CREATE_DELETE_TYPES

    @classmethod
    def _is_topology_command(cls, command: Command) -> bool: return RevisionService.is_topology_command(command)

    @staticmethod
    def _action_from_command_type(command_type: str) -> str:
        action = command_type.rsplit(".", 1)[-1]
        for prefix, value in (("create_", "create"), ("delete_", "delete"), ("update_", "update")):
            if action.startswith(prefix): return value
        return action

    @staticmethod
    def _element_type(command: Command) -> str | None:
        payload = command.payload; value = payload.get("element_type") or payload.get("equipment_type")
        if value is None and command.command_type.startswith("model."):
            action = command.command_type.split(".", 1)[1]
            for prefix in ("create_", "update_", "delete_", "open_", "close_", "trip_", "put_", "take_", "blow_", "reset_"):
                if action.startswith(prefix): return action[len(prefix):].removesuffix("_in_service").removesuffix("_out_of_service")
        return str(value) if value is not None else None

    @staticmethod
    def _element_id(command: Command) -> str | None:
        payload = command.payload; value = payload.get("element_id") or payload.get("equipment_id") or payload.get("id")
        if value is None:
            for key in (
                "bus_id", "grid_id", "generator_id", "synchronous_machine_id",
                "load_id", "motor_id", "shunt_id", "reactor_id", "solar_id",
                "battery_id", "capacitor_id", "breaker_id", "switch_id",
                "disconnector_id", "fuse_id", "line_id", "transformer_id",
                "cable_id", "ct_id", "pt_id", "cvt_id", "relay_id",
            ):
                if key in payload: value = payload[key]; break
        return str(value) if value is not None else None

    def _require_read_service(self) -> None:
        if self._read_service is None: raise RuntimeError("Application read service is not configured.")
    def _require_protection_read_service(self) -> None:
        if self._protection_read_service is None: raise RuntimeError("Application protection read service is not configured.")

    def evaluate_protection_study_snapshot(
        self,
        evaluation_time: float,
        *,
        evaluation_time_domain: str,
        evaluation_metadata: Mapping[str, Any] | None = None,
        evaluation_timestep: float | None = None,
        event_id: str | None = None,
        event_type: str | None = None,
        supervision: Mapping[str, Any] | None = None,
        network_state: TopologySnapshot | None = None,
    ) -> ProtectionExecutionResult:
        """Evaluate a measurement snapshot on a separate non-operating runtime.

        The temporary runtime shares the active project's read-only Network,
        Protection configuration and exact MeasurementChannel objects, but owns
        a separate ProtectionSystem decision cache. It never replaces the live
        Application runtime and never dispatches trip actions.
        """
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            if not lifecycle.has_project or lifecycle.state != "ACTIVE" or lifecycle.context is None:
                raise RuntimeError("Protection Study evaluation requires an active project.")
            trusted_clock_domain = self.measurement_channel_service.clock_domain
            if not isinstance(trusted_clock_domain, str) or not trusted_clock_domain.strip():
                raise RuntimeError("Protection Study requires a configured trusted MeasurementChannel clock domain.")
            if not isinstance(evaluation_time_domain, str) or not evaluation_time_domain.strip() or evaluation_time_domain != evaluation_time_domain.strip():
                raise ValueError("evaluation_time_domain must be a canonical non-empty string.")
            if evaluation_time_domain != trusted_clock_domain:
                raise ValueError("Protection Study evaluation_time_domain does not match the trusted MeasurementChannel clock domain.")
            configuration_service = getattr(self, "protection_configuration_service", None)
            configuration = getattr(configuration_service, "configuration", None)
            active_runtime = getattr(self, "protection_runtime", None)
            if configuration is None or active_runtime is None:
                raise RuntimeError("Protection Study requires the active Protection configuration and composed runtime.")
            study_runtime = ProtectionRuntime(lifecycle.network, configuration, activation_generation=int(lifecycle.activation_generation))
            study_runtime.compose(self.measurement_channel_service.channels)
            return self._evaluate_protection_cycle_unlocked(
                evaluation_time,
                evaluation_time_domain=evaluation_time_domain,
                evaluation_metadata=evaluation_metadata,
                evaluation_timestep=evaluation_timestep,
                event_id=event_id,
                event_type=event_type,
                supervision=supervision,
                network_state=network_state,
                audit_cycle_id=None,
                audit_error_sink=None,
                dispatch_enabled=False,
                runtime_override=study_runtime,
            )

    def read_transient_study_result(
        self, study_id: UUID, *, max_display_samples: int = 2000,
    ) -> Any:
        """Return the Application-owned live transient presentation read model."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            return None
        if not isinstance(study_id, UUID):
            raise TypeError("Transient Study Case identity must be a UUID.")
        return self._study_read_service.transient_result(
            study_id,
            project_id=context.project_id,
            activation_generation=self.project_lifecycle.activation_generation,
            current_revision=self.revision,
            max_display_samples=max_display_samples,
        )

    def read_archived_transient_study_result(
        self, record_id: UUID, *, activation_generation: int | None = None,
        max_display_samples: int = 2000,
    ) -> Any:
        """Return an Application-owned historical transient presentation with archive provenance."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to read archived transient Study Results.")
        if not isinstance(record_id, UUID):
            raise TypeError("Archived transient Study Result identity must be a UUID.")
        return self._study_read_service.archived_transient_result(
            record_id,
            project_id=context.project_id,
            activation_generation=activation_generation,
            max_display_samples=max_display_samples,
        )

    def compare_study_execution_results(
        self, left_source: str, left_id: UUID,
        right_source: str, right_id: UUID,
    ) -> Any:
        """Compare two live/archive executions through the canonical StudyReadService."""
        context = self.project_lifecycle.context
        if context is None or not self.project_lifecycle.has_project or self.project_lifecycle.state != "ACTIVE":
            raise RuntimeError("An active project is required to compare Study Results.")
        def resolve(source: str, identity: UUID) -> Any:
            if not isinstance(source, str) or source not in {"live", "archive"}:
                raise ValueError("Study comparison source must be 'live' or 'archive'.")
            if not isinstance(identity, UUID):
                raise TypeError("Study execution identities must be UUID values.")
            if source == "live":
                result = self._study_read_service.result(
                    identity,
                    project_id=context.project_id,
                    activation_generation=self.project_lifecycle.activation_generation,
                    current_revision=self.revision,
                )
                if result is None:
                    raise KeyError(f"Live Study Result '{identity}' is unavailable in the active project generation.")
                return result
            return self._study_read_service.archived_result(
                identity, project_id=context.project_id,
            )

        left = resolve(left_source, left_id)
        right = resolve(right_source, right_id)
        return self._study_read_service.compare_study_results(
            left, right,
            project_id=context.project_id,
            activation_generation=self.project_lifecycle.activation_generation,
            current_revision=self.revision,
        )

    def evaluate_control_feedback(self, cycle_result: ControlCycleResult, control_id: str):
        """Evaluate one executed Control decision against its configured authenticated readback."""
        self._ensure_active()
        from core.application.control_feedback import ControlFeedbackEvaluator

        if not isinstance(cycle_result, ControlCycleResult):
            raise TypeError("cycle_result must be a ControlCycleResult.")
        if not isinstance(control_id, str) or not control_id.strip() or control_id != control_id.strip():
            raise ValueError("control_id must be a canonical non-empty string.")
        normalized_id = control_id
        with self._execution_lock:
            lifecycle = self.project_lifecycle
            context = lifecycle.context
            if context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Control feedback requires an active project.")
            if (
                cycle_result.project_id != context.project_id
                or cycle_result.activation_generation != lifecycle.activation_generation
            ):
                raise RuntimeError("Control cycle result belongs to a stale or different project activation.")
            if cycle_result.control_runtime_generation != self._control_runtime_generation:
                raise RuntimeError("Control cycle result belongs to a stale or reset Control runtime generation.")
            configuration = self.control_service.configuration
            if configuration.project_id != context.project_id:
                raise RuntimeError("Control configuration does not belong to the active project.")
            binding = next(
                (item for item in configuration.feedback_bindings if item.control_id == normalized_id),
                None,
            )
            if binding is None:
                raise KeyError(f"No feedback binding is configured for Control action {normalized_id!r}.")
            decision = next(
                (item for item in cycle_result.evaluation.decisions if item.control_id == normalized_id),
                None,
            )
            if decision is None or decision not in cycle_result.execution.executed_decisions:
                raise RuntimeError("Physical feedback can only be evaluated for an exactly executed Control decision.")
            if (
                cycle_result.feedback_not_before is None
                or cycle_result.feedback_timestamp_domain is None
            ):
                raise PermissionError(
                    "Control feedback acknowledgement is disabled because the cycle "
                    "has no trusted post-dispatch clock fence."
                )
            snapshot = self.measurement_channel_service.read_feedback_snapshot(
                binding.measurement_channel_id
            )
            return ControlFeedbackEvaluator.evaluate(
                decision,
                binding,
                snapshot,
                executed_decisions=cycle_result.execution.executed_decisions,
                project_id=context.project_id,
                activation_generation=lifecycle.activation_generation,
                not_before=cycle_result.feedback_not_before,
                timestamp_domain=cycle_result.feedback_timestamp_domain,
            )

    def reset_control_runtime(self) -> None:
        """Reset the active project's Control logic within the Application boundary.

        Cancellation is requested before waiting for the serialized execution
        boundary, so queued manual and periodic cycles cannot start against the
        reset runtime.
        """
        self._ensure_active()
        self._control_scheduler_cancel.set()
        self._control_manual_cancel.set()
        self._control_scheduler_pause_requested.clear()
        with self._execution_lock:
            # Reassert after acquiring the lock: a concurrently queued manual
            # submission may have cleared its Event while reset was waiting.
            self._control_scheduler_cancel.set()
            self._control_manual_cancel.set()
            self._control_scheduler_pause_requested.clear()
            lifecycle = self.project_lifecycle
            active_context = lifecycle.context
            if active_context is None or not lifecycle.has_project or lifecycle.state != "ACTIVE":
                raise RuntimeError("Control reset requires an active project.")
            if self._control_service is None:
                raise RuntimeError("Application Control service is not configured.")
            configuration = self.control_service.configuration
            if configuration.project_id != active_context.project_id:
                raise RuntimeError("Control configuration project_id does not match the active project.")
            engine = self.control_engine
            if engine.configuration is not configuration:
                raise RuntimeError("ControlEngine configuration is not the active Application Control configuration.")
            if engine.logic_engine is not self.control_service.program.engine:
                raise RuntimeError("ControlEngine LogicEngine is not the active LadderProgram.engine.")
            if engine.activation_generation != lifecycle.activation_generation:
                raise RuntimeError("ControlEngine activation generation is stale for the active project.")
            scope = self._project_scope_metadata()
            self._control_runtime_generation += 1
            engine.reset()
            self._control_scheduler_state = "stopped"
            self._control_scheduler_next_due = None
            self._control_scheduler_remaining = 0.0
            self._control_scheduler_error = None
            self._control_scheduler_scope = None
            self._control_clock_scope = (
                active_context.project_id,
                lifecycle.activation_generation,
                id(configuration),
            )
            self._control_simulation_time = 0.0
            self._event_bus.publish(ControlStateChanged(metadata={
                **scope,
                "state": "reset",
                "simulation_time": None,
            }))
