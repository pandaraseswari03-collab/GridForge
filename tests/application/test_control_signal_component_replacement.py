"""Application regressions for Control component replacement identity."""

from core.application.services.control_service import ControlApplicationService
from core.control.configuration import ControlConfiguration
from core.control.logic.coils import LogicCoil
from core.control.logic.contacts import NormallyOpenContact
from core.control.logic.ladder import LadderProgram


class _UndoJournal:
    def __init__(self):
        self.callbacks = []

    def record_undo(self, callback):
        self.callbacks.append(callback)


def _service_with_contact_source():
    program = LadderProgram("control-replacement")
    program.add_rung("rung-1")
    program.add_component(NormallyOpenContact("source"), rung_id="rung-1")
    program.add_component(LogicCoil("target"), rung_id="rung-1")
    service = ControlApplicationService(
        ControlConfiguration(
            project_id="PROJECT-CTL-06-REPLACEMENT",
            program=program,
        )
    )
    service.program.engine.connect(
        source_component="source",
        source_output="OUT",
        target_component="target",
        target_input="IN",
    )
    return service


def test_compatible_component_replacement_preserves_identity_and_connection():
    service = _service_with_contact_source()
    original = service.program.engine.get("source")
    transaction = _UndoJournal()

    result = service.update_component(
        transaction,
        component_id="source",
        component_type="normally_closed_contact",
        configuration={"contact_type": "normally_closed"},
        component_instance_id=service.program.engine.component_instance_id("source"),
    )

    replacement = service.program.engine.get("source")
    assert result.success
    assert replacement is result.value
    assert replacement is not original
    assert replacement.component_id == original.component_id
    assert replacement.component_type == "normally_closed_contact"
    assert service.program.connections()[0].source_component == "source"
    assert service.program.connections()[0].source_output == "OUT"
    assert len(transaction.callbacks) == 1

    transaction.callbacks[0]()
    restored = service.program.engine.get("source")
    assert restored is original
    assert restored.component_type == "normally_open_contact"
    assert service.program.connections()[0].source_output == "OUT"


def test_incompatible_component_replacement_rolls_back_identity_and_topology():
    service = _service_with_contact_source()
    original = service.program.engine.get("source")
    original_connections = service.program.connections()
    transaction = _UndoJournal()

    try:
        service.update_component(
            transaction,
            component_id="source",
            component_type="undervoltage_comparator",
            configuration={"pickup": 110.0, "pickup_unit": "V"},
            component_instance_id=service.program.engine.component_instance_id("source"),
        )
    except Exception as exc:
        assert "OUT" in str(exc) or "connection" in str(exc).lower()
    else:
        raise AssertionError("replacement with a removed connected port was accepted")

    assert service.program.engine.get("source") is original
    assert original.component_type == "normally_open_contact"
    assert service.program.connections() == original_connections
    assert transaction.callbacks == []
