"""``structural.veneer_cavity_width`` — an anchored masonry veneer's tie reach and airspace.

**Subject.** Every anchored wythe (``veneer_ties.anchored_wythes``): masonry on its own air
gap with no ``lateral_support``. None anywhere is N/A, from every wall examined.

**The rule.** IRC R703.8.4 and Table R703.8.4(1), by the profile's ``irc_year``: the back
of the wythe stands at most the row's maximum off the backing (stud or concrete face), and
at least 1" nominal off the sheathing or foam. R703.8.4.1 sets the tie spacing a PASS
prints: 2.67 sf per tie (2 sf over 30 psf ASD wall pressure), 32" o.c. horizontally, 24"
vertically.

**Past every row the adopted edition publishes** the wythe is beyond the prescriptive path:
reported through ``veneer_anchor/<wythe>``, the dated dependency that names what has to
happen instead: the house's ``VeneerTieStandard`` may detail the ties to a later edition's row,
and the permit application then waits for a code based on it, with an R104.11 request as the
fallback.
Never a silent FAIL.

**Where the ties land** (``veneer_tie_layout``): on studs, never into a concrete stretch, each
within the 2.67 sf (or 2 sf) a tie carries and within 12" of an opening over 16" (R703.8.4.1.1).
**What they must take**, by the ``VeneerTieStandard``'s own Table 6 row (none is UNKNOWN): the
wythe stands on flashing over its support, so the support slides under it and each tie carries
only friction drag, mu x the wythe's weight / the tie count, in both directions of movement, with
wind (TN 3C's tributary method, 2.5 p At for a slotted tie's 3,000 lb/in) against TMS 402-22
Table 6. The friction is a stated upper bound of 1.0 (unverified) until one is sourced
(``VeneerTieStandard.friction_on_flashing``); FAIL with no bond break (the ties would take
stiffness x the support's closure). **No drag** where the model shows one body under the wythe
and its backing both (``veneer_ties.shared_support``): that support cannot slide under it.

Oracle: ``houses/catlin/notes/sunken_garden_veneer_beam.md`` §6k, reproduced by
``tests/test_veneer_cavity.py``.
"""

from __future__ import annotations

from typing import Any

from typehaus import veneer_tie_layout, veneer_ties, wind
from typehaus.checks._authoring import engineered
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.structural._veneer import ungraded_masonry_cladding
from typehaus.findings import Finding, failed, not_applicable, passed, unknown
from typehaus.model.veneer_tie import VeneerTieStandard

_ID = "structural.veneer_cavity_width"
_CODE = "IRC R703.8.4, R703.8.4.1, R703.8.4.1.1, Table R703.8.4(1)"
_TIE_AREA_FT2 = veneer_ties.TIE_AREA_SF


def _wall_pressure_psf(ctx: CheckContext) -> float | None:
    """ASD Zone 5 wall C&C suction at the mean roof height over one tie's area, or None."""
    basis = wind.wind_basis(ctx.plan.project.site)
    height = wind.mean_roof_height_ft(ctx.model)
    if basis is None or height is None:
        return None
    q_h = wind.velocity_pressure_psf(basis, height)
    return wind.cladding_pressure_asd_psf(q_h, _TIE_AREA_FT2, "5")[1]


def _spacing(pressure: float | None) -> str:
    area = veneer_ties.tie_area_sf(pressure)
    why = ("no design wind is authored, so the high-wind area" if pressure is None
           else f"ASD wall pressure {pressure:.1f} psf")
    return (f"one tie per {area:g} sf ({why}), at most {veneer_ties.TIE_SPACING_H_IN:g}\" "
            f"o.c. horizontally and {veneer_ties.TIE_SPACING_V_IN:g}\" vertically")


def _detailed_to(tie: VeneerTieStandard | None, reach_in: float) -> str:
    if tie is None:
        return "No VeneerTieStandard names the tie and the edition's row it is detailed to"
    row = veneer_ties.covering_row(tie.detail_irc_year, reach_in)
    if row is None:
        return f"No row of the {tie.detail_irc_year} IRC it is detailed to covers it either"
    return (f"Detailed to the {tie.detail_irc_year} IRC row ({row.tie}, "
            f"{row.max_to_backing_in:g}\" max): the permit application waits for a "
            f"{tie.detail_irc_year}-based code to be adopted, else an R104.11 request. "
            f"{tie.detail}")


def _grade(ctx: CheckContext, wythe: Any, pressure: float | None) -> Finding:
    tags = (wythe.tag,)
    reach = veneer_ties.measure(ctx.model, wythe)
    if reach is None and (host := veneer_ties.wall_it_stands_in(ctx.model, wythe)):
        return failed(_ID, f"{wythe.tag}'s brick stands in {host}'s studs, not outside them: the "
                           "wythe faces the wrong way", (wythe.tag, host), code=_CODE,
                      fix=veneer_ties.TURN_IT_ROUND)
    if reach is None:
        return unknown(_ID, f"{wythe.tag} has no backing wall behind its cavity to measure "
                            f"the tie reach to", tags, code=_CODE)
    tags = (wythe.tag, reach.backing)
    head = (f"{wythe.tag}: back of wythe to {reach.backing}'s structure "
            f"{reach.to_structure_in:.3f}\", airspace {reach.airspace_in:.3f}\" "
            f"(backing {', '.join(reach.backings)})")
    if reach.unbacked_in > 0.5:
        return unknown(_ID, f"{head}; {reach.unbacked_in:.1f}\" of it has no backing",
                       tags, code=_CODE)
    if reach.airspace_in < veneer_ties.MIN_AIRSPACE_IN - 1.0 / 16.0:
        return failed(_ID, f"{head}: under R703.8.4's {veneer_ties.MIN_AIRSPACE_IN:g}\" "
                           f"nominal airspace", tags, code=_CODE,
                      fix="move the wythe off the backing, or thin the backing's foam")
    edition, year = ctx.profile.irc_base, ctx.profile.irc_year
    rows = veneer_ties.table_rows(year)
    if rows is None:
        return unknown(_ID, f"{head}; Table R703.8.4(1) is not transcribed for "
                            f"{edition!r}", tags, code=_CODE)
    row = veneer_ties.covering_row(year, reach.to_structure_in)
    if row is None:
        widest = rows[-1]
        tie = veneer_ties.tie_standard(ctx.model)
        return engineered(
            ctx, _ID, f"veneer_anchor/{wythe.tag}",
            f"{head}: past every row of Table R703.8.4(1) as adopted ({edition}; widest "
            f"{widest.tie}, {widest.max_to_backing_in:g}\"), so the ties are beyond the "
            f"prescriptive path. {_detailed_to(tie, reach.to_structure_in)}",
            tags, code=_CODE)
    return passed(_ID, f"{head}: {row.tie}, at most {row.max_to_backing_in:g}\" to the "
                       f"backing ({edition} Table R703.8.4(1)); {_spacing(pressure)}",
                  tags, code=_CODE)


def _layout(ctx: CheckContext, wythe: Any, pressure: float | None) -> Finding | None:
    reach = veneer_ties.measure(ctx.model, wythe)
    if reach is None:
        return None
    lay = veneer_tie_layout.layout(ctx.model, wythe, reach, veneer_ties.tie_area_sf(pressure))
    tags = (wythe.tag, *reach.backings)
    if lay is None:
        return unknown(_ID, f"{wythe.tag}: no stud stands behind the wythe to take a tie",
                       tags, code=_CODE)
    strips = "; ".join(
        f"{s.length_in:.1f}\" in front of {s.wall} (concrete) is tied from the stud "
        f"{s.to_first_tie_in:.2f}\" in, none into the pour" for s in lay.strips)
    head = (f"{wythe.tag}: ties on {len(lay.stations_in)} stud stations over {lay.length_in:.1f}\""
            f", widest tributary {lay.widest_in:.2f}\" against the {lay.allowed_in:.2f}\" "
            f"one tie per {veneer_ties.tie_area_sf(pressure):g} sf on 24\" rows carries"
            + (f"; {strips}" if strips else ""))
    bad = [o for o in lay.openings if o.applies and not o.met]
    reach_in = veneer_tie_layout.OPENING_TIE_REACH_IN
    if lay.widest_in > lay.allowed_in + 1e-6 or bad or not lay.rows_met:
        why = []
        for o in bad:
            miss = [name for name, band in (("head", o.head), ("sill", o.sill))
                    if band is not None and not band.met]
            why.append(f"{o.tag} has no stud tie within {reach_in:g}\" of "
                       + (" and ".join(f"its {m}" for m in miss) if miss else "a jamb"))
        if lay.widest_in > lay.allowed_in + 1e-6:
            why.append(f"the station at {lay.widest_at_in:.1f}\" carries too wide a strip")
        if not lay.rows_met:
            why.append("a tie row is over 24\" from the next")
        return failed(_ID, f"{head}: {'; '.join(why)}", tags, code=_CODE,
                      fix="add a stud, or move the opening onto a stud bay, so every tie "
                          "is on a stud")
    parts = []
    for o in (o for o in lay.openings if o.applies):
        bands = [f"{name} {b.stations} stations, widest {b.max_gap_in:.1f}\" o.c., row "
                 f"{b.row_in:.2f}\" over the base"
                 for name, b in (("head", o.head), ("sill", o.sill)) if b is not None]
        parts.append(f"{o.tag}: jambs {min(g for g in o.near_in if g is not None):.2f}\"; "
                     + "; ".join(bands))
    rows = ", ".join(f"{r:g}" for r in lay.rows_in)
    return passed(_ID, f"{head}; openings over 16\" (R703.8.4.1.1) are tied around the whole "
                       f"perimeter, within {reach_in:g}\" and at most 36\" o.c. ({'; '.join(parts)}"
                       f"); bed-joint rows at {rows}\" over the base, none over 24\" apart",
                  tags, code=_CODE)


def _still_support(ctx: CheckContext, wythe: Any) -> tuple[str, ...]:
    """The body under both the wythe and its backing; empty where the model does not show one,
    or where a thermal break lets it move."""
    reach = veneer_ties.measure(ctx.model, wythe)
    support = veneer_ties.shared_support(ctx.model, wythe, reach.backings) if reach else ()
    moving = {tag for key, record in ctx.engineering.items()
              if key.startswith("thermal_break_transfer/") for tag in record.element_tags}
    return () if moving & set(support) else support


def _force(ctx: CheckContext, wythe: Any, pressure: float | None, lay: Any) -> Finding | None:
    """Each tie's drag + wind against Table 6, with the bond break the owner chose (G8)."""
    from typehaus.engineering.thermal_break_joint import NAME
    from typehaus.resolve.assembly_weight import dead_load_plf

    if lay is None or pressure is None:
        return None
    tags = (wythe.tag,)
    tie = veneer_ties.tie_standard(ctx.model)
    if tie is None:
        return unknown(_ID, f"{wythe.tag}: no VeneerTieStandard names its tie, so what each one "
                            f"carries is not graded", tags, code=_CODE,
                       fix="author a VeneerTieStandard (library VENEER_TIE_HB_213_2X)")
    k, allow, design = veneer_ties.TIE_TABLE_6[tie.kind]
    factor = (veneer_ties.TIE_FORCE_FACTOR_SOFT if k <= 2500.0
              else veneer_ties.TIE_FORCE_FACTOR_STIFF)
    closure = max((ls.demand for key in ctx.engineering
                   if key.startswith("thermal_break_transfer/")
                   for ls in ctx.engineering[key].limit_states if ls.name == NAME),
                  default=None)
    thermal = max((q.value for key in ctx.engineering
                   if key.startswith("thermal_break_transfer/")
                   for q in ctx.engineering[key].inputs if q.name == "joint_thermal"),
                  default=None)
    from typehaus.engineering.thermal_break_board import temps

    tbasis = temps(ctx)
    opening = (thermal * (tbasis.set_f - tbasis.min_f) / tbasis.closing
               if thermal is not None and tbasis is not None and tbasis.closing > 0 else None)
    runs, bare = veneer_ties.base_flashing(ctx.model, wythe)
    if closure is not None and (not runs or bare > 1.0):
        return failed(
            _ID, f"{wythe.tag}: no bond break and base flashing under {bare:.1f}\" of its first "
                 f"course (R703.8.5), so the brick follows its support and every tie takes "
                 f"{k:,.0f} lb/in x the closure {closure:.4f}\" = {k * closure:,.0f} lb against "
                 f"{allow:g} lb allowable", tags, code=_CODE,
            fix="author the flashing run on the beam top under the first course")
    at = veneer_ties.tie_area_sf(pressure)
    wind = factor * pressure * at
    support = _still_support(ctx, wythe)
    if support:
        text = (f"{wythe.tag}: {tie.kind.replace('_', ' ')} tie, {tie.reading}; it and its backing "
                f"stand on the same {', '.join(support)}, so no support slides under it and no "
                f"drag is owed (BIA TN 28; TN 3C Table 7 takes out-of-plane load only); wind "
                f"{factor:g} p At = {factor:g} x {pressure:.2f} psf x {at:g} sf = {wind:.1f} lb "
                f"(k {k:,.0f} lb/in) against {allow:g} lb allowable, {design:g} lb design "
                f"(TMS 402-22 Table 6 via BIA TN 3C), d/c {wind / allow:.2f}")
        if wind <= allow + 1e-6:
            return passed(_ID, text, tags, code=_CODE)
        return failed(_ID, text, tags, code=_CODE,
                      fix="tighter tie spacing, or a tie with a higher Table 6 row")
    plf = dead_load_plf(ctx, wythe, wythe.z1_m - wythe.z0_m)
    if plf is None:
        return unknown(_ID, f"{wythe.tag}: a density is not stated, so its weight is not known",
                       tags, code=_CODE)
    height_ft = (wythe.z1_m - wythe.z0_m) / 0.3048
    area_sf = lay.length_in * lay.height_in / 144.0 - sum(
        o.width_in * o.height_in / 144.0 for o in lay.openings)
    weight = plf / height_ft * area_sf
    ties = len(lay.stations_in) * len(lay.rows_in)
    per_mu = weight / ties
    sourced = tie.friction_on_flashing
    mu = sourced if sourced is not None else veneer_ties.FRICTION_UPPER_BOUND
    basis = ("sourced" if sourced is not None else "a stated UPPER BOUND, unverified (no maker "
             "publishes it; McGinley and Borchelt, TMS J. 9(2), tested it and was not opened)")
    drag = mu * per_mu
    span = '' if tbasis is None else f'{tbasis.set_f:g} F set to {tbasis.min_f:g} F'
    total = wind + drag
    text = (f"{wythe.tag}: {tie.kind.replace('_', ' ')} tie, {tie.reading}; bond break "
            f"and flashing "
            f"{', '.join(runs)} under the first course; wythe {weight:,.0f} lb on {ties} ties "
            f"({len(lay.stations_in)} stations x {len(lay.rows_in)} rows) = {per_mu:.1f} lb of "
            f"drag per tie per unit friction; wind {factor:g} p At = {factor:g} x {pressure:.2f} "
            f"psf x {at:g} sf = {wind:.1f} lb (TN 3C Table 7, k {k:,.0f} lb/in); friction "
            f"{mu:g} is {basis}, in either direction: summer closing "
            f"{'' if closure is None else f'{closure:.4f}'}\", winter opening about "
            f"{'' if opening is None else f'{opening:.3f}'}\" (the thermal-break record's own "
            f"basis, {span}): drag {drag:.1f} + wind {wind:.1f} = "
            f"{total:.1f} lb against {allow:g} lb allowable, {design:g} lb design (TMS 402-22 "
            f"Table 6 via BIA TN 3C), d/c {total / allow:.2f}")
    if total <= allow + 1e-6:
        return passed(_ID, text, tags, code=_CODE)
    return failed(_ID, text, tags, code=_CODE,
                  fix="tighter tie spacing, or a tie with a higher Table 6 row")


@check(Tier.CODE, _ID)
def veneer_cavity_width(ctx: CheckContext) -> list[Finding]:
    wythes = veneer_ties.anchored_wythes(ctx.model)
    out = ungraded_masonry_cladding(ctx, _ID, _CODE)
    if not wythes:
        return out or [not_applicable(_ID, f"no masonry wythe stands on an air gap, of "
                                    f"{len(ctx.model.walls)} walls examined", code=_CODE)]
    pressure = _wall_pressure_psf(ctx)
    for wythe in wythes:
        out.append(_grade(ctx, wythe, pressure))
        reach = veneer_ties.measure(ctx.model, wythe)
        lay = (veneer_tie_layout.layout(ctx.model, wythe, reach,
                                        veneer_ties.tie_area_sf(pressure))
               if reach is not None else None)
        out += [f for f in (_layout(ctx, wythe, pressure), _force(ctx, wythe, pressure, lay))
                if f]
    return out
