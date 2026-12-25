"""Where a balanced ventilator's outdoor-side hoods may be.

An ERV with no intake and no discharge is not modeled, and until ``Service`` learned to
spell ``OUTDOOR_AIR``/``EXHAUST_AIR`` the Catlin ERV had neither — the plan said so in a
comment. Once the two runs exist, they are the pieces of the ventilation system most easily
got wrong, because every failure is a *relationship* rather than a property of the run:

* an intake within ten feet of a discharge short-circuits the machine — it recovers heat
  from air it just threw away, and it re-inhales whatever it just exhausted
  (IMC 501.3.1 item 3, ASHRAE 62.2-2019 §6.8);
* an intake within ten feet of a plumbing vent and not three feet below it (IMC 401.4), or
  within three feet of a dryer exhaust, draws sewer gas and lint into every room the supply
  side feeds;
* a hood set low on a rim band spends February under a drift, and a blocked intake stops
  the whole balanced system rather than half of it.

* an intake within ten feet of a lot line or another building's wall on the lot, or an
  exhaust within three feet of a lot line (IMC 401.4 item 1, 501.3.1 item 3; Minn. R. 1346
  adopts the IMC). The lot-line half is its own check, ``mep.erv_terminal_lot_lines``, so a
  house can carry a placeholder parcel apart from the building clearance.

  Paraphrase, read on UpCodes: 401.4 item 1 puts every air-intake opening at least 10 ft
  from lot lines and from buildings on the same lot (to the street centreline where it
  fronts a street); item 3 wants intakes 3 ft below any contaminant within 10 ft; 501.3.1
  item 3 puts environmental-air exhaust 3 ft from property lines and operable openings
  and 10 ft from mechanical intakes (the operable-opening half is
  ``erv_exhaust_openings``). No exception is stated. Read here: a "building" is an
  enclosed structure, i.e. its walls bound a room (a canopy, screen, bridge landing or open
  court is not one); the distance to it is plan (horizontal), the conservative reading,
  since item 1 does not say "horizontally" but gives no credit for height either.

Each is a distance the model can measure and nobody can eyeball off a plan. What the model
cannot do is *place* them — that is a facade decision
(``houses/catlin/guide/ventilation.md``, ERV outdoor hoods) —
so this grades a placement rather than proposing one.
"""

from __future__ import annotations

import math

from typehaus.checks._authoring import defect, failed, not_applicable, passed, unknown
from typehaus.checks.mep.erv_exhaust_openings import exhaust_opening_clearances
from typehaus.checks.mep.makeup_openings import makeup_ducts
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.jurisdictions.books import IMC
from typehaus.model.enums import DuctSystem, EquipmentKind
from typehaus.resolve.room_lookup import axis_polygon, axis_ring
from typehaus.resolve.site_surface import ground_surface

#: IMC 501.3.1 item 3 / ASHRAE 62.2-2019 §6.8: an outdoor-air intake stands at least 10 ft from
#: any exhaust outlet. A manufacturer's manual may allow less for its own balanced pair —
#: Broan's does — but the manual governs only the pair it ships, and the code figure is
#: what an inspector reads, so the code figure is the one graded here.
_INTAKE_TO_EXHAUST_FT = 10.0
#: IMC 401.4: intake to a plumbing vent terminal, unless it stands this far below the vent.
_INTAKE_TO_VENT_FT, _INTAKE_BELOW_VENT_FT = 10.0, 3.0
#: ASHRAE 62.2 §6.8: intake to a dryer exhaust (the IMC states no figure).
_INTAKE_TO_DRYER_FT = 3.0
#: Height above finished grade an intake hood needs to stay clear of drifted snow. Judgment
#: with a stated basis, in the same spirit as ``structural.snow``'s slide reach: there is no
#: authored snow depth in the model and none is published as a design value the way ground
#: *load* is, so this is the 24" the manufacturers' cold-climate literature asks for on top
#: of a foot of drift. An intake below it is graded advisory, never a hard FAIL — the number
#: is a rule of thumb and says so.
_HOOD_ABOVE_GRADE_FT = 3.0
#: IMC 401.4 item 1: intake to a lot line or another building on the same lot.
_INTAKE_TO_LOT_FT = 10.0
#: IMC 501.3.1 item 3: environmental-air exhaust to a property line.
_EXHAUST_TO_LOT_FT = 3.0


def _outdoor_end(duct) -> tuple[float, float, float] | None:
    """The run's outdoor end as ``(x, y, z)``, or None if it has no elevations to read.

    The *last* vertex by authoring order: an outdoor-air run is authored inward from its
    hood and an exhaust run outward to it, which is the direction the air goes and the
    direction a plan reader traces. The pairing is made explicit by the caller, which asks
    each system for the end it cares about rather than guessing from geometry.
    """
    if not duct.z_m or len(duct.z_m) != len(duct.path):
        return None
    return (duct.path[-1][0], duct.path[-1][1], duct.z_m[-1])


def _first_end(duct) -> tuple[float, float, float] | None:
    if not duct.z_m or len(duct.z_m) != len(duct.path):
        return None
    return (duct.path[0][0], duct.path[0][1], duct.z_m[0])


def _feet(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return math.dist(a, b) / 0.3048


def _plumbing_vent_terminals(ctx: CheckContext) -> list[tuple[str, tuple[float, float, float]]]:
    """Every plumbing/radon vent terminal, as ``(tag, point)`` in the project frame."""
    from typehaus.model.mep import VentRun
    from typehaus.resolve.vent_termination import (
        derived_termination_elevation,
        exterior_riser_point,
    )

    out: list[tuple[str, tuple[float, float, float]]] = []
    for element in ctx.plan.all_elements():
        if not isinstance(element, VentRun):
            continue
        x, y = exterior_riser_point(element)
        z = derived_termination_elevation(ctx.model, element)
        if z is None:
            stated = element.roof_termination_elevation
            if stated is None:
                continue
            z = stated.meters
        out.append((element.tag, (x, y, z)))
    return out


def _ends_outdoors(ctx: CheckContext, duct) -> bool:
    """Whether the run's last vertex lands outside every resolved room's clear face.

    This is what separates the ERV's discharge from the house's other EXHAUST runs, and it
    is a fact about the geometry rather than a naming convention: a bath extract ends at the
    machine, in a room; the stale-air leg ends in the open air. The same probe
    ``code.M1502_dryer_exhaust`` uses for IMC 504.4, for the same reason.
    """
    from shapely.geometry import Point

    if not duct.path:
        return False
    probe = Point(duct.path[-1])
    for room in ctx.model.rooms:
        if len(axis_ring(room)) >= 3 and axis_polygon(room).covers(probe):
            return False
    return True


def _lot_edges(ctx: CheckContext) -> list | None:
    """The parcel ring's edges as lines, or None where no ring is modelled."""
    from shapely.geometry import LineString

    ring = [p.xy_m for p in ctx.plan.project.site.parcel]
    if len(ring) < 3:
        return None
    return [LineString([ring[i], ring[(i + 1) % len(ring)]]) for i in range(len(ring))]


def _enclosing_walls(ctx: CheckContext, storey: str) -> list[tuple[str, object]]:
    """``(building tag, wall)`` for each wall of another building that bounds a room.

    "Building" is read as an enclosed structure: a wall counts when its axis lies on the
    axis cell of a resolved room on its own storey. Canopies, screens, bridge landings and
    open courts bound no room, so they are not buildings. The run's own building and
    sitework are out. Ownership is the storey's authored building, never a tag prefix.
    """
    from shapely.geometry import LineString

    plan = ctx.plan
    skip = {plan.building_of(storey)} | {b.tag for b in plan.buildings()
                                         if b.kind == "sitework"}
    cells: dict[str, list] = {}
    for room in ctx.model.rooms:
        if len(axis_ring(room)) >= 3:
            cells.setdefault(room.storey, []).append(axis_polygon(room).boundary)
    out: list[tuple[str, object]] = []
    for wall in ctx.model.walls:
        tag = plan.building_of(wall.storey)
        if tag in skip:
            continue
        axis = LineString(wall.axis)
        if any(axis.distance(edge) < 0.05 for edge in cells.get(wall.storey, ())):
            out.append((tag, wall))
    return out


def _distance_to_wall_ft(point: tuple[float, float, float], wall) -> float | None:
    """Plan feet from ``point`` to the wall's footprint (all layers, so cladding counts)."""
    from shapely.geometry import Point, Polygon

    from typehaus.resolve.overlay import union_all

    bodies = [Polygon(layer.polygon) for layer in wall.body_layers() if len(layer.polygon) >= 3]
    if not bodies:
        return None
    return Point(point[:2]).distance(union_all(bodies)) / 0.3048


def _dryer_terminations(ctx: CheckContext) -> list[tuple[str, tuple[float, float, float]]]:
    out: list[tuple[str, tuple[float, float, float]]] = []
    for duct in ctx.model.ducts:
        if duct.system != DuctSystem.DRYER.value:
            continue
        end = _outdoor_end(duct)
        if end is not None:
            out.append((duct.tag, end))
    return out


def _intake_site_clearances(intake, hood, neighbours) -> list[Finding]:
    """IMC 401.4 item 1: the hood to each other building wall, in plan."""
    cid, code = "mep.erv_outdoor_terminals", "IMC 401.4"
    out: list[Finding] = []
    nearest: dict[str, float] = {}
    for tag, wall in neighbours:
        feet = _distance_to_wall_ft(hood, wall)
        if feet is not None and feet < nearest.get(tag, math.inf):
            nearest[tag] = feet
    for tag, feet in nearest.items():
        if feet < _INTAKE_TO_LOT_FT - 1e-6:
            out.append(failed(
                cid, f"{intake.tag}'s intake hood stands {feet:.1f}' from the {tag} "
                     f"building's wall on the same lot; IMC 401.4 item 1 wants "
                     f"{_INTAKE_TO_LOT_FT:.0f}'",
                (intake.tag,), code=code,
                fix="re-site the hood to a face 10' clear of every other building wall"))
        else:
            out.append(passed(cid, f"{intake.tag}'s intake stands {feet:.1f}' from the "
                                   f"{tag} building's wall (>= {_INTAKE_TO_LOT_FT:.0f}')",
                              (), code=code))
    return out


@check(Tier.CODE, "mep.erv_outdoor_terminals", requires=IMC)
def erv_outdoor_terminals(ctx: CheckContext) -> list[Finding]:
    """Intake/exhaust and contaminant separation, building clearance, snow."""
    cid = "mep.erv_outdoor_terminals"
    intakes = [d for d in ctx.model.ducts if d.system == DuctSystem.OUTDOOR_AIR.value]
    # A makeup-air opening's hood keeps the same clearances, and is no ventilator's intake.
    makeup = makeup_ducts(ctx)
    out: list[Finding] = []
    if all(d.tag in makeup for d in intakes):
        # Two different sentences hide behind "no outdoor-air run". A house that places no
        # balanced ventilator at all has nothing for IMC 401.4 to govern — N/A, and the
        # permit line can gate on it. A house that places an ERV and then models no intake
        # duct has a real hole in its model, and that stays UNKNOWN.
        ventilators = [element for element in ctx.plan.all_elements()
                       if element.element_kind == "Equipment"
                       and getattr(element, "kind", None) is EquipmentKind.ERV]
        if not ventilators and not intakes:
            return [not_applicable(cid, "this house places no balanced ventilator, so "
                                        "there is no ERV intake or exhaust hood for "
                                        "IMC 401.4 to locate", (), code="IMC 401.4")]
        if ventilators:
            out.append(unknown(
                cid, f"{ventilators[0].tag} is placed but no DuctSystem.OUTDOOR_AIR "
                     f"run is modeled, so there is no intake hood to locate",
                tuple(v.tag for v in ventilators), code="IMC 401.4"))
    # Finished grade where the hood stands: the ground may fall from the building to it.
    ground = ground_surface(ctx.model) if ctx.plan.project.site.grade is not None else None
    discharges = [d for d in ctx.model.ducts
                  if d.system == DuctSystem.EXHAUST.value and _ends_outdoors(ctx, d)]
    vents, dryers = _plumbing_vent_terminals(ctx), _dryer_terminations(ctx)

    height_rule = ctx.profile.rules.intake_height or "good practice; no section states a height"
    for intake in intakes:
        neighbours = _enclosing_walls(ctx, intake.storey)
        # An outdoor-air run is authored from its hood inward, so the hood is vertex 0.
        hood = _first_end(intake)
        if hood is None:
            out.append(unknown(cid, f"outdoor-air run {intake.tag} carries no elevations, "
                                    "so its hood cannot be located", (intake.tag,),
                               code="IMC 401.4"))
            continue
        for discharge in discharges:
            other = _outdoor_end(discharge)
            if other is None:
                continue
            separation = _feet(hood, other)
            if separation < _INTAKE_TO_EXHAUST_FT - 1e-6:
                out.append(failed(
                    cid, f"{intake.tag}'s intake hood stands {separation:.1f}' from "
                         f"{discharge.tag}'s discharge; IMC 501.3.1 / ASHRAE 62.2 §6.8 "
                         f"want {_INTAKE_TO_EXHAUST_FT:.0f}' — the machine re-inhales what "
                         "it just threw away",
                    (intake.tag, discharge.tag), code="IMC 501.3.1",
                    fix="move one hood along the facade, or carry both to the gable where "
                        "the separation is trivially made"))
            else:
                out.append(passed(
                    cid, f"{intake.tag}'s intake stands {separation:.1f}' from "
                         f"{discharge.tag}'s discharge (>= {_INTAKE_TO_EXHAUST_FT:.0f}')",
                    (), code="IMC 501.3.1"))
        for tag, point in vents:
            separation, below = _feet(hood, point), (point[2] - hood[2]) / 0.3048
            if (separation < _INTAKE_TO_VENT_FT - 1e-6
                    and below < _INTAKE_BELOW_VENT_FT - 1e-6):
                out.append(failed(
                    cid, f"{intake.tag}'s intake hood stands {separation:.1f}' from plumbing "
                         f"vent {tag}; IMC 401.4 wants {_INTAKE_TO_VENT_FT:.0f}', or the "
                         f"intake {_INTAKE_BELOW_VENT_FT:.0f}' below it",
                    (intake.tag, tag), code="IMC 401.4"))
        for tag, point in dryers:
            separation = _feet(hood, point)
            if separation < _INTAKE_TO_DRYER_FT - 1e-6:
                out.append(failed(
                    cid, f"{intake.tag}'s intake hood stands {separation:.1f}' from dryer "
                         f"exhaust {tag}; {_INTAKE_TO_DRYER_FT:.0f}' is the minimum",
                    (intake.tag, tag), code="ASHRAE 62.2 §6.8"))
        out.extend(_intake_site_clearances(intake, hood, neighbours))
        if ground is None:
            out.append(unknown(cid, f"the site states no grade, so {intake.tag}'s hood "
                                    "height above it cannot be graded", (intake.tag,),
                               code=height_rule))
            continue
        above_ft = (hood[2] - ground.z_at(hood[0], hood[1])) / 0.3048
        if above_ft < _HOOD_ABOVE_GRADE_FT - 1e-6:
            out.append(defect(
                cid, f"{intake.tag}'s intake hood sits {above_ft * 12:.0f}\" above grade; "
                     f"{_HOOD_ABOVE_GRADE_FT * 12:.0f}\" is the cold-climate rule of thumb "
                     "for clearing drifted snow, and a blocked intake stops "
                     + ("the makeup air" if intake.tag in makeup else "the whole balanced system"),
                (intake.tag,), code=height_rule,
                fix="raise the hood to the storey above, or carry the run to a gable"))
        else:
            out.append(passed(
                cid, f"{intake.tag}'s intake hood sits {above_ft * 12:.0f}\" above grade "
                     f"(>= {_HOOD_ABOVE_GRADE_FT * 12:.0f}\")", (), code=height_rule))
    out.extend(exhaust_opening_clearances(ctx, discharges, _outdoor_end))
    return out




@check(Tier.CODE, "mep.erv_terminal_lot_lines", requires=IMC)
def erv_terminal_lot_lines(ctx: CheckContext) -> list[Finding]:
    """IMC 401.4 item 1 (intake 10 ft) and 501.3.1 item 3 (discharge 3 ft) to a lot line.

    Its own check id so a house whose parcel is a placeholder can suppress it per run
    (``mep.erv_terminal_lot_lines:DU-ERV-OA``) without touching the building clearance.
    Plan distance from the hood vertex to the parcel ring; no ring is UNKNOWN. N/A only
    where the house has neither an outdoor-air nor an outdoor exhaust run.
    """
    from shapely.geometry import Point

    cid = "mep.erv_terminal_lot_lines"
    runs = [(d, _INTAKE_TO_LOT_FT, "IMC 401.4", "intake", _first_end(d))
            for d in ctx.model.ducts if d.system == DuctSystem.OUTDOOR_AIR.value]
    runs += [(d, _EXHAUST_TO_LOT_FT, "IMC 501.3.1", "discharge", _outdoor_end(d))
             for d in ctx.model.ducts
             if d.system == DuctSystem.EXHAUST.value and _ends_outdoors(ctx, d)]
    if not runs:
        return [not_applicable(cid, "this house has no outdoor-air intake or outdoor "
                                    "exhaust hood to measure to a lot line", (),
                               code="IMC 401.4")]
    edges = _lot_edges(ctx)
    out: list[Finding] = []
    for duct, need_ft, code, role, end in runs:
        if end is None:
            continue
        if edges is None:
            out.append(unknown(cid, f"the site models no parcel ring, so {duct.tag}'s {role} "
                                    "cannot be measured to a lot line", (duct.tag,),
                               code=code))
            continue
        feet = min(Point(end[:2]).distance(e) for e in edges) / 0.3048
        if feet < need_ft - 1e-6:
            out.append(failed(
                cid, f"{duct.tag}'s {role} stands {feet:.1f}' from a lot line; {code} wants "
                     f"{need_ft:.0f}'", (duct.tag,), code=code,
                fix="re-site the hood, or confirm the parcel against a survey"))
        else:
            out.append(passed(cid, f"{duct.tag}'s {role} stands {feet:.1f}' from the nearest "
                                   f"lot line (>= {need_ft:.0f}')", (), code=code))
    return out
