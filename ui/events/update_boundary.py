# ============================================================
# File: ui/events/update_boundary.py
# GridForge V2 — UI Update Boundary
# ============================================================
"""Single Application-event ingress for UI projections."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from math import ceil
from threading import Lock, RLock, get_ident
from time import perf_counter

from core.application.event_bus import ApplicationEventBus
from core.application.events import ApplicationEvent
from ui.core.qt import QObject, Qt, Signal, Slot
from ui.projection.ui_projection_coordinator import UIProjectionCoordinator


@dataclass(frozen=True, slots=True)
class _QueuedEventEnvelope:
    envelope_id: int
    event: ApplicationEvent
    enqueued_at: float
    publisher_thread_id: int


class _QueuedApplicationEventBridge(QObject):
    """Deliver worker-published Application events on the Qt owner thread."""

    event_received = Signal(object)

    def __init__(self, receiver: Callable[[object], None]) -> None:
        super().__init__()
        self._receiver = receiver
        self.event_received.connect(self._deliver, Qt.ConnectionType.QueuedConnection)

    @Slot(object)
    def _deliver(self, event: object) -> None:
        self._receiver(event)


class UIUpdateBoundary:
    """Own the only ApplicationEventBus subscription used by UI projections."""

    def __init__(self, *, event_bus: ApplicationEventBus, projection_coordinator: UIProjectionCoordinator, queued: bool = False) -> None:
        if not isinstance(event_bus, ApplicationEventBus):
            raise TypeError("event_bus must be an ApplicationEventBus.")
        if not isinstance(projection_coordinator, UIProjectionCoordinator):
            raise TypeError("projection_coordinator must be a UIProjectionCoordinator.")
        self._event_bus = event_bus
        self._projection_coordinator = projection_coordinator
        self._subscribed = False
        self._disposing = False
        self._disposed = False
        self._lifecycle_lock = RLock()
        self._metrics_lock = Lock()
        self._received_count = 0
        self._delivered_count = 0
        self._dropped_count = 0
        self._pending_count = 0
        self._max_pending_count = 0
        self._received_by_event_type: dict[str, int] = {}
        # 50 fixed 100-ms buckets keep five-second event rates exact without
        # retaining one timestamp per event or imposing a sample-count ceiling.
        self._arrival_buckets: dict[int, int] = {}
        self._delivery_buckets: dict[int, int] = {}
        self._queue_wait_samples: deque[float] = deque(maxlen=512)
        self._delivery_duration_samples: deque[float] = deque(maxlen=512)
        self._last_event_type: str | None = None
        self._last_publisher_thread_id: int | None = None
        self._last_delivery_thread_id: int | None = None
        self._last_delivery_succeeded: bool | None = None
        self._next_envelope_id = 1
        self._queued_envelopes: dict[int, _QueuedEventEnvelope] = {}
        self._queued_bridge = (
            _QueuedApplicationEventBridge(self._deliver_queued) if queued else None
        )

    @staticmethod
    def _summarize_samples(samples: deque[float]) -> dict[str, float | int]:
        values = sorted(float(value) for value in samples)
        if not values:
            return {
                "count": 0,
                "last_ms": 0.0,
                "p50_ms": 0.0,
                "p95_ms": 0.0,
                "max_ms": 0.0,
            }

        def percentile(fraction: float) -> float:
            index = max(0, min(len(values) - 1, ceil(fraction * len(values)) - 1))
            return values[index] * 1000.0

        return {
            "count": len(values),
            "last_ms": float(samples[-1]) * 1000.0,
            "p50_ms": percentile(0.50),
            "p95_ms": percentile(0.95),
            "max_ms": values[-1] * 1000.0,
        }

    @staticmethod
    def _increment_rate_bucket(buckets: dict[int, int], timestamp: float) -> None:
        bucket = int(timestamp * 10.0)
        buckets[bucket] = buckets.get(bucket, 0) + 1
        oldest = bucket - 49
        for expired in tuple(buckets):
            if expired < oldest:
                buckets.pop(expired, None)

    @staticmethod
    def _recent_bucket_count(buckets: dict[int, int], timestamp: float) -> int:
        current = int(timestamp * 10.0)
        oldest = current - 49
        return sum(count for bucket, count in buckets.items() if oldest <= bucket <= current)

    @property
    def delivery_metrics(self) -> dict[str, object]:
        """Return bounded event-ingress, queue-wait and UI-delivery diagnostics."""
        now = perf_counter()
        with self._metrics_lock:
            received_recent = self._recent_bucket_count(self._arrival_buckets, now)
            delivered_recent = self._recent_bucket_count(self._delivery_buckets, now)
            return {
                "queued": self._queued_bridge is not None,
                "received_count": self._received_count,
                "delivered_count": self._delivered_count,
                "dropped_count": self._dropped_count,
                "pending_count": self._pending_count,
                "max_pending_count": self._max_pending_count,
                "received_last_5s": received_recent,
                "delivered_last_5s": delivered_recent,
                "received_rate_per_second_5s": received_recent / 5.0,
                "delivered_rate_per_second_5s": delivered_recent / 5.0,
                "received_by_event_type": dict(self._received_by_event_type),
                "last_event_type": self._last_event_type,
                "last_publisher_thread_id": self._last_publisher_thread_id,
                "last_delivery_thread_id": self._last_delivery_thread_id,
                "last_delivery_succeeded": self._last_delivery_succeeded,
                "queue_wait": self._summarize_samples(self._queue_wait_samples),
                "delivery": self._summarize_samples(self._delivery_duration_samples),
            }

    def _record_received(self, event: ApplicationEvent) -> None:
        event_type = type(event).__name__
        with self._metrics_lock:
            self._received_count += 1
            self._pending_count += 1
            self._max_pending_count = max(self._max_pending_count, self._pending_count)
            self._received_by_event_type[event_type] = (
                self._received_by_event_type.get(event_type, 0) + 1
            )
            self._increment_rate_bucket(self._arrival_buckets, perf_counter())
            self._last_event_type = event_type
            self._last_publisher_thread_id = get_ident()

    def _deliver_queued(self, value: object) -> None:
        if not isinstance(value, _QueuedEventEnvelope):
            raise TypeError("Queued UI event payload must be a _QueuedEventEnvelope.")
        with self._lifecycle_lock:
            if self._queued_envelopes.pop(value.envelope_id, None) is None:
                # dispose() already drained this envelope and its pending
                # metric; a late Qt delivery must not account it twice.
                return
        self._dispatch(
            value.event,
            enqueued_at=value.enqueued_at,
            publisher_thread_id=value.publisher_thread_id,
        )

    def _dispatch(
        self,
        event: ApplicationEvent,
        *,
        enqueued_at: float | None,
        publisher_thread_id: int,
    ) -> None:
        started = perf_counter()
        succeeded = False
        dropped = False
        try:
            # Serialize projection delivery against the transition into
            # disposal. Once disposal starts, no queued or direct callback
            # may enter the projection coordinator.
            with self._lifecycle_lock:
                if self._disposing or self._disposed:
                    dropped = True
                else:
                    self.handle(event)
                    succeeded = True
        finally:
            completed = perf_counter()
            with self._metrics_lock:
                self._pending_count = max(0, self._pending_count - 1)
                if dropped:
                    self._dropped_count += 1
                else:
                    self._delivered_count += 1
                    self._increment_rate_bucket(self._delivery_buckets, completed)
                    self._delivery_duration_samples.append(max(0.0, completed - started))
                if enqueued_at is not None:
                    self._queue_wait_samples.append(max(0.0, started - enqueued_at))
                self._last_publisher_thread_id = publisher_thread_id
                self._last_delivery_thread_id = get_ident()
                self._last_delivery_succeeded = succeeded

    @property
    def subscribed(self) -> bool:
        return self._subscribed

    @property
    def projection_coordinator(self) -> UIProjectionCoordinator:
        return self._projection_coordinator

    def subscribe(self) -> None:
        with self._lifecycle_lock:
            if self._disposing or self._disposed:
                raise RuntimeError("UIUpdateBoundary is disposing or has been disposed.")
            if self._subscribed:
                return
            # Record ownership before acquisition so partial success can be compensated.
            self._subscribed = True
            try:
                self._event_bus.subscribe(ApplicationEvent, self._on_event)
            except BaseException as subscribe_error:
                try:
                    self._event_bus.unsubscribe(ApplicationEvent, self._on_event)
                except BaseException as cleanup_error:
                    # Retain the possibly-live subscription for dispose() retry,
                    # including interruption-style failures from custom buses.
                    raise BaseExceptionGroup(
                        "UIUpdateBoundary subscription failed and rollback remains pending.",
                        [subscribe_error, cleanup_error],
                    ) from subscribe_error
                self._subscribed = False
                raise

    def unsubscribe(self) -> None:
        with self._lifecycle_lock:
            if not self._subscribed:
                return
            self._event_bus.unsubscribe(ApplicationEvent, self._on_event)
            self._subscribed = False

    def handle(self, event: ApplicationEvent) -> None:
        if not isinstance(event, ApplicationEvent):
            raise TypeError("event must be an ApplicationEvent.")
        with self._lifecycle_lock:
            if self._disposed or self._disposing:
                return
            self._projection_coordinator.handle(event)

    def _on_event(self, event: ApplicationEvent) -> None:
        if not isinstance(event, ApplicationEvent):
            raise TypeError("event must be an ApplicationEvent.")
        with self._lifecycle_lock:
            if self._disposing or self._disposed:
                return
            self._record_received(event)
            bridge = self._queued_bridge
            if bridge is not None:
                envelope = _QueuedEventEnvelope(
                    envelope_id=self._next_envelope_id,
                    event=event,
                    enqueued_at=perf_counter(),
                    publisher_thread_id=get_ident(),
                )
                self._next_envelope_id += 1
                self._queued_envelopes[envelope.envelope_id] = envelope
                # Serialize Qt posting with envelope allocation. Concurrent
                # publishers must not post a later envelope before an earlier
                # one after releasing this lock; the receiver uses Qt's queued
                # connection, so delivery itself remains on the owner thread.
                try:
                    bridge.event_received.emit(envelope)
                except BaseException:
                    self._queued_envelopes.pop(envelope.envelope_id, None)
                    with self._metrics_lock:
                        self._pending_count = max(0, self._pending_count - 1)
                        self._dropped_count += 1
                    raise
        if bridge is None:
            self._dispatch(
                event,
                enqueued_at=None,
                publisher_thread_id=get_ident(),
            )

    def dispose(self) -> None:
        """Stop ingress, suppress queued delivery, and dispose projections retryably."""
        with self._lifecycle_lock:
            if self._disposed:
                return
            self._disposing = True
            drained_envelopes = len(self._queued_envelopes)
            self._queued_envelopes.clear()
            if drained_envelopes:
                with self._metrics_lock:
                    self._pending_count = max(0, self._pending_count - drained_envelopes)
                    self._dropped_count += drained_envelopes
        # Unsubscription and coordinator disposal are intentionally separate:
        # if either fails, _disposing remains true and a later call retries
        # the unfinished owner without admitting more events.
        self.unsubscribe()
        self._projection_coordinator.dispose()
        with self._lifecycle_lock:
            self._disposed = True
            self._disposing = False


__all__ = ["UIUpdateBoundary"]
