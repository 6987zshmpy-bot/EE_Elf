"""Auto-dispatch BOM parser by file extension."""

from __future__ import annotations

from pathlib import Path

from eda_ingest_bom.csv_parser import parse_csv
from eda_ingest_bom.types import BomRow
from eda_ingest_bom.xlsx_parser import parse_xlsx


def parse_bom(path: Path) -> list[BomRow]:
    """Parse a BOM file, dispatching to the right parser by extension.

    Supported: ``.csv``, ``.xlsx``.

    Raises:
        ValueError: if the extension is not supported.
        FileNotFoundError: if the file does not exist.
    """
    ext = path.suffix.lower()
    if ext == ".csv":
        return parse_csv(path)
    if ext == ".xlsx":
        return parse_xlsx(path)
    msg = f"Unsupported BOM extension {ext!r}; expected .csv or .xlsx"
    raise ValueError(msg)
