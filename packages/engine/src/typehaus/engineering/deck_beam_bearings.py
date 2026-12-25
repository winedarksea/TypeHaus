"""Which glulams carry a deck, and where each one bears.

Read by ``glulam_beam``, which grades the beam, and by ``balcony_loads``, which puts its reactions
on the posts below."""

from __future__ import annotations

from typing import Any

from typehaus.engineering.context import EngineeringContext

_M_PER_FT = 0.3048


#: How far a bearing post may sit off the beam's axis, or past its ends, and still bear it.
_BEARING_TOL_M = 0.1524


def _glulam_deck_beams(ctx: EngineeringContext) -> dict[str, tuple[Any, Any]]:
    """``beam tag -> (beam, deck)`` for every glulam a ``service="deck"`` FloorSystem bears on.

    **Keyed on the beam's own MATERIAL, not on the IRC table falling short.** "Off the end of
    R507.5(1)" is the check's question and lives in ``checks/structural/deck_tables.py``,
    which this package may not import. The material is the fact that makes the member this
    module's business: a glulam has no nominal-ply row anywhere in the IRC, and its
    supplier's table is dry-use.
    """
    from typehaus.model.floors import FloorSystem
    from typehaus.model.structure import Beam
    from typehaus.resolve.assembly_material import assembly_structure_material

    out: dict[str, tuple[Any, Any]] = {}
    for deck in ctx.plan.all_elements():
        if not isinstance(deck, FloorSystem) or deck.service != "deck":
            continue
        for ref in deck.joists.bearing_refs or ():
            beam = ctx.plan.by_tag(ref)
            if not isinstance(beam, Beam) or beam.ledger_on:
                continue
            material = assembly_structure_material(ctx.plan, beam.assembly) or ""
            if material.startswith("glulam"):
                out.setdefault(beam.tag, (beam, deck))
    return out


def _bearing_stations(ctx: EngineeringContext, beam: Any) -> (
        tuple[tuple[float, str], tuple[float, str], tuple[float, float, float]] | str):
    """``((t, post) at the low bearing, (t, post) at the high one, (a, span, b) ft)``, or why not.

    Stations are the ``bearing_refs`` posts projected onto the node-to-node axis. Exactly
    two distinct bearings are graded; one is a cantilever and three are continuous, and
    this two-support pass says so rather than guessing.
    """
    start = ctx.plan.by_tag(beam.start_node or "")
    end = ctx.plan.by_tag(beam.end_node or "")
    if start is None or end is None:
        return "two placed nodes to take the beam's length between"
    (x0, y0), (x1, y1) = start.position.xy_m, end.position.xy_m
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    if length <= 0.0:
        return "two distinct nodes to take the beam's length between"
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    stations: list[tuple[float, str]] = []
    for ref in beam.bearing_refs or ():
        position = getattr(ctx.plan.by_tag(ref), "position", None)
        if position is None or not hasattr(position, "xy_m"):
            return f"bearing ref {ref} placed as a point support (a post) on {beam.tag}"
        px, py = position.xy_m[0] - x0, position.xy_m[1] - y0
        t, off = px * ux + py * uy, abs(px * uy - py * ux)
        if off > _BEARING_TOL_M or not -_BEARING_TOL_M <= t <= length + _BEARING_TOL_M:
            return f"bearing ref {ref} under {beam.tag}'s axis ({off / _M_PER_FT:.2f}' off it)"
        if all(abs(t - other) > 0.0762 for other, _ in stations):
            stations.append((min(max(t, 0.0), length), ref))
    if len(stations) != 2:
        why = ("a single bearing is a cantilever" if len(stations) == 1 else
               "no bearing_refs" if not stations else
               f"{len(stations)} bearings make a continuous beam")
        return f"exactly two bearings under {beam.tag} ({why}; this pass grades two)"
    lo, hi = sorted(stations)
    return lo, hi, (lo[0] / _M_PER_FT, (hi[0] - lo[0]) / _M_PER_FT, (length - hi[0]) / _M_PER_FT)
