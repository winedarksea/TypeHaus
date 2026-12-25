"""What holds a column's head against sway, read from what stands on it.

A leaning column's k = 1.0 is a claim that something else carries the sway. This finds that
something: the wall the post stands in, a beam on it that lands in a wall, a building floor on
that beam, a deck tied to a wall, or a knee brace on the same structure. ``None`` means the
model shows nothing, and the reader says so rather than assuming a k.

Oracle: ``houses/catlin/notes/sunken_garden_piers.md`` §4h.
"""

from __future__ import annotations

from typehaus.engineering.registry import EngineeringContext


def _carried(ctx: EngineeringContext, tag: str) -> list:
    """The beams on a post, the beams on those, and every floor and roof on any of them."""
    from typehaus.model.floors import FloorSystem
    from typehaus.model.spatial import Roof
    from typehaus.model.structure import Beam

    beams: dict[str, object] = {}
    reached = {tag}
    while new := [e for e in ctx.plan.all_elements() if isinstance(e, Beam)
                  and e.tag not in beams and set(e.bearing_refs or ()) & reached]:
        beams.update((b.tag, b) for b in new)
        reached |= {b.tag for b in new}
    decks = [e for e in ctx.plan.all_elements()
             if (isinstance(e, FloorSystem) and reached & set(e.joists.bearing_refs or ()))
             or (isinstance(e, Roof) and reached & set(e.bearing_refs or ()))]
    return [*beams.values(), *decks]


def head_restraint(ctx: EngineeringContext, tag: str) -> str | None:
    """What holds this post's head, in words, or ``None`` where the model shows nothing."""
    from typehaus.engineering.deck_tie_basis import wall_ties
    from typehaus.engineering.pier_basis import knee_braced
    from typehaus.model.elements import Wall
    from typehaus.model.floors import FloorSystem
    from typehaus.model.structure import Beam

    post = ctx.plan.by_tag(tag)
    if getattr(post, "within_wall", None):
        return f"{post.within_wall}, the wall it stands in"
    carried = _carried(ctx, tag)
    if knee_braced(ctx.plan, {tag, *(e.tag for e in carried)}):
        return "the knee braces on its structure (`structural.lateral_racking` grades them)"
    beams = {e.tag for e in carried if isinstance(e, Beam)}
    floors = [e for e in carried if isinstance(e, FloorSystem)]
    # A deck's other beams count: one of them landing in a wall braces the whole sheet.
    beams |= {t for floor in floors for t in floor.joists.bearing_refs or ()}
    for ref in sorted(beams):
        member = ctx.plan.by_tag(ref)
        wall = ref if isinstance(member, Wall) else next(
            (t for t in getattr(member, "bearing_refs", None) or ()
             if isinstance(ctx.plan.by_tag(t), Wall)), None)
        if wall is not None:
            floor = next((f.tag for f in floors if ref in (f.joists.bearing_refs or ())), "")
            return f"{floor}, which bears on {ref}" if wall == ref else (
                f"{ref}, which lands in {wall}")
    for floor in floors:
        if floor.service != "deck":
            return f"{floor.tag}, a floor of the building"
        if ties := wall_ties(ctx, floor):
            return f"{floor.tag}, tied to {ties[0].wall}"
    return None
