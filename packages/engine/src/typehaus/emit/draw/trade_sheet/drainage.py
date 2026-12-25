"""The P-2xx plan: gutters, downspouts, buried drains and where each one empties."""

from __future__ import annotations

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.drainageplan import (
    _CATEGORY_STYLE,
    _derived_gutter_members,
    _storey_solids,
    build_drainage_plan,
)
from typehaus.emit.draw.floor_sheet.canvas import NOTE, Canvas
from typehaus.emit.draw.lineweights import CUT, PROFILE
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.trade_sheet import glyphs, marks
from typehaus.emit.draw.trade_sheet.place import Labels, along
from typehaus.emit.draw.trade_sheet.sheet import Drawn, Plan, Trade, swatch
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import roof_name
from typehaus.quantities import M_PER_IN, SF_PER_M2
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import polygons, union_all

_WORDS = {"gutter": "Gutter", "downspout": "Downspout", "drain_tile": "Perforated drain pipe",
          "french_drain": "Stone trench", "sump": "Sump", "drywell": "Drywell",
          "leader_extension": "Buried downspout pipe", "area_drain": "Area drain",
          "area_drain_riser": "Buried downspout pipe", "rain_garden_media": "Rain garden",
          "rain_garden_stone": "Rain garden stone", "drain_column": "Drain stone at the wall"}
_KINDS = {"FrenchDrain": "Stone trench drain", "Sump": "Sump", "Drywell": "Drywell",
          "AreaDrain": "Area drain", "RainGarden": "Rain garden", "Downspout": "Downspout",
          "Gutter": "Gutter"}
_TINT = {"french_drain": "#e6e6e6", "rain_garden_media": "#e2ecdf", "drywell": "#e6e6e6",
         "drain_column": "#e6e6e6", "drain_tile": "#cdbfa8", "leader_extension": "#cdbfa8"}


_PIPES = ("drain_tile", "leader_extension")


def points(model: ResolvedModel, storey: str) -> list[tuple[float, float]]:
    return [*(p for s in _storey_solids(model, storey) for p in s.outline),
            *(p for _r, m in _derived_gutter_members(model, storey) for p in (m.p0[:2],
                                                                              m.p1[:2]))]


def _place(element) -> list[tuple[float, float]]:
    """Where to letter an element, metres."""
    for name in ("position", "outline", "path"):
        at = getattr(element, name, None)
        if at is None:
            continue
        if name == "position":
            return [at.xy_m]
        ring = [p.xy_m for p in at]
        if name == "outline":
            mid = Polygon(ring).representative_point()
            return [(mid.x, mid.y)]
        return ring
    return []


def drain_marks(house: ResolvedModel) -> dict[tuple, str]:
    """SD1, SD2 ... through the house, so a mark means one drain on every sheet."""
    found = []
    for level, (_primary, storeys) in enumerate(house.plan.levels()):
        for storey in storeys:
            found += [(level, _KINDS[e.element_kind], -where[0][1], where[0][0], (e.uid,))
                      for e in house.plan.storey_elements(storey.tag)
                      if e.element_kind in _KINDS and (where := _place(e))]
            found += [(level, "Eave gutter", -m.p0[1], m.p0[0], (r.uid, m.child_key))
                      for r, m in _derived_gutter_members(house, storey.tag)]
    return {item[-1]: f"SD{i}" for i, item in enumerate(sorted(found), start=1)}


def _items(plan: Plan) -> list[tuple[str, str, str, str, list]]:
    """(mark, words, size, empties to, where) per drain, in table order."""
    model, house = plan.model, plan.house
    named = drain_marks(house)
    found = []
    for element in model.plan.storey_elements(plan.storey):
        words = _KINDS.get(element.element_kind)
        where = _place(element) if words else []
        if words is None or not any(plan.holds(p) for p in where):
            continue
        if element.element_kind == "Gutter" and _is_runnel(element):
            words = "Deck runnel"
        found.append((named[(element.uid,)], words, _size(element),
                      _empties(house, element, named), where))
    for roof, member in _derived_gutter_members(model, plan.storey):
        where = [member.p0[:2], member.p1[:2]]
        if any(plan.holds(p) for p in where):
            found.append((named[(roof.uid, member.child_key)],
                          f"Eave gutter, {roof_name(house, roof.tag).lower()}", marks.DASH,
                          marks.DASH, where))
    return sorted(found, key=lambda item: marks.mark_key(item[0]))


def _is_runnel(element) -> bool:
    return "runnel" in element.tag.lower()


def _inches(length) -> str:
    return f'{length.meters / M_PER_IN:g}"'


def _size(element) -> str:
    kind = element.element_kind
    if kind == "FrenchDrain":
        pipe = f", {_inches(element.tile.diameter)} perforated pipe" if element.tile else ""
        return (f"{_inches(element.trench_width)} wide x {_inches(element.trench_depth)} "
                f"deep{pipe}")
    if kind in ("Sump", "Drywell"):
        return f"{_inches(element.diameter)} diameter x {_inches(element.depth)} deep"
    if kind == "AreaDrain":
        return f"{_inches(element.grate_size)} grate, {_inches(element.outlet_diameter)} outlet"
    if kind == "RainGarden":
        area = Polygon([p.xy_m for p in element.outline]).area * SF_PER_M2
        return f"{area:.0f} sf, {_inches(element.ponding_depth)} ponding"
    if kind == "Downspout":
        if element.diameter is not None:
            return f"{_inches(element.diameter)} round"
        if element.section is not None:
            return " x ".join(_inches(side) for side in element.section)
    return marks.DASH


def _empties(house: ResolvedModel, element, named) -> str:
    ref = (getattr(element, "discharge_ref", None) or getattr(element, "downspout_ref", None)
           or getattr(element, "overflow_ref", None))
    target = house.plan.by_tag(ref) if ref else None
    words = _KINDS.get(getattr(target, "element_kind", ""), "")
    if words:
        return f"{words} {named.get((target.uid,), '')}".strip()
    if getattr(element, "extension", None) is not None:
        return "Buried pipe, away from the house"
    if getattr(element, "pump", None) is not None:
        return "Pumped"
    return marks.DASH


def draw(plan: Plan) -> Drawn:
    c, model = plan.c, plan.model
    out = Drawn()
    groups: dict[str, list[Polygon]] = {}
    for solid in _storey_solids(model, plan.storey):
        if len(solid.outline) >= 3:
            shape = Polygon([to_in(p) for p in solid.outline]).buffer(0)
            groups.setdefault((solid.category or "").lower(), []).append(shape)
    drawn: dict[str, list[Polygon]] = {}
    order = sorted(groups, key=lambda k: (k not in _TINT, k in _PIPES, k))
    for category in order:
        layer, linetype = _CATEGORY_STYLE[category]
        for part in polygons(union_all(groups[category])):
            if not c.holds((part.centroid.x, part.centroid.y)):
                continue
            if category in _TINT:
                c.fill(part, _TINT[category])
            c.line(list(part.exterior.coords), layer, PROFILE, linetype=linetype, soft=4.0)
            for hole in part.interiors:
                c.line(list(hole.coords), layer, PROFILE, linetype=linetype, soft=4.0)
            drawn.setdefault(category, []).append(part)
    gutters = _derived_gutter_members(model, plan.storey)
    for _roof, member in gutters:
        c.line([to_in(member.p0[:2]), to_in(member.p1[:2])], "P-STRM-GUTR", CUT, soft=6.0)
    for part in drawn.get("downspout", ()):
        at = (part.centroid.x, part.centroid.y)
        glyphs.closed(c, glyphs.square(at, 0.06 * c.per), "P-STRM-LEDR", fill=glyphs.INK)
    plan.names()
    labels = Labels(c)
    items = _items(plan)
    for mark, words, _, _to, where in items:
        at = [to_in(p) for p in where]
        if len(at) > 1:
            at = [p for p in along(at, c.per) if c.holds(p)] or at
        labels.near(at, [mark, words.split(",")[0].upper()], clear_in=0.09)
    for category in ("drain_tile", "leader_extension"):
        parts = sorted(drawn.get(category, ()), key=lambda p: -p.area)
        for part in parts[:4]:
            line = list(LineString(part.exterior.coords).coords)
            labels.near(along(line, c.per), _WORDS[category].upper(), clear_in=0.04, style=NOTE)
    out.key = [(_sample(category), _WORDS[category]) for category in sorted(drawn)
               if category not in ("downspout", "area_drain_riser")]
    if gutters and "gutter" not in drawn:
        out.key.append((swatch("P-STRM-GUTR", CUT), "Eave gutter"))
    if "downspout" in drawn:
        out.key.append((lambda c, at: glyphs.closed(
            c, glyphs.square(at, 0.06 * c.per), "P-STRM-LEDR", fill=glyphs.INK), "Downspout"))
    if items:
        out.tables.append(ScheduleTable(
            "DRAINAGE ON THIS SHEET", ("Mark", "Item", "Size", "Empties to"),
            [(mark, words, size, to) for mark, words, size, to, _w in items]))
    out.tables += _footing_drains(plan)
    site = view_index(plan.house).cite("site.plan")
    out.notes = [
        "The building is shown in gray for location only.",
        "Dashed work is buried.",
        f"Site grading and discharge: {site}." if site else "",
    ]
    return out


def _sample(category: str):
    """The thing as the plan shows it: a tinted band, a round pit, a square grate."""
    layer, linetype = _CATEGORY_STYLE[category]

    def draw_it(c: Canvas, at) -> None:
        x, y = at
        w, h = 0.2 * c.per, (0.025 if category in _PIPES else 0.06) * c.per
        if category in ("sump", "drywell"):
            ring = glyphs.ring(at, 0.07 * c.per)
        elif category == "area_drain":
            ring = glyphs.square(at, 0.06 * c.per)
        else:
            ring = [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]
        if category in _TINT:
            c.fill(Polygon(ring), _TINT[category])
        c.line(ring, layer, PROFILE, closed=True, linetype=linetype)

    return draw_it


def _footing_drains(plan: Plan) -> list[ScheduleTable]:
    rows = {}
    for element in plan.model.plan.storey_elements(plan.storey):
        tile = getattr(element, "tile", None) if element.element_kind == "FootingBedding" \
            else None
        if tile is not None:
            rows[(f'{_inches(tile.diameter)} {tile.material}',
                  "yes" if tile.sock else "no",
                  marks.plain(tile.discharge or marks.DASH, marks.names_by_tag(plan.house)),
                  )] = None
    return [ScheduleTable("FOOTING DRAINS", ("Pipe", "Filter sock", "Empties to"),
                          list(rows))] if rows else []


DRAINAGE = Trade("drainage", draw, points, build_drainage_plan)
