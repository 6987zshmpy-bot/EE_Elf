"""Tests for eda_cdm.net."""

import pytest
from eda_cdm.net import Net, NetRole, PinRef
from pydantic import ValidationError


def test_pinref_minimal() -> None:
    ref = PinRef(refdes="U1", pin="VDD")
    assert ref.refdes == "U1"
    assert ref.pin == "VDD"


def test_pinref_equality() -> None:
    a = PinRef(refdes="U1", pin="VDD")
    b = PinRef(refdes="U1", pin="VDD")
    assert a == b


def test_net_minimal() -> None:
    net = Net(name="3V3")
    assert net.name == "3V3"
    assert net.role is NetRole.SIGNAL
    assert net.voltage_nominal is None
    assert net.pins == ()


def test_net_with_pins() -> None:
    net = Net(
        name="3V3",
        role=NetRole.POWER,
        voltage_nominal=3.3,
        pins=(PinRef(refdes="U1", pin="VDD"), PinRef(refdes="C1", pin="1")),
    )
    assert net.role is NetRole.POWER
    assert net.voltage_nominal == pytest.approx(3.3)
    assert len(net.pins) == 2


def test_net_pins_immutable() -> None:
    net = Net(name="3V3")
    with pytest.raises(ValidationError):
        net.pins = (PinRef(refdes="U1", pin="VDD"),)  # type: ignore[misc]


def test_netrole_values() -> None:
    assert NetRole.POWER.value == "power"
    assert NetRole.GROUND.value == "ground"
    assert NetRole.SIGNAL.value == "signal"
