"""The parts BETWEEN the deck and the lines that resist it — and the torsion nobody carried.

``lateral_system`` grades the deck and the panels. What stood between them, named and
ungraded, was the load path: the collector along each support line, the CONNECTION at each
end of it, the concrete under the hold-down, and the torsional term a rigid split leaves over.
This module computes those rows and hands them back; the record they land on is still one
item per roof, because they are one design (``lateral_system``'s own doctrine).

** A COLLECTOR'S MEMBER IS NEVER THE QUESTION. ** A header dragging a few hundred pounds
of axial force is 0.007 ksi. The joint at its end is where a collector fails, so what is
graded here is the connection: the published interaction of the tie that holds it, at the
line reaction the deck actually delivers — with the torsional increment in it.

**Oracle.** ``houses/catlin/notes/north_entry_canopy_lateral.md`` §8c-§8g (§8c corrected by
``canopy_west_band.md`` §2);
``tests/test_lateral_system_calcs.py`` reproduces it.
"""

from __future__ import annotations

from typing import Any

from typehaus.engineering import delivery_working as DW
from typehaus.engineering.frame_cases import FrameCase
from typehaus.engineering.item import LimitState, Quantity
from typehaus.engineering.torsion import Torsion, line_force_lb

_M_PER_FT = 0.3048
#: A plan length short of the deck by less than this is the deck: float residue, not a gap.
_PLAN_TOLERANCE_FT = 1e-6


def torsion_rows(torsions: dict[str, Torsion]) -> tuple[list[LimitState], list[Quantity],
                                                        list[str]]:
    """The stability row, the inputs and the note. Magnitudes ride on the collector rows."""
    states: list[LimitState] = []
    inputs: list[Quantity] = []
    notes: list[str] = []
    for axis, torsion in sorted(torsions.items()):
        direction = "N-S" if axis == "y" else "E-W"
        inputs += [Quantity(f"torsion_eccentricity_{axis}", torsion.eccentricity_ft, "ft",
                            0.01),
                   Quantity(f"torsion_moment_{axis}", torsion.moment_lb_ft, "lb-ft", 1.0)]
        states.append(LimitState(
            f"torsional stability, {direction}", 0.0 if torsion.stable else 1.0, 1.0, "",
            f"IBC 2018 §1604.4 with the moment term kept: {torsion.how}",
            is_detailing=True))
        worst = max(torsion.multipliers.values(), default=1.0)
        notes.append(
            f"TORSION, {direction}: {torsion.how} Each line's direct share is multiplied by "
            + ", ".join(f"{tag} {torsion.multipliers[tag]:.2f}x"
                        for tag in sorted(torsion.multipliers))
            + f" (worst {worst:.2f}x), and the lines running the other way take "
            + ", ".join(f"{tag} {abs(force):,.0f} lb"
                        for tag, force in sorted(torsion.across_lb.items()))
            + " as the couple that closes the free body.")
    return states, inputs, notes


def collector_rows(ctx: Any, roof: Any, cases: list[FrameCase],
                   torsions: dict[str, Torsion],
                   states: list[LimitState], notes: list[str],
                   inputs: list[Quantity]) -> None:
    """Every collector row this roof owes: the panel lines, the column heads, the strap line."""
    for case in cases:
        torsion = torsions.get(case.axis)
        for wall_tag in case.panel_tags:
            _panel_collector(ctx, roof, case, wall_tag, states)
        for column_tag in case.column_tags:
            _head_collector(ctx, case, torsion, column_tag, states, notes, inputs)
    _strap_line(ctx, roof, cases, torsions, states, notes, inputs)


def _panel_collector(ctx: Any, roof: Any, case: FrameCase, wall_tag: str,
                     states: list[LimitState]) -> None:
    """A panel that spans the deck's whole depth IN PLAN needs no drag strut along the line.

    Plan only. Whether the shear can get DOWN to the panel — a panel whose top stops short of
    its collector leaves a band the deck must cross — is ``lateral_band``'s question, and a
    band nothing bridges makes the record INCOMPLETE there, not zero here.
    """
    from typehaus.engineering.lateral_lines import _ends_ft

    wall = ctx.plan.by_tag(wall_tag)
    share = case.columns_governing.shares.get(wall_tag)
    ends = _ends_ft(ctx, wall) if wall is not None else None
    if ends is None or share is None or case.depth_ft <= 0.0:
        return
    index = 1 if case.axis == "y" else 0
    lo, hi = sorted((ends[0][index], ends[1][index]))
    roof_values = [p[index] / _M_PER_FT for p in roof.footprint]
    overlap = max(0.0, min(hi, max(roof_values)) - max(lo, min(roof_values)))
    overlap += _skin_gaps_ft(ctx, wall_tag, ends[0][1 - index], index, (lo, hi),
                             (min(roof_values), max(roof_values)))
    if case.depth_ft - overlap < _PLAN_TOLERANCE_FT:
        overlap = case.depth_ft
    drag_length = max(0.0, case.depth_ft - overlap)
    unit_shear = share * case.diaphragm_shear_lb / case.depth_ft
    states.append(LimitState(
        f"{wall_tag} collector (drag into the line)", case.depth_ft, max(overlap, 1e-9),
        "ft",
        f"the deck's {case.depth_ft:.3f}' of boundary on this line against "
        f"{overlap:.3f}' of panel under it, so the drag length is {drag_length:.3f}' and "
        f"the drag force {unit_shear:.1f} plf x {drag_length:.3f}' = "
        f"{unit_shear * drag_length:,.0f} lb in PLAN; the band between the panel's top and "
        f"the collector, if any, is graded on its own rows",
        is_detailing=True))


def _skin_gaps_ft(ctx: Any, wall_tag: str, across_ft: float, index: int,
                  panel: tuple[float, float], deck: tuple[float, float]) -> float:
    """Deck edge past a panel end that another wall's own layers fill, in plan (E2-101).

    A panel stopped on a wall's cladding face (W-BW-SCREEN on W-G-S) cannot reach a deck edge
    drawn to that wall's outer face; the strip between is the other wall, not a drag length.
    """
    from shapely.geometry import LineString, Polygon

    from typehaus.resolve.overlay import union_all

    filled = 0.0
    for a, b in ((deck[0], panel[0]), (panel[1], deck[1])):
        if b - a <= _PLAN_TOLERANCE_FT:
            continue
        gap = LineString([(v * _M_PER_FT, across_ft * _M_PER_FT)[::1 if index == 0 else -1]
                          for v in (a, b)])
        skins = [ring for wall in ctx.model.walls if wall.tag != wall_tag
                 for layer in wall.layers if layer.polygon and len(layer.polygon) >= 3
                 for ring in [Polygon(layer.polygon)] if ring.intersects(gap)]
        if skins and union_all(skins).buffer(1e-6).covers(gap):
            filled += b - a
    return filled


def _head_collector(ctx: Any, case: FrameCase, torsion: Torsion | None, column_tag: str,
                    states: list[LimitState], notes: list[str],
                    inputs: list[Quantity]) -> None:
    """The collector's END CONNECTION at a cast column: the head tie's published interaction."""
    from typehaus.engineering.column_head_uplift import _net_uplift
    from typehaus.engineering.pier_basis import cast_piers

    post = ctx.plan.by_tag(column_tag)
    connector = getattr(post, "head_connector", None)
    if connector is None or connector.lateral_lb is None or connector.uplift_lb is None:
        return
    rule = getattr(connector, "interaction_rule", None)
    if not rule:
        return
    direct = case.columns_governing.shares.get(column_tag, 0.0) * case.diaphragm_shear_lb
    force = line_force_lb(torsion, column_tag, direct)
    across = abs(torsion.across_lb.get(column_tag, 0.0)) if torsion is not None else 0.0
    pier = next((p for p in cast_piers(ctx) if p.tag == column_tag), None)
    if pier is None:
        return
    uplift = _net_uplift(ctx, pier, notes=[])
    if uplift is None:
        return
    share = 1 if connector.set_rated else connector.tie_count
    perpendicular = getattr(connector, "lateral_f2_lb", None) or connector.lateral_lb
    unity = (max(uplift, 0.0) / share / connector.uplift_lb
             + force / connector.lateral_lb + across / perpendicular)
    direction = "N-S" if case.axis == "y" else "E-W"
    inputs.append(Quantity(f"collector_reaction_{column_tag}_{case.axis}", force, "lb", 1.0))
    states.append(LimitState(
        f"{column_tag} collector end connection, {direction}", unity, 1.0, "",
        f"{rule}; {connector.tie} x{connector.tie_count}"
        f"{' (the rated set)' if connector.set_rated else ''}: uplift "
        f"{uplift:,.0f}/{share} / {connector.uplift_lb:,.0f} + in-plane {force:,.0f} / "
        f"{connector.lateral_lb:,.0f} + the torsional couple's {across:,.0f} / "
        f"{perpendicular:,.0f}. The in-plane force is this line's direct share "
        f"({direct:,.0f} lb) WITH its torsional increment; 0.6D + 0.6W",
        **DW.cw(DW.NET_UPLIFT),
        working=DW.head_collector(uplift, share, connector.uplift_lb, force, direct,
                                  connector.lateral_lb, across, perpendicular, unity, rule)))


def _strap_line(ctx: Any, roof: Any, cases: list[FrameCase], torsions: dict[str, Torsion],
                states: list[LimitState], notes: list[str],
                inputs: list[Quantity]) -> None:
    """A support line with no member on it, collected by a tie line into a NEIGHBOURING roof.

    The canopy's north line is the case: the fourth truss was dropped, so nothing of this
    roof stands on the line its E-W reaction is delivered along, and what carries that force
    is the strap line tying this deck to the next roof's own gable frame. That crossing is a
    fact about the building and is printed, not hidden inside a passing row.
    """
    from typehaus.hardware.catalog import allowable_for_model
    from typehaus.model.enums import ConnectorKind

    # A declared delivery grades the same straps at 100% of the shear, both ways across the
    # joint (`diaphragm_delivery`); a second, smaller row here would be two answers.
    spec = getattr(ctx.plan.by_tag(roof.tag), "diaphragm", None)
    if getattr(spec, "delivers_to", None) is not None:
        return
    ties = [e for e in ctx.plan.all_elements()
            if getattr(e, "kind", None) is ConnectorKind.TENSION_TIE
            and roof.tag in (getattr(e, "connects", ()) or ())
            and len(getattr(e, "connects", ()) or ()) > 1]
    if not ties:
        return
    allowable = allowable_for_model(ties[0].size or "", ctx.plan)
    capacity = allowable.uplift_lb if allowable is not None else None
    plan = [[t.position.xy_m[i] / _M_PER_FT for t in ties] for i in (0, 1)]
    runs = [max(values) - min(values) for values in plan]
    along = 0 if runs[0] >= runs[1] else 1       # the line is the way its own ties run
    axis, way = ("x", "E-W") if along == 0 else ("y", "N-S")
    length_ft = runs[along]
    line_at = sum(plan[1 - along]) / len(ties)
    case = next((c for c in cases if c.axis == axis), None)
    if case is None or length_ft <= 0.0:
        return
    torsion = torsions.get(axis)
    nearest = min(case.column_tags,
                  key=lambda tag: abs(_column_station(ctx, tag, 1 - along) - line_at),
                  default=None)
    if nearest is None:
        return
    direct = case.columns_governing.shares.get(nearest, 0.0) * case.diaphragm_shear_lb
    force = line_force_lb(torsion, nearest, direct)
    per_strap = force / len(ties)
    others = sorted({t for tie in ties for t in tie.connects if t != roof.tag})
    inputs.append(Quantity("collector_strap_line_lb", force, "lb", 1.0))
    if allowable is None or capacity is None:
        notes.append(
            f"THE {way} COLLECTOR AT THE {ties[0].tag.rsplit('-', 1)[0]} LINE IS NOT GRADED: "
            f"`{ties[0].size}` has no published allowable in this catalog.")
        return
    states.append(LimitState(
        f"{ties[0].size} strap line collector ({len(ties)} ties)", per_strap, capacity, "lb",
        f"{allowable.citation.split(':')[0]}; {force:,.0f} lb of {way} line reaction over "
        f"{length_ft:.1f}' = {force / length_ft:.1f} plf, {per_strap:.1f} lb per tie. "
        f"THE FORCE RUNS ALONG THE JOINT, not across it: the tabulated value is the STEEL "
        f"strength and the nail group behind it is direction-independent for a fastener "
        f"under 1/4in (NDS 12.3). {allowable.fasteners}", **DW.cw(DW.WIND_ASD),
        working=DW.strap_line(force, len(ties), per_strap, capacity, ties[0].size, way)))
    notes.append(
        f"THE {way} COLLECTOR AT THIS LINE CROSSES INTO {', '.join(others)}. No member of "
        f"{roof.tag} stands on it, so the line reaction is collected by the "
        f"{len(ties)} {ties[0].size} tie(s) into the neighbouring roof's own frame — which "
        f"is the one direction in which this roof is not freestanding. Gravity still crosses "
        f"nowhere.")


def _column_station(ctx: Any, tag: str, index: int) -> float:
    post = ctx.plan.by_tag(tag)
    return post.position.xy_m[index] / _M_PER_FT if post is not None else 0.0
