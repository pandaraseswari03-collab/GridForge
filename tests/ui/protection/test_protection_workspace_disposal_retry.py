from __future__ import annotations

from types import SimpleNamespace

from core.application.events import ProjectClosed, ProjectLoaded
from ui.protection.protection_workspace import ProtectionWorkspace


class _Signal:
    def __init__(self) -> None:
        self.callbacks: list[object] = []

    def disconnect(self, callback: object) -> None:
        if callback in self.callbacks:
            self.callbacks.remove(callback)


class _EventBus:
    def __init__(self) -> None:
        self.subscriptions: list[tuple[type, object]] = []
        self.fail_once: type | None = ProjectClosed

    def unsubscribe(self, event_type: type, callback: object) -> None:
        if event_type is self.fail_once:
            self.fail_once = None
            raise RuntimeError("transient event unsubscription failure")
        self.subscriptions.remove((event_type, callback))


def test_protection_workspace_retries_failed_observer_without_repeating_successful_cleanup() -> None:
    calls: dict[str, int] = {}

    def operation(name: str):
        def run() -> None:
            calls[name] = calls.get(name, 0) + 1
        return run

    workspace = object.__new__(ProtectionWorkspace)
    workspace._disposed = False
    workspace._dispose_pending_steps = None
    workspace._queued_study_event = _Signal()
    workspace._queued_application_event = _Signal()
    workspace._apply_queued_study_event = lambda _event: None
    workspace._apply_queued_application_event = lambda _event: None

    bus = _EventBus()
    callback = lambda _event: None
    bus.subscriptions = [(ProjectLoaded, callback), (ProjectClosed, callback)]
    workspace._application = SimpleNamespace(event_bus=bus)
    workspace._subscriptions = list(bus.subscriptions)

    navigator_unbind = operation("navigator_unbind")
    workspace._inspector = SimpleNamespace(
        bind_instrumentation_navigator=lambda navigator: navigator_unbind(),
        dispose=operation("inspector_dispose"),
    )
    workspace._explorer = SimpleNamespace(dispose=operation("explorer_dispose"))
    workspace._canvas = SimpleNamespace(dispose=operation("canvas_dispose"))
    workspace._status = SimpleNamespace(dispose=operation("status_dispose"))
    workspace._tcc_panel = SimpleNamespace(dispose=operation("tcc_dispose"))
    workspace._interaction = SimpleNamespace(dispose=operation("interaction_dispose"))
    workspace._state_machine = SimpleNamespace(cancel=operation("state_machine_cancel"))

    try:
        workspace.dispose()
    except BaseExceptionGroup as exc:
        assert "failed cleanup steps remain retryable" in str(exc)
    else:
        raise AssertionError("Expected first event unsubscription to fail")

    assert workspace._disposed is True
    assert bus.subscriptions == [(ProjectClosed, callback)]
    assert workspace._subscriptions == [(ProjectClosed, callback)]
    assert [label for label, _operation in workspace._dispose_pending_steps] == [
        "Application event subscription ProjectClosed"
    ]
    first_pass = dict(calls)

    workspace.dispose()

    assert bus.subscriptions == []
    assert workspace._subscriptions == []
    assert workspace._dispose_pending_steps == []
    assert all(value == 1 for value in calls.values())
    assert first_pass == calls

def _protection_workspace_for_close_event(lifecycle):
    from threading import Lock, get_ident

    calls = []
    workspace = object.__new__(ProtectionWorkspace)
    workspace._disposed = False
    workspace._owner_thread_id = get_ident()
    workspace._application = SimpleNamespace(project_lifecycle=lifecycle)
    workspace._study_event_lock = Lock()
    workspace._study_event_sequences = {}
    workspace._applied_study_event_sequences = {}
    workspace._coordination_study = SimpleNamespace(
        clear_in_progress=lambda: calls.append("clear_studies")
    )
    workspace._interaction = SimpleNamespace(cancel=lambda: calls.append("cancel_interaction"))
    workspace._presentation = SimpleNamespace(clear=lambda: calls.append("clear_presentation"))
    workspace._selection_manager = SimpleNamespace(
        PROTECTION="protection",
        clear=lambda **kwargs: calls.append(("clear_selection", kwargs)),
    )
    workspace.refresh = lambda: calls.append("refresh")
    return workspace, calls


def test_protection_workspace_ignores_delayed_project_closed_after_new_activation():
    lifecycle = SimpleNamespace(
        state="ACTIVE",
        has_project=True,
        context=SimpleNamespace(project_id="new-project"),
        activation_generation=3,
    )
    workspace, calls = _protection_workspace_for_close_event(lifecycle)

    workspace._apply_application_event(
        ProjectClosed(metadata={"project_id": "old-project", "activation_generation": 1})
    )

    assert calls == []


def test_protection_workspace_accepts_close_for_immediately_preceding_activation_on_queued_path():
    lifecycle = SimpleNamespace(
        state="NO_PROJECT",
        has_project=False,
        context=None,
        activation_generation=2,
    )
    workspace, calls = _protection_workspace_for_close_event(lifecycle)
    event = ProjectClosed(
        metadata={"project_id": "closed-project", "activation_generation": 1}
    )

    workspace._apply_queued_application_event((event, None, 2))

    assert calls == [
        "clear_studies",
        "cancel_interaction",
        "clear_presentation",
        ("clear_selection", {"domain": "protection"}),
        "refresh",
    ]
