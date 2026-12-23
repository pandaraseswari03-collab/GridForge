"""Core regressions for typed Control signal topology."""

import pytest

from core.control.logic.coils import LogicCoil
from core.control.logic.engine import LogicConnectionError, LogicEngine


def _engine():
    return LogicEngine([LogicCoil("source"), LogicCoil("target")])


@pytest.mark.parametrize(
    ("source_component", "source_output", "target_component", "target_input"),
    [
        ("source", "MISSING", "target", "IN"),
        ("source", "OUT", "target", "MISSING"),
    ],
)
def test_connection_rejects_unknown_typed_ports(
    source_component, source_output, target_component, target_input
):
    engine = _engine()

    with pytest.raises(LogicConnectionError):
        engine.connect(
            source_component=source_component,
            source_output=source_output,
            target_component=target_component,
            target_input=target_input,
        )


def test_disconnect_keeps_independent_explicit_execution_dependency():
    engine = _engine()
    engine.add_dependency("source", "target")
    connection = engine.connect(
        source_component="source",
        source_output="OUT",
        target_component="target",
        target_input="IN",
    )

    assert connection in engine.connections()
    assert engine.disconnect(
        source_component="source",
        source_output="OUT",
        target_component="target",
        target_input="IN",
    )

    assert engine.connections() == ()
    assert engine.explicit_dependencies()
    assert engine.explicit_dependencies()[0].source_component == "source"
    assert engine.explicit_dependencies()[0].target_component == "target"

def test_connection_rejects_boolean_output_for_numeric_comparator_input():
    from core.control.logic.comparators import UndervoltageComparator

    engine = LogicEngine([
        LogicCoil("boolean-source"),
        UndervoltageComparator("numeric-target", pickup=110.0, pickup_unit="V"),
    ])

    with pytest.raises(LogicConnectionError, match="cannot feed"):
        engine.connect(
            source_component="boolean-source",
            source_output="OUT",
            target_component="numeric-target",
            target_input="VALUE",
        )
