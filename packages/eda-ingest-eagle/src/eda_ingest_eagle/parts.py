"""Extract <part> elements from an Eagle/Fusion 360 schematic XML root."""

from __future__ import annotations

from xml.etree.ElementTree import Element

from eda_ingest_eagle.types import EaglePart


def extract_parts(root: Element) -> tuple[EaglePart, ...]:
    """Return all parts in the schematic.

    ``root`` is the top-level ``<eagle>`` element. The function descends
    into ``drawing/schematic/parts/part`` and collects each part with its
    ``<attribute>`` children flattened into ``EaglePart.attributes``.
    """
    parts: list[EaglePart] = []
    for part_el in root.iterfind("./drawing/schematic/parts/part"):
        name = part_el.get("name", "")
        attributes: dict[str, str] = {}
        for attr_el in part_el.iterfind("./attribute"):
            attr_name = attr_el.get("name")
            attr_value = attr_el.get("value")
            if attr_name is not None and attr_value is not None:
                attributes[attr_name] = attr_value
        parts.append(
            EaglePart(
                name=name,
                library=part_el.get("library", ""),
                deviceset=part_el.get("deviceset", ""),
                device=part_el.get("device", ""),
                value=part_el.get("value"),
                attributes=attributes,
            )
        )
    return tuple(parts)
