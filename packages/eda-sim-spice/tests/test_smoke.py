"""Smoke test — verifies package imports."""

import eda_sim_spice


def test_version_present() -> None:
    assert eda_sim_spice.__version__ == "0.0.1"
