"""Opening marks on an exterior elevation, and the rough-opening heights they stand at.

The mark is the plan's (``plan_marks.opening_type_marks``) in the plan's outline, so W4 here is
the W4 on A-102 and in the window schedule. A mark keys type and size, not height, so the
sheet carries a table of heights: one row a floor and (sill, head).

A mark goes on a door's leaf, under a sill, beside a jamb or over a head, whichever covers
least of the openings, guards and trim; :func:`annotate.dodge` settles any two left touching.
"""

from __future__ import annotations

from dataclasses import dataclass

from shapely.geometry import box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.annotate import LabelSpec, PlacedLabel, dodge
from typehaus.emit.draw.elevation_openings import _panel_for, _visible_by_uid
from typehaus.emit.draw.elevation_project import ElevationView, VisiblePiece
from typehaus.emit.draw.floor_sheet.canvas import pill
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.plan_marks import MARK_LAYER, opening_type_marks
from typehaus.emit.draw.scene import Polyline, SceneBuilder, Text
from typehaus.emit.draw.typography import CHAR_ASPECT, TAG_PT, level_feet_inches, model_in_per_pt
from typehaus.emit.draw.view_titles import storey_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve import overlay
from typehaus.resolve.model import ResolvedModel

#: An opening less visible than this share of its R.O. (behind the garage) takes no tag:
#: the bubble would name a window a reader cannot find.
_MIN_VISIBLE = 0.3

#: Air between a mark and its opening's trim, paper inches.
_TAG_GAP_PAPER_IN = 0.03

MARK_H_IN = 0.20   #: a mark's outline, as tall as on the plans


@dataclass(frozen=True)
class OpeningTarget:
    """One visible opening in the elevation's (u, z), metres, and its schedule heights."""

    tag: str
    uid: str
    mark: str
    is_door: bool
    storey: str
    u0: float
    z0: float
    u1: float
    z1: float
    #: The R.O. and everything of the opening drawn around it (casing, cap, pan).
    bounds: tuple[float, float, float, float]
    sill_m: float  # the schedules' "RO sill": above the storey datum
    head_m: float
    datum_m: float  # the storey datum, for ordering the key
    #: ``SILL 3'-0"`` where the mark stands at more than one height on its floor.
    note: str = ""


@dataclass(frozen=True)
class OpeningMarks:
    """What the annotation pass needs: the targets, and what a bubble may not cover."""

    targets: tuple[OpeningTarget, ...] = ()
    #: A guard's pickets hide a mark; a fascia or belt is avoided where it can be; a
    #: cladding line through one only crosses it.
    rails: BaseGeometry | None = None
    trim: BaseGeometry | None = None


def opening_marks(model: ResolvedModel, pieces: list[VisiblePiece],
                  view: ElevationView) -> OpeningMarks:
    """Every marked opening this elevation sees face-on, left to right, plus the guards
    and trim a bubble must stay off."""
    from typehaus.emit.draw.schedules.openings import _fi, ro_sill_m

    marks = opening_type_marks(model)
    stands: dict[tuple[str, str], set[str]] = {}
    for opening in model.openings:
        if (mark := marks.get(opening.tag)) and (wall := model.wall(opening.host_wall)):
            stands.setdefault((mark, wall.storey), set()).add(_fi(ro_sill_m(model, opening) or 0.0))
    visible = _visible_by_uid(pieces)
    # An opening's own casing and cap (``cladding_trim`` tagged with it) are part of it.
    own_trim: dict[str, list[BaseGeometry]] = {}
    for piece in pieces:
        if piece.candidate.family == "trim":
            own_trim.setdefault(piece.candidate.tag, []).append(piece.geometry)
    out: list[OpeningTarget] = []
    for opening in model.openings:
        mark, region = marks.get(opening.tag), visible.get(opening.uid)
        wall = model.wall(opening.host_wall)
        if mark is None or region is None or region.is_empty or wall is None:
            continue
        panel = _panel_for(opening, wall, region, view)
        if panel is None or region.area < _MIN_VISIBLE * panel.width * panel.height:
            continue
        sill = ro_sill_m(model, opening) or 0.0
        storey = model.plan.storey(wall.storey)
        rb = overlay.union_all([region, *own_trim.get(opening.tag, [])]).bounds
        out.append(OpeningTarget(
            tag=opening.tag, uid=opening.uid, mark=mark, is_door=opening.is_door,
            storey=wall.storey, u0=panel.u0, z0=panel.z0, u1=panel.u1, z1=panel.z1,
            bounds=(min(rb[0], panel.u0), min(rb[1], panel.z0),
                    max(rb[2], panel.u1), max(rb[3], panel.z1)),
            sill_m=sill, head_m=sill + opening.height_m,
            datum_m=storey.elevation.meters if storey is not None else panel.z0,
            note=f"SILL {_fi(sill)}" if len(stands[mark, wall.storey]) > 1 else ""))
    tagged = {target.tag for target in out}
    rails = [p.geometry for p in pieces if p.candidate.family == "rail"]
    trim = [p.geometry for p in pieces
            if p.candidate.family == "trim" and p.candidate.tag not in tagged]
    return OpeningMarks(targets=tuple(sorted(out, key=lambda t: (t.u0, t.z0))),
                        rails=overlay.union_all(rails) if rails else None,
                        trim=overlay.union_all(trim) if trim else None)


def emit_opening_tags(b: SceneBuilder, marks: OpeningMarks, scale: float,
                      grade_z: float) -> list[BaseGeometry]:
    """A mark on each opening, in the first clear spot, dodged; returns the paper they take."""
    targets = marks.targets
    if not targets:
        return []
    per_pt = model_in_per_pt(scale)
    per = 12.0 / scale
    height = MARK_H_IN * per
    gap = _TAG_GAP_PAPER_IN * per
    rects = [tuple(v / M_PER_IN for v in t.bounds) for t in targets]
    taken = [box(*rect) for rect in rects]
    if marks.rails is not None and not marks.rails.is_empty:
        taken.append(_inches(marks.rails))
    soft = ([_inches(marks.trim)] if marks.trim is not None and not marks.trim.is_empty
            else [])
    ground = grade_z / M_PER_IN
    labels: list[PlacedLabel] = []
    for index, (target, (u0, z0, u1, z1)) in enumerate(zip(targets, rects, strict=True)):
        width, tall = _mark_size(target, height, per_pt, per)
        w, h = width / 2.0, tall / 2.0
        uc, zc = (u0 + u1) / 2.0, (z0 + z1) / 2.0
        # Under the sill, then beside a jamb, and over the head last: a mark over a head
        # stacks under the sill of the window above and reads as that window's.
        spots = []
        for side in range(4):
            for off in (gap, gap + 0.08 * per, gap + 0.18 * per):   # past a wide casing
                spots.append((side, [(uc, z0 - off - h), (u1 + off + w, zc), (u0 - off - w, zc),
                                     (uc, z1 + off + h)][side]))
        if target.is_door and u1 - u0 > 1.25 * width:
            # A door's mark goes on its leaf, above the hardware: nothing else is there.
            spots.insert(0, (-1, (uc, z0 + 0.7 * (z1 - z0))))
        spots = [spot for spot in spots if spot[1][1] - h > ground] or spots[-1:]
        others = [shape for i, shape in enumerate(taken) if i != index]
        # The least covered spot, an opening, guard or placed mark weighing ten times a
        # trim, and each step down the preference a tenth of a mark.
        step = 0.1 * width * tall

        def cost(spot, w=w, h=h, others=others) -> float:
            mark = box(spot[0] - w, spot[1] - h, spot[0] + w, spot[1] + h)
            return 10.0 * _covered(mark, others) + _covered(mark, soft)

        at = min(spots, key=lambda spot: cost(spot[1]) + step * spot[0])[1]
        bounds = (at[0] - w, at[1] - h, at[0] + w, at[1] + h)
        taken.append(box(*bounds))
        labels.append(PlacedLabel(
            spec=LabelSpec(text=target.mark, target=(uc, z0), key=target.tag), at=at,
            align="center", height_pt=TAG_PT, box=bounds))
    out: list[BaseGeometry] = []
    for target, placed in zip(targets, dodge(labels, scale=scale), strict=True):
        width = _mark_width(target.mark, per_pt, per)
        wide, tall = _mark_size(target, height, per_pt, per)
        ux, uz = placed.at[0], placed.at[1] + (tall - height) / 2.0
        b.add(Polyline(points=tuple(pill((ux, uz), width, height, target.is_door)),
                       layer=MARK_LAYER, closed=True, lineweight=LIGHT, uid=target.uid,
                       tag=target.tag))
        b.add(Text(anchor=(ux, uz), content=target.mark, height=TAG_PT * per_pt,
                   height_pt=TAG_PT, layer=MARK_LAYER, align="center"))
        out.append(box(ux - width / 2.0, uz - height / 2.0, ux + width / 2.0, uz + height / 2.0))
        if target.note:
            foot = placed.at[1] - tall / 2.0
            b.add(Text(anchor=(ux, foot + 0.6 * TAG_PT * per_pt), content=target.note,
                       height=TAG_PT * per_pt, height_pt=TAG_PT, layer=MARK_LAYER, align="center"))
            out.append(box(ux - wide / 2.0, foot, ux + wide / 2.0, uz - height / 2.0))
    return out


def _mark_size(target: OpeningTarget, height: float, per_pt: float,
               per: float) -> tuple[float, float]:
    """The paper a mark takes with the sill lettered under it."""
    width = _mark_width(target.mark, per_pt, per)
    if not target.note:
        return width, height
    return (max(width, len(target.note) * CHAR_ASPECT * TAG_PT * per_pt),
            height + 1.35 * TAG_PT * per_pt)


def _mark_width(mark: str, per_pt: float, per: float) -> float:
    return max(len(mark) * CHAR_ASPECT * TAG_PT * per_pt + 0.12 * per, 0.28 * per)


def height_rows(targets: tuple[OpeningTarget, ...]) -> list[tuple[str, ...]]:
    """``(floor and its level, marks, sill, head)``, top floor first, one row per distinct
    pair, printed with the schedules' formatter so it reads as it does on A-601/A-602."""
    from typehaus.emit.draw.schedules.openings import _fi, mark_key

    groups: dict[tuple[str, str, str], tuple[float, set[str]]] = {}
    for target in targets:
        key = (target.storey, _fi(target.sill_m), _fi(target.head_m))
        groups.setdefault(key, (target.datum_m, set()))[1].add(target.mark)
    ordered = sorted(groups.items(), key=lambda item: (
        -item[1][0], item[0][0], min(map(mark_key, item[1][1]))))
    return [(f"{storey_name(storey)}, {level_feet_inches(datum / M_PER_IN)}",
             ", ".join(sorted(found, key=mark_key)), sill, head)
            for (storey, sill, head), (datum, found) in ordered]


def _covered(mark: BaseGeometry, shapes: list[BaseGeometry]) -> float:
    """How much of ``mark`` lands on ``shapes``, model square inches."""
    return sum(shape.intersection(mark).area for shape in shapes)


def _inches(geometry: BaseGeometry) -> BaseGeometry:
    from shapely import affinity

    return affinity.scale(geometry, 1.0 / M_PER_IN, 1.0 / M_PER_IN, origin=(0.0, 0.0))
