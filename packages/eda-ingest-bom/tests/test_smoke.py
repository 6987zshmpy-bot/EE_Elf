"""Smoke test — verifies package imports."""

import eda_ingest_bom


def test_version_present() -> None:
    assert eda_ingest_bom.__version__ == "0.0.1"
