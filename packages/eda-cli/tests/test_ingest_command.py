"""End-to-end test for `eda ingest`."""

from pathlib import Path
from textwrap import dedent

import yaml
from click.testing import CliRunner
from eda_cdm import Design, load_design
from eda_cli.main import cli

# test file lives at packages/eda-cli/tests/test_ingest_command.py
# 3 parents -> repo/packages/ ; then sibling-package fixtures
_PACKAGES = Path(__file__).resolve().parent.parent.parent
EAGLE_FIXTURE = _PACKAGES / "eda-ingest-eagle" / "tests" / "fixtures" / "tiny.sch"
BOM_FIXTURE = _PACKAGES / "eda-ingest-bom" / "tests" / "fixtures" / "sample_bom.csv"


def _make_project(tmp_path: Path) -> Path:
    """Build a project.yaml that points at the fixture .sch + .csv."""
    sch_dst = tmp_path / "tiny.sch"
    bom_dst = tmp_path / "sample_bom.csv"
    sch_dst.write_bytes(EAGLE_FIXTURE.read_bytes())
    bom_dst.write_bytes(BOM_FIXTURE.read_bytes())

    # Build a board placeholder (Phase 0 does not parse it but project.yaml requires it)
    board = tmp_path / "tiny.brd"
    board.write_text("<eagle/>\n", encoding="utf-8")

    project = tmp_path / "project.yaml"
    project.write_text(
        dedent(
            """
            project:
              name: Fixture
              description: CLI ingest test
              hardware_iteration: V1
            sources:
              schematic: ./tiny.sch
              board: ./tiny.brd
              bom: ./sample_bom.csv
            rule_packs: []
            analyses: {}
            simulations: {}
            report: {}
            """
        ).lstrip(),
        encoding="utf-8",
    )
    return project


def test_ingest_writes_design_yaml(tmp_path: Path) -> None:
    project = _make_project(tmp_path)
    out = tmp_path / "design.yaml"
    runner = CliRunner()
    result = runner.invoke(cli, ["ingest", str(project), "--out", str(out)])
    assert result.exit_code == 0, result.output
    assert out.exists()

    design: Design = load_design(out)
    assert design.project.name == "Fixture"
    assert "U1" in design.components
    assert design.components["U1"].mpn == "NRF54L15-QFAA-R"
    assert design.nets["3V3"].pins  # at least one pin attached


def test_ingest_missing_project(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["ingest", str(tmp_path / "nope.yaml")])
    assert result.exit_code != 0
    assert "not found" in result.output.lower() or "missing" in result.output.lower()


def test_ingest_default_out_path(tmp_path: Path) -> None:
    project = _make_project(tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["ingest", str(project)])
    assert result.exit_code == 0, result.output
    default_out = tmp_path / "design.yaml"
    assert default_out.exists()
    # Sanity-check the YAML loads as a Design
    yaml.safe_load(default_out.read_text(encoding="utf-8"))
