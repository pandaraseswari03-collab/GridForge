from __future__ import annotations

from core.application.bootstrap import create_application
from core.application.commands.control_commands import AddLadderRung
from core.application.events import ApplicationEvent
from core.network.network import Network
from ui.canvas.control_canvas import ControlCanvas
from ui.control.control_tool_palette import ControlToolRegistry
from ui.control.ladder.ladder_geometry import LadderGeometryPolicy
from ui.control.ladder.ladder_interaction import LadderInteraction
from ui.events.control_update_coordinator import ControlUpdateCoordinator
from ui.items.control_items import ControlLogicItem


_PALETTE_COMPONENT_TYPES = (
    "normally_open_contact", "normally_closed_contact", "coil", "set_coil",
    "reset_coil", "ton_timer", "tof_timer", "tp_timer", "latch", "sr_latch",
    "rs_latch", "and_gate", "or_gate", "not_gate", "xor_gate", "interlock",
    "undervoltage_comparator",
)


def test_palette_components_place_through_application_and_project_exact_canvas_identity(qapp):
    application = create_application(Network())
    canvas = ControlCanvas()
    coordinator = ControlUpdateCoordinator(
        application=application, canvas=canvas, canvas_refresh=lambda: None,
    )
    application.event_bus.subscribe(ApplicationEvent, coordinator.refresh)
    assert application.execute(AddLadderRung(rung_id="rung-palette", order=0)).success

    registry = ControlToolRegistry.create_default(application=application)
    descriptors = {
        descriptor.component_type: descriptor
        for descriptor in registry.descriptors()
        if descriptor.component_type is not None
    }
    assert set(_PALETTE_COMPONENT_TYPES).issubset(descriptors)

    interaction = LadderInteraction(application=application, canvas=canvas)
    rung_y = LadderGeometryPolicy.rung_y(0)
    for position, component_type in enumerate(_PALETTE_COMPONENT_TYPES):
        interaction.activate(descriptors[component_type])
        result = interaction.place(LadderGeometryPolicy.component_x(position), rung_y)
        assert result is not None and result.success
        component = next(
            item for item in application.read_control().components
            if item.component_type == component_type
        )
        projected = next(
            item for item in canvas.items()
            if isinstance(item, ControlLogicItem)
            and str(item.object_id) == str(component.component_id)
        )
        assert projected.component_type == component_type
    coordinator.dispose()


def test_timer_and_latch_semantic_previews_preserve_variant_identity(qapp):
    canvas = ControlCanvas()
    for component_type in ("ton_timer", "tof_timer", "tp_timer", "sr_latch", "rs_latch"):
        canvas.create_semantic_preview(component_type)
        assert canvas._preview_item is not None
        assert canvas._preview_item.component_type == component_type



def test_semantic_preview_fails_closed_for_unknown_and_non_palette_capabilities():
    canvas = ControlCanvas()

    assert canvas.create_semantic_preview("unknown_control_component") is False
    assert canvas._preview_item is None

    assert canvas.create_semantic_preview("timer") is False
    assert canvas._preview_item is None


def test_semantic_preview_uses_capability_presentation_for_concrete_variants():
    canvas = ControlCanvas()

    for component_type in ("ton_timer", "tof_timer", "tp_timer", "sr_latch", "rs_latch"):
        assert canvas.create_semantic_preview(component_type) is True
        assert canvas._preview_item is not None
        assert canvas._preview_item.component_type == component_type
