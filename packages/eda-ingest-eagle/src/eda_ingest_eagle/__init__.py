"""Fusion 360 / Eagle .sch parser → CDM bridge."""

from eda_ingest_eagle.schematic import parse_schematic
from eda_ingest_eagle.to_cdm import to_cdm
from eda_ingest_eagle.types import (
    EagleConnect,
    EagleNet,
    EaglePart,
    EaglePinRef,
    EagleSchematic,
)

__version__ = "0.0.1"

__all__ = [
    "EagleConnect",
    "EagleNet",
    "EaglePart",
    "EaglePinRef",
    "EagleSchematic",
    "__version__",
    "parse_schematic",
    "to_cdm",
]
