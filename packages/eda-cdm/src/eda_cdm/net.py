"""Net and PinRef models for the Canonical Design Model.

A Net is one electrical connection between component pins.
A PinRef points to a specific (component, pin) pair on a net.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class NetRole(StrEnum):
    """High-level role classification for a net.

    Inferred during analysis from naming conventions and consumer/source
    pin types. Default at ingest time is ``SIGNAL``.
    """

    POWER = "power"
    GROUND = "ground"
    SIGNAL = "signal"
    DIFFPAIR_P = "diffpair_p"
    DIFFPAIR_N = "diffpair_n"
    CLOCK = "clock"


class PinRef(BaseModel):
    """A reference to one pin on one component."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    refdes: str
    pin: str


class Net(BaseModel):
    """One electrical net, connecting any number of component pins.

    ``voltage_nominal`` is populated for power/ground nets when known.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    role: NetRole = NetRole.SIGNAL
    voltage_nominal: float | None = None
    pins: tuple[PinRef, ...] = ()
