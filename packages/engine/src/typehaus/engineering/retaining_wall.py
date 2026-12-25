"""Cantilever retaining wall — sliding, overturning, bearing and eccentricity.

`retaining_wall/<FoundationWall tag>`. The item `structural.foundation_unbalanced_fill` and
`structural.frost_depth` both delegate to, which is the argument for the whole register: one
engineer's design over the sunken-garden walls answers two checks across three walls and the
footings under them, with one stamp and one fingerprint.

**Oracle.** `houses/catlin/notes/sunken_garden_retaining_screening.md` §4 is an independently
hand-worked screening of exactly these three walls, written in a separate pass from this
module, and `tests/test_retaining_wall_calc.py` reproduces all twelve of its numbers — three
load cases × four limit states. A calculation that only agrees with itself is not verified.

**This is a screening, not a design, and the record says so.** Every geotechnical input is a
presumptive code-table value (`soil.py`); no drainage or hydrostatic case is run, no seismic
increment is applied, no reinforcement is sized, and no global-stability or settlement
question is opened. What it does do is answer the question IRC R404.4 actually asks — does
the base reach a safety factor of 1.5 against sliding and overturning — and answer it in
numbers a reviewer can disagree with term by term.

The free body itself — geometry, one load case, the limit states — is
`engineering/retaining_basis.py`, which `engineering/retaining_system.py` shares. This
module is the per-wall RECORD: which walls are in scope, and what a reader of one wall's
row is told. `_Geometry` and `analyse` are re-exported here under their old names.
"""

from __future__ import annotations

from typehaus.engineering import retaining_sheet
from typehaus.engineering import retaining_working as W
from typehaus.engineering.item import (
    EngineeringRecord,
    LimitState,
    Oracle,
    Quantity,
    Status,
    declare_sheet,
    item_id,
)
from typehaus.engineering.registry import (
    EngineeringContext,
    calc,
    keys,
    oracled_by,
)
from typehaus.engineering.retaining_basis import (
    BASIS,
    REQUIRED_FS,
    Surcharge,
    _base_interface,
    _Case,
    _Geometry,
    _geometry,
    analyse,
)
from typehaus.engineering.retaining_native import native_bearing
from typehaus.engineering.retaining_states import _limit_states, material_inputs
from typehaus.engineering.retaining_system import KIND as SYSTEM_KIND
from typehaus.engineering.retaining_system import _loops, system_factors
from typehaus.engineering.retaining_system_cases import soil_inputs as court_soil_inputs
from typehaus.engineering.retaining_system_cases import soil_stated_basis
from typehaus.engineering.soil import (
    CONCRETE_UNIT_WEIGHT_PCF,
    SOIL_UNIT_WEIGHT_BAND_PCF,
    presumptive,
    soil_is_presumed,
    soil_provenance_note,
)
from typehaus.engineering.tier_surcharge import TierLoad, court_surcharges

#: Re-exported at their old names on purpose. ``tests/test_retaining_wall_calc.py`` imports
#: ``_Geometry`` and ``analyse`` from here and its ORACLE is the frozen hand pass; the split
#: that moved them to ``retaining_basis`` must not be visible to it.
__all__ = ["KIND", "BASIS", "BASIS_VERSION", "REQUIRED_FS", "_Case", "_Geometry", "analyse",
           "compute", "enumerate_walls"]

KIND = "retaining_wall"
declare_sheet(KIND, **retaining_sheet.WALL_SHEET)

#: Bumped whenever the arithmetic below changes. It rides in the fingerprint, so a seal goes
#: stale when the *calculation* changes and not only when the model does.
#:
#: 1 -> 2: the stem/footing elevation convention, per the module docstring. The
#: stem was a footing depth short and ``H`` a footing depth short with it.
#: 2 -> 3: a ``lateral_support="base"`` branch graded at at-rest against the
#: court's own free body, and a ``stem flexure`` limit state on every branch.
#: 3 -> 4: the MATERIAL inputs (f'c, fy, the stem/toe/heel bars and spacings, both
#: covers) joined the fingerprint. The arithmetic did not move; what the fingerprint
#: COVERS did, which is the same class of change — a seal pinned under version 3 was
#: pinned against a hash that four capacities could move underneath.
#: 4 -> 5: the raised-garden apron's bearing enters as a lateral strip surcharge
#: (``tier_surcharge``) — thrust, overturning, bearing and stem flexure all moved.
#: 5 -> 6: IBC Table 1610.1 re-read row by row (``soil.py``) — GM active 45 -> 40. The
#: at-rest case catlin grades did not move; the fingerprinted active EFP did.
#: 6 -> 7 (2026-11-23): a restrained wall fingerprints the EFP and soil basis it is graded
#: on (at-rest; the court's specified/confirmed friction), not the free branch's.
#: 7 -> 8 (2026-11-23, review A1-09): a ``bearing on the native under the stone`` state, the
#: footing's pressure spread through the bed at 2:1 on the class-4 native; three new inputs.
#: 8 -> 9 (2026-12-25): a ``heel one-way shear`` state; a column's shear and strength-level
#: moment on the stem; cohesion on clay and silt; passive where the model shows toe soil.
BASIS_VERSION = "9"


def _grip(base) -> str:  # type: ignore[no-untyped-def]
    if base.cohesion_psf:
        return (f"cohesion {base.cohesion_psf:.0f} psf on the area in contact, not over half "
                f"the dead load (IBC §1806.3.2)")
    return f"friction {base.friction_coefficient:.2f}"


def _drainage_note(ctx: EngineeringContext, wall) -> str:  # type: ignore[no-untyped-def]
    """The no-hydrostatic-case caveat, and WHAT it is resting on.

    ** THIS USED TO REST ON NOTHING, AND SAID SO WITHOUT NOTICING. ** The note read "every
    number presumes the drainage behind the wall works perfectly" — a presumption with no
    referent, on a wall whose assembly carried two layers, a wash and the pour. The
    presumption is the same one; what changed on 2026-09-14 is that it can now be checked
    against the model instead of asserted into it.

    A wall whose assembly declares a ``LayerFunction.DRAINAGE`` layer gets the layer NAMED,
    so a reviewer can go and look at the thing the calculation is leaning on. A wall with
    none gets told, in the record, that the assumption has no modelled basis — which is a
    materially different sentence from the one that used to be printed on both.

    Either way the arithmetic is identical: no hydrostatic case is run. The saturated thrust
    is roughly double and it is the wet case's business, not this row's.
    """
    from typehaus.model.enums import LayerFunction

    assembly = ctx.plan.library.resolve_assembly(wall.assembly)
    drained = [layer.name for layer in (assembly.layers if assembly is not None else ())
               if layer.function is LayerFunction.DRAINAGE]
    if drained:
        return ("No hydrostatic case — every number presumes the drained face behind this "
                f"wall works: {', '.join(drained)} on assembly {wall.assembly}, discharging "
                f"to the footing collector. A saturated backfill roughly doubles the thrust.")
    return ("No hydrostatic case — every number presumes the drainage behind the wall works "
            f"perfectly, AND ASSEMBLY {wall.assembly} DECLARES NO DRAINED LAYER, so that "
            "presumption rests on nothing this model carries. A saturated backfill roughly "
            "doubles the thrust.")


def _retaining_walls(ctx: EngineeringContext) -> list:
    """Free retaining walls — the ones IRC R404.4 sends to an engineered design.

    Scoped to ``lateral_support in ("unsupported", "base")``: a wall braced top and bottom is
    a basement wall and the prescriptive table answers it. **``"base"`` has to be in this set
    or a restrained wall LEAVES the suite** — the register would go quiet on exactly the
    walls the restraint was authored to explain, and a wall that stops being computed reads
    the same as a wall that has no problem.

    This deliberately does *not* re-implement `foundation_unbalanced_fill`'s other handoff
    branches (an off-table thickness, a DR cell); those walls still reach the register
    through the check that delegates them, and get a NO_CALC record until someone widens
    this module's scope.

    ** A KNOWN GAP, NOTED 2026-09-11 AND DELIBERATELY NOT TAKEN ON HERE. ** catlin's
    raised-garden apron walls author no ``lateral_support`` at all, so they fall outside
    this predicate and get **no engineering record of any kind** — while
    ``notes/sunken_garden_retaining_screening.md`` calls the apron and the court walls one
    coupled tiered system whose surcharge is modelled nowhere. That is a real piece of
    work and a different one: it needs a tiered free body, not a scope widening, and
    widening the predicate without one would mint isolated-cantilever records for walls
    whose whole problem is that they are not isolated.
    """
    from typehaus.model.structure import FoundationWall

    return [w for w in ctx.plan.all_elements()
            if isinstance(w, FoundationWall)
            and getattr(w, "lateral_support", None) in ("unsupported", "base")]


#: The independent hand pass this module is checked against — see ``Oracle``.
#: §4 of the screening note is the hand pass this module was written against, term by term;
#: the court note is what says when a wall is in a loop instead.
oracled_by(
    KIND,
    Oracle(note="sunken_garden_retaining_screening.md", section="§4",
           test="tests/test_retaining_wall_calc.py"),
    Oracle(note="sunken_garden_court_free_body.md", test="tests/test_retaining_court.py"),
)


@keys(KIND)
def enumerate_walls(ctx: EngineeringContext) -> list[str]:
    return [wall.tag for wall in _retaining_walls(ctx)]


@calc(KIND)
def compute(ctx: EngineeringContext) -> list[EngineeringRecord]:
    """Every wall in scope, with the court's free body resolved **once** and threaded in.

    ``EngineeringResults._run`` calls this once per kind, which is the only reason the loop
    can be solved here rather than per wall: three walls each re-tracing the same wall graph
    and re-analysing the same three members would be the same answer computed nine times.
    """
    systems: dict[str, tuple[float, float, float, str]] = {}
    for ref, members in _loops(ctx).items():
        factors = system_factors(ctx, ref, members)
        if factors is None:
            continue
        demand, capacity = factors[f"{SOIL_UNIT_WEIGHT_BAND_PCF[0]:.0f}"]
        for member in members:
            systems[member.tag] = (capacity / demand if demand else float("inf"),
                                   demand, capacity, item_id(SYSTEM_KIND, ref))
    columns = _column_surcharges(ctx)
    # The apron's surcharge is NET of the soil it displaces, so it differs across the band.
    tiers = {pcf: court_surcharges(ctx, pcf) for pcf in SOIL_UNIT_WEIGHT_BAND_PCF}
    return [_one(ctx, wall, systems.get(wall.tag), columns.get(wall.tag),
                 {pcf: (loads.get(wall.tag), gaps.get(wall.tag, []))
                  for pcf, (loads, gaps) in tiers.items()})
            for wall in _retaining_walls(ctx)]


def _with_tier(column: Surcharge | None, tier: TierLoad | None) -> Surcharge | None:
    """The column's surcharge with the apron's lateral terms laid on it, or either alone."""
    if tier is None:
        return column
    if column is None:
        return tier.surcharge
    lateral = tier.surcharge
    return Surcharge(axial_plf=column.axial_plf, moment_plf=column.moment_plf,
                     arm_ft=column.arm_ft, source=f"{column.source}, {lateral.source}",
                     lateral_plf=lateral.lateral_plf, lateral_arm_ft=lateral.lateral_arm_ft,
                     stem_moment_plf=lateral.stem_moment_plf)


def _column_surcharges(ctx: EngineeringContext) -> dict[str, Surcharge]:
    """``wall tag -> Surcharge``: the cast columns standing on each wall's top.

    ** THE REVIEWER'S FINDING 6, AND THE MECHANISM IS THE ONE ``_restate`` ALREADY USES. **
    ``retaining_basis.analyse`` took dead load only — stem, footing, soil on the heel — and
    there was no surcharge term anywhere in this package. A fixed-base column standing on a
    wall top delivers a service axial load AND its own base moment, both computed by
    ``deck_post`` on the column, and neither reached the concrete underneath it.
    ``EngineeringContext`` deliberately cannot read another calc's record, so this imports
    the other module's *function* and re-derives, the same way ``_loops`` and
    ``system_factors`` are imported from ``retaining_system`` above. The values are published
    as fingerprinted ``Quantity`` inputs and cited as ``via deck_post/<tag>``, so moving a
    column stales this wall's seal.

    ** ON CATLIN THIS RESOLVES TO NOTHING TODAY, AND THAT IS A REAL GAP RATHER THAN A
    QUIET PASS. ** The four balcony corner columns stand on ``W-SG-W1`` and ``W-SG-E1``,
    which declare ``lateral_support="top_and_bottom"`` and are therefore basement walls
    graded prescriptively on IRC Table R404.1.2(8) — out of :func:`_retaining_walls`'
    scope, and that table has no surcharge column at all. Their strip footings collect no
    engineered bearing record either, because ``spread_footing`` scopes off
    ``shared_wall_footing`` on the argument that a wall footing "already has an authority
    — ``structural.foundation_unbalanced_fill`` against ``retaining_wall/<tag>``", and for
    these two walls that record does not exist. The wall-top JOINT is graded by
    ``column_support/<wall>`` (``engineering/column_support.py``); the wall's own
    surcharge and footing bearing are not. This function is what makes the
    machinery correct the day one of those walls comes into scope.
    """
    from typehaus.engineering.pier_basis import cast_piers
    from typehaus.model.structure import FoundationWall

    walls = {w.tag: w for w in _retaining_walls(ctx)}
    runs = {tag: _wall_run_ft(ctx, wall) for tag, wall in walls.items()}
    out: dict[str, Surcharge] = {}
    for pier in cast_piers(ctx):
        post = ctx.plan.by_tag(pier.tag)
        wall = ctx.plan.by_tag(getattr(post, "supported_by", None) or "")
        if not isinstance(wall, FoundationWall) or wall.tag not in walls:
            continue
        run_ft = runs.get(wall.tag) or 0.0
        if run_ft <= 0.0:
            continue
        geometry, _ = _geometry(ctx, wall)
        if geometry is None:
            continue
        governing = max(pier.wind_base_moment_lb_ft, pier.guard_base_moment_lb_ft)
        previous = out.get(wall.tag)
        # A column sits on the stem, so its axis is the stem's own axis: toe + half the
        # stem. Two columns on one wall are summed — they are both standing on it.
        arm_ft = geometry.toe_ft + geometry.stem_thickness_ft / 2.0
        out[wall.tag] = Surcharge(
            axial_plf=(previous.axial_plf if previous else 0.0) + pier.service_lb / run_ft,
            moment_plf=(previous.moment_plf if previous else 0.0) + governing / run_ft,
            arm_ft=arm_ft,
            source=(f"{previous.source}, " if previous else "")
                   + item_id("deck_post", pier.tag))
    return out


def _wall_run_ft(ctx: EngineeringContext, wall) -> float | None:  # type: ignore[no-untyped-def]
    """The wall's plan length, for smearing a point load over it. ``None`` when unknown."""
    import math

    from typehaus.engineering.pier_basis import _node_positions

    nodes = _node_positions(ctx)
    start, end = nodes.get(wall.start_node), nodes.get(wall.end_node)
    if start is None or end is None:
        return None
    return math.dist(start, end) / 0.3048



def _restate(states: tuple, system: tuple[float, float, float, str] | None) -> tuple:
    """Swap ``sliding`` for ``base restraint`` where the wall stands in a verified loop.

    **Per-wall sliding is not a meaningful number once the free body is wrong.** Grading
    ``W-SG-E2`` as an isolated cantilever asks whether its own footing's friction resists its
    own thrust, and the answer is no and always will be — while the wall it faces across the
    court pushes back with an equal and opposite thrust through the concrete between them.
    Reporting 0.66 there would be reporting the arithmetic of a wall nobody built.

    The other three rows are NOT swapped. Overturning, bearing and eccentricity stay on the
    isolated free body, which is conservative twice over: the restraint's own restoring
    moment is neglected, and so is the horizontal spanning that carries much of the thrust to
    the corners. A conservative row that passes needs no apology.
    """
    if system is None:
        return states
    fs, _demand, _capacity, item = system
    return tuple(
        LimitState("base restraint", REQUIRED_FS, fs, "", f"IRC R404.4 via {item}",
                   is_safety_factor=True, combination=W.SERVICE[0],
                   combination_factors=W.SERVICE[1], working=W.base_restraint(system))
        if state.name == "sliding" else state
        for state in states)


def _one(ctx: EngineeringContext, wall,  # type: ignore[no-untyped-def]
         system: tuple[float, float, float, str] | None = None,
         surcharge: Surcharge | None = None,
         tiers: dict[float, tuple[TierLoad | None, list[str]]] | None = None,
         ) -> EngineeringRecord:
    tag = wall.tag
    missing: list[str] = []
    tiers = tiers or {}
    for _load, gaps in tiers.values():
        missing.extend(gap for gap in gaps if gap not in missing)
    # **The restrained branch is graded at AT-REST and the free one at active, and the
    # difference is not a preference.** A free cantilever is normally designed active and
    # may be; a wall whose base is held by a permanent strut is not free to move enough to
    # mobilise the active wedge, and citing the strut in the resistance term concedes it.
    # ``retaining_system``'s module docstring works the deflection argument.
    restrained = getattr(wall, "lateral_support", None) == "base"
    if restrained and system is None:
        missing.append(f"a verified base restraint for {tag} — it declares "
                       f"lateral_support=\"base\" and names "
                       f"{getattr(wall, 'base_restraint_ref', None) or 'nothing'}, and the "
                       f"court that restraint belongs to does not check out "
                       f"(see the retaining_system record)")

    soil = presumptive(getattr(ctx, "soil_class", None),
                       basis=getattr(ctx, "soil_basis", None))
    if soil is None:
        missing.append("a declared soil class (Site/profile soil_class)")

    geometry, geometry_missing = _geometry(ctx, wall)
    missing.extend(geometry_missing)

    if soil is None or geometry is None or missing:
        return EngineeringRecord(
            item_id=item_id(KIND, tag), kind=KIND, key=tag,
            basis_version=BASIS_VERSION, basis=BASIS, status=Status.INCOMPLETE,
            summary=f"{tag}: the R404.4 screening could not run",
            missing=tuple(missing), element_tags=(tag,),
        )

    # Both ends of the soil-unit-weight band. It is the one input with no code table behind
    # it (soil.py), so the calculation refuses to pick a number: where the two ends agree
    # the verdict is robust across the whole plausible range and is reported; where they
    # straddle the requirement, the answer genuinely turns on the missing datum and the
    # record says so instead of choosing.
    base = _base_interface(ctx, wall) or soil
    low, high = SOIL_UNIT_WEIGHT_BAND_PCF
    tier_low = tiers.get(low, (None, []))[0]
    lower = analyse(geometry, soil, at_rest=restrained, soil_pcf=low, base=base,
                    surcharge=_with_tier(surcharge, tier_low))
    upper = analyse(geometry, soil, at_rest=restrained, soil_pcf=high, base=base,
                    surcharge=_with_tier(surcharge, tiers.get(high, (None, []))[0]))
    states_low = _restate(_limit_states(lower, geometry, soil, base), system)
    states_high = _restate(_limit_states(upper, geometry, soil, base), system)
    # Bearing on the native under the stone bed (A1-09): the worse end of the band governs.
    native, native_inputs = (native_bearing(ctx, wall, geometry, (lower, upper), soil)
                             if base is not soil else (None, ()))
    if native is not None:
        states_low, states_high = (*states_low, native), (*states_high, native)
    over_low = any(not state.ok for state in states_low)
    over_high = any(not state.ok for state in states_high)

    inputs = (
        Quantity("retained_height", geometry.retained_height_ft, "ft", 0.01),
        Quantity("stem_thickness", geometry.stem_thickness_ft, "ft", 0.01),
        Quantity("stem_height", geometry.stem_height_ft, "ft", 0.01),
        Quantity("footing_width", geometry.footing_width_ft, "ft", 0.01),
        Quantity("footing_depth", geometry.footing_depth_ft, "ft", 0.01),
        Quantity("toe", geometry.toe_ft, "ft", 0.01),
        Quantity("heel", geometry.heel_ft, "ft", 0.01),
        Quantity("toe_embedment", geometry.toe_embedment_ft, "ft", 0.01),
        *((Quantity("toe_lateral_bearing", soil.lateral_bearing_psf_per_ft, "psf/ft", 1.0),)
          if geometry.toe_embedment_ft else ()),
        # The EFP the rows grade at: at-rest for a base-restrained wall, active otherwise.
        Quantity("at_rest_efp" if restrained else "active_efp",
                 soil.at_rest_efp_psf_per_ft if restrained else soil.active_efp_psf_per_ft,
                 "psf/ft", 1.0),
        Quantity("soil_presumed", 1.0 if soil_is_presumed(soil) else 0.0, "-", 0.5),
        # A restrained wall's sliding is the court's, on the court's soil basis (incl. the
        # specified/confirmed soil); a free one slides on its own base.
        *(court_soil_inputs(ctx, soil) if restrained else
          (Quantity("friction_coefficient", base.friction_coefficient, "", 0.01),
           # Clay and silt only, so a wall on sand or gravel keeps its fingerprint.
           *((Quantity("cohesion", base.cohesion_psf, "psf", 1.0),)
             if base.cohesion_psf else ()))),
        Quantity("allowable_bearing", base.allowable_bearing_psf, "psf", 1.0),
        Quantity("concrete_unit_weight", CONCRETE_UNIT_WEIGHT_PCF, "pcf", 1.0),
        # ** WHAT MAKES CHANGING THE CONCRETE OR THE STEEL STALE THIS WALL'S SEAL. ** f'c,
        # the bars and the covers drive four capacities through `retaining_states` and none
        # of them was in this tuple until 2026-09-18 — so editing W-SG-E2's mix from 5,000
        # psi to 4,000 moved the capacities, left the status OK and left the hash unchanged.
        # Sliding governs there, so the ratio tripwire could not catch it either. See
        # `retaining_states.material_inputs`.
        *(Quantity(name, value, unit, tol)
          for name, value, unit, tol in material_inputs(geometry)),
        *native_inputs,
    ) + ((
        # What makes moving the cross-member, or moving the wall on the FAR side of the
        # court, stale THIS wall's seal. Without these two the fingerprint would cover only
        # the wall's own geometry, and the number it reports would depend on three walls.
        Quantity("system_demand", system[1], "lb", 1.0),
        Quantity("system_capacity", system[2], "lb", 1.0),
    ) if system is not None else ()) + ((
        # What makes MOVING A COLUMN stale this wall's seal. Same argument as the two
        # above: a number this record depends on that does not live on this element.
        Quantity("column_axial", surcharge.axial_plf, "plf", 1.0),
        Quantity("column_base_moment", surcharge.moment_plf, "lb-ft/ft", 1.0),
    ) if surcharge is not None else ()) + (tier_low.inputs if tier_low is not None else ())
    notes = (
        "SCREENING on presumptive code values, not a design: "
        f"{soil.citation}.",
        soil_provenance_note(soil),
        f"Retained soil: {soil.soil_class}. Base bears on: {base.soil_class} "
        f"({_grip(base)}, allowable "
        f"{base.allowable_bearing_psf:,.0f} psf).",
        _drainage_note(ctx, wall),
        "No seismic increment, no reinforcement design, no global-stability or settlement "
        "check. Passive resistance on the toe is neglected unless an embedment is derived.",
        f"Soil unit weight is a band, not a value ({low:.0f}-{high:.0f} pcf): no code table "
        f"publishes one. Both ends are run; sliding moves by "
        f"{abs(upper.fs_sliding - lower.fs_sliding):.2f} across it.",
    ) + ((
        f"PASSIVE RESISTANCE is credited on {geometry.toe_embedment_ft:.2f}' of soil over the "
        f"toe, at {soil.lateral_bearing_psf_per_ft:.0f} psf/ft (IBC Table 1806.2, added to the "
        f"sliding resistance under §1806.3.1). That soil must be compacted backfill and must "
        f"stay: digging it out later takes the credit away.",
    ) if geometry.toe_embedment_ft and not restrained else ()) + ((
        f"COLUMN SURCHARGE: {surcharge.axial_plf:,.0f} plf of service axial and "
        f"{surcharge.moment_plf:,.0f} lb-ft/ft of base moment stand on this wall's top, "
        f"from {surcharge.source}. The axial helps — it presses the footing down, so it "
        f"enters the weight, the friction and the restoring moment at the stem axis "
        f"{surcharge.arm_ft:.2f}' from the toe. The MOMENT is taken as overturning "
        f"whichever way it points, because wind reverses. Both are SMEARED over the "
        f"wall's run: a point load does not really smear, so the local bearing directly "
        f"under the column is understated and a real design puts a pilaster there.",
    ) if surcharge is not None else ()) + ((
        f"BASE RESTRAINT: this wall does not resist sliding alone. Its base is held in a "
        f"closed loop of cast concrete and the whole court is graded as one free body by "
        f"{system[3]} — which is why this row's number depends on walls other than this one, "
        f"and why editing any of them stales this record.",
        "Graded at AT-REST (60 psf/ft), not active, because the restraint is credited. The "
        "free-cantilever branch of this same module grades at active; the two are not "
        "comparable row for row.",
    ) if system is not None else ()) + (tier_low.notes if tier_low is not None else ())

    stated = soil_stated_basis(ctx, soil) if restrained else None
    bases = (stated,) if stated is not None else ()
    if over_low != over_high:
        return EngineeringRecord(
            item_id=item_id(KIND, tag), kind=KIND, key=tag,
            basis_version=BASIS_VERSION, basis=BASIS, status=Status.INCOMPLETE,
            summary=(f"{tag}: the verdict turns on the soil unit weight — it checks at "
                     f"{high:.0f} pcf and does not at {low:.0f} pcf"),
            inputs=inputs, limit_states=states_low,
            missing=("a measured soil unit weight (no code table publishes one, and this "
                     "wall's answer depends on it)",),
            notes=notes, element_tags=(tag,), bases=bases,
        )

    # Report the conservative end. Both ends agree on the verdict, so this is the honest
    # margin rather than the flattering one.
    governing = max(states_low, key=lambda state: state.ratio)
    return EngineeringRecord(
        item_id=item_id(KIND, tag), kind=KIND, key=tag,
        basis_version=BASIS_VERSION, basis=BASIS,
        status=Status.OVER if over_low else Status.OK,
        summary=(f"{tag}: {geometry.stem_thickness_ft * 12:.0f}\" cantilever retaining "
                 f"{geometry.retained_height_ft:.2f}' on a "
                 f"{geometry.footing_width_ft:.1f}' base "
                 f"({geometry.toe_ft:.1f}' toe / {geometry.heel_ft:.1f}' heel); "
                 f"{governing.name} governs at FS "
                 f"{1.0 / governing.ratio * REQUIRED_FS:.2f}"
                 if governing.is_safety_factor else
                 f"{tag}: {governing.name} governs"),
        inputs=inputs, limit_states=states_low, notes=notes, element_tags=(tag,),
        bases=bases,
    )
