"""Smoke test — verifies package imports."""

import eda_analysis


def test_version_present() -> None:
    assert eda_analysis.__version__ == "0.0.1"
