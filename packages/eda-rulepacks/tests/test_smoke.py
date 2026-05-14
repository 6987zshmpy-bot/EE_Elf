"""Smoke test — verifies rule-pack data directory exists."""

from pathlib import Path


def test_data_dir_present() -> None:
    data_dir = Path(__file__).resolve().parent.parent / "data"
    assert data_dir.is_dir()
