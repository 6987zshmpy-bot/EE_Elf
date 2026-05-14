"""`eda ingest` — load a project, parse schematic + BOM, emit normalized design.yaml."""

from __future__ import annotations

from pathlib import Path

import click

from eda_cdm import Design, load_project_config, save_design
from eda_ingest_bom import parse_bom
from eda_ingest_eagle import parse_schematic, to_cdm


@click.command(help="Ingest a project: parse schematic + BOM, emit normalized design.yaml.")
@click.argument("project_yaml", type=click.Path(exists=False, dir_okay=False, path_type=Path))
@click.option(
    "--out",
    type=click.Path(dir_okay=False, path_type=Path),
    default=None,
    help="Output design.yaml path. Defaults to <project-dir>/design.yaml.",
)
def ingest(project_yaml: Path, out: Path | None) -> None:
    """Run the Phase 0 ingest pipeline.

    Pipeline:
      1. Load ``project.yaml`` (validates schema, resolves source paths).
      2. Parse the Fusion 360 / Eagle ``.sch`` into an EagleSchematic.
      3. Parse the BOM (.csv or .xlsx) into BomRow records.
      4. Bridge Eagle → CDM (Component + Net mappings).
      5. Enrich Components with BOM data (manufacturer, dielectric, ...).
      6. Build the Design and write to ``--out`` (or ``<project-dir>/design.yaml``).
    """
    if not project_yaml.exists():
        msg = f"Project YAML not found: {project_yaml}"
        raise click.ClickException(msg)

    cfg = load_project_config(project_yaml)

    click.echo(f"→ Parsing schematic: {cfg.sources.schematic}")
    sch = parse_schematic(cfg.sources.schematic)

    click.echo(f"→ Parsing BOM: {cfg.sources.bom}")
    bom_rows = parse_bom(cfg.sources.bom)

    click.echo("→ Building CDM …")
    components, nets = to_cdm(sch)

    # Enrich components with BOM data (overlay manufacturer, dielectric, etc.)
    bom_by_refdes = {row.refdes: row for row in bom_rows}
    enriched: dict[str, object] = {}
    for refdes, comp in components.items():
        row = bom_by_refdes.get(refdes)
        if row is None:
            enriched[refdes] = comp
            continue
        merged_attrs = dict(comp.attributes)
        if row.manufacturer:
            merged_attrs.setdefault("manufacturer", row.manufacturer)
        if row.tolerance:
            merged_attrs.setdefault("tolerance", row.tolerance)
        if row.voltage_rating:
            merged_attrs.setdefault("voltage_rating", row.voltage_rating)
        if row.dielectric:
            merged_attrs.setdefault("dielectric", row.dielectric)
        if row.dnp:
            merged_attrs["dnp"] = "true"
        enriched[refdes] = comp.model_copy(
            update={
                "mpn": comp.mpn or row.mpn,
                "value": comp.value or row.value,
                "attributes": merged_attrs,
            },
        )

    design = Design(
        project=cfg.project,
        components=enriched,  # type: ignore[arg-type]
        nets=nets,
    )

    output_path = out if out is not None else project_yaml.parent / "design.yaml"
    save_design(design, output_path)
    click.echo(f"✓ Wrote design.yaml → {output_path}")
    click.echo(
        f"  Components: {len(design.components)} · Nets: {len(design.nets)} · "
        f"BOM rows merged: {sum(1 for r in components if r in bom_by_refdes)}"
    )
