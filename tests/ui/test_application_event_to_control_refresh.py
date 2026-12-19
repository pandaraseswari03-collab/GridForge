from __future__ import annotations

from core.application.bootstrap import create_application
from core.application.commands.control_commands import AddControlComponent
from core.network.network import Network
from ui.canvas.control_canvas import ControlCanvas
from ui.events.control_update_coordinator import ControlUpdateCoordinator
from core.application.events import ApplicationEvent, ProjectClosed


def test_application_control_event_reaches_control_canvas_refresh_path():
    application = create_application(Network())
    canvas = ControlCanvas()
    refresh_calls = []

    coordinator = ControlUpdateCoordinator(
        application=application,
        canvas=canvas,
        canvas_refresh=lambda: refresh_calls.append(True),
    )
    application.event_bus.subscribe(ApplicationEvent, coordinator.refresh)

    result = application.execute(
        AddControlComponent(
            component_id="contact-1",
            component_type="normally_open_contact",
            rung_id="rung-1",
        )
    )

    assert result.success is True
    assert refresh_calls == [True]
    assert canvas.control_read_model is not None
    assert any(component.component_id == "contact-1" for component in canvas.control_read_model.components)

    coordinator.dispose()


def test_project_closed_resets_control_projection_after_lifecycle_generation_advances():
    application = create_application(Network())
    application.new_project("Control lifecycle test")
    canvas = ControlCanvas()
    project_resets = []
    runtime_resets = []
    refresh_calls = []
    coordinator = ControlUpdateCoordinator(
        application=application,
        canvas=canvas,
        canvas_refresh=lambda: refresh_calls.append(True),
        project_reset=lambda: project_resets.append(True),
        runtime_reset=lambda: runtime_resets.append(True),
    )
    application.event_bus.subscribe(ApplicationEvent, coordinator.refresh)
    coordinator.refresh_current()
    generation_before_close = application.project_lifecycle.activation_generation

    application.close_project(decision="discard")

    assert application.project_lifecycle.context is None
    assert application.project_lifecycle.activation_generation == generation_before_close + 1
    assert project_resets == [True]
    assert runtime_resets == [True]
    assert canvas.control_read_model is None
    assert refresh_calls[-1] is True
    coordinator.dispose()


def test_delayed_project_closed_does_not_reset_replacement_control_project():
    application = create_application(Network())
    old_context = application.new_project("Outgoing project")
    old_generation = application.project_lifecycle.activation_generation
    application.new_project("Replacement project", decision="discard")
    canvas = ControlCanvas()
    project_resets = []
    coordinator = ControlUpdateCoordinator(
        application=application,
        canvas=canvas,
        canvas_refresh=lambda: None,
        project_reset=lambda: project_resets.append(True),
    )
    coordinator.refresh_current()
    active_model = canvas.control_read_model

    coordinator.refresh(ProjectClosed(metadata={
        "project_id": old_context.project_id,
        "activation_generation": old_generation,
        "operation": "close",
    }))

    assert project_resets == []
    assert canvas.control_read_model is active_model
    coordinator.dispose()
