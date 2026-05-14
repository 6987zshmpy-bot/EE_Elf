# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial monorepo scaffolding (uv workspace)
- Design specification: `docs/specs/2026-05-14-somatric-eda-design.md`
- Package skeletons for all 13 workspace members
- README, LICENSE, .gitignore
- Tooling config: ruff, pyright, pytest

### Planned (Phase 0)
- `eda-cdm` Pydantic schema
- `eda-ingest-eagle` Fusion 360 XML parser
- `eda-ingest-bom` CSV/XLSX parser
- CI skeleton (lint / type / test)
