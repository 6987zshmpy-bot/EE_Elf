"""Tests for eda_ingest_eagle.nets."""

from pathlib import Path
from xml.etree import ElementTree as ET

from eda_ingest_eagle.nets import extract_nets

FIXTURES = Path(__file__).parent / "fixtures"


def test_extract_nets_from_tiny() -> None:
    tree = ET.parse(FIXTURES / "tiny.sch")
    nets = extract_nets(tree.getroot())
    assert len(nets) == 2
    by_name = {n.name: n for n in nets}
    assert {(r.part, r.gate, r.pin) for r in by_name["3V3"].pin_refs} == {
        ("U1", "A", "VDD"),
        ("C1", "G$1", "1"),
    }
    assert {(r.part, r.gate, r.pin) for r in by_name["GND"].pin_refs} == {
        ("U1", "A", "GND"),
        ("C1", "G$1", "2"),
    }
