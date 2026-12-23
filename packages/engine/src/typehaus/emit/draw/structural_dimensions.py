"""Dimension tiers on the structural plans S-100..S-103 (C7-E2, D1-003, D1-004).

Three tiers, inner to outer, on the south (E-W chains) and west (N-S chains), outside the
joist layout strings (``framing_layout``). Each chain says at its end what it runs to:

* **LOCATING** — every bearing line plus what a framer or a form crew places off it: pad
  and post centres and beam lines (openings are the floor plan's, floor openings are tabulated).
* **BEARING LINES C/C** — the bearing members' centrelines alone (studs, ICF core, beam),
  where LOCATING has more on it.
* **OVERALL** — face of foundation (S-100) or face of sheathing / stud (S-101..S-103), the
  same extent the A-1xx sheets state. A masonry veneer is not the building's face (D1-108).

LOCATING closes on the overall's faces (D1-105): it is seeded with them and keeps them and
every bearing line through any merge, so each station sets out from a face the sheet prints.

All of them stand clear of everything already drawn (leaders and their notes included,
at the size they will print), so a string never lands on a callout. Every station is read
off the resolved model, and every chain is snapped (``dimension_rows.snap_chain``) so the
printed 1/8" strings sum to the overall.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace

from typehaus.emit.draw._shared import (
    _dimension_label,
    is_masonry_host,
    to_in,
    wall_face_bounds,
)
from typehaus.emit.draw.annotate import text_extent
from typehaus.emit.draw.dimension_rows import (
    TIER_FIRST_IN,
    TIER_GAP_IN,
    dimension_offsets,
    row_pitch_in,
    snap_chain,
)
from typehaus.emit.draw.print_report import DimensionKind, report
from typehaus.emit.draw.scene import ArchDimension, Leader, NamedPoint, SceneBuilder, Text
from typehaus.emit.draw.typography import (
    CHAR_ASPECT,
    DIM_STRING_PT,
    MIN_PT,
    NOTES_PT,
    model_in_per_pt,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.assembly_material import assembly_structure_material
from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.veneer_ties import is_masonry_wythe

_LOG = logging.getLogger(__name__)

#: Station merge gaps tried, finest first, until a chain letters without sliding a string.
#: Under 1" so a 7/8" step between two roof edges (garage vs canopy) keeps both stations.
_MERGE_GAPS_IN = (0.5, 6.0, 12.0, 24.0, 48.0)
#: A wall is "across" an axis when its run along that axis is under this fraction of it.
_PARALLEL_TOLERANCE = 0.05
_LEADER_TEXT_H_IN = 1.6  # pdf_writer's default leader height, model inches
LOCATING = "LOCATING"
BEARING = "BRG LINES C/C"
OVERALL = "O/A FACE WALL"
_LEGEND_GAP_PT = 8.0
_TICK_CLEAR_PT = 6.0          #: from a tick's station to a figure clear of it
_TOLD_M = 0.75 * M_PER_IN   #: a point no nearer than this to any tick is not on its string
LAYOUT_LAYER = "A-ANNO-DIMS"


@dataclass(frozen=True)
class Tier:
    """One tier: its name, its raw stations (metres) along x and along y, and the words
    its chain prints on each axis (the name where there are none)."""

    label: str
    xs: tuple[float, ...] = ()
    ys: tuple[float, ...] = ()
    words: tuple[str, str] = ("", "")


def crosses(wall_axis, axis: int) -> bool:
    """Whether a wall axis runs across ``axis`` (so it is a station on that axis)."""
    (sx, sy), (ex, ey) = wall_axis
    delta = (abs(ex - sx), abs(ey - sy))
    return delta[axis] <= delta[1 - axis] * _PARALLEL_TOLERANCE


def axis_stations(axes: Iterable, axis: int) -> list[float]:
    """The ``axis`` coordinate of every line in ``axes`` that runs across it."""
    return [(p0[axis] + p1[axis]) / 2.0 for p0, p1 in axes if crosses((p0, p1), axis)]


def line_stations(axes: Iterable) -> tuple[list[float], list[float]]:
    """``(xs, ys)``: each line located on the axis it runs across."""
    axes = list(axes)
    return axis_stations(axes, 0), axis_stations(axes, 1)


def bearing_stations(model: ResolvedModel, tags: Iterable[str]) -> tuple[list[float], list[float]]:
    """``(xs, ys)`` of each bearing's member centreline (D1-102): a wall's STRUCTURE layer
    (studs, ICF core), a beam's solid. The wall axis is a layout line on the sheathing or
    form face, so stationing it called face-to-centre "c/c". Axis when nothing is framed."""
    xs: list[float] = []
    ys: list[float] = []
    walls = {wall.tag: wall for wall in model.walls}
    for tag in tags:
        wall = walls.get(tag)
        if wall is not None:
            core = [point for layer in wall.layers
                    if layer.function == "structure" and not layer.is_cavity
                    for point in layer.polygon]
            for axis, out in ((0, xs), (1, ys)):
                if not crosses(wall.axis, axis):
                    continue
                values = [point[axis] for point in core] or [wall.axis[0][axis],
                                                             wall.axis[1][axis]]
                out.append((min(values) + max(values)) / 2.0)
            continue
        ring = [point for solid in model.solids if solid.tag == tag for point in solid.outline]
        if len(ring) < 3:
            continue
        span_x = max(p[0] for p in ring) - min(p[0] for p in ring)
        span_y = max(p[1] for p in ring) - min(p[1] for p in ring)
        axis = 0 if span_x < span_y else 1  # a beam is a station across its short side
        values = [point[axis] for point in ring]
        (xs if axis == 0 else ys).append((min(values) + max(values)) / 2.0)
    return xs, ys


BEARING_WORDS = ("BEARING LINES,\nCENTER TO CENTER",) * 2


def locating_words(*axes: tuple[Sequence[float], dict[str, Sequence[float]]],
                   ) -> tuple[str, str]:
    """What LOCATING runs to on each axis, from its bearing stations and every other kind's:
    ``BEARING, BEAM`` over ``AND POST CENTERS``."""
    out = []
    for bearing, others in axes:
        kinds = [*(["BEARING"] if bearing else []), *(
            kind for kind, stations in others.items()
            if any(all(abs(at - b) > 1e-3 for b in bearing) for at in stations))] or ["BEARING"]
        text = " AND ".join([", ".join(kinds[:-1]), kinds[-1]] if kinds[1:] else kinds)
        head, _, tail = text.rpartition(" ") if len(kinds) > 1 else ("", "", text)
        out.append(f"{head}\n{tail} CENTERS" if head else f"{tail}\nCENTERS")
    return out[0], out[1]


def locating_tier(*axes: tuple[Sequence[float], dict[str, Sequence[float]]]) -> Tier:
    xs, ys = (tuple([*bearing, *(at for stations in others.values() for at in stations)])
              for bearing, others in axes)
    return Tier(LOCATING, xs, ys, locating_words(*axes))


def overall_tier(model: ResolvedModel, walls: Sequence[ResolvedWall]) -> Tier | None:
    """The face-to-face overall of ``walls`` (structure/sheathing faces), veneers left out."""
    walls = [wall for wall in walls if not is_masonry_wythe(wall)] or list(walls)
    bounds = wall_face_bounds(walls)
    if bounds is None:
        return None
    minx, maxx, miny, maxy = bounds
    words = tuple("OVERALL, OUTSIDE\nOF " + outside_words(model, walls, axis, ends)
                  for axis, ends in ((0, (minx, maxx)), (1, (miny, maxy))))
    return Tier(OVERALL, (minx, maxx), (miny, maxy), (words[0], words[1]))


def outside_words(model: ResolvedModel, walls: Sequence[ResolvedWall], axis: int,
                  ends: tuple[float, float]) -> str:
    """What stands at both ``ends`` of an overall: ``SHEATHING``, ``CONCRETE``, ``STUDS``."""
    found = {}
    for wall in walls:
        for layer in wall.layers:
            if layer.function in ("structure", "sheathing") and any(
                    abs(p[axis] - end) < 1e-4 for p in layer.polygon for end in ends):
                found["SHEATHING" if layer.function == "sheathing"
                      else core_words(model, wall)] = None
    return " AND ".join(sorted(found)) if 0 < len(found) < 3 else "WALLS"


def core_words(model: ResolvedModel, wall: ResolvedWall) -> str:
    """What a wall's structure is called on the job."""
    kind = assembly_structure_material(model.plan, wall.assembly)
    if kind == "concrete":
        return "CONCRETE"
    return "MASONRY" if is_masonry_host(wall) else "STUDS"


def emit_structural_tiers(b: SceneBuilder, tiers: Sequence[Tier | None],
                          scale: float, legend_pad_pt: float = _LEGEND_GAP_PT,
                          inner: Sequence[float] = (0.0, 0.0),
                          kind: DimensionKind = "framing_layout") -> None:
    """Draw ``tiers`` inner to outer, south and west of everything already in ``b``.

    Each side stacks only the tiers it has, each as deep as the stagger rows it used, so
    the band costs the sheet no more paper than it prints. ``inner`` is the ``(south, west)``
    paper inches of band already drawn there. A chain's name stands ``legend_pad_pt`` past
    its east or south end. ``kind`` is what a point left off a string is reported as.
    """
    box = work_box(b, scale)
    if box is None:
        return
    per_paper_in = model_in_per_pt(scale) * 72.0
    west, south = box[0], box[1]
    reach = [TIER_FIRST_IN + inner[0], TIER_FIRST_IN + inner[1]]  # off the box, (south, west)
    present = _tied([tier for tier in tiers if tier is not None], scale)
    for index, (tier, pinned) in enumerate(present):
        for axis, edge in ((0, south), (1, west)):
            if _repeats(tier, [later for later, _pins in present[index + 1:]], axis) or (
                    tier.label == BEARING and _within_locating(present, axis)):
                continue  # another tier says the same thing (a ridge on a bearing line)
            distance = reach[axis] * per_paper_in
            rows = _emit_chain(b, tier, axis, edge, -distance, scale, pinned[axis],
                               legend_pad_pt, "overall" if tier.label == OVERALL else kind)
            if rows:
                reach[axis] += (rows - 1) * row_pitch_in() + TIER_GAP_IN


def _within_locating(present: Sequence[tuple[Tier, tuple]], axis: int) -> bool:
    """Whether LOCATING holds the bearing lines and nothing else but the overall's faces."""
    tiers = {tier.label: (tier.xs, tier.ys)[axis] for tier, _pins in present}
    if LOCATING not in tiers or OVERALL not in tiers:
        return False
    floor = _MERGE_GAPS_IN[0] * M_PER_IN
    return all(any(abs(at - known) < floor for known in (*tiers[BEARING], *tiers[OVERALL]))
               for at in tiers[LOCATING])


def _tied(tiers: list[Tier], scale: float) -> list[tuple[Tier, tuple[tuple[float, ...], ...]]]:
    """Each tier with its pinned ``(xs, ys)``: LOCATING takes the overall's faces (the last
    tier) as stations and pins them and every line BRG LINES prints against any merge."""
    overall = tiers[-1] if len(tiers) > 1 else None
    bearing = next((tier for tier in tiers if tier.label == BEARING), Tier(BEARING))
    printed = [(_laid_out(stations, -1.0, scale) or ((),))[0]
               for stations in (bearing.xs, bearing.ys)]
    out = []
    for tier in tiers:
        if tier.label != LOCATING or overall is None:
            out.append((tier, ((), ())))
            continue
        out.append((replace(tier, xs=(*tier.xs, *overall.xs), ys=(*tier.ys, *overall.ys)),
                    ((*overall.xs, *printed[0]), (*overall.ys, *printed[1]))))
    return out


def _repeats(tier: Tier, later: Sequence[Tier], axis: int) -> bool:
    floor = _MERGE_GAPS_IN[0]
    mine = _chain(tier.xs if axis == 0 else tier.ys, floor)
    return any(_chain(other.xs if axis == 0 else other.ys, floor) == mine for other in later)


def _chain(stations: Iterable[float], gap_in: float,
           pinned: Iterable[float] = ()) -> list[float]:
    ordered = sorted(stations)
    if len(ordered) < 2:
        return ordered
    gap = gap_in * M_PER_IN
    floor = _MERGE_GAPS_IN[0] * M_PER_IN
    kept = [ordered[0], ordered[-1]]
    for station in sorted(pinned):
        if ordered[0] <= station <= ordered[-1] and all(abs(station - k) >= floor
                                                        for k in kept):
            kept.append(station)
    for station in ordered[1:-1]:
        if all(abs(station - k) >= gap for k in kept):
            kept.append(station)
    return snap_chain(sorted(kept))


def _laid_out(stations: Sequence[float], offset: float, scale: float,
              pinned: Sequence[float] = ()):
    """The finest merge of ``stations`` whose strings all sit on a stagger row; failing
    that, the one that slides the fewest strings (pins can keep every merge crowded)."""
    best = None
    for gap_in in _MERGE_GAPS_IN:
        chain = _chain(stations, gap_in, pinned)
        if len(chain) < 2 or chain[-1] - chain[0] < gap_in * M_PER_IN:
            break
        spans = [(chain[i + 1] - chain[i]) / M_PER_IN for i in range(len(chain) - 1)]
        offsets = dimension_offsets(spans, [_dimension_label(s) for s in spans], offset,
                                    scale)
        slides = sum(1 for _offset, shift in offsets if shift)
        if best is None or slides < best[0]:
            best = (slides, chain, offsets)
        if not slides:
            break
    return None if best is None else best[1:]


def _off_ticks(chain: Sequence[float], offsets: Sequence[tuple[float, float]],
               scale: float) -> list[tuple[float, float]]:
    """``offsets`` with each figure much wider than its own span moved off its ticks, over the
    longer of the spans beside it, where that has room for both."""
    per_pt = model_in_per_pt(scale)
    at = [s / M_PER_IN for s in chain]
    out = list(offsets)

    def half(i: int) -> float:
        width = text_extent(_dimension_label(at[i + 1] - at[i]), DIM_STRING_PT)[0]
        return (width / 2.0 + _TICK_CLEAR_PT) * per_pt

    def middle(i: int) -> float:
        return (at[i] + at[i + 1]) / 2.0 + out[i][1]

    for i in range(len(out)):
        span, mine = at[i + 1] - at[i], half(i)
        if out[i][1] or span >= mine:  # its ticks stand clear of its middle
            continue
        beside = sorted((j for j in (i - 1, i + 1) if 0 <= j < len(out)),
                        key=lambda j: at[j] - at[j + 1])
        for j in beside:
            shift = (span / 2.0 + mine) * (1.0 if j > i else -1.0)
            spot = middle(i) + shift
            if at[j + 1] - at[j] > 2.0 * mine and all(
                    abs(middle(k) - spot) >= half(k) + mine for k in range(len(out))
                    if k != i and out[k][0] == out[i][0]):
                out[i] = (out[i][0], shift)
                break
    return out


def _emit_chain(b: SceneBuilder, tier: Tier, axis: int, edge_in: float, offset: float,
                scale: float, pinned: Sequence[float], pad_pt: float,
                kind: DimensionKind) -> int:
    """Draw one chain; return the stagger rows it used (0: nothing to draw)."""
    laid = _laid_out(tier.xs if axis == 0 else tier.ys, offset, scale, pinned)
    if laid is None:
        return 0
    chain = laid[0]
    offsets = _off_ticks(chain, laid[1], scale)
    edge_m = edge_in * M_PER_IN
    left = [at for at in (tier.xs, tier.ys)[axis]
            if min(abs(at - kept) for kept in chain) >= _TOLD_M]
    if left:
        name = " ".join((tier.words[axis] or tier.label).split()).lower()
        ends = ((min(left), edge_m), (max(left), edge_m)) if axis == 0 else (
            (edge_m, min(left)), (edge_m, max(left)))
        report(_LOG, "lost", f"{len(left)} points on the {name} string", "no room between figures",
               dimension_kind=kind, box=(*to_in(ends[0]), *to_in(ends[1])))
    for index, (row_offset, shift) in enumerate(offsets):
        s0, s1 = chain[index], chain[index + 1]
        p0 = (s0, edge_m) if axis == 0 else (edge_m, s0)
        p1 = (s1, edge_m) if axis == 0 else (edge_m, s1)
        name = f"{tier.label[:3]}{axis}-{index}"
        b.add(ArchDimension(
            kind="linear",
            ends=(NamedPoint(xy=to_in(p0), name=name), NamedPoint(xy=to_in(p1), name=name)),
            p0=to_in(p0), p1=to_in(p1), offset=row_offset, text_along=shift,
            terminator="tick",
        ))
    _emit_legend(b, tier, axis, edge_in + offset, chain, offsets, scale, pad_pt)
    pitch = row_pitch_in() * model_in_per_pt(scale) * 72.0
    return 1 + max(round((abs(row) - abs(offset)) / pitch) for row, _shift in offsets)


def _emit_legend(b: SceneBuilder, tier: Tier, axis: int, line: float, chain: Sequence[float],
                 offsets: Sequence[tuple[float, float]], scale: float, pad_pt: float) -> None:
    """What the chain runs to, past its east end, or up the sheet below its south end."""
    per_pt = model_in_per_pt(scale)
    index = -1 if axis == 0 else 0
    s0, s1 = (chain[-2], chain[-1]) if axis == 0 else (chain[0], chain[1])
    middle = (s0 + s1) / 2.0 / M_PER_IN + offsets[index][1]
    half = text_extent(_dimension_label((s1 - s0) / M_PER_IN), DIM_STRING_PT)[0] * per_pt / 2.0
    if axis == 0:
        at = (max(chain[-1] / M_PER_IN, middle + half) + pad_pt * per_pt, line)
    else:
        at = (line, min(chain[0] / M_PER_IN, middle - half) - pad_pt * per_pt)
    chain_name(b, tier.words[axis] or tier.label, axis, at, scale)


def chain_name(b: SceneBuilder, words: str, axis: int, at: tuple[float, float],
               scale: float) -> None:
    per_pt = model_in_per_pt(scale)
    b.add(Text(anchor=at, content=words, height=NOTES_PT * per_pt, height_pt=NOTES_PT,
               layer="A-ANNO-DIMS", align="left" if axis == 0 else "right",
               rotation=0.0 if axis == 0 else 90.0))


def work_box(b: SceneBuilder, scale: float) -> tuple[float, float, float, float] | None:
    """``drawn_box`` of the plan without the strings already round it."""
    return drawn_box([n for n in b.build().nodes if getattr(n, "layer", "") != LAYOUT_LAYER],
                     scale)


def drawn_box(nodes: Iterable, scale: float) -> tuple[float, float, float, float] | None:
    """``(minx, miny, maxx, maxy)`` model inches of the drawing AS IT WILL PRINT at ``scale``.

    Text and leader notes are measured at their printed size (``MIN_PT`` floor), which
    ``pdf_writer._scene_bounds`` deliberately does not do.
    """
    per_pt = model_in_per_pt(scale)
    xs: list[float] = []
    ys: list[float] = []
    for node in nodes:
        points = getattr(node, "points", None) or getattr(node, "boundary", None)
        if points:
            xs.extend(p[0] for p in points)
            ys.extend(p[1] for p in points)
            continue
        if isinstance(node, Text):
            content, anchor, model_h = node.content, node.anchor, node.height
            align = node.align
        elif isinstance(node, Leader):
            content, anchor, model_h = node.text, node.at, node.height or _LEADER_TEXT_H_IN
            align = "right" if node.at[0] < node.to[0] else "left"  # pdf_writer._leader_align
            xs.append(node.to[0])
            ys.append(node.to[1])
        else:
            continue
        if not isinstance(anchor, tuple):
            continue
        pt = max(MIN_PT, node.height_pt or model_h / per_pt)
        lines = content.split("\n")
        width = max(len(line) for line in lines) * pt * CHAR_ASPECT * per_pt
        height = pt * 1.4 * len(lines) * per_pt
        turned = isinstance(node, Text) and abs(node.rotation) == 90.0
        along, across = (ys, xs) if turned else (xs, ys)
        first, second = (anchor[1], anchor[0]) if turned else anchor
        start = first - width * {"left": 0.0, "center": 0.5}.get(align, 1.0)
        along.extend((start, start + width))
        across.extend((second - height, second + height))
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)
