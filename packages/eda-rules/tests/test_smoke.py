"""Smoke test — verifies package imports."""

import eda_rules


def test_version_present() -> None:
    assert eda_rules.__version__ == "0.0.1"
