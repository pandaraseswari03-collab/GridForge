# ============================================================
# GridForge V2 — Application Composition Root
# ============================================================
# Author: Subhendu Mishra

"""Composition root for the headless GridForge Application layer."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Callable
from pathlib import Path
import math
from dataclasses import replace
from uuid import uuid4

from core.analysis.contingency import ContingencyAnalysis
from core.analysis.power_flow import PowerFlowAnalysis
from core.analysis.power_flow_configuration import PowerFlowStudyConfiguration
from core.analysis.power_flow_preparation import PreparedPowerFlow
from core.analysis.short_circuit import ShortCircuitAnalysis
from core.analysis.short_circuit_configuration import ShortCircuitStudyConfiguration
from core.analysis.dynamic_model_association import DynamicMachineModelRegistry
from core.analysis.transient_event_state import TransientEventState
from core.analysis.transient_events import (
    schedule_breaker_close,
    schedule_breaker_open,
    schedule_equipment_state,
    schedule_fault_apply,
    schedule_fault_clear,
)
from core.analysis.transient_fault import TransientFault
from core.analysis.transient_network import TransientNetworkSolver
from core.analysis.transient_runtime import TransientNetworkRuntime
from core.analysis.transient_stability import TransientStabilityAnalysis, TransientStabilityStudyConfiguration
from core.network import Network
from core.measurement.ct_saturation import CTTransientModelManager
from core.model.breaker import Breaker
from core.persistence import ProjectPersistenceService, StudyResultArchive
from core.persistence.project_package import normalize_package_path
from core.protection.project_configuration import ProtectionProjectConfiguration
from core.control.configuration import ControlConfiguration
from core.application.control_fbd_layout import ControlFBDLayout
from core.application.control_runtime_state import (
    ControlRuntimeStateSnapshot,
    capture_control_runtime_state,
)
from core.application.control_signal_mapping import ControlSignalMapping
from core.protection.runtime import ProtectionRuntime
from core.solver.dynamics import DAESolver, EventManager, Integrator, MultiMachineSystem, TransientStabilitySolver
from core.solver.power_flow.result import PowerFlowResult
from core.solver.short_circuit.fault_types import FaultType

from .application import Application
from .ct_transient_commands import CTTransientModelApplicationService, CTTransientModelCommandHandler
from .ct_commissioning import (
    CTCommissioningEvidenceManager,
    CTCommissioningEvidenceCommandHandler,
    CTCommissioningEvidenceApplicationService,
)
from .command import Command
from .commands.drawing_register_commands import (
    DrawingRegisterApplicationService, DrawingRegisterCommandHandlers,
)
from .errors import ApplicationError
from .protection_execution_audit import ProtectionExecutionAuditStore
from .control_dispatch import ControlTripBatchCommand
from .commands.selection_commands import DELETE_SELECTION_BATCH, MOVE_SELECTION_BATCH, ENGINEERING_UPDATE_BATCH
from .commands.equipment_deletion import create_equipment_delete_command
from .control_command_handlers import ControlCommandHandlers
from .command_handlers import build_model_command_handlers
from .services.electrical_connection_service import ElectricalConnectionCommandHandlers
from .services.simple_wire_service import SimpleWireConnectionCommandHandlers
from .services.committed_branch_replacement_service import CommittedSimpleWireBranchReplacementCommandHandlers
from .services.phase_domain_conductor_service import PhaseDomainConductorNetworkCommandHandlers
from .services.junction_service import JunctionCommandHandlers
from .services.electrical_insertion_service import ElectricalInsertionService, ElectricalInsertionCommandHandlers
from .command_manager import CommandManager
from .commands.instrumentation_wiring_commands import SET_CONTROL_SIGNAL_ENDPOINT_BINDING
from .results import ApplicationResult
from .context import ApplicationContext
from .project import ProjectContext
from .instrumentation import ProjectInstrumentationCollection
from .services.project_instrumentation_service import ProjectInstrumentationService
from .project_lifecycle import ProjectLifecycleService
from .protection_configuration_handlers import ProtectionConfigurationHandlers, MeasurementChannelCommandHandlers
from .read_service import NetworkReadService, ProtectionReadService
from .relay_command_handlers import RelayCommandHandlers
from .services.control_service import ControlApplicationService
from .services.model_service import ModelService
from .services.protection_configuration_service import ProtectionConfigurationService
from .services.measurement_channel_service import (
    MeasurementChannelService,
    MeasurementSampleAttestation,
    ProducerClockEpochTransitionAuthorization,
    SolverMeasurementBinding,
    SolverMeasurementResultAttestation,
)
from .services.acquisition_profile_registry import AcquisitionProfileRegistry
from .services.acquisition_adapter import AcquisitionHealthService, AcquisitionRuntimeService
from .services.analog_acquisition_service import AnalogAcquisitionService
from .services.sampled_signal_conditioning_service import SampledSignalConditioningService
from .services.waveform_producer_adapters import (
    HardwareWaveformProducerAdapter, SolverWaveformProducerAdapter,
)
from core.measurement.sampling_filter import SamplingFilterConfiguration
from .services.temperature_acquisition_service import TemperatureAcquisitionService
from .services.instrumentation_wiring_service import InstrumentationWiringService, InstrumentationWiringCommandHandlers
from .services.instrumentation_receiver_compatibility import validate_inventory_receiver_bindings
from .services.temperature_instrument_service import TemperatureInstrumentService, TemperatureInstrumentCommandHandlers
from .synchronism_check import (
    BypassAuthorization,
    ProjectScopedSynchronismAuditSink,
    SynchronismCheckProjectConfiguration,
    create_project_synchronism_guard,
    validate_synchronism_instrument_topology,
)
from .services.relay_model_service import RelayModelService
from .services.validation_service import ValidationService
from .study import StudyRequest, StudyCancellationToken
from .study_preparation import StudyPreparationService
from .draft import DraftNetwork, DraftNetworkCollection, DraftCommandHandlers, CommitNetworkHandler
from .creation_schema import creation_contracts_from_definitions
from .services.motor_dynamics_service import MotorDynamicsComposition
from .recovery import ApplicationRecoveryComposition



def _execute_engineering_update_batch(command: Any, command_manager: Any, transaction: Any) -> Any:
    """Execute canonical per-equipment updates in one shared transaction.

    Expected Application diagnostics must cross this boundary unchanged so
    equipment/parameter identity remains available to Inspector consumers.
    Unexpected child failures retain the existing fail-fast wrapping behavior.
    """
    children = tuple(command.payload.get("commands", ()))
    if len(children) < 2:
        raise ValueError("Engineering update batch requires at least two equipment updates.")
    identities: set[tuple[str, str]] = set()
    validated_children: list[tuple[Command, str]] = []
    for child in children:
        if (
            not isinstance(child, Command)
            or not child.command_type.startswith("model.update_")
            or not type(child).__name__.startswith("Update")
        ):
            raise ValueError("Engineering update batch accepts only supported canonical model update commands.")
        identity_fields = tuple(
            key for key in child.payload
            if key.endswith("_id") and key not in {"document_id"}
        )
        if len(identity_fields) != 1:
            raise ValueError("Engineering update batch child must identify exactly one equipment target.")
        identity = str(child.payload.get(identity_fields[0], "")).strip()
        key = (child.command_type, identity)
        if not identity or key in identities:
            raise ValueError("Engineering update batch contains an empty or duplicate equipment identity.")
        identities.add(key)
        validated_children.append((child, identity))

    # Every child was prepared before this handler. Execute them under the
    # same outer transaction so any rejected child rolls back earlier edits.
    for child, identity in validated_children:
        try:
            command_manager.execute_in_transaction(child, transaction)
        except ApplicationError:
            raise
        except Exception as exc:
            raise ValueError(
                f"Engineering batch update failed for equipment {identity}: {exc}"
            ) from exc
    return ApplicationResult.success_result(
        message=f"Atomically updated {len(children)} selected equipment items.",
        metadata={
            "child_command_ids": tuple(str(child.command_id) for child in children),
            "equipment_count": len(children),
            "atomic": True,
        },
    )



def _validate_control_feedback_channels(configuration: ControlConfiguration, definitions: Any) -> None:
    """Fail closed unless each feedback binding names its action target's configured source."""
    if not isinstance(configuration, ControlConfiguration):
        raise TypeError("configuration must be ControlConfiguration.")
    records = tuple(definitions or ())
    by_id = {
        str(item.get("channel_id", item.get("id", ""))).strip(): item
        for item in records
        if isinstance(item, Mapping)
        and str(item.get("channel_id", item.get("id", ""))).strip()
    }
    actions = {item.control_id: item for item in configuration.action_bindings}
    for binding in configuration.feedback_bindings:
        action = actions.get(binding.control_id)
        if action is None:
            raise ValueError(f"Control feedback binding {binding.control_id!r} has no action binding.")
        channel = by_id.get(binding.measurement_channel_id)
        if channel is None:
            raise ValueError(
                f"Control feedback binding {binding.control_id!r} references missing MeasurementChannel "
                f"{binding.measurement_channel_id!r}."
            )
        source_id = str(channel.get("source", "")).strip()
        if source_id != action.target_equipment_id:
            raise ValueError(
                f"Control feedback channel {binding.measurement_channel_id!r} is sourced from "
                f"{source_id!r}, not action target {action.target_equipment_id!r}."
            )
        producer_id = channel.get("producer_id")
        if not isinstance(producer_id, str) or not producer_id.strip():
            raise ValueError(
                f"Control feedback channel {binding.measurement_channel_id!r} has no configured producer identity."
            )
        timestamp_domain = channel.get("timestamp_domain")
        if not isinstance(timestamp_domain, str) or not timestamp_domain.strip():
            raise ValueError(
                f"Control feedback channel {binding.measurement_channel_id!r} has no configured timestamp domain."
            )
        stale_after = channel.get("stale_after")
        if (
            isinstance(stale_after, bool)
            or not isinstance(stale_after, (int, float))
            or not math.isfinite(stale_after)
            or stale_after < 0
        ):
            raise ValueError(
                f"Control feedback channel {binding.measurement_channel_id!r} requires a finite non-negative freshness ceiling."
            )


def create_application(
    network: Any,
    *,
    measurement_source_verifier: Callable[[MeasurementSampleAttestation, Any, float | complex], bool] | None = None,
    measurement_solver_result_verifier: Callable[[SolverMeasurementResultAttestation, SolverMeasurementBinding, float | complex], bool] | None = None,
    producer_epoch_transition_verifier: Callable[[ProducerClockEpochTransitionAuthorization, Any], bool] | None = None,
    protection_runtime_disposition_verifier: Callable[[Any], bool] | None = None,
    protection_operator_authorization_provider: Any | None = None,
    protection_operator_authorization_audit_sink: Any | None = None,
    protection_audit_checkpoint_signer: Any | None = None,
    protection_audit_checkpoint_repository: Any | None = None,
    measurement_clock: Callable[[], float] | None = None,
    measurement_clock_domain: str | None = None,
    max_measurement_source_clock_skew_seconds: float = 2.0,
    synchronism_bypass_provider: Callable[[Breaker], BypassAuthorization | None] | None = None,
    waveform_source_verifier: Callable[[Any, Any, str], bool] | None = None,
) -> Application:
    """Construct the fully configured headless GridForge Application facade."""
    if network is None:
        raise ValueError("network is required.")
    if synchronism_bypass_provider is not None and not callable(synchronism_bypass_provider):
        raise TypeError("synchronism_bypass_provider must be callable when supplied.")
    if waveform_source_verifier is not None and not callable(waveform_source_verifier):
        raise TypeError("waveform_source_verifier must be callable when supplied.")
    if protection_runtime_disposition_verifier is not None and not callable(protection_runtime_disposition_verifier):
        raise TypeError("protection_runtime_disposition_verifier must be callable when supplied.")
    if protection_operator_authorization_provider is not None and any(
        not callable(getattr(protection_operator_authorization_provider, name, None))
        for name in ("authorize_producer_epoch_transition", "authorize_runtime_snapshot_disposition")
    ):
        raise TypeError("protection_operator_authorization_provider must implement both trusted authorization methods.")
    if protection_operator_authorization_audit_sink is not None and not callable(
        getattr(protection_operator_authorization_audit_sink, "append_authorization_record", None)
    ):
        raise TypeError("protection_operator_authorization_audit_sink must implement append_authorization_record.")
    if (protection_audit_checkpoint_signer is None) != (protection_audit_checkpoint_repository is None):
        raise ValueError("Protection audit checkpoint signer and repository must be configured together.")

    initial_context = ProjectContext(project_id=str(uuid4()), name="Untitled Project", path=None)
    # The protection service may resolve the active Network for its own
    # Application-scoped configuration checks. Study execution never uses this
    # provider; studies capture an explicit detached ProjectSnapshot.
    lifecycle = None
    measurement_channel_service = MeasurementChannelService(
        source_verifier=measurement_source_verifier,
        solver_result_verifier=measurement_solver_result_verifier,
        producer_epoch_transition_verifier=producer_epoch_transition_verifier,
        protection_runtime_disposition_verifier=protection_runtime_disposition_verifier,
        clock=measurement_clock,
        clock_domain=measurement_clock_domain,
        max_source_clock_skew_seconds=max_measurement_source_clock_skew_seconds,
    )
    protection_configuration_service = ProtectionConfigurationService(
        ProtectionProjectConfiguration(initial_context.project_id),
        network_provider=lambda: lifecycle.network if lifecycle is not None else network,
        measurement_channel_provider=lambda: measurement_channel_service.channels,
    )

    def register_handlers(target: dict[str, Any], source: Any, family: str) -> None:
        """Merge one handler family into the single Application registry.

        Duplicate command ownership is a composition error, not a last-write-wins
        condition.  The composition root therefore rejects duplicate handlers
        before constructing the CommandManager.
        """
        for command_type, handler in dict(source).items():
            if command_type in target:
                raise RuntimeError(
                    f"Duplicate Application handler registration for {command_type!r} "
                    f"while composing {family}."
                )
            target[command_type] = handler

    control_service = ControlApplicationService(ControlConfiguration.empty(initial_context.project_id))
    instrumentation_wiring_service = InstrumentationWiringService()
    temperature_instrument_service = TemperatureInstrumentService(instrumentation_wiring_service)
    project_instrumentation_service = ProjectInstrumentationService()
    project_instrumentation_service.bind_channel_transition_validator(
        measurement_channel_service.validate_physical_instrumentation_transition
    )
    initial_instrumentation = ProjectInstrumentationCollection(initial_context.project_id)
    project_instrumentation_service.activate(
        initial_context, initial_instrumentation, network=network, generation=1
    )
    measurement_channel_service.activate(
        initial_context, network, (), generation=1, instrumentation=initial_instrumentation
    )
    measurement_wiring_inventory_provider = lambda: instrumentation_wiring_service.inventory
    measurement_channel_service.bind_instrumentation_wiring_provider(
        measurement_wiring_inventory_provider
    )

    def validate_instrumentation_inventory(candidate_inventory: Any) -> None:
        """Keep temperature and PT/CVT MeasurementChannels attached to physical wiring."""
        temperature_instrument_service.validate_wiring_inventory(candidate_inventory)
        measurement_channel_service.validate_instrumentation_wiring_inventory(candidate_inventory)

    instrumentation_wiring_service.bind_inventory_validator(
        validate_instrumentation_inventory
    )
    temperature_measurement_channels_provider = lambda: measurement_channel_service.channels
    temperature_instrument_service.bind_measurement_channels_provider(
        temperature_measurement_channels_provider
    )
    application: Application | None = None
    synchronism_guard: Any = None

    def validate_instrumentation_receivers(candidate_inventory: Any) -> tuple[Any, ...]:
        """Validate candidate wiring against the active project's receiver authorities."""
        project_id = instrumentation_wiring_service.project_id or "closed-project"
        mapping = (
            getattr(application, "_control_signal_mapping", None)
            if application is not None else None
        ) or ControlSignalMapping()
        configuration = protection_configuration_service.configuration
        if configuration is None:
            configuration = ProtectionProjectConfiguration(project_id)
        outcomes = validate_inventory_receiver_bindings(
            candidate_inventory,
            control_mapping=mapping,
            protection_configuration=configuration,
            channels=measurement_channel_service.channels,
        )
        failures = tuple(item for item in outcomes if not item.compatible)
        if failures:
            details = "; ".join(
                f"{item.receiver_kind} {item.receiver_id}/{item.input_id}: "
                + ", ".join(item.diagnostics)
                for item in failures
            )
            raise ValueError(
                "Instrumentation receiver reconciliation failed; candidate inventory was rejected: "
                + details
            )
        return outcomes

    instrumentation_wiring_service.bind_receiver_validator(
        validate_instrumentation_receivers
    )

    def authorize_breaker_close(breaker: Breaker, operation: str) -> bool:
        nonlocal synchronism_guard
        active_lifecycle = getattr(application, "project_lifecycle", None)
        active_context = getattr(active_lifecycle, "context", None)
        active_network = getattr(active_lifecycle, "network", None)
        active_generation = getattr(active_lifecycle, "activation_generation", 0)
        active_path = getattr(active_context, "path", None)
        guard = None
        if (
            active_context is not None
            and active_network is not None
            and measurement_channel_service.network is active_network
            and measurement_channel_service.project_id == active_context.project_id
            and measurement_channel_service.activation_generation == active_generation
            and measurement_clock is not None
            and isinstance(measurement_clock_domain, str)
            and measurement_clock_domain.strip()
            and active_path is not None
        ):
            audit_sink = ProjectScopedSynchronismAuditSink(
                project_id=active_context.project_id,
                activation_generation=active_generation,
                project_path=active_path,
                clock=measurement_clock,
                clock_domain=measurement_clock_domain,
            )
            guard = create_project_synchronism_guard(
                project_id=active_context.project_id,
                activation_generation=active_generation,
                project_configuration_provider=lambda: (
                    protection_configuration_service.configuration.synchronism_check_configuration
                ),
                measurement_channel_service=measurement_channel_service,
                audit_sink=audit_sink,
                clock=measurement_clock,
                clock_domain=measurement_clock_domain,
                bypass_provider=synchronism_bypass_provider,
                topology_validator=lambda target_breaker, policy, channels: (
                    validate_synchronism_instrument_topology(
                        network=active_network,
                        breaker=target_breaker,
                        configuration=policy,
                        channels=channels,
                    )
                ),
            )
        synchronism_guard = guard
        if guard is None:
            raise PermissionError("Breaker energization denied: no active audited ANSI 25 guard.")
        decision = guard.authorize_close(breaker)
        if getattr(decision, "permitted", None) is not True:
            raise PermissionError("Breaker energization denied by ANSI 25.")
        return True

    def build_runtime(active_network: Any) -> tuple[CommandManager, NetworkReadService, ValidationService]:
        context = ApplicationContext(network=active_network)
        model_service = ModelService(
            network=active_network,
            breaker_close_authorizer=authorize_breaker_close,
        )
        handlers: dict[str, Any] = {}
        register_handlers(handlers, build_model_command_handlers(model_service), "model")
        register_handlers(handlers, ElectricalConnectionCommandHandlers().handlers(), "electrical connection")
        register_handlers(handlers, SimpleWireConnectionCommandHandlers().handlers(), "simple wire connectivity")
        register_handlers(handlers, CommittedSimpleWireBranchReplacementCommandHandlers(model_service).handlers(), "committed Simple Wire branch replacement")
        register_handlers(handlers, InstrumentationWiringCommandHandlers(instrumentation_wiring_service).handlers(), "instrumentation wiring")
        register_handlers(handlers, project_instrumentation_service.handlers(), "project instrumentation")
        register_handlers(handlers, TemperatureInstrumentCommandHandlers(temperature_instrument_service).handlers(), "temperature instruments")
        register_handlers(handlers, PhaseDomainConductorNetworkCommandHandlers().handlers(), "phase-domain conductor network")
        register_handlers(handlers, JunctionCommandHandlers().handlers(), "junction topology")
        register_handlers(
            handlers,
            RelayCommandHandlers(
                RelayModelService(
                    active_network,
                    protection_configuration_provider=lambda: protection_configuration_service.configuration,
                )
            ).handlers(),
            "protection relay",
        )
        register_handlers(
            handlers,
            ProtectionConfigurationHandlers(protection_configuration_service).handlers(),
            "protection configuration",
        )
        register_handlers(
            handlers,
            MeasurementChannelCommandHandlers(measurement_channel_service).handlers(),
            "measurement channel",
        )
        # Control editing commands are composed into the same authoritative
        # Application command registry as model and protection commands.
        register_handlers(handlers, ControlCommandHandlers(
            control_service,
            signal_mapping_getter=lambda: application.control_signal_mapping,
            signal_mapping_setter=lambda mapping: application.configure_control_signal_mapping(mapping),
            signal_mapping_validator=lambda mapping: application._validate_control_signal_mapping(
                mapping, control_service.configuration
            ),
            fbd_layout_getter=lambda: getattr(application, "_control_fbd_layout", ControlFBDLayout()),
            fbd_layout_setter=lambda layout: setattr(application, "_control_fbd_layout", layout),
        ).handlers(), "control")
        command_manager = CommandManager(context=context, handlers=handlers)

        def execute_control_signal_endpoint_binding(command: Any, _context: Any, transaction: Any) -> Any:
            """Commit Control's MeasurementChannel mapping and physical endpoint atomically."""
            children = tuple(command.payload.get("commands", ()))
            if len(children) != 2:
                raise ValueError("Control signal endpoint binding requires exactly two canonical child commands.")
            mapping_command, endpoint_command = children
            if mapping_command.command_type != "control.set_signal_mapping":
                raise ValueError("Atomic endpoint binding must update the Control mapping first.")
            if endpoint_command.command_type != "instrumentation_wiring.set_inventory":
                raise ValueError("Atomic endpoint binding must then update the instrumentation inventory.")
            for child in children:
                command_manager.execute_in_transaction(child, transaction)
            return ApplicationResult.success_result(
                message="Control MeasurementChannel mapping and physical signal endpoint committed atomically.",
                metadata={
                    "child_command_ids": tuple(str(child.command_id) for child in children),
                    "atomic": True,
                },
            )

        command_manager.register_handler(
            SET_CONTROL_SIGNAL_ENDPOINT_BINDING,
            execute_control_signal_endpoint_binding,
        )

        def execute_selection_delete_batch(command: Any, _context: Any, transaction: Any) -> Any:
            """Execute supported semantic deletes under one shared transaction/history record."""
            children = tuple(command.payload.get("commands", ()))
            document_id = str(command.payload.get("document_id", "")).strip()
            identity_fields = {
                "connectivity.remove_simple_wire": "connection_id",
                "draft.remove_equipment": "draft_id",
                "draft.remove_connection": "connection_id",
                "sld.remove_node": "node_id",
                "sld.remove_connection": "connection_id",
            }

            def identity_field_for(child: Command) -> str:
                if child.command_type.startswith("model.delete_"):
                    candidates = tuple(
                        key for key in child.payload
                        if isinstance(key, str) and key.endswith("_id")
                        and key not in {"command_id", "correlation_id", "causation_id", "project_id", "document_id"}
                    )
                    if len(candidates) != 1:
                        raise ValueError(
                            f"{child.command_type} must identify exactly one Core equipment object."
                        )
                    return candidates[0]
                try:
                    return identity_fields[child.command_type]
                except KeyError as exc:
                    raise ValueError(
                        "Selection delete batch contains an unsupported semantic delete command."
                    ) from exc
            if not children or not document_id:
                raise ValueError("Selection delete batch requires at least one command and one active SLD document.")
            active_presentation = getattr(application, "presentation", None)
            if active_presentation is None or getattr(active_presentation, "document_id", None) != document_id:
                raise ValueError("Selection delete batch does not target the active SLD document.")
            identities: set[tuple[str, str]] = set()
            draft_commands = {"draft.remove_equipment", "draft.remove_connection"}
            for child in children:
                if (
                    not isinstance(child, Command)
                    or (
                        child.command_type not in identity_fields
                        and not child.command_type.startswith("model.delete_")
                    )
                ):
                    raise ValueError("Selection delete batch contains an unsupported semantic delete command.")
                field = identity_field_for(child)
                identity = str(child.payload.get(field, "")).strip()
                if not identity or (child.command_type, identity) in identities:
                    raise ValueError("Selection delete batch contains an empty or duplicate object identity.")
                identities.add((child.command_type, identity))
                if child.command_type in draft_commands and str(child.payload.get("document_id", "")).strip() != document_id:
                    raise ValueError("Draft delete command does not belong to the active SLD document.")

            # Preflight every selected identity against the authoritative
            # Application read boundaries before the first child can mutate.
            # The child handlers retain their domain/dependency checks inside
            # the shared transaction; this pass rejects stale and forged IDs
            # for the complete selection before execution begins.
            network_snapshot = application.read_network()
            elements_by_id = {
                str(item.object_id): item for item in network_snapshot.elements
            }
            wires_by_id = {
                str(item.connection_id): item for item in network_snapshot.simple_wires
            }
            draft_snapshot = application.read_draft_network(document_id)
            draft_snapshot = draft_snapshot if isinstance(draft_snapshot, Mapping) else {}
            draft_equipment_by_id = {
                str(item.get("draft_id", "")): item
                for item in draft_snapshot.get("equipment", ())
                if isinstance(item, Mapping)
            }
            draft_connections_by_id = {
                str(item.get("connection_id", "")): item
                for item in draft_snapshot.get("connections", ())
                if isinstance(item, Mapping)
            }
            selected_sld_connection_ids = {
                str(child.payload.get("connection_id", "")).strip()
                for child in children
                if child.command_type == "sld.remove_connection"
            }
            sld_document = application.sld_service.document
            for child in children:
                field = identity_field_for(child)
                identity = str(child.payload.get(field, "")).strip()
                if child.command_type.startswith("model.delete_"):
                    element = elements_by_id.get(identity)
                    if element is None:
                        raise ValueError(
                            f"Selection delete preflight could not resolve {child.command_type} identity {identity!r}."
                        )
                    try:
                        canonical_delete = create_equipment_delete_command(
                            element.element_type,
                            identity,
                        )
                    except (TypeError, ValueError) as exc:
                        raise ValueError(
                            f"Selection delete preflight does not support Core equipment type "
                            f"{getattr(element, 'element_type', None)!r}."
                        ) from exc
                    if canonical_delete.command_type != child.command_type:
                        raise ValueError(
                            f"Selection delete command {child.command_type!r} does not match "
                            f"Core equipment type {element.element_type!r} for {identity!r}."
                        )
                elif child.command_type == "connectivity.remove_simple_wire":
                    if identity not in wires_by_id:
                        raise ValueError(
                            f"Selection delete preflight could not resolve Simple Wire {identity!r}."
                        )
                elif child.command_type == "draft.remove_equipment":
                    if identity not in draft_equipment_by_id:
                        raise ValueError(
                            f"Selection delete preflight could not resolve DraftNetwork equipment {identity!r}."
                        )
                elif child.command_type == "draft.remove_connection":
                    if identity not in draft_connections_by_id:
                        raise ValueError(
                            f"Selection delete preflight could not resolve DraftNetwork connection {identity!r}."
                        )
                elif child.command_type == "sld.remove_node":
                    node = sld_document.model.get_node_optional(identity)
                    if node is None or getattr(node, "equipment_id", None) is not None:
                        raise ValueError(
                            f"Selection delete preflight could not resolve an engineer-owned SLD-only node {identity!r}."
                        )
                    node_properties = getattr(node, "properties", {})
                    if (
                        node_properties.get("projection_source") is not None
                        or node_properties.get("presentation_owner") not in (None, "engineer")
                    ):
                        raise ValueError(f"SLD node {identity!r} is not engineer-owned.")
                    layer = next((item for item in sld_document.layers if item.layer_id == node.layer_id), None)
                    if layer is None or layer.locked:
                        raise ValueError(f"SLD node {identity!r} belongs to a missing or locked layer.")
                    for attached in sld_document.model.connections:
                        if attached.source_node_id != identity and attached.target_node_id != identity:
                            continue
                        attached_properties = attached.properties
                        if (
                            attached_properties.get("core_connection_id")
                            or attached_properties.get("projection_source") is not None
                            or attached_properties.get("connection_kind") == "SIMPLE_WIRE"
                            or attached_properties.get("orphaned_from_core_connection_id")
                            or attached_properties.get("presentation_owner") != "engineer"
                        ):
                            raise ValueError(
                                f"SLD node {identity!r} has a Core-backed, projection-owned, orphaned, or non-engineer connection {attached.connection_id!r}."
                            )
                        if attached.connection_id not in selected_sld_connection_ids:
                            raise ValueError(
                                f"Selection delete preflight is not dependency-closed: SLD-only node "
                                f"{identity!r} still has attached engineer connection "
                                f"{attached.connection_id!r}. Include every attached connection "
                                "explicitly in the same batch."
                            )
                        attached_layer = next(
                            (item for item in sld_document.layers if item.layer_id == attached.layer_id),
                            None,
                        )
                        if attached_layer is None or attached_layer.locked:
                            raise ValueError(
                                f"Attached SLD connection {attached.connection_id!r} belongs to a missing or locked layer."
                            )
                elif child.command_type == "sld.remove_connection":
                    connection = sld_document.model.get_connection_optional(identity)
                    if connection is None:
                        raise ValueError(
                            f"Selection delete preflight could not resolve engineer-owned SLD connection {identity!r}."
                        )
                    properties = connection.properties
                    if (
                        properties.get("core_connection_id")
                        or properties.get("projection_source") is not None
                        or properties.get("connection_kind") == "SIMPLE_WIRE"
                        or properties.get("orphaned_from_core_connection_id")
                        or properties.get("presentation_owner") != "engineer"
                    ):
                        raise ValueError(
                            f"SLD connection {identity!r} is Core-backed, projection-owned, orphaned, or not engineer-owned."
                        )
                    layer = next((item for item in sld_document.layers if item.layer_id == connection.layer_id), None)
                    if layer is None or layer.locked:
                        raise ValueError(f"SLD connection {identity!r} belongs to a missing or locked layer.")

            # Dependency closure is checked against the complete immutable snapshots
            # before the first child mutation. Core Simple Wires are explicit batch
            # children; DraftNetwork removal otherwise cascades attached draft Simple Wires.
            selected_core_equipment_ids = {
                str(child.payload.get(identity_field_for(child), "")).strip()
                for child in children
                if child.command_type.startswith("model.delete_")
            }
            selected_simple_wire_ids = {
                str(child.payload.get("connection_id", "")).strip()
                for child in children
                if child.command_type == "connectivity.remove_simple_wire"
            }

            def endpoint_equipment_id(endpoint: Any) -> str | None:
                if not isinstance(endpoint, Mapping):
                    return None
                endpoint_kind = str(endpoint.get("kind", "")).strip().lower()
                if endpoint_kind not in {"terminal", "bus"}:
                    return None
                reference = endpoint.get("endpoint", endpoint)
                if not isinstance(reference, Mapping):
                    return None
                identity = str(reference.get("object_id", "")).strip()
                return identity or None

            selected_bus_ids = {
                str(child.payload.get("bus_id", "")).strip()
                for child in children
                if child.command_type == "model.delete_bus"
            }
            for bus_id in selected_bus_ids:
                dependent_equipment_ids: set[str] = set()
                for element in network_snapshot.elements:
                    if str(element.object_id) == bus_id:
                        continue
                    attributes = element.attributes
                    terminal_connectivity = attributes.get("terminal_connectivity", ())
                    attached_by_terminal = any(
                        isinstance(item, (tuple, list))
                        and len(item) == 2
                        and item[1] is not None
                        and str(item[1]) == bus_id
                        for item in terminal_connectivity
                    )
                    attached_by_branch_endpoint = any(
                        attributes.get(field) is not None
                        and str(attributes.get(field)) == bus_id
                        for field in ("from_endpoint", "to_endpoint")
                    )
                    if attached_by_terminal or attached_by_branch_endpoint:
                        dependent_equipment_ids.add(str(element.object_id))
                omitted_equipment_ids = dependent_equipment_ids - selected_core_equipment_ids
                if omitted_equipment_ids:
                    raise ValueError(
                        "Selection delete preflight is not dependency-closed: Bus "
                        f"{bus_id!r} still has physically attached equipment "
                        f"{sorted(omitted_equipment_ids)!r}. Include supported dependent "
                        "equipment in the same batch; unsupported equipment remains fail-closed."
                    )

            for equipment_id in selected_core_equipment_ids:
                incident_wire_ids = {
                    str(wire.connection_id)
                    for wire in network_snapshot.simple_wires
                    if equipment_id in {
                        endpoint_equipment_id(wire.endpoint_a),
                        endpoint_equipment_id(wire.endpoint_b),
                    }
                }
                omitted_wire_ids = incident_wire_ids - selected_simple_wire_ids
                if omitted_wire_ids:
                    raise ValueError(
                        "Selection delete preflight is not dependency-closed: Core equipment "
                        f"{equipment_id!r} still has unselected Simple Wires "
                        f"{sorted(omitted_wire_ids)!r}. Include every incident Simple Wire "
                        "in the same batch or leave the equipment selected for a later operation."
                    )

            selected_draft_equipment_ids = {
                str(child.payload.get("draft_id", "")).strip()
                for child in children
                if child.command_type == "draft.remove_equipment"
            }
            selected_draft_connection_ids = {
                str(child.payload.get("connection_id", "")).strip()
                for child in children
                if child.command_type == "draft.remove_connection"
            }
            for draft_id in selected_draft_equipment_ids:
                dependent_connection_ids = {
                    str(connection.get("connection_id", "")).strip()
                    for connection in draft_snapshot.get("connections", ())
                    if isinstance(connection, Mapping)
                    and any(
                        isinstance(connection.get(endpoint_name), Mapping)
                        and connection[endpoint_name].get("scope") == "draft"
                        and str(connection[endpoint_name].get("object_id", "")).strip() == draft_id
                        for endpoint_name in ("source", "target")
                    )
                }
                omitted_connection_ids = dependent_connection_ids - selected_draft_connection_ids
                if omitted_connection_ids:
                    raise ValueError(
                        "Selection delete preflight is not dependency-closed: DraftNetwork "
                        f"equipment {draft_id!r} still has unselected connections "
                        f"{sorted(omitted_connection_ids)!r}. Include every attached draft "
                        "connection in the same batch."
                    )

            # Remove connections before their endpoint equipment. The shared
            # transaction journal restores all earlier children if any later
            # child fails, while the outer command creates one history record.
            def deletion_rank(child: Command) -> int:
                if child.command_type in {
                    "connectivity.remove_simple_wire",
                    "draft.remove_connection",
                    "sld.remove_connection",
                }:
                    return 0
                if child.command_type.startswith("model.delete_") or child.command_type == "draft.remove_equipment":
                    return 1
                if child.command_type == "sld.remove_node":
                    return 2
                raise ValueError(
                    f"Selection delete batch has no dependency order for {child.command_type!r}."
                )

            ordered = tuple(sorted(children, key=deletion_rank))
            for child in ordered:
                command_manager.execute_in_transaction(child, transaction)
            return ApplicationResult.success_result(
                message=f"Atomically deleted {len(ordered)} selected SLD objects.",
                metadata={
                    "document_id": document_id,
                    "child_command_ids": tuple(str(child.command_id) for child in ordered),
                    "atomic": True,
                },
            )

        def execute_selection_move_batch(command: Any, _context: Any, transaction: Any) -> Any:
            """Execute Core SLD and DraftNetwork placements in one undoable transaction."""
            children = tuple(command.payload.get("commands", ()))
            document_id = str(command.payload.get("document_id", "")).strip()
            if not children or not document_id:
                raise ValueError("Selection move batch requires child commands and an active SLD document.")
            active_presentation = getattr(application, "presentation", None)
            if active_presentation is None or getattr(active_presentation, "document_id", None) != document_id:
                raise ValueError("Selection move batch does not target the active SLD document.")
            document = application.sld_service.document
            draft_snapshot = application.read_draft_network(document_id)
            draft_snapshot = draft_snapshot if isinstance(draft_snapshot, Mapping) else {}
            draft_by_id = {
                str(item.get("draft_id", "")): item
                for item in draft_snapshot.get("equipment", ())
                if isinstance(item, Mapping)
            }
            seen: set[tuple[str, str]] = set()
            has_draft = False
            for child in children:
                if not isinstance(child, Command):
                    raise TypeError("Selection move batch contains a non-command child.")
                if child.command_type == "sld.set_node_positions":
                    positions = child.payload.get("positions", ())
                    if not isinstance(positions, (tuple, list)) or not positions:
                        raise ValueError("Core SLD move child requires at least one position.")
                    for position in positions:
                        if not isinstance(position, Mapping):
                            raise TypeError("Core SLD move position must be a mapping.")
                        identity = str(position.get("node_id", "")).strip()
                        node = document.model.get_node_optional(identity) if identity else None
                        if node is None:
                            raise ValueError(f"Selection move preflight could not resolve SLD node {identity!r}.")
                        key = (child.command_type, identity)
                        if key in seen:
                            raise ValueError(f"Selection move batch contains duplicate SLD node {identity!r}.")
                        seen.add(key)
                elif child.command_type == "draft.update_equipment":
                    has_draft = True
                    if str(child.payload.get("document_id", "")).strip() != document_id:
                        raise ValueError("Draft move child does not belong to the active SLD document.")
                    identity = str(child.payload.get("draft_id", "")).strip()
                    item = draft_by_id.get(identity)
                    changes = child.payload.get("changes", {})
                    placement = changes.get("placement") if isinstance(changes, Mapping) else None
                    if item is None:
                        raise ValueError(f"Selection move preflight could not resolve DraftNetwork equipment {identity!r}.")
                    if (
                        not isinstance(placement, (tuple, list))
                        or len(placement) != 2
                        or any(isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)) for value in placement)
                    ):
                        raise ValueError(f"Draft move for {identity!r} requires a finite two-dimensional placement.")
                    key = (child.command_type, identity)
                    if key in seen:
                        raise ValueError(f"Selection move batch contains duplicate DraftNetwork equipment {identity!r}.")
                    seen.add(key)
                else:
                    raise ValueError(f"Selection move batch does not support child command {child.command_type!r}.")
            if not has_draft:
                raise ValueError("Selection move batch is reserved for moves containing DraftNetwork equipment.")
            # All selected owners are resolved before the first mutation. Child
            # handlers register their inverse operations in this same transaction.
            for child in children:
                command_manager.execute_in_transaction(child, transaction)
            return ApplicationResult.success_result(
                message=f"Atomically moved {len(seen)} selected SLD objects.",
                metadata={"document_id": document_id, "atomic": True},
            )

        command_manager.register_handler(
            MOVE_SELECTION_BATCH,
            execute_selection_move_batch,
        )

        command_manager.register_handler(
            DELETE_SELECTION_BATCH,
            execute_selection_delete_batch,
        )

        def execute_engineering_update_batch(command: Any, _context: Any, transaction: Any) -> Any:
            return _execute_engineering_update_batch(command, command_manager, transaction)

        command_manager.register_handler(
            ENGINEERING_UPDATE_BATCH,
            execute_engineering_update_batch,
        )

        def execute_control_trip_batch(command: Any, _context: Any, transaction: Any) -> Any:
            """Execute all breaker trips in one shared transaction and history record."""
            children = tuple(command.payload.get("commands", ()))
            expected_ids = tuple(command.payload.get("breaker_ids", ()))
            if len(children) < 2 or len(children) != len(expected_ids):
                raise ValueError("Coordinated breaker-trip batch payload is incomplete.")
            actual_ids = tuple(
                str(child.payload.get("breaker_id", "")).strip()
                for child in children
            )
            if actual_ids != expected_ids or len(set(actual_ids)) != len(actual_ids):
                raise ValueError("Coordinated breaker-trip batch identity validation failed.")
            for child in children:
                if child.command_type != "model.trip_breaker":
                    raise ValueError("Only canonical breaker trip commands are permitted in this batch.")
                command_manager.execute_in_transaction(child, transaction)
            return ApplicationResult.success_result(
                message=f"Atomically executed {len(children)} coordinated breaker trips.",
                metadata={
                    "breaker_ids": expected_ids,
                    "child_command_ids": tuple(str(child.command_id) for child in children),
                    "atomic": True,
                },
            )

        command_manager.register_handler(
            ControlTripBatchCommand.COMMAND_TYPE,
            execute_control_trip_batch,
        )
        insertion_service = ElectricalInsertionService(
            command_executor=command_manager.execute_in_transaction,
        )
        insertion_handlers = ElectricalInsertionCommandHandlers(insertion_service)
        for command_type, handler in insertion_handlers.handlers().items():
            command_manager.register_handler(command_type, handler)
        def draft_provider(document_id=None):
            if application is None:
                return None
            return application._draft_network_for_command(document_id)
        for command_type, handler in DraftCommandHandlers(draft_provider).handlers().items():
            command_manager.register_handler(command_type, handler)
        command_manager.register_handler(
            "network.commit_draft",
            CommitNetworkHandler(
                draft_provider,
                command_executor=command_manager.execute_in_transaction,
                creation_contract_provider=(
                    lambda: application.creation_contract_registry
                    if application is not None else None
                ),
            ),
        )
        return command_manager, NetworkReadService(active_network), ValidationService(active_network)

    command_manager, read_service, validation_service = build_runtime(network)
    protection_execution_audit_store = ProtectionExecutionAuditStore(
        Path.home() / ".gridforge" / "audit" / "protection-execution.sqlite3"
    )
    application = Application(
        command_manager=command_manager,
        read_service=read_service,
        validation_service=validation_service,
        measurement_channel_service=measurement_channel_service,
        control_service=control_service,
        protection_execution_audit_store=protection_execution_audit_store,
        instrumentation_wiring_service=instrumentation_wiring_service,
        temperature_instrument_service=temperature_instrument_service,
        project_instrumentation_service=project_instrumentation_service,
    )
    application._control_fbd_layout = ControlFBDLayout.from_legacy_control_data(
        control_service.configuration.to_dict()
    )
    # Retain exact composition-owned callbacks so shutdown can unbind them
    # without disturbing replacement owners on shared service instances.
    application._measurement_wiring_inventory_provider = measurement_wiring_inventory_provider
    application._temperature_measurement_channels_provider = temperature_measurement_channels_provider
    application._instrumentation_inventory_validator = validate_instrumentation_inventory
    application._instrumentation_receiver_validator = validate_instrumentation_receivers
    # CT model mutations use the canonical Application command journal. The
    # factory is re-applied whenever ProjectLifecycleService replaces the
    # project-bound CommandManager; it never captures a previous manager.
    application.register_extension_handler_factory(
        "ct_transient_models",
        lambda _candidate_manager: CTTransientModelCommandHandler(
            ct_transient_model_manager,
            lambda: active_ct_transient_scope,
        ).handlers(),
    )
    application.ct_transient_model_service = CTTransientModelApplicationService(
        ct_transient_model_manager,
        execute=application.execute,
        scope_provider=lambda: active_ct_transient_scope,
    )
    measurement_channel_service.bind_execution_lock(application._execution_lock)
    application._measurement_solver_instance_authorizer = (
        application.multi_plugin_solver_orchestrator.authorizes_instance
    )
    measurement_channel_service.bind_solver_instance_authorizer(
        application._measurement_solver_instance_authorizer
    )
    application.acquisition_health_service = (
        AcquisitionHealthService(measurement_channel_service, clock=measurement_clock)
        if measurement_clock is not None else None
    )

    def measurement_channel_is_referenced(channel_id: str) -> bool:
        if protection_configuration_service.references_measurement_channel(channel_id):
            return True
        active_context = application.project_lifecycle.context
        mappings = [application.control_signal_mapping]
        if (
            active_context is not None
            and application._dynamic_control_signal_mapping_project_id == active_context.project_id
        ):
            mappings.append(application._dynamic_control_signal_mapping)
        return any(
            mapping is not None
            and any(
                binding.source.domain == "measurement"
                and binding.source.object_id == channel_id
                for binding in mapping.bindings
            )
            for mapping in mappings
        )

    application._measurement_channel_usage_validator = measurement_channel_is_referenced
    measurement_channel_service.bind_channel_usage_validator(
        application._measurement_channel_usage_validator
    )
    # Study outputs are durable execution artifacts, stored outside the
    # canonical project package so ordinary project saves cannot discard them.
    study_result_archive = StudyResultArchive(Path.home() / ".gridforge" / "study-results")
    application.configure_study_result_archive(study_result_archive)

    # Configure trusted creation contracts at the canonical Application
    # composition boundary. The registry validates all definitions against
    # actual command constructor signatures before any draft can be committed.
    application.configure_creation_contracts(creation_contracts_from_definitions())
    # Optional UI plugin consumes this adapter through PluginContext.services.
    # No motor handlers are registered until that plugin is explicitly loaded.
    application.motor_dynamics_composition = MotorDynamicsComposition(application)

    application.protection_configuration_service = protection_configuration_service
    application.protection_operator_authorization_provider = protection_operator_authorization_provider
    application.protection_operator_authorization_audit_sink = protection_operator_authorization_audit_sink
    if protection_audit_checkpoint_signer is not None:
        from core.application.protection_audit_checkpoint import ProtectionAuditCheckpointService
        application.protection_audit_checkpoint_service = ProtectionAuditCheckpointService(
            protection_audit_checkpoint_signer, protection_audit_checkpoint_repository
        )
    else:
        application.protection_audit_checkpoint_service = None
    initial_protection_runtime = ProtectionRuntime(
        network, protection_configuration_service.configuration, activation_generation=1
    )
    initial_protection_runtime.compose(measurement_channel_service.channels)
    application.protection_runtime = initial_protection_runtime
    application.protection_presentation = None
    def protection_decisions_for_relay(relay_id: str):
        runtime = application.protection_runtime
        if runtime is None:
            return ()
        return runtime.system.decisions_for_relay(str(relay_id))

    application._protection_read_service = ProtectionReadService(
        network,
        decision_provider=protection_decisions_for_relay,
    )

    def activate_network(active_network: Any):
        """Replace project-bound Application runtime and return its rollback."""
        previous_command_manager = application._command_manager
        previous_read_service = application._read_service
        previous_validation_service = application._validation_service
        previous_protection_read_service = application._protection_read_service
        previous_control_execution = application._control_execution
        previous_control_cycle = application._control_cycle
        previous_handler_registry = previous_command_manager.handler_registry_snapshot()
        previous_pre_commit_hook = previous_command_manager.pre_commit_hook
        previous_history_scope_provider = previous_command_manager.history_scope_provider
        previous_recovery_snapshot_provider = previous_command_manager.recovery_snapshot_provider
        previous_recovery_directory = previous_command_manager.recovery_directory
        previous_extension_handler_command_types = dict(application._extension_handler_command_types)
        previous_extension_handler_handlers = {
            extension_id: dict(handlers)
            for extension_id, handlers in application._extension_handler_handlers.items()
        }
        previous_bootstrap_handler_bindings = dict(application._bootstrap_handler_bindings)
        previous_sld_handler_bindings = dict(application._sld_handler_bindings)

        def restore_previous_manager_ownership() -> list[tuple[str, BaseException]]:
            """Restore retired bindings only where no newer owner has replaced them."""
            errors: list[tuple[str, BaseException]] = []
            try:
                current_registry = previous_command_manager.handler_registry_snapshot()
                restored_registry = dict(current_registry)
                # The previous manager was made inert during handoff. Restore
                # its former handlers only into vacant command types; retain
                # any later registrations or replacements by another owner.
                for command_type, handler in previous_handler_registry.items():
                    if command_type not in restored_registry:
                        restored_registry[command_type] = handler
                previous_command_manager.restore_handler_registry(restored_registry)
            except BaseException as error:
                errors.append(("handler registry", error))
            try:
                if previous_command_manager.pre_commit_hook is None:
                    previous_command_manager.set_pre_commit_hook(previous_pre_commit_hook)
            except BaseException as error:
                errors.append(("pre-commit hook", error))
            try:
                if previous_command_manager.history_scope_provider is None:
                    previous_command_manager.set_history_scope_provider(previous_history_scope_provider)
            except BaseException as error:
                errors.append(("history-scope provider", error))
            try:
                if (
                    previous_command_manager.recovery_snapshot_provider is None
                    and previous_command_manager.recovery_directory is None
                ):
                    previous_command_manager.configure_recovery(
                        snapshot_provider=previous_recovery_snapshot_provider,
                        recovery_directory=previous_recovery_directory,
                    )
            except BaseException as error:
                errors.append(("recovery configuration", error))
            return errors

        def release_previous_manager_ownership() -> None:
            # A superseded manager may remain externally referenced. Make it
            # inert and remove callbacks that retain this Application or the
            # previous project runtime. The rollback closure restores the exact
            # original composition if a later lifecycle stage rejects activation.
            previous_command_manager.restore_handler_registry({})
            previous_command_manager.set_pre_commit_hook(None)
            previous_command_manager.set_history_scope_provider(None)
            previous_command_manager.configure_recovery(
                snapshot_provider=None,
                recovery_directory=None,
            )

        def restore_candidate_manager_ownership() -> list[tuple[str, BaseException]]:
            """Release only candidate bindings still owned by this Application."""
            if candidate_command_manager is None or candidate_original_registry is None:
                return []
            errors: list[tuple[str, BaseException]] = []
            try:
                current_registry = candidate_command_manager.handler_registry_snapshot()
                application_registry = candidate_application_registry or {}
                restored_registry = dict(current_registry)
                # _replace_runtime only adds SLD/extension handlers to the
                # candidate. Remove an addition only while its exact handler
                # identity is still installed; retain later third-party
                # replacements and unrelated registrations.
                for command_type, handler in application_registry.items():
                    if (
                        command_type not in candidate_original_registry
                        and current_registry.get(command_type) is handler
                    ):
                        restored_registry.pop(command_type, None)
                candidate_command_manager.restore_handler_registry(restored_registry)
            except BaseException as error:
                errors.append(("handler registry", error))
            try:
                if candidate_command_manager.pre_commit_hook == application._coordinate_pre_commit:
                    candidate_command_manager.set_pre_commit_hook(candidate_original_pre_commit_hook)
            except BaseException as error:
                errors.append(("pre-commit hook", error))
            try:
                if candidate_command_manager.history_scope_provider == application._command_history_scope:
                    candidate_command_manager.set_history_scope_provider(candidate_original_history_scope_provider)
            except BaseException as error:
                errors.append(("history-scope provider", error))
            try:
                if candidate_command_manager.recovery_snapshot_provider == application._recovery_snapshot:
                    candidate_command_manager.configure_recovery(
                        snapshot_provider=candidate_original_recovery_snapshot_provider,
                        recovery_directory=candidate_original_recovery_directory,
                    )
            except BaseException as error:
                errors.append(("recovery configuration", error))
            return errors

        candidate_command_manager = None
        candidate_original_registry = None
        candidate_application_registry = None
        candidate_original_pre_commit_hook = None
        candidate_original_history_scope_provider = None
        candidate_original_recovery_snapshot_provider = None
        candidate_original_recovery_directory = None
        try:
            next_command_manager, next_read_service, next_validation_service = build_runtime(active_network)
            candidate_command_manager = next_command_manager
            # Preserve the candidate's pre-existing composition. A rejected
            # activation must release only callbacks installed by this
            # Application and restore any unrelated candidate owner exactly.
            candidate_original_registry = next_command_manager.handler_registry_snapshot()
            candidate_original_pre_commit_hook = next_command_manager.pre_commit_hook
            candidate_original_history_scope_provider = next_command_manager.history_scope_provider
            candidate_original_recovery_snapshot_provider = next_command_manager.recovery_snapshot_provider
            candidate_original_recovery_directory = next_command_manager.recovery_directory
            application._replace_runtime(next_command_manager, next_read_service, next_validation_service)
            candidate_application_registry = next_command_manager.handler_registry_snapshot()
            application._protection_read_service = ProtectionReadService(
                active_network,
                decision_provider=protection_decisions_for_relay,
            )
            release_previous_manager_ownership()
        except BaseException as activation_error:
            # _replace_runtime restores its candidate snapshot for setup
            # failures. This second restoration also covers failures after a
            # successful replacement but before this activator returns its
            # rollback callback. Attempt every compensation even if one fails.
            rollback_errors = restore_candidate_manager_ownership()
            rollback_errors.extend(restore_previous_manager_ownership())
            finally:
                application._command_manager = previous_command_manager
                application._read_service = previous_read_service
                application._validation_service = previous_validation_service
                application._protection_read_service = previous_protection_read_service
                application._control_execution = previous_control_execution
                application._control_cycle = previous_control_cycle
                application._extension_handler_command_types = previous_extension_handler_command_types
                application._extension_handler_handlers = {
                    extension_id: dict(handlers)
                    for extension_id, handlers in previous_extension_handler_handlers.items()
                }
                application._bootstrap_handler_bindings = dict(previous_bootstrap_handler_bindings)
                application._sld_handler_bindings = dict(previous_sld_handler_bindings)
            if rollback_errors:
                details = "; ".join(f"{label}: {error!r}" for label, error in rollback_errors)
                raise RuntimeError(
                    f"Project runtime activation failed ({activation_error!r}) and "
                    f"ownership rollback was incomplete: {details}"
                ) from rollback_errors[0][1]
            raise

        def rollback() -> None:
            # The candidate manager is no longer authoritative after rollback.
            # Remove its Application-bound callbacks before restoring the prior
            # manager so an externally retained candidate cannot retain this
            # Application or its project runtime.
            rollback_errors = restore_candidate_manager_ownership()
            rollback_errors.extend(restore_previous_manager_ownership())
            finally:
                application._command_manager = previous_command_manager
                application._read_service = previous_read_service
                application._validation_service = previous_validation_service
                application._protection_read_service = previous_protection_read_service
                application._control_execution = previous_control_execution
                application._control_cycle = previous_control_cycle
                application._extension_handler_command_types = previous_extension_handler_command_types
                application._extension_handler_handlers = {
                    extension_id: dict(handlers)
                    for extension_id, handlers in previous_extension_handler_handlers.items()
                }
                application._bootstrap_handler_bindings = dict(previous_bootstrap_handler_bindings)
                application._sld_handler_bindings = dict(previous_sld_handler_bindings)
            if rollback_errors:
                details = "; ".join(f"{label}: {error!r}" for label, error in rollback_errors)
                raise RuntimeError(
                    f"Project runtime rollback could not restore all manager ownership: {details}"
                ) from rollback_errors[0][1]

        return rollback

    persistence = ProjectPersistenceService()
    dynamic_models = DynamicMachineModelRegistry()
    acquisition_profile_registry = AcquisitionProfileRegistry()
    analog_acquisition_service = AnalogAcquisitionService(measurement_channel_service)
    temperature_acquisition_service = TemperatureAcquisitionService(measurement_channel_service)
    sampled_signal_conditioning_service = SampledSignalConditioningService()
    sampled_signal_conditioning_service.activate_project(
        initial_context.project_id, activation_generation=1
    )
    active_acquisition_profiles: tuple[Mapping[str, Any], ...] = ()
    ct_transient_model_manager = CTTransientModelManager()
    ct_commissioning_evidence_manager = CTCommissioningEvidenceManager()
    active_ct_transient_scope: tuple[str, int] | None = (initial_context.project_id, 1)
    application.ct_commissioning_evidence_service = CTCommissioningEvidenceApplicationService(
        ct_commissioning_evidence_manager,
        execute=application.execute,
        scope_provider=lambda: active_ct_transient_scope,
    )
    application.register_extension_handler_factory(
        "ct_commissioning_evidence",
        lambda _candidate_manager: CTCommissioningEvidenceCommandHandler(
            ct_commissioning_evidence_manager, lambda: active_ct_transient_scope
        ).handlers(),
    )

    def activate_project_state(context: ProjectContext | None, loaded, network: Network, generation: int):
        """Install project-scoped protection/dynamic runtime state transactionally."""
        nonlocal synchronism_guard, active_acquisition_profiles, active_ct_transient_scope
        previous_acquisition_profiles = active_acquisition_profiles
        previous_ct_transient_models = ct_transient_model_manager.export_models()
        previous_ct_commissioning_evidence = ct_commissioning_evidence_manager.export_records()
        previous_ct_transient_scope = active_ct_transient_scope
        previous_acquisition_registry_state = acquisition_profile_registry.snapshot_state()
        previous_sampled_signal_state = sampled_signal_conditioning_service.snapshot_state()
        previous_configuration = protection_configuration_service.configuration
        previous_synchronism_guard = synchronism_guard
        previous_measurement_state = measurement_channel_service.snapshot_state()
        previous_project_instrumentation_state = project_instrumentation_service.snapshot_state()
        previous_wiring_state = instrumentation_wiring_service.snapshot_state()
        previous_temperature_state = temperature_instrument_service.snapshot_state()
        previous_protection_runtime = application.protection_runtime
        previous_protection_presentation = getattr(application, "protection_presentation", None)
        previous_pending_protection_runtime_state = getattr(application, "_pending_protection_runtime_state", ())
        previous_protection_runtime_restore_status = getattr(application, "protection_runtime_restore_status", "NO_SAVED_RUNTIME_STATE")
        # Capture the exact pre-transition authority. Reconstructing a synthetic
        # ProjectContext or consulting lifecycle.network during compensation can
        # bind old channel definitions to the candidate network.
        previous_lifecycle_context = application.project_lifecycle.context
        previous_lifecycle_network = application.project_lifecycle.network
        previous_dynamic_models = dynamic_models.snapshot()
        previous_control_configuration = control_service.configuration
        previous_control_fbd_layout = getattr(application, "_control_fbd_layout", ControlFBDLayout())
        previous_control_signal_mapping = application.control_signal_mapping
        previous_control_signal_mapping_project_id = application._control_signal_mapping_project_id
        # Mapping installation rebuilds ControlCycleService. Preserve the exact
        # prior cycle so later activation failure cannot restore stale mapping
        # fields while leaving the candidate cycle installed.
        previous_control_cycle = application._control_cycle
        previous_control_generation = application.control_engine.activation_generation
        previous_control_active = application.control_engine.configuration is not None
        previous_control_retained_values = application.control_engine.fbd_retained_values
        previous_draft_collection = application.draft_network_collection
        previous_draft = application.draft_network
        previous_study_cases = dict(application._study_cases)
        previous_engineering_report_catalog = application.snapshot_engineering_report_catalog()

        def restore_control_runtime() -> None:
            if not previous_control_active:
                application.control_engine.deactivate()
            else:
                application.control_engine.configure(
                    previous_control_configuration,
                    activation_generation=previous_control_generation,
                )
                application.control_engine.restore_fbd_retained_values(
                    previous_control_retained_values
                )
            control_service.activate(previous_control_configuration)
            application._restore_control_signal_mapping_snapshot(
                previous_control_signal_mapping,
                previous_control_signal_mapping_project_id,
            )
            application._control_cycle = previous_control_cycle

        def restore_project_state() -> None:
            nonlocal synchronism_guard, active_acquisition_profiles, active_ct_transient_scope
            active_acquisition_profiles = previous_acquisition_profiles
            ct_transient_model_manager.restore_models(
                expected_current=ct_transient_model_manager.export_models(),
                replacement=previous_ct_transient_models,
            )
            ct_commissioning_evidence_manager.restore_records(
                expected_current=ct_commissioning_evidence_manager.export_records(),
                replacement=previous_ct_commissioning_evidence,
            )
            active_ct_transient_scope = previous_ct_transient_scope
            acquisition_profile_registry.restore_state(previous_acquisition_registry_state)
            sampled_signal_conditioning_service.restore_state(previous_sampled_signal_state)
            synchronism_guard = previous_synchronism_guard
            project_instrumentation_service.restore_state(previous_project_instrumentation_state)
            measurement_channel_service.restore_state(previous_measurement_state)
            instrumentation_wiring_service.restore_state(previous_wiring_state)
            temperature_instrument_service.restore_state(previous_temperature_state)
            if previous_configuration is None:
                protection_configuration_service.deactivate()
            else:
                protection_configuration_service.activate(previous_configuration)
            application.protection_runtime = previous_protection_runtime
            application.protection_presentation = previous_protection_presentation
            application._pending_protection_runtime_state = previous_pending_protection_runtime_state
            application.protection_runtime_restore_status = previous_protection_runtime_restore_status
            application.set_draft_network_collection(previous_draft_collection)
            if previous_draft_collection is None:
                application.set_draft_network(previous_draft)
            application._study_cases = dict(previous_study_cases)
            application.restore_engineering_report_catalog(previous_engineering_report_catalog)
            dynamic_models.replace(previous_dynamic_models)
            restore_control_runtime()
            application._control_fbd_layout = previous_control_fbd_layout

        try:
            if context is None:
                application._control_fbd_layout = ControlFBDLayout()
            # CT transient model configurations are project-owned authored data.
            # Replace them atomically inside the same lifecycle compensation scope.
            candidate_ct_models = (
                tuple(loaded.ct_transient_models)
                if context is not None and loaded is not None else ()
            )
            ct_transient_model_manager.restore_models(
                expected_current=ct_transient_model_manager.export_models(),
                replacement=candidate_ct_models,
            )
            candidate_commissioning_evidence = (
                tuple(loaded.ct_commissioning_evidence)
                if context is not None and loaded is not None else ()
            )
            ct_commissioning_evidence_manager.restore_records(
                expected_current=ct_commissioning_evidence_manager.export_records(),
                replacement=candidate_commissioning_evidence,
            )
            active_ct_transient_scope = (
                (context.project_id, generation) if context is not None else None
            )
            # Rebuild the candidate project's measurement registry before
            # validating protection bindings or composing ProtectionRuntime.
            # The loaded definitions are configuration only; activation binds
            # them to this candidate Network and project generation.
            instrumentation_wiring_service.activate(
                context,
                loaded.instrumentation_wiring if context is not None and loaded is not None else None,
                network=network if context is not None else None,
                generation=generation,
            )
            temperature_instrument_service.activate(
                context,
                loaded.temperature_instruments if context is not None and loaded is not None else None,
                network=network if context is not None else None,
                generation=generation,
            )
            candidate_project_instrumentation = (
                loaded.instrumentation if context is not None and loaded is not None else
                ProjectInstrumentationCollection(context.project_id) if context is not None else None
            )
            if context is not None and candidate_project_instrumentation is None:
                candidate_project_instrumentation = ProjectInstrumentationCollection(context.project_id)
            project_instrumentation_service.activate(
                context,
                candidate_project_instrumentation,
                network=network if context is not None else None,
                generation=generation if context is not None else 0,
            )
            measurement_channel_service.activate(
                context,
                network,
                loaded.measurement_definitions if context is not None and loaded is not None else (),
                generation=generation,
                instrumentation=candidate_project_instrumentation,
            )
            temperature_instrument_service.validate_measurement_channels()
            if context is None:
                sampled_signal_conditioning_service.deactivate_project()
            else:
                sampled_signal_conditioning_service.activate_project(
                    context.project_id, activation_generation=generation
                )
                sampled_signal_conditioning_service.restore_project_configuration(
                    loaded.sampling_filter_profiles if loaded is not None else ()
                )
            if context is None:
                acquisition_profile_registry.deactivate()
            else:
                acquisition_profile_registry.activate(
                    project_id=context.project_id,
                    profiles=loaded.acquisition_profiles if loaded is not None else (),
                    network=network,
                    channels=measurement_channel_service.channels,
                )
            active_acquisition_profiles = (
                tuple(dict(item) for item in loaded.acquisition_profiles)
                if context is not None and loaded is not None else ()
            )
            if context is None:
                application.set_draft_network_collection(None)
                control_service.activate(ControlConfiguration.empty("closed-project"))
                application.control_engine.deactivate()
                application.configure_control_signal_mapping(None)
                protection_configuration_service.deactivate()
                application.protection_runtime = None
                application._pending_protection_runtime_state = ()
                application.protection_runtime_restore_status = "NO_SAVED_RUNTIME_STATE"
                application.protection_presentation = None
                dynamic_models.replace(())
                application.set_draft_network(DraftNetwork.empty(context.project_id if context is not None else "closed-project", generation))
                application._study_cases = {}
            else:
                configuration = (
                    loaded.protection_configuration
                    if loaded is not None and loaded.protection_configuration is not None
                    else ProtectionProjectConfiguration(context.project_id)
                )
                if configuration.project_id != context.project_id:
                    raise ValueError(
                        f"Protection configuration project_id {configuration.project_id!r} does not match "
                        f"active project {context.project_id!r}."
                    )
                protection_configuration_service.activate(configuration)
                candidate_channels = measurement_channel_service.channels
                for item in configuration.elements:
                    protection_configuration_service.validate_configuration(
                        item,
                        network=network,
                        channels=candidate_channels,
                    )
                for item in configuration.elements:
                    relay = network.get_by_id("relay", item.relay_id)
                    for input_name, channel_id in item.input_channel_ids.items():
                        relay.bind_input(input_name, measurement_channel_service.require(channel_id))
                control_configuration = (
                    loaded.control_configuration
                    if loaded is not None and loaded.control_configuration is not None
                    else ControlConfiguration.empty(context.project_id)
                )
                if control_configuration.project_id != context.project_id:
                    raise ValueError(
                        "Control configuration project_id does not match the active project."
                    )
                control_configuration.validate()
                _validate_control_feedback_channels(
                    control_configuration,
                    loaded.measurement_definitions if loaded is not None else (),
                )
                application.control_engine.configure(
                    control_configuration,
                    activation_generation=generation,
                )
                raw_control_runtime_state = (
                    getattr(loaded, "control_runtime_state", None)
                    if loaded is not None else None
                )
                if raw_control_runtime_state is not None:
                    control_runtime_snapshot = (
                        raw_control_runtime_state
                        if isinstance(raw_control_runtime_state, ControlRuntimeStateSnapshot)
                        else ControlRuntimeStateSnapshot.from_dict(raw_control_runtime_state)
                    )
                    control_runtime_snapshot.validate_for_configuration(
                        control_configuration, project_id=context.project_id
                    )
                    application.control_engine.restore_fbd_retained_values(
                        control_runtime_snapshot.retained_values
                    )
                control_service.activate(control_configuration)
                raw_fbd_layout = getattr(loaded, "control_fbd_layout", None) if loaded is not None else None
                candidate_fbd_layout = (
                    ControlFBDLayout.from_dict(raw_fbd_layout)
                    if raw_fbd_layout is not None
                    else ControlFBDLayout.from_legacy_control_data(control_configuration.to_dict())
                )
                candidate_fbd_layout.validate_for_control_data(control_configuration.to_dict())
                application._control_fbd_layout = candidate_fbd_layout
                application.configure_control_signal_mapping(
                    loaded.control_signal_mapping if loaded is not None else None,
                    project_id=context.project_id,
                )
                # Wiring is activated before receiver registries. Reconcile only
                # after candidate MeasurementChannels, Protection and Control
                # mappings are installed, still inside the lifecycle rollback scope.
                instrumentation_wiring_service.validate_receiver_bindings()
                if loaded is None:
                    dynamic_models.replace(())
                else:
                    dynamic_models.replace(
                        tuple(
                            replace(item, activation_generation=generation)
                            for item in loaded.dynamic_models
                        )
                    )
                # Draft authoring state is activated as one document-keyed
                # collection, never as a project-wide mutable graph.
                application.set_draft_network_collection(None)
                loaded_collection = getattr(loaded, "draft_network_collection", None) if loaded is not None else None
                if loaded_collection is not None:
                    application.set_draft_network_collection(
                        DraftNetworkCollection.from_dict(
                            loaded_collection.to_dict(),
                            project_id=context.project_id,
                            activation_generation=generation,
                        )
                    )
                else:
                    presentation_data = getattr(loaded, "presentation_collection", None) if loaded is not None else None
                    documents = presentation_data.get("documents", ()) if isinstance(presentation_data, Mapping) else ()
                    document_ids = tuple(
                        str(item.get("document_id", "")).strip()
                        for item in documents
                        if isinstance(item, Mapping) and item.get("document_id")
                    )
                    active_document_id = (
                        presentation_data.get("active_document_id")
                        if isinstance(presentation_data, Mapping) else None
                    )
                    loaded_draft = getattr(loaded, "draft_network", None) if loaded is not None else None
                    legacy_data = loaded_draft.to_dict() if loaded_draft is not None else None
                    collection = DraftNetworkCollection.from_dict(
                        legacy_data,
                        project_id=context.project_id,
                        activation_generation=generation,
                        document_ids=document_ids,
                        legacy_document_id=active_document_id or (f"{context.project_id}:sld" if not document_ids else None),
                    )
                    application.set_draft_network_collection(collection)
                candidate_protection_runtime = ProtectionRuntime(
                    network=network,
                    configuration=configuration,
                    activation_generation=generation,
                )
                candidate_protection_runtime.compose(measurement_channel_service.channels)
                application.protection_runtime = candidate_protection_runtime
                application._pending_protection_runtime_state = (
                    tuple(dict(item) for item in loaded.protection_runtime_state)
                    if loaded is not None else ()
                )
                application.protection_runtime_restore_status = (
                    "PENDING_AUTHENTICATED_ACQUISITION"
                    if application._pending_protection_runtime_state else "NO_SAVED_RUNTIME_STATE"
                )
                application.protection_presentation = getattr(loaded, "protection_presentation", None) if loaded is not None else None
                application._study_cases = {
                    case.study_id: replace(
                        case,
                        project_id=context.project_id,
                        activation_generation=generation,
                    )
                    for case in (getattr(loaded, "study_cases", ()) if loaded is not None else ())
                }
                application.restore_project_engineering_reports(
                    context.project_id,
                    tuple(getattr(loaded, "engineering_report_documents", ())) if loaded is not None else (),
                )

        except Exception as transition_error:
            try:
                restore_project_state()
            except Exception as compensation_error:
                raise ExceptionGroup(
                    "Project activation failed and rollback compensation also failed; "
                    "both failures are preserved.",
                    [transition_error, compensation_error],
                ) from None
            raise

        def rollback() -> None:
            # The lifecycle invokes this callback after a later activation
            # stage fails. Restore the complete snapshot, not just protection
            # and Control services; draft state is part of project identity.
            restore_project_state()

        return rollback

    def validate_project_candidate(context: ProjectContext, loaded, candidate_network, presentation) -> None:
        """Validate candidate identity/provenance without mutating active state."""
        if candidate_network is None:
            raise ValueError("Candidate Network is required.")
        if presentation is None:
            raise ValueError("Candidate presentation is required.")
        if loaded is not None:
            if loaded.context.project_id != context.project_id:
                raise ValueError("Loaded ProjectContext does not match the candidate project.")
            for association in loaded.dynamic_models:
                if association.project_id != context.project_id:
                    raise ValueError(
                        f"Dynamic model association {association.machine_id!r} belongs to "
                        f"project {association.project_id!r}, not {context.project_id!r}."
                    )
                if association.activation_generation < 1:
                    raise ValueError(
                        f"Dynamic model association {association.machine_id!r} has invalid persisted "
                        "activation provenance."
                    )
            configuration = loaded.protection_configuration
            if configuration is not None and configuration.project_id != context.project_id:
                raise ValueError("Protection configuration project_id does not match the candidate project.")
            if configuration is not None and configuration.synchronism_check_configuration is not None:
                synchronism_registry = SynchronismCheckProjectConfiguration.from_dict(
                    configuration.synchronism_check_configuration
                )
                for breaker_id, policy in synchronism_registry.breakers.items():
                    try:
                        candidate_network.get_by_id("breaker", breaker_id)
                    except (KeyError, ValueError) as exc:
                        raise ValueError(
                            f"ANSI 25 policy references unknown breaker {breaker_id!r}."
                        ) from exc
                    configured_channel_ids = {
                        item.get("channel_id", item.get("id"))
                        for item in loaded.measurement_definitions
                        if isinstance(item, Mapping)
                    }
                    missing_channels = sorted(set(policy.measurement_channel_ids.values()) - configured_channel_ids)
                    if missing_channels:
                        raise ValueError(
                            f"ANSI 25 policy for breaker {breaker_id!r} references missing measurement channels: {missing_channels!r}."
                        )
            control_configuration = loaded.control_configuration
            if control_configuration is not None:
                if control_configuration.project_id != context.project_id: raise ValueError("Control configuration project_id does not match the candidate project.")
                control_configuration.validate()
                _validate_control_feedback_channels(
                    control_configuration,
                    loaded.measurement_definitions,
                )
            mapping = loaded.control_signal_mapping
            if mapping is not None:
                if control_configuration is None:
                    control_configuration = ControlConfiguration.empty(context.project_id)
                component_by_id = {
                    record.component_id: record.component
                    for record in control_configuration.program.engine.records()
                }
                action_ids = {item.control_id for item in control_configuration.action_bindings}
                candidate_read_service = NetworkReadService(candidate_network)
                configured_measurements = {
                    str(item.get("channel_id", item.get("id", ""))).strip(): item
                    for item in loaded.measurement_definitions
                    if isinstance(item, Mapping)
                    and str(item.get("channel_id", item.get("id", ""))).strip()
                }
                for binding in mapping.bindings:
                    source = binding.source
                    if source.domain == "core":
                        source_model = candidate_read_service.element(
                            source.element_type,
                            source.object_id,
                        )
                        source_attributes = getattr(source_model, "attributes", {})
                        if source.signal not in source_attributes:
                            raise ValueError(
                                f"Control signal mapping references unavailable source signal "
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
                                    f"Control source {source.element_type}:{source.object_id}.{source.signal} "
                                    "does not satisfy its declared expected_type."
                                )
                    elif source.domain == "measurement":
                        measurement = configured_measurements.get(source.object_id)
                        if measurement is None:
                            raise ValueError(
                                f"Control signal mapping references missing MeasurementChannel "
                                f"{source.object_id!r}."
                            )
                        signal_type = str(
                            measurement.get("signal_type", measurement.get("type", ""))
                        ).strip()
                        if source.signal not in {"value", "engineering_value", signal_type.lower()}:
                            raise ValueError(
                                f"Control signal mapping source {source.object_id!r}.{source.signal} "
                                f"is incompatible with MeasurementChannel type {signal_type!r}."
                            )
                        if source.expected_type is not None:
                            accepted_source_types = (
                                source.expected_type
                                if isinstance(source.expected_type, tuple)
                                else (source.expected_type,)
                            )
                            source_value_type = bool if signal_type.upper() == "DIGITAL" else float
                            if source_value_type not in accepted_source_types:
                                raise TypeError(
                                    f"Control MeasurementChannel source {source.object_id!r} "
                                    "does not satisfy its declared expected_type."
                                )
                    else:
                        raise ValueError(
                            f"Unsupported Control signal source domain {source.domain!r}."
                        )
                    destination = binding.destination
                    component = component_by_id.get(destination.component_id)
                    if component is None:
                        raise ValueError(
                            f"Control signal mapping references missing component {destination.component_id!r}."
                        )
                    if destination.control_id not in action_ids:
                        raise ValueError(
                            f"Control signal mapping references missing action/control {destination.control_id!r}."
                        )
                    input_port = next(
                        (item for item in component.input_definition() if item.name == destination.input_name),
                        None,
                    )
                    if input_port is None:
                        raise ValueError(
                            f"Control signal mapping references missing input "
                            f"{destination.component_id}.{destination.input_name}."
                        )
                    expected = binding.source.expected_type
                    if expected is not None:
                        accepted = expected if isinstance(expected, tuple) else (expected,)
                        if input_port.value_type not in accepted:
                            raise TypeError(
                                f"Control signal mapping type constraint for {destination.component_id}."
                                f"{destination.input_name} is incompatible with {input_port.value_type.__name__}."
                            )

    def load_project(path):
        # Loading is side-effect free. Candidate dynamic/protection state is
        # installed only by the successful activation transaction.
        return persistence.load(path)

    def save_project(
        context,
        active_network,
        presentation,
        path,
        presentation_collection=None,
        protection_snapshot=None,
        control_snapshot=None,
        protection_runtime_snapshot=None,
        project_history=None,
        project_history_archive=None,
        history_parent_revision_ids=None,
        drawing_register=None,
    ):
        if not isinstance(control_snapshot, tuple) or len(control_snapshot) != 7:
            raise RuntimeError("Project save requires captured Control configuration, mapping, FBD layout and runtime-state snapshots.")
        snapshot_project_id, snapshot_generation, control_configuration, control_signal_mapping, mapping_owner, control_fbd_layout, control_runtime_state = control_snapshot
        if snapshot_project_id != context.project_id:
            raise RuntimeError("Captured Control snapshot belongs to a different project.")
        if control_configuration.project_id != context.project_id:
            raise RuntimeError("Control configuration project_id does not match the project being saved.")
        if lifecycle.activation_generation != snapshot_generation:
            raise RuntimeError("Control snapshot activation generation changed before persistence.")
        if active_ct_transient_scope != (context.project_id, snapshot_generation):
            raise RuntimeError("CT transient model snapshot does not match the active project activation.")
        if control_signal_mapping is not None and mapping_owner != context.project_id:
            raise RuntimeError("Captured Control signal mapping belongs to a different project and cannot be saved.")
        return persistence.save(
            context,
            active_network,
            presentation,
            path,
            dynamic_models=dynamic_models.all(),
            protection_configuration=protection_snapshot,
            measurement_definitions=measurement_channel_service.serialize_definitions(),
            control_configuration=control_configuration,
            control_signal_mapping=control_signal_mapping,
            control_fbd_layout=control_fbd_layout,
            control_runtime_state=control_runtime_state,
            draft_network_collection=application.draft_network_collection,
            presentation_collection=presentation_collection,
            study_cases=application.study_cases,
            instrumentation_wiring=instrumentation_wiring_service.inventory,
            temperature_instruments=temperature_instrument_service.inventory,
            instrumentation=project_instrumentation_service.collection,
            configuration_reviews=application.configuration_reviews,
            acquisition_profiles=acquisition_profile_registry.serialize_definitions(),
            sampling_filter_profiles=sampled_signal_conditioning_service.snapshot_project_configuration(),
            ct_transient_models=ct_transient_model_manager.export_models(),
            ct_commissioning_evidence=ct_commissioning_evidence_manager.export_records(),
            protection_runtime_state=protection_runtime_snapshot or (),
            project_history=project_history,
            project_history_archive=project_history_archive,
            history_parent_revision_ids=history_parent_revision_ids,
            drawing_register=drawing_register,
            engineering_report_documents=tuple(
                item for item in application.read_engineering_report_catalog(include_stale=True)
                if item.project_id == context.project_id
            ),
            protection_presentation=(
                application.protection_presentation.to_dict()
                if callable(getattr(getattr(application, "protection_presentation", None), "to_dict", None))
                else getattr(application, "protection_presentation", None)
            ),
        )

    def new_network() -> Network:
        return Network()

    def upsert_acquisition_profile(profile: Mapping[str, Any]):
        context = application.project_lifecycle.context
        if context is None or acquisition_profile_registry.project_id != context.project_id:
            raise RuntimeError("Acquisition profile authoring requires the active project's registry.")
        return acquisition_profile_registry.upsert_profile(
            profile, network=application.project_lifecycle.network,
            channels=measurement_channel_service.channels,
        )

    def remove_acquisition_profile(profile_id: str) -> None:
        context = application.project_lifecycle.context
        if context is None or acquisition_profile_registry.project_id != context.project_id:
            raise RuntimeError("Acquisition profile editing requires the active project's registry.")
        acquisition_profile_registry.remove_profile(
            profile_id, network=application.project_lifecycle.network,
            channels=measurement_channel_service.channels,
        )

    def upsert_sampling_filter_profile(binding: Mapping[str, Any]):
        context = application.project_lifecycle.context
        if context is None or sampled_signal_conditioning_service.project_id != context.project_id:
            raise RuntimeError("Sampling-filter profile authoring requires the active project's manager.")
        if not isinstance(binding, Mapping):
            raise TypeError("sampling-filter binding must be a mapping.")
        channel_id = binding.get("channel_id")
        if not isinstance(channel_id, str) or channel_id not in measurement_channel_service.channels:
            raise ValueError(f"Sampling-filter binding references unknown MeasurementChannel {channel_id!r}.")
        profile_data = binding.get("profile")
        if not isinstance(profile_data, Mapping):
            raise TypeError("sampling-filter profile data must be a mapping.")
        profile_id = profile_data.get("profile_id")
        if not isinstance(profile_id, str) or not profile_id.strip():
            raise ValueError("profile_id must be a non-empty string.")
        existing_channels = sampled_signal_conditioning_service.channels_for_profile(profile_id)
        if any(item != channel_id for item in existing_channels):
            raise ValueError(
                f"Profile {profile_id!r} is shared by another channel; use a distinct profile identity."
            )
        try:
            previous = sampled_signal_conditioning_service.binding_for_channel(channel_id)
            previous_profile = previous["profile"]
        except KeyError:
            previous = None
            previous_profile = None
        revision = 1
        if previous_profile is not None and previous_profile.profile_id == profile_id:
            candidate_values = dict(profile_data)
            candidate_values["revision"] = previous_profile.revision
            candidate = SamplingFilterConfiguration(**candidate_values)
            unchanged = (
                candidate == previous_profile
                and float(binding["window_cycles"]) == previous["window_cycles"]
                and float(binding["nominal_frequency_hz"]) == previous["nominal_frequency_hz"]
            )
            revision = previous_profile.revision if unchanged else previous_profile.revision + 1
        candidate = SamplingFilterConfiguration(
            profile_id=profile_id,
            sampling_frequency_hz=profile_data["sampling_frequency_hz"],
            cutoff_frequency_hz=profile_data["cutoff_frequency_hz"],
            tap_count=profile_data["tap_count"],
            decimation_factor=profile_data["decimation_factor"],
            revision=revision,
        )
        sampled_signal_conditioning_service.configure_channel(
            channel_id=channel_id,
            profile=candidate,
            window_cycles=binding["window_cycles"],
            nominal_frequency_hz=binding["nominal_frequency_hz"],
        )
        return sampled_signal_conditioning_service.binding_for_channel(channel_id)

    def remove_sampling_filter_profile(channel_id: str) -> None:
        context = application.project_lifecycle.context
        if context is None or sampled_signal_conditioning_service.project_id != context.project_id:
            raise RuntimeError("Sampling-filter profile editing requires the active project's manager.")
        sampled_signal_conditioning_service.remove_channel(channel_id)

    application.dynamic_models = dynamic_models
    # The mutable manager remains private to the composition root; consumers
    # author changes through ct_transient_model_service and its command history.
    application.upsert_acquisition_profile = upsert_acquisition_profile
    application.remove_acquisition_profile = remove_acquisition_profile
    application.acquisition_profile_registry = acquisition_profile_registry
    application.sampled_signal_conditioning_service = sampled_signal_conditioning_service
    application.solver_waveform_adapter = SolverWaveformProducerAdapter(
        sampled_signal_conditioning_service, measurement_channel_service.require,
    )
    application.hardware_waveform_adapter = HardwareWaveformProducerAdapter(
        sampled_signal_conditioning_service, measurement_channel_service.require,
        attestation_verifier=waveform_source_verifier,
    )
    application.upsert_sampling_filter_profile = upsert_sampling_filter_profile
    application.remove_sampling_filter_profile = remove_sampling_filter_profile
    application.analog_acquisition_service = analog_acquisition_service
    application.temperature_acquisition_service = temperature_acquisition_service
    application.acquisition_runtime_service = (
        AcquisitionRuntimeService(
            registry=acquisition_profile_registry,
            analog_service=analog_acquisition_service,
            temperature_service=temperature_acquisition_service,
            measurement_channel_service=measurement_channel_service,
            health_service=application.acquisition_health_service,
        )
        if application.acquisition_health_service is not None else None
    )
    application.instrumentation_wiring_service = instrumentation_wiring_service
    application.temperature_instrument_service = temperature_instrument_service

    lifecycle = ProjectLifecycleService(
        network=network,
        network_factory=new_network,
        context=initial_context,
        loader=load_project,
        saver=save_project,
        project_duplicator=persistence.duplicate_project,
        activate_network=activate_network,
        project_state_activator=activate_project_state,
        project_state_validator=validate_project_candidate,
    )
    def protection_snapshot_for_project(project_id: str, generation: int):
        configuration = protection_configuration_service.configuration
        if configuration is None:
            raise RuntimeError("Active project Protection configuration is unavailable.")
        if configuration.project_id != project_id:
            raise RuntimeError("Active Protection configuration belongs to a different project.")
        return configuration.create_snapshot(generation)

    def protection_runtime_snapshot_for_project(project_id: str, generation: int):
        from core.application.protection_runtime_state import (
            ProtectionRuntimeIdentity,
            capture_protection_runtime_state,
        )
        context = lifecycle.context
        runtime = application.protection_runtime
        configuration = protection_configuration_service.configuration
        if (
            context is None or context.project_id != project_id
            or lifecycle.activation_generation != generation
            or runtime is None or runtime.project_id != project_id
            or runtime.activation_generation != generation
            or runtime.network is not lifecycle.network
            or configuration is None or runtime.configuration is not configuration
            or not runtime.configuration_matches_composition
        ):
            raise RuntimeError("Protection runtime snapshot request does not match the active composed project.")
        configuration_revision = configuration.create_snapshot(generation).content_identity
        configured = {item.element_id: item for item in configuration.elements}
        snapshots = []
        for element in runtime.system.elements:
            function = element.protection_function
            code = str(getattr(function, "function_code", "")).strip().upper()
            if code not in {"24", "32"}:
                continue
            item = configured.get(str(element.id))
            if item is None or item.function_code != code or item.relay_id != str(element.relay_id):
                raise RuntimeError("ANSI 24/32 runtime element does not match its authoritative project configuration.")
            settings = getattr(function, "settings", {})
            generator_id = settings.get("generator_id") if isinstance(settings, Mapping) else None
            identity = ProtectionRuntimeIdentity(
                project_id=project_id,
                activation_generation=generation,
                configuration_revision=configuration_revision,
                relay_id=str(element.relay_id),
                element_id=str(element.id),
                function_code=code,
                generator_id=generator_id,
            )
            snapshot = capture_protection_runtime_state(element.protection_function, identity=identity)
            if snapshot is not None:
                snapshots.append(snapshot.to_dict())
        return tuple(snapshots)

    def restore_pending_protection_runtime_state():
        """Restore saved ANSI 24/32 timers only after matching live producer epochs are re-authenticated."""
        from core.application.protection_runtime_state import (
            ProtectionRuntimeIdentity,
            ProtectionRuntimeRestorePending,
            ProtectionRuntimeStateSnapshot,
            restore_protection_runtime_state,
            validate_protection_runtime_state_restore,
        )
        pending = tuple(getattr(application, "_pending_protection_runtime_state", ()))
        if not pending:
            application.protection_runtime_restore_status = "NO_PENDING_RUNTIME_STATE"
            return application.protection_runtime_restore_status
        context = lifecycle.context
        runtime = application.protection_runtime
        configuration = protection_configuration_service.configuration
        generation = lifecycle.activation_generation
        if (
            context is None or runtime is None or configuration is None
            or runtime.project_id != context.project_id
            or runtime.activation_generation != generation
            or runtime.network is not lifecycle.network
            or runtime.configuration is not configuration
            or not runtime.configuration_matches_composition
        ):
            raise RuntimeError("Protection runtime restore requires the active, composition-matched project runtime.")
        revision = configuration.create_snapshot(generation).content_identity
        configured = {item.element_id: item for item in configuration.elements}
        elements = {str(item.id): item for item in runtime.system.elements}
        plans = []
        for payload in pending:
            snapshot = ProtectionRuntimeStateSnapshot.from_dict(payload)
            source = snapshot.identity
            element = elements.get(source.element_id)
            item = configured.get(source.element_id)
            if element is None or item is None:
                raise ValueError(f"Saved Protection runtime element {source.element_id!r} is not present in the active configuration.")
            function = element.protection_function
            code = str(getattr(function, "function_code", "")).strip().upper()
            settings = getattr(function, "settings", {})
            generator_id = settings.get("generator_id") if isinstance(settings, Mapping) else None
            if (
                code not in {"24", "32"} or code != item.function_code
                or str(element.relay_id) != item.relay_id
                or generator_id != source.generator_id
            ):
                raise ValueError("Saved Protection runtime function, physical relay or generator identity no longer matches.")
            inputs = function.inputs
            input_names = ("voltage", "frequency") if code == "24" else tuple(inputs)
            if code == "32" and len(input_names) != 1:
                raise ValueError("ANSI 32 restore requires exactly one authenticated input channel.")
            try:
                selected_inputs = tuple(inputs[name] for name in input_names)
            except KeyError as exc:
                raise ValueError(f"Protection runtime input {exc.args[0]!r} is not composed.") from exc
            domains = tuple(channel.timestamp_domain for channel in selected_inputs)
            epochs = tuple(channel.producer_clock_epoch for channel in selected_inputs)
            if not domains or any(not isinstance(value, str) or not value.strip() for value in domains):
                raise ProtectionRuntimeRestorePending("Waiting for authenticated sample clock domains.")
            if len(set(domains)) != 1:
                raise ValueError("Protection runtime restore inputs do not share one timestamp domain.")
            if any(not isinstance(value, str) or not value.strip() for value in epochs):
                raise ProtectionRuntimeRestorePending("Waiting for authenticated producer clock epochs.")
            maximum_gap = settings.get("max_sample_gap_seconds") if isinstance(settings, Mapping) else None
            if isinstance(maximum_gap, bool) or not isinstance(maximum_gap, (int, float)) or maximum_gap <= 0:
                raise ValueError("Protection runtime restore requires the configured positive maximum sample gap.")
            current_timestamps = []
            for index, channel in enumerate(selected_inputs):
                sequence = channel.sample_sequence
                timestamp = channel.timestamp
                if (
                    not channel.available or not channel.is_usable
                    or isinstance(sequence, bool) or not isinstance(sequence, int)
                    or sequence != snapshot.sample_sequences[index] + 1
                    or isinstance(timestamp, bool) or not isinstance(timestamp, (int, float))
                    or timestamp > snapshot.last_timestamp + maximum_gap
                    or timestamp < snapshot.last_timestamp - float(settings.get("max_sample_skew_seconds", 0.0))
                ):
                    raise ProtectionRuntimeRestorePending(
                        "Waiting for the first fresh, consecutive sample from the authenticated producer incarnation."
                    )
                current_timestamps.append(float(timestamp))
            if max(current_timestamps) <= snapshot.last_timestamp:
                raise ProtectionRuntimeRestorePending("Waiting for a sample timestamp later than the saved timer state.")
            expected = ProtectionRuntimeIdentity(
                project_id=context.project_id,
                activation_generation=generation,
                configuration_revision=revision,
                relay_id=item.relay_id,
                element_id=item.element_id,
                function_code=code,
                generator_id=generator_id,
            )
            validate_protection_runtime_state_restore(
                element.protection_function, snapshot,
                expected_identity=expected,
                expected_timestamp_domain=domains[0],
                expected_producer_clock_epochs=epochs,
            )
            plans.append((element.protection_function, snapshot, expected, domains[0], epochs))
        # Preflight every snapshot before mutating any RelayBase runtime state.
        for function, snapshot, expected, domain, epochs in plans:
            restore_protection_runtime_state(
                function, snapshot,
                expected_identity=expected,
                expected_timestamp_domain=domain,
                expected_producer_clock_epochs=epochs,
            )
        application._pending_protection_runtime_state = ()
        application.protection_runtime_restore_status = "RESTORED"
        return application.protection_runtime_restore_status

    application.restore_pending_protection_runtime_state = restore_pending_protection_runtime_state

    def discard_incompatible_protection_runtime_state(authorization: Any):
        """Apply a signed operator decision to discard one exact stale timer snapshot set."""
        from core.application.protection_runtime_state import (
            ProtectionRuntimeDispositionAuthorization,
            ProtectionRuntimeStateSnapshot,
            protection_runtime_snapshot_set_digest,
        )
        if application.protection_runtime_restore_status != "REJECTED_INCOMPATIBLE_SNAPSHOT":
            raise PermissionError("Protection timer disposition is allowed only after an incompatible saved snapshot has been rejected.")
        if protection_runtime_disposition_verifier is None:
            raise PermissionError("A trusted Protection runtime disposition verifier is not configured.")
        if not isinstance(authorization, ProtectionRuntimeDispositionAuthorization):
            raise TypeError("authorization must be ProtectionRuntimeDispositionAuthorization.")
        pending = tuple(getattr(application, "_pending_protection_runtime_state", ()))
        if not pending:
            raise PermissionError("There is no pending Protection runtime snapshot set to disposition.")
        context = lifecycle.context
        configuration = protection_configuration_service.configuration
        runtime = application.protection_runtime
        if context is None or configuration is None or runtime is None:
            raise PermissionError("Protection runtime disposition requires the active project composition.")
        generation = lifecycle.activation_generation
        revision = configuration.create_snapshot(generation).content_identity
        digest = protection_runtime_snapshot_set_digest(pending)
        if (
            authorization.project_id != context.project_id
            or authorization.activation_generation != generation
            or authorization.configuration_revision != revision
            or authorization.snapshot_set_digest != digest
            or runtime.project_id != context.project_id
            or runtime.activation_generation != generation
            or runtime.configuration is not configuration
            or not runtime.configuration_matches_composition
        ):
            raise PermissionError("Protection runtime disposition authorization does not match the exact active project, revision and pending snapshot set.")
        try:
            verified = protection_runtime_disposition_verifier(authorization)
        except Exception as exc:
            raise PermissionError("Protection runtime disposition signature/authority verification failed.") from exc
        if verified is not True:
            raise PermissionError("Protection runtime disposition was not authenticated.")
        configured = {item.element_id: item for item in configuration.elements}
        elements = {str(item.id): item for item in runtime.system.elements}
        plans = []
        epoch_mismatch_found = False
        for payload in pending:
            snapshot = ProtectionRuntimeStateSnapshot.from_dict(payload)
            identity = snapshot.identity
            element = elements.get(identity.element_id)
            item = configured.get(identity.element_id)
            if (
                identity.project_id != context.project_id
                or identity.configuration_revision != revision
                or identity.function_code not in {"24", "32"}
                or element is None or item is None
                or item.relay_id != identity.relay_id
                or item.function_code != identity.function_code
                or str(element.relay_id) != identity.relay_id
            ):
                raise ValueError("Pending Protection timer snapshot identity no longer matches the active relay configuration.")
            if snapshot.operated_latched:
                raise PermissionError("An operated Protection latch cannot be cleared by timer-snapshot disposition; use the dedicated relay-reset workflow.")
            function = element.protection_function
            inputs = function.inputs
            names = ("voltage", "frequency") if identity.function_code == "24" else tuple(inputs)
            if len(names) != (2 if identity.function_code == "24" else 1):
                raise ValueError("Protection timer disposition input shape is invalid.")
            channels = tuple(inputs[name] for name in names)
            epochs = tuple(channel.producer_clock_epoch for channel in channels)
            if any(not isinstance(epoch, str) or not epoch.strip() for epoch in epochs):
                raise PermissionError("All current producer epochs must be authenticated before timer disposition.")
            if tuple(channel.timestamp_domain for channel in channels) != (snapshot.timestamp_domain,) * len(channels):
                raise ValueError("Protection timer disposition clock domain differs from the saved snapshot.")
            if epochs != snapshot.producer_clock_epochs:
                epoch_mismatch_found = True
            prefix = f"ansi{identity.function_code}"
            keys = (f"{prefix}_sample", f"{prefix}_pickup_started")
            prior_state = tuple(
                (key, function.runtime_has(key), function.runtime_get(key) if function.runtime_has(key) else None)
                for key in keys
            )
            plans.append((function, prefix, identity.element_id, prior_state))
        if not epoch_mismatch_found:
            raise PermissionError("No producer clock-epoch mismatch exists; this disposition is not applicable.")
        # Validate the entire target set before removing any timer baseline.
        try:
            for function, prefix, _, _ in plans:
                for key in (f"{prefix}_sample", f"{prefix}_pickup_started"):
                    if function.runtime_has(key):
                        function.runtime_remove(key)
        except BaseException:
            for function, _, _, prior_state in plans:
                for key, was_present, value in prior_state:
                    if was_present:
                        function.runtime_set(key, value)
                    elif function.runtime_has(key):
                        function.runtime_remove(key)
            raise
        application._pending_protection_runtime_state = ()
        application.protection_runtime_restore_status = "DISCARDED_REINITIALIZED"
        application._event_bus.publish(ProtectionChanged(
            operation="runtime_snapshot_discarded_reinitialized",
            metadata={
                "project_id": context.project_id,
                "activation_generation": generation,
                "configuration_revision": revision,
                "authorization_id": authorization.authorization_id,
                "authorized_by": authorization.authorized_by,
                "reason": authorization.reason,
                "snapshot_set_digest": digest,
                "authorization_payload_digest": authorization.signed_payload_digest,
                "element_ids": tuple(element_id for _, _, element_id, _ in plans),
                "producer_epoch_mismatch": True,
                "operated_latches_preserved": True,
            },
        ))
        return application.protection_runtime_restore_status

    application.discard_incompatible_protection_runtime_state = discard_incompatible_protection_runtime_state

    def control_snapshot_for_project(project_id: str, generation: int):
        # Capture authored and runtime state atomically against Control scans.
        with application._execution_lock:
            context = lifecycle.context
            if (
                context is None
                or context.project_id != project_id
                or lifecycle.activation_generation != generation
            ):
                raise RuntimeError("Control snapshot request does not match the active project activation.")
            configuration = control_service.configuration
            if configuration.project_id != project_id:
                raise RuntimeError("Control configuration project_id does not match the project being saved.")
            _validate_control_feedback_channels(
                configuration,
                measurement_channel_service.serialize_definitions(),
            )
            mapping = application.control_signal_mapping
            mapping_owner = application._control_signal_mapping_project_id
            if mapping is not None:
                if mapping_owner != project_id:
                    raise RuntimeError("Control signal mapping belongs to a different project and cannot be saved.")
                application._validate_control_signal_mapping(mapping, configuration)
            detached_configuration = ControlConfiguration.from_dict(configuration.to_dict())
            detached_mapping = (
                ControlSignalMapping.from_dict(mapping.to_dict())
                if mapping is not None else None
            )
            fbd_layout = getattr(application, "_control_fbd_layout", ControlFBDLayout())
            if not isinstance(fbd_layout, ControlFBDLayout):
                raise RuntimeError("Active Control FBD layout is not a validated Application value.")
            fbd_layout.validate_for_control_data(configuration.to_dict())
            detached_fbd_layout = fbd_layout.to_dict()
            control_runtime_state = capture_control_runtime_state(
                project_id=project_id,
                activation_generation=generation,
                configuration=configuration,
                retained_values=application.control_engine.fbd_retained_values,
            )
            return (
                project_id,
                generation,
                detached_configuration,
                detached_mapping,
                mapping_owner,
                detached_fbd_layout,
                control_runtime_state,
            )

    lifecycle.configure_protection_snapshot_provider(protection_snapshot_for_project)
    lifecycle.configure_protection_runtime_snapshot_provider(protection_runtime_snapshot_for_project)
    lifecycle.configure_control_snapshot_provider(control_snapshot_for_project)
    application.attach_project_lifecycle(
        lifecycle,
        measurement_activation_managed_by_project_state=True,
    )
    # Drawing Register commands are rebuilt with each candidate CommandManager;
    # ProjectLifecycleService remains the sole project-state and persistence owner.
    application.register_extension_handler_factory(
        "drawing_register",
        lambda _candidate_manager: DrawingRegisterCommandHandlers(lifecycle).handlers(),
    )
    application.drawing_register_service = DrawingRegisterApplicationService(
        lifecycle, application.execute,
    )
    # Draft initialization reads Application.presentation, which is lifecycle-owned.
    # Attach the lifecycle first so initial composition does not access an unconfigured service.
    application.set_draft_network(DraftNetwork.empty(initial_context.project_id, lifecycle.activation_generation))
    application.revision_service.initialize_from_network(
        topology_revision=network.state.topology_revision,
    )
    # The initial project already owns generation 1; establish the same
    # generation-aware runtime invariant used by every later activation.
    application.control_engine.configure(
        control_service.configuration,
        activation_generation=lifecycle.activation_generation,
    )

    def study_configuration(request: StudyRequest, expected_type: type[Any]) -> Any:
        configuration = request.configuration.get("configuration", request.configuration)
        if not isinstance(configuration, expected_type):
            raise TypeError(
                f"{request.study_type!r} requires {expected_type.__name__}; "
                f"received {type(configuration).__name__}."
            )
        return configuration

    def configured_power_flow_options(configuration: PowerFlowStudyConfiguration):
        """Translate the Study Case convergence contract into solver options."""
        from core.solver.power_flow.solver_options import SolverOptions

        return SolverOptions(
            tolerance=configuration.tolerance,
            max_iterations=configuration.max_iterations,
        )

    def run_power_flow(request: StudyRequest, execution_context, token: StudyCancellationToken) -> Any:
        if token.cancelled:
            return None
        configuration = study_configuration(request, PowerFlowStudyConfiguration)
        prepared = StudyPreparationService(execution_context).prepare_power_flow(configuration)
        if token.cancelled:
            return None
        analysis = PowerFlowAnalysis.from_prepared(
            prepared, configured_power_flow_options(configuration)
        )
        numerical_result = analysis.solve(should_cancel=lambda: token.cancelled)
        if token.cancelled:
            return None
        if not numerical_result.success:
            raise RuntimeError(
                "Power Flow did not converge: "
                f"{numerical_result.message or 'solver reported success=False'}"
            )
        return analysis.to_engineering_result()

    def run_contingency(request: StudyRequest, execution_context, token: StudyCancellationToken) -> Any:
        if token.cancelled:
            return None
        configuration = study_configuration(request, PowerFlowStudyConfiguration)
        preparation = StudyPreparationService(execution_context)
        request_configuration = request.configuration
        analysis = ContingencyAnalysis(preparation.snapshot.network, configuration)
        result = analysis.run(
            elements=request_configuration.get("elements"),
            contingency_type=request_configuration.get("contingency_type", "N-1"),
            element_types=request_configuration.get("element_types"),
            power_flow_options=request_configuration.get("power_flow_options"),
            voltage_min=request_configuration.get("voltage_min", 0.95),
            voltage_max=request_configuration.get("voltage_max", 1.05),
            thermal_limit=request_configuration.get("thermal_limit", 100.0),
            should_cancel=lambda: token.cancelled,
        )
        if token.cancelled:
            return None
        return result

    def run_short_circuit(request: StudyRequest, execution_context, token: StudyCancellationToken) -> Any:
        if token.cancelled:
            return None
        configuration = study_configuration(request, ShortCircuitStudyConfiguration)
        prepared = StudyPreparationService(execution_context).prepare_short_circuit(configuration)
        if token.cancelled:
            return None
        analysis = ShortCircuitAnalysis.from_prepared(prepared)
        result = analysis.run()
        if token.cancelled:
            return None
        if not result.success:
            diagnostics = "; ".join(result.diagnostics) or "solver reported success=False"
            raise RuntimeError(f"Short-Circuit calculation failed: {diagnostics}")
        return result

    def configure_transient_events(request: StudyRequest, event_manager: EventManager, event_state: TransientEventState) -> None:
        typed_configuration = study_configuration(request, TransientStabilityStudyConfiguration)
        # Study Case UI persists the typed configuration under `configuration`;
        # event definitions belong to that configuration's metadata contract.
        # Retain top-level `events` as a compatibility path for existing direct callers.
        events = request.configuration.get("events")
        if events is None:
            events = typed_configuration.metadata.get("events", ())
        if not isinstance(events, (tuple, list)):
            raise TypeError("Transient Stability events must be a sequence of event mappings.")
        fault_operations: list[tuple[float, int, str, str]] = []
        for event in events:
            if not callable(getattr(event, "get", None)):
                raise TypeError("Each Transient Stability event must be a mapping.")
            kind = str(event["type"]).strip().lower()
            time = float(event["time"])
            event_id = str(event["event_id"])
            if not math.isfinite(time):
                raise ValueError(
                    f"Transient event {event_id!r} must have a finite event time."
                )
            if not typed_configuration.start_time <= time <= typed_configuration.end_time:
                raise ValueError(
                    f"Transient event {event_id!r} at t={time:.12g} s falls outside "
                    f"the configured study interval "
                    f"[{typed_configuration.start_time:.12g}, "
                    f"{typed_configuration.end_time:.12g}] s."
                )
            if kind in {"breaker_open", "breaker_close"}:
                breaker_id = event["breaker_id"]
                affected_equipment_ids = tuple(event.get("affected_equipment_ids", ()))
                if not affected_equipment_ids:
                    raise ValueError(
                        f"Transient event {event_id!r} ({kind}) must provide "
                        "affected_equipment_ids to change the detached network."
                    )
                breaker_id, affected_equipment_ids = event_state.validate_switch_target(
                    breaker_id, affected_equipment_ids
                )
                scheduler = schedule_breaker_open if kind == "breaker_open" else schedule_breaker_close
                scheduler(
                    event_manager, event_state, time, breaker_id,
                    event_id=event_id,
                    affected_equipment_ids=affected_equipment_ids,
                    priority=int(event.get("priority", 0)),
                )
            elif kind == "equipment_state":
                equipment_id = event_state.validate_equipment_target(event["equipment_id"])
                conducting = event["conducting"]
                if not isinstance(conducting, bool):
                    raise TypeError("Transient equipment_state event conducting must be an explicit bool.")
                schedule_equipment_state(
                    event_manager, event_state, time, equipment_id, conducting,
                    event_id=event_id, priority=int(event.get("priority", 0))
                )
            elif kind == "fault_apply":
                fault = TransientFault(
                    fault_type=FaultType.from_value(event["fault_type"]),
                    bus_id=str(event["bus_id"]),
                    impedance=complex(event.get("impedance", 0.0j)),
                )
                if fault.bus_id not in event_state.snapshot.bus_ids:
                    raise ValueError(
                        f"Transient fault event {event_id!r} references unknown "
                        f"bus ID {fault.bus_id!r}."
                    )
                priority = int(event.get("priority", 0))
                schedule_fault_apply(event_manager, event_state, time, fault, event_id=event_id, priority=priority)
                fault_operations.append((time, priority, event_id, "apply"))
            elif kind == "fault_clear":
                priority = int(event.get("priority", 0))
                schedule_fault_clear(event_manager, event_state, time, event_id=event_id, priority=priority)
                fault_operations.append((time, priority, event_id, "clear"))
            else:
                raise ValueError(f"Unsupported transient event type: {kind!r}.")

        # Preflight the single-active-fault contract using the exact ordering
        # used by EventManager: time, ascending priority, then event ID.
        fault_active = event_state.active_fault is not None
        for _, _, event_id, operation in sorted(fault_operations):
            if operation == "apply":
                if fault_active:
                    raise ValueError(
                        f"Transient fault event {event_id!r} applies a fault while "
                        "another fault is still active; schedule a fault_clear first."
                    )
                fault_active = True
            else:
                if not fault_active:
                    raise ValueError(
                        f"Transient fault-clear event {event_id!r} has no active fault "
                        "in the configured event order."
                    )
                fault_active = False

    def run_transient_stability(request: StudyRequest, execution_context, token: StudyCancellationToken) -> Any:
        if token.cancelled:
            return None
        configuration = study_configuration(request, TransientStabilityStudyConfiguration)
        prepared_power_flow = request.configuration.get("prepared_power_flow")
        power_flow_result = request.configuration.get("power_flow_result")
        if not isinstance(prepared_power_flow, PreparedPowerFlow) or not isinstance(power_flow_result, PowerFlowResult):
            initial_power_flow_configuration = configuration.power_flow_configuration
            if not isinstance(initial_power_flow_configuration, PowerFlowStudyConfiguration):
                raise TypeError(
                    "transient_stability requires an explicit power_flow_configuration "
                    "when prepared runtime inputs are not supplied."
                )
            preparation = StudyPreparationService(execution_context)
            prepared_power_flow = preparation.prepare_power_flow(initial_power_flow_configuration)
            if token.cancelled:
                return None
            initial_power_flow_analysis = PowerFlowAnalysis.from_prepared(
                prepared_power_flow,
                configured_power_flow_options(initial_power_flow_configuration),
            )
            power_flow_result = initial_power_flow_analysis.solve(should_cancel=lambda: token.cancelled)
            if token.cancelled:
                return None
            if not bool(getattr(power_flow_result, "success", False)):
                raise ValueError(
                    "Transient Stability initialization Power Flow did not converge; "
                    "dynamic integration was not started."
                )
        prepared = StudyPreparationService(execution_context).prepare_transient_stability(
            configuration, prepared_power_flow, power_flow_result,
            DynamicMachineModelRegistry(execution_context.project_snapshot.dynamic_models),
        )
        if token.cancelled:
            return None
        machine_system = MultiMachineSystem(prepared.machines)
        event_state = TransientEventState.from_snapshot(prepared.network)
        network_runtime = TransientNetworkRuntime(event_state, machine_system, thermal_environment=prepared.thermal_environment, base_mva=prepared.base_mva, bus_voltage_bases_kv=prepared.bus_voltage_bases_kv)
        event_manager = EventManager()
        configure_transient_events(request, event_manager, event_state)
        # Build the immutable scenario manifest from the exact validated runtime
        # registrations. Scheduler metadata includes canonical targets and
        # operation identities that cannot be reconstructed from raw UI fields.
        from dataclasses import replace
        from core.analysis.transient_scenario import TransientEventScenario, TransientEventScenarioItem
        from core.analysis.transient_network import PreparedTransientStability

        event_scenario = TransientEventScenario(tuple(
            TransientEventScenarioItem(
                event_id=event.event_id,
                event_type=event.event_type,
                time=event.time,
                priority=event.priority,
                enabled=event.enabled,
                description=event.description,
                metadata=dict(event.metadata),
                operation=(
                    None if event.operation is None else {
                        "target_kind": event.operation.target_kind,
                        "target_id": event.operation.target_id,
                        "operation": event.operation.operation,
                    }
                ),
            )
            for event in event_manager.events
        ))
        if configuration.event_scenario.events and configuration.event_scenario != event_scenario:
            raise ValueError(
                "Configured TransientEventScenario does not match the validated runtime event registrations."
            )
        simulation_window = {
            "start_time": configuration.start_time,
            "end_time": configuration.end_time,
            "dt": configuration.dt,
        }
        configuration = replace(configuration, event_scenario=event_scenario)
        prepared = replace(
            prepared,
            event_scenario=PreparedTransientStability._event_scenario_manifest(
                event_scenario, simulation_window
            ),
        )
        dae_solver = DAESolver(machine_system, network_runtime.solve, prepared.mechanical_powers, integrator=Integrator("RK4"))
        solver = TransientStabilitySolver(dae_solver, start_time=configuration.start_time, end_time=configuration.end_time, dt=configuration.dt, event_manager=event_manager)
        analysis = TransientStabilityAnalysis(
            solver,
            configuration,
            prepared.initial_state,
            # PreparedTransientStability is the authoritative source for
            # detached model/state descriptors and execution provenance.
            provenance=prepared.provenance,
        )
        result = analysis.run(should_cancel=lambda: token.cancelled)
        if token.cancelled:
            return None
        return result

    application.study_service.register("power_flow", run_power_flow)
    application.study_service.register("contingency", run_contingency)
    application.study_service.register("short_circuit", run_short_circuit)
    application.study_service.register("transient_stability", run_transient_stability)
    # The initial manager is composed by this bootstrap factory. Retain exact
    # handler identities so shutdown can detach only these bindings, preserving
    # handlers that another owner replaces or adds later.
    application._bootstrap_handler_bindings = command_manager.handler_registry_snapshot()
    return application


def recover_application(
    degraded_application: Application,
    project_path: str | Path,
    *,
    measurement_source_verifier: Callable[[MeasurementSampleAttestation, Any, float | complex], bool] | None = None,
    measurement_solver_result_verifier: Callable[[SolverMeasurementResultAttestation, SolverMeasurementBinding, float | complex], bool] | None = None,
    producer_epoch_transition_verifier: Callable[[ProducerClockEpochTransitionAuthorization, Any], bool] | None = None,
    protection_runtime_disposition_verifier: Callable[[Any], bool] | None = None,
    protection_operator_authorization_provider: Any | None = None,
    protection_operator_authorization_audit_sink: Any | None = None,
    measurement_clock: Callable[[], float] | None = None,
    measurement_clock_domain: str | None = None,
    max_measurement_source_clock_skew_seconds: float = 2.0,
    synchronism_bypass_provider: Callable[[Breaker], BypassAuthorization | None] | None = None,
    recovery_composition: ApplicationRecoveryComposition | None = None,
) -> Application:
    """Compose a replacement Application from the last canonical saved package.

    The supplied Application must already report recovery_required. It is never
    reset, reopened, or otherwise mutated. A new Network, CommandManager,
    CommandHistory, services, and Application are composed first; the canonical
    package is then loaded and activated through the ordinary transactional
    project lifecycle. The replacement is returned only after its project
    identity, lifecycle state, complete presentation collection, and workspace
    adoption have been verified. A composition owner must provide
    `recovery_composition`; its configuration callback runs on the replacement
    before package activation, and its validation callback runs before return.
    Missing presentation or workspace restoration is a hard failure, not a
    successful Core-only recovery.

    UI/application-shell owners must swap to the returned instance only after
    this function succeeds. On any failure the old instance remains the
    authoritative read-only diagnostic object and no replacement is returned.
    Unsaved recovery artifacts are deliberately not replayed.
    """
    if not isinstance(degraded_application, Application):
        raise TypeError("degraded_application must be an Application instance.")
    before = degraded_application.recovery_status
    if not before.recovery_required:
        raise ValueError("The supplied Application does not require recovery.")
    if before.project_id is None:
        raise RuntimeError(
            "Recovery requires an identified active project; refusing to activate an unrelated package."
        )
    if not isinstance(recovery_composition, ApplicationRecoveryComposition):
        raise TypeError(
            "recovery_composition must provide pre-activation configuration and post-activation validation."
        )
    target = normalize_package_path(project_path)
    if not target.is_dir():
        raise FileNotFoundError(f"Canonical GridForge project package does not exist: {target}")

    replacement = create_application(
        Network(),
        measurement_source_verifier=measurement_source_verifier,
        measurement_solver_result_verifier=measurement_solver_result_verifier,
        producer_epoch_transition_verifier=producer_epoch_transition_verifier,
        protection_runtime_disposition_verifier=protection_runtime_disposition_verifier,
        protection_operator_authorization_provider=protection_operator_authorization_provider,
        protection_operator_authorization_audit_sink=protection_operator_authorization_audit_sink,
        protection_audit_checkpoint_signer=protection_audit_checkpoint_signer,
        protection_audit_checkpoint_repository=protection_audit_checkpoint_repository,
        measurement_clock=measurement_clock,        measurement_clock_domain=measurement_clock_domain,
        max_measurement_source_clock_skew_seconds=max_measurement_source_clock_skew_seconds,
        synchronism_bypass_provider=synchronism_bypass_provider,
    )
    try:
        # Install the complete presentation and fresh workspace activation
        # contracts on this exact candidate before any package state is loaded.
        recovery_composition.configure_replacement(replacement)
        presentation_contract = replacement.project_lifecycle.capture_presentation_configuration()
        required_contracts = (
            "factory",
            "serializer",
            "deserializer",
            "activator",
            "collection_serializer",
            "collection_deserializer",
            "collection_activator",
            "collection_snapshot_provider",
        )
        missing_contracts = tuple(
            name for name in required_contracts
            if getattr(presentation_contract, name, None) is None
        )
        if missing_contracts:
            raise RuntimeError(
                "Recovery composition did not configure the complete presentation contract: "
                + ", ".join(missing_contracts)
            )

        # ProjectPersistenceService.load() performs manifest/schema/migration,
        # Core deserialization, SLD association, and cross-domain validation.
        context = replacement.open_project(str(target), decision="discard")
        # Application activation commits the project and presentation lifecycle,
        # but direct Application.open_project() does not publish the UI adapter's
        # ProjectWorkspaceChanged notification. Synchronize the hidden candidate
        # shell before validating its projections and before publishing the shell.
        recovery_composition.synchronize_replacement(replacement, context)
        # A clean Core command boundary is not sufficient for a usable GridForge
        # project: the canonical package also carries the engineer's SLD
        # presentation. The headless bootstrap must not silently accept a load
        # that skipped presentation deserialization because no presentation
        # contract was configured by the composition owner.
        presentation = replacement.presentation
        if presentation is None:
            raise RuntimeError(
                "Replacement Application did not restore the project presentation; "
                "recovery requires a presentation-aware composition contract."
            )
        if getattr(presentation, "project_id", None) != context.project_id:
            raise RuntimeError(
                "Replacement project presentation does not belong to the canonical project identity."
            )

        # The Application's active document must be the active member of the
        # restored canonical collection, not a newly generated default SLD.
        collection = presentation_contract.collection_snapshot_provider()
        documents = getattr(collection, "documents", None)
        active_document = getattr(collection, "active_document", None)
        active_document_id = getattr(collection, "active_document_id", None)
        if not documents or active_document is not presentation:
            raise RuntimeError(
                "Replacement presentation collection is empty or its active document "
                "does not match Application.presentation."
            )
        if active_document_id != getattr(presentation, "document_id", None):
            raise RuntimeError(
                "Replacement presentation collection active_document_id does not match "
                "the Application-active document."
            )
        document_ids = tuple(getattr(item, "document_id", None) for item in documents)
        if len(set(document_ids)) != len(document_ids) or any(
            getattr(item, "project_id", None) != context.project_id for item in documents
        ):
            raise RuntimeError(
                "Replacement presentation collection contains duplicate IDs or "
                "documents bound to another project."
            )

        # This callback validates UI-owned adoption (DocumentManager, logical
        # SLD views, active tab, and projection bindings) without importing UI
        # types into the headless Application/Core packages.
        recovery_composition.validate_replacement(replacement, context)

        status = replacement.recovery_status
        if status.recovery_required or status.command_integrity_state != "CLEAN":
            raise RuntimeError("Replacement Application did not establish a clean command boundary.")
        if status.project_lifecycle_state != "ACTIVE":
            raise RuntimeError(
                f"Replacement project lifecycle is not ACTIVE: {status.project_lifecycle_state!r}."
            )
        if context.project_id != status.project_id:
            raise RuntimeError("Replacement project identity does not match its recovery status.")
        if context.project_id != before.project_id:
            raise RuntimeError(
                "Canonical package project identity does not match the degraded Application's project."
            )
        if context.path is None or Path(context.path).resolve() != target.resolve():
            raise RuntimeError("Replacement Application activated a different project package.")
        after = degraded_application.recovery_status
        if (
            after.command_integrity_state != before.command_integrity_state
            or after.project_lifecycle_state != before.project_lifecycle_state
            or after.project_id != before.project_id
            or after.activation_generation != before.activation_generation
        ):
            raise RuntimeError("The degraded Application changed during replacement composition.")

        # Publish the staged shell only after every Core, presentation,
        # workspace, and degraded-instance integrity check has passed.
        recovery_composition.commit_replacement(replacement)
        return replacement
    except BaseException as recovery_error:
        # The composition owner holds UI/workspace resources that are outside
        # the headless Application's ownership. Attempt both cleanup operations,
        # but never let a cleanup failure replace the recovery failure that
        # explains why the candidate could not be committed.
        cleanup_errors: list[tuple[str, BaseException]] = []
        try:
            recovery_composition.dispose_replacement(replacement)
        except BaseException as cleanup_error:
            cleanup_errors.append(("candidate UI disposal", cleanup_error))
        try:
            replacement.shutdown(wait=False)
        except BaseException as cleanup_error:
            cleanup_errors.append(("replacement Application shutdown", cleanup_error))

        for cleanup_stage, cleanup_error in cleanup_errors:
            try:
                recovery_error.add_note(
                    f"Recovery cleanup also failed during {cleanup_stage}: "
                    f"{type(cleanup_error).__name__}: {cleanup_error}"
                )
            except (AttributeError, TypeError):
                # Preserve the primary exception on runtimes without notes.
                pass
        raise


__all__ = ["create_application", "recover_application"]
