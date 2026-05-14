"""Tests for eda_ingest_bom.csv_parser."""
from pathlib import Path

import pytest

from eda_ingest_bom.csv_parser import parse_csv
from eda_ingest_bom.types import BomRow

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_sample_csv() -> None:
    rows = parse_csv(FIXTURES / "sample_bom.csv")
    assert len(rows) == 3
    by_ref = {r.refdes: r for r in rows}
    assert isinstance(by_ref["U1"], BomRow)
    assert by_ref["U1"].mpn == "NRF54L15"
    assert by_ref["U1"].package == "QFN48"
    assert by_ref["C1"].dielectric == "X5R"
    assert by_ref["C2"].dnp is True


def test_parse_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        parse_csv(tmp_path / "missing.csv")


def test_parse_unknown_column_names(tmp_path: Path) -> None:
    """Unknown column names should map to attributes, not crash."""
    p = tmp_path / "extra.csv"
    p.write_text(
        "Reference,MPN,WeirdColumn\nU1,NRF54L15,unusual\n",
        encoding="utf-8",
    )
    rows = parse_csv(p)
    assert rows[0].attributes["weirdcolumn"] == "unusual"
