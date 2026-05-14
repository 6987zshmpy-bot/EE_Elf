"""Tests for eda_ingest_bom.dispatch."""

from pathlib import Path

import pytest
from eda_ingest_bom import parse_bom

FIXTURES = Path(__file__).parent / "fixtures"


def test_dispatch_csv() -> None:
    rows = parse_bom(FIXTURES / "sample_bom.csv")
    assert len(rows) == 3


def test_dispatch_xlsx(sample_xlsx: Path) -> None:
    rows = parse_bom(sample_xlsx)
    assert len(rows) == 3


def test_dispatch_unknown_extension(tmp_path: Path) -> None:
    bad = tmp_path / "bom.txt"
    bad.write_text("ignored")
    with pytest.raises(ValueError, match="Unsupported BOM extension"):
        parse_bom(bad)
