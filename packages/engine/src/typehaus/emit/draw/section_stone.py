"""What the ground of a section is made of: drain stone at the walls, the beds under the
footings, drains and fill, each named as the foundation sheet names it."""

from __future__ import annotations

import logging
import math
import textwrap
from collections.abc import Iterator
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.foundation_marks import foundation_marks
from typehaus.emit.draw.foundation_schedule import bed_extras
from typehaus.emit.draw.key_marks import KEY_LAYER, lead_key
from typehaus.emit.draw.layer_words import _build_up, _words
from typehaus.emit.draw.lineweights import FAINT, REFERENCE
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import (
    ArchDimension,
    Hatch,
    IRNode,
    NamedPoint,
    Polyline,
    Pt,
    SceneBuilder,
    Text,
)
from typehaus.emit.draw.section_cuts import section_plane
from typehaus.emit.draw.section_poche import _PATT, _STONE, Cut
from typehaus.emit.draw.structural_common import inches
from typehaus.emit.draw.typography import TAG_PT
from typehaus.quantities import M_PER_IN, m, pt
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.overlay import difference, union_all

if TYPE_CHECKING:
    from typehaus.emit.draw.section_place import ClearPaper
    from typehaus.model.views import Slice
    from typehaus.resolve.model import ResolvedFootingBedding, ResolvedModel

_DEEP_IN = 10.0       #: a shallower bed's own words give its depth
_BESIDE_IN = 0.28     #: a depth string stands this far off its bed, paper
_REACH_IN = 3.5       #: how far from what it names a label in the soil may stand, paper
_UNDER_M = 2.0 * M_PER_IN      #: soil drawn under a bed
_AT_FOOT_M = 6.0 * M_PER_IN    #: a crop this near a footing's foot was drawn to show it
_DEEPER_M = 24.0 * M_PER_IN    #: and it runs on no further than this
_WRAPS = (30, 22, 15)
_LOG = logging.getLogger(__name__)


def drain_stone(cut: Cut) -> list[IRNode]:
    """The washed stone against each wall, laid over the soil drawn there."""
    out: list[IRNode] = []
    for shape in cut.drains:
        ring = tuple(shape.exterior.coords)[:-1]
        out += [Hatch(boundary=ring, pattern="SOLID", layer=_PATT, fill=_STONE),
                Polyline(points=ring, layer="A-WALL", closed=True, lineweight=FAINT)]
    return out


def to_the_stone(model: ResolvedModel, view: Slice) -> Slice:
    """``view`` cropped down past the stone bed of a footing whose foot its own crop stops at."""
    if view.crop is None:
        return view
    plane = section_plane(view)
    us, zs = zip(*(corner.xy_m for corner in view.crop), strict=True)
    left, right, low = min(us), max(us), min(zs)
    feet = [bed.stone_z0_m - _UNDER_M for bed in model.footing_beddings
            if low - _DEEPER_M < bed.stone_z0_m - _UNDER_M < low
            and abs(bed.z1_m - low) < _AT_FOOT_M
            and any(u0 < right and u1 > left
                    for u0, u1 in ring_intervals(tuple(map(tuple, bed.outline)), plane))]
    if not feet:
        return view
    return view.model_copy(update={"crop": (pt(m(left), m(min(feet))),
                                            pt(m(right), m(max(zs))))})


Bed = tuple["ResolvedFootingBedding", float, float]


def _beds(model: ResolvedModel, plane: CutPlane, crop) -> Iterator[Bed]:
    """``(bed, left, right)`` of each bed cut inside ``crop``, model inches."""
    (a, low), (b, _high) = crop
    for bed in model.footing_beddings:
        for u0, u1 in ring_intervals(tuple(map(tuple, bed.outline)), plane):
            if a < u0 and u1 < b and low < bed.stone_z0_m < bed.z1_m:
                yield bed, u0 / M_PER_IN, u1 / M_PER_IN


def bed_depths(model: ResolvedModel, plane: CutPlane, crop, scale: float) -> list[ArchDimension]:
    """How deep each different bed is, on its outer side: the drained stone, then the course
    under it."""
    marks, found = foundation_marks(model).bed, list(_beds(model, plane, crop))
    out: list[ArchDimension] = []
    seen: set[str] = set()
    middle = sum(u for _bed, *us in found for u in us) / max(1, 2 * len(found))
    for bed, u0, u1 in found:
        if marks[bed.tag] in seen or (bed.z1_m - bed.stone_z0_m) / M_PER_IN < _DEEP_IN:
            continue
        seen.add(marks[bed.tag])
        off = _BESIDE_IN * 12.0 / scale
        u = u1 + off if u0 + u1 > 2.0 * middle else u0 - off
        levels = sorted({bed.stone_z0_m, bed.z0_m, bed.z1_m})
        for low, high in zip(levels, levels[1:], strict=False):
            p0, p1 = (u, low / M_PER_IN), (u, high / M_PER_IN)
            out.append(ArchDimension(ends=(NamedPoint(xy=p0), NamedPoint(xy=p1)), p0=p0, p1=p1,
                                     offset=0.0, text=dim_text(p1[1] - p0[1])))
    return out


def course_lines(model: ResolvedModel, plane: CutPlane, crop) -> list[IRNode]:
    """The line between a bed's drained stone and the course under it."""
    return [Polyline(points=((u0, bed.z0_m / M_PER_IN), (u1, bed.z0_m / M_PER_IN)),
                     layer="A-WALL", lineweight=REFERENCE)
            for bed, u0, u1 in _beds(model, plane, crop) if bed.z0_m - bed.stone_z0_m > 1e-3]


def ground_names(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, plane: CutPlane,
                 crop, cut: Cut) -> None:
    """What stands in the ground of the cut, each kind once: lettered inside it, else in the
    soil or on clear paper beside it with a leader."""
    named: dict[str, list[Polygon]] = {}
    for words, ring in (*_fills(model, cut), *_bed_names(model, plane, crop),
                        *(("Drain stone at the wall", ring) for ring in cut.drains),
                        *_drains(model, cut)):
        named.setdefault(words, []).append(ring)
    soil = cut.earth
    if stone := [*cut.stone, *(ring for rings in named.values() for ring in rings)]:
        soil = difference(soil, union_all(stone).buffer(1.0))
    for words, rings in named.items():
        rings.sort(key=lambda ring: -ring.area)
        spot = next((found for ring in rings
                     if (found := _inside(paper, words, ring)) is not None), None)
        if spot is not None:
            _letter(b, paper, spot)
        elif not any(_in_soil(b, paper, words, ring, soil) for ring in rings) and not any(
                lead_key(b, paper, words, (ring.centroid.x, ring.centroid.y), boxed=False)
                for ring in rings):
            at = rings[0].centroid
            report(_LOG, "lost", words, "no clear paper", "no clear paper to name %r", words,
                   box=(at.x, at.y, at.x, at.y))


def _fills(model: ResolvedModel, cut: Cut) -> Iterator[tuple[str, Polygon]]:
    """A raised bed's soil and fill by the words its schedule gives them, and a planted court's
    layers."""
    beds = {f"{bed.uid}-{suffix}": words for bed in model.plan.elements_of_kind("PlantingBed")
            for suffix, words in (("SOIL", bed.soil), ("FILL", bed.fill))}
    for solid in model.solids:
        ring = cut.by_uid.get(solid.uid)
        if ring is None:
            continue
        if solid.category in ("planting_soil", "planting_fill"):
            words = beds.get(solid.uid) or _words(model, solid.material or "")
            yield f"{dim_text((solid.z1_m - solid.z0_m) / M_PER_IN)} {words}", ring
        elif solid.category == "slab_band" and solid.assembly:
            yield _build_up(model, solid.assembly, ""), ring


def _bed_names(model: ResolvedModel, plane: CutPlane, crop) -> Iterator[tuple[str, Polygon]]:
    """A footing's bed in the words of the foundation sheet's schedule, its courses apart."""
    marks = foundation_marks(model).bed
    for bed, u0, u1 in _beds(model, plane, crop):
        z1, z0, foot = (z / M_PER_IN for z in (bed.z1_m, bed.z0_m, bed.stone_z0_m))
        course, *also = bed_extras(bed)
        text = f"{marks[bed.tag]}: {inches(bed.z1_m - bed.z0_m)} {bed.aggregate}"
        yield ", ".join(filter(None, (text, *also))), box(u0, z0, u1, z1)
        if course:
            yield course.replace(" below", ""), box(u0, foot, u1, z0)


def _drains(model: ResolvedModel, cut: Cut) -> Iterator[tuple[str, Polygon]]:
    """A stone trench and the pipe in it."""
    for drain in model.plan.elements_of_kind("FrenchDrain"):
        size = f"{dim_text(drain.trench_width.inches)} x {dim_text(drain.trench_depth.inches)}"
        pipe = "" if drain.tile is None else \
            f"{dim_text(drain.tile.diameter.inches)} perforated drain pipe in "
        for solid in model.solids:
            if solid.category == "french_drain" and solid.uid.startswith(f"{drain.uid}-") \
                    and (ring := cut.by_uid.get(solid.uid)) is not None:
                yield f"{pipe}{size} stone trench", ring


# --- lettering ----------------------------------------------------------------------------
Lines = list[tuple[Pt, str]]


def _letter(b: SceneBuilder, paper: ClearPaper, lines: Lines) -> None:
    for at, line in lines:
        b.add(Text(anchor=at, content=line, height=TAG_PT * paper.per_pt, height_pt=TAG_PT,
                   layer="A-ANNO-TEXT", align="center"))
        paper.take(paper.text_box(at, line, TAG_PT))


def _pitch(paper: ClearPaper) -> float:
    return 1.3 * TAG_PT * paper.per_pt


def _set(paper: ClearPaper, lines: list[str], middle: Pt) -> Lines:
    top = middle[1] + (len(lines) - 1) * _pitch(paper) / 2.0
    return [((middle[0], top - k * _pitch(paper)), line) for k, line in enumerate(lines)]


def _inside(paper: ClearPaper, words: str, ring: BaseGeometry) -> Lines | None:
    """``words`` set in the middle of ``ring``, wrapped to its width."""
    u0, z0, u1, z1 = ring.bounds
    for lines in range(1, 6):
        wrapped = textwrap.wrap(words, max(8, -(-len(words) // lines) + 3 * (lines > 1)))
        if len(wrapped) * _pitch(paper) > z1 - z0:
            return None
        if max(paper.text_size(line, TAG_PT)[0] for line in wrapped) > 0.94 * (u1 - u0):
            continue
        for share in (0.5, 0.35, 0.65, 0.25, 0.75):
            out = _set(paper, wrapped, ((u0 + u1) / 2.0, z0 + share * (z1 - z0)))
            if all(paper.free(paper.text_box(at, line, TAG_PT), True) for at, line in out):
                return out
    return None


def _in_soil(b: SceneBuilder, paper: ClearPaper, words: str, ring: Polygon,
             soil: BaseGeometry) -> bool:
    """``words`` in the plain soil near ``ring``, led to it."""
    reach = paper.inches(_REACH_IN)
    best: tuple[float, Lines, LineString] | None = None
    for wrap in _WRAPS:
        wrapped = textwrap.wrap(words, wrap)
        half = max(paper.text_size(line, TAG_PT)[0] for line in wrapped) / 2.0 + 2 * paper.per_pt
        tall = len(wrapped) * _pitch(paper) / 2.0 + paper.per_pt
        for target in _targets(ring):
            for step in range(1, 13):
                for k in range(24):
                    turn, far = math.tau * k / 24, reach * step / 12.0
                    at = (target[0] + far * math.cos(turn), target[1] + far * math.sin(turn))
                    spot = box(at[0] - half, at[1] - tall, at[0] + half, at[1] + tall)
                    line = LineString([at, target]).difference(spot)
                    cost = line.length + 0.04 * reach * len(wrapped)
                    if best is not None and cost >= best[0] or line.length < tall \
                            or not soil.contains(spot) or not paper.free(spot, True) \
                            or not paper.free(line, True):
                        continue
                    best = (cost, _set(paper, wrapped, at), line)
    if best is None:
        return False
    _letter(b, paper, best[1])
    paper.take_line(best[2])
    b.add(Polyline(points=tuple(best[2].coords), layer=KEY_LAYER, lineweight=REFERENCE))
    return True


def _targets(ring: Polygon) -> list[Pt]:
    """Points just inside each side of ``ring``."""
    u0, z0, u1, z1 = ring.bounds
    inset = min(1.5, (u1 - u0) / 3.0)
    return [(u, z0 + share * (z1 - z0)) for u in (u0 + inset, u1 - inset)
            for share in (0.5, 0.3, 0.7)]
