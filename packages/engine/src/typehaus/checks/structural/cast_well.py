"""``structural.cast_well_wall``: a cast court's walls against Minn. R. 1309.0404's table.

They stand free at the top, so R404.1's exception sends them to Table R404.1.1(5)-(7). The
drawn geometry is graded: wall height from the rim to the slab's underside (note j), backfill
from the highest grade to the slab's top (note e), and every table-wide note but k (no sill is
anchored: nothing is framed on these walls). Note e's 6" of wall over grade keeps soil off
what stands on it; at a stair notch the wall stops at the step instead, holding less soil.
A condition that misses a note FAILs; no floor slab, a soil in no column, or bearing under
note f's 2,000 psf that nobody has measured or assumed
(``Site.cast_well_soil_bearing_psf``, ``checks/soil.cast_well_assumption``) is UNKNOWN.
Hand check: ``houses/starter/notes/starter_basis.md``.
"""

from __future__ import annotations

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.soil import (
    cast_well_assumption,
    governing_frost_depth_in,
    retained_soil_class,
    retained_soil_words,
    site_soil_bearing_psf,
)
from typehaus.checks.structural._mn_r404_cantilever_table import (
    MAX_BAR_CENTRE_IN,
    SOIL_COLUMN,
    TABLE_NUMBER,
    row_for,
)
from typehaus.findings import Finding, Result
from typehaus.jurisdictions.books import MINNESOTA
from typehaus.quantities import M_PER_FT as _FT
from typehaus.quantities import M_PER_IN as _IN

CHECK_ID = "structural.cast_well_wall"
_TOL = 0.02  # inches: a metre round-trip
_BAR_AREA = {3: 0.11, 4: 0.20, 5: 0.31, 6: 0.44, 7: 0.60}
_NOTE_B_MAX_IN, _NOTE_E_TOP_IN, _NOTE_G_IN = 72.0, 6.0, 16.0
_NOTE_F_WIDTH_IN, _NOTE_F_DEPTH_IN, _NOTE_F_PSF, _NOTE_F_FC = 20.0, 8.0, 2000.0, 3000.0
_NOTE_C_GRADE = 60
_NOTE_I_BOTH_FT, _NOTE_I_ONE_FT = 35.0, 17.0


@check(Tier.STRUCTURAL, CHECK_ID, requires=MINNESOTA)
def cast_well_wall(ctx: CheckContext) -> list[Finding]:
    wells = [w for w in ctx.model.window_wells if w.cast is not None]
    if not wells:
        return [_advisory(CHECK_ID, "N/A — no cast-concrete window well is modelled", (),
                          Result.NOT_APPLICABLE)]
    return [finding for well in wells for finding in _grade(ctx, well)]


def _grade(ctx: CheckContext, well) -> list[Finding]:
    cast, tags = well.cast, (well.tag,)
    thickness = round(cast.thickness_m / _IN, 2)
    table = TABLE_NUMBER.get(int(round(thickness)), "R404.1.1(5)")
    code = f"Minn. R. 1309.0404 Table {table}"

    def finding(message: str, result: Result) -> Finding:
        return _advisory(CHECK_ID, f"{well.tag}: {message}", tags, result, code=code)

    if cast.slab_thickness_m <= 0:
        return [finding("no floor slab is poured tight to the walls, so note e's backfill "
                        "height cannot be read and the walls need a design (IRC R404.4)",
                        Result.UNKNOWN)]
    height, fill = cast.wall_height_m / _IN, cast.backfill_m / _IN
    size = (f"{thickness:g}\" wall, {height:.1f}\" from its top to the slab's underside, "
            f"holding {fill:.1f}\" over the slab")
    row = row_for(thickness, height / 12, fill / 12)
    if row is None:
        return [finding(f"{size}: outside the table, so it needs a design", Result.FAIL)]
    (_t, row_h, row_f), cells = row
    soil = (retained_soil_class(ctx.plan, ctx.profile) or "").upper()
    if soil not in SOIL_COLUMN:
        return [finding(f"{size}: soil class {soil or 'unstated'} is in no column of the table",
                        Result.UNKNOWN)]
    cell = cells[SOIL_COLUMN[soil]]
    faults = _faults(ctx, well, thickness, cell)
    steel = (f"#{cast.vertical_bar} @ {cast.vertical_spacing_m / _IN:g}\"")
    needs = "no steel" if cell is None else f"#{cell[0]} @ {cell[1]}\""
    where = f"the {row_h}' x {row_f}' row, {retained_soil_words(ctx.plan, ctx.profile)}"
    if faults:
        return [finding(f"{size} ({where}): " + "; ".join(faults), Result.FAIL)]
    out = [finding(f"{size}, {steel} against {needs} ({where})", Result.PASS)]
    stated = ctx.plan.project.site.soil_bearing_psf is not None
    assumed, refused = cast_well_assumption(ctx.plan, ctx.profile)
    bearing = site_soil_bearing_psf(ctx.plan, ctx.profile)
    place = ctx.profile.soil_bearing_psf if ctx.profile is not None else None
    if refused and not stated and place is not None and ctx.profile.name in refused:
        bearing = min(bearing or place, place)
    if assumed is not None and not refused and assumed >= _NOTE_F_PSF:
        out.append(finding(
            f"note f's 20\" x 8\" footing: {assumed:,.0f} psf soil is the owner's assumption for "
            "this footing, not a soils report", Result.PASS))
    elif bearing is None or bearing < _NOTE_F_PSF or (refused and not stated):
        said = (f"; the owner's {assumed:,.0f} psf assumption is not applied, {refused}"
                if refused else "")
        out.append(finding(
            "note f sets the 20\" x 8\" footing on 2,000 psf soil; this site "
            + (f"is stated at {bearing:,.0f}" if stated else
               f"presumes {bearing:,.0f} until a soils report says otherwise" if bearing
               else "states no bearing value") + said,
            Result.FAIL if stated else Result.UNKNOWN))
    return out


def _faults(ctx: CheckContext, well, thickness: float, cell) -> list[str]:
    cast, out = well.cast, []
    spacing = cast.vertical_spacing_m / _IN
    if cell is not None:
        have = _BAR_AREA.get(cast.vertical_bar, 0.0) / spacing
        if have + 1e-9 < _BAR_AREA[cell[0]] / cell[1]:
            out.append(f"#{cast.vertical_bar} @ {spacing:g}\" is less steel than "
                       f"#{cell[0]} @ {cell[1]}\"")
        if spacing > _NOTE_B_MAX_IN + _TOL:
            out.append(f"bars {spacing:g}\" apart (72\" at most, note b)")
        if cast.bar_grade_ksi < _NOTE_C_GRADE:
            out.append(f"Grade {cast.bar_grade_ksi} bars (Grade 60 at least, note c)")
        limit = MAX_BAR_CENTRE_IN[int(round(thickness))]
        if cast.bar_centre_from_soil_m / _IN > limit + _TOL:
            out.append(f"bars centred {cast.bar_centre_from_soil_m / _IN:g}\" from the soil "
                       f"face ({limit:g}\" at most, note c)")
    below_top = (well.rim_z_m - well.grade_m) / _IN
    if below_top < _NOTE_E_TOP_IN - _TOL:
        out.append(f"grade is {below_top:.1f}\" below the wall top (6\" at least, note e)")
    if cast.slab_edge_m is not None and cast.slab_edge_m <= 1e-4:
        out.append("a slab opening touches a wall, so the slab is not tight to it (note e)")
    width, depth = cast.footing_width_m / _IN, cast.footing_depth_m / _IN
    if width < _NOTE_F_WIDTH_IN - _TOL or depth < _NOTE_F_DEPTH_IN - _TOL:
        out.append(f"the footing is {width:g}\" x {depth:g}\" (20\" x 8\" at least, note f)")
    if (cast.footing_fc_psi or 0.0) < _NOTE_F_FC:
        out.append("the footing concrete is under 3,000 psi (note f)")
    under_slab = (cast.slab_top_z_m - cast.slab_thickness_m - cast.wall_base_z_m) / _IN
    if cell is not None and "g" in cell[2] and under_slab < _NOTE_G_IN - _TOL:
        out.append(f"the footing top is {under_slab:.1f}\" below the slab (16\" at least, note g)")
    returns, front = (v / _FT for v in cast.clear_lengths_m)
    if cell is not None and "h" in cell[2] and max(returns, front) > 2 * cast.wall_height_m / _FT:
        out.append("no footing dowels are modelled and a wall runs over twice its height "
                   "between corners (note h)")
    if front > _NOTE_I_BOTH_FT or returns > _NOTE_I_BOTH_FT:
        out.append("a wall runs over 35' between corners (note i)")
    if cast.notch_ring is not None and returns > _NOTE_I_ONE_FT:
        out.append("a notched wall runs over 17' from its corner (note i)")
    frost = governing_frost_depth_in(ctx.plan, ctx.profile)
    cover = under_slab + (cast.slab_thickness_m + cast.footing_depth_m) / _IN
    if frost is not None and cover < frost - _TOL:
        out.append(f"the footing bears {cover:.0f}\" below the court floor ({frost:.0f}\" frost)")
    return out


__all__ = ["CHECK_ID", "cast_well_wall"]
