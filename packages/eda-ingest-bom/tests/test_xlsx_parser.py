"""Tests for eda_ingest_bom.xlsx_parser."""
from pathlib import Path

import pytest

from eda_ingest_bom.xlsx_parser import parse_xlsx


def test_parse_sample_xlsx(sample_xlsx: Path) -> None:
    rows = parse_xlsx(sample_xlsx)
    assert len(rows) == 3
    by_ref = {r.refdes: r for r in rows}
    assert by_ref["U1"].mpn == "NRF54L15"
    assert by_ref["C2"].dnp is True


def test_parse_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        parse_xlsx(tmp_path / "missing.xlsx")
