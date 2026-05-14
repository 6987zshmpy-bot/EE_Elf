"""Verify the `eda` console script is installed and runs."""

import subprocess
import sys


def test_eda_help() -> None:
    """Invoke the entry point via the venv's `eda` script."""
    result = subprocess.run(
        [sys.executable, "-m", "eda_cli.main", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "ingest" in result.stdout
