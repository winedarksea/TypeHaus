"""The direct-vent pair's own spacing, for ``mep.vent_termination_clearance`` (#179).

The maker tables a sidewall pair by arrangement (``VentTerminationRule``): ``level`` (both
pipes straight out) or ``raised`` (the flue turned up outside). Read off the resolved pipes:

* centre spacing: plan distance between the two open ends;
* clear spacing: the closest plan gap between the two outdoor legs, pipe face to pipe face;
* height difference: the flue's end over the intake's highest outdoor point (the crown of a
  snorkel, the conservative reading of Fig. 19's "12 in. min between intake and vent");
* projection: an end's distance off its terminal's wall, plus the radius of a pipe that ends
  turned up or down.
"""

from __future__ import annotations

import math

from typehaus.checks._authoring import failed, passed, unknown
from typehaus.findings import Finding
from typehaus.quantities import M_PER_IN as _IN

CID = "mep.vent_termination_clearance"
_CODE = "IFGC 2018 503.2.3 (the manufacturer's instructions)"
#: The flue's outdoor leg climbing more than this is turned up outside.
_RAISED_M = 3 * _IN


def _wall_of(ctx, terminal_tag: str):
    from typehaus.resolve.soffits import wall_footprint

    element = next((e for e in ctx.plan.all_elements() if e.tag == terminal_tag), None)
    attachment = getattr(getattr(element, "location", None), "attachment", None)
    wall = next((w for w in ctx.model.walls
                 if w.tag == getattr(attachment, "wall_ref", None)), None)
    return wall_footprint(wall) if wall is not None else None


def _projection(ctx, vent) -> float | None:
    from shapely.geometry import Point

    footprint = _wall_of(ctx, vent.terminal_tag) if vent.terminal_tag else None
    if footprint is None or footprint.is_empty:
        return None
    end, before = vent.points[-1], vent.points[-2]
    plumb = math.dist(end[:2], before[:2]) < 1e-3
    return footprint.distance(Point(end[:2])) + (vent.radius_m if plumb else 0.0)


def _check(out, label, value, low, high, tags) -> None:
    for bound, worse, word in ((low, lambda v, b: v < b, "min"),
                               (high, lambda v, b: v > b, "max")):
        if bound is not None and worse(value, bound.meters - (1e-4 if word == "min" else -1e-4)):
            out.append(failed(CID, f"{label} {value / _IN:.1f}\" against the maker's {word} "
                                   f"{bound.meters / _IN:g}\"", tags, _CODE))


def pair_findings(ctx, types: dict) -> list[Finding]:
    vents = {(v.appliance_tag, v.system): v for v in getattr(ctx.model, "appliance_vents", [])}
    out: list[Finding] = []
    for (appliance, system), flue in sorted(vents.items()):
        intake = vents.get((appliance, "combustion_air"))
        if system != "flue" or intake is None:
            continue
        element = next((e for e in ctx.plan.all_elements() if e.tag == appliance), None)
        piping = getattr(types.get(getattr(element, "type_ref", None) or ""), "vent_piping", None)
        tags = tuple(t for t in (appliance, flue.terminal_tag, intake.terminal_tag) if t)
        if not flue.outdoor_points or not intake.outdoor_points:
            out.append(unknown(CID, f"{appliance}: the pair does not both leave the envelope, "
                                    "so its spacing is not read as a sidewall pair", tags, _CODE))
            continue
        rise = max(p[2] for p in flue.outdoor_points) - flue.outdoor_points[0][2]
        arrangement = "raised" if rise > _RAISED_M else "level"
        rule = next((r for r in getattr(piping, "terminations", ())
                     if r.arrangement == arrangement), None)
        if rule is None:
            out.append(unknown(CID, f"{appliance}: the manual's {arrangement} pair spacing is "
                                    "not read", tags, _CODE))
            continue
        start = len(out)
        centres = math.dist(flue.points[-1][:2], intake.points[-1][:2])
        clear = min(math.dist(a[:2], b[:2]) for a in flue.outdoor_points
                    for b in intake.outdoor_points) - flue.radius_m - intake.radius_m
        height = flue.points[-1][2] - max(p[2] for p in intake.outdoor_points)
        _check(out, f"{appliance} pair ({arrangement}): ends on centre", centres,
               rule.center_spacing_min, rule.center_spacing_max, tags)
        _check(out, f"{appliance} pair ({arrangement}): clear between pipes", clear,
               rule.clear_spacing_min, rule.clear_spacing_max, tags)
        _check(out, f"{appliance} pair ({arrangement}): flue end over the intake", height,
               rule.height_difference_min, rule.height_difference_max, tags)
        projections = []
        for vent, low, high, word in ((flue, rule.vent_projection_min, rule.vent_projection_max,
                                       "flue"),
                                      (intake, None, rule.intake_projection_max, "intake")):
            if low is None and high is None:
                continue
            value = _projection(ctx, vent)
            if value is None:
                out.append(unknown(CID, f"{appliance}: the {word} end's wall is not resolved, "
                                        "so its projection is not measured", tags, _CODE))
                continue
            projections.append(f"{word} {value / _IN:.1f}\" off the wall")
            _check(out, f"{appliance} pair ({arrangement}): {word} off the wall", value, low,
                   high, tags)
        if len(out) == start:
            out.append(passed(CID, f"{appliance} pair ({arrangement}): ends {centres / _IN:.1f}\" "
                                   f"apart, {clear / _IN:.1f}\" clear, flue "
                                   f"{height / _IN:.1f}\" over the intake"
                                   + "".join(f", {p}" for p in projections), tags, _CODE))
    return out
