"""The anchor bolts a portal frame needs in the pour under it: due before the concrete, so the
foundation sheet asks for them as well as the braced wall plan."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from typing import TYPE_CHECKING, NamedTuple

from shapely.geometry import Polygon

from typehaus.emit.draw.braced_wall_portals import FIGURE, Portal, portals
from typehaus.emit.draw.foundation_geometry import concrete_polygon
from typehaus.emit.draw.foundation_marks import (
    foundation_marks,
    foundation_walls,
    mark_list,
)
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.view_index import view_index
from typehaus.hardware.catalog import (
    ROLE_SILL_ANCHOR_BOLT,
    hardware_by_model,
    hardware_for_role,
)
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.joints.sills import mudsill_anchor_stations
from typehaus.model.enums import ConnectorKind
from typehaus.resolve.ground_slabs import slabs_on_grade
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.emit.draw.braced_wall_marks import SheetLine

ASKS = 'two 1/2" anchor bolts with 2" x 2" x 3/16" plate washers'
_BOLTS = 2
_NEAR_M = 0.15  #: this near the line, and its wall's foot, is in the panel's plate


class Footed(NamedTuple):
    """A portal panel that stands on concrete or masonry."""

    line: SheetLine
    panel: str
    marks: tuple[str, ...]        #: the foundation marks under its wall
    drawn: Counter                #: product -> how many the model sets in its plate


def footed_panels(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[Footed]:
    out: dict[tuple[str, str], Footed] = {}
    for portal in portals(model, lines):
        for name, grade in portal.line.panels:
            if name in portal.panels and (under := _under(model, portal, grade.panel)):
                out[portal.line.mark, name] = Footed(portal.line, name, under,
                                                     _drawn(model, portal, grade.panel))
    return list(out.values())


def _along(portal: Portal, ring) -> tuple[float, float]:
    stations = [portal.line.line.station_m(p) for p in ring]
    return min(stations), max(stations)


def _at_foot(portal: Portal, at, z_m: float) -> bool:
    """On the line and at the foot of its wall: not on a corner's other wall, nor a floor below."""
    axis = 1 if portal.line.line.direction == "x" else 0
    return (abs(at[axis] - portal.line.line.p0[axis]) <= _NEAR_M
            and abs(z_m - portal.wall.base_ref_z_m) <= _NEAR_M)


def _pours(model: ResolvedModel) -> list[tuple]:
    return [*((wall.tag, concrete_polygon(wall), wall.z1_m) for wall in foundation_walls(model)),
            *((slab.tag, Polygon(slab.outline), slab.z1_m) for slab in slabs_on_grade(model))]


def _under(model: ResolvedModel, portal: Portal, panel) -> tuple[str, ...]:
    """The marks of the concrete or masonry its bottom plate stands on; none for a wood floor."""
    middle = portal.line.line.p0[1 if portal.line.line.direction == "x" else 0]
    marks = foundation_marks(model).concrete
    found = {}
    for tag, shape, top in memo(model, "pours under plates", lambda: _pours(model)):
        x0, y0, x1, y1 = shape.bounds
        lo, hi = _along(portal, ((x0, y0), (x1, y1)))
        side = (y0, y1) if portal.line.line.direction == "x" else (x0, x1)
        held = min(hi, panel.u1_m) - max(lo, panel.u0_m)
        if (side[0] - _NEAR_M <= middle <= side[1] + _NEAR_M
                and held > (panel.u1_m - panel.u0_m) / 2.0
                and abs(top - portal.wall.base_ref_z_m) <= _NEAR_M):
            found[marks[tag]] = None
    return tuple(found)


def _drawn(model: ResolvedModel, portal: Portal, panel) -> Counter:
    """The plate's own anchors within the panel: derived ones, and bolts the house places."""
    config = DEFAULT_HARDWARE_TAKEOFF_CONFIG
    spots = [(hardware_for_role(s.role).model, s.point_m) for s in memo(
        model, "sill anchor stations", lambda: mudsill_anchor_stations(
            model, config.sill_plate_anchors, config.sill_plate_takeoff_category))
        if s.axis == portal.line.line.direction and _at_foot(portal, s.point_m, s.z_m)]
    spots += [(bolt.size, bolt.position.xy_m) for bolt in model.plan.elements_of_kind("Connector")
              if bolt.kind is ConnectorKind.ANCHOR_BOLT and bolt.size and bolt.position is not None
              and _at_foot(portal, bolt.position.xy_m, portal.wall.base_ref_z_m)]
    return Counter(part for part, at in spots
                   if panel.u0_m <= portal.line.line.station_m(at) <= panel.u1_m)


def _bolted(found: Counter) -> bool:
    bolts = sum(n for part, n in found.items() if getattr(
        hardware_by_model(part), "role", None) == ROLE_SILL_ANCHOR_BOLT)
    return bolts >= _BOLTS


def _key(line: SheetLine) -> str:
    return f"portal_bolts.{line.line.storey}.{line.mark}"


def bolt_cell(footed: Sequence[Footed], names: Sequence[str]) -> str:
    """What the drawings set in each of these panels' plates, and the item that asks for more."""
    said, short = [], None
    for item in footed:
        if item.panel in names:
            drawn = ", ".join(f"{n} {part}" for part, n in sorted(item.drawn.items())) or "none"
            said.append(f"{item.panel}: {drawn}")
            short = short if _bolted(item.drawn) else _key(item.line)
    if not said:
        return "Not on concrete"
    return "; ".join(said) + (f". {open_cell(short)}" if short else "")


def bolt_items(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[OpenItem]:
    found: dict[str, list[Footed]] = {}
    for item in footed_panels(model, lines):
        if not _bolted(item.drawn):
            found.setdefault(_key(item.line), []).append(item)
    out, index = [], view_index(model)
    level = {s.tag: primary.tag for primary, here in model.plan.levels() for s in here}
    for key, rows in found.items():
        line = rows[0].line
        where = index.cite(f"bracing.{level[line.line.storey]}")
        out.append(OpenItem(
            f"Portal frame panels {', '.join(r.panel for r in rows)}"
            f"{f' ({where})' if where else ''}, on {mark_list(m for r in rows for m in r.marks)}: "
            f"{FIGURE} asks for {ASKS} in each. The drawings do not show them. Add them, or "
            "settle another design.", "Designer, before the pour", key=key))
    return out


def house_bolt_items(model: ResolvedModel) -> list[OpenItem]:
    """Every level's, for the foundation sheet."""
    from typehaus.emit.draw.braced_wall_marks import sheet_lines

    return [item for primary, _here in model.plan.levels()
            for item in bolt_items(model, sheet_lines(model, primary.tag))]
