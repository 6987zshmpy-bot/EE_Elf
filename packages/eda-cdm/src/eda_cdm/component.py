"""Component and Pin models for the Canonical Design Model.

A Component represents one instance of an electronic part on the design.
A Pin represents one physical connection of a component to a net.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Pin(BaseModel):
    """One pin of a component, mapped to a net.

    The pin ``name`` matches the schematic symbol pin name (e.g. "VDD").
    ``pad`` is the physical footprint pad (e.g. "A1", "23") and is optional
    because some sources only carry the schematic-level pin name.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    net: str
    pad: str | None = None


class Component(BaseModel):
    """One placed component instance on the schematic.

    ``refdes`` is the schematic reference designator (e.g. "U1", "C12").
    ``package`` is the footprint name (e.g. "QFN48", "0402").
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    refdes: str
    package: str
    mpn: str | None = None
    value: str | None = None
    pins: dict[str, Pin] = Field(default_factory=dict)
    attributes: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _pin_keys_match(self) -> Component:
        for key, pin in self.pins.items():
            if pin.name != key:
                msg = (
                    f"pins key {key!r} does not match pin name {pin.name!r}"
                    f" for component {self.refdes!r}"
                )
                raise ValueError(msg)
        return self
