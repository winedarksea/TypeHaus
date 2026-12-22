"""Where a duct runs, read off what stands round it: a soffit, a floor's framing, a chase, a
wall, or the open room. The authored routing word is not evidence of an enclosure."""

from __future__ import annotations

import math
import weakref

from shapely import prepare
from shapely.geometry import Point, Polygon

from typehaus.emit.draw.site_metrics import OPEN_ROOF, buildings
from typehaus.emit.draw.trade_sheet.marks import DASH
from typehaus.emit.draw.view_titles import storey_name
from typehaus.resolve.model import ResolvedModel

_STEP_M = 0.15
_SHARE = 0.25       #: a place holding less of the run than this is not named
_MOST = 2
OPEN = "Open"


def _shape(ring) -> Polygon | None:
    if len(ring) < 3:
        return None
    shape = Polygon(ring)
    prepare(shape)
    return shape


class _Places:
    """The model's enclosures, each as ``(outline, from, to)``."""

    def __init__(self, model: ResolvedModel) -> None:
        self.soffits = [(s, r.z0_m, r.z1_m) for r in model.soffits
                        if (s := _shape(r.outline)) is not None]
        self.floors = []
        for floor in model.floors:
            deck = _shape(floor.deck_outline)
            if deck is not None and floor.members and floor.deck_plane is None:
                self.floors.append((deck, min(m.z0_m for m in floor.members), floor.deck_z1_m,
                                    f"{storey_name(floor.storey)} framing"))
        self.walls = [(s, wall.z0_m, wall.z1_m)
                      for wall in model.walls for layer in wall.layers
                      if (s := _shape(layer.polygon or ())) is not None]
        level = {s.tag: s.elevation.meters for s in model.plan.storeys}
        lids: dict[str, list] = {}
        for lid in model.ceilings:
            if lid.z0_m is not None and (s := _shape(lid.outline)) is not None:
                lids.setdefault(lid.room_ref, []).append((s, lid.z0_m))
        self.rooms = sorted(((s, level.get(r.storey, 0.0), lids.get(r.tag, []))
                             for r in model.rooms if (s := _shape(r.clear_face)) is not None),
                            key=lambda room: -room[1])
        self.storeys = sorted(set(level.values()), reverse=True)
        self.built = [b.footprint for b in buildings(model) if b.label != OPEN_ROOF]

    def at(self, x: float, y: float, z: float) -> str:
        p = Point(x, y)
        if any(z0 <= z <= z1 and s.covers(p) for s, z0, z1 in self.soffits):
            return "Soffit"
        for deck, z0, z1, words in self.floors:
            if z0 <= z <= z1 and deck.covers(p):
                return words
        # The storey the point stands on, a hand's depth of floor allowed.
        here = next((e for e in self.storeys if e - 0.05 <= z and any(
            abs(base - e) < 0.01 for _s, base, _l in self.rooms)), None)
        for room, base, lids in self.rooms:
            if here is not None and abs(base - here) < 0.01 and room.covers(p):
                over = [low for lid, low in lids if lid.covers(p)]
                return "Above ceiling" if over and z > max(over) else OPEN
        if any(z0 <= z <= z1 and s.covers(p) for s, z0, z1 in self.walls):
            return "Wall"
        return "Chase" if any(b.covers(p) for b in self.built) else "Outdoors"


#: The last model asked about, and its places: a schedule asks once per duct.
_LAST: list[tuple[weakref.ref, _Places]] = []


def _places(model: ResolvedModel) -> _Places:
    if not _LAST or _LAST[0][0]() is not model:
        _LAST[:] = [(weakref.ref(model), _Places(model))]
    return _LAST[0][1]


def duct_place(model: ResolvedModel, duct) -> str:
    """The one or two places that hold most of ``duct``, longest first."""
    places = _places(model)
    path = [(*p, z) for p, z in zip(duct.path, duct.z_m, strict=False)]
    run: dict[str, float] = {}
    for a, b in zip(path, path[1:], strict=False):
        length = math.dist(a, b)
        count = max(1, round(length / _STEP_M))
        for i in range(count):
            t = (i + 0.5) / count
            where = places.at(*(u + (v - u) * t for u, v in zip(a, b, strict=True)))
            run[where] = run.get(where, 0.0) + length / count
    total = sum(run.values())
    if not total:
        return DASH
    ranked = sorted(run.items(), key=lambda item: (-item[1], item[0]))
    named = [w for i, (w, held) in enumerate(ranked) if i == 0 or held >= _SHARE * total]
    return ", ".join([named[0], *(w[:1].lower() + w[1:] for w in named[1:_MOST])])
