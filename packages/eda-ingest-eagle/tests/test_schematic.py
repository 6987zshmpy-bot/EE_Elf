"""End-to-end test for eda_ingest_eagle.schematic.parse_schematic."""

from pathlib import Path

import pytest
from eda_ingest_eagle.schematic import parse_schematic

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_tiny_schematic() -> None:
    sch = parse_schematic(FIXTURES / "tiny.sch")
    assert len(sch.parts) == 2
    assert len(sch.nets) == 2
    assert len(sch.connects) == 2
    assert {p.name for p in sch.parts} == {"U1", "C1"}
    assert {n.name for n in sch.nets} == {"3V3", "GND"}


def test_parse_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        parse_schematic(tmp_path / "missing.sch")


def test_parse_invalid_xml(tmp_path: Path) -> None:
    p = tmp_path / "bad.sch"
    p.write_text("not xml at all", encoding="utf-8")
    with pytest.raises(ValueError, match="parse"):
        parse_schematic(p)
