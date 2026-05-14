"""CSV BOM parser — maps common column names to BomRow fields.

Column mapping is case-insensitive and accepts several common naming
conventions (Reference / Refdes / Part, MPN / ManufacturerPartNumber, ...).
Unknown columns are preserved in ``BomRow.attributes`` (lower-cased key).
"""

from __future__ import annotations

import csv
from pathlib import Path

from eda_ingest_bom.types import BomRow

# Column-name aliases → BomRow field name
_ALIASES: dict[str, str] = {
    "reference": "refdes",
    "references": "refdes",
    "refdes": "refdes",
    "part": "refdes",
    "designator": "refdes",
    "mpn": "mpn",
    "manufacturerpartnumber": "mpn",
    "manufacturer part number": "mpn",
    "value": "value",
    "package": "package",
    "footprint": "package",
    "manufacturer": "manufacturer",
    "mfr": "manufacturer",
    "tolerance": "tolerance",
    "voltagerating": "voltage_rating",
    "voltage rating": "voltage_rating",
    "voltage": "voltage_rating",
    "dielectric": "dielectric",
    "dnp": "dnp",
    "donotplace": "dnp",
    "do not place": "dnp",
}

_BOOL_TRUE = {"yes", "y", "true", "1", "dnp", "do not place"}


def _normalize_header(name: str) -> str:
    return name.strip().lower()


def _coerce_dnp(raw: str | None) -> bool:
    return (raw or "").strip().lower() in _BOOL_TRUE


def parse_csv(path: Path) -> list[BomRow]:
    """Parse a BOM CSV file into a list of BomRow.

    Raises:
        FileNotFoundError: if ``path`` does not exist.
        ValueError: if no header row is found.
    """
    if not path.exists():
        msg = f"BOM CSV not found: {path}"
        raise FileNotFoundError(msg)

    rows: list[BomRow] = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        try:
            header = next(reader)
        except StopIteration as exc:
            msg = f"BOM CSV is empty: {path}"
            raise ValueError(msg) from exc

        header_map = [_normalize_header(c) for c in header]

        for raw in reader:
            if not any(cell.strip() for cell in raw):
                continue  # blank line
            fields: dict[str, str | bool] = {}
            attrs: dict[str, str] = {}
            for col, cell in zip(header_map, raw, strict=False):
                target = _ALIASES.get(col)
                value = cell.strip()
                if target == "dnp":
                    fields["dnp"] = _coerce_dnp(value)
                elif target is not None:
                    fields[target] = value if value else None  # type: ignore[assignment]
                elif value:
                    attrs[col] = value
            if "refdes" not in fields or "mpn" not in fields:
                continue  # skip rows without required fields
            rows.append(BomRow(**fields, attributes=attrs))  # type: ignore[arg-type]
    return rows
