"""Application boundary for the project-owned Control configuration.

Author: Subhendu Mishra

The service is Application-owned for the lifetime of the process. Its active
ControlConfiguration is replaced transactionally when the project changes.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID
from types import MappingProxyType
from typing import Any, Mapping

from ...control.logic import LadderProgram
from ...control.logic.engine import LogicConnection, LogicDependency
from ...control.component_capabilities import (
    CONTROL_COMPONENT_CAPABILITIES,
    control_component_configuration,
    create_control_component,
    supported_control_component_types,
)
from ...control.action import ControlActionBinding
from ...control.configuration import ControlConfiguration, DynamicControlAssociation, InterlockConfiguration
from ...control.decision import ControlActionType, ControlTargetType
from ..results import ApplicationResult
from ..transaction import Transaction


@dataclass(frozen=True, slots=True)
class ControlComponentReadModel:
    component_id: str
    component_instance_id: str
    component_type: str
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    state: Mapping[str, Any]
    configuration: Mapping[str, Any]
    rung_id: str | None = None
    position: int | None = None
    input_signal_types: Mapping[str, str] = MappingProxyType({})
    output_signal_types: Mapping[str, str] = MappingProxyType({})

    def __post_init__(self) -> None:
        object.__setattr__(self, "state", MappingProxyType(dict(self.state)))
        object.__setattr__(self, "configuration", MappingProxyType(dict(self.configuration)))
        object.__setattr__(self, "input_signal_types", MappingProxyType(dict(self.input_signal_types)))
        object.__setattr__(self, "output_signal_types", MappingProxyType(dict(self.output_signal_types)))


@dataclass(frozen=True, slots=True)
class ControlConnectionReadModel:
    source_component: str
    source_output: str
    target_component: str
    target_input: str
    source_component_instance_id: str
    target_component_instance_id: str


@dataclass(frozen=True, slots=True)
class LadderRungReadModel:
    rung_id: str
    order: int
    enabled: bool
    component_ids: tuple[str, ...]
    positions: Mapping[str, int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "positions", MappingProxyType(dict(self.positions)))


@dataclass(frozen=True, slots=True)
class ControlActionBindingReadModel:
    binding_id: str
    source_control_id: str
    source_component_id: str
    source_output: str
    target_type: str
    target_id: str
    action: str
    interlock_id: str | None
    source_component_instance_id: str | None = None

    @property
    def control_id(self) -> str:
        """Canonical Control decision/action identity used by execution and mappings.

        The current ControlActionBinding model defines binding_id as a legacy
        alias of control_id. Keep that compatibility label separate from the
        canonical field used for destination validation and decision routing.
        """
        return self.binding_id


@dataclass(frozen=True, slots=True)
class ControlInterlockReadModel:
    interlock_id: str
    required_inputs: tuple[str, ...]
    source_component_id: str | None = None
    source_component_instance_id: str | None = None


@dataclass(frozen=True, slots=True)
class DynamicControlAssociationReadModel:
    association_id: str
    machine_id: str
    controller_id: str
    controller_type: str
    plugin_type: str
    parameters: Mapping[str, Any]
    input_mappings: Mapping[str, str]
    output_mappings: Mapping[str, str]
    initialization_policy: str

    def __post_init__(self) -> None:
        for name in ("parameters", "input_mappings", "output_mappings"):
            object.__setattr__(self, name, MappingProxyType(dict(getattr(self, name))))
        object.__setattr__(self, "initialization_policy", str(self.initialization_policy))


@dataclass(frozen=True, slots=True)
class ControlProgramReadModel:
    project_id: str
    program_id: str
    schema_version: int
    rungs: tuple[LadderRungReadModel, ...]
    components: tuple[ControlComponentReadModel, ...]
    connections: tuple[ControlConnectionReadModel, ...]
    dependencies: tuple[LogicDependency, ...]
    action_bindings: tuple[ControlActionBindingReadModel, ...] = ()
    interlocks: tuple[ControlInterlockReadModel, ...] = ()
    dynamic_control_associations: tuple[DynamicControlAssociationReadModel, ...] = ()


class ControlApplicationService:
    """Canonical Application owner of the active project Control configuration."""

    _FACTORIES = {
        component_type: capability.factory
        for component_type, capability in CONTROL_COMPONENT_CAPABILITIES.items()
    }

    def __init__(self, configuration: ControlConfiguration) -> None:
        if not isinstance(configuration, ControlConfiguration):
            raise TypeError("configuration must be a ControlConfiguration.")
        self._configuration = configuration

    @property
    def configuration(self) -> ControlConfiguration:
        return self._configuration

    @property
    def supported_component_types(self) -> tuple[str, ...]:
        return supported_control_component_types()

    @property
    def program(self) -> LadderProgram:
        return self._configuration.program

    @property
    def action_bindings(self) -> tuple[ControlActionBinding, ...]:
        return self._configuration.action_bindings

    @property
    def interlocks(self):
        return self._configuration.interlocks

    @property
    def dynamic_control_associations(self) -> tuple[DynamicControlAssociation, ...]:
        return self._configuration.dynamic_control_associations

    def activate(self, configuration: ControlConfiguration) -> None:
        if not isinstance(configuration, ControlConfiguration):
            raise TypeError("configuration must be a ControlConfiguration.")
        self._configuration = configuration

    def add_component(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        component_id = str(payload["component_id"]).strip()
        component_type = str(payload["component_type"]).strip()
        rung_id = str(payload["rung_id"]).strip()
        configuration = dict(payload.get("configuration") or {})
        position = payload.get("position")
        rung_exists = rung_id in {r.rung_id for r in self.program.rungs()}
        created_rung = False
        if not rung_exists:
            self.program.add_rung(rung_id)
            created_rung = True
        try:
            component = self._create_component(component_id, component_type, configuration)
            self.program.add_component(component, rung_id=rung_id, position=position, component_instance_id=payload.get("component_instance_id"))
        except Exception:
            if created_rung and not self.program.rung(rung_id).elements:
                self.program.remove_rung(rung_id)
            raise

        def undo() -> None:
            self.program.remove_component(component_id)
            if created_rung and not self.program.rung(rung_id).elements:
                self.program.remove_rung(rung_id)

        transaction.record_undo(undo)
        return ApplicationResult.success_result(
            value=component,
            message=f"Control component '{component_id}' created.",
            metadata={"component_id": component_id, "component_type": component_type},
        )

    def remove_component(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        component_id = str(payload["component_id"]).strip()
        engine = self.program.engine
        record = next((r for r in engine.records() if r.component_id == component_id), None)
        if record is None:
            raise ValueError(f"Unknown control component '{component_id}'.")
        expected_instance_id = payload.get("component_instance_id")
        if expected_instance_id is not None and str(expected_instance_id) != record.component_instance_id:
            raise ValueError(f"Stale Control component reference '{component_id}': incarnation identity has changed.")
        source_rung = next((r for r in self.program.rungs() if any(e.component_id == component_id for e in r.elements)), None)
        if source_rung is None:
            raise ValueError(f"Control component '{component_id}' is not placed in a Ladder rung.")
        position = next(e.position for e in source_rung.elements if e.component_id == component_id)
        referenced_bindings = tuple(
            binding.control_id for binding in self.action_bindings
            if binding.source_component == component_id
        )
        if referenced_bindings:
            raise ValueError(
                f"Cannot remove Control component '{component_id}'; it is referenced by "
                f"action binding(s): {', '.join(referenced_bindings)}."
            )
        affected_connections = tuple(c for c in engine.connections() if c.source_component == component_id or c.target_component == component_id)
        affected_dependencies = tuple(d for d in engine.explicit_dependencies() if d.source_component == component_id or d.target_component == component_id)
        component = record.component
        order = record.order
        previous_state = dict(engine.state(component_id))
        previous_instance_id = record.component_instance_id
        self.program.remove_component(component_id)

        def undo() -> None:
            self.program.restore_component(component, rung_id=source_rung.rung_id, position=position, order=order, state=previous_state, component_instance_id=previous_instance_id)
            for c in affected_connections:
                engine.connect(c.source_component, c.source_output, c.target_component, c.target_input)
            for d in affected_dependencies:
                if d not in engine.explicit_dependencies():
                    engine.add_dependency(d.source_component, d.target_component)

        transaction.record_undo(undo)
        return ApplicationResult.success_result(value=component, message=f"Control component '{component_id}' removed.", metadata={"component_id": component_id, "component_type": component.component_type})

    def connect_signals(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        requested = LogicConnection(**payload)
        existing = self.program.engine.connection_for_input(
            requested.target_component, requested.target_input
        )
        if existing is not None and (existing.source_component, existing.source_output, existing.target_component, existing.target_input) == (requested.source_component, requested.source_output, requested.target_component, requested.target_input):
            if any((expected is not None and expected != actual) for expected, actual in ((requested.source_component_instance_id, existing.source_component_instance_id), (requested.target_component_instance_id, existing.target_component_instance_id))):
                raise ValueError("Stale Control connection: component incarnation identity has changed.")
            # LogicEngine.connect is intentionally idempotent for an exact
            # duplicate. Do not register an inverse for a no-op: undoing that
            # inverse would otherwise remove the pre-existing connection.
            return ApplicationResult.success_result(
                value=existing,
                message="Control signal connection already exists; no change made.",
                metadata={"connection": existing, "already_exists": True},
            )
        connection = self.program.engine.connect(**payload)
        transaction.record_undo(lambda: self.program.engine.disconnect(
            connection.source_component,
            connection.source_output,
            connection.target_component,
            connection.target_input,
            source_component_instance_id=connection.source_component_instance_id,
            target_component_instance_id=connection.target_component_instance_id,
        ))
        return ApplicationResult.success_result(
            value=connection,
            message="Control signal connection created.",
            metadata={"connection": connection, "already_exists": False},
        )

    def disconnect_signals(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        existing = self.program.engine.connection_for_input(payload["target_component"], payload["target_input"])
        if existing is None:
            raise ValueError("Control signal connection does not exist.")
        requested = LogicConnection(**{**payload, "source_component_instance_id": payload.get("source_component_instance_id"), "target_component_instance_id": payload.get("target_component_instance_id")})
        if any((expected is not None and expected != actual) for expected, actual in ((requested.source_component_instance_id, existing.source_component_instance_id), (requested.target_component_instance_id, existing.target_component_instance_id))):
            raise ValueError("Stale Control connection: component incarnation identity has changed.")
        if (existing.source_component, existing.source_output, existing.target_component, existing.target_input) != (requested.source_component, requested.source_output, requested.target_component, requested.target_input):
            raise ValueError("Control signal connection does not exist.")
        restore_payload = {"source_component": existing.source_component, "source_output": existing.source_output, "target_component": existing.target_component, "target_input": existing.target_input, "source_component_instance_id": existing.source_component_instance_id, "target_component_instance_id": existing.target_component_instance_id}
        self.program.engine.disconnect(**restore_payload)
        transaction.record_undo(lambda: self.program.engine.connect(**restore_payload))
        return ApplicationResult.success_result(value=existing, message="Control signal connection removed.", metadata={"connection": existing})

    def add_dependency(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        dependency = self.program.engine.add_dependency(**payload)
        transaction.record_undo(lambda: self.program.engine.remove_dependency(dependency.source_component, dependency.target_component, source_component_instance_id=dependency.source_component_instance_id, target_component_instance_id=dependency.target_component_instance_id))
        return ApplicationResult.success_result(value=dependency, message="Control execution dependency created.", metadata={"dependency": dependency})

    def remove_dependency(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        removed = self.program.engine.remove_dependency(**payload)
        if not removed:
            raise ValueError("Control execution dependency does not exist.")
        transaction.record_undo(lambda: self.program.engine.add_dependency(**payload))
        return ApplicationResult.success_result(value=None, message="Control execution dependency removed.", metadata={"source_component": payload["source_component"], "target_component": payload["target_component"]})

    def add_action_binding(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        data = dict(payload.get("binding") or {})
        binding = ControlActionBinding(
            control_id=str(data["control_id"]),
            source_component=str(data["source_component"]),
            source_output=str(data["source_output"]),
            target_equipment_id=str(data["target_equipment_id"]),
            action_type=ControlActionType(data["action_type"]),
            reason=str(data.get("reason", "Control action")),
            target_equipment_type=str(data.get("target_equipment_type", "breaker")),
            interlock_id=data.get("interlock_id"),
            source_component_instance_id=data.get("source_component_instance_id"),
        )
        current_identity = self.program.engine.component_instance_id(binding.source_component)
        if binding.source_component_instance_id != current_identity:
            raise ValueError("Stale Control action binding source: component incarnation identity has changed.")
        if any(item.control_id == binding.control_id for item in self.action_bindings):
            raise ValueError(f"Control action binding '{binding.control_id}' already exists.")
        previous = self.action_bindings
        self._configuration.action_bindings = previous + (binding,)
        try:
            self._configuration.validate()
        except Exception:
            self._configuration.action_bindings = previous
            raise
        transaction.record_undo(lambda: setattr(self._configuration, "action_bindings", previous))
        return ApplicationResult.success_result(
            value=binding,
            message=f"Control action binding '{binding.control_id}' created.",
            metadata={"binding_id": binding.control_id},
        )

    def update_action_binding(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        binding_id = payload.get("binding_id")
        expected_instance_id = payload.get("source_component_instance_id")
        changes = payload.get("changes")
        if not isinstance(binding_id, str) or not binding_id.strip():
            raise TypeError("binding_id must be a non-empty string.")
        if not isinstance(expected_instance_id, str) or not expected_instance_id.strip():
            raise TypeError("source_component_instance_id must be a UUID string.")
        try:
            expected_instance_id = str(UUID(expected_instance_id))
        except (TypeError, ValueError, AttributeError) as exc:
            raise ValueError("source_component_instance_id must be a valid UUID.") from exc
        if not isinstance(changes, Mapping):
            raise TypeError("changes must be a mapping of mutable action-binding fields.")
        if any(not isinstance(field, str) for field in changes):
            raise TypeError("Action-binding update field names must be strings.")
        allowed_fields = {
            "source_output", "target_equipment_id", "target_equipment_type",
            "action_type", "reason", "interlock_id",
        }
        unknown_fields = set(changes) - allowed_fields
        if unknown_fields:
            raise ValueError(
                "Unsupported Control action-binding update field(s): "
                + ", ".join(sorted(unknown_fields))
            )
        if not changes:
            raise ValueError("At least one Control action-binding field change is required.")

        for field in ("source_output", "target_equipment_id", "target_equipment_type", "reason"):
            if field in changes and (
                not isinstance(changes[field], str) or not changes[field].strip()
            ):
                raise TypeError(f"{field} must be a non-empty string.")
        if "target_equipment_type" in changes:
            try:
                ControlTargetType(changes["target_equipment_type"].strip().lower())
            except ValueError as exc:
                raise ValueError("target_equipment_type is not a supported Control target type.") from exc
        if "action_type" in changes:
            if not isinstance(changes["action_type"], str):
                raise TypeError("action_type must be a Control action value string.")
            try:
                ControlActionType(changes["action_type"])
            except ValueError as exc:
                raise ValueError("action_type is not a supported Control action value.") from exc
        if "interlock_id" in changes and changes["interlock_id"] is not None:
            if not isinstance(changes["interlock_id"], str) or not changes["interlock_id"].strip():
                raise TypeError("interlock_id must be a non-empty string or None.")

        binding_id = binding_id.strip()
        previous = self.action_bindings
        current = next((item for item in previous if item.control_id == binding_id), None)
        if current is None:
            raise ValueError(f"Unknown Control action binding '{binding_id}'.")
        if current.source_component_instance_id != expected_instance_id:
            raise ValueError(
                "Stale Control action binding: source component incarnation identity has changed."
            )
        if self.program.engine.component_instance_id(current.source_component) != expected_instance_id:
            raise ValueError(
                "Stale Control action binding source: component incarnation identity has changed."
            )

        interlock_id = changes.get("interlock_id", current.interlock_id)
        if interlock_id is not None:
            interlock = next((item for item in self.interlocks if item.interlock_id == interlock_id), None)
            if interlock is None:
                raise ValueError(f"Unknown Control interlock '{interlock_id}'.")
            metadata = dict(interlock.metadata or {})
            if (
                metadata.get("source_component_id") != current.source_component
                or metadata.get("source_component_instance_id") != expected_instance_id
            ):
                raise ValueError(
                    "Control interlock ownership does not match the action binding source component and incarnation."
                )

        replacement = ControlActionBinding(
            control_id=current.control_id,
            source_component=current.source_component,
            source_component_instance_id=current.source_component_instance_id,
            source_output=changes.get("source_output", current.source_output),
            target_equipment_id=changes.get("target_equipment_id", current.target_equipment_id),
            target_equipment_type=changes.get("target_equipment_type", current.target_equipment_type),
            action_type=ControlActionType(changes.get("action_type", current.action_type)),
            reason=changes.get("reason", current.reason),
            interlock_id=interlock_id,
        )
        updated = tuple(
            replacement if item.control_id == binding_id else item for item in previous
        )
        self._configuration.action_bindings = updated
        try:
            self._configuration.validate()
        except Exception:
            self._configuration.action_bindings = previous
            raise
        transaction.record_undo(lambda: setattr(self._configuration, "action_bindings", previous))
        return ApplicationResult.success_result(
            value=replacement,
            message=f"Control action binding '{binding_id}' updated.",
            metadata={"binding_id": binding_id, "source_component": current.source_component},
        )

    def remove_action_binding(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        binding_id = str(payload["binding_id"])
        previous = self.action_bindings
        binding = next((item for item in previous if item.control_id == binding_id), None)
        if binding is None:
            raise ValueError(f"Unknown Control action binding '{binding_id}'.")
        expected_instance_id = payload.get("source_component_instance_id")
        if expected_instance_id is not None and expected_instance_id != binding.source_component_instance_id:
            raise ValueError("Stale Control action binding: source component incarnation identity has changed.")
        self._configuration.action_bindings = tuple(item for item in previous if item.control_id != binding_id)
        transaction.record_undo(lambda: setattr(self._configuration, "action_bindings", previous))
        return ApplicationResult.success_result(
            value=binding,
            message=f"Control action binding '{binding_id}' removed.",
            metadata={"binding_id": binding_id},
        )

    def add_interlock(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        data = dict(payload.get("configuration") or {})
        configuration = InterlockConfiguration.from_dict(data)
        previous = self.interlocks
        metadata = dict(configuration.metadata or {})
        source_component_id = metadata.get("source_component_id")
        source_instance_id = metadata.get("source_component_instance_id")
        if source_component_id is not None or source_instance_id is not None:
            if not source_component_id or not source_instance_id:
                raise ValueError("Control interlock source identity requires both component ID and incarnation UUID.")
            current_instance_id = self.program.engine.component_instance_id(str(source_component_id))
            if current_instance_id != str(source_instance_id):
                raise ValueError("Stale Control interlock source: component incarnation identity has changed.")
        if any(item.interlock_id == configuration.interlock_id for item in previous):
            raise ValueError(f"Control interlock '{configuration.interlock_id}' already exists.")
        self._configuration.interlocks = previous + (configuration,)
        try:
            self._configuration.validate()
        except Exception:
            self._configuration.interlocks = previous
            raise
        transaction.record_undo(lambda: setattr(self._configuration, "interlocks", previous))
        return ApplicationResult.success_result(
            value=configuration,
            message=f"Control interlock '{configuration.interlock_id}' created.",
            metadata={"interlock_id": configuration.interlock_id},
        )

    def remove_interlock(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        interlock_id = str(payload["interlock_id"])
        previous = self.interlocks
        configuration = next((item for item in previous if item.interlock_id == interlock_id), None)
        if configuration is None:
            raise ValueError(f"Unknown Control interlock '{interlock_id}'.")
        expected_component_id = payload.get("source_component_id")
        expected_instance_id = payload.get("source_component_instance_id")
        if expected_component_id is not None or expected_instance_id is not None:
            metadata = dict(configuration.metadata or {})
            if (
                str(metadata.get("source_component_id", "")) != str(expected_component_id or "")
                or str(metadata.get("source_component_instance_id", "")) != str(expected_instance_id or "")
            ):
                raise ValueError("Stale Control interlock selection: source component incarnation identity has changed.")
            if self.program.engine.component_instance_id(str(expected_component_id)) != str(expected_instance_id):
                raise ValueError("Stale Control interlock source: component incarnation identity has changed.")
        if any(binding.interlock_id == interlock_id for binding in self.action_bindings):
            raise ValueError(f"Control interlock '{interlock_id}' is still referenced by an action binding.")
        self._configuration.interlocks = tuple(item for item in previous if item.interlock_id != interlock_id)
        transaction.record_undo(lambda: setattr(self._configuration, "interlocks", previous))
        return ApplicationResult.success_result(
            value=configuration,
            message=f"Control interlock '{interlock_id}' removed.",
            metadata={"interlock_id": interlock_id},
        )

    def add_dynamic_association(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        association = DynamicControlAssociation.from_dict(dict(payload.get("association") or {}))
        previous = self.dynamic_control_associations
        if any(item.association_id == association.association_id for item in previous):
            raise ValueError(f"Dynamic Control association '{association.association_id}' already exists.")
        self._configuration.dynamic_control_associations = previous + (association,)
        try:
            self._configuration.validate()
        except Exception:
            self._configuration.dynamic_control_associations = previous
            raise
        transaction.record_undo(lambda: setattr(self._configuration, "dynamic_control_associations", previous))
        return ApplicationResult.success_result(
            value=association,
            message=f"Dynamic Control association '{association.association_id}' created.",
            metadata={"association_id": association.association_id},
        )

    def remove_dynamic_association(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        association_id = str(payload["association_id"])
        previous = self.dynamic_control_associations
        association = next((item for item in previous if item.association_id == association_id), None)
        if association is None:
            raise ValueError(f"Unknown Dynamic Control association '{association_id}'.")
        self._configuration.dynamic_control_associations = tuple(item for item in previous if item.association_id != association_id)
        transaction.record_undo(lambda: setattr(self._configuration, "dynamic_control_associations", previous))
        return ApplicationResult.success_result(
            value=association,
            message=f"Dynamic Control association '{association_id}' removed.",
            metadata={"association_id": association_id},
        )

    def add_rung(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        rung = self.program.add_rung(payload["rung_id"], order=payload.get("order"), enabled=payload.get("enabled", True))
        transaction.record_undo(lambda: self.program.remove_rung(rung.rung_id))
        return ApplicationResult.success_result(value=rung, message=f"Ladder rung '{rung.rung_id}' created.", metadata={"rung_id": rung.rung_id})

    def insert_rung(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        """Insert one rung and preserve the prior order as one undoable command."""
        rung_id = payload.get("rung_id")
        target_order = payload.get("order")
        enabled = payload.get("enabled", True)
        if not isinstance(rung_id, str) or not rung_id.strip():
            raise ValueError("rung_id must be a non-empty string.")
        rung_id = rung_id.strip()
        if isinstance(target_order, bool) or not isinstance(target_order, int):
            raise TypeError("order must be an integer.")
        if not isinstance(enabled, bool):
            raise TypeError("enabled must be a boolean.")
        previous = tuple((rung.rung_id, int(rung.order)) for rung in self.program.rungs())
        if target_order < 0 or target_order > len(previous):
            raise ValueError(
                f"Rung insertion order {target_order} is outside 0 through {len(previous)}."
            )

        def restore_previous_order() -> None:
            for previous_id, previous_order in sorted(previous, key=lambda item: item[1]):
                self.program.move_rung(previous_id, order=previous_order)

        append_order = max((order for _identity, order in previous), default=-1) + 1
        self.program.add_rung(rung_id, order=append_order, enabled=enabled)
        try:
            self.program.move_rung(rung_id, order=target_order)
        except Exception:
            self.program.remove_rung(rung_id)
            restore_previous_order()
            raise

        def undo() -> None:
            self.program.remove_rung(rung_id)
            restore_previous_order()

        transaction.record_undo(undo)
        return ApplicationResult.success_result(
            value=self.program.rung(rung_id),
            message=f"Ladder rung '{rung_id}' inserted at position {target_order + 1}.",
            metadata={"rung_id": rung_id, "order": target_order},
        )

    def remove_rung(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        rung = self.program.rung(payload["rung_id"])
        if rung.elements:
            raise ValueError("Cannot remove a non-empty Ladder rung; remove its components first.")
        self.program.remove_rung(payload["rung_id"])
        transaction.record_undo(lambda: self.program.add_rung(rung.rung_id, order=rung.order, enabled=rung.enabled))
        return ApplicationResult.success_result(value=rung, message=f"Ladder rung '{rung.rung_id}' removed.", metadata={"rung_id": rung.rung_id})

    def move_element(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        component_id = str(payload["component_id"]).strip()
        target_rung_id = str(payload["rung_id"]).strip()
        source_rung = next(
            (r for r in self.program.rungs()
             if any(e.component_id == component_id for e in r.elements)),
            None,
        )
        if source_rung is None:
            raise ValueError(
                f"Control component '{component_id}' is unknown or is not placed in a Ladder rung."
            )
        record = next(
            (item for item in self.program.engine.records() if item.component_id == component_id),
            None,
        )
        if record is None:
            raise ValueError(f"Unknown Control component '{component_id}'.")
        expected_instance_id = payload.get("component_instance_id")
        if expected_instance_id is None:
            raise ValueError(
                f"Control component update '{component_id}' requires the expected incarnation identity."
            )
        if str(expected_instance_id) != record.component_instance_id:
            raise ValueError(
                f"Stale Control component reference '{component_id}': incarnation identity has changed."
            )
        # Resolve the destination before mutation so a stale rung identity fails
        # closed without changing the source rung or its component order.
        self.program.rung(target_rung_id)
        old_position = next(
            e.position for e in source_rung.elements
            if e.component_id == component_id
        )
        target_position = int(payload["position"])
        self.program.move_component(
            component_id,
            rung_id=target_rung_id,
            position=target_position,
        )
        transaction.record_undo(
            lambda: self.program.move_component(
                component_id,
                rung_id=source_rung.rung_id,
                position=old_position,
            )
        )
        return ApplicationResult.success_result(
            value=None,
            message=f"Ladder element '{component_id}' moved.",
            metadata={"component_id": component_id, "rung_id": target_rung_id},
        )

    def update_component(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        component_id = str(payload["component_id"])
        record = next((r for r in self.program.engine.records() if r.component_id == component_id), None)
        if record is None:
            raise ValueError(f"Unknown control component '{component_id}'.")
        expected_instance_id = payload.get("component_instance_id")
        if expected_instance_id is not None and str(expected_instance_id) != record.component_instance_id:
            raise ValueError(
                f"Stale Control component reference '{component_id}': incarnation identity has changed."
            )
        rung = next((r for r in self.program.rungs() if any(e.component_id == component_id for e in r.elements)), None)
        if rung is None:
            raise ValueError(f"Control component '{component_id}' is not placed in a Ladder rung.")
        position = next(e.position for e in rung.elements if e.component_id == component_id)
        old_component = record.component
        old_instance_id = record.component_instance_id
        old_state = dict(self.program.engine.state(component_id))
        old_order = record.order
        connections = tuple(c for c in self.program.connections() if c.source_component == component_id or c.target_component == component_id)
        dependencies = tuple(d for d in self.program.engine.explicit_dependencies() if d.source_component == component_id or d.target_component == component_id)
        configuration = dict(payload.get("configuration") or {})
        component_type = str(payload.get("component_type") or old_component.component_type)
        # Construct before removing the active component: constructor/configuration
        # errors must leave the committed LadderProgram untouched.
        replacement = self._create_component(component_id, component_type, configuration)
        replacement_outputs = set(replacement.output_names)
        orphaned_bindings = tuple(
            binding.control_id for binding in self.action_bindings
            if binding.source_component == component_id
            and binding.source_output not in replacement_outputs
        )
        if orphaned_bindings:
            raise ValueError(
                f"Cannot reconfigure Control component '{component_id}'; replacement "
                f"does not provide output(s) required by action binding(s): "
                f"{', '.join(orphaned_bindings)}."
            )

        def restore(component):
            current = next(
                (item for item in self.program.engine.records()
                 if item.component_id == component_id),
                None,
            )
            if current is not None:
                self.program.remove_component(component_id)
            self.program.restore_component(
                component, rung_id=rung.rung_id, position=position,
                order=old_order, state=old_state, component_instance_id=old_instance_id,
            )
            for connection in connections:
                self.program.engine.connect(
                    connection.source_component, connection.source_output,
                    connection.target_component, connection.target_input,
                )
            for dependency in dependencies:
                if dependency not in self.program.engine.explicit_dependencies():
                    self.program.engine.add_dependency(
                        dependency.source_component, dependency.target_component,
                    )

        self.program.remove_component(component_id)
        try:
            self.program.restore_component(
                replacement, rung_id=rung.rung_id, position=position,
                order=old_order, state=old_state, component_instance_id=old_instance_id,
            )
            for connection in connections:
                self.program.engine.connect(
                    connection.source_component, connection.source_output,
                    connection.target_component, connection.target_input,
                )
            for dependency in dependencies:
                self.program.engine.add_dependency(
                    dependency.source_component, dependency.target_component,
                )
        except Exception:
            # Local recovery is required before the outer transaction has an undo.
            restore(old_component)
            raise

        transaction.record_undo(lambda: restore(old_component))
        return ApplicationResult.success_result(
            value=replacement,
            message=f"Control component '{component_id}' configured.",
            metadata={"component_id": component_id, "component_type": component_type},
        )

    def set_rung_enabled(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        rung_id = str(payload["rung_id"])
        rung = self.program.rung(rung_id)
        previous = rung.enabled
        updated = self.program.set_rung_enabled(rung_id, bool(payload["enabled"]))
        transaction.record_undo(lambda: self.program.set_rung_enabled(rung_id, previous))
        return ApplicationResult.success_result(
            value=updated,
            message=f"Ladder rung '{rung_id}' {'enabled' if updated.enabled else 'disabled'}.",
            metadata={"rung_id": rung_id, "enabled": updated.enabled},
        )

    def move_rung(self, transaction: Transaction, **payload: Any) -> ApplicationResult:
        rung_id = str(payload["rung_id"])
        rung = self.program.rung(rung_id)
        previous = rung.order
        updated = self.program.move_rung(rung_id, order=int(payload["order"]))
        transaction.record_undo(lambda: self.program.move_rung(rung_id, order=previous))
        return ApplicationResult.success_result(
            value=updated,
            message=f"Ladder rung '{rung_id}' moved.",
            metadata={"rung_id": rung_id, "order": updated.order},
        )

    def read(self) -> ControlProgramReadModel:
        locations = {
            element.component_id: (rung.rung_id, element.position)
            for rung in self.program.rungs()
            for element in rung.elements
        }
        components = tuple(
            ControlComponentReadModel(
                component_id=c.component_id,
                component_instance_id=self.program.engine.component_instance_id(c.component_id),
                component_type=c.component_type,
                inputs=tuple(s.name for s in c.input_definition()),
                outputs=tuple(s.name for s in c.output_definition()),
                input_signal_types={s.name: s.value_type.__name__ for s in c.input_definition()},
                output_signal_types={s.name: s.value_type.__name__ for s in c.output_definition()},
                state=self.program.engine.state(c.component_id),
                configuration=self._component_configuration(c),
                rung_id=locations.get(c.component_id, (None, None))[0],
                position=locations.get(c.component_id, (None, None))[1],
            )
            for c in self.program.engine.components()
        )
        rungs = tuple(
            LadderRungReadModel(
                r.rung_id, r.order, r.enabled,
                tuple(e.component_id for e in r.elements),
                {e.component_id: e.position for e in r.elements},
            )
            for r in self.program.rungs()
        )
        connections = tuple(
            ControlConnectionReadModel(c.source_component, c.source_output, c.target_component, c.target_input, c.source_component_instance_id, c.target_component_instance_id)
            for c in self.program.connections()
        )
        bindings = tuple(
            ControlActionBindingReadModel(
                b.control_id, b.control_id, b.source_component, b.source_output,
                b.target_equipment_type, b.target_equipment_id, b.action_type.value, b.interlock_id,
                b.source_component_instance_id,
            )
            for b in self.action_bindings
        )
        interlocks = tuple(
            ControlInterlockReadModel(
                i.interlock_id, i.required_inputs,
                (i.metadata or {}).get("source_component_id"),
                (i.metadata or {}).get("source_component_instance_id"),
            )
            for i in self.interlocks
        )
        dynamic = tuple(
            DynamicControlAssociationReadModel(
                a.association_id, a.machine_id, a.controller_id, a.controller_type,
                a.plugin_id, a.parameters, a.input_mappings, a.output_mappings, a.initialization_policy,
            )
            for a in self.dynamic_control_associations
        )
        return ControlProgramReadModel(
            project_id=self._configuration.project_id,
            program_id=self.program.program_id,
            schema_version=self._configuration.schema_version,
            rungs=rungs,
            components=components,
            connections=connections,
            dependencies=self.program.dependencies(),
            action_bindings=bindings,
            interlocks=interlocks,
            dynamic_control_associations=dynamic,
        )

    def _create_component(self, component_id: str, component_type: str, configuration: Mapping[str, Any]):
        return create_control_component(component_type, component_id, configuration)

    @staticmethod
    def _component_configuration(component: Any) -> dict[str, Any]:
        return control_component_configuration(component)



__all__ = [
    "ControlComponentReadModel", "ControlConnectionReadModel", "LadderRungReadModel",
    "ControlActionBindingReadModel", "ControlInterlockReadModel",
    "DynamicControlAssociationReadModel", "ControlProgramReadModel", "ControlApplicationService",
]
