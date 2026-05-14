"""Smoke test — verifies package imports."""

import eda_safety


def test_version_present() -> None:
    assert eda_safety.__version__ == "0.0.1"
