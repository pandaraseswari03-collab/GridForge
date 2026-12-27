# ============================================================
# File: core/application/events.py
# GridForge V2 — Headless Application Events
# Author: Subhendu Mishra
# ============================================================
"""Immutable semantic events emitted by the GridForge Application layer."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from types import MappingProxyType
from typing import Any, Mapping
from uuid import UUID, uuid4


def _immutable_mapping(value: Mapping[str, Any] | None) -> Mapping[str, Any]:
    if value is None:
        return MappingProxyType({})
    if not isinstance(value, Mapping):
        raise TypeError("Event payload must be a mapping.")

    def freeze(item: Any) -> Any:
        if isinstance(item, Mapping):
            return MappingProxyType({key: freeze(val) for key, val in item.items()})
        if isinstance(item, list):
            return tuple(freeze(element) for element in item)
        if isinstance(item, set):
            return frozenset(freeze(element) for element in item)
        if isinstance(item, tuple):
            return tuple(freeze(element) for element in item)
        return item

    return MappingProxyType({key: freeze(item) for key, item in value.items()})


@dataclass(frozen=True)
class ApplicationEvent:
    """Base immutable, headless Application event."""

    event_type: str
    payload: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    correlation_id: UUID | None = None
    causation_id: UUID | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.event_type, str) or not self.event_type.strip():
            raise ValueError("ApplicationEvent event_type must be a non-empty string.")
        object.__setattr__(self, "payload", _immutable_mapping(self.payload))
        if not isinstance(self.event_id, UUID):
            raise TypeError("ApplicationEvent event_id must be a UUID.")
        if not isinstance(self.occurred_at, datetime) or self.occurred_at.tzinfo is None:
            raise ValueError("ApplicationEvent occurred_at must be timezone-aware.")


@dataclass(frozen=True)
class ElementCreated(ApplicationEvent):
    def __init__(self, *, element_id: str, element_type: str,
                 correlation_id: UUID | None = None,
                 causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"element_id": element_id, "element_type": element_type}
        if metadata: payload.update(metadata)
        super().__init__("element.created", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class ElementRemoved(ApplicationEvent):
    def __init__(self, *, element_id: str, element_type: str,
                 correlation_id: UUID | None = None,
                 causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"element_id": element_id, "element_type": element_type}
        if metadata: payload.update(metadata)
        super().__init__("element.removed", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class ElementUpdated(ApplicationEvent):
    def __init__(self, *, element_id: str, element_type: str,
                 changes: Mapping[str, Any] | None = None,
                 correlation_id: UUID | None = None,
                 causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        # Keep the change set backward-compatible while promoting event
        # provenance (project_id / activation_generation / command_id) to the
        # top-level payload consumed by project-scoped projections.
        payload = {
            "element_id": element_id,
            "element_type": element_type,
            "changes": dict(changes or {}),
        }
        payload.update(dict(metadata or {}))
        payload["element_id"] = element_id
        payload["element_type"] = element_type
        payload["changes"] = dict(changes or {})
        super().__init__(
            "element.updated",
            payload,
            correlation_id=correlation_id,
            causation_id=causation_id,
        )


@dataclass(frozen=True)
class TopologyChanged(ApplicationEvent):
    def __init__(self, *, operation: str, correlation_id: UUID | None = None,
                 causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"operation": operation}
        if metadata: payload.update(metadata)
        super().__init__("topology.changed", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class NetworkChanged(ApplicationEvent):
    def __init__(self, *, operation: str, correlation_id: UUID | None = None,
                 causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"operation": operation}
        if metadata: payload.update(metadata)
        super().__init__("network.changed", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class JunctionCreated(ApplicationEvent):
    """Semantic fact that a topology Junction was created."""
    def __init__(self, *, junction_id: str, correlation_id: UUID | None = None,
                 causation_id: UUID | None = None, metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"junction_id": junction_id, "junction_kind": "topology"}
        if metadata: payload.update(metadata)
        super().__init__("junction.created", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class JunctionRemoved(ApplicationEvent):
    """Semantic fact that a topology Junction was removed."""
    def __init__(self, *, junction_id: str, correlation_id: UUID | None = None,
                 causation_id: UUID | None = None, metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"junction_id": junction_id, "junction_kind": "topology"}
        if metadata: payload.update(metadata)
        super().__init__("junction.removed", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class SimpleWireConnectionCreated(ApplicationEvent):
    """Semantic fact that an authoritative Simple Wire was created."""

    def __init__(self, *, connection_id: str, endpoint_a: Mapping[str, Any], endpoint_b: Mapping[str, Any],
                 correlation_id: UUID | None = None, causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"connection_id": connection_id, "endpoint_a": dict(endpoint_a), "endpoint_b": dict(endpoint_b)}
        if metadata: payload.update(metadata)
        super().__init__("simple_wire.created", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class SimpleWireConnectionRemoved(ApplicationEvent):
    """Semantic fact that an authoritative Simple Wire was removed."""

    def __init__(self, *, connection_id: str, endpoint_a: Mapping[str, Any], endpoint_b: Mapping[str, Any],
                 correlation_id: UUID | None = None, causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"connection_id": connection_id, "endpoint_a": dict(endpoint_a), "endpoint_b": dict(endpoint_b)}
        if metadata: payload.update(metadata)
        super().__init__("simple_wire.removed", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class MeasurementChannelChanged(ApplicationEvent):
    """Semantic fact that a project's logical measurement-channel definition changed."""

    def __init__(
        self, *, operation: str, channel_id: str, source_id: str | None = None,
        terminal_role: str | None = None, correlation_id: UUID | None = None,
        causation_id: UUID | None = None, metadata: Mapping[str, Any] | None = None,
    ) -> None:
        if not isinstance(channel_id, str) or not channel_id.strip():
            raise ValueError("channel_id must be a non-empty string.")
        payload = {
            "operation": operation,
            "channel_id": channel_id.strip(),
            "source_id": source_id,
            "terminal_role": terminal_role,
        }
        if metadata:
            payload.update(metadata)
        super().__init__(
            "measurement.channel_changed", payload,
            correlation_id=correlation_id, causation_id=causation_id,
        )


_INSTRUMENTATION_WIRING_COLLECTIONS = (
    "cables",
    "cores",
    "panel_wires",
    "signals",
    "signal_bindings",
    "connection_hops",
    "tag_policy",
    "terminal_blocks",
    "terminal_points",
    "terminal_accessories",
    "endpoint_bindings",
    "ct_secondary_circuits",
    "voltage_transformer_secondary_circuits",
)


@dataclass(frozen=True)
class InstrumentationWiringChanged(ApplicationEvent):
    """Semantic fact that canonical physical instrumentation wiring changed.

    This event refreshes wiring provenance projections. It does not assert
    Core electrical topology or network-study inputs have changed.
    """

    def __init__(
        self,
        *,
        operation: str,
        project_id: str,
        activation_generation: int,
        changed_collections: tuple[str, ...],
        correlation_id: UUID | None = None,
        causation_id: UUID | None = None,
        metadata: Mapping[str, Any] | None = None,
    ) -> None:
        if not isinstance(operation, str) or operation not in {"execute", "undo", "redo"}:
            raise ValueError("operation must be execute, undo or redo.")
        if not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("project_id must be a non-empty string.")
        if (
            isinstance(activation_generation, bool)
            or not isinstance(activation_generation, int)
            or activation_generation < 1
        ):
            raise ValueError("activation_generation must be a positive integer.")
        if not isinstance(changed_collections, (tuple, list)):
            raise TypeError("changed_collections must be a tuple or list.")
        requested = tuple(changed_collections)
        if (
            not requested
            or any(not isinstance(item, str) for item in requested)
            or len(set(requested)) != len(requested)
            or any(item not in _INSTRUMENTATION_WIRING_COLLECTIONS for item in requested)
        ):
            raise ValueError("changed_collections must contain unique canonical inventory collection names.")
        ordered = tuple(name for name in _INSTRUMENTATION_WIRING_COLLECTIONS if name in requested)
        payload = dict(metadata or {})
        payload.update({
            "operation": operation,
            "project_id": project_id.strip(),
            "activation_generation": activation_generation,
            "changed_collections": ordered,
        })
        super().__init__(
            "instrumentation.wiring.changed",
            payload,
            correlation_id=correlation_id,
            causation_id=causation_id,
        )


@dataclass(frozen=True)
class CTTransientModelChanged(ApplicationEvent):
    """Semantic fact that an engineer-authored CT transient model changed."""

    def __init__(
        self,
        *,
        operation: str,
        ct_id: str,
        correlation_id: UUID | None = None,
        causation_id: UUID | None = None,
        metadata: Mapping[str, Any] | None = None,
    ) -> None:
        if not isinstance(ct_id, str) or not ct_id.strip():
            raise ValueError("ct_id must be a non-empty string.")
        payload = dict(metadata or {})
        payload.update({"operation": operation, "ct_id": ct_id.strip()})
        super().__init__(
            "measurement.ct_transient_model_changed",
            payload,
            correlation_id=correlation_id,
            causation_id=causation_id,
        )


@dataclass(frozen=True)
class DrawingRegisterChanged(ApplicationEvent):
    """Semantic fact that the active project's issued Drawing Register changed."""

    def __init__(
        self,
        *,
        operation: str,
        project_id: str,
        activation_generation: int,
        entry_count: int,
        changed_record_ids: tuple[str, ...],
        correlation_id: UUID | None = None,
        causation_id: UUID | None = None,
        metadata: Mapping[str, Any] | None = None,
    ) -> None:
        if operation not in {"execute", "undo", "redo"}:
            raise ValueError("Drawing Register operation must be execute, undo or redo.")
        if not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("Drawing Register event requires a project identity.")
        if (
            isinstance(activation_generation, bool)
            or not isinstance(activation_generation, int)
            or activation_generation < 1
        ):
            raise ValueError("Drawing Register event requires a positive activation generation.")
        if isinstance(entry_count, bool) or not isinstance(entry_count, int) or entry_count < 0:
            raise ValueError("Drawing Register event entry_count must be non-negative.")
        if not isinstance(changed_record_ids, tuple) or any(
            not isinstance(value, str) or not value.strip() for value in changed_record_ids
        ):
            raise TypeError("changed_record_ids must be a tuple of non-empty record identities.")
        payload = dict(metadata or {})
        payload.update({
            "operation": operation,
            "project_id": project_id.strip(),
            "activation_generation": activation_generation,
            "entry_count": entry_count,
            "changed_record_ids": tuple(sorted(set(value.strip() for value in changed_record_ids))),
        })
        super().__init__(
            "cad.drawing_register.changed",
            payload,
            correlation_id=correlation_id,
            causation_id=causation_id,
        )


@dataclass(frozen=True)
class ProtectionChanged(ApplicationEvent):
    """Semantic fact that Application-owned protection read state changed."""

    def __init__(self, *, operation: str, correlation_id: UUID | None = None,
                 causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"operation": operation}
        if metadata: payload.update(metadata)
        super().__init__("protection.changed", payload, correlation_id=correlation_id, causation_id=causation_id)


class SLDPresentationChanged(ApplicationEvent):
    """Semantic fact that persistent SLD presentation state changed."""

    def __init__(self, *, operation: str, correlation_id: UUID | None = None,
                 causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"operation": operation}
        if metadata: payload.update(metadata)
        super().__init__("sld.presentation.changed", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class OperationCompleted(ApplicationEvent):
    def __init__(self, *, operation: str, correlation_id: UUID | None = None,
                 causation_id: UUID | None = None,
                 metadata: Mapping[str, Any] | None = None) -> None:
        payload = {"operation": operation}
        if metadata: payload.update(metadata)
        super().__init__("operation.completed", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class ProtectionTripRequested(ApplicationEvent):
    """Semantic Application event for an actionable protection trip request."""

    @classmethod
    def from_decision(cls, decision: Any, *, breaker_id: str,
                      correlation_id: UUID | None = None,
                      causation_id: UUID | None = None) -> "ProtectionTripRequested":
        from core.protection.decision import ProtectionDecision
        if not isinstance(decision, ProtectionDecision):
            raise TypeError("decision must be a ProtectionDecision.")
        if not isinstance(breaker_id, str) or not breaker_id.strip():
            raise ValueError("breaker_id must be a non-empty string.")
        return cls(
            "protection.trip.requested",
            {
                "relay_id": decision.relay_id,
                "element_id": decision.element_id,
                "function_code": decision.function_code,
                "breaker_id": breaker_id.strip(),
            },
            correlation_id=correlation_id,
            causation_id=causation_id,
        )


class _OperationEvent(ApplicationEvent):
    """Base for lifecycle/study semantic events with stable operation payload."""
    _EVENT_TYPE = ""

    def __init__(self, *, metadata: Mapping[str, Any] | None = None,
                 correlation_id: UUID | None = None,
                 causation_id: UUID | None = None) -> None:
        super().__init__(self._EVENT_TYPE, dict(metadata or {}),
                         correlation_id=correlation_id, causation_id=causation_id)


class ProjectLoaded(_OperationEvent):
    """Application project activation has committed.

    This event does not assert that an engineer-visible UI workspace/SLD is
    ready. UI readiness is a separate presentation transaction signalled by
    the workspace adapter after its activation callback commits.
    """

    _EVENT_TYPE = "project.loaded"


class ProjectTransitionFailed(_OperationEvent):
    """A project activation transaction failed; metadata describes rollback state."""
    _EVENT_TYPE = "project.transition_failed"


class ProjectSaved(_OperationEvent):
    _EVENT_TYPE = "project.saved"


class ProjectClosed(_OperationEvent):
    _EVENT_TYPE = "project.closed"


class StudyCaseCreated(_OperationEvent):
    """A structured, runnable Study Case was registered in Application scope."""
    _EVENT_TYPE = "study.case_created"


class StudyCaseUpdated(_OperationEvent):
    """An existing Application-owned Study Case definition was revised."""
    _EVENT_TYPE = "study.case_updated"


class StudyQueued(_OperationEvent):
    _EVENT_TYPE = "study.queued"


class StudyStarted(_OperationEvent):
    _EVENT_TYPE = "study.started"


class StudyCompleted(_OperationEvent):
    _EVENT_TYPE = "study.completed"


class StudyFailed(_OperationEvent):
    _EVENT_TYPE = "study.failed"


class StudyCancelled(_OperationEvent):
    _EVENT_TYPE = "study.cancelled"


class ValidationChanged(_OperationEvent):
    _EVENT_TYPE = "validation.changed"


_CONTROL_EVENT_NAMES = frozenset({
    "ControlComponentCreated", "ControlComponentUpdated", "ControlComponentRemoved",
    "ControlConnectionCreated", "ControlConnectionRemoved",
    "ControlDependencyCreated", "ControlDependencyRemoved", "ControlProgramChanged",
    "ControlStateChanged", "ControlExecutionStarted", "ControlExecutionCompleted",
    "ControlExecutionFailed",
})


def __getattr__(name: str) -> Any:
    """Lazily expose control events without creating an import cycle."""
    if name not in _CONTROL_EVENT_NAMES:
        raise AttributeError(name)
    from . import control_events
    value = getattr(control_events, name)
    globals()[name] = value
    return value


__all__ = [
    "ApplicationEvent", "ElementCreated", "ElementRemoved", "ElementUpdated",
    "TopologyChanged", "NetworkChanged", "SimpleWireConnectionCreated", "SimpleWireConnectionRemoved", "MeasurementChannelChanged", "InstrumentationWiringChanged", "DrawingRegisterChanged", "ProtectionChanged", "CTTransientModelChanged", "SLDPresentationChanged", "OperationCompleted",
    "ProtectionTripRequested",
    "ProjectLoaded", "ProjectSaved", "ProjectClosed", "ProjectTransitionFailed", "DraftChanged",
    "StudyCaseCreated", "StudyQueued", "StudyStarted", "StudyCompleted", "StudyFailed", "StudyCancelled", "ValidationChanged",
    "ControlComponentCreated", "ControlComponentUpdated", "ControlComponentRemoved",
    "ControlConnectionCreated", "ControlConnectionRemoved", "ControlDependencyCreated", "ControlDependencyRemoved",
    "ControlProgramChanged", "ControlStateChanged", "ControlExecutionStarted", "ControlExecutionCompleted",
    "ControlExecutionFailed",
]


@dataclass(frozen=True)
class DraftChanged(ApplicationEvent):
    """Semantic fact that Application-owned DraftNetwork authoring changed.

    This event never asserts a Core electrical mutation or topology change.
    """
    def __init__(self, *, operation: str, metadata: Mapping[str, Any] | None = None,
                 correlation_id: UUID | None = None, causation_id: UUID | None = None) -> None:
        payload = {"operation": operation}
        if metadata:
            payload.update(metadata)
        super().__init__("draft.changed", payload, correlation_id=correlation_id, causation_id=causation_id)


@dataclass(frozen=True)
class NetworkCommitted(ApplicationEvent):
    """Semantic completion boundary for one aggregate DraftNetwork commit."""
    def __init__(self, *, metadata: Mapping[str, Any] | None = None, correlation_id: UUID | None = None, causation_id: UUID | None = None) -> None:
        super().__init__("network.committed", dict(metadata or {}), correlation_id=correlation_id, causation_id=causation_id)
