from __future__ import annotations

from types import SimpleNamespace

from core.application.commands.control_commands import MoveLadderElement, RemoveControlComponent, RemoveLadderRung
from ui.control.control_workspace import ControlWorkspace
from ui.control.control_tool_palette import ControlToolDescriptor
from ui.control.ladder.ladder_interaction import LadderInteraction


class _Selection:
    def __init__(self):
        self.selected = {}
        self.events = []

    def select_single(self, identity, *, domain):
        self.selected[domain] = identity
        self.events.append(("select", domain, identity))

    def deselect(self, identity, *, domain):
        self.selected.pop(domain, None)
        self.events.append(("deselect", domain, identity))


CURRENT_ID = "11111111-1111-4111-8111-111111111111"


class _Canvas:
    def __init__(self):
        self.component = SimpleNamespace(object_id="component-1")
        self.connection = ("component-1", "OUT", "component-2", "IN")
        self.rung = SimpleNamespace(rung_id="rung-1")
        self.cleared = 0

    def component_at(self, x, y):
        return self.component if x == 1 else None

    def component_incarnation_identity(self, component_id):
        return CURRENT_ID if component_id == "component-1" else None

    def connection_at(self, x, y):
        return self.connection if x == 2 else None

    def connection_identity_exists(self, identity):
        return identity == self.connection

    def rung_at(self, y):
        return self.rung if y == 3 else None

    def clear_transient_preview(self):
        self.cleared += 1

    def clear_graphical_selection(self):
        pass


class _Application:
    def __init__(self):
        self.commands = []
        self.component = SimpleNamespace(
            component_id="component-1", component_instance_id=CURRENT_ID, rung_id="rung-1",
        )
        self.rungs = (
            SimpleNamespace(rung_id="rung-1", order=0, component_ids=("component-1",)),
            SimpleNamespace(rung_id="rung-2", order=1, component_ids=()),
        )

    def read_control(self):
        return SimpleNamespace(components=(self.component,), rungs=self.rungs)

    def execute(self, command):
        self.commands.append(command)
        return SimpleNamespace(success=True, message="removed")


def _interaction():
    application = _Application()
    canvas = _Canvas()
    selection = _Selection()
    events = []
    interaction = LadderInteraction(
        application=application,
        canvas=canvas,
        selection_manager=selection,
        on_rung_selected=lambda value: events.append(("rung", value)),
        on_component_selected=lambda value: events.append(("component", value)),
        on_connection_selected=lambda value: events.append(("connection", value)),
    )
    return interaction, application, canvas, selection, events


def test_ladder_selection_projects_component_connection_rung_and_empty_canvas():
    interaction, _application, _canvas, selection, events = _interaction()

    interaction.select_at(1, 1)
    assert interaction.selected_component_id == "component-1"
    assert interaction.selected_rung_id == "rung-1"
    assert selection.selected["control.component"] == ("component-1", CURRENT_ID)

    # Selecting the rung itself must retire the previously selected component.
    interaction.select_at(0, 3)
    assert interaction.selected_component_id is None
    assert interaction.selected_rung_id == "rung-1"
    assert "control.component" not in selection.selected

    interaction.select_at(1, 1)
    interaction.select_at(2, 1)
    assert interaction.selected_component_id is None
    assert interaction.selected_connection == (
        "component-1", "OUT", "component-2", "IN",
    )
    assert "control.component" not in selection.selected
    assert selection.selected["control.connection"] == (
        "component-1", "OUT", "component-2", "IN",
    )

    interaction.select_at(0, 3)
    assert interaction.selected_connection is None
    assert interaction.selected_rung_id == "rung-1"
    assert "control.connection" not in selection.selected

    interaction.select_at(0, 0)
    assert interaction.selected_component_id is None
    assert interaction.selected_rung_id is None
    assert interaction.selected_connection is None
    assert not selection.selected
    assert events[-3:] == [
        ("connection", None), ("rung", None), ("component", None),
    ]


def test_ladder_component_move_dispatches_expected_incarnation():
    interaction, application, _canvas, _selection, _events = _interaction()
    interaction.activate(ControlToolDescriptor(
        tool_id="component.move",
        display_name="Move Component",
        category="Edit",
        icon="",
        command_type="control.move_element",
    ))

    assert interaction.place(1, 1) is None
    result = interaction.place(8, 80)

    assert result.success
    assert len(application.commands) == 1
    command = application.commands[0]
    assert isinstance(command, MoveLadderElement)
    assert command.payload["component_id"] == "component-1"
    assert command.payload["component_instance_id"] == CURRENT_ID


def test_ladder_component_removal_dispatches_application_command_and_clears_tool_state():
    interaction, application, canvas, _selection, _events = _interaction()
    interaction.activate(ControlToolDescriptor(
        tool_id="component.remove",
        display_name="Remove Component",
        category="Edit",
        icon="",
        command_type="control.remove_component",
    ))

    result = interaction.place(1, 1)

    assert result.success
    assert len(application.commands) == 1
    command = application.commands[0]
    assert isinstance(command, RemoveControlComponent)
    assert command.payload["component_id"] == "component-1"
    assert command.payload["component_instance_id"] == CURRENT_ID
    assert interaction.active_tool is None
    assert canvas.cleared >= 2



class _WorkspaceHarness:
    def __init__(self, *, selected_rung, rungs):
        self.messages = []
        self.commands = []
        self.cleared = []
        self._interaction = SimpleNamespace(
            selected_rung_id=selected_rung,
            _select_rung=lambda value: self.cleared.append(value),
        )
        self._status = SimpleNamespace(set_status=self.messages.append)
        self._application = SimpleNamespace(
            read_control=lambda: SimpleNamespace(rungs=tuple(rungs)),
        )
        self._execute_control_command = self.commands.append


def test_workspace_rung_removal_revalidates_selection_before_application_dispatch():
    rung = SimpleNamespace(rung_id="rung-1")
    workspace = _WorkspaceHarness(selected_rung="rung-1", rungs=(rung,))

    ControlWorkspace._remove_rung(workspace)

    assert len(workspace.commands) == 1
    assert isinstance(workspace.commands[0], RemoveLadderRung)
    assert workspace.commands[0].payload["rung_id"] == "rung-1"
    assert workspace.cleared == []


def test_workspace_rung_removal_clears_stale_selection_without_dispatch():
    workspace = _WorkspaceHarness(selected_rung="rung-removed", rungs=())

    ControlWorkspace._remove_rung(workspace)

    assert workspace.commands == []
    assert workspace.cleared == [None]
    assert workspace.messages == [
        "The selected rung is no longer in the active project."
    ]

def test_stale_component_projection_preserves_existing_selection_and_callbacks():
    interaction, _application, canvas, selection, events = _interaction()
    interaction.select_at(1, 1)
    previous_events = list(events)
    previous_selection = dict(selection.selected)
    canvas.component_incarnation_identity = lambda _component_id: "replaced-instance"

    interaction.select_at(1, 1)

    assert interaction.selected_component_id == "component-1"
    assert interaction.selected_component_instance_id == CURRENT_ID
    assert selection.selected == previous_selection
    assert events == previous_events


def test_component_selection_without_active_project_preserves_existing_selection():
    interaction, application, _canvas, selection, events = _interaction()
    interaction.select_at(1, 1)
    previous_events = list(events)
    previous_selection = dict(selection.selected)
    application.read_control = lambda: (_ for _ in ()).throw(RuntimeError("closed"))

    interaction.select_at(1, 1)

    assert interaction.selected_component_id == "component-1"
    assert interaction.selected_component_instance_id == CURRENT_ID
    assert selection.selected == previous_selection
    assert events == previous_events

def test_control_workspace_ignores_delayed_selection_notification_after_project_switch():
    old_project_selection = {
        "control.component": (("component-old", "11111111-1111-4111-8111-111111111111"),)
    }
    current_project_selection = {
        "control.component": (("component-new", "22222222-2222-4222-8222-222222222222"),)
    }

    class _CurrentSelection:
        def snapshot_selection(self):
            return current_project_selection

    class _ApplicationMustNotBeRead:
        def read_control(self):
            raise AssertionError("stale notification must not inspect the newly active project")

    workspace = SimpleNamespace(
        _disposed=False,
        _selection_manager=_CurrentSelection(),
        _application=_ApplicationMustNotBeRead(),
    )

    ControlWorkspace._on_canonical_selection(workspace, old_project_selection)

    assert workspace._selection_manager.snapshot_selection() == current_project_selection


def test_disposed_control_workspace_ignores_late_selection_notification():
    workspace = SimpleNamespace(
        _disposed=True,
        _selection_manager=SimpleNamespace(
            snapshot_selection=lambda: {"control.component": ()}
        ),
        _application=SimpleNamespace(
            read_control=lambda: (_ for _ in ()).throw(
                AssertionError("disposed workspace must not process selection")
            )
        ),
    )

    ControlWorkspace._on_canonical_selection(workspace, {"control.component": ()})
