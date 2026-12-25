"""Where a framer hooks the tape: the first repeated joist, rafter or truss from a wall's
outside face, which way the spacing runs, and the members that stand off that spacing.

One string for each run of members on one spacing, drawn outside the plan and inside the
dimension tiers, beside the end of the deck it sets out. A small deck beside no such wall, or
with no spacing to speak of, has its centers listed in the notes; one that can be given
neither is reported lost.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.annotate import text_extent
from typehaus.emit.draw.dimension_rows import TIER_FIRST_IN, TIER_GAP_IN
from typehaus.emit.draw.elevation import display_facing
from typehaus.emit.draw.foundation_legend import SOLID_FILL
from typehaus.emit.draw.framing_levels import FramedLevel, joist_spacing_in
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.roof_framing_level import TRUSS, RoofFrame, roof_framing_spec
from typehaus.emit.draw.scene import ArchDimension, Hatch, NamedPoint, Polyline, SceneBuilder, Text
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.structural_dimensions import LAYOUT_LAYER, chain_name, core_words, crosses
from typehaus.emit.draw.typography import DIM_STRING_PT, model_in_per_pt
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.resolve.room_openings import exterior_side
from typehaus.veneer_ties import is_masonry_wythe

Bounds = tuple[float, float, float, float]
_LOG = logging.getLogger(__name__)
_ON_M = 0.5 * M_PER_IN     #: a member this near the spacing is on it
_EDGE_M = 6.0 * M_PER_IN   #: a member this near the outside face is the edge one
_FEWEST = 3                #: members in step that make a run
_LISTED = 6                #: a deck of no more members can be listed center by center
_NAME = "LAY"
_HEAD_PT, _GAP_PT, _RAISE_PT = 7.0, 4.0, 7.0


@dataclass(frozen=True)
class Field:
    """One deck's or roof plane's repeated members: stations on ``axis``, metres."""

    axis: int
    stations: tuple[float, ...]
    lo: float        #: where the members start and stop, on the other axis
    hi: float
    spacing: float
    marks: tuple[str, ...]   #: the mark at each station
    noun: str        #: "JOIST", "TRUSS", "RAFTER"


@dataclass(frozen=True)
class Layout:
    """A string from ``face`` to ``first``, the spacing running ``sign`` from there."""

    axis: int
    face: float
    first: float
    sign: int
    spacing: float
    lo: float
    hi: float
    marks: tuple[str, ...]
    nouns: tuple[str, ...]
    outside: str               #: what the tape hooks: "STUDS", "CONCRETE", "SHEATHING"
    side: int                  #: -1 where it hooks a west or south wall, else 1
    off: tuple[tuple[str, float], ...] = ()   #: ``(mark, station)`` standing off the spacing
    last: float = 0.0          #: the last member on the spacing
    ends: bool = False         #: another run has this mark and spacing, so this says its end

    @property
    def words(self) -> str:
        what = ", ".join(self.marks if len(self.marks) < 3 else [f"{n}ES" if n == "TRUSS"
                                                                 else f"{n}S" for n in self.nouns])
        end = f" TO {feet_inches(abs(self.last - self.face))}" if self.ends else ""
        return f"{what} @ {round(self.spacing / M_PER_IN, 1):g}\" O.C.{end}"


@dataclass(frozen=True)
class SmallDeck:
    """A deck set out center by center from ``hook``, an outside face; ``beside`` is the one
    its members' ends are placed from."""

    field: Field
    hook: tuple
    beside: tuple | None


@dataclass(frozen=True)
class SetOut:
    strings: tuple[Layout, ...] = ()
    listed: tuple[SmallDeck, ...] = ()
    lost: tuple[Field, ...] = ()


def member_field(members: Sequence, along: int, spacing_m: float, marks: Sequence[str],
                 noun: str) -> Field | None:
    """``members`` running on ``along``, as a field; ``marks`` is each one's."""
    if not members:
        return None
    ends = [p[along] for m in members for p in (m.p0, m.p1)]
    at = {round((m.p0[1 - along] + m.p1[1 - along]) / 2.0, 4): mark
          for m, mark in zip(members, marks, strict=True)}
    return Field(1 - along, tuple(sorted(at)), min(ends), max(ends), spacing_m,
                 tuple(at[s] for s in sorted(at)), noun)


def floor_fields(levels: Sequence[FramedLevel]) -> list[Field]:
    out = []
    for level in levels:
        joists = [m for m in level.floor.members if m.category == "joist"]
        truss = any("truss" in m.profile for m in joists)
        out.append(member_field(joists, 0 if level.floor.direction == "x" else 1,
                                joist_spacing_in(level.system) * M_PER_IN,
                                [level.marks[f"{level.floor.tag}/joist/{m.profile}"]
                                 for m in joists],
                                "TRUSS" if truss else "JOIST"))
    return [field for field in out if field is not None]


def roof_fields(model: ResolvedModel, frame: RoofFrame) -> list[Field]:
    """Each roof's trusses, or the rafters of each of its planes."""
    out = []
    for roof in frame.roofs:
        spec = roof_framing_spec(model, roof)
        across = 1 if roof.ridge_direction == "x" else 0
        ridge = sum(p[across] for p in roof.footprint) / len(roof.footprint)
        planes: dict[tuple, list] = {}
        for m in roof.members:
            if m.category in ("rafter", TRUSS):
                side = m.category == "rafter" and m.p0[across] + m.p1[across] > 2.0 * ridge
                planes.setdefault((m.category, side), []).append(m)
        for (category, _side), members in planes.items():
            field = member_field(members, across, (getattr(spec, "spacing", None)
                                                   or DEFAULT_SPACING).meters,
                                 [frame.marks[roof.tag, m.child_key] for m in members],
                                 "TRUSS" if category == TRUSS else "RAFTER")
            out.append(field)
    return [field for field in out if field is not None]


def set_out(model: ResolvedModel, fields: Iterable[Field],
            walls: Iterable[ResolvedWall]) -> SetOut:
    """Every field as strings, as a list of centers or as lost; decks laid out alike share
    a string."""
    faces = _outside_faces(model, [w for w in walls if not is_masonry_wythe(model, w)])
    found: dict[tuple, Layout] = {}
    listed, lost = [], []
    for field in fields:
        runs, rest = _runs(field)
        made = _strings(field, runs, faces)
        hook = _nearest(field, faces, field.axis)
        if not made and hook is not None and len(field.stations) > _LISTED:
            made = _strings(field, runs, faces, beside=False)
        if not made:
            if hook is None:
                lost.append(field)
            else:
                listed.append(SmallDeck(field, hook, _nearest(field, faces, 1 - field.axis)))
            continue
        rest = sorted({*rest, *(at for run in runs for at in run)}
                      - {at for _layout, run in made for at in run})
        stray = tuple((field.marks[field.stations.index(at)], at) for at in rest
                      if all(abs(at - f[1]) > _EDGE_M for f in faces if f[0] == field.axis))
        strings = [layout for layout, _run in made]
        strings[0] = replace(strings[0], off=stray)
        for layout in strings:
            key = (layout.axis, layout.sign, *(round(v, 3) for v in (
                layout.face, layout.first, layout.last, layout.spacing)))
            known = found.get(key)
            found[key] = layout if known is None else replace(
                known, lo=min(known.lo, layout.lo), hi=max(known.hi, layout.hi),
                marks=tuple(dict.fromkeys((*known.marks, *layout.marks))),
                nouns=tuple(dict.fromkeys((*known.nouns, *layout.nouns))),
                off=(*known.off, *layout.off))
    return SetOut(tuple(replace(la, ends=any(
        la is not other and la.axis == other.axis and set(la.marks) & set(other.marks)
        for other in found.values())) for la in found.values()), tuple(listed), tuple(lost))


def _strings(field: Field, runs: Sequence[Sequence[float]], faces: Sequence[tuple],
             beside: bool = True) -> list[tuple[Layout, Sequence[float]]]:
    return [(layout, run) for run in runs
            if (layout := _layout(field, run, faces, beside)) is not None]


def _nearest(field: Field, faces: Sequence[tuple], axis: int) -> tuple | None:
    """The outside face across ``axis`` nearest the field: past its first or last member, or
    past its members' ends."""
    lo, hi = ((field.stations[0], field.stations[-1]) if axis == field.axis
              else (field.lo, field.hi))
    return min((f for f in faces if f[0] == axis),
               key=lambda f: round(min(abs(lo - f[1]), abs(hi - f[1])), 3), default=None)


def _runs(field: Field) -> tuple[list[list[float]], list[float]]:
    """The members in step with one another, most first, and those in step with none."""
    left, runs = list(field.stations), []
    while left:
        def step(at: float, left=tuple(left)) -> list[float]:
            return [s for s in left if abs(math.remainder(s - at, field.spacing)) < _ON_M]
        best = max((step(at) for at in left), key=len)
        if len(best) < _FEWEST:
            break
        runs.append(best)
        left = [s for s in left if s not in best]
    return runs, left


def _outside_faces(model: ResolvedModel, walls: Iterable[ResolvedWall]) -> list[tuple]:
    """``(axis, face, side, lo, hi, words)`` of every outside wall, ``side`` -1 where outside
    is west or south. The face is the one the wall was laid out to: its framing or concrete,
    or the sheathing over it."""
    out = []
    walls = list(walls)
    boxes = [p for wall in walls for p in wall.axis]
    middle = [(min(p[a] for p in boxes) + max(p[a] for p in boxes)) / 2.0 for a in (0, 1)
              ] if boxes else []
    # A dormer's walls have no room of their own beside them: outside is away from its middle.
    roomless = all(exterior_side(model, wall) is None for wall in walls)
    for wall in walls:
        side = _away(wall, middle) if roomless else exterior_side(model, wall)
        layers = {kind: [p for la in wall.layers if la.function == kind and not la.is_cavity
                         for p in la.polygon] for kind in ("structure", "sheathing")}
        axis = next((a for a in (0, 1) if crosses(wall.axis, a)), None)
        if side is None or not layers["structure"] or axis is None:
            continue
        (sx, sy), (ex, ey) = wall.axis
        normal = (-(ey - sy), ex - sx)[axis] * (1 if side == "left" else -1)
        outer = {kind: (min if normal < 0 else max)(p[axis] for p in ring)
                 for kind, ring in layers.items() if ring}
        kind = min(outer, key=lambda k: abs(outer[k] - wall.axis[0][axis]))
        run = [p[1 - axis] for p in layers["structure"]]
        out.append((axis, outer[kind], -1 if normal < 0 else 1, min(run), max(run),
                    "SHEATHING" if kind == "sheathing" else core_words(model, wall)))
    return out


def _away(wall: ResolvedWall, middle: Sequence[float]) -> str:
    (sx, sy), (ex, ey) = wall.axis
    left = (middle[0] - sx) * -(ey - sy) + (middle[1] - sy) * (ex - sx)
    return "right" if left > 0.0 else "left"


def _layout(field: Field, run: Sequence[float], faces: Sequence[tuple],
            beside: bool = True) -> Layout | None:
    """The run from the end with the fewest odd members before it, the nearer on a tie;
    from a wall ``beside`` the field, or from any."""
    best = None
    for sign in (1, -1):
        ordered = sorted(run, reverse=sign < 0)
        near = [f for f in faces if f[0] == field.axis and (
            not beside or min(f[4], field.hi) - max(f[3], field.lo) > 0.1)
            and (ordered[0] - f[1]) * sign > -_EDGE_M]
        if not near:
            continue
        face = min(near, key=lambda f: (round(abs(ordered[0] - f[1]), 3), f[2] == sign))
        first = next((s for s in ordered if (s - face[1]) * sign > field.spacing / 4.0), None)
        if first is None:
            continue
        before = sum(1 for s in field.stations if _EDGE_M < (s - face[1]) * sign
                     < (first - face[1]) * sign - _ON_M)
        rank = (before, round((first - face[1]) * sign, 3), -sign)
        if best is None or rank < best[0]:
            best = (rank, Layout(field.axis, face[1], first, sign, field.spacing, field.lo,
                                 field.hi, tuple(dict.fromkeys(
                                     field.marks[field.stations.index(s)] for s in ordered
                                     if (s - face[1]) * sign > field.spacing / 4.0)),
                                 (field.noun,), face[5], face[2], last=ordered[-1]))
    return best[1] if best else None


# --- the strings ------------------------------------------------------------------------


def emit_layouts(b: SceneBuilder, found: SetOut, scale: float, box: Bounds,
                 within: Bounds) -> tuple[float, float]:
    """Draw the strings outside ``box`` (model inches), each beside the end of ``within``
    its members reach; returns the ``(south, west)`` paper inches the band took."""
    for field in found.lost:
        marks = ", ".join(dict.fromkeys(field.marks))
        ends = ((field.stations[0], field.lo), (field.stations[-1], field.hi))
        corners = [to_in(end if field.axis == 0 else end[::-1]) for end in ends]
        report(_LOG, "lost", f"layout of {marks}", "no outside wall to measure from",
               "%s has no outside wall to set it out from", marks,
               dimension_kind="framing_layout", box=(*corners[0], *corners[1]))
    per_pt = model_in_per_pt(scale)
    rows: dict[tuple[int, int], list[list[tuple[float, float, Layout]]]] = {}
    for layout in sorted(found.strings, key=lambda la: (la.axis, la.face, la.first)):
        other = 1 - layout.axis
        lo, hi = layout.lo / M_PER_IN, layout.hi / M_PER_IN
        end = 1 if lo - within[other] > within[other + 2] - hi + 1.0 else -1
        a, z = _reach(layout, per_pt)
        sides = rows.setdefault((layout.axis, end), [])
        row = next((r for r in sides if all(z < x or a > y for x, y, _l in r)), None)
        if row is None:
            sides.append(row := [])
        row.append((a, z, layout))
    for (axis, end), sides in rows.items():
        edge = box[1 - axis] if end < 0 else box[3 - axis]
        for index, row in enumerate(sides):
            off = (TIER_FIRST_IN + index * TIER_GAP_IN) * 72.0 * per_pt * end
            for _a, _z, layout in row:
                _emit(b, layout, edge, off, per_pt)
            _emit_name(b, row, axis, edge + off, scale)
    return len(rows.get((0, -1), ())) * TIER_GAP_IN, len(rows.get((1, -1), ())) * TIER_GAP_IN


def _figure(layout: Layout, per_pt: float) -> tuple[float, float]:
    """``(middle, half width)`` of the figure: over its string, or outside a short one."""
    face, first = layout.face / M_PER_IN, layout.first / M_PER_IN
    half = text_extent(feet_inches(abs(layout.first - layout.face)), DIM_STRING_PT)[0] / 2.0
    half = (half + _GAP_PT) * per_pt
    if abs(first - face) >= 2.0 * half:
        return (face + first) / 2.0, half
    return face - layout.sign * half, half


def _tip(layout: Layout, per_pt: float) -> float:
    width = text_extent(layout.words, DIM_STRING_PT)[0] + 2.0 * _GAP_PT + _HEAD_PT
    return layout.first / M_PER_IN + layout.sign * width * per_pt


def _reach(layout: Layout, per_pt: float) -> tuple[float, float]:
    at, half = _figure(layout, per_pt)
    ends = (at - half, at + half, layout.face / M_PER_IN, _tip(layout, per_pt))
    return min(ends), max(ends)


def _emit(b: SceneBuilder, layout: Layout, edge: float, off: float, per_pt: float) -> None:
    axis = layout.axis

    def at(u: float, v: float) -> tuple[float, float]:
        return (u, v) if axis == 0 else (v, u)

    face, first = layout.face / M_PER_IN, layout.first / M_PER_IN
    name = f"{_NAME}{axis}"
    middle, _half = _figure(layout, per_pt)
    b.add(ArchDimension(
        kind="linear", ends=(NamedPoint(xy=at(face, edge), name=name),
                             NamedPoint(xy=at(first, edge), name=name)),
        p0=at(face, edge), p1=at(first, edge), offset=off,
        text_along=middle - (face + first) / 2.0, terminator="tick"))
    tip, line = _tip(layout, per_pt), edge + off
    neck = tip - layout.sign * _HEAD_PT * per_pt
    b.add(Polyline(points=(at(first, line), at(neck, line)), layer=LAYOUT_LAYER,
                   lineweight=REFERENCE))
    wing = _HEAD_PT * per_pt / 4.0
    b.add(Hatch(boundary=(at(tip, line), at(neck, line + wing), at(neck, line - wing)),
                pattern="SOLID", fill=SOLID_FILL, layer=LAYOUT_LAYER))
    lift = _RAISE_PT * per_pt * (1.0 if axis == 0 else -1.0)
    b.add(Text(anchor=at((first + neck) / 2.0, line + lift), content=layout.words,
               height_pt=DIM_STRING_PT, layer=LAYOUT_LAYER, align="center",
               rotation=0.0 if axis == 0 else 90.0))


def _emit_name(b: SceneBuilder, row: Sequence[tuple[float, float, Layout]], axis: int,
               line: float, scale: float) -> None:
    kinds = " AND ".join(dict.fromkeys(n for _a, _z, la in row for n in la.nouns))
    cores = " OR ".join(sorted({la.outside for _a, _z, la in row}))
    pad = 8.0 * model_in_per_pt(scale)
    end = (max(z for _a, z, _l in row) + pad if axis == 0
           else min(a for a, _z, _l in row) - pad)
    chain_name(b, f"{kinds} LAYOUT,\nOUTSIDE OF {cores}", axis,
               (end, line) if axis == 0 else (line, end), scale)


def layout_notes(model: ResolvedModel, found: SetOut) -> list[str]:
    """How to read the strings, and where the members on none of them stand."""
    notes = []
    if found.strings:
        notes.append("Layout strings run from the outside face of the wall to the center of the "
                     "first member. The arrow shows which way the spacing runs."
                     + (" TO gives the center of the last member on it, from the same face."
                        if any(la.ends for la in found.strings) else ""))
    for layout in found.strings:
        by_mark: dict[tuple[str, bool], list[float]] = {}
        which = f" that ends at {feet_inches(abs(layout.last - layout.face))}" * layout.ends
        for mark, at in sorted(layout.off, key=lambda o: (o[0], abs(o[1] - layout.face))):
            known = by_mark.setdefault((mark, at > layout.face), [])
            if all(abs(at - k) > _ON_M / 4.0 for k in known):  # both slopes of one roof
                known.append(at)
        for (mark, _past), stations in by_mark.items():
            notes.append(f"{mark} off the spacing{which}: {_centers(stations)} at " + _from_face(
                model, stations, layout.axis, layout.face, layout.side, layout.outside) + ".")
    for deck in found.listed:
        field = deck.field
        where = "" if deck.beside is None else " with ends at " + _from_face(
            model, (field.lo, field.hi), 1 - field.axis, deck.beside[1], deck.beside[2],
            deck.beside[5])
        marks = ", ".join(dict.fromkeys(field.marks))
        notes.append(f"The {len(field.stations)} {marks}{where}: centers at " + _from_face(
            model, field.stations, field.axis, deck.hook[1], deck.hook[2], deck.hook[5]) + ".")
    return notes


def _centers(stations: Sequence[float]) -> str:
    return "centers" if len(stations) > 1 else "center"


def _from_face(model: ResolvedModel, stations: Sequence[float], axis: int, face: float,
               side: int, core: str) -> str:
    """``16" and 32" north of the outside of the south wall's concrete``, a side at a time."""
    ways = [display_facing(model, key) for key in (("west", "east"), ("south", "north"))[axis]]
    parts = []
    for way, some in enumerate(([s for s in stations if s < face],
                                [s for s in stations if s >= face])):
        if some:
            some = sorted(some, key=lambda s: abs(s - face))
            parts.append(f"{_and([feet_inches(abs(s - face)) for s in some])} {ways[way]}")
    wall = ways[0 if side < 0 else 1]
    return f"{' and '.join(parts)} of the outside of the {wall} wall's {core.lower()}"


def _and(words: Sequence[str]) -> str:
    return " and ".join(filter(None, (", ".join(words[:-1]), words[-1])))
