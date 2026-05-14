"""Extract library device <connect> elements from an Eagle schematic.

The result is a dict keyed by ``(library, deviceset, device)`` mapping to
the tuple of ``EagleConnect`` entries for that device. Used to resolve a
schematic-level (gate, pin) pair to its physical footprint pad.
"""

from __future__ import annotations

from xml.etree.ElementTree import Element

from eda_ingest_eagle.types import EagleConnect

ConnectKey = tuple[str, str, str]


def extract_connects(root: Element) -> dict[ConnectKey, tuple[EagleConnect, ...]]:
    """Return a mapping of (library, deviceset, device) → connects."""
    result: dict[ConnectKey, tuple[EagleConnect, ...]] = {}
    for lib_el in root.iterfind("./drawing/schematic/libraries/library"):
        lib_name = lib_el.get("name", "")
        for ds_el in lib_el.iterfind("./devicesets/deviceset"):
            ds_name = ds_el.get("name", "")
            for dev_el in ds_el.iterfind("./devices/device"):
                dev_name = dev_el.get("name", "")
                entries: list[EagleConnect] = []
                for c_el in dev_el.iterfind("./connects/connect"):
                    entries.append(
                        EagleConnect(
                            gate=c_el.get("gate", ""),
                            pin=c_el.get("pin", ""),
                            pad=c_el.get("pad", ""),
                        )
                    )
                if entries:
                    result[(lib_name, ds_name, dev_name)] = tuple(entries)
    return result
