# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Phase 0 — CDM + Ingest Foundation (complete)

#### Added
- `eda-cdm` — Pydantic models (Component, Pin, Net, NetRole, PinRef, PowerDomain, CurrentBudgetEntry, ProjectMeta, ProjectSources, ProjectConfig, Design) with YAML I/O.
- `eda-ingest-bom` — CSV and XLSX BOM parsers with column-alias mapping.
- `eda-ingest-eagle` — Fusion 360 / Eagle `.sch` XML parser and CDM bridge.
- `eda-cli` — `click`-based CLI with `eda ingest` command.
- End-to-end pipeline: `eda ingest project.yaml` produces `design.yaml`.

#### Tooling
- Initial monorepo scaffolding (uv workspace)
- Package skeletons for all 13 workspace members
- CI workflow (lint + format + type-check + pytest)
- Makefile that handles UV_PROJECT_ENVIRONMENT outside the exFAT SSD
