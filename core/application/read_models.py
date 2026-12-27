# ============================================================
# File: core/application/read_models.py
# GridForge V2 — Application Read Models
# Author: Subhendu Mishra
# ============================================================
"""Immutable read-side DTOs exposed across the Application boundary."""

from __future__ import annotations

from dataclasses import dataclass, field, is_dataclass
import hashlib
import json
import math
from types import MappingProxyType
from typing import Any, Mapping
from uuid import UUID

from .revision import ProjectRevision
from core.protection.decision import ProtectionDecision
from core.protection.tcc_read_model import ProtectionTCCReadModel
from core.network.topology_endpoint_reference import TopologyEndpointReference


_CANONICAL_ATTRIBUTES: dict[str, tuple[str, ...]] = {
    "BUS": ("nominal_voltage_kv", "voltage_pu", "angle_deg", "frequency_hz", "in_service"),
    "LINE": ("resistance_ohm", "reactance_ohm", "shunt_susceptance_siemens", "rate_mva", "in_service"),
    "CABLE": ("length_km", "rated_voltage_kv", "rated_current_a", "r1", "x1", "b1", "r0", "x0", "b0", "thermal_limit_mva", "conductor_count", "in_service"),
    "TRANSFORMER": ("r", "x", "b", "impedance_basis", "impedance_base_mva", "impedance_base_voltage_kv", "rate_mva", "tap", "tap_ratio", "turns_ratio", "shift", "phase_shift_rad", "phase_shift_deg", "in_service"),
    "SWITCH": ("closed", "in_service", "normally_closed", "rated_voltage_kv", "rated_current_a"),
    "BREAKER": ("closed", "failed", "in_service", "voltage_kv", "current_a", "interrupting_ka"),
    "DISCONNECTOR": ("closed", "in_service", "normally_closed", "voltage_kv", "rated_current_a", "operating_time"),
    "FUSE": ("in_service", "blown", "rated_current_a", "rated_voltage_v", "interrupting_rating_ka"),
    "LOAD": ("p", "q", "in_service"),
    "GENERATOR": ("p", "q", "V_setpoint", "q_min", "q_max", "in_service"),
    "SYNCHRONOUS_MACHINE": ("active_power_injection_mw", "reactive_power_injection_mvar", "rated_power_mva", "rated_voltage_kv", "frequency_hz", "in_service"),
    "MOTOR": ("rated_mva", "rated_kv", "power_factor", "p", "q", "efficiency", "slip", "starting_current_pu", "running", "in_service"),
    "SHUNT": ("g_pu", "b_pu", "in_service"),
    "CAPACITOR": ("reactive_power_injection_mvar", "in_service"),
    "REACTOR": ("reactive_power_injection_mvar", "in_service"),
    "SOLAR": ("p_mw", "q_mvar", "p_min_mw", "p_max_mw", "q_min_mvar", "q_max_mvar", "in_service"),
    "BATTERY": ("p_mw", "q_mvar", "max_charge_mw", "max_discharge_mw", "energy_capacity_mwh", "soc", "soc_min", "soc_max", "in_service"),
    "GRID": ("nominal_voltage_kv", "frequency_hz", "voltage_pu", "angle_deg", "p_mw", "q_mvar", "short_circuit_mva", "x_over_r", "z1_pu", "z2_pu", "z0_pu", "in_service", "grounded"),
    "CT": ("primary_rated_current_a", "secondary_rated_current_a", "ratio", "burden_va", "accuracy_class", "frequency_hz", "polarity", "in_service"),
    "PT": ("primary_voltage_kv", "secondary_voltage_v", "voltage_ratio", "accuracy_class", "burden_va", "phase_displacement_deg", "in_service"),
    "CVT": ("rated_primary_voltage_kv", "rated_secondary_voltage_v", "voltage_ratio", "accuracy_class", "rated_burden_va", "polarity", "frequency_hz", "in_service"),
}


def _find_result_evidence(value: Any, field_name: str, depth: int = 0) -> Any:
    """Find one canonical evidence mapping in live or archived result envelopes."""
    if depth > 10:
        return None
    if isinstance(value, Mapping):
        fields_value = value.get("fields")
        if isinstance(fields_value, Mapping) and field_name in fields_value:
            return fields_value[field_name]
        if field_name in value:
            return value[field_name]
        for key in ("fields", "values", "short_circuit", "short_circuit_result", "result", "value"):
            nested = value.get(key)
            if nested is not None:
                found = _find_result_evidence(nested, field_name, depth + 1)
                if found is not None:
                    return found
    elif is_dataclass(value) and not isinstance(value, type):
        direct = getattr(value, field_name, None)
        if direct is not None:
            return direct
        for key in ("value", "result", "short_circuit_result"):
            nested = getattr(value, key, None)
            if nested is not None:
                found = _find_result_evidence(nested, field_name, depth + 1)
                if found is not None:
                    return found
    elif isinstance(value, (tuple, list)):
        for nested in value:
            found = _find_result_evidence(nested, field_name, depth + 1)
            if found is not None:
                return found
    return None


def _freeze(value: Any, _active: set[int] | None = None) -> Any:
    """Recursively freeze supported containers and reject cyclic values.

    Track only the active recursion path so repeated non-cyclic references are
    accepted while true cycles fail deterministically.
    """
    if not isinstance(value, (Mapping, list, tuple, set, frozenset)):
        return value
    active = set() if _active is None else _active
    identity = id(value)
    if identity in active:
        raise ValueError("cyclic values are not supported in immutable read models")
    active.add(identity)
    try:
        if isinstance(value, Mapping):
            return MappingProxyType({
                key: _freeze(item, active) for key, item in value.items()
            })
        if isinstance(value, (list, tuple)):
            return tuple(_freeze(item, active) for item in value)
        return frozenset(_freeze(item, active) for item in value)
    finally:
        active.remove(identity)


@dataclass(frozen=True, slots=True)
class EngineeringParameterReadModel:
    """Immutable Application read-side description of one engineering parameter.

    This is read metadata, not engineering authority.  Values originate in the
    authoritative Core model through the Application read service.
    """

    parameter_id: str
    value: Any
    unit: str | None = None
    datatype: str = "unknown"
    choices: tuple[str, ...] = ()
    editable: bool = False
    derived: bool = False
    validation: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    coupling_group: str | None = None
    topology_impact: bool = False
    study_impact: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.parameter_id, str) or not self.parameter_id:
            raise ValueError("EngineeringParameterReadModel.parameter_id must be non-empty")
        object.__setattr__(self, "value", _freeze(self.value))
        object.__setattr__(self, "choices", tuple(str(choice) for choice in self.choices))
        object.__setattr__(self, "validation", _freeze(self.validation))


@dataclass(frozen=True, slots=True)
class ConfigurationReviewReadModel:
    """Immutable read-side view of one committed element's review obligations."""

    record_id: str
    status: str
    field_dispositions: Mapping[str, Mapping[str, Any]]
    completion_command_id: str | None = None
    completion_command_type: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.record_id, str) or not self.record_id.strip():
            raise ValueError("ConfigurationReviewReadModel.record_id must be non-empty")
        if not isinstance(self.status, str) or self.status not in {"pending", "resolved", "not_applicable"}:
            raise ValueError("ConfigurationReviewReadModel.status is unsupported")
        if not isinstance(self.field_dispositions, Mapping) or not self.field_dispositions:
            raise ValueError("ConfigurationReviewReadModel.field_dispositions must be a non-empty mapping")
        for field_name, disposition in self.field_dispositions.items():
            if not isinstance(field_name, str) or not field_name.strip():
                raise ValueError("Configuration review field names must be non-empty strings")
            if not isinstance(disposition, Mapping):
                raise TypeError("Configuration review field dispositions must be mappings")
            kind = disposition.get("kind")
            if not isinstance(kind, str) or not kind.strip():
                raise ValueError(f"Configuration review disposition for {field_name!r} requires a kind")
        if (self.completion_command_id is None) != (self.completion_command_type is None):
            raise ValueError("Configuration review completion provenance must be all-or-none")
        if self.status == "pending" and self.completion_command_id is not None:
            raise ValueError("Pending configuration review cannot carry completion provenance")
        if self.status == "resolved" and self.completion_command_id is None:
            raise ValueError("Resolved configuration review requires completion provenance")
        object.__setattr__(self, "record_id", self.record_id.strip())
        object.__setattr__(self, "field_dispositions", _freeze(self.field_dispositions))
        if self.completion_command_id is not None:
            if (
                not isinstance(self.completion_command_id, str)
                or not self.completion_command_id.strip()
                or not isinstance(self.completion_command_type, str)
                or not self.completion_command_type.strip()
            ):
                raise ValueError("Configuration review completion provenance must be non-empty strings")
            object.__setattr__(self, "completion_command_id", self.completion_command_id.strip())
            object.__setattr__(self, "completion_command_type", self.completion_command_type.strip())


@dataclass(frozen=True, slots=True)
class ElementReadModel:
    """Stable, UI-neutral immutable snapshot of one network element."""

    object_id: str
    element_type: str
    labels: Mapping[str, str]
    connectivity_refs: tuple[str, ...]
    attributes: Mapping[str, Any]
    engineering_parameters: tuple[EngineeringParameterReadModel, ...] = ()
    configuration_reviews: tuple[ConfigurationReviewReadModel, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.object_id, str) or not self.object_id:
            raise ValueError("ElementReadModel.object_id must be non-empty")
        if not isinstance(self.element_type, str) or not self.element_type:
            raise ValueError("ElementReadModel.element_type must be non-empty")
        if not isinstance(self.labels, Mapping):
            raise TypeError("ElementReadModel.labels must be a mapping")
        if not isinstance(self.connectivity_refs, tuple):
            raise TypeError("ElementReadModel.connectivity_refs must be a tuple")
        if not isinstance(self.attributes, Mapping):
            raise TypeError("ElementReadModel.attributes must be a mapping")
        if not isinstance(self.engineering_parameters, tuple):
            raise TypeError("ElementReadModel.engineering_parameters must be a tuple")
        if not all(isinstance(item, EngineeringParameterReadModel) for item in self.engineering_parameters):
            raise TypeError("ElementReadModel.engineering_parameters must contain EngineeringParameterReadModel values")
        attributes = dict(self.attributes)
        semantic_type = self.element_type.strip().upper()
        for key in _CANONICAL_ATTRIBUTES.get(semantic_type, ()):
            attributes.setdefault(key, None)
        object.__setattr__(self, "labels", _freeze(self.labels))
        object.__setattr__(self, "attributes", _freeze(attributes))
        object.__setattr__(self, "engineering_parameters", tuple(self.engineering_parameters))
        if not isinstance(self.configuration_reviews, tuple) or not all(
            isinstance(item, ConfigurationReviewReadModel) for item in self.configuration_reviews
        ):
            raise TypeError("ElementReadModel.configuration_reviews must contain ConfigurationReviewReadModel values")
        object.__setattr__(self, "configuration_reviews", tuple(self.configuration_reviews))


@dataclass(frozen=True, slots=True)
class DrawingRegisterEntryReadModel:
    """Detached, immutable Application projection of one issued drawing record."""

    record_id: str
    project_id: str
    drawing_type: str
    drawing_number: str
    title: str
    discipline: str
    revision: str
    status: str
    sheet_size: str
    scale: str
    export_id: str
    source_revision: str
    output_location: str
    format: str
    entity_count: int
    backend_id: str
    artifact_size: int | None = None
    artifact_sha256: str | None = None
    source_kind: str | None = None
    source_id: str | None = None
    source_document_id: str | None = None

    def __post_init__(self) -> None:
        for name in (
            "record_id", "project_id", "drawing_type", "drawing_number", "title",
            "discipline", "revision", "status", "sheet_size", "scale", "export_id",
            "source_revision", "output_location", "format", "backend_id",
        ):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"DrawingRegisterEntryReadModel.{name} must be non-empty.")
            object.__setattr__(self, name, value.strip())
        for name in ("source_kind", "source_id", "source_document_id"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"DrawingRegisterEntryReadModel.{name} must be non-empty or None.")
            if isinstance(value, str):
                object.__setattr__(self, name, value.strip())
        if isinstance(self.entity_count, bool) or not isinstance(self.entity_count, int) or self.entity_count < 0:
            raise ValueError("DrawingRegisterEntryReadModel.entity_count must be a non-negative integer.")
        if (self.artifact_size is None) != (self.artifact_sha256 is None):
            raise ValueError("Drawing Register artifact size and digest must be supplied together.")
        if self.artifact_size is not None and (
            isinstance(self.artifact_size, bool) or not isinstance(self.artifact_size, int) or self.artifact_size <= 0
        ):
            raise ValueError("Drawing Register artifact size must be a positive integer.")
        if self.artifact_sha256 is not None and (
            not isinstance(self.artifact_sha256, str)
            or len(self.artifact_sha256) != 64
            or any(char not in "0123456789abcdef" for char in self.artifact_sha256)
        ):
            raise ValueError("Drawing Register artifact digest must be lowercase SHA-256 hex.")


@dataclass(frozen=True, slots=True)
class DrawingRegisterReadModel:
    """Immutable, project- and activation-scoped Drawing Register snapshot."""

    project_id: str
    activation_generation: int
    entries: tuple[DrawingRegisterEntryReadModel, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.project_id, str) or not self.project_id.strip():
            raise ValueError("DrawingRegisterReadModel.project_id must be non-empty.")
        object.__setattr__(self, "project_id", self.project_id.strip())
        if (
            isinstance(self.activation_generation, bool)
            or not isinstance(self.activation_generation, int)
            or self.activation_generation < 1
        ):
            raise ValueError("DrawingRegisterReadModel.activation_generation must be positive.")
        if not isinstance(self.entries, tuple) or any(
            not isinstance(item, DrawingRegisterEntryReadModel) for item in self.entries
        ):
            raise TypeError("DrawingRegisterReadModel.entries must contain immutable entry read models.")
        if any(item.project_id != self.project_id for item in self.entries):
            raise ValueError("Drawing Register read entries must belong to the snapshot project.")
        identities = tuple(item.record_id for item in self.entries)
        if len(identities) != len(set(identities)):
            raise ValueError("Drawing Register read model contains duplicate record identities.")
        if identities != tuple(sorted(identities)):
            raise ValueError("Drawing Register read entries must be deterministically ordered.")



@dataclass(frozen=True, slots=True)
class InstrumentationWiringReadModel:
    """Detached, immutable Application projection of project wiring identity.

    Values are plain read-side data. Core records, mutable dictionaries and
    canvas geometry are never exposed through this boundary.
    """

    project_id: str
    activation_generation: int
    cables: tuple[Mapping[str, Any], ...]
    cores: tuple[Mapping[str, Any], ...]
    panel_wires: tuple[Mapping[str, Any], ...]
    signals: tuple[Mapping[str, Any], ...]
    signal_bindings: tuple[Mapping[str, Any], ...]
    tag_policy: tuple[Mapping[str, Any], ...]
    connection_hops: tuple[Mapping[str, Any], ...] = ()
    terminal_blocks: tuple[Mapping[str, Any], ...] = ()
    terminal_points: tuple[Mapping[str, Any], ...] = ()
    terminal_accessories: tuple[Mapping[str, Any], ...] = ()
    ct_secondary_circuits: tuple[Mapping[str, Any], ...] = ()
    voltage_transformer_secondary_circuits: tuple[Mapping[str, Any], ...] = ()
    endpoint_bindings: tuple[Mapping[str, Any], ...] = ()
    voltage_transformer_secondary_diagnostics: tuple[Mapping[str, Any], ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.project_id, str) or not self.project_id.strip():
            raise ValueError("InstrumentationWiringReadModel.project_id must be non-empty")
        if isinstance(self.activation_generation, bool) or not isinstance(self.activation_generation, int) or self.activation_generation < 1:
            raise ValueError("InstrumentationWiringReadModel.activation_generation must be positive")
        for name in (
            "cables", "cores", "panel_wires", "signals", "signal_bindings", "tag_policy", "endpoint_bindings",
            "connection_hops", "terminal_blocks", "terminal_points", "terminal_accessories", "ct_secondary_circuits",
            "voltage_transformer_secondary_circuits", "voltage_transformer_secondary_diagnostics",
        ):
            values = tuple(getattr(self, name))
            if any(not isinstance(item, Mapping) for item in values):
                raise TypeError(f"InstrumentationWiringReadModel.{name} must contain mappings")
            object.__setattr__(self, name, tuple(_freeze(item) for item in values))


@dataclass(frozen=True, slots=True)
class SignalEndpointResolutionReadModel:
    """Detached resolution status for one canonical signal-consumer endpoint."""

    project_id: str
    activation_generation: int
    binding_id: str
    signal_id: str
    endpoint_kind: str
    endpoint_id: str
    owner_id: str
    port: str
    channel_id: str | None
    status: str
    diagnostics: tuple[str, ...] = ()
    direction: str = "SOURCE_TO_SINK"
    carrier_ids: tuple[str, ...] = ()
    physical_sink_terminal: Mapping[str, Any] | None = None
    physical_route: tuple[Mapping[str, Any], ...] = ()

    def __post_init__(self) -> None:
        for name in ("project_id", "binding_id", "signal_id", "endpoint_kind", "endpoint_id", "owner_id", "port"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string.")
            object.__setattr__(self, name, value.strip())
        if isinstance(self.activation_generation, bool) or not isinstance(self.activation_generation, int) or self.activation_generation < 1:
            raise ValueError("activation_generation must be a positive integer.")
        if self.channel_id is not None and (not isinstance(self.channel_id, str) or not self.channel_id.strip()):
            raise ValueError("channel_id must be a non-empty string or None.")
        if self.status not in {"RESOLVED", "UNRESOLVED", "AMBIGUOUS"}:
            raise ValueError("status must be RESOLVED, UNRESOLVED or AMBIGUOUS.")
        direction = str(self.direction).strip().upper()
        if direction not in {"SOURCE_TO_SINK", "SINK_TO_SOURCE", "BIDIRECTIONAL"}:
            raise ValueError("direction must be SOURCE_TO_SINK, SINK_TO_SOURCE or BIDIRECTIONAL.")
        object.__setattr__(self, "direction", direction)
        carrier_ids = tuple(self.carrier_ids)
        if any(not isinstance(item, str) or not item.strip() for item in carrier_ids):
            raise ValueError("carrier_ids must contain non-empty strings.")
        if len(carrier_ids) != len(set(carrier_ids)):
            raise ValueError("carrier_ids must be unique.")
        object.__setattr__(self, "carrier_ids", carrier_ids)
        object.__setattr__(self, "diagnostics", tuple(str(item) for item in self.diagnostics))
        if self.physical_sink_terminal is not None:
            if not isinstance(self.physical_sink_terminal, Mapping):
                raise TypeError("physical_sink_terminal must be a mapping or None.")
            object.__setattr__(self, "physical_sink_terminal", _freeze(self.physical_sink_terminal))
        route = tuple(self.physical_route)
        if any(not isinstance(item, Mapping) for item in route):
            raise TypeError("physical_route must contain mapping records.")
        object.__setattr__(self, "physical_route", tuple(_freeze(item) for item in route))


@dataclass(frozen=True, slots=True)
class SimpleWireReadModel:
    """Immutable Application snapshot of one authoritative Simple Wire relationship."""

    connection_id: str
    endpoint_a: Mapping[str, Any]
    endpoint_b: Mapping[str, Any]
    kind: str

    def __post_init__(self) -> None:
        if not isinstance(self.connection_id, str) or not self.connection_id:
            raise ValueError("SimpleWireReadModel.connection_id must be non-empty")
        if not isinstance(self.kind, str) or self.kind != "SIMPLE_WIRE":
            raise ValueError("SimpleWireReadModel.kind must be SIMPLE_WIRE")
        object.__setattr__(self, "endpoint_a", _freeze(self.endpoint_a))
        object.__setattr__(self, "endpoint_b", _freeze(self.endpoint_b))


def _canonical_fingerprint_value(value: Any) -> Any:
    """Convert immutable read-model values to deterministic JSON primitives."""
    if isinstance(value, Mapping):
        return {
            str(key): _canonical_fingerprint_value(item)
            for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))
        }
    if isinstance(value, (tuple, list)):
        return [_canonical_fingerprint_value(item) for item in value]
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Structural fingerprint values must be finite.")
        return value
    if value is None or isinstance(value, (str, int, bool)):
        return value
    enum_value = getattr(value, "value", None)
    if isinstance(enum_value, (str, int, float, bool)):
        return enum_value
    raise TypeError(f"Unsupported structural fingerprint value: {type(value).__name__}.")


@dataclass(frozen=True, slots=True)
class NetworkReadModel:
    """Immutable collection snapshot used by presentation projections.

    Structural fingerprinting includes equipment identity/family/connectivity
    references and canonical wire endpoints. Labels, ratings, telemetry, and
    other non-topological attributes do not invalidate background SLD audits.
    """

    elements: tuple[ElementReadModel, ...]
    simple_wires: tuple[SimpleWireReadModel, ...] = ()

    @property
    def structural_fingerprint(self) -> str:
        """Return a stable SHA-256 fingerprint of the electrical network structure."""
        elements = [
            {
                "object_id": item.object_id,
                "element_type": item.element_type,
                "connectivity_refs": list(item.connectivity_refs),
            }
            for item in sorted(self.elements, key=lambda value: value.object_id)
        ]
        wires = []
        for wire in sorted(self.simple_wires, key=lambda value: value.connection_id):
            endpoints = [
                _canonical_fingerprint_value(wire.endpoint_a),
                _canonical_fingerprint_value(wire.endpoint_b),
            ]
            endpoints.sort(key=lambda value: json.dumps(value, sort_keys=True, separators=(",", ":")))
            wires.append({
                "connection_id": wire.connection_id,
                "kind": wire.kind,
                "endpoints": endpoints,
            })
        payload = {"elements": elements, "simple_wires": wires}
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class RelayInputBindingReadModel:
    """Immutable identifier-only relay input binding."""

    input_name: str
    channel_id: str | None


@dataclass(frozen=True, slots=True)
class RelayReadModel:
    """Immutable presentation snapshot of one authoritative physical Relay."""

    object_id: str
    name: str
    relay_type: str
    function_type: str
    plugin_id: str | None
    settings: Mapping[str, Any]
    in_service: bool
    enabled: bool
    blocked: bool
    picked_up: bool
    tripped: bool
    input_channel_bindings: tuple[RelayInputBindingReadModel, ...] = ()
    decision: ProtectionDecision | None = None
    element_decisions: tuple[ProtectionDecision, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "settings", _freeze(self.settings))
        object.__setattr__(self, "input_channel_bindings", tuple(self.input_channel_bindings))
        decisions = tuple(self.element_decisions)
        if self.decision is not None and not isinstance(self.decision, ProtectionDecision):
            raise TypeError("RelayReadModel.decision must be ProtectionDecision or None.")
        if not decisions and self.decision is not None:
            decisions = (self.decision,)
        if any(not isinstance(item, ProtectionDecision) for item in decisions):
            raise TypeError("RelayReadModel.element_decisions must contain ProtectionDecision values.")
        if any(str(item.relay_id) != str(self.object_id) for item in decisions):
            raise ValueError("RelayReadModel element decisions must belong to its physical Relay.")
        element_ids = tuple(str(item.element_id) for item in decisions)
        if len(set(element_ids)) != len(element_ids):
            raise ValueError("RelayReadModel element decisions must have unique protection-element identities.")
        if self.decision is not None and len(decisions) > 1:
            raise ValueError("A relay-level singular decision cannot represent multiple protection elements.")
        if (
            self.decision is not None
            and decisions
            and str(self.decision.element_id) != str(decisions[0].element_id)
        ):
            raise ValueError("RelayReadModel singular and element decision identities must agree.")
        object.__setattr__(self, "element_decisions", decisions)


@dataclass(frozen=True, slots=True)
class PhysicalRelayConfigurationReadModel:
    """Detached physical Relay configuration, separate from runtime telemetry."""

    relay_id: str
    name: str
    relay_type: str
    plugin_id: str | None
    settings: Mapping[str, Any]
    in_service: bool
    enabled: bool
    blocked: bool
    settings_editable: bool = False
    settings_editability_reason: str = "No plugin-declared setting schema is available."

    def __post_init__(self) -> None:
        for name in ("relay_id", "name", "relay_type"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"PhysicalRelayConfigurationReadModel.{name} must be non-empty.")
            object.__setattr__(self, name, value.strip())
        if self.plugin_id is not None and (
            not isinstance(self.plugin_id, str) or not self.plugin_id.strip()
        ):
            raise ValueError("plugin_id must be a non-empty string or None.")
        if not isinstance(self.settings, Mapping):
            raise TypeError("Physical Relay settings must be a mapping.")
        if any(not isinstance(getattr(self, name), bool) for name in ("in_service", "enabled", "blocked", "settings_editable")):
            raise TypeError("Physical Relay configuration state flags must be boolean.")
        object.__setattr__(self, "settings", _freeze(self.settings))


@dataclass(frozen=True, slots=True)
class ProtectionSettingValueReadModel:
    """One configured Protection function setting with canonical editor metadata."""

    key: str
    label: str
    datatype: str
    unit: str
    value: Any
    required: bool
    configured: bool
    default_value: Any = None
    has_default: bool = False
    choices: tuple[str, ...] = ()
    choices_by: str | None = None
    choices_by_value: Mapping[str, tuple[str, ...]] = field(default_factory=lambda: MappingProxyType({}))
    editable: bool = True

    def __post_init__(self) -> None:
        for name in ("key", "label", "datatype", "unit"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"ProtectionSettingValueReadModel.{name} must be non-empty.")
            object.__setattr__(self, name, value.strip())
        if self.datatype not in {"number", "string"}:
            raise ValueError("Protection setting datatype must be number or string.")
        for name in ("required", "configured", "has_default", "editable"):
            if not isinstance(getattr(self, name), bool):
                raise TypeError(f"{name} must be boolean.")
        if not isinstance(self.choices, tuple):
            raise TypeError("choices must be a tuple.")
        object.__setattr__(self, "value", _freeze(self.value))
        object.__setattr__(self, "default_value", _freeze(self.default_value))
        object.__setattr__(self, "choices_by_value", _freeze(self.choices_by_value))


@dataclass(frozen=True, slots=True)
class ProtectionFunctionConfigurationReadModel:
    """Immutable Application snapshot of one project-scoped Protection function."""

    element_id: str
    relay_id: str
    function_code: str
    name: str
    settings: tuple[ProtectionSettingValueReadModel, ...]
    input_channel_ids: Mapping[str, str]
    enabled: bool
    blocked: bool
    priority: int
    action_target_type: str | None = None
    action_target_id: str | None = None
    action_type: str | None = None
    residual_current_input: Mapping[str, Any] | None = None
    metadata: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    unmodeled_settings: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    settings_editable: bool = True
    implementation_status: str = "IMPLEMENTED"

    def __post_init__(self) -> None:
        for name in ("element_id", "relay_id", "function_code"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"ProtectionFunctionConfigurationReadModel.{name} must be non-empty.")
            object.__setattr__(self, name, value.strip())
        object.__setattr__(self, "name", str(self.name))
        if not isinstance(self.settings, tuple) or any(
            not isinstance(item, ProtectionSettingValueReadModel) for item in self.settings
        ):
            raise TypeError("settings must contain ProtectionSettingValueReadModel values.")
        if not isinstance(self.input_channel_ids, Mapping):
            raise TypeError("input_channel_ids must be a mapping.")
        if any(not isinstance(getattr(self, name), bool) for name in ("enabled", "blocked", "settings_editable")):
            raise TypeError("Protection function state flags must be boolean.")
        if isinstance(self.priority, bool) or not isinstance(self.priority, int):
            raise TypeError("priority must be an integer.")
        object.__setattr__(self, "input_channel_ids", _freeze(self.input_channel_ids))
        object.__setattr__(self, "residual_current_input", _freeze(self.residual_current_input))
        object.__setattr__(self, "metadata", _freeze(self.metadata))
        object.__setattr__(self, "unmodeled_settings", _freeze(self.unmodeled_settings))



@dataclass(frozen=True, slots=True)
class ProtectionMeasurementBindingReadModel:
    """Detached, immutable Application projection of a physical protection measurement binding."""

    binding_id: str
    protection_element_id: str
    source_equipment_id: str
    source_endpoint_reference: Mapping[str, Any]
    electrical_side: str
    measurement_type: str
    phase_or_sequence: str
    result_quantity: str
    instrument_id: str
    instrument_ratio: float
    channel_id: str
    relay_input_id: str
    metadata: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    instrument_primary_side: str | None = None
    instrument_primary_component_fingerprint: str | None = None

    def __post_init__(self) -> None:
        for name in (
            "binding_id", "protection_element_id", "source_equipment_id",
            "electrical_side", "measurement_type", "phase_or_sequence",
            "result_quantity", "instrument_id", "channel_id", "relay_input_id",
        ):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"ProtectionMeasurementBindingReadModel.{name} must be non-empty.")
            object.__setattr__(self, name, value.strip())
        if not isinstance(self.source_endpoint_reference, Mapping):
            raise TypeError("source_endpoint_reference must be a mapping.")
        object.__setattr__(self, "source_endpoint_reference", _freeze(self.source_endpoint_reference))
        if isinstance(self.instrument_ratio, bool) or not isinstance(self.instrument_ratio, (int, float)) or not math.isfinite(self.instrument_ratio) or self.instrument_ratio <= 0:
            raise ValueError("instrument_ratio must be finite and positive.")
        object.__setattr__(self, "instrument_ratio", float(self.instrument_ratio))
        if not isinstance(self.metadata, Mapping):
            raise TypeError("metadata must be a mapping.")
        object.__setattr__(self, "metadata", _freeze(self.metadata))
        for name in ("instrument_primary_side", "instrument_primary_component_fingerprint"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be non-empty or None.")


@dataclass(frozen=True, slots=True)
class ProtectionTCCCurveReadModel:
    """Application-owned immutable TCC curve snapshot for one Protection element."""

    element_id: str
    relay_id: str
    function_code: str
    curve: ProtectionTCCReadModel | None
    diagnostic: str = ""

    def __post_init__(self) -> None:
        for name in ("element_id", "relay_id", "function_code"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string.")
            object.__setattr__(self, name, value.strip())
        if self.curve is not None and not isinstance(self.curve, ProtectionTCCReadModel):
            raise TypeError("curve must be ProtectionTCCReadModel or None.")
        if not isinstance(self.diagnostic, str):
            raise TypeError("diagnostic must be a string.")
        if self.curve is not None and self.diagnostic:
            raise ValueError("A valid TCC curve cannot also carry a refusal diagnostic.")


@dataclass(frozen=True, slots=True)
class StudyResultReadModel:
    """Immutable Application read-side view of one published study result.

    The canonical Core/Analysis result remains the value; this model adds only
    Application identity, lifecycle, provenance, and freshness metadata.
    It is presentation/read state, never a second engineering result authority.
    """

    study_id: UUID
    project_id: str
    activation_generation: int
    source_revision: ProjectRevision
    study_type: str
    status: str
    value: Any = None
    message: str = ""
    metadata: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    current: bool = False
    draft_document_id: str | None = None
    draft_snapshot_id: str | None = None
    draft_revision: int | None = None
    evidence_eligible: bool = False
    eligibility_reasons: tuple[str, ...] = ()
    case_revision: int | None = None
    case_fingerprint: str | None = None

    @property
    def transformer_earth_return(self) -> Mapping[str, Any]:
        """Winding-specific earth-return evidence, without recalculation or reinterpretation."""
        evidence = _find_result_evidence(self.value, "transformer_earth_return")
        return _freeze(evidence) if isinstance(evidence, Mapping) else MappingProxyType({})

    def __post_init__(self) -> None:
        if not isinstance(self.study_id, UUID):
            raise TypeError("study_id must be a UUID.")
        if not isinstance(self.project_id, str) or not self.project_id.strip():
            raise ValueError("project_id must be a non-empty string.")
        if not isinstance(self.activation_generation, int) or isinstance(self.activation_generation, bool) or self.activation_generation < 1:
            raise ValueError("activation_generation must be a positive integer.")
        if not isinstance(self.source_revision, ProjectRevision):
            raise TypeError("source_revision must be ProjectRevision.")
        if self.status not in {"completed", "failed", "cancelled"}:
            raise ValueError("status must be completed, failed, or cancelled.")
        object.__setattr__(self, "project_id", self.project_id.strip())
        object.__setattr__(self, "study_type", str(self.study_type).strip())
        object.__setattr__(self, "message", str(self.message))
        draft_scope = (self.draft_document_id, self.draft_snapshot_id, self.draft_revision)
        if any(value is not None for value in draft_scope):
            if not all(value is not None for value in draft_scope):
                raise ValueError("Draft StudyResultReadModel requires complete draft provenance.")
            for name in ("draft_document_id", "draft_snapshot_id"):
                value = getattr(self, name)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"{name} must be a non-empty string.")
                object.__setattr__(self, name, value.strip())
            if isinstance(self.draft_revision, bool) or not isinstance(self.draft_revision, int) or self.draft_revision < 0:
                raise ValueError("draft_revision must be a non-negative integer.")
        if self.case_revision is not None and (isinstance(self.case_revision, bool) or not isinstance(self.case_revision, int) or self.case_revision < 1):
            raise ValueError("case_revision must be positive when supplied.")
        if self.case_fingerprint is not None and (not isinstance(self.case_fingerprint, str) or len(self.case_fingerprint) != 64 or any(ch not in "0123456789abcdef" for ch in self.case_fingerprint)):
            raise ValueError("case_fingerprint must be a lowercase SHA-256 digest when supplied.")
        if (self.case_revision is None) != (self.case_fingerprint is None):
            raise ValueError("Study Case revision and fingerprint must be supplied together.")
        if not isinstance(self.evidence_eligible, bool):
            raise TypeError("evidence_eligible must be a boolean.")
        if not isinstance(self.eligibility_reasons, tuple) or any(
            not isinstance(reason, str) or not reason.strip() for reason in self.eligibility_reasons
        ):
            raise TypeError("eligibility_reasons must be a tuple of non-empty strings.")
        if self.evidence_eligible and self.eligibility_reasons:
            raise ValueError("Eligible Study Results cannot carry eligibility refusal reasons.")
        object.__setattr__(self, "eligibility_reasons", tuple(reason.strip() for reason in self.eligibility_reasons))
        object.__setattr__(self, "metadata", _freeze(self.metadata))


def study_evidence_eligibility(
    *, status: str, metadata: Mapping[str, Any], current: bool,
    case_revision: int | None = None, case_fingerprint: str | None = None,
    current_case_revision: int | None = None, current_case_fingerprint: str | None = None,
) -> tuple[bool, tuple[str, ...]]:
    """Return stable live-result engineering-evidence eligibility and refusal codes."""
    reasons: list[str] = []
    if status != "completed":
        reasons.append(f"EXECUTION_NOT_COMPLETED:{status or 'unknown'}")
    if metadata.get("result_discarded") is True:
        reasons.append("RESULT_DISCARDED")
    if metadata.get("draft_snapshot_stale") is True:
        reasons.append("DRAFT_SNAPSHOT_STALE")
    if case_revision is None or case_fingerprint is None:
        reasons.append("STUDY_CASE_PROVENANCE_UNAVAILABLE")
    elif current_case_revision is None or current_case_fingerprint is None:
        reasons.append("CURRENT_STUDY_CASE_UNAVAILABLE")
    else:
        if case_revision != current_case_revision:
            reasons.append("STUDY_CASE_REVISION_MISMATCH")
        if case_fingerprint != current_case_fingerprint:
            reasons.append("STUDY_CASE_FINGERPRINT_MISMATCH")
    if not current:
        reasons.append("LIVE_RESULT_NOT_CURRENT")
    return not reasons, tuple(reasons)


@dataclass(frozen=True, slots=True)
class TransientSignalReadModel:
    """One complete, sample-aligned scalar channel from a transient result."""

    signal_id: str
    label: str
    quantity: str
    unit: str
    values: tuple[float, ...]
    source_indices: tuple[int, ...]
    machine_id: str | None = None
    bus_id: str | None = None
    equipment_id: str | None = None
    component: str | None = None
    conductor_id: str | None = None
    segment_index: int | None = None

    def __post_init__(self) -> None:
        for name in ("signal_id", "label", "quantity", "unit"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"TransientSignalReadModel.{name} must be non-empty.")
            object.__setattr__(self, name, value.strip())
        values = tuple(float(value) for value in self.values)
        indices = tuple(self.source_indices)
        if len(values) != len(indices):
            raise ValueError("Transient signal values and source indices must have identical lengths.")
        if any(not math.isfinite(value) for value in values):
            raise ValueError("Transient signal values must be finite.")
        if any(isinstance(index, bool) or not isinstance(index, int) or index < 0 for index in indices):
            raise ValueError("Transient signal source indices must be non-negative integers.")
        if any(right <= left for left, right in zip(indices, indices[1:])):
            raise ValueError("Transient signal source indices must be strictly increasing.")
        if self.equipment_id is not None and (not isinstance(self.equipment_id, str) or not self.equipment_id.strip()):
            raise ValueError("Transient signal equipment_id must be non-empty when supplied.")
        if self.equipment_id is not None:
            object.__setattr__(self, "equipment_id", self.equipment_id.strip())
        if self.conductor_id is not None:
            if not isinstance(self.conductor_id, str) or not self.conductor_id.strip():
                raise ValueError("Transient signal conductor_id must be non-empty when supplied.")
            object.__setattr__(self, "conductor_id", self.conductor_id.strip())
        if self.segment_index is not None:
            if isinstance(self.segment_index, bool) or not isinstance(self.segment_index, int) or self.segment_index < 0:
                raise ValueError("Transient signal segment_index must be a non-negative integer.")
            if self.conductor_id is None or self.quantity != "conductor_temperature":
                raise ValueError("A thermal segment index requires a conductor identity and conductor_temperature quantity.")
        object.__setattr__(self, "values", values)
        object.__setattr__(self, "source_indices", indices)


@dataclass(frozen=True, slots=True)
class TransientAlgebraicQualityReadModel:
    """Solver-quality evidence for one recorded transient sample."""

    sample_index: int
    time_s: float
    status: str
    accepted: bool
    quality_verified: bool
    solver_name: str
    solver_time_s: float | None = None
    bus_voltages: Mapping[str, complex] = field(default_factory=lambda: MappingProxyType({}))
    absolute_residual_norm: float | None = None
    normalized_residual: float | None = None
    residual_tolerance: float | None = None
    condition_number: float | None = None
    condition_limit: float | None = None
    bus_ids: tuple[str, ...] = ()
    topology_revision: int | None = None
    source_ids: tuple[str, ...] = ()
    active_fault_id: str | None = None
    active_fault_bus_id: str | None = None
    active_fault_type: str | None = None
    study_provenance: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    diagnostics: tuple[str, ...] = ()
    branch_currents: Mapping[str, tuple[complex, complex]] = field(default_factory=lambda: MappingProxyType({}))
    switch_states: Mapping[str, bool] = field(default_factory=lambda: MappingProxyType({}))
    switch_availability_states: Mapping[str, bool] = field(default_factory=lambda: MappingProxyType({}))

    def __post_init__(self) -> None:
        if isinstance(self.sample_index, bool) or not isinstance(self.sample_index, int) or self.sample_index < 0:
            raise ValueError("Transient algebraic-quality sample_index must be a non-negative integer.")
        time_s = float(self.time_s)
        if not math.isfinite(time_s):
            raise ValueError("Transient algebraic-quality time_s must be finite.")
        if not isinstance(self.status, str) or not self.status.strip():
            raise ValueError("Transient algebraic-quality status must be non-empty.")
        if not isinstance(self.solver_name, str) or not self.solver_name.strip():
            raise ValueError("Transient algebraic-quality solver_name must be non-empty.")
        if not isinstance(self.accepted, bool) or not isinstance(self.quality_verified, bool):
            raise TypeError("Transient algebraic-quality acceptance flags must be booleans.")
        if not isinstance(self.bus_voltages, Mapping) or not isinstance(self.study_provenance, Mapping):
            raise TypeError("Transient algebraic-quality voltage and provenance values must be mappings.")
        if not isinstance(self.branch_currents, Mapping) or not isinstance(self.switch_states, Mapping) or not isinstance(self.switch_availability_states, Mapping):
            raise TypeError("Transient algebraic-quality electrical channels must be mappings.")
        voltages = {str(bus_id): complex(value) for bus_id, value in self.bus_voltages.items()}
        if any(not (math.isfinite(value.real) and math.isfinite(value.imag)) for value in voltages.values()):
            raise ValueError("Transient algebraic-quality Bus voltages must be finite.")
        if self.solver_time_s is not None and not math.isfinite(float(self.solver_time_s)):
            raise ValueError("Transient algebraic-quality solver_time_s must be finite when supplied.")
        known_statuses = {"ACCEPTED", "UNVERIFIED", "SINGULAR", "ILL_CONDITIONED", "RESIDUAL_REJECTED", "NON_FINITE"}
        if self.status not in known_statuses:
            raise ValueError(f"Unsupported transient algebraic-quality status {self.status!r}.")
        if self.accepted != (self.status in {"ACCEPTED", "UNVERIFIED"}):
            raise ValueError("Transient algebraic-quality acceptance flag does not match its status.")
        if self.quality_verified and self.status == "UNVERIFIED":
            raise ValueError("UNVERIFIED transient algebraic quality cannot claim verification.")
        for name in ("absolute_residual_norm", "normalized_residual", "residual_tolerance", "condition_number", "condition_limit"):
            value = getattr(self, name)
            if value is None:
                continue
            numeric = float(value)
            allow_infinite_residual = (
                name in {"absolute_residual_norm", "normalized_residual"}
                and self.status in {"RESIDUAL_REJECTED", "ILL_CONDITIONED"}
                and math.isinf(numeric)
            )
            allow_infinite_condition = name == "condition_number" and self.status == "SINGULAR" and math.isinf(numeric)
            if math.isnan(numeric) or numeric < 0.0 or (
                not math.isfinite(numeric) and not (allow_infinite_residual or allow_infinite_condition)
            ):
                raise ValueError(f"Transient algebraic-quality {name} is outside its canonical numeric domain.")
            object.__setattr__(self, name, numeric)
        if self.residual_tolerance is not None and self.residual_tolerance <= 0.0:
            raise ValueError("Transient algebraic-quality residual_tolerance must be positive.")
        if self.condition_limit is not None and self.condition_limit <= 1.0:
            raise ValueError("Transient algebraic-quality condition_limit must be greater than one.")
        if self.normalized_residual is not None and self.residual_tolerance is None:
            raise ValueError("Transient algebraic-quality normalized_residual requires a tolerance.")
        if self.quality_verified and self.status == "ACCEPTED":
            required = (
                self.absolute_residual_norm, self.normalized_residual,
                self.residual_tolerance, self.condition_number, self.condition_limit,
            )
            if any(value is None for value in required):
                raise ValueError("Verified accepted algebraic quality requires residual and conditioning evidence.")
            if self.normalized_residual > self.residual_tolerance or self.condition_number > self.condition_limit:
                raise ValueError("Verified accepted algebraic quality exceeds its residual or conditioning limit.")
        if self.topology_revision is not None and (
            isinstance(self.topology_revision, bool) or not isinstance(self.topology_revision, int)
            or self.topology_revision < 0
        ):
            raise ValueError("Transient algebraic-quality topology_revision must be non-negative.")
        object.__setattr__(self, "time_s", time_s)
        object.__setattr__(self, "status", self.status.strip())
        object.__setattr__(self, "solver_name", self.solver_name.strip())
        if self.solver_time_s is not None:
            object.__setattr__(self, "solver_time_s", float(self.solver_time_s))
        object.__setattr__(self, "bus_voltages", MappingProxyType(voltages))
        object.__setattr__(self, "bus_ids", tuple(str(value) for value in self.bus_ids))
        object.__setattr__(self, "source_ids", tuple(str(value) for value in self.source_ids))
        currents = {}
        for branch_id, pair in self.branch_currents.items():
            if not isinstance(pair, (tuple, list)) or len(pair) != 2:
                raise ValueError(f"Transient algebraic-quality branch '{branch_id}' requires two terminal currents.")
            values = (complex(pair[0]), complex(pair[1]))
            if any(not (math.isfinite(value.real) and math.isfinite(value.imag)) for value in values):
                raise ValueError("Transient algebraic-quality branch currents must be finite.")
            currents[str(branch_id)] = values
        switches = {str(key): value for key, value in self.switch_states.items()}
        availability = {str(key): value for key, value in self.switch_availability_states.items()}
        if any(type(value) is not bool for value in (*switches.values(), *availability.values())) or set(switches) != set(availability):
            raise ValueError("Transient algebraic-quality switch channels must be matching explicit boolean maps.")
        object.__setattr__(self, "branch_currents", _freeze(currents))
        object.__setattr__(self, "switch_states", _freeze(switches))
        object.__setattr__(self, "switch_availability_states", _freeze(availability))
        object.__setattr__(self, "study_provenance", _freeze(self.study_provenance))
        object.__setattr__(self, "diagnostics", tuple(str(value) for value in self.diagnostics))


@dataclass(frozen=True, slots=True)
class TransientEventReadModel:
    """Immutable event-timeline record retaining dispatch and failure evidence."""

    event_id: str
    event_type: str
    scheduled_time: float
    dispatch_time: float | None
    priority: int | None
    description: str | None
    status: str
    metadata: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    result: Any = None
    failure_type: str | None = None
    failure_message: str | None = None
    pre_event_revision: int | None = None
    post_event_revision: int | None = None
    post_event_re_evaluation_status: str = "not_run"
    post_event_re_evaluation_failure_type: str | None = None
    post_event_re_evaluation_failure_message: str | None = None
    transition: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if not self.event_id or not self.event_type:
            raise ValueError("Transient event identity and type must be non-empty.")
        if not math.isfinite(float(self.scheduled_time)) or float(self.scheduled_time) < 0.0:
            raise ValueError("Transient event scheduled_time must be finite and non-negative.")
        if self.dispatch_time is not None and (
            not math.isfinite(float(self.dispatch_time)) or float(self.dispatch_time) < 0.0
        ):
            raise ValueError("Transient event dispatch_time must be finite and non-negative when known.")
        if self.status not in {"succeeded", "failed"}:
            raise ValueError("Transient event status must be succeeded or failed.")
        if self.post_event_re_evaluation_status not in {"not_run", "succeeded", "failed", "unavailable"}:
            raise ValueError("Transient event re-evaluation status is invalid.")
        if not isinstance(self.metadata, Mapping):
            raise TypeError("Transient event metadata must be a mapping.")
        if self.transition is not None and not isinstance(self.transition, Mapping):
            raise TypeError("Transient event transition must be a typed mapping when supplied.")
        object.__setattr__(self, "scheduled_time", float(self.scheduled_time))
        if self.dispatch_time is not None:
            object.__setattr__(self, "dispatch_time", float(self.dispatch_time))
        object.__setattr__(self, "metadata", _freeze(self.metadata))
        object.__setattr__(self, "result", _freeze(self.result))
        if self.transition is not None:
            transition = dict(self.transition)
            if not isinstance(transition.get("transition_type"), str) or not transition["transition_type"].strip():
                raise ValueError("Transient event transition requires a non-empty transition_type.")
            for key in ("target_kind", "target_id"):
                value = transition.get(key)
                if value is not None and (not isinstance(value, str) or not value.strip()):
                    raise ValueError(f"Transient event transition {key} must be non-empty when supplied.")
            object.__setattr__(self, "transition", _freeze(transition))

    @property
    def marker_time(self) -> float:
        """Use actual dispatch time for chart markers, retaining scheduled time separately."""
        return self.scheduled_time if self.dispatch_time is None else self.dispatch_time


@dataclass(frozen=True, slots=True)
class TransientDiscontinuityReadModel:
    """UI-neutral pre/post electrical sides of one event boundary."""

    time_s: float
    event_ids: tuple[str, ...]
    post_status: str
    pre_state: tuple[float, ...]
    pre_terminal_voltages: Mapping[str, complex]
    pre_electrical_powers: Mapping[str, tuple[float, float]]
    pre_topology_revision: int | None
    post_state: tuple[float, ...] | None = None
    post_terminal_voltages: Mapping[str, complex] | None = None
    post_electrical_powers: Mapping[str, tuple[float, float]] | None = None
    post_topology_revision: int | None = None
    pre_branch_currents: Mapping[str, tuple[complex, complex]] = field(default_factory=lambda: MappingProxyType({}))
    post_branch_currents: Mapping[str, tuple[complex, complex]] | None = None
    pre_switch_states: Mapping[str, bool] = field(default_factory=lambda: MappingProxyType({}))
    post_switch_states: Mapping[str, bool] | None = None
    pre_switch_availability_states: Mapping[str, bool] = field(default_factory=lambda: MappingProxyType({}))
    post_switch_availability_states: Mapping[str, bool] | None = None

    def __post_init__(self) -> None:
        time_s = float(self.time_s)
        if not math.isfinite(time_s) or time_s < 0.0:
            raise ValueError("Transient discontinuity time must be finite and non-negative.")
        if self.post_status not in {"succeeded", "dispatch_failed", "post_evaluation_failed"}:
            raise ValueError("Transient discontinuity post_status is invalid.")
        pre_state = tuple(float(value) for value in self.pre_state)
        post_state = None if self.post_state is None else tuple(float(value) for value in self.post_state)
        if any(not math.isfinite(value) for value in pre_state) or (post_state is not None and any(not math.isfinite(value) for value in post_state)):
            raise ValueError("Transient discontinuity states must be finite.")
        if self.post_status == "succeeded" and (
            post_state is None or self.post_terminal_voltages is None or self.post_electrical_powers is None
        ):
            raise ValueError("Successful transient discontinuities require both electrical sides.")
        if self.post_status != "succeeded" and (
            post_state is not None or self.post_terminal_voltages is not None or self.post_electrical_powers is not None
        ):
            raise ValueError("Failed transient discontinuities cannot claim a post electrical solution.")
        object.__setattr__(self, "time_s", time_s)
        object.__setattr__(self, "event_ids", tuple(str(value) for value in self.event_ids))
        object.__setattr__(self, "pre_state", pre_state)
        object.__setattr__(self, "post_state", post_state)
        object.__setattr__(self, "pre_terminal_voltages", _freeze(self.pre_terminal_voltages))
        object.__setattr__(self, "pre_electrical_powers", _freeze(self.pre_electrical_powers))
        for name, channels in (("pre_branch_currents", self.pre_branch_currents), ("pre_switch_states", self.pre_switch_states), ("pre_switch_availability_states", self.pre_switch_availability_states)):
            if not isinstance(channels, Mapping):
                raise TypeError(f"Transient discontinuity {name} must be a mapping.")
        if self.post_branch_currents is not None and not isinstance(self.post_branch_currents, Mapping):
            raise TypeError("Transient discontinuity post_branch_currents must be a mapping or None.")
        if self.post_switch_states is not None and not isinstance(self.post_switch_states, Mapping):
            raise TypeError("Transient discontinuity post_switch_states must be a mapping or None.")
        if self.post_switch_availability_states is not None and not isinstance(self.post_switch_availability_states, Mapping):
            raise TypeError("Transient discontinuity post_switch_availability_states must be a mapping or None.")
        object.__setattr__(self, "pre_branch_currents", _freeze(self.pre_branch_currents))
        object.__setattr__(self, "pre_switch_states", _freeze(self.pre_switch_states))
        object.__setattr__(self, "pre_switch_availability_states", _freeze(self.pre_switch_availability_states))
        if self.post_branch_currents is not None:
            object.__setattr__(self, "post_branch_currents", _freeze(self.post_branch_currents))
        if self.post_switch_states is not None:
            object.__setattr__(self, "post_switch_states", _freeze(self.post_switch_states))
        if self.post_switch_availability_states is not None:
            object.__setattr__(self, "post_switch_availability_states", _freeze(self.post_switch_availability_states))
        if self.post_terminal_voltages is not None:
            object.__setattr__(self, "post_terminal_voltages", _freeze(self.post_terminal_voltages))
        if self.post_electrical_powers is not None:
            object.__setattr__(self, "post_electrical_powers", _freeze(self.post_electrical_powers))


@dataclass(frozen=True, slots=True)
class TransientResultPresentationReadModel:
    """Bounded UI-neutral transient sample window with exact source-index mapping.

    The solver/archive remains authoritative. This projection may contain an
    exact source window or deterministic display down-sampling; it never
    interpolates, changes source times or renumbers original sample indices.
    """

    study_id: UUID
    project_id: str
    activation_generation: int
    source_revision: ProjectRevision
    study_type: str
    status: str
    message: str
    current: bool
    historical: bool
    record_id: UUID | None
    saved_at: str | None
    time_s: tuple[float, ...]
    signals: tuple[TransientSignalReadModel, ...]
    events: tuple[TransientEventReadModel, ...]
    source_indices: tuple[int, ...] = ()
    source_sample_count: int | None = None
    window_start_index: int = 0
    window_end_index: int | None = None
    source_time_start_s: float | None = None
    source_time_end_s: float | None = None
    display_policy: str = "exact"
    provenance: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    algebraic_quality: tuple[TransientAlgebraicQualityReadModel, ...] = ()
    discontinuities: tuple[TransientDiscontinuityReadModel, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.study_id, UUID):
            raise TypeError("Transient presentation study_id must be UUID.")
        if not isinstance(self.source_revision, ProjectRevision):
            raise TypeError("Transient presentation source_revision must be ProjectRevision.")
        if self.historical and self.record_id is None:
            raise ValueError("Historical transient presentations require archive record identity.")
        if self.historical and self.current:
            raise ValueError("Historical transient presentations cannot be marked current.")
        if self.historical and not self.saved_at:
            raise ValueError("Historical transient presentations require archive saved_at provenance.")
        times = tuple(float(value) for value in self.time_s)
        if any(not math.isfinite(value) for value in times):
            raise ValueError("Transient presentation time samples must be finite.")
        if any(right <= left for left, right in zip(times, times[1:])):
            raise ValueError("Transient presentation time samples must remain strictly increasing.")
        count = len(times)
        source_indices = tuple(self.source_indices) if self.source_indices else tuple(range(count))
        if len(source_indices) != count:
            raise ValueError("Transient presentation source_indices must align with displayed time samples.")
        if any(
            isinstance(index, bool) or not isinstance(index, int) or index < 0
            for index in source_indices
        ) or any(right <= left for left, right in zip(source_indices, source_indices[1:])):
            raise ValueError("Transient presentation source indices must be non-negative and strictly increasing.")
        source_sample_count = count if self.source_sample_count is None else self.source_sample_count
        if (
            isinstance(source_sample_count, bool)
            or not isinstance(source_sample_count, int)
            or source_sample_count < count
            or any(index >= source_sample_count for index in source_indices)
        ):
            raise ValueError("Transient presentation source_sample_count does not cover its displayed source indices.")
        window_start = self.window_start_index
        window_end = source_sample_count if self.window_end_index is None else self.window_end_index
        if (
            isinstance(window_start, bool) or not isinstance(window_start, int) or window_start < 0
            or isinstance(window_end, bool) or not isinstance(window_end, int)
            or window_end < window_start or window_end > source_sample_count
            or any(index < window_start or index >= window_end for index in source_indices)
        ):
            raise ValueError("Transient presentation source window bounds are invalid.")
        if self.display_policy not in {"exact", "exact_window", "deterministic_downsample"}:
            raise ValueError("Transient presentation display_policy is unsupported.")
        if self.display_policy == "exact" and source_indices != tuple(range(source_sample_count)):
            raise ValueError("Exact transient presentation must retain every source sample.")
        if self.display_policy == "exact_window" and source_indices != tuple(range(window_start, window_end)):
            raise ValueError("Exact transient windows must retain every source sample inside their declared bounds.")
        if self.display_policy == "deterministic_downsample" and count >= window_end - window_start:
            raise ValueError("Deterministic down-sampling requires fewer displayed than window source samples.")
        source_start = self.source_time_start_s
        source_end = self.source_time_end_s
        if source_start is None and times:
            source_start = times[0] if window_start == 0 else None
        if source_end is None and times:
            source_end = times[-1] if window_end == source_sample_count else None
        if (source_start is None) != (source_end is None):
            raise ValueError("Transient source time bounds must be supplied together.")
        if source_start is not None:
            source_start = float(source_start)
            source_end = float(source_end)
            if not math.isfinite(source_start) or not math.isfinite(source_end) or source_end < source_start:
                raise ValueError("Transient source time bounds must be finite and ordered.")
            if times and (
                times[0] < source_start - 1e-12
                or times[-1] > source_end + 1e-12
            ):
                raise ValueError("Displayed transient times must remain within the authoritative source time bounds.")
        signals = tuple(self.signals)
        if not all(isinstance(signal, TransientSignalReadModel) for signal in signals):
            raise TypeError("Transient presentation signals must be TransientSignalReadModel values.")
        if len({signal.signal_id for signal in signals}) != len(signals):
            raise ValueError("Transient presentation signal IDs must be unique.")
        if any(signal.source_indices != source_indices or len(signal.values) != count for signal in signals):
            raise ValueError("Every transient signal must preserve the presentation's exact source indices.")
        events = tuple(self.events)
        if not all(isinstance(event, TransientEventReadModel) for event in events):
            raise TypeError("Transient presentation events must be TransientEventReadModel values.")
        discontinuities = tuple(self.discontinuities)
        if not all(isinstance(item, TransientDiscontinuityReadModel) for item in discontinuities):
            raise TypeError("Transient discontinuities must be TransientDiscontinuityReadModel values.")
        if discontinuities and source_start is None:
            raise ValueError("Transient discontinuity provenance requires full source time bounds.")
        if source_start is not None and any(
            item.time_s < source_start - 1e-12 or item.time_s > source_end + 1e-12
            for item in discontinuities
        ):
            raise ValueError("Transient discontinuities must lie within the authoritative source trajectory.")
        algebraic_quality = tuple(self.algebraic_quality)
        if not all(isinstance(item, TransientAlgebraicQualityReadModel) for item in algebraic_quality):
            raise TypeError("Transient algebraic quality must contain TransientAlgebraicQualityReadModel values.")
        if algebraic_quality:
            if len(algebraic_quality) != count:
                raise ValueError("Transient algebraic-quality records must align one-to-one with source samples.")
            for index, item in enumerate(algebraic_quality):
                if item.sample_index != source_indices[index] or not math.isclose(item.time_s, times[index], rel_tol=0.0, abs_tol=1e-12):
                    raise ValueError("Transient algebraic-quality records must preserve exact source-index order and time alignment.")
        if not isinstance(self.provenance, Mapping):
            raise TypeError("Transient presentation provenance must be a mapping.")
        object.__setattr__(self, "message", str(self.message))
        object.__setattr__(self, "time_s", times)
        object.__setattr__(self, "source_indices", source_indices)
        object.__setattr__(self, "source_sample_count", source_sample_count)
        object.__setattr__(self, "window_start_index", window_start)
        object.__setattr__(self, "window_end_index", window_end)
        object.__setattr__(self, "source_time_start_s", source_start)
        object.__setattr__(self, "source_time_end_s", source_end)
        object.__setattr__(self, "signals", signals)
        object.__setattr__(self, "events", events)
        object.__setattr__(self, "algebraic_quality", algebraic_quality)
        object.__setattr__(self, "discontinuities", discontinuities)
        object.__setattr__(self, "provenance", _freeze(self.provenance))

    @property
    def sample_count(self) -> int:
        return len(self.time_s)

    @property
    def is_full_source_trajectory(self) -> bool:
        return self.source_indices == tuple(range(self.source_sample_count))


@dataclass(frozen=True, slots=True)
class ProtectionReadModel:
    """Immutable collection snapshot of protection-domain read data."""

    relays: tuple[RelayReadModel, ...]


@dataclass(frozen=True, slots=True)
class CTTransientExcitationPointReadModel:
    """Detached excitation-curve coordinate for CT transient authoring."""

    flux_linkage_vs: float
    magnetizing_current_a: float


@dataclass(frozen=True, slots=True)
class CTTransientModelReadModel:
    """Engineer-readable, immutable CT transient configuration projection."""

    ct_id: str
    primary_to_secondary_ratio: float
    total_secondary_resistance_ohm: float
    total_secondary_inductance_h: float
    initial_flux_linkage_vs: float
    revision: int
    excitation_curve: tuple[CTTransientExcitationPointReadModel, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.ct_id, str) or not self.ct_id.strip():
            raise ValueError("CTTransientModelReadModel.ct_id must be non-empty.")
        object.__setattr__(self, "ct_id", self.ct_id.strip())
        for name in (
            "primary_to_secondary_ratio",
            "total_secondary_resistance_ohm",
            "total_secondary_inductance_h",
            "initial_flux_linkage_vs",
        ):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"CTTransientModelReadModel.{name} must be finite.")
        if self.primary_to_secondary_ratio <= 0 or self.total_secondary_resistance_ohm <= 0 or self.total_secondary_inductance_h < 0:
            raise ValueError("CT transient ratio/resistance must be positive and inductance non-negative.")
        if isinstance(self.revision, bool) or not isinstance(self.revision, int) or self.revision < 1:
            raise ValueError("CTTransientModelReadModel.revision must be positive.")
        points = tuple(self.excitation_curve)
        if len(points) < 2 or any(not isinstance(point, CTTransientExcitationPointReadModel) for point in points):
            raise ValueError("CTTransientModelReadModel requires typed excitation-curve points.")
        object.__setattr__(self, "excitation_curve", points)


@dataclass(frozen=True, slots=True)
class MeasurementChannelConfigurationReadModel:
    """Detached project configuration, separate from live channel telemetry."""

    channel_id: str
    name: str
    source_id: str | None
    source_equipment_type: str | None
    source_terminal_reference: Mapping[str, Any] | None
    signal_type: str
    phase: str
    unit: str
    nominal_value: float
    scale: float
    polarity: float
    timestamp_domain: str | None
    stale_after: float | None
    producer_id: str | None

    def __post_init__(self) -> None:
        for field_name in ("channel_id", "signal_type", "phase", "unit"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"MeasurementChannelConfigurationReadModel.{field_name} must be non-empty.")
            object.__setattr__(self, field_name, value.strip())
        if not isinstance(self.name, str):
            raise TypeError("MeasurementChannelConfigurationReadModel.name must be a string.")
        for field_name in ("source_id", "source_equipment_type"):
            value = getattr(self, field_name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"MeasurementChannelConfigurationReadModel.{field_name} must be non-empty or None.")
        if self.source_terminal_reference is not None:
            if not isinstance(self.source_terminal_reference, Mapping):
                raise TypeError("source_terminal_reference must be a mapping or None.")
            object.__setattr__(self, "source_terminal_reference", _freeze(self.source_terminal_reference))
        for field_name in ("nominal_value", "scale", "polarity"):
            value = getattr(self, field_name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"MeasurementChannelConfigurationReadModel.{field_name} must be finite.")
        if self.stale_after is not None and (
            isinstance(self.stale_after, bool)
            or not isinstance(self.stale_after, (int, float))
            or not math.isfinite(self.stale_after)
            or self.stale_after < 0
        ):
            raise ValueError("MeasurementChannelConfigurationReadModel.stale_after must be finite and non-negative.")
        for field_name in ("timestamp_domain", "producer_id"):
            value = getattr(self, field_name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"MeasurementChannelConfigurationReadModel.{field_name} must be non-empty or None.")


@dataclass(frozen=True, slots=True)
class MeasurementChannelBindingCommissioningReadModel:
    """Binding-specific Application projection of authoritative Core commissioning validation."""

    channel_id: str
    binding_id: str
    status: str
    diagnostics: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for field_name in ("channel_id", "binding_id"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"MeasurementChannelBindingCommissioningReadModel.{field_name} must be non-empty.")
            object.__setattr__(self, field_name, value.strip())
        status = str(self.status).strip().upper()
        if status not in {"QUALIFIED", "INVALID", "LEGACY-UNQUALIFIED", "NOT COMMISSIONED", "NOT_REQUIRED"}:
            raise ValueError("MeasurementChannelBindingCommissioningReadModel.status is unsupported.")
        object.__setattr__(self, "status", status)
        diagnostics = tuple(str(item).strip() for item in self.diagnostics)
        if any(not item for item in diagnostics):
            raise ValueError("diagnostics must contain non-empty strings.")
        object.__setattr__(self, "diagnostics", diagnostics)


@dataclass(frozen=True, slots=True)
class MeasurementChannelReadModel:
    """Detached Application snapshot of one live MeasurementChannel sample."""

    channel_id: str
    value: Any
    unit: str
    signal_type: str
    phase: str
    quality: str
    available: bool
    timestamp: float | None
    timestamp_domain: str | None
    sample_sequence: int | None
    stale_after: float | None
    producer_id: str | None
    validity: str
    source_equipment_type: str | None = None
    commissioning_status: str = "NOT_REQUIRED"
    commissioning_diagnostics: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.channel_id, str) or not self.channel_id.strip():
            raise ValueError("MeasurementChannelReadModel.channel_id must be non-empty.")
        if not isinstance(self.available, bool):
            raise TypeError("MeasurementChannelReadModel.available must be bool.")
        if self.timestamp is not None and (
            isinstance(self.timestamp, bool)
            or not isinstance(self.timestamp, (int, float))
            or not math.isfinite(self.timestamp)
        ):
            raise ValueError("MeasurementChannelReadModel.timestamp must be finite or None.")
        if self.sample_sequence is not None and (
            isinstance(self.sample_sequence, bool)
            or not isinstance(self.sample_sequence, int)
            or self.sample_sequence < 0
        ):
            raise ValueError("MeasurementChannelReadModel.sample_sequence must be non-negative or None.")
        if self.stale_after is not None and (
            isinstance(self.stale_after, bool)
            or not isinstance(self.stale_after, (int, float))
            or not math.isfinite(self.stale_after)
            or self.stale_after < 0
        ):
            raise ValueError("MeasurementChannelReadModel.stale_after must be finite and non-negative.")
        object.__setattr__(self, "channel_id", self.channel_id.strip())
        object.__setattr__(self, "value", _freeze(self.value))
        if self.source_equipment_type is not None:
            if not isinstance(self.source_equipment_type, str) or not self.source_equipment_type.strip():
                raise ValueError("MeasurementChannelReadModel.source_equipment_type must be non-empty or None.")
            object.__setattr__(self, "source_equipment_type", self.source_equipment_type.strip().casefold())
        status = str(self.commissioning_status).strip().upper()
        if status not in {"NOT_REQUIRED", "QUALIFIED", "NOT COMMISSIONED", "LEGACY-UNQUALIFIED", "INVALID"}:
            raise ValueError("MeasurementChannelReadModel.commissioning_status is unsupported.")
        object.__setattr__(self, "commissioning_status", status)
        diagnostics = tuple(str(item).strip() for item in self.commissioning_diagnostics)
        if any(not item for item in diagnostics):
            raise ValueError("commissioning_diagnostics must contain non-empty strings.")
        object.__setattr__(self, "commissioning_diagnostics", diagnostics)


@dataclass(frozen=True, slots=True)
class InstrumentationWiringSchedulesReadModel:
    """Immutable, detached engineering schedules derived from canonical wiring."""

    project_id: str
    activation_generation: int
    cable_schedule: tuple[Mapping[str, Any], ...] = ()
    core_schedule: tuple[Mapping[str, Any], ...] = ()
    terminal_plan: tuple[Mapping[str, Any], ...] = ()
    instrument_loop_schedule: tuple[Mapping[str, Any], ...] = ()
    interconnection_list: tuple[Mapping[str, Any], ...] = ()
    point_to_point_list: tuple[Mapping[str, Any], ...] = ()
    endpoint_reconciliation_schedule: tuple[Mapping[str, Any], ...] = ()
    ct_secondary_circuit_schedule: tuple[Mapping[str, Any], ...] = ()
    voltage_transformer_secondary_schedule: tuple[Mapping[str, Any], ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.project_id, str) or not self.project_id.strip():
            raise ValueError("project_id must be a non-empty string.")
        if isinstance(self.activation_generation, bool) or not isinstance(self.activation_generation, int) or self.activation_generation < 1:
            raise ValueError("activation_generation must be a positive integer.")
        for name in (
            "cable_schedule", "core_schedule", "terminal_plan",
            "instrument_loop_schedule", "interconnection_list",
            "point_to_point_list", "endpoint_reconciliation_schedule",
            "ct_secondary_circuit_schedule", "voltage_transformer_secondary_schedule",
        ):
            values = tuple(getattr(self, name))
            if any(not isinstance(item, Mapping) for item in values):
                raise TypeError(f"{name} must contain mappings.")
            object.__setattr__(self, name, tuple(_freeze(item) for item in values))


@dataclass(frozen=True, slots=True)
class PhaseDomainEndpointCatalog:
    """Detached, project-scoped endpoint choices for phase-domain authoring."""

    project_id: str
    activation_generation: int
    topology_revision: int
    terminal_references: tuple[TopologyEndpointReference, ...]
    bus_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.project_id, str) or not self.project_id.strip():
            raise ValueError("project_id must be a non-empty string.")
        if isinstance(self.activation_generation, bool) or not isinstance(self.activation_generation, int) or self.activation_generation < 1:
            raise ValueError("activation_generation must be a positive integer.")
        if isinstance(self.topology_revision, bool) or not isinstance(self.topology_revision, int) or self.topology_revision < 0:
            raise ValueError("topology_revision must be a non-negative integer.")
        references = tuple(self.terminal_references)
        if any(not isinstance(item, TopologyEndpointReference) or not item.is_terminal for item in references):
            raise TypeError("terminal_references must contain canonical terminal topology references.")
        buses = tuple(self.bus_ids)
        if any(not isinstance(item, str) or not item.strip() for item in buses):
            raise ValueError("bus_ids must contain non-empty canonical Bus identities.")
        if len(buses) != len(set(buses)):
            raise ValueError("bus_ids must not contain duplicates.")
        if len(references) != len(set(references)):
            raise ValueError("terminal_references must not contain duplicates.")
        object.__setattr__(self, "project_id", self.project_id.strip())
        object.__setattr__(self, "terminal_references", tuple(sorted(
            references,
            key=lambda item: (
                item.terminal_reference.equipment_type.value,
                item.terminal_reference.object_id,
                item.terminal_reference.terminal_role,
            ),
        )))
        object.__setattr__(self, "bus_ids", tuple(sorted(item.strip() for item in buses)))



__all__ = [
    "ConfigurationReviewReadModel",
    "ElementReadModel",
    "EngineeringParameterReadModel",
    "NetworkReadModel",
    "DrawingRegisterEntryReadModel",
    "DrawingRegisterReadModel",
    "PhaseDomainEndpointCatalog",
    "SimpleWireReadModel",
    "InstrumentationWiringReadModel",
    "InstrumentationWiringSchedulesReadModel",
    "ProtectionReadModel",
    "MeasurementChannelReadModel",
    "MeasurementChannelConfigurationReadModel",
    "RelayInputBindingReadModel",
    "RelayReadModel",
    "PhysicalRelayConfigurationReadModel",
    "ProtectionSettingValueReadModel",
    "ProtectionFunctionConfigurationReadModel",
    "ProtectionMeasurementBindingReadModel",
    "StudyResultReadModel",
    "TransientSignalReadModel",
    "TransientAlgebraicQualityReadModel",
    "TransientDiscontinuityReadModel",
    "TransientEventReadModel",
    "TransientResultPresentationReadModel",
]
