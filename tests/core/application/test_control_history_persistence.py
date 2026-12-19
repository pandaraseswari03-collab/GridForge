"""Application-level Control history, rollback and persistence regressions."""
from __future__ import annotations

import pytest

from core.application.bootstrap import create_application
from core.application.commands.control_commands import (
    AddControlActionBinding, AddControlComponent, AddControlInterlock,
    AddDynamicControlAssociation, AddLadderRung, AddLogicDependency,
    ConnectControlSignals, DisconnectControlSignals, MoveLadderElement,
    MoveLadderRung, RemoveControlActionBinding, RemoveControlComponent,
    RemoveControlInterlock, RemoveDynamicControlAssociation, RemoveLadderRung,
    RemoveLogicDependency, SetControlSignalMapping, SetLadderRungEnabled,
    UpdateControlActionBinding, UpdateControlComponent,
)
from core.application.control_signal_mapping import (
    ControlSignalBinding, ControlSignalDestination, ControlSignalMapping,
    ControlSignalSource,
)
from core.application.errors import ExecutionError
from core.application.services.control_service import ControlApplicationService
from core.application.transaction import Transaction
from core.control.configuration import ControlConfiguration
from core.network.network import Network


def app():
    value = create_application(Network())
    value.clear_history()
    return value


def run(application, command):
    result = application.execute(command)
    assert result.success is True
    return result


def undo_count(application):
    return len(application._command_manager.undo_commands(
        scope_key=application._history_scope_key("project")
    ))


def component(application, component_id):
    return next(x for x in application.read_control().components if x.component_id == component_id)


def connections(application):
    return tuple((x.source_component, x.source_output, x.target_component, x.target_input)
                 for x in application.read_control().connections)


def dependency_pairs(application):
    return {
        (x.source_component, x.target_component)
        for x in application.read_control().dependencies
    }


def action_mapping():
    return ControlSignalMapping(bindings=(ControlSignalBinding(
        source=ControlSignalSource("core", "breaker", "BRK-001", "closed", bool),
        destination=ControlSignalDestination("binding-001", "contact-002", "IN"),
    ),))


def add_action_contract(application):
    run(application, AddControlComponent(component_id="contact-001", component_type="normally_open_contact", rung_id="rung-001"))
    run(application, AddControlComponent(component_id="contact-002", component_type="normally_open_contact", rung_id="rung-001"))
    source = component(application, "contact-001")
    run(application, AddControlInterlock(configuration={
        "interlock_id": "interlock-001", "required_inputs": ["contact-001"],
        "metadata": {
            "source_component_id": source.component_id,
            "source_component_instance_id": source.component_instance_id,
        },
    }))
    run(application, AddControlActionBinding(binding={
        "control_id": "binding-001", "source_component": "contact-001",
        "source_output": "OUT", "target_equipment_id": "BRK-001",
        "target_equipment_type": "breaker", "action_type": "trip",
        "reason": "Control regression", "interlock_id": "interlock-001",
    }))


def association():
    return {
        "association_id": "association-001", "machine_id": "machine-001",
        "controller_id": "controller-001", "controller_type": "plc",
        "plugin_id": "test.plugin", "plugin_version": "1.0",
        "parameters": {"gain": 2.0}, "input_mappings": {"speed": "machine.speed"},
        "output_mappings": {"torque": "machine.torque"},
        "initialization_policy": "operating_point", "schema_version": 1,
    }


def test_rung_history_scope_and_inverse_operations():
    application = app()
    run(application, AddControlComponent(component_id="contact-001", component_type="normally_open_contact", rung_id="rung-001"))
    assert undo_count(application) == 1  # auto-created rung and component are one user operation
    assert application.can_undo_project() is True
    assert application.can_undo() is False
    assert application.undo_project().success is True
    assert application.read_control().rungs == ()
    assert application.redo_project().success is True

    run(application, AddLadderRung(rung_id="rung-002", order=1))
    run(application, AddLadderRung(rung_id="rung-003", order=2))
    run(application, MoveLadderRung(rung_id="rung-003", order=0))
    assert tuple(x.rung_id for x in application.read_control().rungs) == ("rung-003", "rung-001", "rung-002")
    assert application.undo_project().success is True
    assert tuple(x.rung_id for x in application.read_control().rungs) == ("rung-001", "rung-002", "rung-003")
    assert application.redo_project().success is True

    run(application, SetLadderRungEnabled(rung_id="rung-001", enabled=False))
    assert next(x for x in application.read_control().rungs if x.rung_id == "rung-001").enabled is False
    assert application.undo_project().success is True
    assert next(x for x in application.read_control().rungs if x.rung_id == "rung-001").enabled is True
    assert application.redo_project().success is True

    run(application, RemoveLadderRung(rung_id="rung-002"))
    assert "rung-002" not in {x.rung_id for x in application.read_control().rungs}
    assert application.undo_project().success is True
    assert "rung-002" in {x.rung_id for x in application.read_control().rungs}
    assert application.redo_project().success is True


def test_component_configuration_movement_connections_and_dependencies():
    application = app()
    run(application, AddControlComponent(component_id="contact-001", component_type="normally_open_contact", rung_id="rung-001", position=0))
    run(application, AddControlComponent(component_id="coil-001", component_type="coil", rung_id="rung-001", position=1))
    run(application, AddLadderRung(rung_id="rung-002", order=1))
    identity = ("contact-001", "OUT", "coil-001", "IN")
    run(application, ConnectControlSignals(source_component=identity[0], source_output=identity[1], target_component=identity[2], target_input=identity[3]))
    assert connections(application) == (identity,)

    run(application, DisconnectControlSignals(source_component=identity[0], source_output=identity[1], target_component=identity[2], target_input=identity[3]))
    assert connections(application) == ()
    assert application.undo_project().success is True
    assert connections(application) == (identity,)
    assert application.redo_project().success is True
    assert application.undo_project().success is True

    run(application, MoveLadderElement(component_id="contact-001", rung_id="rung-001", position=1))
    assert component(application, "contact-001").position == 1
    assert application.undo_project().success is True
    assert component(application, "contact-001").position == 0
    assert application.redo_project().success is True
    assert application.undo_project().success is True

    run(application, MoveLadderElement(component_id="contact-001", rung_id="rung-002", position=0))
    assert component(application, "contact-001").rung_id == "rung-002"
    assert connections(application) == (identity,)
    assert application.undo_project().success is True
    assert component(application, "contact-001").rung_id == "rung-001"
    assert application.redo_project().success is True

    run(application, AddControlComponent(component_id="timer-001", component_type="timer", rung_id="rung-002", configuration={"preset": 1.0, "mode": "ton"}))
    run(application, UpdateControlComponent(component_id="timer-001", component_type="timer", configuration={"preset": 3.5, "mode": "ton"}))
    assert component(application, "timer-001").configuration["preset"] == 3.5
    assert application.undo_project().success is True
    assert component(application, "timer-001").configuration["preset"] == 1.0
    assert application.redo_project().success is True

    run(application, RemoveControlComponent(component_id="contact-001"))
    assert connections(application) == ()
    assert application.undo_project().success is True
    assert connections(application) == (identity,)
    assert application.redo_project().success is True
    assert application.undo_project().success is True

    run(application, AddControlComponent(component_id="contact-002", component_type="normally_open_contact", rung_id="rung-001"))
    run(application, AddLogicDependency(source_component="contact-002", target_component="coil-001"))
    dependency = ("contact-002", "coil-001")
    assert dependency in dependency_pairs(application)
    assert application.undo_project().success is True
    assert dependency not in dependency_pairs(application)
    assert application.redo_project().success is True
    run(application, RemoveLogicDependency(source_component="contact-002", target_component="coil-001"))
    assert dependency not in dependency_pairs(application)
    assert application.undo_project().success is True
    assert dependency in dependency_pairs(application)
    assert application.redo_project().success is True
    assert dependency not in dependency_pairs(application)


def test_action_interlock_association_and_signal_mapping_history_and_guards():
    application = app()
    add_action_contract(application)
    assert len(application._control_service.configuration.action_bindings) == 1
    assert len(application._control_service.configuration.interlocks) == 1
    assert application.undo_project().success is True
    assert application._control_service.configuration.action_bindings == ()
    assert application.undo_project().success is True
    assert application._control_service.configuration.interlocks == ()
    assert application.redo_project().success is True
    assert len(application._control_service.configuration.interlocks) == 1
    assert application.redo_project().success is True
    assert len(application._control_service.configuration.action_bindings) == 1
    mapping = action_mapping()
    run(application, SetControlSignalMapping(mapping=mapping.to_dict()))
    assert application.control_signal_mapping == mapping
    assert application.undo_project().success is True
    assert application.control_signal_mapping is None
    assert application.redo_project().success is True

    run(application, AddDynamicControlAssociation(association=association()))
    assert application.undo_project().success is True
    assert application._control_service.configuration.dynamic_control_associations == ()
    assert application.redo_project().success is True
    run(application, RemoveDynamicControlAssociation(association_id="association-001"))
    assert application.undo_project().success is True
    assert application._control_service.configuration.dynamic_control_associations[0].association_id == "association-001"
    assert application.redo_project().success is True

    count = undo_count(application)
    config_before = application._control_service.configuration.to_dict()
    mapping_before = application.control_signal_mapping.to_dict()
    with pytest.raises(ExecutionError):
        application.execute(RemoveControlComponent(component_id="contact-002"))
    assert undo_count(application) == count
    assert application._control_service.configuration.to_dict() == config_before
    assert application.control_signal_mapping.to_dict() == mapping_before

    with pytest.raises(ExecutionError):
        application.execute(RemoveControlActionBinding(binding_id="binding-001"))
    assert undo_count(application) == count
    assert application._control_service.configuration.to_dict() == config_before
    assert application.control_signal_mapping.to_dict() == mapping_before

    with pytest.raises(ExecutionError):
        application.execute(UpdateControlComponent(component_id="contact-002", component_type="and_gate", configuration={}))
    assert undo_count(application) == count
    assert component(application, "contact-002").component_type == "normally_open_contact"

    run(application, SetControlSignalMapping(mapping=ControlSignalMapping().to_dict()))
    assert application.undo_project().success is True
    assert application.control_signal_mapping.to_dict() == mapping_before
    assert application.redo_project().success is True
    run(application, RemoveControlActionBinding(binding_id="binding-001"))
    assert application.undo_project().success is True
    assert application.redo_project().success is True
    run(application, RemoveControlInterlock(interlock_id="interlock-001"))
    assert application.undo_project().success is True
    assert application._control_service.configuration.interlocks[0].interlock_id == "interlock-001"
    assert application.redo_project().success is True


def test_control_save_reopen_preserves_complete_engineering_state(tmp_path):
    application = app()
    add_action_contract(application)
    run(application, AddControlComponent(component_id="coil-001", component_type="coil", rung_id="rung-001", position=2))
    run(application, ConnectControlSignals(source_component="contact-001", source_output="OUT", target_component="coil-001", target_input="IN"))
    run(application, AddLogicDependency(source_component="contact-002", target_component="coil-001"))
    run(application, AddLadderRung(rung_id="rung-002", order=1))
    run(application, MoveLadderRung(rung_id="rung-002", order=0))
    run(application, SetLadderRungEnabled(rung_id="rung-001", enabled=False))
    run(application, SetControlSignalMapping(mapping=action_mapping().to_dict()))
    run(application, AddDynamicControlAssociation(association=association()))

    expected_config = application._control_service.configuration.to_dict()
    expected_mapping = application.control_signal_mapping.to_dict()
    path = tmp_path / "control-engineering.gridforge"
    application.save_project_as(str(path))
    assert application.is_dirty is False
    application.close_project()
    application.open_project(str(path))
    assert application._control_service.configuration.to_dict() == expected_config
    assert application.control_signal_mapping.to_dict() == expected_mapping
    assert application.is_dirty is False
    assert application.can_undo_project() is False
    assert connections(application) == (("contact-001", "OUT", "coil-001", "IN"),)


def test_rejected_commands_and_transaction_rollback_preserve_state_and_history():
    application = app()
    run(application, AddControlComponent(component_id="contact-001", component_type="normally_open_contact", rung_id="rung-001"))
    before = application._control_service.configuration.to_dict()
    count = undo_count(application)
    dirty = application.is_dirty

    with pytest.raises(ExecutionError):
        application.execute(RemoveLadderRung(rung_id="rung-001"))
    assert application._control_service.configuration.to_dict() == before
    assert undo_count(application) == count
    assert application.is_dirty is dirty

    with pytest.raises(ExecutionError):
        application.execute(AddControlComponent(component_id="invalid-001", component_type="not-a-component", rung_id="temporary-rung"))
    assert application._control_service.configuration.to_dict() == before
    assert undo_count(application) == count
    assert application.is_dirty is dirty

    service = ControlApplicationService(ControlConfiguration.empty("transaction-project"))
    transaction = Transaction()
    service.add_component(transaction, component_id="tx-contact", component_type="normally_open_contact", rung_id="tx-rung")
    with pytest.raises(Exception):
        service.add_component(transaction, component_id="tx-contact", component_type="normally_open_contact", rung_id="tx-rung")
    transaction.rollback()
    assert service.read().rungs == ()
    assert service.read().components == ()


def test_action_binding_update_preserves_identity_and_supports_undo_redo():
    application = app()
    add_action_contract(application)
    original = application.read_control().action_bindings[0]
    original_identity = (
        original.control_id,
        original.source_component_id,
        original.source_component_instance_id,
    )
    component_model = component(application, "contact-001")

    run(application, UpdateControlActionBinding(
        binding_id=original.control_id,
        source_component_instance_id=component_model.component_instance_id,
        changes={"reason": "Updated operator rationale"},
    ))

    updated = application.read_control().action_bindings[0]
    assert (
        updated.control_id,
        updated.source_component_id,
        updated.source_component_instance_id,
    ) == original_identity
    assert updated.reason == "Updated operator rationale"

    assert application.undo_project().success is True
    restored = application.read_control().action_bindings[0]
    assert (
        restored.control_id,
        restored.source_component_id,
        restored.source_component_instance_id,
    ) == original_identity
    assert restored.reason == original.reason

    assert application.redo_project().success is True
    redone = application.read_control().action_bindings[0]
    assert (
        redone.control_id,
        redone.source_component_id,
        redone.source_component_instance_id,
    ) == original_identity
    assert redone.reason == "Updated operator rationale"


def test_action_binding_update_rejects_unknown_fields_without_mutation_or_history():
    application = app()
    add_action_contract(application)
    original = application._control_service.configuration.action_bindings
    before_count = undo_count(application)
    component_model = component(application, "contact-001")

    with pytest.raises(ExecutionError):
        application.execute(UpdateControlActionBinding(
            binding_id="binding-001",
            source_component_instance_id=component_model.component_instance_id,
            changes={"source_component": "contact-002"},
        ))

    assert application._control_service.configuration.action_bindings == original
    assert undo_count(application) == before_count


def test_action_binding_update_rejects_stale_component_incarnation_without_history_change():
    application = app()
    add_action_contract(application)
    original = application._control_service.configuration.action_bindings
    before_count = undo_count(application)

    with pytest.raises(ExecutionError):
        application.execute(UpdateControlActionBinding(
            binding_id="binding-001",
            source_component_instance_id="22222222-2222-4222-8222-222222222222",
            changes={"reason": "Must not be applied to a replaced component"},
        ))

    assert application._control_service.configuration.action_bindings == original
    assert undo_count(application) == before_count



def test_action_binding_update_rejects_invalid_field_types_without_mutation_or_history():
    application = app()
    add_action_contract(application)
    original = application._control_service.configuration.action_bindings
    before_count = undo_count(application)
    source = component(application, "contact-001")

    with pytest.raises(ExecutionError):
        application.execute(UpdateControlActionBinding(
            binding_id="binding-001",
            source_component_instance_id=source.component_instance_id,
            changes={"target_equipment_id": 42},
        ))

    assert application._control_service.configuration.action_bindings == original
    assert undo_count(application) == before_count


def test_action_binding_update_rejects_interlock_owned_by_another_component():
    application = app()
    add_action_contract(application)
    source = component(application, "contact-002")
    run(application, AddControlInterlock(configuration={
        "interlock_id": "foreign-interlock", "required_inputs": ["IN"],
        "metadata": {
            "source_component_id": source.component_id,
            "source_component_instance_id": source.component_instance_id,
        },
    }))
    original = application._control_service.configuration.action_bindings
    before_count = undo_count(application)
    binding_source = component(application, "contact-001")

    with pytest.raises(ExecutionError):
        application.execute(UpdateControlActionBinding(
            binding_id="binding-001",
            source_component_instance_id=binding_source.component_instance_id,
            changes={"interlock_id": "foreign-interlock"},
        ))

    assert application._control_service.configuration.action_bindings == original
    assert undo_count(application) == before_count
