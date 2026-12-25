"""MN Rules 1303.2402 — the passive radon control system every new MN dwelling must have.

This is a *Minnesota* rule with no IRC parent: MN Rules 1303.2400-.2402 make a passive
soil-gas system mandatory in every new residential structure in the state, and a plan
reviewer looks for it on the foundation and plumbing sheets. This house models the whole
system — sealed sump, shared radon/vent riser, exterior junction box for a future fan.

What is gradeable from the model, and what is not:

* **Subpart 4.E, the sump as the vent's termination** — a sealed cover (``Sump.sealed_cover``)
  on a sump *connected to interior drain tile*: a tiled bed it names in ``inlet_refs``, under
  the heated slab, whose stone reaches the pit or is carried into it by a lead
  (``interior_tile_feeders``). Direct.
* **Subpart 3, the tee in the gas-permeable layer** — the other collection point, for a slab
  with no sump: ``VentRun.tee_under_slab`` names the slab, which has to be a floor of the
  dwelling, and the riser has to start under it, in a course of at least 4" of a material
  stated ``gas_permeable``, with a membrane over it (``sub_slab_tee_finding``).
* **Subpart 5, the vent pipe** — that one exists, rises from the collection point, and
  terminates 12" above the roof. The 12" is *derived* by ``resolve/vent_termination.py``
  and already graded by ``mep.vent_termination_height``, so this rule asserts the system's
  existence and its connection, not the clearance a sibling check owns.
* **Subpart 5, 10 ft from any opening into conditioned space** — geometry, and the one
  requirement here a plan can get wrong without anyone noticing until the fan goes in.
  Measured straight from the exhaust point, with no height allowance; see
  ``_separation_findings``.
* **Subpart 6, the fan's power source**, and **subpart 5.D, the fan's 24" x 3 ft space** —
  graded in :mod:`.radon_fan`.

Deliberately not graded, because the model carries no field for them and inventing one to
hold a boolean nobody sets would be worse than saying so here: subpart 2's membrane laps,
subpart 3's 10 ft of perforated pipe, subpart 5's "Radon Gas Vent
System" labels, and the R-4 insulation on pipe in unconditioned space. Those are
field-verified items on this house's sheets.
"""

from __future__ import annotations

from typehaus.checks.code.residential._common import _fail, _pass, _unknown
from typehaus.checks.code.residential.radon_fan import (
    _ftin,
    fan_power_finding,
    fan_space_findings,
    radon_leg,
)
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.jurisdictions.books import MINNESOTA
from typehaus.model.enums import PipeSystem
from typehaus.model.mep import Sump, VentRun
from typehaus.quantities import ft, inch
from typehaus.resolve.geometry import opening_center
from typehaus.resolve.vent_termination import exterior_riser_point

_CODE = "MN 1303.2402"
_CID = "code.MN_1303_2402_radon"

# Subpart 5: the vent pipe terminates "at least 10 feet away from any window or other
# opening into the conditioned spaces of the building".
MIN_OPENING_SEPARATION = ft(10)


def _exterior_riser_point(vent: VentRun) -> tuple[float, float]:
    """Plan point of the riser *outside* the wall, which is what subpart 5 measures from.

    The chase point is inside the building; the pipe leaves through ``wall_ref`` and rises
    up the cladding. Measuring separation from the chase would answer a question about a
    pipe nobody can smell.

    This DELEGATES rather than re-deriving: computing ``chase_position + exit_offset``
    locally would silently diverge from the resolver the moment a riser jogs inside before
    it rises (``VentRun.chase_offset``), leaving the wall somewhere the chase point does not
    predict. One derivation, one place:
    :func:`typehaus.resolve.vent_termination.exterior_riser_point`.
    """
    return exterior_riser_point(vent)


@check(Tier.CODE, _CID, requires=MINNESOTA)
def radon_control_system(ctx: CheckContext) -> list[Finding]:
    """MN 1303.2402 — a passive radon system, vented clear of the openings it would re-enter.

    Applicability is unconditional in Minnesota: every new residential structure gets one,
    so a plan with no radon riser FAILs rather than scope-passing. There is no "this house
    does not have soil gas" case.
    """
    out: list[Finding] = []
    sumps = [e for e in ctx.plan.all_elements() if isinstance(e, Sump) and e.radon_vent]
    risers = [e for e in ctx.plan.all_elements()
              if isinstance(e, VentRun) and PipeSystem.RADON in e.systems]
    if not risers:
        return [_fail(_CID, "no vent run carries the RADON system; MN 1303.2402 requires a "
                            "passive soil-gas vent from the collection point through the "
                            "roof in every new residential structure", (), _CODE)]

    for riser in risers:
        served = [s for s in sumps if s.vent_ref == riser.tag]
        if riser.tee_under_slab:
            out.append(sub_slab_tee_finding(ctx, riser))
        elif not served:
            out.append(_unknown(_CID, f"radon riser {riser.tag} names no collection point — "
                                "no radon sump feeds it and it names no slab its tee is under "
                                "(VentRun.tee_under_slab), so subpart 3's connection cannot be "
                                "traced", (riser.tag,), _CODE))
        for sump in served:
            feeders = interior_tile_feeders(ctx, sump)
            if sump.sealed_cover and feeders:
                out.append(_pass(_CID, f"{sump.tag} is the sealed collection point for "
                                       f"{riser.tag}, connected to interior drain tile in "
                                       f"{len(feeders)} footing beddings under the slab "
                                       f"(subpart 4.E)", _CODE))
            elif sump.sealed_cover:
                out.append(_unknown(_CID, f"{sump.tag} is sealed but no interior drain tile "
                                          f"under the slab is traced into it, so subpart "
                                          f"4.E's connection is not shown",
                                    (sump.tag,), _CODE))
            else:
                out.append(_fail(_CID, f"{sump.tag} vents radon through an unsealed cover; "
                                       "subpart 4.E requires a sealed or gasketed cover on a "
                                       "sump serving as the vent termination point",
                                 (sump.tag,), _CODE))
        out.extend(_separation_findings(ctx, riser))
        out.append(fan_power_finding(ctx, riser, _exterior_riser_point(riser)))
        out.extend(fan_space_findings(ctx, riser))
    return out


#: Minn. R. 1303.2401's least depth of the gas-permeable layer, clean aggregate
#: (``docs/code-notes/mn-irc-2018-cape-paraphrase.md``, "Radon").
_GAS_COURSE = inch(4)


def sub_slab_tee_finding(ctx: CheckContext, riser: VentRun) -> Finding:
    """Subpart 3 — the riser starts in the stone under the slab it names, under a membrane."""
    from shapely.geometry import Point, Polygon

    from typehaus.model.assembly import LayerFunction
    from typehaus.resolve.envelope_geometry import envelope_geometry
    from typehaus.resolve.ground_slabs import slabs_on_grade

    ref, tags = riser.tee_under_slab, (riser.tag, riser.tee_under_slab)
    slab = next((s for s in slabs_on_grade(ctx.model) if s.tag == ref), None)
    if slab is None:
        return _fail(_CID, f"{riser.tag}'s tee_under_slab {ref} is no slab poured on the ground",
                     tags, _CODE)
    if not envelope_geometry(ctx.model).is_envelope_slab(slab)[0]:
        return _fail(_CID, f"{ref}, the slab {riser.tag}'s tee is under, is not the floor of "
                           "conditioned space, so no gas is drawn from under the dwelling "
                           "(subpart 3)", tags, _CODE)
    assembly = (ctx.plan.library.resolve_assembly(slab.assembly) if slab.assembly else None)
    index = assembly.structure_index() if assembly is not None else None
    if index is None:
        return _unknown(_CID, f"{ref} names no assembly, so the gas-permeable layer {riser.tag}'s "
                              "tee stands in is not shown (subpart 3)", tags, _CODE)
    under = assembly.layers[index + 1:]
    known = {m.tag: m.gas_permeable for m in ctx.plan.library.materials}
    deep = [(i, layer.material_ref) for i, layer in enumerate(under)
            if layer.thickness >= _GAS_COURSE and layer.function is not LayerFunction.INSULATION]
    course = next((i for i, material in deep if known.get(material)), None)
    unstated = sorted({material for _i, material in deep if known.get(material) is None})
    if course is None and unstated:
        return _unknown(_CID, f"whether {', '.join(unstated)} under {ref} is clean aggregate that "
                              "passes soil gas is not stated (Material.gas_permeable; "
                              "1303.2401)", tags, _CODE)
    if course is None:
        return _fail(_CID, f"{ref} has no {_GAS_COURSE.inches:.0f}\" gas-permeable course under it "
                           f"for {riser.tag}'s tee (1303.2401, subpart 3)", tags, _CODE)
    if not any(layer.function is LayerFunction.MEMBRANE for layer in under[:course]):
        return _fail(_CID, f"{ref} has no membrane over its gas-permeable course (subpart 2)",
                     tags, _CODE)
    if not Polygon(slab.outline).covers(Point(riser.chase_position.xy_m)):
        return _fail(_CID, f"{riser.tag} rises outside {ref}, the slab its tee is said to be under",
                     tags, _CODE)
    bottom = slab.z0_m - sum(layer.thickness.meters for layer in under[:course + 1])
    start = riser.start_elevation.meters
    if not bottom - 1e-3 <= start <= slab.z0_m + 1e-3:
        return _fail(_CID, f"{riser.tag} starts at {_ftin(start)}, outside the courses under "
                           f"{ref} ({_ftin(bottom)} to {_ftin(slab.z0_m)}) that hold its tee",
                     tags, _CODE)
    return _pass(_CID, f"{riser.tag} starts at a tee in the {under[course].thickness.inches:.0f}\" "
                       f"gas-permeable course under {ref}, below the membrane (subpart 3; its "
                       "10 ft of perforated pipe is verified in the field)", _CODE)


def interior_tile_feeders(ctx: CheckContext, sump: Sump) -> list[str]:
    """Tiled beds the sump names, under the heated slab, whose water physically reaches it.

    "Interior drain tile" is read as tile beneath the conditioned floor — the perimeter rings'
    inner halves lie in stone continuous with the slab's gas-permeable layer. Reaching the
    pit is ``drainage.tile_lead``'s test: continuous stone, or a lead that ends in it.
    """
    from shapely.geometry import Polygon

    from typehaus.checks.mep.drainage_receivers import (
        body_touches,
        lead_serves,
        receiver_footprints,
    )
    from typehaus.resolve.drainage_network import BODY_TOUCH_TOLERANCE_M, stone_bodies
    from typehaus.resolve.site_earth import heated_floor_footprint

    pit = receiver_footprints(ctx).get(sump.tag)
    heated = heated_floor_footprint(ctx.model)
    if pit is None or heated is None:
        return []
    beds = {bed.tag: bed for bed in ctx.model.footing_beddings}
    bodies = stone_bodies(ctx.model)
    out = []
    for tag in sump.inlet_refs:
        bed = beds.get(tag)
        if bed is None or not bed.drain_tile or len(bed.outline) < 3:
            continue
        if not Polygon(bed.outline).intersects(heated):
            continue
        body = bodies.get(tag, frozenset({tag}))
        if (body_touches(ctx, body, pit, BODY_TOUCH_TOLERANCE_M)
                or lead_serves(ctx, body, sump.tag, pit)):
            out.append(tag)
    return out


def _exhaust_point(model, riser: VentRun) -> tuple[tuple[float, float], float | None]:
    """The RADON pipe's own end, plan point and elevation: on a rake the bundle's other leg
    stands at another height."""
    from typehaus.resolve.vent_termination import derived_termination_elevation

    leg = radon_leg(model, riser)
    if leg is not None:
        return leg[1], leg[3]
    top = derived_termination_elevation(model, riser)
    authored = riser.roof_termination_elevation
    return _exterior_riser_point(riser), (
        top if top is not None else authored.meters if authored is not None else None)


def _opens_to_heated_space(model, opening) -> bool:
    """A window or exterior door (never a duct's hole) between outdoors and a room that is
    not unheated. One whose room is not modelled counts."""
    from typehaus.resolve.room_lookup import opening_rooms
    from typehaus.resolve.room_openings import exterior_side

    wall = model.wall(opening.host_wall)
    if opening.kind not in ("window", "door") or wall is None:
        return False
    left, right = opening_rooms(model, opening)
    # A dormer has its one room on both sides.
    dormer = opening.kind == "window" and left is not None and right is not None \
        and left.tag == right.tag
    if None not in (left, right) and not dormer and exterior_side(model, wall) is None:
        return False
    rooms = [room for room in (left, right) if room is not None]
    return not rooms or any(room.conditioned for room in rooms)


def nearest_opening_to_exhaust(model, riser: VentRun) -> tuple[str, float] | None:
    """``(tag, metres)`` of the counted opening nearest the pipe's end: a tape pulled straight
    to the nearest edge of the rough opening, its outer face included, trim left out."""
    from typehaus.resolve.geometry import wall_frame
    from typehaus.resolve.geometry_door_products import finish_faces

    (x, y), z = _exhaust_point(model, riser)
    if z is None:
        return None
    found = []
    for opening in model.openings:
        if not _opens_to_heated_space(model, opening):
            continue
        wall = model.wall(opening.host_wall)
        cx, cy = opening_center(wall, opening)
        _origin, (tx, ty), (nx, ny), _run = wall_frame(wall)
        low, high = finish_faces(wall) or (-wall.thickness_m / 2, wall.thickness_m / 2)
        aside = max(0.0, abs((x - cx) * tx + (y - cy) * ty) - opening.width_m / 2.0)
        out = (x - cx) * nx + (y - cy) * ny
        off = max(0.0, low - out, out - high)
        foot = wall.base_ref_z_m + opening.sill_m
        up = max(0.0, foot - z, z - foot - opening.height_m)
        found.append(((aside * aside + off * off + up * up) ** 0.5, opening.tag))
    return min(found)[::-1] if found else None


def _separation_findings(ctx: CheckContext, riser: VentRun) -> list[Finding]:
    """Subpart 5's 10 ft between the pipe's open end and any window or other opening into
    conditioned space.

    Only the terminus emits soil gas, so the closed riser is not measured. The distance is
    the straight line: Minnesota's text has no height allowance, and IRC Appendix AF103's
    ("less than 2 feet below the exhaust point") is not adopted here.
    """
    if not any(room.conditioned for room in ctx.model.rooms):
        return [_unknown(_CID, f"no room resolves as conditioned, so {riser.tag}'s 10 ft "
                               "separation has nothing to be measured against",
                         (riser.tag,), _CODE)]
    if _exhaust_point(ctx.model, riser)[1] is None:
        return [_unknown(_CID, f"{riser.tag} clears no derivable roof and authors no "
                               "termination elevation, so the exhaust point the 10 ft is "
                               "measured from is unknown", (riser.tag,), _CODE)]
    near = nearest_opening_to_exhaust(ctx.model, riser)
    if near is None:
        return [_pass(_CID, f"no window or exterior door opens near {riser.tag}'s exhaust",
                      _CODE)]
    tag, distance = near
    if distance + 1e-6 < MIN_OPENING_SEPARATION.meters:
        return [_fail(_CID, f"{riser.tag}'s exhaust stands {_ftin(distance)} from {tag}, "
                            "measured straight; subpart 5 requires 10' from any window or "
                            "other opening into conditioned space, however far above it",
                      (riser.tag, tag), _CODE)]
    return [_pass(_CID, f"{riser.tag}'s exhaust stands {_ftin(distance)}, measured straight, "
                        f"from the nearest window or exterior door ({tag}): 10' or more "
                        "(subpart 5)", _CODE)]
