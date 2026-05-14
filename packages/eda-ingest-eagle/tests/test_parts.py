"""Tests for eda_ingest_eagle.parts."""

from pathlib import Path
from xml.etree import ElementTree as ET

from eda_ingest_eagle.parts import extract_parts

FIXTURES = Path(__file__).parent / "fixtures"


def test_extract_parts_from_tiny() -> None:
    tree = ET.parse(FIXTURES / "tiny.sch")
    parts = extract_parts(tree.getroot())
    assert len(parts) == 2
    by_name = {p.name: p for p in parts}
    assert by_name["U1"].library == "nordic"
    assert by_name["U1"].deviceset == "NRF54L15"
    assert by_name["U1"].device == "QFN48"
    assert by_name["U1"].value == "nRF54L15"
    assert by_name["U1"].attributes["MPN"] == "NRF54L15-QFAA-R"
    assert by_name["U1"].attributes["MANUFACTURER"] == "Nordic"
    assert by_name["C1"].value == "100nF"
    assert by_name["C1"].attributes == {}
