"""Type model for one BOM row.

A ``BomRow`` is the normalized representation of one line in the input BOM,
independent of file format (CSV / XLSX) and column naming.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class BomRow(BaseModel):
    """One BOM line item, normalized to a stable shape."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    refdes: str = Field(min_length=1)
    mpn: str
    value: str | None = None
    package: str | None = None
    manufacturer: str | None = None
    tolerance: str | None = None
    voltage_rating: str | None = None
    dielectric: str | None = None
    dnp: bool = False
    attributes: dict[str, str] = Field(default_factory=dict)
