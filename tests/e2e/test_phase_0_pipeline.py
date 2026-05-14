"""End-to-end test: tiny fixture project → CLI invocation → loaded Design."""
from pathlib import Path
from textwrap import dedent

from click.testing import CliRunner
from eda_cdm import load_design
from eda_cli.main import cli

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
EAGLE_FIXTURE = (
    REPO_ROOT / "packages" / "eda-ingest-eagle" / "tests" / "fixtures" / "tiny.sch"
)
BOM_FIXTURE = (
    REPO_ROOT / "packages" / "eda-ingest-bom" / "tests" / "fixtures" / "sample_bom.csv"
)


def test_full_pipeline_against_fixtures(tmp_path: Path) -> None:
    """Run the CLI end-to-end and assert the produced design.yaml is valid."""
    (tmp_path / "tiny.sch").write_bytes(EAGLE_FIXTURE.read_bytes())
    (tmp_path / "sample_bom.csv").write_bytes(BOM_FIXTURE.read_bytes())
    (tmp_path / "tiny.brd").write_text("<eagle/>\n", encoding="utf-8")
    (tmp_path / "project.yaml").write_text(
        dedent(
            """
            project:
              name: E2E
              description: Phase 0 pipeline smoke test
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

    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["ingest", str(tmp_path / "project.yaml"), "--out", str(tmp_path / "design.yaml")],
    )
    assert result.exit_code == 0, result.output

    design = load_design(tmp_path / "design.yaml")
    assert design.project.name == "E2E"
    assert design.components["U1"].mpn == "NRF54L15-QFAA-R"
    # BOM enrichment should have brought in manufacturer
    assert design.components["U1"].attributes.get("manufacturer") == "Nordic"
    # Capacitor was matched: dielectric from BOM
    assert design.components["C1"].attributes.get("dielectric") == "X5R"
