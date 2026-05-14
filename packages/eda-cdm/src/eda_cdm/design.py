"""Design root model — the top-level Canonical Design Model object."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

from eda_cdm.component import Component
from eda_cdm.net import Net
from eda_cdm.power import CurrentBudgetEntry, PowerDomain
from eda_cdm.project import ProjectMeta


class Design(BaseModel):
    """The complete Canonical Design Model for one PCB.

    All downstream analyses (rule checks, simulation, reporting) consume
    a ``Design`` instance and nothing else from the user's source files.
    This makes the rest of the toolkit agnostic to the input EDA format.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    project: ProjectMeta
    components: dict[str, Component] = Field(default_factory=dict)
    nets: dict[str, Net] = Field(default_factory=dict)
    power_tree: tuple[PowerDomain, ...] = ()
    current_budget: tuple[CurrentBudgetEntry, ...] = ()

    @model_validator(mode="after")
    def _refdes_keys_match(self) -> Design:
        for key, comp in self.components.items():
            if comp.refdes != key:
                msg = f"components key {key!r} does not match component refdes {comp.refdes!r}"
                raise ValueError(msg)
        for key, net in self.nets.items():
            if net.name != key:
                msg = f"nets key {key!r} does not match net name {net.name!r}"
                raise ValueError(msg)
        return self
