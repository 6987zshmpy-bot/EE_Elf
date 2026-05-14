"""Shared fixtures for eda-ingest-bom tests."""

from pathlib import Path

import openpyxl
import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def sample_xlsx(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Build a fixture XLSX file once per session."""
    path = tmp_path_factory.mktemp("xlsx") / "sample_bom.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    assert ws is not None
    ws.append(
        [
            "Reference",
            "MPN",
            "Value",
            "Package",
            "Manufacturer",
            "Tolerance",
            "VoltageRating",
            "Dielectric",
            "DNP",
        ]
    )
    ws.append(["U1", "NRF54L15", "nRF54L15", "QFN48", "Nordic", "", "", "", "No"])
    ws.append(["C1", "CL05A106MQ5NUNC", "10uF", "0402", "Samsung", "20%", "10V", "X5R", "No"])
    ws.append(["C2", "GRM155R71H103KA88D", "10nF", "0402", "Murata", "10%", "50V", "X7R", "Yes"])
    wb.save(path)
    return path
