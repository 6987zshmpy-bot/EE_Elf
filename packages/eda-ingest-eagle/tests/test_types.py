"""Tests for eda_ingest_eagle.types."""
import pytest
from pydantic import ValidationError

from eda_ingest_eagle.types import (
    EagleConnect,
    EagleNet,
    EaglePart,
    EaglePinRef,
    EagleSchematic,
)


def test_part_minimal() -> None:
    part = EaglePart(name="U1", library="Nordic", deviceset="NRF54L15", device="QFN48")
    assert part.name == "U1"
    assert part.value is None


def test_part_with_attributes() -> None:
    part = EaglePart(
        name="C1",
        library="passives",
        deviceset="C",
        device="0402",
        value="100nF",
        attributes={"MPN": "GRM155"},
    )
    assert part.attributes["MPN"] == "GRM155"


def test_pinref_equality() -> None:
    a = EaglePinRef(part="U1", gate="A", pin="VDD")
    b = EaglePinRef(part="U1", gate="A", pin="VDD")
    assert a == b


def test_net_minimal() -> None:
    net = EagleNet(name="3V3", pin_refs=())
    assert net.name == "3V3"


def test_connect_minimal() -> None:
    c = EagleConnect(gate="A", pin="VDD", pad="A1")
    assert c.pad == "A1"


def test_schematic_minimal() -> None:
    sch = EagleSchematic(parts=(), nets=(), connects={})
    assert sch.parts == ()


def test_part_rejects_empty_name() -> None:
    with pytest.raises(ValidationError):
        EaglePart(name="", library="x", deviceset="y", device="z")
