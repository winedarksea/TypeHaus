"""R310.2.3 escape wells, graded off the derived record (decision #172).

``code.R310_2_3_window_well`` keeps its applicability: a well is required exactly where an
escape opening R310.1 relies on sits below grade. Its size, position and the casement's
sweep come off ``ResolvedWindowWell``; the ladder, drainage and cover are their own rules.
"""

from __future__ import annotations

from typehaus.checks._authoring import advisory, not_applicable, passed
from typehaus.checks.code.residential._common import _fail, _na, _pass, _unknown
from typehaus.checks.code.residential.egress_openings import escape_openings
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result
from typehaus.quantities import M_PER_IN as _IN
from typehaus.quantities import inch

_SF = 0.3048 ** 2
_MIN_AREA_SF = 9.0
_MIN_DIMENSION_M = inch(36).meters
_LADDER_DEPTH_M = inch(44).meters
_MIN_RUNG_M, _MAX_SPACING_M = inch(12).meters, inch(18).meters
_MIN_OFF_WALL_M, _MAX_ENCROACH_M = inch(3).meters, inch(6).meters
_TOL = 1e-6
_WELL, _LADDER = "code.R310_2_3_window_well", "code.R310_2_3_1_well_ladder"
_DRAIN, _COVER = "code.R310_2_3_2_well_drainage", "code.R310_4_well_cover"
_RADON = "advisory.window_well_radon"


def _records(ctx: CheckContext) -> list:
    return list(getattr(ctx.model, "window_wells", ()))


@check(Tier.CODE, _WELL)
def window_well(ctx: CheckContext) -> list[Finding]:
    """R310.2.3 — a below-grade escape opening has a well you can climb out of.

    A below-grade door (a walkout) is out of scope: its areaway is R311.3's landing.
    """
    from typehaus.model.window_well import WindowWell

    code = "R310.2.3"
    grade = ctx.plan.project.site.grade
    if grade is None:
        return [_unknown(_WELL, "the site states no average-grade datum, so no opening can be "
                         "classified as below grade", (), code)]
    authored = {w.serves_opening: w for w in ctx.plan.all_elements() if isinstance(w, WindowWell)}
    records = {r.opening_tag: r for r in _records(ctx)}
    below = []
    relied_on = escape_openings(ctx)
    required = [opening for opening in ctx.model.openings if opening.tag in relied_on]
    if not required:
        return [_unknown(_WELL, "no opening is credited as an emergency escape, so none can be "
                         "placed against grade", (), code)]
    for opening in required:
        wall = ctx.model.wall(opening.host_wall)
        if opening.is_door or wall is None:
            continue
        if wall.base_ref_z_m + opening.sill_m < grade.meters - _TOL:
            below.append(opening)
    if not below:
        return [_na(_WELL, "no emergency escape opening sits below grade, so no window well "
                    "is required", (), code)]
    out: list[Finding] = []
    for opening in below:
        well, record = authored.get(opening.tag), records.get(opening.tag)
        if record is None:
            why = ("no WindowWell serves it; its absence from the model is not evidence there "
                   "is none" if well is None else f"{well.tag} derived no geometry (see "
                   "integrity.window_well)")
            out.append(_unknown(_WELL, f"escape opening {opening.tag} sits below grade and "
                                f"{why}", (opening.tag,), code))
            continue
        out.append(_grade(record, code))
    return out


def _grade(r, code: str) -> Finding:
    tags = (r.tag, r.opening_tag)
    area_sf = r.area_m2 / _SF
    smallest = min(r.width_m, r.projection_m)
    if area_sf + _TOL < _MIN_AREA_SF:
        return _fail(_WELL, f"{r.tag} is {area_sf:.1f} sf; R310.2.3 requires 9 sf of net "
                     "clear area", tags, code)
    if smallest + _TOL < _MIN_DIMENSION_M:
        return _fail(_WELL, f"{r.tag} measures {smallest / _IN:.0f}\" across; R310.2.3 "
                     "requires 36\" of both projection and width", tags, code)
    if not r.covers_opening or abs(r.centre_offset_m) > inch(1).meters \
            or abs(r.face_gap_m) > inch(1).meters:
        return _fail(_WELL, f"{r.tag} does not stand at {r.opening_tag}: it must be centred on "
                     "it, against the finish face, and as wide as its rough opening", tags, code)
    if r.swing_clear is False:
        if r.ladder_clear_m is not None and r.ladder_clear_m < r.sash_m <= r.projection_m:
            return _fail(_WELL, f"{r.tag}: {r.opening_tag}'s {r.sash_m / _IN:.1f}\" casement "
                         f"sash strikes the well ladder, {r.ladder_clear_m / _IN:.1f}\" off the "
                         "house wall; R310.2.3 requires the well to let the opening fully open",
                         tags, code)
        return _fail(_WELL, f"{r.tag}: {r.opening_tag}'s {r.sash_m / _IN:.0f}\" casement sash "
                     f"open to 90 degrees does not fit the {r.projection_m / _IN:.0f}\" x "
                     f"{r.width_m / _IN:.0f}\" net clear; R310.2.3 requires the well to let the "
                     "opening fully open", tags, code)
    swing = ("" if r.swing_clear is None else
             f"; the {r.sash_m / _IN:.0f}\" casement sash opens fully")
    return _pass(_WELL, f"{r.tag} serves {r.opening_tag}: {area_sf:.1f} sf net clear, "
                 f"{r.width_m / _IN:.0f}\" x {r.projection_m / _IN:.0f}\", "
                 f"{r.depth_m / _IN:.1f}\" rim to floor{swing}", code)


@check(Tier.CODE, _LADDER)
def well_ladder(ctx: CheckContext) -> list[Finding]:
    """R310.2.3.1 — deeper than 44" (rim to floor), a permanently affixed ladder."""
    code = "R310.2.3.1"
    records = _records(ctx)
    if not records:
        return [_na(_LADDER, "no window well is modelled", (), code)]
    out = []
    for r in records:
        depth = r.depth_m / _IN
        # Only the required 36" is protected: projection past it is credited.
        encroach = max(0.0, r.ladder_encroachment_m
                       - max(0.0, r.projection_m - _MIN_DIMENSION_M))
        if r.depth_m <= _LADDER_DEPTH_M + _TOL:
            out.append(_pass(_LADDER, f"{r.tag} is {depth:.1f}\" rim to floor: no ladder is "
                             "required at 44\" or less", code))
        elif r.cast is not None:
            out.append(_steps(r, depth, code))
        elif not r.ladder_rungs:
            out.append(_fail(_LADDER, f"{r.tag} is {depth:.1f}\" deep and the standard has no "
                             "ladder row", (r.tag,), code))
        elif (r.ladder_rung_width_m + _TOL < _MIN_RUNG_M
              or r.ladder_spacing_m > _MAX_SPACING_M + _TOL
              or r.ladder_projection_m + _TOL < _MIN_OFF_WALL_M
              or encroach > _MAX_ENCROACH_M + _TOL):
            out.append(_fail(_LADDER, f"{r.tag}'s ladder misses R310.2.3.1: rungs "
                             f"{r.ladder_rung_width_m / _IN:.1f}\" wide (12\" min), "
                             f"{r.ladder_spacing_m / _IN:.1f}\" o.c. (18\" max), "
                             f"{r.ladder_projection_m / _IN:.1f}\" off the wall (3\" min), "
                             f"{encroach / _IN:.1f}\" encroaching (6\" max)",
                             (r.tag,), code))
        else:
            out.append(_pass(_LADDER, f"{r.tag} is {depth:.1f}\" deep with a {r.ladder_rungs}-"
                             f"rung ladder inside R310.2.3.1's limits, {encroach / _IN:.2f}\" into "
                             "the required 36\" (6\" max)", code))
    return out


def _steps(r, depth: float, code: str) -> Finding:
    """A cast court's way out: the stair it names, clear of the 36" in front of the window."""
    cast, tags = r.cast, tuple(t for t in (r.tag, r.cast.steps_ref) if t)
    if not cast.steps_found:
        return _fail(_LADDER, f"{r.tag} is {depth:.1f}\" deep and "
                     + (f"{cast.steps_ref} does not climb out of it (a resolved stair, on its "
                        "floor, to its notch or rim)" if cast.steps_ref else
                        "names no stair (WindowWell.steps_ref)")
                     + "; R310.2.3.1 requires a ladder or steps", tags, code)
    reach = cast.steps_encroachment_m
    if reach > _MAX_ENCROACH_M + _TOL:
        return _fail(_LADDER, f"{cast.steps_ref} stands {reach / _IN:.1f}\" inside the 36\" "
                     f"clear square in front of {r.opening_tag} (6\" max)", tags, code)
    return _pass(_LADDER, f"{r.tag} is {depth:.1f}\" deep and {cast.steps_ref} climbs out of it, "
                 + (f"{reach / _IN:.1f}\" into" if reach > _TOL else "clear of")
                 + f" the 36\" square in front of {r.opening_tag}", code)


def _group_one(ctx: CheckContext) -> bool:
    from typehaus.checks.code.residential.foundation_protection import _group_one_soils
    from typehaus.checks.soil import site_soil_class

    return (site_soil_class(ctx.plan, ctx.profile) or "").upper() in _group_one_soils()


@check(Tier.CODE, _DRAIN)
def well_drainage(ctx: CheckContext) -> list[Finding]:
    """R310.2.3.2 — a well drains to the R405.1 foundation drainage, unless Group I soil."""
    code = "R310.2.3.2"
    records = _records(ctx)
    if not records:
        return [_na(_DRAIN, "no window well is modelled", (), code)]
    out = []
    for r in records:
        if r.cast is not None and r.cast.slab_thickness_m > 0 and not r.cast.opening_rings:
            out.append(_fail(_DRAIN, f"{r.tag}'s floor slab has no opening to the stone under it, "
                             "so rain has no way to the drain", (r.tag,), code))
        elif r.drain == "stone_to_footing_drain" and r.cast is not None \
                and not r.drain_column_m3:
            out.append(_fail(_DRAIN, f"{r.tag}'s stone does not reach {r.bed_tag}'s footing tile",
                             (r.tag,), code))
        elif r.drain in ("standpipe", "stone_to_footing_drain") and r.drain_tile:
            how = "a standpipe" if r.drain == "standpipe" else "a stone column down the wall"
            out.append(_pass(_DRAIN, f"{r.tag} drains by {how} to {r.bed_tag}'s footing tile",
                             code))
        elif _group_one(ctx):
            out.append(_pass(_DRAIN, f"{r.tag}: Group I soil, which R405.1's exception leaves "
                             "undrained", code))
        elif r.drain == "stone_bed":
            out.append(_unknown(_DRAIN, f"{r.tag} drains into its stone bed only, on soil "
                                "outside Group I: an approved alternative method needs the "
                                "AHJ's approval", (r.tag,), code))
        else:
            out.append(_fail(_DRAIN, f"{r.tag} is piped to the footing drain, but "
                             f"{r.bed_tag or 'its wall'} has no drain tile", (r.tag,), code))
    return out


@check(Tier.CODE, _COVER)
def well_cover(ctx: CheckContext) -> list[Finding]:
    """R310.4 — a cover over an escape well opens from inside without a key or tool."""
    code = "R310.4"
    covered = [r for r in _records(ctx) if r.cover_product_ref is not None
               or r.cover_releasable is not None]
    if not covered:
        return [_na(_COVER, "no window well carries a cover", (), code)]
    return [_pass(_COVER, f"{r.tag}'s cover releases from inside", code) if r.cover_releasable
            else _fail(_COVER, f"{r.tag}'s cover is not releasable from inside; R310.4 requires "
                       "it without a key, tool or special knowledge", (r.tag,), code)
            for r in covered]


@check(Tier.ADVISORY, _RADON)
def well_radon(ctx: CheckContext) -> list[Finding]:
    """A standpipe into tile that ends in a sealed radon sump opens the suction to the yard."""
    from typehaus.model.mep import Sump

    piped = [r for r in _records(ctx) if r.drain == "standpipe"]
    if not piped:
        return [not_applicable(_RADON, "no window well is piped to the footing tile")]
    sumps = {s.tag: s for s in ctx.plan.all_elements() if isinstance(s, Sump)}
    out = []
    for r in piped:
        sump = sumps.get(r.tile_discharge or "")
        if sump is not None and sump.sealed_cover and sump.radon_vent:
            out.append(advisory(_RADON, f"ADVISORY — {r.tag}'s standpipe joins tile that "
                                f"discharges to the sealed radon sump {sump.tag}: the well "
                                "becomes an open inlet to the sub-slab suction",
                                (r.tag, sump.tag), Result.UNKNOWN,
                                fix="drain the well into its stone bed or a stone column "
                                    "instead of a pipe"))
        else:
            out.append(passed(_RADON, f"{r.tag}'s standpipe does not reach a sealed radon sump"))
    return out
