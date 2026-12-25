"""What holds a column's head against sway, read from what stands on it.

A leaning column's k = 1.0 is a claim that something else carries the sway. This finds that
something: a wall of the building (the one the post stands in, or one a beam, floor or roof on
it reaches), a deck tied to such a wall, or knee braces on its frame in both plan directions.
``None`` means the model shows nothing, and the reader says so rather than assuming a k.

Oracle: ``houses/catlin/notes/sunken_garden_piers.md`` §4h.
"""

from __future__ import annotations

from typing import Any

from typehaus.engineering.registry import EngineeringContext

#: Walls this close in plan are joined: a tee's branch stops at the through wall's face.
_JOINED_M = 0.1


def _building_walls(ctx: EngineeringContext) -> set[str]:
    """The walls that brace each other: joined, on one storey, into a run that closes a loop, and
    the walls under or over one. A guard and a wall standing alone are braced by nothing.
    """
    from shapely.geometry import LineString

    from typehaus.resolve.overlay import union_all

    lines: dict[str, dict[str, Any]] = {}
    for wall in ctx.model.walls:
        if not getattr(ctx.plan.by_tag(wall.tag), "guard", False):
            lines.setdefault(wall.storey, {})[wall.tag] = LineString(wall.axis)
    loops = []
    out: set[str] = set()
    for here in lines.values():
        joined = union_all([line.buffer(_JOINED_M) for line in here.values()])
        found = [part for part in getattr(joined, "geoms", (joined,)) if part.interiors]
        out |= {tag for tag, line in here.items() if any(p.intersects(line) for p in found)}
        loops += found
    return out | {tag for here in lines.values() for tag, line in here.items()
                  if any(p.intersection(line).length > line.length / 2 for p in loops)}


def _carried(ctx: EngineeringContext, tag: str) -> list:
    """The beams on a post, the beams on those, and every floor and roof on any of them."""
    from typehaus.model.structure import Beam

    beams: dict[str, object] = {}
    reached = {tag}
    while new := [e for e in ctx.plan.all_elements() if isinstance(e, Beam)
                  and e.tag not in beams and set(e.bearing_refs or ()) & reached]:
        beams.update((b.tag, b) for b in new)
        reached |= {b.tag for b in new}
    return [*beams.values(), *(e for e, refs in _sheets(ctx) if reached & refs)]


def _sheets(ctx: EngineeringContext) -> list[tuple[Any, set[str]]]:
    """Every floor and roof, with what it bears on: each ties the heads under it together."""
    from typehaus.model.floors import FloorSystem
    from typehaus.model.spatial import Roof

    return [(e, set((e.joists if isinstance(e, FloorSystem) else e).bearing_refs or ()))
            for e in ctx.plan.all_elements() if isinstance(e, (FloorSystem, Roof))]


def _wall_under(ctx: EngineeringContext, tag: str, walls: set[str]) -> str | None:
    """The first of ``walls`` a member is, is bolted to or lands in, down through its beams."""
    from typehaus.model.structure import Beam

    seen: set[str] = set()
    todo = [tag]
    while todo:
        ref = todo.pop(0)
        if ref in walls:
            return ref
        if ref not in seen and isinstance(beam := ctx.plan.by_tag(ref), Beam):
            todo += [*(beam.bearing_refs or ()), beam.ledger_on or ""]
        seen.add(ref)
    return None


def _braced_along(ctx: EngineeringContext, tag: str, axis: str) -> bool:
    """Is a knee brace running along ``axis`` on the frame that ties this head along it?

    A beam ties the posts under it along its own run; a floor or roof ties every post under it.
    """
    from typehaus.engineering.balcony_wind import runs_along
    from typehaus.model.structure import Beam, KneeBrace, Post

    beams = {e.tag: set(e.bearing_refs or ()) for e in ctx.plan.all_elements()
             if isinstance(e, Beam)}
    along = [{t, *refs} for t, refs in beams.items()
             if runs_along(ctx.plan, ctx.plan.by_tag(t)) == axis]
    for sheet, refs in _sheets(ctx):
        under = {sheet.tag, *refs}
        while more := {t for b in under & beams.keys() for t in beams[b]} - under:
            under |= more
        along.append(under)
    tied = {tag}
    while more := {t for group in along if group & tied for t in group} - tied:
        tied |= more
    at = {e.position.xy_m for t in tied if isinstance(e := ctx.plan.by_tag(t), Post)}
    return any(isinstance(e, KneeBrace) and e.axis == axis
               and (set(e.connects) & tied if e.connects else e.position.xy_m in at)
               for e in ctx.plan.all_elements())


def head_restraint(ctx: EngineeringContext, tag: str) -> str | None:
    """What holds this post's head, in words, or ``None`` where the model shows nothing."""
    from typehaus.engineering.deck_tie_basis import wall_ties
    from typehaus.model.floors import FloorSystem

    walls = _building_walls(ctx)
    if (inside := getattr(ctx.plan.by_tag(tag), "within_wall", None)) in walls:
        return f"{inside}, the wall it stands in"
    if _braced_along(ctx, tag, "x") and _braced_along(ctx, tag, "y"):
        return "the knee braces on its structure (`structural.lateral_racking` grades them)"
    carried = _carried(ctx, tag)
    sheets = {e.tag: refs for e, refs in _sheets(ctx)}
    for member in carried:
        for ref in sorted(sheets.get(member.tag, ())) or [member.tag]:
            if wall := _wall_under(ctx, ref, walls):
                if ref == member.tag:
                    return f"{ref}, which lands in {wall}"
                return f"{member.tag}, which bears on {ref}" + (
                    "" if ref == wall else f", which lands in {wall}")
    for floor in carried:
        if isinstance(floor, FloorSystem) and (tie := next(
                (t for t in wall_ties(ctx, floor) if t.wall in walls), None)):
            return f"{floor.tag}, tied to {tie.wall}"
    return None
