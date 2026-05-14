"""Smoke test — verifies package imports."""

import eda_reporting


def test_version_present() -> None:
    assert eda_reporting.__version__ == "0.0.1"
