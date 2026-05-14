"""Tests for eda_ingest_eagle.libraries."""

from pathlib import Path
from xml.etree import ElementTree as ET

from eda_ingest_eagle.libraries import extract_connects

FIXTURES = Path(__file__).parent / "fixtures"


def test_extract_connects_from_tiny() -> None:
    tree = ET.parse(FIXTURES / "tiny.sch")
    connects = extract_connects(tree.getroot())
    nordic_key = ("nordic", "NRF54L15", "QFN48")
    passive_key = ("passives", "CAP", "0402")
    assert nordic_key in connects
    assert passive_key in connects
    nordic_pads = {(c.gate, c.pin): c.pad for c in connects[nordic_key]}
    assert nordic_pads[("A", "VDD")] == "1"
    assert nordic_pads[("A", "GND")] == "2"
    passive_pads = {(c.gate, c.pin): c.pad for c in connects[passive_key]}
    assert passive_pads[("G$1", "1")] == "1"
