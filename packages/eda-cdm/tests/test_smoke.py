"""Smoke test — verifies package imports."""

import eda_cdm


def test_version_present() -> None:
    assert eda_cdm.__version__ == "0.0.1"
