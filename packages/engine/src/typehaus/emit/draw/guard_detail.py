"""A-606: one typical bay per guard type and mount, and a section per handrail type (S3-107).

Each bay is drawn at its type's widest support pitch with the resolver's own numbers: rail
centrelines from ``rail_rises``, the baluster count from ``derived_infill_count`` (the
R312.1.3 algebra the guard is drawn with), posts from the drawn post solids, and the base or
fascia bracket from the type's mount spec. A raked guard is shown level.
"""

from __future__ import annotations

import math
import re
from collections import defaultdict

from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE
from typehaus.emit.draw.open_items import OpenItem, item_ref
from typehaus.emit.draw.scene import ArchDimension, NamedPoint, Polyline, Scene, SceneBuilder, Text
from typehaus.emit.draw.schedules.guard_schedule import (
    HANDRAIL,
    POST_MOUNT,
    _rail_faces,
    rail_place,
)
from typehaus.emit.draw.sheet_frame import view_scale
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import sentence
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.railing_hardware import UNTYPED, inch_text, railing_hardware_rows

_RAIL = "A-RAIL"
_STRUCT = "S-FRAM"
_TEXT_PT = 9.4
_TITLE_PT = 9.5  #: letters as a mark
_LINE_IN = 2.21  #: note line pitch under a panel, model inches at 1" = 1'-0"
_SCALE = 0.75    #: the scale it is laid out for where no sheet holds it to one
_COL_IN = 104.0  #: panel pitch: room for its notes at 3/4" = 1'-0"
_ROW_IN = 110.0  #: row pitch
_WRAP = 66       #: note characters per line
_WALL_IN = 5.5   #: how much wall stands behind a handrail
_NEAR_IN = 6.0   #: a wall further from the rail than this is not the one it hangs on


def _in(m: float) -> str:
    return inch_text(round(m / M_PER_IN * 16) / 16)


class _Row:
    """A builder that drops every node ``dy`` model inches: one row of panels."""

    def __init__(self, builder: SceneBuilder, dy: float) -> None:
        self._builder, self._dy = builder, dy

    def add(self, node):
        dy = self._dy
        if isinstance(node, Polyline):
            node = node.model_copy(update={"points": tuple((x, y + dy) for x, y in node.points)})
        elif isinstance(node, Text):
            node = node.model_copy(update={"anchor": (node.anchor[0], node.anchor[1] + dy)})
        elif isinstance(node, ArchDimension):
            p0, p1 = ((p[0], p[1] + dy) for p in (node.p0, node.p1))
            node = node.model_copy(update={"p0": p0, "p1": p1, "ends": (
                NamedPoint(xy=p0), NamedPoint(xy=p1))})
        return self._builder.add(node)


def _box(b: SceneBuilder, x0, y0, x1, y1, layer=_RAIL, weight=LIGHT, dashed=False, tag=None):
    b.add(Polyline(points=((x0, y0), (x1, y0), (x1, y1), (x0, y1)), closed=True, layer=layer,
                   lineweight=weight, linetype="DASHED" if dashed else "CONTINUOUS", tag=tag))


def _dim(b: SceneBuilder, p0, p1, offset, text):
    b.add(ArchDimension(ends=(NamedPoint(xy=p0), NamedPoint(xy=p1)), p0=p0, p1=p1,
                        offset=offset, text=text))


def _text(b: SceneBuilder, x, y, content, pt=_TEXT_PT):
    b.add(Text(anchor=(x, y), content=content, height_pt=pt))


def _groups(model: ResolvedModel):
    """``{(type, mount, height, raked, rail): [railings]}`` — guards with posts, then
    handrails. One panel states one height, so a type at two heights takes two; rails with no
    type share one where they are alike."""
    from typehaus.resolve.railings.parts import resolve_parts

    posts: dict[str, list] = defaultdict(list)
    for solid in model.solids:
        if solid.category == "railing" and solid.host_ref and "-POST" in solid.tag:
            posts[solid.host_ref].append(solid)
    guards: dict[tuple, list] = defaultdict(list)
    rails: dict[tuple, list] = defaultdict(list)
    for railing in sorted(model.plan.elements_of_kind("Railing"), key=lambda r: r.tag):
        key = (railing.type_ref or UNTYPED, railing.mount,
               round(_rail_faces(model, railing)[2] / M_PER_IN * 16),
               bool(railing.serves_stair),
               "" if railing.type_ref else (railing.role, railing.infill, str(
                   resolve_parts(model, railing))))
        (guards if posts.get(railing.tag) else rails)[key].append(railing)
    return guards, rails, posts


def _pitch(model, railing) -> float:
    from typehaus.resolve.railings import guard_post_stations

    stations = guard_post_stations(model.plan.library, railing)
    return max((math.dist(a, b) for a, b in zip(stations, stations[1:], strict=False)),
               default=0.0)


def _counted(count: int, part: str) -> str:
    """``4 rail returns to wall``, ``28 base anchors, concrete``: the noun comes first."""
    noun, to, rest = re.match(r"(.*?)((?:,| to| on)(?= |$)|$)(.*)", part).groups()
    if count != 1 and not noun.endswith("s"):
        noun += "es" if noun.endswith(("sh", "ch", "x")) else "s"
    return f"{count} {noun}{to}{rest}"


def _hardware(model, type_ref: str, railings) -> list[str]:
    tags = {r.tag for r in railings}
    out = []
    for row in railing_hardware_rows(model):
        if row["type"] != type_ref or not tags & set(row["railings"]):
            continue
        product = model.plan.library.product(row["product"]) if row["product"] != "—" else None
        words = [_counted(row["count"], row["part"].replace("kdat", "treated"))]
        if product is not None:
            words.append(f"{product.brand} {product.model}")
        elif row["product"] != "—":
            words.append(row["product"])
        if row["size"] != "—":
            words.append(re.sub(r",? note §\d+", "", row["size"]))
        out.append(", ".join(words))
    return out


def _name(model, key) -> str:
    """What the guard is, as its type's own name says it."""
    found = next((t for t in model.plan.library.railing_types if t.tag == key[0]), None)
    if found is not None:
        return found.name
    return "Handrail" if key[-1][:1] == ("handrail",) else "Guard, built on site"


def _titled(name: str, mount: str, said: str) -> str:
    """The name, with its mount unless the name already says it."""
    return name if re.search(rf"\b{mount}\b", name) else f"{name}, {said}"


def _where(model, railings) -> str:
    """The stairs and floors these railings stand at, named as A-605 names them."""
    text = "; ".join(_places(model, railings))
    return f"{len(railings)} runs: {text}" if len(railings) > 1 else sentence(text)


def _places(model, railings) -> list[str]:
    return list(dict.fromkeys(
        (place[:1].lower() + place[1:]) for r in railings if (place := rail_place(model, r))))


def _mounts(product, railing) -> tuple:
    """``(surface mount, fascia mount)`` of a guard's posts; the one it does not have ``None``."""
    return (product.surface_mount if product and railing.surface_post_mounts else None,
            product.fascia_mount if product and railing.mount == "fascia" else None)


def guard_open_items(model: ResolvedModel) -> list[OpenItem]:
    """The guards whose posts nothing says how to fasten, and handrails with no product."""
    from typehaus.resolve.railings.parts import railing_type

    guards, rails, _posts = _groups(model)
    bare = [r for railings in guards.values() for r in railings
            if not any(_mounts(railing_type(model.plan.library, r), r))]
    unchosen = [r for railings in rails.values() for r in railings
                if r.type_ref is None and r.mount != "panel"]
    return [OpenItem(f"{what} ({'; '.join(_places(model, found))}): {gap} not chosen.",
                     "Designer, before ordering", key=key)
            for found, what, gap, key in (
                (bare, "Guards", "the post mount is", POST_MOUNT),
                (unchosen, "Handrails", "the rail and its brackets are", HANDRAIL)) if found]


def _guard_panel(b: SceneBuilder, model, key, railings, posts, ox: float) -> None:
    """Draw one bay at ``ox``, walking surface at y = 0."""
    from typehaus.resolve.railings.frame import rail_rises
    from typehaus.resolve.railings.infill import derived_infill_count
    from typehaus.resolve.railings.parts import railing_type, resolve_parts

    rep = max(railings, key=lambda r: (len(posts[r.tag]), r.tag))
    parts = resolve_parts(model, rep)
    product = railing_type(model.plan.library, rep)
    pitch = max(_pitch(model, r) for r in railings) / M_PER_IN
    pw = parts.post_section_m / M_PER_IN
    rs = parts.rail_section_m / M_PER_IN
    top, bottom, rail_h = (v / M_PER_IN if v is not None else None
                           for v in _rail_faces(model, rep))
    surface, fascia = _mounts(product, rep)
    clearance = (surface.stair_bottom_clearance if surface and rep.serves_stair
                 else (fascia or surface).bottom_clearance if (fascia or surface) else None)
    rises = [r / M_PER_IN for r in rail_rises(
        rep, parts, rail_h * M_PER_IN, clearance.meters if clearance else 0.0,
        clearance is not None)]
    post = posts[rep.tag][0]
    post_bottom = rail_h - (post.z1_m - post.z0_m) / M_PER_IN
    b.add(Polyline(points=((ox - 12, 0), (ox + pitch + 12, 0)), layer=_STRUCT,
                   lineweight=CUT))
    for x in (ox, ox + pitch):
        _box(b, x - pw / 2, post_bottom, x + pw / 2, rail_h, weight=PROFILE)
    for rise in rises:
        _box(b, ox + pw / 2, rise - rs / 2, ox + pitch - pw / 2, rise + rs / 2)
    y0 = rises[-1] + rs / 2 if len(rises) > 1 else (clearance.inches if clearance else 0) + rs / 2
    y1 = rises[0] - rs / 2
    clear_words = ""
    if rep.infill == "balusters" and rep.baluster_spacing is not None:
        width = parts.baluster_width_m / M_PER_IN
        clear = pitch - pw
        count = derived_infill_count(clear, width, rep.baluster_spacing.inches)
        gap = (clear - count * width) / (count + 1)
        for index in range(count):
            x = ox + pw / 2 + gap * (index + 1) + width * index
            _box(b, x, y0, x + width, y1, weight=LIGHT)
        clear_words = f"; {inch_text(round(gap * 16) / 16)} between balusters" if count else ""
    elif rep.infill in ("panel", "mesh"):
        _box(b, ox + pw / 2, y0, ox + pitch - pw / 2, y1, weight=LIGHT, dashed=True)
    _dim(b, (ox - pw / 2, 0), (ox - pw / 2, top), -8, inch_text(round(top * 16) / 16))
    fits = [f"Bottom rail {inch_text(round(bottom * 16) / 16)} above it{clear_words}"] \
        if bottom is not None and bottom > 0.05 else []
    _dim(b, (ox, top), (ox + pitch, top), 6, f"{_in(pitch * M_PER_IN)} between posts")
    if surface is not None:
        t = surface.display_base_thickness.inches
        for x in (ox, ox + pitch):
            _box(b, x - surface.base_width.inches / 2, 0, x + surface.base_width.inches / 2,
                 t, weight=PROFILE)
            for side in (-1, 1):
                sx = x + side * surface.display_hole_spacing.inches / 2
                length = (surface.wood_screw_length if rep.surface_post_mounts[0].substrate
                          == "wood" else surface.concrete_anchor_length).inches
                b.add(Polyline(points=((sx, t), (sx, t - length)), layer=_RAIL,
                               lineweight=LIGHT, linetype="DASHED"))
    elif fascia is not None:
        drop = rep.fascia_bracket_drop.inches if rep.fascia_bracket_drop else 0.0
        _box(b, ox - 12, -drop - fascia.overall_height.inches - 3, ox + pitch + 12, 0,
             layer=_STRUCT, dashed=True)
        for x in (ox, ox + pitch):
            w = fascia.flange_width.inches
            _box(b, x - w / 2, -drop - fascia.overall_height.inches, x + w / 2, -drop,
                 weight=PROFILE)
        if drop > 0.05:
            fits.append(f"Post brackets start {inch_text(drop)} below the walking surface")
    else:
        _text(b, ox - 6, post_bottom - 4, f"Post mount: {item_ref(POST_MOUNT)}")
    lines = [_titled(_name(model, key), rep.mount, f"{rep.mount} mounted"), _where(model, railings),
             f"Guard {inch_text(round(top * 16) / 16)} above the "
             + ("nosings" if rep.serves_stair else "walking surface")
             + (f"; {rep.infill}, {inch_text(rep.baluster_spacing.inches)} sphere may not pass"
                if rep.baluster_spacing else ""),
             *fits, *_hardware(model, key[0], railings)]
    if any(r.serves_stair for r in railings):
        lines.append("Raked runs are shown level; the rails follow the nosing line")
    low = min(post_bottom, -(rep.fascia_bracket_drop.inches if fascia and
                             rep.fascia_bracket_drop else 0) - 12)
    _notes(b, ox - 12, low - 8, lines)


def _handrail_panel(b: SceneBuilder, model, key, railings, ox: float) -> None:
    from typehaus.resolve.railings.parts import railing_type, resolve_parts

    rep = railings[0]
    parts = resolve_parts(model, rep)
    product = railing_type(model.plan.library, rep)
    top = _rail_faces(model, rep)[0] / M_PER_IN
    radius = parts.rail_section_m / M_PER_IN / 2
    face = _wall_gap(model, railings) if rep.mount == "wall" else None
    under = top - 2 * radius
    if rep.mount == "wall":
        wall = ox + (face or _NEAR_IN / 2)
        _box(b, wall, -8, wall + _WALL_IN, top + 10, layer=_STRUCT, weight=PROFILE)
        b.add(Polyline(points=((ox, under), (ox, under - 1.5), (wall, under - 2.5)),
                       layer=_RAIL, lineweight=PROFILE))
        _box(b, wall - 0.25, under - 4, wall, under - 1, weight=PROFILE)
    else:
        wall, half = ox + 14, parts.post_section_m / M_PER_IN / 2
        _box(b, ox - half, 0, ox + half, under, dashed=True)
    _box(b, ox - 20, -1.25, wall, 0, layer=_STRUCT, weight=CUT)
    _text(b, ox - 20, -5, "Tread nosing" if rep.serves_stair else "Walking surface")
    circle = tuple((ox + radius * math.cos(a / 16 * math.pi),
                    top - radius + radius * math.sin(a / 16 * math.pi)) for a in range(32))
    b.add(Polyline(points=circle, closed=True, layer=_RAIL, lineweight=PROFILE))
    _dim(b, (ox - radius, 0), (ox - radius, top), -8, inch_text(round(top * 16) / 16))
    pitch = max(_pitch(model, r) for r in railings)
    ends = sorted({str(getattr(t, "value", t)).replace("_", " ")
                   for t in (rep.start_termination, rep.end_termination) if t})
    lines = [_titled(_name(model, key), rep.mount,
                     "on a wall" if rep.mount == "wall" else "on posts"),
             _where(model, railings),
             f"{_in(parts.rail_section_m)} diameter; top of rail "
             f"{inch_text(round(top * 16) / 16)} above the "
             + ("nosings" if rep.serves_stair else "walking surface"),
             *([f"{inch_text(round((face - radius) * 16) / 16)} clear to the wall"]
               if face else []),
             f"Supports {_in(pitch)} apart at most"
             + (f" ({_in(product.bracket_spacing_max.meters)} allowed)"
                if product and product.bracket_spacing_max else ""),
             *([f"Ends: {' and '.join(ends)}"] if ends else []),
             *_hardware(model, key[0], railings)]
    _notes(b, ox - 20, -13, lines)


def _wall_gap(model, railings) -> float | None:
    """Rail centre to the face of the wall it hangs on, inches: the least of the runs'."""
    from shapely.geometry import LineString, Polygon

    gaps = []
    for railing in railings:
        middle = LineString([p.xy_m for p in railing.path]).interpolate(0.5, normalized=True)
        z = railing.base_elevation.meters + _rail_faces(model, railing)[0]
        near = [Polygon(layer.polygon).distance(middle) / M_PER_IN for wall in model.walls
                if wall.z0_m <= z <= (wall.top_z1_m or wall.z1_m)
                for layer in wall.layers if len(layer.polygon) > 3]
        gaps += [gap for gap in near if 1.0 < gap < _NEAR_IN]
    return min(gaps, default=None)


def _board_panel(b: SceneBuilder, model, key, railings, ox: float) -> None:
    """A ``mount="panel"`` board: its section and height, no posts, no rail."""
    from typehaus.resolve.railings.parts import resolve_parts

    rep = railings[0]
    thick = resolve_parts(model, rep).panel_thickness_m / M_PER_IN
    height = _rail_faces(model, rep)[2] / M_PER_IN
    b.add(Polyline(points=((ox - 10, 0), (ox + 14, 0)), layer=_STRUCT, lineweight=CUT))
    _box(b, ox, 0, ox + thick, height, weight=PROFILE)
    _dim(b, (ox, 0), (ox, height), -6, inch_text(round(height * 16) / 16))
    _notes(b, ox - 20, -13, [f"{_name(model, key)}, solid panel", _where(model, railings),
                             f"{_in(thick * M_PER_IN)} board, {inch_text(height)} above the "
                             "nosings",
                             "No posts or rail: fixed at its ends"])


def _notes(b, x: float, y: float, lines: list[str]) -> None:
    """The panel's title (larger) and its notes, each wrapped to ``_WRAP``."""
    from textwrap import wrap

    held = view_scale()
    pitch, row = _LINE_IN / (held[0] if held else _SCALE), 0
    for index, line in enumerate(lines):
        for part in wrap(line, _WRAP, subsequent_indent="  ") or [""]:
            _text(b, x, y - row * pitch, part, pt=_TITLE_PT if index == 0 else _TEXT_PT)
            row += 1


def guard_detail_title(model: ResolvedModel) -> str:
    return "Guard and handrail details" if _groups(model)[0] else "Handrail details"


def has_guard_detail(model: ResolvedModel) -> bool:
    return any(True for _ in model.plan.elements_of_kind("Railing"))


def build_guard_detail(model: ResolvedModel) -> Scene:
    b = SceneBuilder(name="guard-detail", units="in")
    guards, rails, posts = _groups(model)
    for index, (key, railings) in enumerate(guards.items()):
        _guard_panel(_Row(b, -(index // 3) * _ROW_IN), model, key, railings, posts,
                     (index % 3) * _COL_IN)
    y = -((len(guards) + 2) // 3) * _ROW_IN
    for index, (key, railings) in enumerate(rails.items()):
        draw = _board_panel if railings[0].mount == "panel" else _handrail_panel
        draw(_Row(b, y), model, key, railings, index * _COL_IN + 8.0)
    scene = b.build()
    return scene.model_copy(update={"notes": tuple(_sheet_notes(model, guards, rails))})


def _sheet_notes(model: ResolvedModel, guards, rails) -> list[str]:
    """Only what the panels above it need."""
    index = view_index(model)
    hardware = index.cite("schedule.hardware")
    schedule = index.elsewhere("schedule.stairs", "detail.guards")
    boards = [r for runs in rails.values() for r in runs if r.mount == "panel"]
    handrails = [r for runs in rails.values() for r in runs if r.mount != "panel"]
    heights = [text for shown, text in (
        (guards or boards, "guards above the walking surface they stand on (R312.1.2)"),
        (handrails, "handrails above the nosing line (R311.7.8.1)")) if shown]
    notes = [f"Heights: {'; '.join(heights)}."]
    if guards:
        notes.append("Each bay is drawn at the widest post spacing its type has in this house.")
    if handrails:
        notes.append("Handrail brackets are shown for position only; their shape is the maker's.")
    if any(r.type_ref is None for r in handrails):
        notes.append(f"Handrail and brackets not chosen: {item_ref(HANDRAIL)}.")
    if any(r.infill == "balusters" for runs in guards.values() for r in runs):
        notes.append('Balusters are spaced so a 4" sphere cannot pass (R312.1.3).')
    notes.append("Hardware counts are for all the runs listed"
                 + (f"; every mount and fastener: {hardware}." if hardware else "."))
    if schedule:
        notes.append(f"Schedule of every guard and handrail: {schedule}.")
    return notes
