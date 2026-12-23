"""S-101's callouts: a joist call-out between two joists with its span arrow, and a mark beside
everything else the schedules list."""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

from shapely.geometry import LineString, Polygon, box
from shapely.strtree import STRtree

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.annotate import text_extent
from typehaus.emit.draw.foundation_labels import Bounds, Label, area_label, point_label
from typehaus.emit.draw.foundation_legend import SOLID_FILL
from typehaus.emit.draw.framing_hardware import Callout
from typehaus.emit.draw.framing_levels import FramedLevel, joist_label, scheduled_members
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.scene import Hatch, Polyline, SceneBuilder, Text
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.typography import TAG_PT, model_in_per_pt
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

Pt = tuple[float, float]
_LAYER = "S-FRAM"
_ARROW_PT = 7.0
_WRAP = 14  #: characters in a line of hardware marks
_TYPICAL_KINDS = ("joist", "rim", "blocking", "sister_joist", "strongback")


def mark_label(key: str, text: str, at: Pt, clear_m: float, scale: float, within: Bounds,
               priority: int, bare: bool = False) -> Label:
    """``point_label`` on fewer bearings: a framing plan carries many, and joists run square."""
    return point_label(key, text, at, clear_m, scale, within, priority,
                       angles=range(0, 360, 30), bare=bare)


def span_labels(b: SceneBuilder, level: FramedLevel, scale: float, within: Bounds,
                blocked: Sequence[Polygon]) -> list[Label]:
    """A joist call-out and span arrow for each field of joists on the deck."""
    joists = [m for m in level.floor.members if m.category == "joist"]
    mark = level.marks.get(f"{level.floor.tag}/category:joist", "")
    along = 0 if level.floor.direction == "x" else 1
    out = []
    for index, field in enumerate(_fields(joists, along)):
        longest = feet_inches(max(m.length_m for m in field))
        words = (f"{mark}: {joist_label(level.system)}", f"LONGEST {longest}")
        out.append(field_label(b, f"framing:span-{level.floor.tag}-{index}", words, field, along,
                               scale, within, blocked))
    return [label for label in out if label is not None]


def _fields(members: Sequence, along: int) -> list[list]:
    """``members`` by the bearings they run between: joists end to end are two fields."""
    fields: list[tuple[float, float, list]] = []
    for member in sorted(members, key=lambda m: -m.length_m):
        lo, hi = sorted((member.p0[along], member.p1[along]))
        home = next((f for f in fields if min(hi, f[1]) - max(lo, f[0]) > 0.5 * (hi - lo)), None)
        if home is None:
            fields.append((lo, hi, [member]))
        else:
            home[2].append(member)
    return [found for _lo, _hi, found in fields]


def field_label(b: SceneBuilder, key: str, words: Sequence[str], joists: Sequence, along: int,
                scale: float, within: Bounds, blocked: Sequence[Polygon]) -> Label | None:
    """``words`` between two joists of a field, on the arrow that spans it; where no space
    holds them, a callout led to a joist."""
    pt = model_in_per_pt(scale) * M_PER_IN
    lines = [LineString([(x * M_PER_IN, y * M_PER_IN) for x, y in
                         (*n.points, *(n.points[:1] if n.closed else ()))])
             for n in b.build().nodes if isinstance(n, Polyline)]
    tree = STRtree([*lines, *blocked])
    bays = _bays(joists, along)
    field = [sum(v) / len(joists) / 2.0 for v in zip(*(
        (m.p0[0] + m.p1[0], m.p0[1] + m.p1[1]) for m in joists), strict=True)]
    bays.sort(key=lambda bay: abs((bay[0] + bay[1]) / 2.0 - field[1 - along]))
    for text in dict.fromkeys(("\n".join(words), ", ".join(words), words[0])):
        width, height = (v * pt for v in text_extent(text, TAG_PT))
        for lo, hi, start, end in bays:
            if hi - lo < height or end - start < width + 4.0 * pt:
                continue
            across = (lo + hi) / 2.0
            for step in range(0, 10):
                for sign in ((1.0, -1.0) if step else (1.0,)):
                    centre = (start + end) / 2.0 + sign * step * 0.05 * (end - start)
                    if not start + width / 2 <= centre <= end - width / 2:
                        continue
                    cell = _cell(centre, across, width, height, along)
                    if len(tree.query(cell, predicate="intersects")):
                        continue
                    at = (centre, across) if along == 0 else (across, centre)
                    b.add(Text(anchor=to_in(at), content=text, height_pt=TAG_PT, layer=_LAYER,
                               align="center", rotation=0.0 if along == 0 else 90.0))
                    _arrow(b, (start, end), across, (centre - width / 2 - 3.0 * pt,
                                                     centre + width / 2 + 3.0 * pt), along, pt)
                    return None
    member = min(joists, key=lambda m: math.dist(middle(m), field))
    return mark_label(key, "\n".join(words), middle(member), 0.0,
                       scale, within, 85)


def _cell(centre: float, across: float, width: float, height: float, along: int) -> Polygon:
    a, c = width / 2.0, height / 2.0
    return (box(centre - a, across - c, centre + a, across + c) if along == 0
            else box(across - c, centre - a, across + c, centre + a))


def _bays(joists: Sequence, along: int) -> list[tuple[float, float, float, float]]:
    """``(low joist, high joist, start, end)`` of every space between neighbours."""
    lines = sorted((m.p0[1 - along], *sorted((m.p0[along], m.p1[along]))) for m in joists)
    return [(a, z, max(a0, z0), min(a1, z1))
            for (a, a0, a1), (z, z0, z1) in zip(lines, lines[1:], strict=False)
            if z - a > 0.1 and min(a1, z1) > max(a0, z0)]


def _arrow(b: SceneBuilder, bay: tuple[float, float], across: float, words: tuple[float, float],
           along: int, pt: float) -> None:
    """The span arrow, bearing to bearing, broken for the words it carries."""
    def at(u: float, v: float) -> Pt:
        return to_in((u, v) if along == 0 else (v, u))

    for tip, near in zip(bay, words, strict=True):
        into = math.copysign(_ARROW_PT * pt, near - tip)
        b.add(Polyline(points=(at(tip, across), at(near, across)), layer=_LAYER,
                       lineweight=REFERENCE))
        b.add(Hatch(boundary=(at(tip, across), at(tip + into, across + into / 5),
                              at(tip + into, across - into / 5)),
                    pattern="SOLID", fill=SOLID_FILL, layer=_LAYER))


def middle(member) -> Pt:
    return (member.p0[0] + member.p1[0]) / 2.0, (member.p0[1] + member.p1[1]) / 2.0


def clear_point(member, taken: Sequence[Pt]) -> Pt:
    """The place along ``member`` farthest from ``taken``, the points other callouts name."""
    spots = [(member.p0[0] + (member.p1[0] - member.p0[0]) * share,
              member.p0[1] + (member.p1[1] - member.p0[1]) * share)
             for share in (0.5, 0.4, 0.6, 0.3, 0.7)]
    return max(spots, key=lambda s: round(min((math.dist(s, p) for p in taken), default=0.0), 2))


def opening_label(model: ResolvedModel, opening, mark: str, shape: Polygon, scale: float,
                  within: Bounds) -> Label:
    """``FO1`` over ``STAIR OPENING``, or the mark alone beside a small one."""
    long = f"{mark}\n{opening_use(model, opening)}"
    key, at = f"framing:opening-{opening.tag}", (shape.centroid.x, shape.centroid.y)
    x0, y0, x1, y1 = shape.bounds
    for quarter in ((x0, y1, x1, y1), (x0, y0, x1, y0)):  # between the crossing lines
        label = area_label(key, long, mark, Polygon([quarter[:2], quarter[2:], at]), scale, within)
        if label.text == long:
            return label
    return mark_label(key, mark, at, 0.0, scale, within, 78)


def opening_use(model: ResolvedModel, opening) -> str:
    """What a floor opening is for, in a word or two."""
    kinds = {getattr(model.plan.by_tag(tag), "element_kind", "") for tag in
             opening.penetration_for}
    if kinds == {"PipeRun"}:
        return "PIPE OPENING"
    if kinds == {"DuctRun"}:
        return "DUCT OPENING"
    if kinds:
        return "SERVICES OPENING"
    return f"{str(opening.purpose.value).replace('_', ' ').upper()} OPENING"


def member_labels(levels: Sequence[FramedLevel], scale: float, within: Bounds) -> list[Label]:
    """One callout for each rim, blocking, sister and strongback mark: ``BL1 TYP``."""
    found: dict[str, list] = {}
    for level in levels:
        for kind in _TYPICAL_KINDS:
            for member in scheduled_members(level, kind):
                mark = level.marks[f"{level.floor.tag}/{kind}/{member.profile}"]
                if kind == "joist" and mark == level.marks[f"{level.floor.tag}/category:joist"]:
                    continue  # the deck's call-out names it
                found.setdefault(mark, []).append(member)
    out = []
    for mark, members in found.items():
        member = max(members, key=lambda m: m.length_m)
        out.append(mark_label(f"framing:member-{mark}",
                               mark if len(members) == 1 else f"{mark} TYP", middle(member),
                               0.0, scale, within, 40))
    return out


def header_labels(levels: Sequence[FramedLevel], scale: float,
                  within: Bounds) -> list[Label]:
    out: dict[str, Label] = {}
    for level in levels:
        for wall, member, _opening in level.headers:
            key = f"{wall.tag}/{member.child_key}"
            out.setdefault(key, mark_label(f"framing:{key}", level.marks[key], middle(member),
                                            wall.thickness_m / 2.0, scale, within, 60))
    return list(out.values())


def _wrapped(marks: str) -> str:
    """``HG5 (8),`` over ``BC1 (2)``: a long run of marks finds no clear space in one line."""
    lines = [""]
    for mark in marks.split(", "):
        if lines[-1] and len(lines[-1]) + len(mark) + 2 > _WRAP:
            lines.append("")
        lines[-1] = f"{lines[-1]}, {mark}" if lines[-1] else mark
    return ",\n".join(lines)


def hardware_labels(callouts: Iterable[Callout], scale: float, within: Bounds) -> list[Label]:
    out = []
    for index, callout in enumerate(callouts):
        xs, ys = zip(*callout.points, strict=True)
        centre = ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)
        at = min(callout.points, key=lambda p: math.dist(p, centre))
        out.append(mark_label(f"framing:hardware-{index:03d}", _wrapped(callout.text), at,
                              0.03, scale, within, 50))
    return out
