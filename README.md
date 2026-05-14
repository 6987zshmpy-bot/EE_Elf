# somatric-eda

Automated design review & verification toolkit for mixed-signal embedded hardware (Bio-AFE + BLE/LoRa + Power-Management).

**Status:** Pre-alpha · Spec phase

## Was es macht

Liest **bestehende** Fusion-360-Electronics-Designs (Schaltplan + Netlist + BOM) und prüft sie automatisiert gegen:

- Datenblatt-Regeln pro IC (curated rule-packs)
- Power-Tree-Konsistenz, Decoupling-Vollständigkeit, Strombudget, Power-Sequencing
- I/O-Level-Kompatibilität, Bus-Topologie, ungenutzte Pins
- Patient-Safety (IEC 60601 Pre-Check für Mund-/Körperelektroden)
- Closed-Loop **SPICE-Simulation** (LDO-Anlauf, AFE-Bode, PVDF-Charge-Amp, PDN-Z(f), Brownout)
- **RF-Matching** (scikit-rf für SX1262 π-Match, nRF54L Antenna)
- Reference-Layout-Diff gegen Hersteller-EVK / DK / EVB

Output ist ein strukturierter Findings-Report (Markdown / PDF / JUnit-XML) mit Block · Finding · Risk · Recommendation · Priority.

## Was es nicht macht

- Keine autonome Schaltplan- oder Layout-Generierung.
- Kein EMV-Compliance-Test (Pre-Compliance bleibt empirisch).
- Keine Medizinprodukte-Zertifizierung — Tool produziert nur Pre-Check, keine Konformitätsaussage.

## Ziel-Hardware (erstes Use-Case: Somatric SM1 V1)

- nPM1300 Power Management
- nRF54L15 MCU (BLE 6.0 / 802.15.4)
- SX1262 LoRa Sub-GHz
- MAX30001 Bio-AFE
- IMU (mixed 1.8 V/3.3 V)
- PVDF Analog Charge Amplifier
- Pogo charging interface

## Struktur

```
packages/
  eda-cdm/              # Canonical Design Model (Pydantic)
  eda-calc/             # ~110 EE-Formeln aus Standardliteratur
  eda-ingest-eagle/     # Fusion 360 / Eagle XML Parser
  eda-ingest-bom/       # BOM CSV/XLSX
  eda-rules/            # Rule Engine Core
  eda-rulepacks/        # YAML Rule-Packs pro IC
  eda-analysis/         # Cross-cutting validators
  eda-safety/           # Patient-Safety Auditor
  eda-sim-spice/        # PySpice + ngspice
  eda-sim-rf/           # scikit-rf
  eda-bom-lifecycle/    # Octopart API
  eda-reporting/        # MD / PDF / JUnit
  eda-cli/              # Command-line entry
apps/
  sm1-review/           # SM1 V1 configuration & reports
data/
  reference-designs/    # Hersteller-EVK Golden Files
docs/
  specs/                # Design documents
  calc-reference/       # Auto-generated from docstrings
```

## Spec

Aktuelle Design-Spec: [`docs/specs/2026-05-14-somatric-eda-design.md`](docs/specs/2026-05-14-somatric-eda-design.md)

## Dev-Setup

```bash
# Vorab: uv installieren — https://github.com/astral-sh/uv

# Wegen exFAT-SSD: venv außerhalb der SSD halten (macOS-Metadata bricht wheel-Installs)
make sync       # erstellt venv in ~/.cache/somatric-eda-venv
make test       # pytest
make check      # lint + format + type-check + tests
```

Wenn du `uv` direkt aufrufen willst (ohne Makefile):
```bash
export UV_PROJECT_ENVIRONMENT="$HOME/.cache/somatric-eda-venv"
uv sync --dev
uv run pytest -ra
```

**Warum:** Der Repo lebt auf einer exFAT-formatierten externen SSD. macOS legt dort
neben jeder Datei ein Metadaten-File `._foo` an, was wheel-Installs (`RECORD`-Check)
fehlschlagen lässt. venv außerhalb der SSD löst das.

## Usage (Phase 0)

```bash
# Ingest a project — parses Fusion 360 .sch + BOM, emits normalized design.yaml
make sync
uv run eda ingest apps/sm1-review/config/project.yaml --out apps/sm1-review/reports/design.yaml
```

The `design.yaml` is the input for all future analyses (Phase 1+).

## Lizenz

Proprietary · Somatric internal · do not redistribute.
