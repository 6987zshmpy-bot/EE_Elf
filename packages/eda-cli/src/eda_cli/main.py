"""CLI root group for the somatric-eda toolkit."""

from __future__ import annotations

import click

from eda_cli import __version__


@click.group(help="somatric-eda — design review & verification toolkit.")
@click.version_option(__version__, prog_name="eda")
def cli() -> None:
    """Root CLI group."""


def _register_commands() -> None:
    """Attach subcommands. Separate function so tests can re-import cleanly."""
    from eda_cli.commands.ingest import ingest  # noqa: PLC0415

    cli.add_command(ingest)


_register_commands()


if __name__ == "__main__":
    cli()
