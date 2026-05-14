"""Extract <net> elements (with all <segment><pinref>) from a schematic."""

from __future__ import annotations

from xml.etree.ElementTree import Element

from eda_ingest_eagle.types import EagleNet, EaglePinRef


def extract_nets(root: Element) -> tuple[EagleNet, ...]:
    """Return all nets in the schematic, across all sheets.

    Each net aggregates pinrefs from every ``<segment>`` in every
    ``<sheet>``; segment boundaries are not preserved because they have
    no electrical meaning.
    """
    nets: list[EagleNet] = []
    seen: dict[str, set[EaglePinRef]] = {}

    for net_el in root.iterfind("./drawing/schematic/sheets/sheet/nets/net"):
        name = net_el.get("name", "")
        bucket = seen.setdefault(name, set())
        for pinref_el in net_el.iterfind("./segment/pinref"):
            bucket.add(
                EaglePinRef(
                    part=pinref_el.get("part", ""),
                    gate=pinref_el.get("gate", ""),
                    pin=pinref_el.get("pin", ""),
                )
            )

    for name, refs in seen.items():
        nets.append(
            EagleNet(
                name=name,
                pin_refs=tuple(sorted(refs, key=lambda r: (r.part, r.gate, r.pin))),
            )
        )
    return tuple(sorted(nets, key=lambda n: n.name))
