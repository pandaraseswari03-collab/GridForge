# ============================================================
# File: core/application/__init__.py
# GridForge V2 — Headless Application Layer
# Author: Subhendu Mishra
# ============================================================

"""Headless Application boundary between consumers and GridForge Core."""

from __future__ import annotations

from .application import Application

from .protection_audit_checkpoint import (
    ProtectionAuditCheckpointSigner,
    ProtectionAuditCheckpointRepository,
    ProtectionAuditCheckpointService,
)
from .ct_transient_commands import CTTransientModelApplicationService
from .power_flow_exchange import (
    PowerFlowExchangeCompositionError,
    build_initial_electrical_exchange_frame,
)
from .network_exchange import (
    TERMINAL_CURRENT_INJECTION_CHANNEL,
    NetworkExchangeResolutionError,
    TerminalCurrentInjection,
    TerminalCurrentInjectionBatch,
    ResolvedTerminalCurrentInjection,
    ResolvedNetworkExchange,
    NetworkExchangeResolver,
)
from .services.measurement_channel_service import (
    SolverMeasurementBinding,
    SolverMeasurementResultAttestation,
    AuthorizedSolverMeasurementResult,
    MeasurementSamplePublication,
    MeasurementFrameNotificationFailure,
)
from .simulation_session import (
    SimulationSessionError,
    SimulationSessionState,
    SimulationSessionSnapshot,
    SimulationSessionService,
)
from .solver_provider import (
    SOLVER_PROVIDER_CONTRACT_VERSION,
    ElectricalExchange,
    ElectricalExchangeFrame,
    MultiPluginSolverOrchestrator,
    SolverAdvanceResult,
    SolverBackend,
    SolverCheckpoint,
    SolverCompositionCheckpoint,
    SolverPlugin,
    SolverProviderDescriptor,
    SolverRequest,
    SolverResolution,
    SolverProviderError,
    SolverProviderRegistrationError,
    SolverProviderRegistry,
    SolverRollbackError,
    SolverSynchronizationError,
)
from .configuration_review import ConfigurationReviewRecord
from .drawing_register import DrawingRegister, DrawingRegisterEntry
from .bootstrap import create_application, recover_application
from .dynamic_control_cycle import DynamicControlCycleResult, DynamicControlCycleService
from .control_cycle import ControlCycleResult, ControlCycleService, ControlDiagnostic
from .report_document import (
    EngineeringReportDocument,
    ReportSection,
    build_control_cycle_report,
    build_protection_cycle_report,
    build_sld_document_report,
    build_study_result_report,
)
from .report_package import (
    EngineeringReportPackage,
    EngineeringReportPackageBuilder,
    build_engineering_report_package,
)
from .control_diagnostic_navigation import (
    ControlDiagnosticNavigationResolution,
    resolve_control_diagnostic_navigation,
)
from .control_dispatch import (
    ControlCommandDispatcher,
    ControlCommandTranslator,
    InvalidApplicationResultError,
)
from .control_execution import ControlExecutionResult, ControlExecutionService
from .control_signal_mapping import (
    ControlSignalBinding,
    ControlSignalDestination,
    ControlSignalMapping,
    ControlSignalQuality,
    ControlSignalResolution,
    ControlSignalResolutionError,
    ControlSignalSource,
)
from .protection_execution_audit import ProtectionExecutionAuditRecord, ProtectionExecutionAuditStore
from .protection_runtime_state import ProtectionRuntimeDispositionAuthorization, protection_runtime_snapshot_set_digest
from .protection_operator_authorization import ProtectionOperatorAuthorizationProvider
from .protection_operator_audit import (
    ProtectionOperatorAuthorizationAuditSink,
    ProtectionOperatorAuthorizationAuditStore,
)
from .protection_execution import (
    PostconditionStatus,
    ProtectionElementCycleOutcome,
    ProtectionElementCycleStatus,
    ProtectionActionOutcome,
    ProtectionExecutionResult,
    ProtectionExecutionService,
    ProtectionPostconditionVerification,
    ProtectionTargetUnavailableError,
    StaleProtectionExecutionError,
    StaleProtectionDecisionError,
)
from .protection_dependency import (
    ProtectionDependency,
    ProtectionElementDependencyDescriptor,
    ProtectionDependencyRegistry,
    build_protection_dependency_registry,
)
from .project_transition import ProjectTransitionDecision, ProjectTransitionRequired
from .recovery_artifacts import (
    RecoveryArtifactCatalogEntry,
    RecoveryArtifactMaintenanceResult,
    RecoveryArtifactStore,
)
from .recovery import (
    ApplicationRecoveryStatus,
    ApplicationRecoveryComposition,
    RecoveryArtifactInspection,
    inspect_recovery_artifact,
)
from .project_presentation import ProjectPresentationCollection
from .project_merge import (
    ProjectMergeChange, ProjectMergeChangeKind, ProjectMergeComparison,
    ProjectMergeConflict, ProjectMergeConflictKind, ProjectMergePreview,
    ProjectMergeResolutionChoice, ProjectMergeResolutionDecision, ProjectMergeResolvedCandidate,
)
from .project_merge_history import ProjectMergeHeadPreview, ProjectMergeRevisionGraph, ProjectMergeRevisionNode
from .project_merge_validation import ProjectMergeCandidateValidator, ValidatedProjectMergeCandidate
from .instrumentation_wiring_endpoint_resolver import resolve_signal_endpoint_bindings
from .instrumentation_wiring_schedules import build_instrumentation_wiring_schedules
from .read_models import (
    ConfigurationReviewReadModel,
    InstrumentationWiringReadModel,
    InstrumentationWiringSchedulesReadModel,
    ElementReadModel,
    MeasurementChannelReadModel,
    MeasurementChannelConfigurationReadModel,
    SignalEndpointResolutionReadModel,
    NetworkReadModel,
    PhaseDomainEndpointCatalog,
    ProtectionReadModel,
    ProtectionTCCCurveReadModel,
    RelayInputBindingReadModel,
    RelayReadModel,
    SimpleWireReadModel,
    StudyResultReadModel,
    TransientSignalReadModel,
    TransientAlgebraicQualityReadModel,
    TransientEventReadModel,
    TransientResultPresentationReadModel,
)
from .read_service import (
    ArchivedStudyResultReadModel,
    MeasurementChannelReadService,
    NetworkReadService,
    ProtectionReadService,
    ReadService,
    StudyReadService,
    StudyResultComparisonReadModel,
    StudyResultNumericDeltaReadModel,
)
from .revision import ProjectRevision
from .study import StudyCaseDefinition, StudyExecutionManifest, StudyRequest, StudyResult
from .study_solver_runtime import StudySolverComposition, StudySolverScope
from .transient_playback import (
    TransientPlaybackFrame,
    TransientPlaybackSignalSample,
    TransientPlaybackSession,
)
from .protection_study import (
    ProtectionFaultScenario,
    ProtectionCoordinationTimingEnvelopeConfiguration,
    ProtectionCoordinationPairConfiguration,
    ProtectionTransientCurrentTraceConfiguration,
    ProtectionFaultScenarioResult,
    ProtectionStudyConfiguration,
    ProtectionStudyResult,
)
from .revision_service import RevisionService
from .validation import ValidationIssue, ValidationResult, ValidationSeverity, ValidationSummary
from .services.validation_service import ValidationService
from .services.instrumentation_wiring_service import (
    InstrumentationWiringService,
    InstrumentationWiringServiceState,
    InstrumentationWiringCommandHandlers,
)
from .services.temperature_instrument_service import (
    TemperatureInstrumentService,
    TemperatureInstrumentServiceState,
    TemperatureInstrumentCommandHandlers,
)
from .services.voltage_instrument_measurement_association_service import (
    VoltageInstrumentMeasurementAssociationService,
)

__all__ = [
    "Application",
    "ProjectMergeChange", "ProjectMergeChangeKind", "ProjectMergeComparison",
    "ProjectMergeConflict", "ProjectMergeConflictKind", "ProjectMergePreview",
    "ProjectMergeResolutionChoice", "ProjectMergeResolutionDecision", "ProjectMergeResolvedCandidate",
    "ProjectMergeHeadPreview", "ProjectMergeRevisionGraph", "ProjectMergeRevisionNode",
    "ProjectMergeCandidateValidator", "ValidatedProjectMergeCandidate",
    "CTTransientModelApplicationService",
    "SimulationSessionError",
    "SimulationSessionState",
    "SimulationSessionSnapshot",
    "SimulationSessionService",
    "SolverMeasurementBinding",
    "SolverMeasurementResultAttestation",
    "AuthorizedSolverMeasurementResult",
    "MeasurementSamplePublication",
    "MeasurementFrameNotificationFailure",
    "PowerFlowExchangeCompositionError",
    "build_initial_electrical_exchange_frame",
    "TERMINAL_CURRENT_INJECTION_CHANNEL",
    "NetworkExchangeResolutionError",
    "TerminalCurrentInjection",
    "TerminalCurrentInjectionBatch",
    "ResolvedTerminalCurrentInjection",
    "ResolvedNetworkExchange",
    "NetworkExchangeResolver",
    "SOLVER_PROVIDER_CONTRACT_VERSION",
    "ElectricalExchange",
    "ElectricalExchangeFrame",
    "MultiPluginSolverOrchestrator",
    "SolverAdvanceResult",
    "SolverBackend",
    "SolverCheckpoint",
    "SolverCompositionCheckpoint",
    "SolverPlugin",
    "SolverProviderDescriptor",
    "SolverRequest",
    "SolverResolution",
    "SolverProviderError",
    "SolverProviderRegistrationError",
    "SolverProviderRegistry",
    "SolverRollbackError",
    "SolverSynchronizationError",
    "InstrumentationWiringReadModel",
    "InstrumentationWiringService",
    "InstrumentationWiringServiceState",
    "InstrumentationWiringCommandHandlers",
    "ConfigurationReviewRecord",
    "create_application",
    "recover_application",
    "ControlDiagnostic",
    "ControlDiagnosticNavigationResolution",
    "resolve_control_diagnostic_navigation",
    "ControlCycleResult",
    "EngineeringReportDocument",
    "ReportSection",
    "build_control_cycle_report",
    "build_protection_cycle_report",
    "build_sld_document_report",
    "build_study_result_report",
    "EngineeringReportPackage",
    "EngineeringReportPackageBuilder",
    "build_engineering_report_package",
    "ControlCycleService",
    "DynamicControlCycleResult",
    "DynamicControlCycleService",
    "ControlExecutionResult",
    "ControlExecutionService",
    "ControlCommandDispatcher",
    "ControlCommandTranslator",
    "InvalidApplicationResultError",
    "ControlSignalSource",
    "ControlSignalDestination",
    "ControlSignalBinding",
    "ControlSignalMapping",
    "ControlSignalQuality",
    "ControlSignalResolution",
    "ControlSignalResolutionError",
    "StaleProtectionExecutionError",
    "StaleProtectionDecisionError",
    "ProtectionTargetUnavailableError",
    "PostconditionStatus",
    "ProtectionElementCycleOutcome",
    "ProtectionElementCycleStatus",
    "ProtectionPostconditionVerification",
    "ProtectionActionOutcome",
    "ProtectionExecutionResult",
    "ProtectionExecutionService",
    "ProtectionExecutionAuditRecord",
    "ProtectionExecutionAuditStore",
    "ProtectionDependency",
    "ProtectionElementDependencyDescriptor",
    "ProtectionDependencyRegistry",
    "build_protection_dependency_registry",
    "ApplicationRecoveryStatus",
    "ApplicationRecoveryComposition",
    "RecoveryArtifactCatalogEntry",
    "RecoveryArtifactMaintenanceResult",
    "RecoveryArtifactStore",
    "RecoveryArtifactInspection",
    "inspect_recovery_artifact",
    "ProjectTransitionDecision",
    "ProjectTransitionRequired",
    "ProjectPresentationCollection",
    "MeasurementChannelReadModel",
    "MeasurementChannelConfigurationReadModel",
    "SignalEndpointResolutionReadModel",
    "resolve_signal_endpoint_bindings",
    "build_instrumentation_wiring_schedules",
    "InstrumentationWiringSchedulesReadModel",
    "ConfigurationReviewReadModel",
    "ElementReadModel",
    "NetworkReadModel",
    "PhaseDomainEndpointCatalog",
    "ProtectionReadModel",
    "RelayInputBindingReadModel",
    "RelayReadModel",
    "SimpleWireReadModel",
    "StudyResultReadModel",
    "TransientSignalReadModel",
    "TransientAlgebraicQualityReadModel",
    "TransientEventReadModel",
    "TransientResultPresentationReadModel",
    "ArchivedStudyResultReadModel",
    "StudyResultComparisonReadModel",
    "StudyResultNumericDeltaReadModel",
    "StudyReadService",
    "StudyCaseDefinition",
    "StudyExecutionManifest",
    "StudySolverComposition",
    "StudySolverScope",
    "StudyRequest",
    "StudyResult",
    "TransientPlaybackFrame",
    "TransientPlaybackSignalSample",
    "TransientPlaybackSession",
    "ProtectionFaultScenario",
    "ProtectionCoordinationTimingEnvelopeConfiguration",
    "ProtectionCoordinationPairConfiguration",
    "ProtectionTransientCurrentTraceConfiguration",
    "ProtectionFaultScenarioResult",
    "ProtectionStudyConfiguration",
    "ProtectionStudyResult",
    "MeasurementChannelReadService",
    "NetworkReadService",
    "ProtectionReadService",
    "ReadService",
    "ProjectRevision",
    "RevisionService",
    "ValidationIssue",
    "ValidationResult",
    "ValidationSeverity",
    "ValidationSummary",
    "ValidationService",
    "TemperatureInstrumentService",
    "TemperatureInstrumentServiceState",
    "TemperatureInstrumentCommandHandlers",
    "VoltageInstrumentMeasurementAssociationService",
]
