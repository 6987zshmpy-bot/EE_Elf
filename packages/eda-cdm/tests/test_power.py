"""Tests for eda_cdm.power."""

import pytest
from eda_cdm.power import CurrentBudgetEntry, PowerDomain
from pydantic import ValidationError


def test_power_domain_minimal() -> None:
    rail = PowerDomain(name="3V3", source="external", voltage=3.3, max_current=0.5)
    assert rail.name == "3V3"
    assert rail.source == "external"
    assert rail.voltage == pytest.approx(3.3)
    assert rail.max_current == pytest.approx(0.5)
    assert rail.consumers == ()
    assert rail.voltage_range is None


def test_power_domain_with_range() -> None:
    rail = PowerDomain(
        name="VBAT",
        source="BT1",
        voltage=3.7,
        voltage_range=(3.0, 4.2),
        max_current=1.0,
        consumers=("U1",),
    )
    assert rail.voltage_range == (3.0, 4.2)
    assert rail.consumers == ("U1",)


def test_power_domain_rejects_negative_voltage() -> None:
    with pytest.raises(ValidationError):
        PowerDomain(name="X", source="ext", voltage=-1.0, max_current=0.1)


def test_power_domain_rejects_negative_current() -> None:
    with pytest.raises(ValidationError):
        PowerDomain(name="X", source="ext", voltage=3.3, max_current=-0.1)


def test_current_budget_entry_minimal() -> None:
    entry = CurrentBudgetEntry(consumer_id="U2_VBUCK1", typ_ma=3.0, peak_ma=25.0)
    assert entry.consumer_id == "U2_VBUCK1"
    assert entry.typ_ma == pytest.approx(3.0)
    assert entry.peak_ma == pytest.approx(25.0)
    assert entry.peak_duration_us is None


def test_current_budget_entry_peak_at_least_typ() -> None:
    with pytest.raises(ValidationError):
        CurrentBudgetEntry(consumer_id="X", typ_ma=10.0, peak_ma=5.0)
