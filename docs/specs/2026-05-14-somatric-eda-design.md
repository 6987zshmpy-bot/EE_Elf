# somatric-eda — Design Document

**Status:** Draft v1 · 2026-05-14
**Autor:** Niklas Hinz + Claude (Brainstorming)
**Zielzustand:** Spec, Plan, Implementierung

---

## 1. Problem & Ziel

Das Mainboard-Design des SM1 (Mouthguard-Sensor) und kommender Somatric-Hardware kombiniert mehrere schwer zu kombinierende Domänen: Power-Management (nPM1300), modernste BLE-MCU (nRF54L15), Sub-GHz-LoRa-RF (SX1262), Bio-AFE für Mund-Kontakt-Elektroden (MAX30001), hochohmiger PVDF-Charge-Amplifier, IMU mit gemischten I/O-Pegeln, sowie sichere Pogo-Lade-Schnittstelle.

Jede dieser Domänen hat eigene Datenblatt-Regeln, Berechnungs-Konventionen und Failure-Modes, die in Reviews leicht übersehen werden. Real-World-Folge: längere Bring-up-Zyklen, Patientensicherheits-Risiken bei direktem Mundkontakt, instabile RF-Kette, Brownouts bei BLE-TX-Peaks.

**Ziel des Tools:** Ein App-/Toolkit, das *bestehende* Eagle-Designs (Schaltplan + Netlist + BOM) automatisiert gegen einen Korpus harter Regeln und Simulationen prüft und einen reproduzierbaren Review-Report erzeugt. Nicht generierend, sondern **verifizierend & dimensionierend** — mit *closed-loop SPICE/RF-Sim* dort, wo Statik nicht reicht.

**Nicht-Ziel:** Autonomes Schaltplan- oder Layout-Generieren. Kein EMV-Pre-Compliance-Ersatz. Kein medizinprodukterechtliches Zertifizierungs-Tool.

---

## 2. Konkrete Anforderungen (vom User definiert)

### 2.1 Eingaben (alle aus Eagle/Fusion 360 Electronics)
1. Schaltplan-PDF (visuelle Referenz, Bestätigung dass Tool richtig parst)
2. Eagle-Netlist (`.sch` XML — Eagle hat XML-Format ab v6)
3. BOM (CSV/XLSX, mit MPN-Spalte)
4. Datenblatt-Links bzw. Teilenummern (aus BOM ableitbar)
5. Strombudget-Tabelle (YAML, vom Nutzer mit-eingereicht)
6. Power-Tree-Definition (YAML: welche Rail speist welchen IC)
7. Layout-Screenshot / Gerber (optional, später Phase)

### 2.2 Auszuführende Checks
- Versorgungsspannungen pro IC korrekt (Datenblatt-Window)
- I/O-Level kompatibel zwischen Source/Sink
- Enable-/Reset-/Boot-Pins definiert (kein Float, korrekte Pull-Richtung)
- Pull-up/Pull-down-Werte korrekt (I²C-Bus, RESET, Strapping)
- Decoupling-Kondensatoren vollständig (gegen Rule-Pack)
- Strombudget realistisch (Σ Consumer ≤ Rail-Capability, inkl. BLE-/LoRa-Peaks)
- Power-up-Sequenz physikalisch möglich (Constraints + Rise-Times)
- Kommunikationsbus richtig verschaltet (I²C/SPI Topologie + Adresskonflikt)
- Ungenutzte Pins gemäß Datenblatt behandelt

### 2.3 Verifikations-Methoden
- **SPICE** (PySpice + ngspice/LTspice headless): LDO-Anlauf, AFE-Bode, PVDF-Charge-Amp, PDN-Z(f), Brownout-Sim
- **RF-Analyse** (scikit-rf): π/L/T-Matching-Validierung für SX1262 und nRF54L15-Antenne
- **VNA-Daten-Import** (Touchstone .s2p): Real-Messungen mit Sim vergleichen
- **Spektrumsanalyse:** nicht im Tool — Hinweis "manuell messen"
- **Referenzlayout-Analyse:** Golden-Reference-Diff gegen Semtech-EVK / Nordic-DK / Maxim-EV-Kit

### 2.4 Output-Format (Findings)

Jeder Befund hat:
```yaml
- id: F-001
  block: nPM1300
  rule: decoupling.buck1.input_cap
  finding: "BUCK1 Input-Cap fehlt"
  risk: "Anlauf-Instabilität, möglicher Brownout bei Last-Sprung"
  evidence:
    - "Netlist zeigt kein C an Pin VBUS_BUCK1"
    - "Nordic AN-PMIC-BringUp empfiehlt 4.7µF X5R/X7R"
  recommendation: "4.7µF X7R 0603 an VBUS_BUCK1 nach GND ergänzen"
  priority: kritisch  # kritisch | hoch | mittel | niedrig
  auto_fix_available: true
```

Plus konsolidierter Markdown- und PDF-Report mit:
- Executive Summary (X kritisch · Y hoch · Z mittel · W niedrig)
- Findings gruppiert nach Block & Priorität
- Power-Tree-Diagramm
- Strombudget-Tabelle
- Sim-Plots (Bode, PDN-Z(f), S11, Anlauf-Transient)

### 2.5 Komponenten-Stack des Erstkunden (SM1 V1)
- **nPM1300** — Nordic PMIC (Charger + 2× Buck + 2× LDO + Fuel-Gauge)
- **nRF54L15** — Nordic BLE 6.0 / 802.15.4 MCU (Cortex-M33 + RISC-V FLPR)
- **SX1262** — Semtech Sub-GHz LoRa-Transceiver + RF-Switch + π-Match
- **MAX30001** — Maxim/ADI ECG + BioZ AFE
- **IMU mit 1.8 V/3.3 V Levels** (z.B. LSM6DSV / BMI270 / ICM-42688)
- **PVDF Analog-Verstärker** (Charge-Amp mit FET-Input-OpAmp wie OPA320/ADA4530)
- **Mund-/Körper-Elektroden-Frontend** (DC-Block, ESD, Strombegrenzung)
- **Pogo-basierte Lade-Schnittstelle** (Reverse-Polarity-Schutz, TVS)

---

## 3. Architektur

### 3.1 Daten-Pipeline

```
Eagle .sch (XML) ─┐
BOM (CSV/XLSX)  ─┤
PowerTree YAML  ─┼──► INGEST ──► CANONICAL DESIGN MODEL (CDM) ──┐
StromBudget YAML ┤                                              │
PDF (optional)  ─┘                                              │
                                                                ▼
                              ┌─────────────────────────────────────┐
                              │ RULE ENGINE                          │
                              │ • per-IC YAML rule-packs             │
                              │ • cross-cutting validators           │
                              └─────────┬───────────────────────────┘
                                        │
                              ┌─────────▼───────────────────────────┐
                              │ ANALYSIS LAYER                       │
                              │ • Power-Tree solver                  │
                              │ • Decoupling sufficiency             │
                              │ • Sequencing constraint solver       │
                              │ • I/O-Level compatibility            │
                              │ • Bus topology + address conflicts   │
                              │ • Patient-Safety auditor             │
                              └─────────┬───────────────────────────┘
                                        │
                              ┌─────────▼───────────────────────────┐
                              │ SIMULATION LAYER                     │
                              │ • PySpice (LDO/Buck/AFE/PDN)         │
                              │ • scikit-rf (matching, S-Parameter)  │
                              │ • Power-Sequencing simulator         │
                              │ • VNA-data importer + diff           │
                              └─────────┬───────────────────────────┘
                                        │
                              ┌─────────▼───────────────────────────┐
                              │ FINDINGS COLLECTOR                   │
                              │ (deduplication, priority assignment) │
                              └─────────┬───────────────────────────┘
                                        │
                              ┌─────────▼───────────────────────────┐
                              │ REPORT GENERATORS                    │
                              │ • Markdown (default)                 │
                              │ • PDF (reportlab) mit Plots          │
                              │ • JUnit-XML für CI                   │
                              │ • Streamlit Web (Phase 5)            │
                              └─────────────────────────────────────┘
```

### 3.2 Canonical Design Model (CDM)

Das CDM ist das *einzige* gemeinsame In-Memory-Format. Alle Parser produzieren ein CDM, alle Analysen konsumieren CDM. Damit ist das Tool unabhängig vom EDA-Tool des Inputs (Eagle heute, KiCad später) und CDM-Versionen sind unabhängig versionierbar.

Skizze in Pydantic:

```python
class Component(BaseModel):
    refdes: str                 # "U1", "C12", "R7"
    mpn: str | None             # Manufacturer Part Number
    value: str | None           # "10uF", "10k"
    package: str                # "0402", "QFN48"
    pins: dict[str, str]        # pin_name -> net_name
    attributes: dict[str, str]  # tolerance, voltage, dielectric, dnp, ...

class Net(BaseModel):
    name: str                   # "3V3_DIG"
    role: NetRole               # POWER | GROUND | SIGNAL | DIFFPAIR_P | ...
    voltage_nominal: float | None
    drivers: list[Pin]
    sinks: list[Pin]

class PowerDomain(BaseModel):
    rail_name: str              # "3V3_AFE"
    source_refdes: str          # "U1" (nPM1300)
    voltage: float
    max_current: float
    consumers: list[str]        # consumer refdes list
    decoupling_caps: list[str]  # refdes list

class Design(BaseModel):
    components: dict[str, Component]
    nets: dict[str, Net]
    power_tree: list[PowerDomain]
    current_budget: dict[str, CurrentBudget]
    project_meta: ProjectMeta
```

### 3.3 Rule Pack Format (YAML pro IC)

Beispiel-Skelett für `nPM1300.yaml`:

```yaml
ic:
  manufacturer: Nordic
  part: nPM1300
  datasheet: https://infocenter.nordicsemi.com/...
  pin_count: 32
  package: WLCSP-32

power:
  rails_provided:
    - name: VBUCK1
      v_nom: [1.0, 3.3]      # programmable range
      i_max: 0.2             # 200 mA
    - name: VBUCK2
      v_nom: [1.0, 3.3]
      i_max: 0.2
    - name: VLDO1
      v_nom: [1.0, 3.3]
      i_max: 0.05
    - name: VLDO2
      v_nom: [1.0, 3.3]
      i_max: 0.05

  rails_consumed:
    - name: VBUS
      v_min: 4.5
      v_max: 5.5
      required_caps:
        - {value: 1uF, dielectric: X5R/X7R, tolerance: 20%, voltage_rating_min: 10V, position: input}

decoupling:
  - rail: VBUCK1
    pin: BUCK1_OUT
    min_caps:
      - {value: 10uF, dielectric: X5R/X7R, voltage_rating_min: 6.3V}
  - rail: VBUCK1
    pin: BUCK1_IN
    min_caps:
      - {value: 4.7uF, dielectric: X5R/X7R, voltage_rating_min: 6.3V}

pins:
  - name: NRST
    type: input
    pull: up
    pull_value: [10k, 100k]
    decoupling: 100nF_to_gnd
    severity_if_missing: critical

  - name: SDA
    type: i2c
    pull: external_required
    severity_if_missing: critical

sequencing:
  power_up_order:
    - VBUS_or_VBAT
    - VSYS
    - BUCKs
    - LDOs
  inter_rail_constraints:
    - { rail_a: VSYS, rail_b: VBUCK1, ramp_diff_max_ms: 10 }

unused_pin_policy:
  default: NC_ok
  exceptions: []

sim_models:
  spice_lib: "nordic_nPM1300.lib"
  prerelease_lib: "..."

reference_designs:
  - source: "Nordic DK nPM1300-EK"
    golden_netlist: "data/reference-designs/npm1300-ek.net"
```

Rule Packs werden **kuratiert eingepflegt**, einmalig pro IC, dann versionsiert.

### 3.4 Repo-Struktur (Monorepo mit uv Workspaces)

```
somatric-eda/
├── pyproject.toml                      # workspace root
├── README.md
├── CHANGELOG.md
├── packages/
│   ├── eda-cdm/                        # Canonical Design Model
│   │   ├── pyproject.toml
│   │   ├── src/eda_cdm/
│   │   │   ├── __init__.py
│   │   │   ├── component.py
│   │   │   ├── net.py
│   │   │   ├── power.py
│   │   │   └── design.py
│   │   └── tests/
│   │
│   ├── eda-calc/                       # ⭐ Formel-Bibliothek
│   │   ├── src/eda_calc/
│   │   │   ├── ldo.py
│   │   │   ├── buck.py
│   │   │   ├── decoupling.py
│   │   │   ├── filter.py
│   │   │   ├── opamp.py
│   │   │   ├── adc.py
│   │   │   ├── rf.py
│   │   │   ├── crystal.py
│   │   │   ├── battery.py
│   │   │   ├── trace.py
│   │   │   ├── emc.py
│   │   │   ├── esd.py
│   │   │   ├── sequencing.py
│   │   │   ├── safety.py
│   │   │   └── si.py
│   │   └── tests/
│   │
│   ├── eda-ingest-eagle/               # Eagle XML parser
│   ├── eda-ingest-bom/                 # CSV/XLSX
│   ├── eda-ingest-pdf/                 # Phase 2, supplementär
│   │
│   ├── eda-rules/                      # Rule-Engine Core
│   │   ├── src/eda_rules/
│   │   │   ├── pack_loader.py
│   │   │   ├── executor.py
│   │   │   ├── finding.py
│   │   │   └── schema.py
│   │   └── tests/
│   │
│   ├── eda-rulepacks/                  # YAML rule packs
│   │   ├── data/
│   │   │   ├── nordic_npm1300.yaml
│   │   │   ├── nordic_nrf54l15.yaml
│   │   │   ├── semtech_sx1262.yaml
│   │   │   ├── maxim_max30001.yaml
│   │   │   ├── st_lsm6dsv.yaml
│   │   │   ├── ti_opa320.yaml
│   │   │   └── ...
│   │   └── tests/
│   │
│   ├── eda-analysis/                   # Cross-cutting validators
│   │   ├── src/eda_analysis/
│   │   │   ├── power_tree.py
│   │   │   ├── decoupling.py
│   │   │   ├── sequencing.py
│   │   │   ├── io_levels.py
│   │   │   ├── bus_topology.py
│   │   │   └── pin_usage.py
│   │   └── tests/
│   │
│   ├── eda-safety/                     # Patient-Safety auditor
│   ├── eda-sim-spice/                  # PySpice + ngspice
│   ├── eda-sim-rf/                     # scikit-rf
│   ├── eda-bom-lifecycle/              # Octopart API
│   ├── eda-reporting/                  # MD/PDF/JUnit
│   ├── eda-cli/                        # CLI entrypoint
│   └── eda-web/                        # Phase 5
│
├── apps/
│   └── sm1-review/
│       ├── config/
│       │   ├── power_tree.yaml
│       │   ├── current_budget.yaml
│       │   └── project.yaml
│       ├── eagle/                      # Symlink oder lokale Kopie
│       └── reports/                    # Generated outputs
│
├── data/
│   └── reference-designs/
│       ├── nordic_npm1300_ek/
│       ├── nordic_nrf54l15_dk/
│       ├── semtech_sx1262_evb/
│       └── maxim_max30001_eval/
│
├── docs/
│   ├── architecture.md
│   ├── rule-pack-authoring.md
│   ├── adding-an-ic.md
│   └── calc-reference/                 # autogeneriert aus docstrings
│
└── tests/                              # Integration / E2E
    └── e2e/
        └── test_sm1_v1_review.py
```

**Vorteile dieser Struktur:**
- `eda-calc` ist Pure-Python, kein Sim-Backend, kann später als eigenständiges PyPI-Package
- Schwere Dependencies (ngspice, scikit-rf) leben in eigenen Packages, optional installierbar
- Rule-Packs sind reine Daten — können von Community/PRs erweitert werden
- Apps ≠ Packages: `apps/sm1-review` ist die *Konfiguration* für SM1, die Packages bleiben generisch
- CI-Matrix: lint+type+test pro Paket parallel
- Type-Check über pyright/mypy hängt nicht an Sim-Dependencies

---

## 4. Berechnungs-Bibliothek (`eda-calc`) — Scope

Das Recherche-Output produzierte ~110 Formeln in 15 Domänen. Diese werden zur Implementation-Bibel. Vollständige Tabelle: `docs/calc-reference/` (autogeneriert).

**Domänen-Übersicht:**

| # | Domäne | #Formeln | Anwendung in SM1-Review |
|---|---|---|---|
| 1 | LDO | 10 | nPM1300 LDO1/2, externe LDOs für AFE-Rail |
| 2 | Buck SMPS | 12 | nPM1300 BUCK1/2 Anlauf + Stability |
| 3 | Decoupling / PDN | 9 | Cross-cutting, alle ICs |
| 4 | Filter (RC/LC/Active) | 9 | ECG Notch, AFE-AA, PVDF-Pfad |
| 5 | OpAmp | 12 | PVDF Charge-Amp, INA, TIA |
| 6 | ADC / Mixed-Signal | 8 | MAX30001 Sigma-Delta, nRF54L SAR |
| 7 | RF Matching | 14 | SX1262 π-Match, nRF54L Antenna |
| 8 | Crystal / Oscillator | 5 | 32 MHz HFXTAL, 32.768 kHz LFXTAL |
| 9 | Battery | 7 | LiPo runtime, sag bei TX-Peak |
| 10 | Trace / Layout / Heat | 8 | Optional Phase 6 mit Gerber-Input |
| 11 | EMC / EMI | 7 | Loop-Area predictor, CM-Choke |
| 12 | ESD / Surge | 5 | Pogo-TVS, USB-ESD, Patient-ESD |
| 13 | Power Sequencing | 4 | nPM1300 → nRF54L Anlauf |
| 14 | Patient-Safety | 5 | Mund-Elektroden, IEC 60601 |
| 15 | Signal Integrity | 7 | I²C/SPI Pull-up, Bus-Cap |

**API-Konventionen:**
- SI-Basis intern (Hz, V, A, F, H, Ω, m, K). Convenience-Wrapper für Einheiten (`from_mil`, `to_dB`).
- Skalare Returns → `float`; Multi-Output → `@dataclass`.
- Compliance-Checks → `*_ok(...) -> CheckResult` mit `.passed`, `.margin`, `.note`.
- Frequenz-Sweeps numerisch vektorisiert über `numpy.ndarray`.
- Validierung: `raise ValueError` bei physikalisch unmöglichen Inputs.
- Source-Tags im Docstring: `Refs: [Ott §11.4, ADI MT-101]`.

**Wichtigste Anti-Patterns als Lint-Regeln (aus Recherche):**
1. LDO ESR-Window ignoriert (klassische LDOs schwingen mit Low-ESR-MLCC)
2. Buck DCM-Übergang bei Bio-Idle nicht berücksichtigt
3. Anti-Resonance zwischen 100n+10n Caps
4. TIA Comp-Cap ohne Noise-Gain-Peaking dimensioniert
5. Matching ohne Pad+Via-Parasitics
6. C_stray für Crystal nicht layout-spezifisch
7. Patient-Safety: nur AC-Leakage, DC-Pfad via Schutzdiode ignoriert
8. I²C Pull-up nur nach R_min, nicht R_max bei großer C_b
9. IPC-2221 statt IPC-2152 (50% breitere Traces als nötig)
10. TVS nach V_BR statt V_CLAMP@I_PP

---

## 5. SM1-spezifische Validierungen (Highlights)

### 5.1 nPM1300 Power Management
- Decoupling-Suite für alle 4 Rails + VBUS + VSYS
- Anlauf-Sim: VBUS-Ramp 0→5 V, Buck-Sequenz
- Strombudget gegen 200-mA-Limit BUCKs
- Fuel-Gauge-Modell-Parameter aus BOM ableitbar?
- I²C-Adresse + Pull-up Konsistenz

### 5.2 nRF54L15 MCU
- VDD-Window 1.7–3.6 V (passt zu nPM1300-LDO)
- DEC1/DEC2/DEC4-Caps (interne LDO-Decoupling)
- DCC-Pin Beschaltung (DC/DC vs LDO-Mode)
- nRESET-RC korrekt (10 kΩ + 100 nF)
- 32 MHz Pierce Caps für gegebenen XTAL
- BLE-TX-Peak (~25 mA bei 0 dBm DC/DC) im Strombudget
- SWD-Connector vorhanden
- Antenna-Match: π/L vorhanden, S11 < -10 dB @ 2.45 GHz

### 5.3 SX1262 LoRa
- VDD/VDD_IN/VDD_XOSC Decoupling
- DIO2 → RF-Switch-Steuerung verbunden?
- DCC-SW: 15 µH Induktor (DC/DC) oder LDO-Mode konsistent
- TX-Peak ~120 mA → Strombudget + R_int-Drop am Akku
- π-Match Komponenten gegen Semtech AN-1200.13 Reference Design
- TCXO-Optional + DIO3-Spannung
- Referenzlayout-Diff: welche Pins gleich verbunden? Cap-Werte gleich?

### 5.4 MAX30001 Bio-AFE
- AVDD eigene Rail vom nPM1300 LDO (nicht von Buck!)
- AVDD/DVDD/OVDD im Datenblatt-Window
- ECGP/ECGN: Eingangs-RC + ESD-TVS (Low-Cap, <3 pF)
- BIASP/BIASN: Right-Leg-Drive korrekt
- AC-Coupling-Caps CAPP/CAPN: 0.05 Hz HP für ECG
- FCLK-Quelle (32.768 kHz von nRF oder eigener XTAL)
- SPI Level-Match zu nRF
- AFE-Bode-Sim: 0.05 Hz – 150 Hz mit Eingangsfilter

### 5.5 PVDF Charge Amplifier
- FET-Input OpAmp (keine BJT) — z.B. OPA320, ADA4530, LMP7715
- C_f und R_f Werte (HP-Cutoff bestimmt)
- Stabilität: Loop-Stability mit Eingangs-C_PVDF
- Noise: input-referred unter Sensor-Quell-Impedanz GΩ
- Guard-Ring im Layout (Tool-Hinweis fürs Layout)
- Shielding-Pfad

### 5.6 IMU mit gemischten Pegeln
- VDD vs VDDIO unterschiedlich → Level-Shifter (TXS0108 oder ähnlich) nötig?
- Interrupt-Pin Pull-up auf VDDIO-Level
- SPI-Mode-Lock: CS-Pull-up
- Decoupling pro VDD + VDDIO

### 5.7 Mund-Elektroden-Sicherheit (IEC 60601-1 Pre-Check)
- Galvanische Trennung vom USB? (während Ladung Patient verbunden? → Risiko)
- DC-Block-Caps in jeder Patientenleitung
- Strombegrenzungs-R + Schottky-Clamps
- DC-Leakage Worst-Case < 10 µA normal / 50 µA SF
- AC-Leakage über DC-Block-Caps bei Mains-Frequenz
- ESD-TVS auf allen Patientenleitungen
- Compliance-Voltage zu Patient

### 5.8 Pogo / Batterie
- Reverse-Polarity-Schutz (Schottky oder Ideal-Diode MOSFET)
- TVS am Pogo-Pad
- Inrush-Strom bei Aufsetzen
- NTC-Verschaltung für Lade-Tempsense
- C-Rate <= 1C
- Sag-Sim bei BLE/LoRa-TX-Peak

---

## 6. Phasen-Plan

### Phase 0 — Foundation (Wochenende)
- Monorepo-Bootstrap mit `uv workspace`
- `eda-cdm` Pydantic-Schema + Tests
- `eda-ingest-bom` (CSV/XLSX)
- `eda-ingest-eagle` (Eagle XML-Parser, .sch und .brd)
- Beispiel-CDM aus SM1 V1 erzeugen
- CI-Skeleton (lint, type-check, test)

### Phase 1 — Static Rule Engine (Woche 1)
- `eda-rules` Engine (Pack-Loader, Executor, Finding-Schema)
- Rule-Packs: **nPM1300, nRF54L15** (vollständig)
- `eda-analysis`: Power-Tree, Decoupling-Sufficiency, I/O-Levels, Strombudget
- `eda-cli` mit Markdown-Report
- E2E-Test gegen SM1 V1: muss reale Findings produzieren

### Phase 2 — Bio + Safety (Woche 2)
- Rule-Packs: **MAX30001, IMU (LSM6DSV), PVDF-OpAmp (OPA320 + ADA4530)**
- `eda-safety` Patient-Safety-Auditor mit IEC-60601-Regeln
- `eda-bom-lifecycle` über Octopart-API
- Reference-Design-Diff für MAX30001

### Phase 3 — Calc-Library + Simulation Layer (Woche 3–4)
- `eda-calc`: Domänen 1–6, 8, 9, 13, 15 implementieren (LDO, Buck, Decoupling, Filter, OpAmp, ADC, Crystal, Battery, Sequencing, Signal-Integrity)
- `eda-sim-spice` (PySpice + ngspice headless)
- Sim-Builders: LDO-Anlauf, AFE-Bode, PVDF Charge-Amp, PDN-Z(f), Brownout
- Power-Up-Sequencing-Sim
- Reports mit eingebetteten Plots
- Hinweis: Phase 1 nutzt bereits ein Skelett-Subset von `eda-calc` (einfache Threshold-/Pin-Checks ohne Sim); Phase 3 macht die Bibliothek voll-funktional

### Phase 4 — RF Layer (Woche 5)
- `eda-calc` Domänen 7 (RF Matching), 11 (EMC), 12 (ESD), 14 (Patient-Safety bereits in Phase 2 angeschnitten, hier Sim-erweitert)
- Rule-Pack: **SX1262** + RF-Switch
- `eda-sim-rf` (scikit-rf für π-Match-Validierung)
- VNA-Touchstone-Import + Diff
- Reference-Layout-Diff gegen Semtech-EVB

### Phase 5 — UX & Distribution (Woche 6)
- `eda-reporting` PDF mit reportlab
- `eda-web` Streamlit-Frontend (Drag-and-Drop Eagle-Projekt → Report)
- JUnit-XML CI-Integration
- Versionierung + PyPI-Release-Pipeline
- Docs (Sphinx, autogenerate calc-reference aus Docstrings)

### Phase 6 — Layout-Layer (Optional, später)
- Gerber/Eagle-BRD-Ingest
- Antenna-Keep-out-Check
- Decoupling-Distance-Check (Cap-zu-Pin)
- AFE-Bereich-Trennung von Switching-Sektion
- Trace-Width-Validation (IPC-2152)

### Phase 7 — Erweiterte Sim (Optional)
- Monte-Carlo über BOM-Toleranzen
- Inrush-Detailed Sim mit Mosfet-Modellen
- EMI-Filter-Synthese

---

## 7. Tech-Stack

| Layer | Technologie | Begründung |
|---|---|---|
| Sprache | Python 3.12 | Ökosystem für EDA/Sim/RF stark |
| Package-Manager | `uv` mit Workspaces | Schnell, stabile Workspaces seit Q1 2025 |
| Type-Check | pyright (strict) | Schnellster, beste Inference |
| Test | pytest + hypothesis | Property-Based für `eda-calc` essentiell |
| Lint/Format | ruff | Single-Tool, schnell |
| Pydantic | v2 | CDM-Schema, Rule-Pack-Validation |
| Sim SPICE | PySpice + ngspice (CLI fallback LTspice) | Open, Linux-tauglich |
| Sim RF | scikit-rf | Standard für RF-Python |
| EDA-Parse | `xml.etree` (Eagle native XML) | Kein extra dep nötig |
| Report PDF | reportlab + matplotlib | Plot-Embedding |
| Report Web | Streamlit (Phase 5) | Schnellster Weg zu Frontend |
| CI | GitHub Actions | Standard |
| Octopart | requests + httpx | API für Lifecycle |

---

## 8. Risiken & Mitigation

| Risiko | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Eagle-XML-Format ändert sich zwischen Versionen | mittel | mittel | Versionskonform parsen, multi-version-Testfiles |
| Rule-Packs zu schreiben dauert lang (4–8h/IC) | hoch | mittel | Mit nPM1300+nRF54L15 starten, inkrementell |
| nPM1300/nRF54L15 sehr neu — Errata-Sheets ändern sich | mittel | hoch | Datasheet-Versions-Tag im Rule-Pack, Update-Skript |
| PySpice + ngspice Cross-Plattform fragil | mittel | mittel | Docker-Container für reproduzierbare Sim-Umgebung |
| Patient-Safety berührt Regulatorik | hoch | sehr hoch | Tool zertifiziert nicht — produziert Pre-Check + Hinweise; klares Disclaimer |
| Octopart API-Kosten | niedrig | niedrig | Caching, free-tier ausreichend für ein User-Team |
| Sim ≠ Realität (EMV, Antennen-Detuning) | hoch | mittel | Ehrliche Reports, Hinweise auf empirische Verifikation |
| Scope-Creep "Tool soll auch Layout machen" | hoch | hoch | Phase 6+ klar als Stretch-Goal |

---

## 9. Erfolgskriterien

**MVP-Erfolg (Ende Phase 2):**
- SM1 V1 Eagle-Projekt importierbar
- Tool produziert ≥10 substanzielle Findings auf realem Design
- Mindestens 3 davon hätten in echtem Bring-up Zeit gespart
- nPM1300- und nRF54L15-Rule-Packs vollständig
- Patient-Safety Pre-Check lauffähig

**Tool-Erfolg (Ende Phase 4):**
- Closed-Loop-Sim: Tool meldet "Decoupling zu schwach" und schlägt konkret Cap vor, Sim bestätigt Verbesserung
- RF-Match S11 < -10 dB für SX1262 verifizierbar gegen scikit-rf-Sim
- Report-PDF mit eingebetteten Plots, präsentationsfähig
- Erste externe Hardware-Iteration (SM1 V2 oder neues Projekt) bestanden mit weniger Bring-up-Zeit als V1

**Mid-Term-Erfolg (3–6 Monate):**
- `eda-calc` als eigenständige Library benutzbar
- 3+ ICs/Quartal in Rule-Pack-Bibliothek eingepflegt
- CI-Integration: PCB-Branch lässt Tool laufen, blockt Merge bei kritischen Findings

---

## 10. Offene Fragen / nächste Entscheidungen

1. **Repo-Standort:** Auf `/Volumes/Extreme SSD/Somatric/` (per Memory) oder im normalen Home-Repo-Bereich? → Empfehlung: SSD, mit Github-Remote.
2. **Lizenz:** Intern / Open-Source ab Phase X? — kann später entschieden werden, aber MIT/Apache-2.0 wären typisch.
3. **Datasheet-Distribution:** Datenblätter selbst dürfen nicht ins Public-Repo (Copyright), aber Links + extrahierte Rule-Packs schon. Klären falls Open-Source.
4. **Eagle-Version:** Welche Eagle-Version genau (Autodesk Eagle 9.x / Fusion 360 Electronics 2.x)? Beide nutzen ähnliches XML aber leicht unterschiedlich.
5. **Erste Iteration:** Lieber tief auf nPM1300 + nRF54L15 fokussieren, oder breit (alle 8 ICs grob) und dann vertiefen?

---

## 11. Glossar

- **AFE** — Analog Front End
- **BLE** — Bluetooth Low Energy
- **CDM** — Canonical Design Model (Tool-intern)
- **CCM / DCM** — Continuous / Discontinuous Conduction Mode (Buck)
- **DRC / ERC** — Design / Electrical Rule Check
- **EVK / DK / EVB** — Evaluation Kit / Development Kit / Evaluation Board (Hersteller-Referenz)
- **GBW** — Gain-Bandwidth Product (OpAmp)
- **HFXTAL / LFXTAL** — High / Low-Frequency Crystal
- **IPC** — Industrieverband, EE-Manufacturing-Standards
- **MFB** — Multiple Feedback (Filter-Topologie)
- **MLCC** — Multi-Layer Ceramic Capacitor
- **MPN** — Manufacturer Part Number
- **OCV** — Open-Circuit Voltage (Battery)
- **PDN** — Power Delivery Network
- **PSRR** — Power Supply Rejection Ratio
- **PVDF** — Polyvinylidene Fluoride (piezoelektrischer Film)
- **SAR / ΔΣ** — Successive Approximation / Sigma-Delta ADC
- **SI / PI** — Signal / Power Integrity
- **SoC** — State of Charge
- **TIA** — Trans-Impedance Amplifier
- **TVS** — Transient Voltage Suppressor
- **VSWR** — Voltage Standing Wave Ratio
