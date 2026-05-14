"""Tests for eda_cdm.project."""
from pathlib import Path

import pytest
from pydantic import ValidationError

from eda_cdm.project import ProjectConfig, ProjectMeta, ProjectSources


def test_project_meta_minimal() -> None:
    meta = ProjectMeta(name="SM1 V1", description="Mainboard")
    assert meta.name == "SM1 V1"
    assert meta.hardware_iteration is None


def test_project_meta_with_iteration() -> None:
    meta = ProjectMeta(name="SM1 V1", description="...", hardware_iteration="V1")
    assert meta.hardware_iteration == "V1"


def test_project_sources_paths() -> None:
    sources = ProjectSources(
        schematic=Path("SM1.sch"),
        board=Path("SM1.brd"),
        bom=Path("SM1.csv"),
    )
    assert sources.schematic == Path("SM1.sch")


def test_project_config_minimal() -> None:
    cfg = ProjectConfig(
        project=ProjectMeta(name="X", description="Y"),
        sources=ProjectSources(
            schematic=Path("a.sch"), board=Path("a.brd"), bom=Path("a.csv")
        ),
    )
    assert cfg.rule_packs == ()
    assert cfg.analyses == {}
    assert cfg.simulations == {}


def test_project_config_rejects_unknown_field() -> None:
    with pytest.raises(ValidationError):
        ProjectConfig(  # type: ignore[call-arg]
            project=ProjectMeta(name="X", description="Y"),
            sources=ProjectSources(
                schematic=Path("a.sch"), board=Path("a.brd"), bom=Path("a.csv")
            ),
            typo="bad",
        )
