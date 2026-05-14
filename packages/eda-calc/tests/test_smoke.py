"""Smoke test — verifies package imports."""

import eda_calc


def test_version_present() -> None:
    assert eda_calc.__version__ == "0.0.1"
