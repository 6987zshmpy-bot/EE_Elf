"""Tests for eda_ingest_bom.types."""

import pytest
from eda_ingest_bom.types import BomRow
from pydantic import ValidationError


def test_bomrow_minimal() -> None:
    row = BomRow(refdes="U1", mpn="NRF54L15")
    assert row.refdes == "U1"
    assert row.mpn == "NRF54L15"
    assert row.value is None
    assert row.package is None
    assert row.dnp is False


def test_bomrow_full() -> None:
    row = BomRow(
        refdes="C1",
        mpn="CL05A106MQ5NUNC",
        value="10uF",
        package="0402",
        manufacturer="Samsung",
        tolerance="20%",
        voltage_rating="10V",
        dielectric="X5R",
        dnp=False,
        attributes={"lifecycle": "active"},
    )
    assert row.attributes["lifecycle"] == "active"
    assert row.tolerance == "20%"


def test_bomrow_rejects_empty_refdes() -> None:
    with pytest.raises(ValidationError):
        BomRow(refdes="", mpn="X")
