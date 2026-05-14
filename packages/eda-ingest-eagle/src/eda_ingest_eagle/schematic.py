"""High-level Fusion 360 / Eagle schematic parser entry point."""

from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

from eda_ingest_eagle.libraries import extract_connects
from eda_ingest_eagle.nets import extract_nets
from eda_ingest_eagle.parts import extract_parts
from eda_ingest_eagle.types import EagleSchematic


def parse_schematic(path: Path) -> EagleSchematic:
    """Parse one ``.sch`` file into an EagleSchematic.

    Raises:
        FileNotFoundError: if ``path`` does not exist.
        ValueError: if the file cannot be parsed as XML.
    """
    if not path.exists():
        msg = f"Schematic file not found: {path}"
        raise FileNotFoundError(msg)
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        msg = f"Failed to parse Eagle schematic XML: {path}: {exc}"
        raise ValueError(msg) from exc
    root = tree.getroot()
    return EagleSchematic(
        parts=extract_parts(root),
        nets=extract_nets(root),
        connects=extract_connects(root),
    )
