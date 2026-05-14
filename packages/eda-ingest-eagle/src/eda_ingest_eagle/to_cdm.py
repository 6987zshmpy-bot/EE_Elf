"""Bridge from Eagle-native types to Canonical Design Model objects."""

from __future__ import annotations

from eda_cdm import Component, Net, Pin, PinRef

from eda_ingest_eagle.types import EagleSchematic


def to_cdm(sch: EagleSchematic) -> tuple[dict[str, Component], dict[str, Net]]:
    """Convert an EagleSchematic to CDM ``Component`` and ``Net`` mappings.

    Returns ``(components_by_refdes, nets_by_name)``.

    Strategy:
      * Each EaglePart becomes one Component, keyed by its name (refdes).
      * MPN is taken from ``attributes["MPN"]`` if present, else falls
        back to ``value``.
      * Each component's pins are built from the library connects table:
        for every (gate, pin) in the device's connect list, look up
        the net that has a matching ``EaglePinRef(part=refdes, gate, pin)``.
      * Each EagleNet becomes a Net, with PinRefs constructed from the
        ``(part, pin)`` pair (the gate is dropped — CDM operates at the
        component level).

    Raises:
        ValueError: if a part references a device with no entry in the
            connects table (likely indicates a malformed schematic or
            missing library).
    """
    # Index nets by part+gate+pin for quick pin-to-net lookup
    pin_to_net: dict[tuple[str, str, str], str] = {}
    for net in sch.nets:
        for ref in net.pin_refs:
            pin_to_net[(ref.part, ref.gate, ref.pin)] = net.name

    components: dict[str, Component] = {}
    for part in sch.parts:
        key = (part.library, part.deviceset, part.device)
        device_connects = sch.connects.get(key)
        if not device_connects:
            msg = (
                f"Part {part.name!r} references device "
                f"{part.library}/{part.deviceset}/{part.device} but no "
                f"library connects were found"
            )
            raise ValueError(msg)
        pins: dict[str, Pin] = {}
        for con in device_connects:
            net_name = pin_to_net.get((part.name, con.gate, con.pin))
            if net_name is None:
                continue  # pin not connected — omit from CDM
            pins[con.pin] = Pin(name=con.pin, net=net_name, pad=con.pad)
        components[part.name] = Component(
            refdes=part.name,
            package=part.device,
            mpn=part.attributes.get("MPN") or part.value,
            value=part.value,
            pins=pins,
            attributes=dict(part.attributes),
        )

    # Build CDM nets from EagleNets (collapse gate, deduplicate part+pin pairs)
    nets: dict[str, Net] = {}
    for net in sch.nets:
        seen: set[tuple[str, str]] = set()
        refs: list[PinRef] = []
        for r in net.pin_refs:
            key2 = (r.part, r.pin)
            if key2 in seen:
                continue
            seen.add(key2)
            refs.append(PinRef(refdes=r.part, pin=r.pin))
        nets[net.name] = Net(name=net.name, pins=tuple(refs))

    return components, nets
