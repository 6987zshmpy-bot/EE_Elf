"""Tests for eda_cdm.component."""

import pytest
from eda_cdm.component import Component, Pin
from pydantic import ValidationError


def test_pin_minimal() -> None:
    pin = Pin(name="VDD", net="3V3")
    assert pin.name == "VDD"
    assert pin.net == "3V3"
    assert pin.pad is None


def test_pin_with_pad() -> None:
    pin = Pin(name="VDD", net="3V3", pad="A1")
    assert pin.pad == "A1"


def test_pin_is_frozen() -> None:
    pin = Pin(name="VDD", net="3V3")
    with pytest.raises(ValidationError):
        pin.name = "GND"  # type: ignore[misc]


def test_component_minimal() -> None:
    comp = Component(refdes="U1", package="QFN48")
    assert comp.refdes == "U1"
    assert comp.package == "QFN48"
    assert comp.mpn is None
    assert comp.value is None
    assert comp.pins == {}
    assert comp.attributes == {}


def test_component_with_pins() -> None:
    comp = Component(
        refdes="U1",
        package="QFN48",
        mpn="NRF54L15",
        value="nRF54L15",
        pins={"VDD": Pin(name="VDD", net="3V3"), "GND": Pin(name="GND", net="GND")},
    )
    assert comp.pins["VDD"].net == "3V3"
    assert comp.pins["GND"].net == "GND"


def test_component_rejects_unknown_field() -> None:
    with pytest.raises(ValidationError):
        Component(refdes="U1", package="QFN48", typo="x")  # type: ignore[call-arg]


def test_component_refdes_required() -> None:
    with pytest.raises(ValidationError):
        Component(package="QFN48")  # type: ignore[call-arg]


def test_component_pin_key_must_match_name() -> None:
    with pytest.raises(ValidationError):
        Component(
            refdes="U1",
            package="QFN48",
            pins={"VDD": Pin(name="GND", net="X")},
        )
