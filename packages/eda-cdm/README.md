# eda-cdm

Canonical Design Model — Pydantic schemas for the in-memory representation
of a PCB design (components, nets, power tree, current budget, project meta).

All downstream packages (analysis, simulation, reporting) consume a
`Design` object and nothing else; this makes the rest of the toolkit
agnostic to the input EDA format.

## Public API

```python
from eda_cdm import (
    Component, Pin,
    Net, NetRole, PinRef,
    PowerDomain, CurrentBudgetEntry,
    ProjectMeta, ProjectSources, ProjectConfig,
    Design,
    load_design, save_design,
    load_project_config,
)
```

## YAML format

The `Design` model serializes to YAML via `save_design(design, path)` and
loads via `load_design(path)`. See
`tests/fixtures/tiny_design.yaml` for a minimal example.

## Part of [somatric-eda](../../README.md).
