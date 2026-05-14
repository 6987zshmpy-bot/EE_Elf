"""Project-level configuration models — the YAML the user maintains.

Read from ``apps/<name>/config/project.yaml`` by ``eda_cdm.io.load_project_config``.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class ProjectMeta(BaseModel):
    """High-level project identity."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    description: str
    hardware_iteration: str | None = None


class ProjectSources(BaseModel):
    """File-system paths to the design source artifacts."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    schematic: Path
    board: Path
    bom: Path


class ProjectConfig(BaseModel):
    """The full ``project.yaml`` schema.

    Paths in ``sources`` are resolved relative to the YAML file's directory
    by ``eda_cdm.io.load_project_config``.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    project: ProjectMeta
    sources: ProjectSources
    rule_packs: tuple[str, ...] = ()
    analyses: dict[str, bool] = Field(default_factory=dict)
    simulations: dict[str, bool] = Field(default_factory=dict)
    report: dict[str, str] = Field(default_factory=dict)
