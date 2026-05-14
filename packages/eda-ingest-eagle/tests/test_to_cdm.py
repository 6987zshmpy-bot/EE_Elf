"""Tests for eda_ingest_eagle.to_cdm — Eagle → CDM bridge."""

from pathlib import Path

import pytest
from eda_cdm import Component, Net
from eda_ingest_eagle import parse_schematic, to_cdm

FIXTURES = Path(__file__).parent / "fixtures"


def test_bridge_yields_components_and_nets() -> None:
    sch = parse_schematic(FIXTURES / "tiny.sch")
    comps, nets = to_cdm(sch)

    assert set(comps.keys()) == {"U1", "C1"}
    assert isinstance(comps["U1"], Component)
    assert comps["U1"].package == "QFN48"
    assert comps["U1"].mpn == "NRF54L15-QFAA-R"
    assert comps["U1"].value == "nRF54L15"
    assert comps["U1"].pins["VDD"].net == "3V3"
    assert comps["U1"].pins["VDD"].pad == "1"
    assert comps["U1"].pins["GND"].pad == "2"

    assert isinstance(nets["3V3"], Net)
    assert {(r.refdes, r.pin) for r in nets["3V3"].pins} == {
        ("U1", "VDD"),
        ("C1", "1"),
    }


def test_bridge_handles_missing_mpn_attribute() -> None:
    sch = parse_schematic(FIXTURES / "tiny.sch")
    comps, _ = to_cdm(sch)
    # C1 has no MPN attribute -> mpn falls back to value
    assert comps["C1"].mpn == "100nF"
    assert comps["C1"].value == "100nF"


def test_bridge_raises_on_unknown_device() -> None:
    """Bridge should raise if a part references a device with no connects."""
    from eda_ingest_eagle.types import EaglePart, EagleSchematic  # noqa: PLC0415

    sch = EagleSchematic(
        parts=(EaglePart(name="U1", library="x", deviceset="Y", device="Z"),),
        nets=(),
        connects={},
    )
    with pytest.raises(ValueError, match="no library connects"):
        to_cdm(sch)
