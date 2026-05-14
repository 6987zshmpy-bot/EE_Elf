# sm1-review

Configuration & glue for running `somatric-eda` against **SM1 V1** — the first-generation Somatric mouthguard mainboard.

## Files

- `config/project.yaml` — paths, project metadata, which rule-packs to apply
- `config/power_tree.yaml` — declared power tree (rails, sources, consumers)
- `config/current_budget.yaml` — per-consumer current expectations
- `reports/` — generated outputs (gitignored except `.gitkeep`)

## Usage (planned, Phase 1)

```bash
uv run eda review apps/sm1-review/config/project.yaml
```

This loads the Fusion-360 project referenced in `project.yaml`, runs all rule-packs and analyses, and writes a Markdown report to `apps/sm1-review/reports/`.
