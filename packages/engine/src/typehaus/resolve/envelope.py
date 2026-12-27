"""Resolve slabs, foundations, footings, and constrained roofs into shared geometry."""

from __future__ import annotations

import math
from dataclasses import replace

from shapely.geometry import Polygon

from typehaus.findings import Finding, element_error
from typehaus.model.enums import ConditionKind
from typehaus.model.floors import FloorOpening, FloorSystem, Slab, Soffit
from typehaus.model.refs import ToRoof
from typehaus.model.spatial import Roof, Stair
from typehaus.model.structure import Beam, Footing, FootingBedding, GlazingPanel, Pad, Post
from typehaus.quantities import Length
from typehaus.quantities.length import M_PER_IN
from typehaus.resolve.bedding_soakaway import soakaway_findings
from typehaus.resolve.ceiling_over import (
    ceiling_decks_over,
    deck_structure_underside_m,
)
from typehaus.resolve.column_top import apply_column_top
from typehaus.resolve.drain_tile import (
    beside_offset_m,
    beside_ring,
    clear_of_pours,
    drain_tile_solids,
    resolved_spec,
    stone_reach_m,
)
from typehaus.resolve.framing.posts import sole_top_m, stands_on_sole
from typehaus.resolve.framing.profiles import CrossSection, cross_section, post_outline
from typehaus.resolve.framing.solver import band_axis
from typehaus.resolve.geometry import polygon_area, rect_between
from typehaus.resolve.model import (
    BoundaryCondition,
    ResolvedFootingBedding,
    ResolvedModel,
    ResolvedRoof,
    ResolvedSoffit,
    ResolvedSolid,
    ResolvedWall,
    Ring,
    SolidSweep,
)
from typehaus.resolve.post_order import posts_by_bearing
from typehaus.resolve.rafter_seat import rafter_eave_z_m
from typehaus.resolve.roof_bearing import bearing_gap, roof_bearings
from typehaus.resolve.roof_edge_geometry import skin_layers, skin_stand_ins
from typehaus.resolve.roof_intersection import dormer_form_errors
from typehaus.resolve.roof_layer_setbacks import deck_rise_m, layer_edge_setbacks
from typehaus.resolve.slab_dish import dish_pieces
from typehaus.resolve.slab_fall import fall_plane
from typehaus.resolve.slab_kind import CATEGORY_FOR_KIND, slab_kind
from typehaus.resolve.slab_layers import split_top_finish
from typehaus.resolve.soffits import fit_soffit_outline
from typehaus.resolve.stairs import _resolve_stair
from typehaus.resolve.stairs.spiral_solids import spiral_solids
from typehaus.resolve.sweep import rect_profile


def resolve_envelope_geometry(model: ResolvedModel) -> list[Finding]:
    """Populate derived non-wall envelope geometry and return precise bad-ref findings."""
    findings: list[Finding] = []
    from typehaus.resolve.screens import resolve_screens

    findings.extend(resolve_screens(model))
    plan = model.plan
    for wall in model.walls:
        if wall.z1_m <= wall.z0_m:
            findings.append(element_error("integrity.wall_elevation", f"wall {wall.tag} has a "
                                   "non-positive resolved height", wall.tag))
    for storey in plan.storeys:
        elevation = storey.elevation.meters
        for element in plan.storey_elements(storey.tag):
            if isinstance(element, Slab):
                outline = [point.xy_m for point in element.outline]
                if len(outline) < 3:
                    findings.append(element_error("integrity.slab_outline",
                                           f"slab {element.tag} needs a closed outline",
                                           element.tag))
                    continue
                z0, z1 = _slab_elevations(element, elevation)
                kind = slab_kind(model, element, storey.tag, z0)
                voids = tuple(tuple(point.xy_m for point in model.plan.by_tag(tag).outline)
                              for tag in element.openings
                              if isinstance(model.plan.by_tag(tag), FloorOpening))
                # A top FINISH run (a Corian deck top) is drawn as its own solid, so the
                # structure beneath it stops at its underside and keeps its own colour.
                assembly = (model.plan.library.resolve_assembly(element.assembly)
                            if element.assembly else None)
                top, finish = split_top_finish(assembly, model.plan.library, element.uid,
                                               element.tag, storey.tag, outline, z1, voids)
                plane = fall_plane(element)  # a falling pour's finish rides the same plane
                solids = [ResolvedSolid(
                    element.uid, element.tag, storey.tag, CATEGORY_FOR_KIND[kind], outline,
                    z0, top,
                    element.assembly,
                    voids,
                    top_plane=plane,
                ), *(replace(s, top_plane=plane) for s in finish)]
                if element.drain_dishes:  # each dish its own piece (#148)
                    solids, bad = dish_pieces(model, element, solids)
                    findings.extend(bad)
                model.solids.extend(solids)
            elif isinstance(element, Pad):
                outline = [point.xy_m for point in element.outline]
                if len(outline) < 3:
                    findings.append(element_error("integrity.pad_outline",
                                           f"pad {element.tag} needs a closed outline",
                                           element.tag))
                    continue
                # ``thickness`` is the pour, always. An authored ``bottom_elevation`` sets
                # where the pad *bears* — at frost depth, typically — and the pad is that
                # thick above it; without one the pad hangs its thickness below the storey
                # datum. Reading the bottom as authored but the top as the storey datum
                # (which is what this did) turns a 12" pad on a 42" frost base into a 42"
                # block of concrete, and buries whatever bears on its top.
                if element.bottom_elevation is not None:
                    bottom = element.bottom_elevation.meters
                    top = bottom + element.thickness.meters
                else:
                    top = elevation
                    bottom = top - element.thickness.meters
                model.solids.append(ResolvedSolid(
                    element.uid, element.tag, storey.tag, "pad", outline, bottom, top,
                    # Carried for the same reason a Footing's is (see _resolve_footing): it
                    # is how the pour reaches its mix. Without it `concrete_spec_for` gets
                    # None on every Pad in every house, the takeoff cannot confirm the pour
                    # is concrete, and `structural.concrete_mix_matches_exposure` has no
                    # subject however carefully the house authored one.
                    assembly=element.assembly,
                ))
            elif isinstance(element, Soffit):
                # A dropped ceiling is a framed box hanging under the ceiling plane — a
                # plan polygon between two elevations, which is exactly ``ResolvedSolid``.
                # Its own ``underside_elevation`` (storey-relative) wins; otherwise ``drop``
                # measures down from the storey's default ceiling. Both absent is a
                # modelling gap, not a zero-depth box, so it is named rather than guessed.
                try:
                    outline = fit_soffit_outline(model, element)
                except (KeyError, ValueError) as error:
                    findings.append(element_error("integrity.soffit_width",
                        f"soffit {element.tag}: {error}", element.tag))
                    continue
                if len(outline) < 3:
                    findings.append(element_error("integrity.soffit_outline",
                                           f"soffit {element.tag} needs a closed outline",
                                           element.tag))
                    continue
                # ** THE PLANE IT HANGS FROM IS THE DECK OVERHEAD, NOT THE STOREY NOMINAL. **
                # `default_ceiling_height` is a nominal, and a storey whose ceiling is a
                # derived deck underside can be a long way off it: catlin's basement declares
                # 9'-0" and really finishes at 8'-0 15/16", so a bulkhead authored there ran
                # 11" up inside FS-M-WEST's joists and every rail read as an interference. The
                # deck over the outline is the honest plane, and the LOWEST of them is the one
                # a box has to fit under. The nominal stays as the fallback for a soffit with
                # no deck above it at all.
                undersides = [z for deck_storey, deck in ceiling_decks_over(
                    plan, storey.tag, Polygon(outline))
                    if (z := deck_structure_underside_m(deck_storey, deck)) is not None]
                ceiling = (min(undersides) if undersides
                           else elevation + storey.default_ceiling_height.meters)
                if element.underside_elevation is not None:
                    bottom = elevation + element.underside_elevation.meters
                elif element.drop is not None:
                    bottom = ceiling - element.drop.meters
                else:
                    findings.append(element_error(
                        "integrity.soffit_elevation",
                        f"soffit {element.tag} states neither drop nor "
                        "underside_elevation", element.tag))
                    continue
                if bottom >= ceiling:
                    findings.append(element_error(
                        "integrity.soffit_elevation",
                        f"soffit {element.tag} undersides at or above the ceiling plane "
                        "it hangs from", element.tag))
                    continue
                model.solids.append(ResolvedSolid(
                    element.uid, element.tag, storey.tag, "soffit", outline,
                    bottom, ceiling,
                ))
                # The finished box above is what renders; this record is its framing
                # host, carrying the authored FramingSpec through to the framing stage
                # (typehaus.resolve.framing.soffit). A soffit with no spec still gets a
                # record — it simply frames no members — so the two lists stay 1:1.
                model.soffits.append(ResolvedSoffit(
                    element.uid, element.tag, storey.tag, outline, bottom, ceiling,
                    framing=element.framing,
                    openings=tuple(
                        (opening.tag, tuple(point.xy_m for point in opening.outline))
                        for opening in element.openings),
                ))
            elif isinstance(element, GlazingPanel):
                solid, panel_findings = _resolve_glazing_panel(element, storey.tag)
                findings.extend(panel_findings)
                if solid is not None:
                    model.solids.append(solid)
            elif isinstance(element, Footing):
                solid = _resolve_footing(model, element, storey.tag)
                if solid is None:
                    findings.append(element_error("integrity.footing_support",
                                           f"footing {element.tag} references missing support "
                                           f"{element.under!r}", element.tag))
                else:
                    model.solids.append(solid)
            elif isinstance(element, Roof):
                roof, roof_findings = _resolve_roof(model, element, storey.tag)
                findings.extend(roof_findings)
                if roof is not None:
                    model.roofs.append(roof)
                    _roof_wall_conditions(model, element, roof)
            elif isinstance(element, Stair):
                stair, stair_findings = _resolve_stair(model, element, storey.tag)
                findings.extend(stair_findings)
                if stair is not None:
                    model.stairs.append(stair)
                    model.solids.extend(spiral_solids(stair, element.material))
    # Second pass: FootingBedding resolves against footing solids, so every storey's
    # footings must already be in model.solids regardless of authoring order.
    for storey in plan.storeys:
        for element in plan.storey_elements(storey.tag):
            if isinstance(element, FootingBedding):
                bedding, bedding_findings = _resolve_footing_bedding(model, element, storey.tag)
                findings.extend(bedding_findings)
                if bedding is not None:
                    model.footing_beddings.append(bedding)
    # Last: every footing exists (and the walls are dropped), so a pour slab can stop at them.
    from typehaus.resolve.slab_clip import clip_pour_slabs

    findings.extend(clip_pour_slabs(model))
    return findings


def _resolve_glazing_panel(
    panel: GlazingPanel, storey: str
) -> tuple[ResolvedSolid | None, list[Finding]]:
    """A glazing sheet as a thin solid at its own absolute elevation.

    Both planes are authored the way the sheet is actually described on site: a canopy panel
    by the footprint it covers, a wall panel by the line it stands on. Neither is derived
    from a storey datum — a panel sits where its frame puts it.
    """
    thickness = panel.thickness.meters
    top = panel.top_elevation.meters
    points = [point.xy_m for point in panel.outline]
    if panel.plane == "vertical":
        if len(points) < 2:
            return None, [element_error(
                "integrity.glazing_panel_run",
                f"vertical glazing panel {panel.tag} needs at least 2 plan points to stand on",
                panel.tag)]
        if panel.base_elevation is None:
            return None, [element_error(
                "integrity.glazing_panel_base",
                f"vertical glazing panel {panel.tag} needs a base_elevation", panel.tag)]
        base = panel.base_elevation.meters
        if top <= base:
            return None, [element_error(
                "integrity.glazing_panel_height",
                f"glazing panel {panel.tag} tops out at or below its base", panel.tag)]
        half = thickness / 2.0
        outline = rect_between(points[0], points[-1], -half, half)
        return ResolvedSolid(panel.uid, panel.tag, storey, "glazing", tuple(outline),
                             base, top, panel.assembly), []
    if len(points) < 3:
        return None, [element_error(
            "integrity.glazing_panel_outline",
            f"horizontal glazing panel {panel.tag} needs a closed outline", panel.tag)]
    return ResolvedSolid(panel.uid, panel.tag, storey, "glazing", tuple(points),
                         top - thickness, top, panel.assembly), []


def _slab_elevations(slab: Slab, elevation: float) -> tuple[float, float]:
    """The slab's vertical extent, honouring the one storey datum: top of floor structure.

    A ``datum="structure"`` slab *is* the floor structure, so it hangs its thickness below
    the datum. A ``datum="walking_surface"`` slab is decking over a FloorSystem whose joists
    already top out at the datum, so it rides on top — exactly like that FloorSystem's own
    subfloor sheet. Hanging the latter below the datum buried the boards inside the top inch
    of their own joists.

    An authored ``top_elevation`` overrides the storey datum entirely — the slab tops out
    there and hangs its thickness below, whatever ``datum`` says. Mixing an authored
    elevation with a storey-derived one is the bug ``Pad.bottom_elevation`` records above:
    take one end from the author and the other from the storey and the thickness stops being
    the pour.
    """
    thickness = slab.thickness.meters
    if slab.top_elevation is not None:
        top = slab.top_elevation.meters
        return top - thickness, top
    if slab.datum == "walking_surface":
        return elevation, elevation + thickness
    return elevation - thickness, elevation


def _bedding_host_footprint(
    model: ResolvedModel, bedding: FootingBedding
) -> tuple[Ring | None, float | None, list[Finding]]:
    """The plan ring the bed fills and the elevation it tops out at (the host's underside).

    A footing host beds its own footprint. A wall host has no footing to take a footprint
    from, so the bed is a band on the wall's axis — ``width`` wide, defaulting to the wall's
    own thickness. Like ``_resolve_footing``, the band is not extended past the axis ends:
    two legs of an L therefore butt at the shared node rather than overlapping, which is
    what keeps the corner out of the stone order twice.

    ** A `Pad` IS A HOST TOO, SINCE 2026-09-14. ** The rule here is "bed the host's own
    footprint", and a Pad has one — the category test was never the point, it was just the
    only pour a host could be when this was written. It matters because the type a base is
    authored as decides how it is GRADED (a Pad is read against the IRC's flat-pad table, a
    Footing is delegated to an engineered bearing design), and a levelling course under it is
    the same few inches of clean stone either way. Silently losing the bed on a retype would
    take the stone out of the order and the drain tile's host with it.
    """
    host = next((s for s in model.solids
                 if s.tag == bedding.host_ref and s.category in ("footing", "pad")), None)
    if host is not None:
        return host.outline, host.z0_m, []
    # A grade beam beds a band on its own centreline, like a wall with no footing. Beams
    # resolve after beddings, so the host is resolved here on demand.
    beam = _bedding_host_beam(model, bedding.host_ref)
    if beam is not None:
        a, b, c, d = beam.outline
        axis = (((a[0] + d[0]) / 2, (a[1] + d[1]) / 2), ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2))
        half = (bedding.width.meters if bedding.width is not None
                else math.dist(a, d)) / 2.0
        return rect_between(axis[0], axis[1], -half, half), beam.z0_m, []
    wall = model.wall(bedding.host_ref)
    if wall is None:
        return None, None, [element_error(
            "integrity.footing_bedding_host",
            f"footing bedding {bedding.tag} references missing footing, beam or wall "
            f"{bedding.host_ref!r}", bedding.tag)]
    # The band the layers actually occupy — a ``face(...)``-aligned wall does not straddle
    # its node line, and a bed centred on that line would be off by half the wall.
    #
    # ** STRUCTURE LAYERS ONLY, AND A COATING IS WHY. ** This used to read every layer's polygon,
    # which is right while every layer bears and wrong the moment one does not. catlin's raised
    # garden put a 1/8" mineral silicate wash on the yard face of its SRW legs; the wash is a
    # FINISH layer with `Material.coating=True`, it carries no load and nothing is excavated for
    # it, yet it dragged the bed's centreline 1/16" off the block it is supposed to sit under —
    # silently, since nothing grades a levelling pad's position. A bed is placed by what BEARS on
    # it. Falls back to every layer when an assembly declares no structure layer, so a wall shaped
    # unlike this one behaves exactly as before (`integrity.assembly_layers` catches that case on
    # its own account anyway).
    bearing = [ly for ly in wall.layers if ly.function == "structure"] or list(wall.layers)
    axis = band_axis(wall.axis, [point for layer in bearing for point in layer.polygon])
    half = (bedding.width.meters if bedding.width is not None else wall.thickness_m) / 2.0
    return rect_between(axis[0], axis[1], -half, half), wall.z0_m, []


def _bedding_host_beam(model: ResolvedModel, tag: str) -> ResolvedSolid | None:
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            if isinstance(element, Beam) and element.tag == tag:
                nodes = {e.tag: e.position.xy_m for e in model.plan.storey_elements(storey.tag)
                         if e.element_kind == "Node"}
                solid = _resolve_beam(element, storey.tag, storey.elevation.meters, nodes,
                                      _bearing_stack_drops(model)[0])
                return solid if solid is not None and solid.sweep is None else None
    return None


def _resolve_footing_bedding(
    model: ResolvedModel, bedding: FootingBedding, storey: str
) -> tuple[ResolvedFootingBedding | None, list[Finding]]:
    outline, z1, findings = _bedding_host_footprint(model, bedding)
    if outline is None or z1 is None:
        return None, findings
    findings = soakaway_findings(bedding)
    if findings:
        return None, findings
    perimeter_m = (bedding.perimeter_insulation.meters
                  if bedding.perimeter_insulation is not None else None)
    z0 = z1 - bedding.undercut.meters
    # The flood course hangs below the drained section; the tile stays at z0 + 1", where it
    # physically is, and z0 keeps meaning the section frost reads.
    soakaway_z0 = (z0 - bedding.soakaway_depth.meters
                   if bedding.soakaway_depth is not None else None)
    spec = resolved_spec(bedding.drain_tile_spec)
    # The tile is derived, not authored: nobody draws a perimeter ring by hand, it follows
    # the excavation. Emitted here so the drainage toggle and the IFC stormwater system see
    # the ring the take-off has always billed by the foot.
    # Beside a footing or pad, not centred on its edge; a bed with neither keeps its own edge.
    footed = any(s.tag == bedding.host_ref and s.category in ("footing", "pad")
                 for s in model.solids)
    offset = beside_offset_m(spec) if bedding.drain_tile and footed else 0.0
    if bedding.drain_tile:
        pours = [s for s in model.solids if s.category == "footing"
                 and (offset or s.tag != bedding.host_ref)]
        path = beside_ring(outline, offset) if offset else outline
        model.solids.extend(clear_of_pours(drain_tile_solids(
            bedding.uid, bedding.tag, storey, path, z0, spec), pours))
    return ResolvedFootingBedding(
        bedding.uid, bedding.tag, storey, bedding.host_ref, outline,
        z0, z1, bedding.aggregate,
        bedding.geotextile, bedding.drain_tile, perimeter_m, bedding.cast_foam_in_aggregate,
        spec, bedding.non_frost_susceptible, soakaway_z0, bedding.void_ratio,
        bedding.infiltration_in_per_hr, bedding.infiltration_basis,
        discharge_ref=bedding.discharge_ref, tile_offset_m=offset,
        stone_ring=beside_ring(outline, stone_reach_m(spec)) if offset else None,
    ), []


def _roof_wall_conditions(model: ResolvedModel, authored_roof: Roof,
                          roof: ResolvedRoof) -> None:
    """Emit one transition-bindable condition for every wall terminating at a roof."""
    wall_tags = set(authored_roof.bearing_refs)
    for element in model.plan.storey_elements(roof.storey):
        if isinstance(getattr(element, "top", None), ToRoof) and element.top.roof_ref == roof.tag:
            wall_tags.add(element.tag)
    for wall_tag in sorted(wall_tags):
        wall = model.wall(wall_tag)
        if wall is None:
            continue
        # A skinless BEARING element states no wall-to-roof condition of its own. What this
        # condition binds is the weather and thermal handoff at the junction — where the
        # wall's WRB, CI and cladding meet the roof's — and a 2x plate laid flat on the deck
        # has none of those to hand off. Left as authored, a story-and-a-half eave emitted
        # `wall_roof:<PLATE>|<ROOF>`: a new, unbound key drawing a detail with no wall stack
        # in it, while the real condition — the wall the plate stands on meeting the same
        # roof — disappeared from the drawing set along with its Transition and its golden.
        #
        # Scoped to bearing refs, and followed ONE link down ``stacks_on``. An interior wall
        # that runs up to the roof (a centre bearing wall, a partition) has no weather skin
        # either and needs no substitution: its junction with the roof is its own condition,
        # correctly keyed on its own assembly. And a single authored link is the right reach
        # here — unlike the skin above the plate, which needs the whole eave line — because a
        # condition is a DETAIL KEY, and one key per assembly pair is the whole point.
        skinned = wall
        if wall_tag in authored_roof.bearing_refs and not skin_layers(wall):
            authored_wall = model.plan.by_tag(wall_tag)
            below = model.wall(getattr(authored_wall, "stacks_on", None) or "")
            if below is not None and skin_layers(below):
                skinned = below
        assemblies = tuple(sorted((skinned.assembly, roof.assembly)))
        model.conditions.append(
            BoundaryCondition(
                kind=ConditionKind.WALL_ROOF, assemblies=assemblies, detail="roof-bearing",
                element_tags=(wall.tag, roof.tag), key=f"wall_roof:{'|'.join(assemblies)}",
            )
        )


def _extend_axis(axis, start: Length | None, end: Length | None):
    """``axis`` lengthened past its start/end by ``Footing.start_extension``/``end_extension``."""
    (x0, y0), (x1, y1) = axis
    run = math.hypot(x1 - x0, y1 - y0)
    if run <= 1e-9 or (start is None and end is None):
        return axis
    ux, uy = (x1 - x0) / run, (y1 - y0) / run
    a = start.meters if start is not None else 0.0
    b = end.meters if end is not None else 0.0
    return (x0 - ux * a, y0 - uy * a), (x1 + ux * b, y1 + uy * b)


def _resolve_footing(model: ResolvedModel, footing: Footing, storey: str) -> ResolvedSolid | None:
    wall = model.wall(footing.under)
    if wall is not None:
        axis = wall.axis
        if footing.center_on == "wall":
            # The band the resolved layers actually occupy, which is not the node line
            # when the wall carries an ``alignment=face(...)``. Same correction the
            # framing solver makes to put studs inside the structure layer.
            axis = band_axis(axis, [point for layer in wall.layers for point in layer.polygon])
        # ``Footing.offset`` slides the strip square to the wall — see its own docstring.
        # Both edges move together, so an offset changes where the strip sits and never
        # how wide it is.
        off = footing.offset.meters if footing.offset is not None else 0.0
        axis = _extend_axis(axis, footing.start_extension, footing.end_extension)
        outline = rect_between(axis[0], axis[1], off - footing.width.meters / 2,
                               off + footing.width.meters / 2)
        z1 = wall.z0_m
        return ResolvedSolid(footing.uid, footing.tag, storey, "footing", outline,
                             z1 - footing.depth.meters, z1, assembly=footing.assembly)
    post = model.plan.by_tag(footing.under)
    if not isinstance(post, Post):
        return None
    outline = post_outline(post.position.xy_m, CrossSection(
        "round" if footing.plan_shape == "round" else "rect",
        footing.width.meters, footing.width.meters))
    storey_def = model.plan.storey(storey)
    assert storey_def is not None
    # An authored underside wins over the storey datum: that is the belled-pier case, where
    # the bell bears at frost depth and the shaft above it grows to suit (→ Footing
    # .bottom_elevation). Absent one, the top stays on the datum it has always been on.
    if footing.bottom_elevation is not None:
        z0 = footing.bottom_elevation.meters
        z1 = z0 + footing.depth.meters
    else:
        z1 = storey_def.elevation.meters
        z0 = z1 - footing.depth.meters
    return ResolvedSolid(footing.uid, footing.tag, storey, "footing", outline,
                         z0, z1, assembly=footing.assembly)


def _resolve_roof(
    model: ResolvedModel, roof: Roof, storey: str
) -> tuple[ResolvedRoof | None, list[Finding]]:
    if refused := dormer_form_errors(model.plan, roof):
        return None, refused
    # A bearing is a wall or a standalone Beam (resolve/roof_bearing.py).
    bearings = roof_bearings(model, roof.bearing_refs)
    missing = [tag for tag, bearing in zip(roof.bearing_refs, bearings, strict=True)
               if bearing is None]
    if missing:
        return None, [element_error("integrity.roof_bearing", f"roof {roof.tag} has no bearing: "
                             f"{'; '.join(bearing_gap(model, t) for t in missing)}", roof.tag)]
    walls = [b for b in bearings if b is not None]
    if len(walls) < 2:
        return None, [element_error("integrity.roof_bearing", f"roof {roof.tag} needs at least two "
                             "bearings", roof.tag)]
    if roof.ridge_direction not in ("x", "y"):
        return None, [element_error("integrity.roof_direction", f"roof {roof.tag} ridge_direction "
                             "must be 'x' or 'y'", roof.tag)]
    if model.plan.library.resolve_assembly(roof.assembly) is None:
        return None, [element_error("integrity.roof_assembly",
                             f"roof {roof.tag} references unknown "
                             f"assembly {roof.assembly!r}", roof.tag)]
    directions: list[tuple[float, float]] = []
    for wall in walls:
        dx, dy = wall.axis[1][0] - wall.axis[0][0], wall.axis[1][1] - wall.axis[0][1]
        magnitude = math.hypot(dx, dy)
        if magnitude <= 1e-6:
            return None, [element_error("integrity.roof_bearing",
                                 f"roof {roof.tag} has a zero-length "
                                 "bearing wall", roof.tag)]
        directions.append((dx / magnitude, dy / magnitude))
    first_x, first_y = directions[0]
    if any(abs(first_x * direction_y - first_y * direction_x) > 1e-6
           for direction_x, direction_y in directions[1:]):
        return None, [element_error(
            "integrity.roof_footprint", f"roof {roof.tag} has non-parallel bearing walls; "
            "one roof bears on parallel walls. A roof meeting another (a dormer, its valleys) "
            "is its own Roof joined by a Dormer element (decision #160)", roof.tag,
        )]
    # The footprint below is a box on the plan axes, so a bearing askew of the ridge would
    # resolve to its bounding box.
    if abs(first_y if roof.ridge_direction == "x" else first_x) > 1e-6:
        return None, [element_error(
            "integrity.roof_footprint", f"roof {roof.tag} bears on "
            f"{', '.join(roof.bearing_refs)}, which do not run along its ridge "
            f"(ridge_direction {roof.ridge_direction!r}); a roof is framed on plan axis "
            f"{roof.ridge_direction} only", roof.tag)]
    points = [point for wall in walls for point in wall.axis]
    # The bearing walls' outermost layer, for the cladding lap below.
    #
    # A bearing wall with no weather skin stands in for the wall it stacks on. Without that,
    # a rafter plate laid flat on a deck (a story-and-a-half's whole eave) reports its own
    # 5 1/2" structure band as the outermost layer, and the footprint SILENTLY COLLAPSES by
    # the wall stack's outboard depth on both sides: the ridge drops and the rafter tails stop
    # short of the cladding they are supposed to lap.
    clad_walls: list[ResolvedWall] = []
    for bearing in walls:
        wall = bearing.wall
        if wall is None:
            continue  # a Beam has no cladding to lap and no skin to stand in for
        if skin_layers(wall):
            clad_walls.append(wall)
        else:
            clad_walls.extend(skin_stand_ins(model, wall, lambda _wall: True) or (wall,))
    clad = [
        point for wall in clad_walls if wall.depth_layers()
        for point in wall.depth_layers()[-1].polygon
    ] or points
    xs, ys = [point[0] for point in points], [point[1] for point in points]
    if max(xs) - min(xs) < 1e-6 or max(ys) - min(ys) < 1e-6:
        return None, [element_error("integrity.roof_footprint", f"roof {roof.tag} bearing walls do "
                             "not span a roof footprint", roof.tag)]
    overhangs = {edge.lower(): value.meters for edge, value in roof.edge_overhangs}
    default = roof.overhang.meters if roof.overhang is not None else 0.0
    west, east = overhangs.get("west", default), overhangs.get("east", default)
    south, north = overhangs.get("south", default), overhangs.get("north", default)
    # A roof authored with no overhang would otherwise stop at the wall axis, leaving the
    # cladding standing proud of its own roof edge. Lap it. An authored overhang already
    # clears the cladding, so taking the outer of the two never deepens a designed eave.
    clad_xs, clad_ys = [p[0] for p in clad], [p[1] for p in clad]
    minx, maxx = min(min(xs) - west, min(clad_xs)), max(max(xs) + east, max(clad_xs))
    miny, maxy = min(min(ys) - south, min(clad_ys)), max(max(ys) + north, max(clad_ys))
    footprint = [(minx, miny), (maxx, miny), (maxx, maxy), (minx, maxy)]
    run = (maxy - miny) if roof.ridge_direction == "x" else (maxx - minx)
    if run <= 1e-6:
        return None, [element_error("integrity.roof_footprint",
                                    f"roof {roof.tag} has zero run", roof.tag)]
    # A shed's plane is anchored on its low bearing: the high wall stands to the plane.
    span_ax = 1 if roof.ridge_direction == "x" else 0
    plate_top = (min(walls, key=lambda b: b.axis[0][span_ax]).z1_m if roof.form.value == "shed"
                 else max(wall.z1_m for wall in walls))
    # ``eave_z_m`` is the rafter-top (deck) plane at the footprint edge. A rafter roof is
    # anchored at its heel on the plate's outer face (``rafter_seat``, decision #109); a
    # truss roof keeps eave == plate top here and ``apply_truss_heel_lift`` moves it.
    slope_ratio = roof.pitch.rise / roof.pitch.run
    rise_to_deck = deck_rise_m(model.plan.library.resolve_assembly(roof.assembly), roof.pitch)
    eave = (plate_top if rise_to_deck is None else rafter_eave_z_m(
        footprint, roof.ridge_direction, roof.form.value, walls, plate_top, rise_to_deck,
        slope_ratio))
    rise = roof.pitch.rise / roof.pitch.run * (run / 2 if roof.form.value == "gable" else run)
    slope = math.sqrt(1 + (roof.pitch.rise / roof.pitch.run) ** 2)
    resolved = ResolvedRoof(
        roof.uid, roof.tag, storey, roof.form.value, footprint, eave, eave + rise,
        roof.ridge_direction, roof.assembly, abs(polygon_area(footprint)) * slope,
        bearing_z_m=plate_top,
    )
    if rise_to_deck is not None:
        # Only rafter-framed roofs get the reference clip setbacks (garage/truss deferred).
        resolved = replace(resolved, layer_edge_setbacks=layer_edge_setbacks(model, resolved))
    return resolved, []


# --- point + linear structural members (columns / beams) --------------------------
# Posts (→ IfcColumn) and standalone Beams (→ IfcBeam) become ResolvedSolids so the same
# glTF/IFC/model.json consumers that draw slabs also draw the framing. Run this AFTER roof
# framing so authored ridge Beams (already emitted as roof members) are excluded.


def _bearing_stack_drops(model: ResolvedModel) -> tuple[dict[str, float], dict[str, float]]:
    """Derive the post → beam → joist bearing stack from the authored bearing graph.

    The storey datum stays top-of-joist, so a beam carrying joists must drop its whole
    depth *below* the deepest joist bearing on it, and a post carrying that beam must
    shorten to land at the beam soffit. Returns:

    - ``joist_drop``: beam tag → deepest joist depth (m) bearing on that beam.
    - ``post_drop``: post tag → joist drop (m) of the deepest-joist beam it carries, so
      the post can shorten by exactly that amount and preserve any authored base offset
      (e.g. the intentional 2" rear-row drainage rise).
    """
    joist_drop: dict[str, float] = {}
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            if isinstance(element, FloorSystem):
                depth = cross_section(element.joists.member).depth_m
                for ref in element.joists.bearing_refs:
                    joist_drop[ref] = max(joist_drop.get(ref, 0.0), depth)
    post_drop: dict[str, float] = {}
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            if isinstance(element, Beam):
                # An authored ``top_elevation`` pins the beam absolutely, so there is no
                # derived datum arithmetic for a post to follow — and propagating one would
                # actively break the case it exists for. A breezeway post runs *past* its
                # floor beam (which is bolted to the post face) all the way to the roof;
                # shortening it by that beam's joist depth would take the roof with it.
                if element.top_elevation is not None:
                    continue
                drop = joist_drop.get(element.tag, 0.0)
                for ref in element.bearing_refs:
                    post_drop[ref] = max(post_drop.get(ref, 0.0), drop)
    return joist_drop, post_drop


def resolve_columns_and_beams(model: ResolvedModel) -> list[Finding]:
    findings: list[Finding] = []
    # A post bears on a wall top as readily as on a pad; a same-tag solid wins. A framed
    # wall bears at its plate, not its body top (which rises through the band).
    solid_top = {w.tag: (w.plate_top_z_m if w.plate_top_z_m is not None else w.z1_m)
                 for w in model.walls}
    # A joisted deck is a bearing top too. The storey datum is top-of-joist, so its walking
    # surface is that datum plus whatever sheet is laid on it — which is where a post
    # standing on the deck starts.
    solid_top.update({
        e.tag: ((e.top_elevation.meters if e.top_elevation is not None else s.elevation.meters)
                + (e.subfloor.thickness.meters if e.subfloor is not None else 0.0))
        for s in model.plan.storeys
        for e in model.plan.storey_elements(s.tag)
        if isinstance(e, FloorSystem)
    })
    solid_top.update({s.tag: s.z1_m for s in model.solids})
    ridge_uids = {m.parent_uid for roof in model.roofs for m in roof.members
                  if m.category == "ridge_beam"}
    # A ridge beam's bearing post with no authored height stands to the beam's soffit.
    ridge_soffit: dict[str, float] = {}
    beams = {e.uid: e for e in model.plan.all_elements() if isinstance(e, Beam)}
    for roof in model.roofs:
        for m in roof.members:
            beam = beams.get(m.parent_uid) if m.category == "ridge_beam" else None
            for ref in getattr(beam, "bearing_refs", ()):
                ridge_soffit[ref] = min(ridge_soffit.get(ref, m.z0_m), m.z0_m)
    joist_drop, post_drop = _bearing_stack_drops(model)
    post_insets = _post_connector_insets(model)
    soles = {w.tag: z for w in model.walls if (z := sole_top_m(w.members)) is not None}
    # Tops are published before anything reads them: every beam, then each post after the
    # post it stands on. ``model.solids`` still takes them in the plan's own order.
    placed: dict[str, list[ResolvedSolid]] = {}
    for storey in model.plan.storeys:
        nodes = {e.tag: e.position.xy_m for e in model.plan.storey_elements(storey.tag)
                 if e.element_kind == "Node"}
        for element in model.plan.storey_elements(storey.tag):
            if isinstance(element, Beam) and element.uid not in ridge_uids:
                solid = _resolve_beam(element, storey.tag, storey.elevation.meters, nodes,
                                      joist_drop)
                if solid is None:
                    findings.append(element_error("integrity.beam_nodes",
                                           f"beam {element.tag} references missing node(s) "
                                           f"{element.start_node!r}/{element.end_node!r}",
                                           element.tag))
                else:
                    placed[element.uid] = [solid]
                    solid_top[solid.tag] = solid.z1_m  # a post can stand on a beam
    for storey, post in posts_by_bearing(model.plan):
        bases = solid_top | soles if stands_on_sole(post) else solid_top
        solid = _resolve_post(post, storey.tag, storey.elevation.meters, bases, storey,
                              post_drop, post_insets, ridge_soffit.get(post.tag))
        bead = None
        if post.top is not None:  # a turned round top (resolve/column_top.py)
            solid, bead = apply_column_top(post, solid)
        placed[post.uid] = [solid] if bead is None else [bead, solid]
        solid_top[solid.tag] = solid.z1_m
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            model.solids += placed.get(element.uid, ())
    return findings


#: Post tag -> (standoff under the wood, seat steel over it), both in metres, derived from
#: the POST_BASE / POST_CAP connectors a plan authors on that post.
#:
#: **A post is the WOOD, not the clear distance between what it stands on and what stands on
#: it.** A 6x6 on an ABU66 starts 1 3/16" above the pour — Simpson's 1" of standoff over the
#: stirrup's own 7 ga base plate — and one under a CCQ column cap stops 7 ga short of the
#: beam soffit. That is 1 3/8" the mill does not cut, the take-off should not bill, and IRC
#: Table R507.4 does not cap: the table's post height is the post, and until 2026-09-14 this
#: resolver ran every post to its bearing surfaces and reported the clear distance as if it
#: were the member.
#:
#: The dimensions live on the catalog record (``StructuralHardware.bearing_standoff_in`` /
#: ``seat_thickness_in``) rather than on the plan, because they are facts about a purchased
#: part. A part nobody has measured carries ``None`` and the post runs to its bearing surface
#: exactly as before — "nobody looked", never "there is no standoff".
def _post_connector_insets(model: ResolvedModel) -> dict[str, tuple[float, float]]:
    from typehaus.hardware.catalog import (
        ROLE_POST_BASE,
        hardware_by_model,
        hardware_for_role_and_nominal,
    )
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.posts import bears_on_concrete, post_base_joints
    from typehaus.model.enums import ConnectorKind
    from typehaus.model.structure import Connector

    insets: dict[str, list[float]] = {}
    for element in model.plan.all_elements():
        if not isinstance(element, Connector):
            continue
        if element.kind not in (ConnectorKind.POST_BASE, ConnectorKind.POST_CAP):
            continue
        item = hardware_by_model(element.size or "", model.plan)
        if item is None:
            continue
        value = (item.bearing_standoff_in if element.kind is ConnectorKind.POST_BASE
                 else item.seat_thickness_in)
        if not value:
            continue
        index = 0 if element.kind is ConnectorKind.POST_BASE else 1
        # ** THE JOINT HAS TWO MEMBERS AND ONLY ONE OF THEM IS HELD UP BY THE PART. **
        # ``connects`` names both and its order is not a contract, so the carried post is
        # found rather than indexed — and "whichever of them is a Post" is NOT the rule.
        # A post standing on a cast column names two Posts (catlin's PT-SG-BF2 on
        # PT-SG-FCOL), and applying an ABU's standoff to both lifts the COLUMN off its
        # footing by 1 3/16" as well, which moves a pour and every elevation read off it.
        # The carried member is the one whose ``supported_by`` names the other.
        posts = [tag for tag in element.connects if isinstance(model.plan.by_tag(tag), Post)]
        others = set(element.connects)
        carried = [tag for tag in posts
                   if getattr(model.plan.by_tag(tag), "supported_by", None) in others - {tag}]
        # A cap joins a beam to a post, so the lone post in the joint is the subject and
        # there is nothing for the ``supported_by`` test to match against.
        if not carried and len(posts) == 1:
            carried = posts
        for tag in carried:
            pair = insets.setdefault(tag, [0.0, 0.0])
            pair[index] = max(pair[index], value * M_PER_IN)
    # The automatically scheduled bases hold timber off their pours just as authored
    # bases do. Without this, their new visible seats intersect the bottom inch of wood.
    for _storey, post in post_base_joints(model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.uplift):
        if bears_on_concrete(model, post):
            item = hardware_for_role_and_nominal(ROLE_POST_BASE, post.size, plan=model.plan)
            if item.bearing_standoff_in:
                pair = insets.setdefault(post.tag, [0.0, 0.0])
                pair[0] = max(pair[0], item.bearing_standoff_in * M_PER_IN)
    return {tag: (pair[0], pair[1]) for tag, pair in insets.items()}


def _resolve_post(post: Post, storey_tag: str, elevation: float,
                  solid_top: dict[str, float], storey,
                  post_drop: dict[str, float],
                  insets: dict[str, tuple[float, float]],
                  soffit: float | None = None) -> ResolvedSolid:
    """A post supported by a footing/pad stands up from that support; otherwise its top
    sits at its storey's deck elevation (it carries that level) and it hangs down by its
    height.

    A post carrying joist-loaded beams shortens by that beam's joist drop so its top
    lands at the (lowered) beam soffit. Shortening the authored height rather than
    overriding the top preserves any intentional base offset (the 2" rear-row drainage
    rise), and leaves breezeway/other non-carrying posts untouched.

    An authored post base or column cap then insets the WOOD from those two planes — see
    :func:`_post_connector_insets`. ``height`` stays the clear distance a plan authors,
    which is the dimension a plan can actually know; the standoff and the seat are facts
    about the parts and come off the catalog."""
    cs = cross_section(post.size)
    base = solid_top.get(post.supported_by) if post.supported_by else None
    if soffit is not None and post.height is None:
        # A ridge post stands from its support (else its storey's deck) to the beam soffit.
        base = elevation if base is None else base
        height = soffit - base
    else:
        height = (post.height.meters if post.height is not None
                  else storey.default_ceiling_height.meters)
    drop = post_drop.get(post.tag, 0.0)
    standoff, seat = insets.get(post.tag, (0.0, 0.0))
    if base is not None:
        z0, z1 = base + standoff, base + height - drop - seat
    else:
        z0, z1 = elevation - height + standoff, elevation - drop - seat
    # A standoff and a seat together cannot be allowed to invert a short post: the member
    # would render inside out and every consumer downstream would read a negative depth.
    if z1 <= z0:
        z0, z1 = (base if base is not None else elevation - height), z1 + seat
    return ResolvedSolid(post.uid, post.tag, storey_tag, "column",
                         tuple(post_outline(post.position.xy_m, cs)), z0, z1,
                         assembly=post.assembly)


def _resolve_beam(beam: Beam, storey_tag: str, elevation: float,
                  nodes: dict[str, tuple[float, float]],
                  joist_drop: dict[str, float]) -> ResolvedSolid | None:
    p0, p1 = nodes.get(beam.start_node), nodes.get(beam.end_node)
    if p0 is None or p1 is None:
        return None
    cs = cross_section(beam.size)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return None
    hw = cs.width_m / 2.0
    nx, ny = -dy / length * hw, dx / length * hw  # perpendicular half-width offset
    outline = [(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny),
               (p1[0] - nx, p1[1] - ny), (p0[0] - nx, p0[1] - ny)]
    # The beam carries the joists that top out at the storey datum, so its own top sits
    # a joist depth below that datum; hang the beam's depth below that. Walls in
    # ``bearing_refs`` are untouched — the lowered beam seats into their hanger. An
    # authored ``top_elevation`` wins outright: a beam carrying no joists has no drop to
    # derive, and the girts that hang under an already-dropped beam land below anything
    # this datum arithmetic can reach.
    z1 = (beam.top_elevation.meters if beam.top_elevation is not None
          else elevation - joist_drop.get(beam.tag, 0.0))
    z0 = z1 - cs.depth_m
    # A TILTED beam (``top_rise_end``) is not a prism and cannot be one: it is the section
    # above carried along a raked axis, which is exactly what a ``SolidSweep`` says. The
    # path is the beam's CENTRELINE, so it runs at mid-depth at both ends, and the profile
    # is the section in the leg's own (right, up) frame — ``resolve/sweep.py`` projects
    # world +Z perpendicular to the axis, so the member rotates with the rake the way a
    # sloped glulam is actually set, rather than being sheared.
    #
    # ``outline``/``z0_m``/``z1_m`` keep carrying the WHOLE RUN's plan silhouette and Z
    # extent, per the ``ResolvedSolid.sweep`` contract: a consumer that knows nothing about
    # sweeps then reads a box that CONTAINS the beam — conservative and honest — instead of
    # a flat box the member has half escaped.
    # ** AN ANGLE IS STILL DRAWN AS ITS BOUNDING BOX, AND THE BLOCKER IS THE SLICER. **
    # ``sweep.angle_profile`` builds the real six-point L and it is correct — swept, it
    # measures 1.6875 in2 against AISC's 1.69 for the 3-1/2x3-1/2x1/4. But an L is CONCAVE,
    # and ``geometry_slice._box_hull_profile`` — the production cut — takes the convex HULL
    # of the ring it is given, so every section through it comes back as the filled
    # rectangle: 0.0045 m2 where the mesh walk gives 0.0011.
    # ``test_sweep_kernel.py::test_the_hull_cut_agrees_with_the_mesh_walk_it_replaced``
    # catches exactly that disagreement.
    #
    # So the section is honest in ``cross_section`` (shape "angle", real leg thickness) and
    # in ``analytical/pynite_map`` (A 1.69 in2, not 12.25), and the drawn solid is knowingly
    # a container rather than a lie the model believes. Teaching the slicer concave profiles
    # is the prerequisite for drawing it, and it is a kernel change every swept run in the
    # house goes through — not a beam-resolver change.
    rise = 0.0 if beam.top_rise_end is None else beam.top_rise_end.meters
    sweep = None
    if abs(rise) > 1e-9:
        mid = z1 - cs.depth_m / 2.0
        sweep = SolidSweep(
            path=((p0[0], p0[1], mid), (p1[0], p1[1], mid + rise)),
            profile=rect_profile(cs.width_m, cs.depth_m))
        z1, z0 = max(z1, z1 + rise), min(z0, z0 + rise)
    # An unset assembly leaves the solid on the "beam" palette entry (wood) rather than the
    # neutral fallback, so an unfinished beam still reads as lumber in every renderer.
    return ResolvedSolid(beam.uid, beam.tag, storey_tag, "beam", tuple(outline), z0, z1,
                         assembly=beam.assembly, sweep=sweep)
