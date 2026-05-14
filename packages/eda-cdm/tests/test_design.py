"""Tests for eda_cdm.design."""
import pytest
from pydantic import ValidationError

from eda_cdm.component import Component, Pin
from eda_cdm.design import Design
from eda_cdm.net import Net, NetRole, PinRef
from eda_cdm.power import CurrentBudgetEntry, PowerDomain
from eda_cdm.project import ProjectMeta


def _meta() -> ProjectMeta:
    return ProjectMeta(name="Test", description="Test design")


def test_design_minimal() -> None:
    design = Design(project=_meta())
    assert design.components == {}
    assert design.nets == {}
    assert design.power_tree == ()
    assert design.current_budget == ()


def test_design_full() -> None:
    u1 = Component(
        refdes="U1",
        package="QFN48",
        mpn="NRF54L15",
        pins={"VDD": Pin(name="VDD", net="3V3"), "GND": Pin(name="GND", net="GND")},
    )
    net_3v3 = Net(
        name="3V3",
        role=NetRole.POWER,
        voltage_nominal=3.3,
        pins=(PinRef(refdes="U1", pin="VDD"),),
    )
    rail = PowerDomain(name="3V3", source="U2", voltage=3.3, max_current=0.2)
    budget = CurrentBudgetEntry(consumer_id="U1_3V3", typ_ma=3.0, peak_ma=25.0)

    design = Design(
        project=_meta(),
        components={"U1": u1},
        nets={"3V3": net_3v3},
        power_tree=(rail,),
        current_budget=(budget,),
    )
    assert design.components["U1"].mpn == "NRF54L15"
    assert design.nets["3V3"].role is NetRole.POWER


def test_design_rejects_unknown_field() -> None:
    with pytest.raises(ValidationError):
        Design(project=_meta(), typo="x")  # type: ignore[call-arg]


def test_design_component_refdes_must_match_key() -> None:
    u1 = Component(refdes="U2", package="X")  # refdes "U2" but stored under "U1"
    with pytest.raises(ValidationError):
        Design(project=_meta(), components={"U1": u1})


def test_design_net_name_must_match_key() -> None:
    net = Net(name="VBAT")
    with pytest.raises(ValidationError):
        Design(project=_meta(), nets={"3V3": net})
