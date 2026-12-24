"""Lighting checks — controls, location listings, and 24V run supplies.

Advisory, like the rest of the electrical family: none of these blocks a build. They
answer the three questions a lighting plan is reviewed for that the panel schedule cannot
— can you turn it off, is it listed for where it hangs, and is the driver big enough.

Kept out of ``checks/mep/electrical.py`` so that file stays about power distribution; the
two share nothing but the ``ElectricalDevice`` element kind.
"""

from __future__ import annotations

from typehaus.checks._authoring import advisory
from typehaus.checks._authoring import not_applicable as _na
from typehaus.checks._authoring import passed as _pass
from typehaus.checks._authoring import unknown as _unknown
from typehaus.checks.mep.low_voltage_listing import listing_rows
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result
from typehaus.model.electrical import luminaire_types
from typehaus.model.enums import Occupancy
from typehaus.model.nec import NEC
from typehaus.resolve.placeables import placed_xy
from typehaus.resolve.room_lookup import axis_ring
from typehaus.takeoff.lighting_supplies import (
    PSU_SIZING_FACTOR,
    effective_lighting_circuit,
    electrical_devices,
    rated_output_w,
    supply_demands,
)


# WARN severity + FAIL result, deliberately: the permit integrity gate only blocks on ERROR
# severity, and this finding is advisory, not a hard blocker.
def _warn_fail(cid: str, msg: str, tags: tuple[str, ...]) -> Finding:
    return advisory(cid, msg, tags, Result.FAIL)


def _lit_elements(ctx: CheckContext) -> list[tuple[object, str]]:
    """Every authored luminaire and light run, paired with the storey it sits on."""
    out: list[tuple[object, str]] = []
    for storey in ctx.plan.storeys:
        for element in ctx.plan.storey_elements(storey.tag):
            kind = element.element_kind
            if kind == "LightRun" or (kind == "ElectricalDevice"
                  and getattr(element.kind, "value", None) == "light"):
                out.append((element, storey.tag))
    return out


@check(Tier.ADVISORY, "electrical.lighting_controls")
def lighting_controls(ctx: CheckContext) -> list[Finding]:
    """Every luminaire names a switch that exists, or carries one on the fixture.

    ``controlled_by`` is authored on the *load*, so this is the one place the switch legs
    are reconciled: a named tag that resolves to nothing is a fixture nobody can turn off,
    and a tag that resolves to something which is not a switch is a wiring error drawn as
    a fact. A fixture whose type sets ``integral_switch`` names none by design and is
    exempt — there is no wall device to point at.

    The cross-circuit case is reported separately and is not the same defect: a switch and
    the fixture it controls naming different branches. Where both circuits reach the one
    switch's yoke, NEC 210.7 wants a simultaneous disconnect at the panel (a box shared by
    two circuits on separate devices is not 210.7's case). Worth seeing; not a failure.
    """
    cid = "electrical.lighting_controls"
    lit = _lit_elements(ctx)
    if not lit:
        return [_unknown(cid, "no luminaires modeled")]

    types = luminaire_types(ctx.plan.library)
    switches = {element.tag: element for storey in ctx.plan.storeys
                for element in ctx.plan.storey_elements(storey.tag)
                if element.element_kind == "ElectricalDevice"
                and getattr(element.kind, "value", None) == "switch"}
    devices = electrical_devices(ctx.model)

    out: list[Finding] = []
    controlled = 0
    for element, _storey in lit:
        product = types.get(getattr(element, "type_ref", "") or "")
        names = tuple(getattr(element, "controlled_by", ()) or ())
        if not names:
            if product is not None and getattr(product, "integral_switch", False):
                continue  # switched at the fixture; nothing to reconcile
            out.append(_warn_fail(
                cid, "luminaire " + element.tag + " names no switch and its type carries "
                     "no integral switch", (element.tag,)))
            continue
        missing = [name for name in names if name not in switches]
        if missing:
            out.append(_warn_fail(
                cid, "luminaire " + element.tag + " is controlled by "
                     + ", ".join(sorted(missing)) + ", which is not a switch in this plan",
                (element.tag,)))
            continue
        controlled += 1
        circuit = effective_lighting_circuit(element, devices)
        if circuit is None:
            continue  # a missing supply's branch is checked by the supply checks
        crossed = sorted({name for name in names
                          if switches[name].circuit not in (None, circuit)})
        if crossed:
            out.append(_warn_fail(
                cid, "luminaire " + element.tag + " on " + circuit + " is switched by "
                     + ", ".join(crossed) + " on another circuit — if both circuits "
                     "reach that switch's yoke, NEC " + NEC.MULTIWIRE_DISCONNECT
                     + " wants a simultaneous disconnect where they originate",
                (element.tag,) + tuple(crossed)))
    if not out:
        out.append(_pass(cid, str(controlled) + " luminaires resolve every switch they name"))
    return out


@check(Tier.ADVISORY, "electrical.wet_location")
def wet_location(ctx: CheckContext) -> list[Finding]:
    """A luminaire in a bathroom or outdoors has to be listed for the wet it will meet.

    Two populations, one rule. A fixture in a ``BATHROOM`` room is in a damp location at
    minimum (NEC 410.10(D) puts anything in the tub/shower zone in a wet one, and this
    model does not carry that zone, so damp is the floor and wet is what the bath cans are
    specified as anyway). A luminaire that stands inside no room at all is outside the
    modeled envelope — the porch fan is the case — and unlisted there it fails outright.

    "Exterior" is decided geometrically, not by a blank ``room`` field: an unlabeled
    fixture sitting squarely in a bedroom is a missing label, and calling it outdoors
    would turn a data gap into a code finding about the wrong thing.
    """
    cid = "electrical.wet_location"
    types = luminaire_types(ctx.plan.library)
    if not types:
        return [_unknown(cid, "no luminaire types in the library")]

    bathrooms = {room.tag for storey in ctx.plan.storeys
                 for room in ctx.plan.storey_elements(storey.tag)
                 if room.element_kind == "Room" and room.occupancy is Occupancy.BATHROOM}

    out: list[Finding] = []
    checked = 0
    for element, storey_tag in _lit_elements(ctx):
        product = types.get(getattr(element, "type_ref", "") or "")
        if product is None:
            continue
        room = getattr(element, "room", None)
        if room in bathrooms:
            where = "bathroom " + str(room)
        elif room is None and _stands_outside_every_room(ctx, element, storey_tag):
            where = "no modeled room (exterior)"
        else:
            continue
        checked += 1
        if product.damp_rated or product.wet_rated:
            continue
        out.append(_warn_fail(
            cid, "luminaire " + element.tag + " in " + where + " uses " + product.tag
                 + ", which is neither damp nor wet rated", (element.tag,)))
    if not checked:
        return [_unknown(cid, "no bathroom or exterior luminaires modeled")]
    if not out:
        out.append(_pass(cid, str(checked) + " bathroom/exterior luminaires are damp or "
                              "wet rated"))
    return out


# The warmest colour temperature a dark-sky exterior fixture may run: IDA/IES guidance
# (and MN's own outdoor-lighting statute for state-funded fixtures) draws the line at
# 3000K, above which the blue content scatters into skyglow out of proportion to the lumens.
DARK_SKY_MAX_CCT_K = 3000


@check(Tier.ADVISORY, "advisory.dark_sky_lighting")
def dark_sky_lighting(ctx: CheckContext) -> list[Finding]:
    """Every exterior luminaire is full cutoff and warm — the two dark-sky levers.

    The same population ``electrical.wet_location`` calls exterior, found the same way:
    a luminaire standing inside no modeled room, decided geometrically rather than by a
    blank ``room`` field. Two gradings per fixture: ``full_cutoff`` on the type (the
    housing emits nothing above the horizontal) and ``cct_k <= 3000`` (warmer light
    scatters less into skyglow and bothers fewer of the neighbours it falls on).

    Ceiling-hung exterior fixtures — the porch fan under the balcony deck is the case —
    are exempt from the cutoff grading: the structure they hang beneath is the shield,
    and no fan light kit carries a cutoff listing. Their CCT still counts; skyglow is not
    the only thing warm light is for.

    A coloured source grades its white channel (``cct_k``); a tunable one its warm end, the
    setting it is left at overnight (→ ``_graded_cct``).
    """
    cid = "advisory.dark_sky_lighting"
    types = luminaire_types(ctx.plan.library)
    if not types:
        return [_unknown(cid, "no luminaire types in the library")]

    out: list[Finding] = []
    checked = 0
    for element, storey_tag in _lit_elements(ctx):
        product = types.get(getattr(element, "type_ref", "") or "")
        if product is None:
            continue
        if getattr(element, "room", None) is not None:
            continue
        if not _stands_outside_every_room(ctx, element, storey_tag):
            continue
        checked += 1
        mount = getattr(element, "mount", None)
        under_cover = (mount is not None
                       and getattr(mount.kind, "value", None) == "ceiling")
        if not under_cover and not getattr(product, "full_cutoff", False):
            out.append(_warn_fail(
                cid, "exterior luminaire " + element.tag + " uses " + product.tag
                     + ", which is not a full-cutoff fixture — it spills light above "
                     "the horizontal", (element.tag,)))
        cct, basis = _graded_cct(product)
        if cct is None:
            out.append(_unknown(
                cid, "exterior luminaire " + element.tag + "'s type " + product.tag
                     + " states no colour temperature, so the "
                     + str(DARK_SKY_MAX_CCT_K) + "K ceiling cannot be checked",
                (element.tag,)))
        elif cct > DARK_SKY_MAX_CCT_K:
            out.append(_warn_fail(
                cid, "exterior luminaire " + element.tag + " runs at " + str(cct)
                     + "K" + basis + ", over the " + str(DARK_SKY_MAX_CCT_K) + "K dark-sky ceiling",
                (element.tag,)))
    if not checked:
        return [_unknown(cid, "no exterior luminaires modeled")]
    if not out:
        out.append(_pass(cid, str(checked) + " exterior luminaires are full cutoff (or "
                              "shielded by the ceiling they hang under) and <= "
                              + str(DARK_SKY_MAX_CCT_K) + "K"))
    return out


def _graded_cct(product) -> tuple[int | None, str]:
    """``(kelvin dark-sky grades, a phrase naming which)`` — tunable: its low end."""
    mode = getattr(product, "color_mode", "fixed")
    span = getattr(product, "cct_range_k", None)
    if mode == "tunable" and span is not None:
        return span[0], " (tunable low end)"
    if mode in ("rgb", "rgbw", "rgbcct"):
        return getattr(product, "cct_k", None), " (white channel)"
    return getattr(product, "cct_k", None), ""


def _stands_outside_every_room(ctx: CheckContext, element: object, storey_tag: str) -> bool:
    """Whether the element's plan point falls in no room's clear face on its storey.

    A ``LightRun`` has a path rather than a point; its first vertex answers the same
    question, since a run that starts outdoors is an exterior run.
    """
    from shapely.geometry import Point, Polygon

    xy = placed_xy(ctx.model, element)
    if xy is not None:
        point = Point(xy)
    else:
        path = getattr(element, "path", ())
        if not path:
            return False
        point = Point(path[0].xy_m)
    rings = [axis_ring(room) for room in ctx.model.rooms
             if room.storey == storey_tag and len(axis_ring(room)) >= 3]
    return not any(Polygon(ring).buffer(0).contains(point) for ring in rings)


@check(Tier.ADVISORY, "electrical.light_run_psu")
def light_run_psu(ctx: CheckContext) -> list[Finding]:
    """Every low-voltage run names a supply that exists and is big enough to drive it.

    A 24V run carries no branch circuit — its PSU does — so an unresolvable ``psu_ref`` is
    not a naming slip, it is a fixture with no source. Where several runs share one supply
    their loads are summed before it is sized, because that is what the supply sees.
    Article 411's listing rows follow (``low_voltage_listing``).
    """
    cid = "electrical.light_run_psu"
    runs = ctx.model.light_runs
    if not runs:
        return [_na(cid, "no light run in this building")]

    types = {product.tag: product for product in ctx.plan.library.electrical_device_types}
    devices = {element.tag: element for storey in ctx.plan.storeys
               for element in ctx.plan.storey_elements(storey.tag)
               if element.element_kind == "ElectricalDevice"}

    out: list[Finding] = []
    demand_by_psu = supply_demands(ctx.model)
    for run in runs:
        product = types.get(run.type_ref)
        line_voltage = getattr(product, "voltage", 120) if product is not None else 120
        if run.psu_ref is None:
            if line_voltage != 120:
                out.append(_warn_fail(
                    cid, "light run " + run.tag + " is " + str(line_voltage)
                         + "V and names no supply", (run.tag,)))
            continue
        if run.psu_ref not in devices:
            out.append(_warn_fail(
                cid, "light run " + run.tag + " names supply " + run.psu_ref
                     + ", which is not a device in this plan", (run.tag,)))
            continue

    for psu_tag in sorted(demand_by_psu):
        if psu_tag not in devices:
            continue
        required = demand_by_psu[psu_tag] * PSU_SIZING_FACTOR
        rating = rated_output_w(types.get(devices[psu_tag].type_ref or ""))
        if rating is None:
            out.append(_unknown(cid, "supply " + psu_tag + " states no rating, so the "
                                     + f"{required:.0f}" + " W it has to carry "
                                     "cannot be checked", (psu_tag,)))
            continue
        if rating + 1e-6 < required:
            out.append(_warn_fail(
                cid, "supply " + psu_tag + " is rated " + f"{rating:.0f}"
                     + " W but drives " + f"{demand_by_psu[psu_tag]:.0f}"
                     + " W of lighting, which needs " + f"{required:.0f}"
                     + " W at the 125% continuous factor", (psu_tag,)))
    if not out:
        out.append(_pass(cid, str(len(runs)) + " light runs resolve to a supply sized for "
                              "125% of the tape they drive"))
    return out + listing_rows(cid, ctx, devices, types)
