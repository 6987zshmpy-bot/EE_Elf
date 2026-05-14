"""Smoke test — verifies package imports."""

import eda_bom_lifecycle


def test_version_present() -> None:
    assert eda_bom_lifecycle.__version__ == "0.0.1"
