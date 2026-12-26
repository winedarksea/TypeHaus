"""The strip of roof a gable-end truss hands the wall it stands on.

A gable-end truss is verticals at stud spacing under a top chord, with no engineered web: its
bottom chord bears on the wall from end to end and it does not span (``roof_gable``). Under a
flush rake half the bay to the next truss comes straight down on that wall. Under a rake ladder
the outlookers reach from the next truss, over the frame, to the barge rafter, so by statics the
frame takes (a + L)^2 / 2L: L the bay to the next truss, a the frame to the deck's edge. Where
another roof's deck runs on past its own last truss and lands on the same frame, half that bay
does too, filed under that roof, whose own snow it carries.

A field truss at an end station spans clear, and hands the wall nothing that is known here. So
does a gable-end truss whose published design states a gravity reaction at its bearings: its
strip has no width. Hand sums: ``tests/test_truss_gable_load.py``.
"""

from __future__ import annotations

from dataclasses import replace
from typing import NamedTuple

from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section, roof_truss_profile
from typehaus.resolve.framing.roof_gable import (
    _FLUSH_RAKE_TOLERANCE_M,
    _GABLE_PLATE_TOLERANCE_M,
    TrussLayout,
    build_truss_layout,
    gable_frame_line,
    has_rake_ladder,
    is_gable_end_position,
    walls_under_station,
)
from typehaus.resolve.model import ResolvedModel, ResolvedRoof, ResolvedWall
from typehaus.resolve.roof_edge_load import RoofEdge
from typehaus.resolve.roof_geometry import roof_height_at, roof_structure_framing

#: Two decks this near one height are one plane, and a sheet runs on across the joint.
_ONE_PLANE_M = 1.0 * M_PER_IN
#: Bays shorter than this along the frame are corner geometry.
_OVERLAP_M = 1.0 * M_PER_IN


class TrussStrip(NamedTuple):
    wall: str
    edge: RoofEdge
    run: tuple[tuple[float, float], ...]  # plan ends of the stretch it covers


def truss_strips(model: ResolvedModel, roof: ResolvedRoof) -> tuple[TrussStrip, ...]:
    """What each gable-end truss of ``roof`` brings to each wall under it."""
    layout = _layout(model, roof)
    if layout is None:
        return ()
    out: list[TrussStrip] = []
    for index in sorted({0, len(layout.positions) - 1}):
        if not is_gable_end_position(layout, index):
            continue
        edges = [_own_strip(model, roof, layout, index),
                 *_abutting_strips(model, roof, layout, index)]
        walls, why = _seats(model, layout, index)
        for wall in walls:
            out += [TrussStrip(wall.tag, replace(edge, width_m=None, unknown=why) if why else edge,
                               run) for edge, run in edges]
    return tuple(out)


def _seats(model, layout: TrussLayout, index: int) -> tuple[list[ResolvedWall], str]:
    """The walls the frame's bottom chord stands on, and why their share is not known."""
    near = [w for w in walls_under_station(model, layout.ridge_direction, layout.positions[index],
                                           layout.plate_top_m) if w.z0_m < layout.plate_top_m]
    raked = [w for w in near if w.top_z0_m is not None or w.top_z1_m is not None]
    level = [w for w in near if w not in raked]
    seats = [w for w in level if w.z1_m <= layout.plate_top_m + _GABLE_PLATE_TOLERANCE_M]
    if seats or raked:  # a raked wall stops at the deck, which it carries with the frame or for it
        return seats + raked, ""
    return level, ("it runs up past the truss's bottom chord, and what holds the truss beside it "
                   "is not drawn")


def _layout(model: ResolvedModel, roof: ResolvedRoof) -> TrussLayout | None:
    spec = roof_structure_framing(model, roof)
    if spec is None or spec.roof_frame != "truss" or roof.form != "gable":
        return None
    return build_truss_layout(model, roof, spec)


def _own_strip(model, roof, layout: TrussLayout, index: int):
    """The width of deck the frame takes: half the bay behind it and what lies past it, or a
    rake ladder's reaction, which the overhang levers up."""
    at = gable_frame_line(layout, index)
    run = (layout.plan_pt(at, layout.bear_lo), layout.plan_pt(at, layout.bear_hi))
    inward = 1 if index == 0 else -1
    key = f"truss-{index:03d}"
    if why := _spans_clear(model.plan.by_tag(roof.tag), layout, key):
        return RoofEdge(roof.tag, None, truss=True, unknown=why), run
    if len(layout.positions) < 2:
        return RoofEdge(roof.tag, None, truss=True,
                        unknown="no second truss is framed to measure its bay to"), run
    bay = abs(layout.positions[index + inward] - at)
    past = abs((layout.rake_lo if index == 0 else layout.rake_hi) - at)
    width = (past + bay) ** 2 / (2 * bay) if has_rake_ladder(layout, index) else bay / 2 + past
    return RoofEdge(roof.tag, width, truss=True), run


def _spans_clear(element, layout: TrussLayout, key: str) -> str | None:
    """Why a fabricator's published design says this frame stands on its bearings, not the wall."""
    marks = {key, roof_truss_profile(abs(layout.bear_hi - layout.bear_lo), gable=True)}
    row = next((r for r in getattr(element, "published_reactions", ())
                if r.member in marks and r.gravity_lb is not None), None)
    return None if row is None else (
        f"{row.source} publishes a gravity reaction for {row.member} at its bearings, so what "
        "it leaves on the wall between them is the fabricator's to state")


def _abutting_strips(model, roof, layout: TrussLayout, index: int):
    """The end bay of every roof whose deck runs on, in one plane, to this frame's rake."""
    low = index == 0
    along = 0 if layout.ridge_direction == "x" else 1
    rake = layout.rake_lo if low else layout.rake_hi
    # The sheets land on the frame's top chord, or past a rake ladder on its barge rafter.
    frame = gable_frame_line(layout, index)
    ladder = has_rake_ladder(layout, index)
    bearer = (rake + (1.0 if low else -1.0) * cross_section(layout.stock.barge_member).width_m / 2.0
              if ladder else frame)
    lever = 1.0  # a load on the barge rafter is on the ladder's cantilevered end
    if ladder and len(layout.positions) > 1:
        lever += abs(bearer - frame) / abs(layout.positions[1 if low else -2] - frame)
    for other in model.roofs:
        if other.tag == roof.tag or other.ridge_direction != roof.ridge_direction:
            continue
        across = [p[1 - along] for p in other.footprint]
        lo, hi = max(layout.foot_lo, min(across)), min(layout.foot_hi, max(across))
        reach = [p[along] for p in other.footprint]
        near = max(reach) if low else min(reach)  # its edge on this side
        if (hi - lo <= _OVERLAP_M or abs(near - rake) > _FLUSH_RAKE_TOLERANCE_M
                or any(abs(roof_height_at(roof, p) - roof_height_at(other, p)) > _ONE_PLANE_M
                       for p in (layout.plan_pt(rake, s) for s in (lo, (lo + hi) / 2, hi)))):
            continue
        run = (layout.plan_pt(bearer, lo), layout.plan_pt(bearer, hi))
        last = _last_line(model, other, along, low)
        if last is None:
            yield RoofEdge(other.tag, None, truss=True,
                           unknown="its last rafter is not framed yet"), run
        elif abs(near - last) > _FLUSH_RAKE_TOLERANCE_M:  # else its deck carries its own edge
            joint = min(near, rake) if low else max(near, rake)  # a lap is counted once
            yield RoofEdge(other.tag, lever * abs(joint - (last + bearer) / 2.0),
                           truss=True), run


def _last_line(model, roof: ResolvedRoof, along: int, high: bool) -> float | None:
    """The truss or rafter line of ``roof`` nearest its high (else low) end."""
    pick = max if high else min
    layout = _layout(model, roof)
    if layout is not None:
        index = len(layout.positions) - 1 if high else 0
        return (gable_frame_line(layout, index) if is_gable_end_position(layout, index)
                else layout.positions[index])
    return pick((m.p0[along] for m in roof.members if m.category in ("rafter", "barge_rafter")),
                default=None)
