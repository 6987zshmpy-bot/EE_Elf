# eda-ingest-eagle

Fusion 360 Electronics / Eagle `.sch` parser. Reads the XML schematic file
and produces:

1. Eagle-native intermediate types (`EagleSchematic`, `EaglePart`, `EagleNet`)
2. Or, via `to_cdm`, the CDM mappings (`dict[refdes, Component]`,
   `dict[name, Net]`).

## Public API

```python
from eda_ingest_eagle import parse_schematic, to_cdm

sch = parse_schematic(Path("design.sch"))
components, nets = to_cdm(sch)
```

## Supported

- `.sch` schematics (Eagle 6+, Fusion 360 Electronics 2.x)
- Multi-sheet schematics (nets are aggregated across all sheets)
- Library-device `<connect>` table → pin-to-pad resolution
- Free-form `<attribute>` elements → `Component.attributes`

## Not yet supported (Phase 0)

- `.brd` board files
- Buses (`<bus>` elements) — only `<net>` elements
- Library overrides / version differences across Eagle versions

## Part of [somatric-eda](../../README.md).
