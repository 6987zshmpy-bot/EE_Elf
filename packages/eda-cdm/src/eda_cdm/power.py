"""Power-domain and current-budget models for the Canonical Design Model."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PowerDomain(BaseModel):
    """One power rail in the design.

    ``source`` is the refdes of the IC that produces the rail, or
    "external" for rails entering from outside (USB, battery).
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    source: str
    voltage: float = Field(gt=0)
    voltage_range: tuple[float, float] | None = None
    max_current: float = Field(gt=0)
    consumers: tuple[str, ...] = ()


class CurrentBudgetEntry(BaseModel):
    """Expected current draw of one consumer on one rail.

    The ``consumer_id`` is a stable key (e.g. "U2_VBUCK1") that uniquely
    identifies the (component, rail) pair. ``peak_duration_us`` informs
    PDN target-impedance calculations.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    consumer_id: str
    typ_ma: float = Field(ge=0)
    peak_ma: float = Field(ge=0)
    peak_duration_us: float | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _peak_at_least_typ(self) -> CurrentBudgetEntry:
        if self.peak_ma < self.typ_ma:
            msg = (
                f"peak_ma ({self.peak_ma}) must be >= typ_ma ({self.typ_ma}) "
                f"for consumer {self.consumer_id!r}"
            )
            raise ValueError(msg)
        return self
