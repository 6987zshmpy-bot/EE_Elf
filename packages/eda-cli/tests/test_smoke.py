"""Smoke test — verifies package imports."""

import eda_cli


def test_version_present() -> None:
    assert eda_cli.__version__ == "0.0.1"
