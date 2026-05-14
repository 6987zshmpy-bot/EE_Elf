"""XLSX BOM parser — same column-alias semantics as csv_parser."""

from __future__ import annotations

from pathlib import Path

import openpyxl

from eda_ingest_bom.csv_parser import _ALIASES, _coerce_dnp, _normalize_header
from eda_ingest_bom.types import BomRow


def parse_xlsx(path: Path) -> list[BomRow]:
    """Parse a BOM XLSX file (first sheet) into a list of BomRow.

    Uses the same column-alias map as ``csv_parser`` so a CSV and an XLSX
    with identical column names produce identical output.

    Raises:
        FileNotFoundError: if ``path`` does not exist.
        ValueError: if the sheet is empty.
    """
    if not path.exists():
        msg = f"BOM XLSX not found: {path}"
        raise FileNotFoundError(msg)

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    if ws is None:
        msg = f"BOM XLSX has no active sheet: {path}"
        raise ValueError(msg)

    iterator = ws.iter_rows(values_only=True)
    try:
        header_row = next(iterator)
    except StopIteration as exc:
        msg = f"BOM XLSX is empty: {path}"
        raise ValueError(msg) from exc

    header_map = [_normalize_header(str(c) if c is not None else "") for c in header_row]

    rows: list[BomRow] = []
    for raw in iterator:
        if not any(cell not in (None, "") for cell in raw):
            continue
        fields: dict[str, str | bool] = {}
        attrs: dict[str, str] = {}
        for col, cell in zip(header_map, raw, strict=False):
            target = _ALIASES.get(col)
            value = "" if cell is None else str(cell).strip()
            if target == "dnp":
                fields["dnp"] = _coerce_dnp(value)
            elif target is not None:
                fields[target] = value if value else None  # type: ignore[assignment]
            elif value:
                attrs[col] = value
        if "refdes" not in fields or "mpn" not in fields:
            continue
        rows.append(BomRow(**fields, attributes=attrs))  # type: ignore[arg-type]
    wb.close()
    return rows
