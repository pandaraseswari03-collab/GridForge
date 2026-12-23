from __future__ import annotations

from unittest.mock import Mock

import pytest

from core.application.commands.control_commands import UpdateControlComponent
from core.application.services.control_service import ControlApplicationService
from core.control.component_capabilities import create_control_component
from core.control.configuration import ControlConfiguration
from core.control.logic import LadderProgram


CURRENT_ID = "11111111-1111-4111-8111-111111111111"
STALE_ID = "22222222-2222-4222-8222-222222222222"


def _service():
    program = LadderProgram("control")
    program.add_rung("R-1")
    program.add_component(
        create_control_component("coil", "C-1", {}),
        rung_id="R-1",
        component_instance_id=CURRENT_ID,
    )
    return ControlApplicationService(
        ControlConfiguration(project_id="PROJECT-1", program=program)
    )


def test_update_control_component_command_carries_expected_incarnation():
    command = UpdateControlComponent(
        component_id="C-1",
        component_type="coil",
        configuration={},
        component_instance_id=CURRENT_ID,
    )

    assert command.payload["component_instance_id"] == CURRENT_ID


def test_update_control_component_command_requires_expected_incarnation():
    with pytest.raises(TypeError, match="component_instance_id"):
        UpdateControlComponent(
            component_id="C-1",
            component_type="coil",
            configuration={},
        )


def test_application_rejects_configuration_update_without_expected_incarnation():
    service = _service()

    with pytest.raises(ValueError, match="requires the expected incarnation identity"):
        service.update_component(
            Mock(),
            component_id="C-1",
            component_type="coil",
            configuration={},
        )


def test_application_rejects_configuration_update_for_replaced_component():
    service = _service()

    with pytest.raises(ValueError, match="Stale Control component reference"):
        service.update_component(
            Mock(),
            component_id="C-1",
            component_type="coil",
            configuration={},
            component_instance_id=STALE_ID,
        )


def test_application_rejects_interlock_creation_from_replaced_component():
    service = _service()

    with pytest.raises(ValueError, match="Stale Control interlock source"):
        service.add_interlock(
            Mock(),
            configuration={
                "interlock_id": "I-1",
                "required_inputs": ["IN"],
                "metadata": {
                    "source_component_id": "C-1",
                    "source_component_instance_id": STALE_ID,
                },
            },
        )


def test_application_rejects_interlock_removal_from_replaced_component():
    service = _service()
    service.add_interlock(
        Mock(),
        configuration={
            "interlock_id": "I-1",
            "required_inputs": ["IN"],
            "metadata": {
                "source_component_id": "C-1",
                "source_component_instance_id": CURRENT_ID,
            },
        },
    )

    with pytest.raises(ValueError, match="Stale Control interlock selection"):
        service.remove_interlock(
            Mock(),
            interlock_id="I-1",
            source_component_id="C-1",
            source_component_instance_id=STALE_ID,
        )
