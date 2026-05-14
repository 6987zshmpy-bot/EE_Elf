"""Stub — real implementation lands in Task 23."""

import click


@click.command(help="Ingest a project: parse schematic + BOM, emit normalized design.yaml.")
def ingest() -> None:
    """Stub command."""
    click.echo("ingest stub")
