"""Eagle-native intermediate types.

These mirror the Eagle XML structure closely so the parser stays simple.
Bridge to CDM happens in ``to_cdm.py``.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class EaglePart(BaseModel):
    """One ``<part>`` element from the schematic."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str = Field(min_length=1)
    library: str
    deviceset: str
    device: str
    value: str | None = None
    attributes: dict[str, str] = Field(default_factory=dict)


class EaglePinRef(BaseModel):
    """One ``<pinref>`` inside a net segment.

    Identifies a pin by ``(part name, gate name, pin name)`` triple.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    part: str
    gate: str
    pin: str


class EagleNet(BaseModel):
    """One ``<net>`` element, with all its pin references collected."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    pin_refs: tuple[EaglePinRef, ...]


class EagleConnect(BaseModel):
    """One ``<connect>`` element inside a library device.

    Maps a (gate, pin) pair to a footprint pad number/name.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    gate: str
    pin: str
    pad: str


class EagleSchematic(BaseModel):
    """The full parsed Eagle/Fusion 360 schematic.

    ``connects`` is keyed by ``(library, deviceset, device)`` and maps to a
    list of (gate, pin) → pad mappings; the bridge to CDM uses it to fill
    each component's pin-to-pad table.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    parts: tuple[EaglePart, ...]
    nets: tuple[EagleNet, ...]
    connects: dict[tuple[str, str, str], tuple[EagleConnect, ...]] = Field(
        default_factory=dict,
    )
