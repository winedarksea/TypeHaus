"""How a roof diaphragm's shear lands: on each shear panel, and on each cast column's head.

Read by ``lateral_system``, which grades the panels, by ``deck_tie_basis``, whose deck carries
them, and by ``column_head_joint``."""

from __future__ import annotations

from typehaus.engineering.context import EngineeringContext
from typehaus.engineering.roof_lateral import roof_winds
from typehaus.engineering.roof_moment import frame_cases_of


def panel_forces(ctx: EngineeringContext, roof_tag: str) -> dict[str, dict[str, float]]:
    """``axis -> {panel wall tag: ASD lb}`` — what a roof's shear panels are graded at.

    Where the roof DELIVERS to a neighbour, the envelope of
    ``notes/canopy_garage_diaphragm.md`` §4: every panel is taken at 100% of the deck-level
    shear along its own direction, because no stiffness judgement is made across the joint.
    Otherwise the panel's share of the frame distribution ``roof_moment`` built, as before.
    """
    from typehaus.engineering.lateral_lines import panel_runs_along, panels_under
    from typehaus.engineering.roof_moment import frame_cases_of

    element = ctx.plan.by_tag(roof_tag)
    spec = getattr(element, "diaphragm", None)
    out: dict[str, dict[str, float]] = {}
    cases = frame_cases_of(ctx, roof_tag)
    framed = {case.axis for case in cases}
    if spec is not None and spec.delivers_to is not None:
        wind = roof_winds(ctx).get(roof_tag)
        resolved = next((r for r in ctx.model.roofs if r.tag == roof_tag), None)
        if wind is None or resolved is None:
            return out
        # ** 100% ONLY ON AN AXIS THE DECK HAS NO FRAME ON. ** Where cast columns share the
        # axis with the panel (the `cast` variant), the panel's share of the canopy's OWN
        # frame is a split inside one structure and stands; what the envelope refuses is a
        # stiffness judgement ACROSS the joint, and the garage is graded at 100% for that.
        for wall in panels_under(ctx, resolved):
            for axis in ("x", "y"):
                if axis not in framed and panel_runs_along(ctx, wall, axis):
                    here = out.setdefault(axis, {})
                    here[wall.tag] = max(here.get(wall.tag, 0.0), wind.delivered_lb(axis))
    for case in cases:
        here = out.setdefault(case.axis, {})
        for tag, share in case.panels_governing.shares.items():
            if tag in case.panel_tags:
                here[tag] = max(here.get(tag, 0.0), share * case.diaphragm_shear_lb)
    return out


def _declared(ctx: EngineeringContext) -> list[str]:
    """Roof tags carrying a ``DiaphragmSpec`` — the ones that made the claim."""
    from typehaus.model.spatial import Roof

    roofs = [e for e in ctx.plan.all_elements()
             if isinstance(e, Roof) and e.diaphragm is not None]
    # A roof that only RECEIVES a neighbour's delivery is graded on the delivering roof's
    # item — one design, one seal — and has no item of its own unless it delivers too.
    receivers = {r.diaphragm.delivers_to.roof for r in roofs
                 if r.diaphragm.delivers_to is not None}
    return sorted(r.tag for r in roofs
                  if r.tag not in receivers or r.diaphragm.delivers_to is not None)


def column_head_reactions(ctx: EngineeringContext) -> dict[str, dict[str, float]]:
    """``column tag -> {axis: ASD lb}`` — the diaphragm's share delivered to each column head.

    The prop reaction ``column_head_joint`` grades the head connector against, exported
    rather than back-solved (the ``frame_cases.BaseCase.shear`` doctrine). It is the column's
    torsion-corrected share of the deck's shear (``FrameCase.column_forces_lb``), the same
    number ``roof_moment`` puts at the roof plane; netting off the column's own drag reaction
    would reduce it, and is not done. 
    """
    out: dict[str, dict[str, float]] = {}
    for roof_tag in _declared(ctx):
        for case in frame_cases_of(ctx, roof_tag):
            for column, force in case.column_forces_lb.items():
                here = out.setdefault(column, {})
                here[case.axis] = max(here.get(case.axis, 0.0), force)
    return out
