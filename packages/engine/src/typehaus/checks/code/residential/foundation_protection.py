"""R403.1.6 sill anchorage, R405.1 foundation drainage, Minn. R. 1309.0406 waterproofing.

Three rules a plan reviewer reads off the foundation sheet and nothing in this engine
graded, even though the house models all three conditions: the sill-plate anchor schedule
(a takeoff derivation), the drain tile in every footing bedding, and the waterproofing
membrane in the basement wall assembly. They live in one module because they are one
drawing's worth of review — "how is the wood held down, and how does water get away from
the concrete" — and because they share the same applicability question: which foundation
walls actually retain earth against a space people use.

The anchorage rule grades the *derivation rule*, not a count of authored bolts. Nothing in
this model authors an anchor: ``takeoff/anchors.py`` develops MASA mudsill anchors along
every resolved sill-plate construction return at a configured pitch. That configuration is
the thing that can be wrong against R403.1.6, and it is what prints on the schedule.
"""

from __future__ import annotations

from typehaus.checks.code.residential._common import (
    _fail,
    _na,
    _pass,
    _storey_is_below_grade,
    _unknown,
)
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.soil import site_soil_class
from typehaus.findings import Finding
from typehaus.jurisdictions.books import MINNESOTA
from typehaus.model.assembly import Layer
from typehaus.model.enums import ControlLayer, LayerFunction
from typehaus.model.structure import Footing, FootingBedding, FoundationWall
from typehaus.quantities import ft

# R403.1.6: 1/2" bolts at 6 ft o.c. maximum, 7" embedment, within 12" of each end of a plate
# piece, and never fewer than two bolts per piece. "Approved anchors or anchor straps" are an
# explicit alternative to the cast bolt, which is what a MASA is.
_MAX_ANCHOR_PITCH_FT = 6.0
_MIN_ANCHORS_PER_PIECE = 2

# R405.1's exception: no drainage system is required on Group I well-drained soils. Group I
# is the 30 psf/ft equivalent-fluid column of IRC Table R405.1 — the clean gravels and sands
# — so the set is read off the shared copy of that table rather than restated here.
# Restating it is how two rules end up disagreeing about what is under the same house.
def _group_one_soils() -> frozenset:
    from typehaus.checks.structural._r404_table import SOIL_LATERAL_PSF_PER_FT

    return frozenset(name for name, psf in SOIL_LATERAL_PSF_PER_FT.items() if psf == 30)


# 1309.0406 subp. 2 waterproofs "from the top of the footing to the finished grade". A wall
# retaining less than this is a curb, not a below-grade enclosure, and the same 2 ft margin
# the storey-classification helper uses keeps a slab-on-grade stem out of the rule.
_MIN_RETAINED_FILL = ft(2)

# Minn. R. 1309.0406 subp. 2's eight acceptable waterproofing materials, keyed by the
# material tag that stands for each in this catalog. The list is CLOSED — subp. 2 names
# eight products and ends "or in accordance with the manufacturer's installation
# instructions" for the extent, not for the product — so a water-control layer made of
# something else is a FAIL that names what it is, not a pass on presence.
#
# Most of the eight have no material in this catalog because nothing has specified one;
# add the tag here when a house does, rather than loosening the test.
_MN_1309_0406_MATERIALS = {
    "waterproofing": "60 mil self-adhered rubberised asphalt (item 5, 40 mil polymer "
                     "modified asphalt, exceeded)",
    "polyethylene": "6 mil polyethylene (item 4)",
    "waterproofing-spray": "40 mil polymer modified asphalt (item 5)",
}
# How far past a foundation wall's own face to probe for a room on its inboard side.
_WALL_SIDE_PROBE_M = 0.15


def _retaining_walls(ctx: CheckContext) -> list[FoundationWall]:
    """Foundation walls that retain earth *and enclose interior space below grade*.

    Both rules are scoped by their own text to walls that "retain earth and enclose
    habitable or usable spaces located below grade" (R405.1) / "enclose interior spaces and
    floors and crawl spaces below grade" (Minn. R. 1309.0406 subp. 2). Retaining fill is
    therefore only half the test, and the
    half that over-reaches on its own: this house's sunken-garden walls, its yard retaining
    blocks and its garage ICF stem all hold back soil, and not one of them has a below-grade
    room behind it. Screening on fill alone reported four FAILs against walls neither
    section is addressed to.

    So the second half is geometric: some room on a storey classified below grade has to
    stand against the wall's inboard face. ``unbalanced_fill`` is the authored answer for
    the first half where it exists; otherwise the wall's own height below grade stands in,
    exactly as the unbalanced-fill check derives it.
    """
    from shapely.geometry import Point, Polygon

    grade = ctx.plan.project.site.grade
    if grade is None:
        return []
    below_storeys = {s.tag for s in ctx.plan.storeys
                     if _storey_is_below_grade(ctx, s) is True}
    rooms = [(room, Polygon(room.clear_face)) for room in ctx.model.rooms
             if room.storey in below_storeys and len(room.clear_face) >= 3]
    out = []
    for wall in ctx.plan.all_elements():
        if not isinstance(wall, FoundationWall):
            continue
        if wall.unbalanced_fill is not None:
            retained = wall.unbalanced_fill.meters
        elif wall.top_elevation is not None and wall.bottom_elevation is not None:
            retained = max(0.0, min(grade.meters, wall.top_elevation.meters)
                           - wall.bottom_elevation.meters)
        else:
            continue
        if retained < _MIN_RETAINED_FILL.meters:
            continue
        resolved = ctx.model.wall(wall.tag)
        if resolved is None:
            continue
        (sx, sy), (ex, ey) = resolved.axis
        run = ((ex - sx) ** 2 + (ey - sy) ** 2) ** 0.5
        if run <= 1e-9:
            continue
        nx, ny = -(ey - sy) / run, (ex - sx) / run
        reach = resolved.thickness_m / 2.0 + _WALL_SIDE_PROBE_M
        encloses = False
        for t in (0.25, 0.5, 0.75):
            mx, my = sx + (ex - sx) * t, sy + (ey - sy) * t
            for sign in (1.0, -1.0):
                probe = Point(mx + nx * reach * sign, my + ny * reach * sign)
                if any(poly.covers(probe) for _room, poly in rooms):
                    encloses = True
                    break
            if encloses:
                break
        if encloses:
            out.append(wall)
    return out


def _nothing_retains(ctx: CheckContext, cid: str, code: str) -> Finding:
    """The answer where :func:`_retaining_walls` is empty: N/A once walls are drawn and no
    room stands below grade. A room down there with no wall read around it is a gap."""
    if not ctx.model.walls:
        return _unknown(cid, "no wall is drawn", (), code)
    below = {s.tag for s in ctx.plan.storeys if _storey_is_below_grade(ctx, s) is True}
    rooms = tuple(sorted(r.tag for r in ctx.model.rooms if r.storey in below))
    if rooms:
        return _unknown(cid, f"{', '.join(rooms)} stands below grade, and no foundation wall "
                             "beside it states the earth it retains", rooms, code)
    return _na(cid, "no room stands below grade, so no foundation wall encloses one", (), code)


@check(Tier.CODE, "code.R403_1_6_foundation_anchorage")
def foundation_anchorage(ctx: CheckContext) -> list[Finding]:
    """R403.1.6 — the sill plate is held to the concrete at 6 ft o.c. or tighter, by two
    anchors or more in every piece.

    The *rule* can exceed the code maximum; a piece can be too short for its two anchors,
    whatever its length (decision #194: the section's one-anchor exceptions are for walls
    joining offset braced panels, which no house here claims); or the model can resolve no
    sill-plate returns at all — UNKNOWN, because "no anchors were derived" is not "no anchors
    are needed".
    """
    from typehaus.hardware.config import HardwareTakeoffConfig
    from typehaus.joints.sill_spots import one_anchor_pieces
    from typehaus.joints.sills import anchored_sill_returns, pinned_partition_returns
    from typehaus.resolve.sill_bearing import on_masonry

    cid, code = "code.R403_1_6_foundation_anchorage", "R403.1.6"
    rules = HardwareTakeoffConfig().sill_plate_anchors
    category = HardwareTakeoffConfig().sill_plate_takeoff_category
    # A non-bearing, unbraced partition on a slab is outside R403.1.6 (not a sill plate,
    # not a braced panel), so it is pinned and not graded here.
    returns = anchored_sill_returns(ctx.model, category)
    pinned = len(pinned_partition_returns(ctx.model, category))
    out: list[Finding] = []
    if rules.mudsill_anchor_pitch_ft > _MAX_ANCHOR_PITCH_FT + 1e-9:
        out.append(_fail(cid, f"the sill-anchor schedule spaces anchors at "
                              f"{rules.mudsill_anchor_pitch_ft:g} ft o.c.; R403.1.6 allows "
                              f"{_MAX_ANCHOR_PITCH_FT:g} ft maximum", (), code))
    if rules.minimum_anchors_per_run < _MIN_ANCHORS_PER_PIECE:
        out.append(_fail(cid, f"the schedule allows {rules.minimum_anchors_per_run} anchor(s) "
                              "per plate run; R403.1.6 requires two bolts per plate piece",
                         (), code))
    if not returns:
        ruled = any(rule.applies_to == "wall:framed_on_concrete"
                    for rule in ctx.plan.library.construction_rules)
        out.append(_unknown(cid, "no sill plate resolves, so no anchorage is derived for the "
                                 "framed walls bearing on concrete or block"
                            + ("" if ruled else ": the house authors no sill ConstructionRule "
                               "(add typehaus.library.GENERIC_CONSTRUCTION_RULES to "
                               "Library.construction_rules)"), (), code))
        return out
    for ret in one_anchor_pieces(ctx.model, returns):
        out.append(_fail(cid, f"the {ret.length_m / 0.0254:.1f}\" sill plate piece on "
                              f"{' under '.join(ret.element_tags[:2])} is too short for two "
                              "anchors; R403.1.6 requires two in every plate piece, so lay it "
                              "as one board with a plate in line with it",
                         tuple(ret.element_tags), code))
    if not out:
        length_ft = sum(r.length_m for r in returns) * 3.280839895013123
        block = [on_masonry(ctx.model, ret) for ret in returns]
        anchor = ("a bolt grouted into its cell" if all(block) else "an approved cast-in anchor"
                  + (", or on block a bolt grouted into its cell" if any(block) else ""))
        out.append(_pass(cid, f"{len(returns)} sill-plate run(s) totalling {length_ft:.0f} LF "
                              f"are anchored at {rules.mudsill_anchor_pitch_ft:g} ft o.c. "
                              f"(min {rules.minimum_anchors_per_run} per run) with {anchor} "
                              "— inside R403.1.6's 6 ft maximum"
                              + (f"; {pinned} non-bearing slab partition run(s) are pinned, "
                                 "outside its scope" if pinned else ""), code))
    return out


@check(Tier.CODE, "code.R405_1_foundation_drainage")
def foundation_drainage(ctx: CheckContext) -> list[Finding]:
    """R405.1 — drains around every foundation retaining earth against usable space.

    Scoped by soil group, because R405.1's own exception is: Group I well-drained soils need
    no drainage system. The soil class is the site's own where it states one and the
    profile's presumption otherwise (``checks/soil.py``) — the same presumptive value the
    unbalanced-fill table is read at, so the two rules cannot disagree about what is under
    this house.
    """
    cid, code = "code.R405_1_foundation_drainage", "R405.1"
    grade = ctx.plan.project.site.grade
    if grade is None:
        return [_unknown(cid, "the site states no grade datum, so no wall can be classified "
                              "as retaining earth", (), code)]
    walls = _retaining_walls(ctx)
    if not walls:
        return [_nothing_retains(ctx, cid, code)]
    soil = (site_soil_class(ctx.plan, ctx.profile) or "").upper()
    footings = [e for e in ctx.plan.all_elements() if isinstance(e, Footing)]
    beddings = [e for e in ctx.plan.all_elements() if isinstance(e, FootingBedding)]
    tiled_footings = {b.host_ref for b in beddings
                      if b.drain_tile or b.drain_tile_spec is not None}
    tiled_walls = {f.under for f in footings if f.tag in tiled_footings}

    undrained = sorted(w.tag for w in walls if w.tag not in tiled_walls)
    drained = sorted(w.tag for w in walls if w.tag in tiled_walls)
    out: list[Finding] = []
    if drained:
        discharges = sorted({b.drain_tile_spec.discharge for b in beddings
                             if b.drain_tile_spec is not None and b.drain_tile_spec.discharge})
        out.append(_pass(cid, f"{len(drained)} retaining foundation wall(s) drain through "
                              f"footing tile discharging to "
                              f"{', '.join(discharges) or 'an authored outlet'}", code))
    if undrained:
        if soil in _group_one_soils():
            out.append(_pass(cid, f"{len(undrained)} retaining wall(s) run no footing tile, "
                                  f"and R405.1's exception exempts {soil} (Group I "
                                  "well-drained) soils: " + ", ".join(undrained), code))
        else:
            named = soil or "an unstated"
            out.append(_fail(cid, f"{len(undrained)} wall(s) retain earth on {named} soil "
                                  "with no drain tile in the footing bedding under them: "
                                  + ", ".join(undrained),
                             tuple(undrained), code))
    out.extend(_drain_column_geometry(ctx, walls, footings, beddings, cid, code))
    return out


#: R405.1: the stone reaches 12" past the footing's outside edge and 6" over its top.
_R405_BEYOND_M = 12 * 0.0254
_R405_ABOVE_M = 6 * 0.0254
_R405_TOL_M = 1e-3


def _drain_column_geometry(ctx, walls, footings, beddings, cid, code) -> list[Finding]:
    """The stone envelope R405.1 describes, graded where a bed authors a wall column."""
    columns = {c.bed_tag: c for c in ctx.model.wall_columns}
    wall_of = {f.tag: f.under for f in footings}
    retaining = {w.tag for w in walls}
    graded = [(wall_of.get(b.host_ref, b.host_ref), b, columns[b.tag]) for b in beddings
              if b.tag in columns and wall_of.get(b.host_ref, b.host_ref) in retaining]
    out: list[Finding] = []
    for wall, bed, column in sorted(graded, key=lambda item: item[0]):
        short = []
        if column.beyond_footing_m + _R405_TOL_M < _R405_BEYOND_M:
            short.append(f"reaches {column.beyond_footing_m / 0.0254:.1f}\" past the footing "
                         "edge (12\" required)")
        above = column.top_m - column.footing_top_m
        if above + _R405_TOL_M < _R405_ABOVE_M:
            short.append(f"tops out {above / 0.0254:.1f}\" over the footing (6\" required)")
        if column.geotextile_m2 <= 0.0:
            short.append("has no filter membrane")
        if short:
            out.append(_fail(cid, f"{bed.tag}'s drain column at {wall} " + "; ".join(short),
                             (bed.tag, wall), code))
    if graded and not out:
        out.append(_pass(cid, f"{len(graded)} retaining wall(s) stand in a filtered stone "
                              "column reaching 12\" past the footing and 6\" over it", code))
    return out


@check(Tier.CODE, "code.MN_1309_0406_waterproofing", requires=MINNESOTA)
def foundation_waterproofing(ctx: CheckContext) -> list[Finding]:
    """Minn. R. 1309.0406 subp. 2 — WATERPROOFING, footing to finished grade.

    Minnesota does not permit dampproofing at all. Subpart 1 is one sentence — "Section
    R406.1 is deleted in its entirety" — and subpart 2 replaces it with: "Exterior
    foundation walls that retain earth and enclose below grade interior spaces, floors,
    and crawl spaces shall be waterproofed ... from the top of the footing to the finished
    grade or in accordance with the manufacturer's installation instructions." There is no
    high-water-table precondition, so the IRC's "dampproof unless R406.2 applies" ladder
    does not exist here and its bottom rung is not an option a Minnesota house may take.

    Two consequences for how this grades. Presence of a WATER control layer is not enough —
    subp. 2 names eight acceptable materials and this reads the layer's material against
    that list, because "a water-control layer of some kind" is exactly what a 54-perm
    housewrap satisfied for as long as the reference house had one modelled there. And the
    subject clause adds crawl spaces to the IRC's "interior spaces and floors"; the
    enclosure test in ``_retaining_walls`` is unchanged, since a crawl space on a storey
    classified below grade is a room like any other to it.

    Read off the assembly rather than off a wall flag: waterproofing is a *layer* on the
    earth side of the concrete, and the assembly is where this model says what a wall is
    made of. A layer qualifies when it carries the WATER control layer — the same property
    the envelope's water-control continuity checks read, so a wall cannot satisfy one and
    fail the other for a naming reason.

    Subpart 2 asks for the layer "from the top of the footing to finished grade", and until
    ``Layer.extent`` existed only *presence* could be tested: a layer had one vertical
    extent, the wall's, so there was nothing to compare against grade. A layer that now
    states a band has to reach that far, and a band that stops short of grade is graded
    exactly as a missing layer is — it is missing over the height that matters.
    """
    cid, code = "code.MN_1309_0406_waterproofing", "Minn. R. 1309.0406 subp. 2"
    grade = ctx.plan.project.site.grade
    if grade is None:
        return [_unknown(cid, "the site states no grade datum, so no wall can be classified "
                              "as below grade", (), code)]
    walls = _retaining_walls(ctx)
    if not walls:
        return [_nothing_retains(ctx, cid, code)]
    # RESOLVED, not authored: a variant's own ``layers`` is empty and its stack lives on
    # its base (#35), so a raw lookup reads it as no wall at all.
    assemblies = {a.tag: ctx.plan.library.resolve_assembly(a.tag)
                  for a in ctx.plan.library.assemblies}
    by_assembly: dict[str, list[str]] = {}
    for wall in walls:
        by_assembly.setdefault(wall.assembly, []).append(wall.tag)

    out: list[Finding] = []
    for assembly_tag, tags in sorted(by_assembly.items()):
        assembly = assemblies.get(assembly_tag)
        tags = sorted(tags)
        if assembly is None:
            out.append(_unknown(cid, f"{len(tags)} wall(s) name assembly {assembly_tag}, "
                                     "which the library does not define",
                                tuple(tags), code))
            continue
        proofed = [layer for layer in assembly.layers
                   if ControlLayer.WATER in (layer.control or set())
                   and layer.function in (LayerFunction.MEMBRANE, LayerFunction.SHEATHING,
                                          LayerFunction.CLADDING)]
        listed = [layer for layer in proofed
                  if layer.material_ref in _MN_1309_0406_MATERIALS]
        if not proofed:
            out.append(_fail(cid, f"{assembly_tag} ({len(tags)} wall(s) retaining earth "
                                  "against interior space) carries no water-control layer; "
                                  "subp. 2 requires waterproofing from the top of the "
                                  "footing to finished grade: " + ", ".join(tags),
                             tuple(tags), code))
            continue
        if not listed:
            names = ", ".join(sorted({f"'{layer.name}' ({layer.material_ref})"
                                      for layer in proofed}))
            out.append(_fail(cid, f"{assembly_tag} ({len(tags)} wall(s)) carries a "
                                  f"water-control layer — {names} — but subp. 1 deletes "
                                  "IRC R406.1 entirely and subp. 2's eight acceptable "
                                  "materials do not include it, so nothing here waterproofs "
                                  "the earth face: " + ", ".join(tags), tuple(tags), code))
            continue
        short = _bands_short_of_grade(listed)
        if short:
            out.append(_fail(
                cid, f"{assembly_tag} ({len(tags)} wall(s)) waterproofs the earth side "
                     f"with '{listed[0].name}', but its authored extent stops "
                     f"{short}; subp. 2 wants it from the top of the footing to "
                     "finished grade: " + ", ".join(tags), tuple(tags), code))
        else:
            out.append(_pass(cid, f"{assembly_tag} ({len(tags)} wall(s)) waterproofs the "
                                  f"earth side with '{listed[0].name}' — "
                                  f"{_MN_1309_0406_MATERIALS[listed[0].material_ref]}", code))
    return out


def _bands_short_of_grade(proofed: list[Layer]) -> str | None:
    """Why the first water-control layer's authored band fails to reach finished grade.

    ``None`` — the ordinary answer — when no band is authored at all (the layer runs the
    wall's full height, which is from the footing to the top of the wall and so past grade
    by definition), or when the band does reach. The two ways it can fall short are a
    bottom that starts above the footing and a top that dies below grade; both are stated
    against a datum, so both are answerable without a wall.
    """
    from typehaus.model.enums import LayerDatum

    extent = getattr(proofed[0], "extent", None)
    if extent is None:
        return None
    top, bottom = extent.top, extent.bottom
    if top is not None:
        if top.datum is LayerDatum.GRADE and top.offset.meters < -1e-9:
            return f'{-top.offset.inches:.1f}" below grade'
        if top.datum is LayerDatum.WALL_BASE:
            return "at the wall base"
    if bottom is not None and bottom.datum is LayerDatum.GRADE \
            and bottom.offset.meters > 1e-9:
        return f'{bottom.offset.inches:.1f}" above grade at its bottom'
    return None


__all__ = ["foundation_anchorage", "foundation_drainage", "foundation_waterproofing"]
