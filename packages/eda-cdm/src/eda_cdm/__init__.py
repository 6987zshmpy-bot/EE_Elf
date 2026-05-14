"""Canonical Design Model — Pydantic schemas for components, nets, power tree."""

from eda_cdm.component import Component, Pin
from eda_cdm.design import Design
from eda_cdm.io import load_design, load_project_config, save_design
from eda_cdm.net import Net, NetRole, PinRef
from eda_cdm.power import CurrentBudgetEntry, PowerDomain
from eda_cdm.project import ProjectConfig, ProjectMeta, ProjectSources

__version__ = "0.0.1"

__all__ = [
    "Component",
    "CurrentBudgetEntry",
    "Design",
    "Net",
    "NetRole",
    "Pin",
    "PinRef",
    "PowerDomain",
    "ProjectConfig",
    "ProjectMeta",
    "ProjectSources",
    "__version__",
    "load_design",
    "load_project_config",
    "save_design",
]
