# eda-cli

Command-line entrypoint for somatric-eda.

## Commands

```
eda --help
eda ingest <project.yaml> [--out design.yaml]
```

## `eda ingest`

Reads a `project.yaml`, parses the referenced Fusion 360 `.sch` + BOM,
runs the Eagle → CDM bridge, enriches with BOM metadata, and writes a
normalized `design.yaml` to `--out` (defaults to `<project-dir>/design.yaml`).

## Part of [somatric-eda](../../README.md).
