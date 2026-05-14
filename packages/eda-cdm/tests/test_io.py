"""Tests for eda_cdm.io — YAML serialization round-trip."""
from pathlib import Path

import pytest

from eda_cdm.component import Component, Pin
from eda_cdm.design import Design
from eda_cdm.io import load_design, save_design
from eda_cdm.net import Net, NetRole
from eda_cdm.project import ProjectMeta

FIXTURES = Path(__file__).parent / "fixtures"


def test_load_tiny_design() -> None:
    design = load_design(FIXTURES / "tiny_design.yaml")
    assert design.project.name == "Tiny"
    assert "U1" in design.components
    assert design.components["U1"].mpn == "NRF54L15"
    assert design.nets["3V3"].role is NetRole.POWER
    assert design.nets["3V3"].voltage_nominal == pytest.approx(3.3)


def test_round_trip(tmp_path: Path) -> None:
    original = Design(
        project=ProjectMeta(name="RT", description="Round-trip test"),
        components={
            "U1": Component(
                refdes="U1",
                package="QFN48",
                mpn="NRF54L15",
                pins={"VDD": Pin(name="VDD", net="3V3")},
            )
        },
        nets={"3V3": Net(name="3V3", role=NetRole.POWER, voltage_nominal=3.3)},
    )
    out = tmp_path / "design.yaml"
    save_design(original, out)
    reloaded = load_design(out)
    assert reloaded == original


def test_load_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_design(tmp_path / "nonexistent.yaml")
