"""Per-fixture DFU/WSFU rows — read by the take-off, the checks and the router alike.

Moved out of ``takeoff/plumbing_calc.py`` (which re-exports every name) so the trap-arm walk
in ``resolve/mep_trap_arm`` can size a wet vent off the same rows the permit finding uses.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.model.fixture_class import FixtureClass
from typehaus.resolve.plumbing_tables import DFU_BY_CLASS

_C = FixtureClass

# MN Plumbing Code Table 610.3 (private): (total, hot, cold) WSFU per fixture.
WSFU_BY_CLASS: dict[FixtureClass, tuple[float, float, float]] = {
    _C.WATER_CLOSET: (2.5, 0.0, 2.5),  # flush tank, exposed or in the wall
    _C.LAVATORY: (1.0, 0.75, 0.75),
    _C.BATHTUB: (4.0, 3.0, 3.0),
    _C.TUB_SHOWER: (4.0, 3.0, 3.0),
    _C.SHOWER: (2.0, 1.5, 1.5),
    _C.KITCHEN_SINK: (1.5, 1.0, 1.0),
    _C.BAR_SINK: (1.0, 0.75, 0.75),
    _C.LAUNDRY_SINK: (1.5, 1.0, 1.0),
    _C.CLOTHES_WASHER: (4.0, 3.0, 3.0),
    _C.LAUNDRY_TOWER: (4.0, 3.0, 3.0),  # the dryer half takes no water
    _C.DISHWASHER: (1.5, 1.5, 0.0),
    _C.HOSE_BIBB: (2.5, 0.0, 2.5),
    _C.YARD_HYDRANT: (2.5, 0.0, 2.5),
    # Trim mounted on a fixture that carries the row: the host's is the demand, so the trim's
    # is zero rather than missing. A branch serving the trim names the host too.
    _C.TUB_FILLER: (0.0, 0.0, 0.0),
}


@dataclass(frozen=True)
class FixtureUnits:
    """One fixture's code loads. ``None`` fields mean the table has no row — UNKNOWN."""

    tag: str
    symbol: str
    room: str | None
    dfu: float | None
    wsfu_total: float | None
    wsfu_hot: float | None
    wsfu_cold: float | None
    fixture_class: FixtureClass | None = None

    def as_dict(self) -> dict:
        return {
            "tag": self.tag, "symbol": self.symbol, "room": self.room, "dfu": self.dfu,
            "wsfu_total": self.wsfu_total, "wsfu_hot": self.wsfu_hot,
            "wsfu_cold": self.wsfu_cold,
        }


def _placeable_types(plan) -> dict:
    return {t.tag: t for t in (*plan.library.fixture_types, *plan.library.appliance_types)}


def fixture_units(plan) -> list[FixtureUnits]:
    """Per-fixture DFU/WSFU rows for every drain- or water-needing placeable."""
    from typehaus.model.enums import Service
    from typehaus.model.placeable_symbols.symbol_classes import fixture_class

    types = _placeable_types(plan)
    rows: list[FixtureUnits] = []
    for element in plan.all_elements():
        if element.element_kind not in ("Fixture", "Appliance"):
            continue
        placeable_type = types.get(element.type_ref)
        if placeable_type is None:
            continue
        needs = placeable_type.needs
        if not needs & {Service.DRAIN, Service.WATER_HOT, Service.WATER_COLD}:
            continue
        kind = fixture_class(placeable_type)
        dfu = DFU_BY_CLASS.get(kind) if Service.DRAIN in needs else 0.0
        wsfu = WSFU_BY_CLASS.get(kind)
        rows.append(FixtureUnits(
            tag=element.tag, symbol=placeable_type.plan_symbol, room=getattr(element, "room", None),
            dfu=dfu,
            wsfu_total=wsfu[0] if wsfu is not None else None,
            wsfu_hot=(wsfu[1] if wsfu is not None and Service.WATER_HOT in needs else
                      0.0 if wsfu is not None else None),
            wsfu_cold=wsfu[2] if wsfu is not None else None, fixture_class=kind,
        ))
    return rows
