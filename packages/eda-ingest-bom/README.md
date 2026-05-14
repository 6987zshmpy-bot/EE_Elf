# eda-ingest-bom

BOM parsers for CSV and XLSX. Maps common column-name conventions to a
normalized `BomRow` model.

## Public API

```python
from eda_ingest_bom import parse_bom, BomRow

rows: list[BomRow] = parse_bom(Path("design_bom.csv"))   # or .xlsx
```

## Column aliases

Case-insensitive matching:

| Source column | BomRow field |
|---|---|
| Reference / References / Refdes / Part / Designator | `refdes` |
| MPN / ManufacturerPartNumber | `mpn` |
| Value | `value` |
| Package / Footprint | `package` |
| Manufacturer / Mfr | `manufacturer` |
| Tolerance | `tolerance` |
| VoltageRating / Voltage | `voltage_rating` |
| Dielectric | `dielectric` |
| DNP / DoNotPlace | `dnp` (Yes/Y/True/1/dnp → True) |

Unknown columns are preserved (lower-cased) in `BomRow.attributes`.

## Part of [somatric-eda](../../README.md).
