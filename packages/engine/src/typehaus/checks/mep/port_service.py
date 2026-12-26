"""Does anything actually arrive at the ports a machine declares?

``mep.duct_connectivity`` grades duct *ends*: every run must land on something. That is one
half of the question and it is structurally blind to the other half — a machine that no run
was ever drawn to. Nothing lands on nothing, so nothing is reported. ``EQ-B-ERV`` stood in
the basement for a fortnight with four declared air ports and no duct to either manifold,
and every check in this engine passed: the runs that existed all landed correctly, and the
runs that did not exist could not be missed by a rule that iterates over runs.

This is the companion, iterating over *machines*. An :class:`~typehaus.model.types.
EquipmentType` states its ports — an ERV has four, a manifold one, a mixing box two — and a
port is a claim that something connects there. The claim is checkable: a duct of the right
system has to reach the case.

**Graded at the service level, not positionally.** A :class:`~typehaus.model.placeables.
ServicePort` carries a local ``position``, and matching a duct end against it would look
like the stronger rule. It is not: the Catlin ERV authors all four of its ports at the same
local ``(0, 0, 21.6")`` — "ports are all on top and all 6" round" — because the datasheet
gives a face, not four coordinates. A positional match against four coincident points is
vacuous, and a positional *tolerance* wide enough to be fair to that authoring is wider than
the case. So the port's station is *reported* (through ``rotate_into_plan``, the same
transform the plan symbols and the drain-drop resolver use) and the *verdict* is taken at
the service level: this machine declares supply air, and a SUPPLY run must reach it.

Two arrival strengths, in that order, and the order matters:

* a run whose **end** lands in the case. This is the ordinary connection and it is the one
  that carries information about direction: the four runs at EQ-B-ERV-MAN-EXH all end there
  and all of them are return/exhaust, which is how the check can tell that the exhaust
  manifold is carrying the *supply* manifold's type.
* failing that, a run **passing through** it — ``mep_soffit.connected``'s own principle,
  "a run *through* a machine is as plumbed as a run *into* one". This is what an exterior
  hood needs: the duct does not stop at the hood, it goes past it and out, and its end is
  graded as an outdoor termination by ``mep.duct_connectivity`` rather than as a landing.
  Ends are preferred over pass-throughs because a pass-through says nothing about which
  machine the run belongs to: two adjacent manifolds have radials crossing each other's
  footprint, and reading those as arrivals would credit each with the other's air.

The third verdict is the interesting one. When something arrives but *nothing of the
declared service* does, the answer is UNKNOWN, not FAIL: it is nearly always a **reversible
casting stated once**. EQ-T-ERV-HOOD-6 is "the same casting with the damper reversed" and
declares OUTDOOR_AIR, so the discharge hood built from it is reached by an EXHAUST run;
EQ-T-ERV-MANIFOLD-6 declares a SUPPLY_AIR trunk and is placed as an extract manifold too.
Nothing is wrong with the building in either case — what is missing is a model that can say
"this type is directional and this placement reverses it", and reporting a FAIL would be
reporting the catalog's shape rather than the house's.

**A port that IS dimensioned now gets graded where it is.** The service-level verdict above
was forced on every machine in the house by the authoring the ERV's datasheet permits, and
that is a fair reading of a port stating four coincident points — but it was also applied to
ports whose station is real, because nothing distinguished them.
:class:`~typehaus.model.placeables.PortCertainty` is that distinction. An ``EXACT`` port is
graded positionally, against the duct end that has to land on it; an ``APPROXIMATE`` one
keeps the service-level verdict and the finding SAYS the verdict is service-level, so a
reader can tell a machine that is properly connected from one that is merely fed.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.mep._format import plan_point
from typehaus.checks.mep.duct_connectivity import JOINT_TOLERANCE_M, case_height
from typehaus.checks.mep.run_ends import delta_words, end_name, end_place, reach_text
from typehaus.checks.mep.run_moves import height_from
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import AIR_SERVICE_DUCT_SYSTEM
from typehaus.quantities import M_PER_IN
from typehaus.resolve.mep_ports import _place as place_port
from typehaus.resolve.mep_soffit import segment_meets_box

if TYPE_CHECKING:
    from typehaus.model.placeables import ServicePort
    from typehaus.resolve.model import ResolvedCanvasObject

CHECK_ID = "mep.equipment_port_service"


def _case_box(footprint: Sequence[tuple[float, float]]
              ) -> tuple[tuple[float, float], tuple[float, float]]:
    """The plan bounds of a resolved footprint, widened by the joint tolerance."""
    xs = [point[0] for point in footprint]
    ys = [point[1] for point in footprint]
    return ((min(xs) - JOINT_TOLERANCE_M, max(xs) + JOINT_TOLERANCE_M),
            (min(ys) - JOINT_TOLERANCE_M, max(ys) + JOINT_TOLERANCE_M))


def _reaches_vertically(z: float | None, base_m: float, height_m: float | None) -> bool:
    """Whether an elevation is inside the case. Unknown height falls back to the plan test.

    Same band as ``mep.duct_connectivity.equipment_at_end``: ``z_m`` is the object's *base*
    — a ceiling-hung ERV at a 6'-0" mount resolves to the bottom of its case — so the band
    runs upward from it.
    """
    if z is None or height_m is None:
        return True
    return base_m - JOINT_TOLERANCE_M <= z <= base_m + height_m + JOINT_TOLERANCE_M


def _arrivals(ctx: CheckContext, obj: ResolvedCanvasObject, height_m: float | None
              ) -> tuple[dict[str, str], dict[str, str]]:
    """``(ends, pass_throughs)``: duct system value -> the tag of a run arriving that way."""
    box = _case_box(obj.footprint)
    ends: dict[str, str] = {}
    through: dict[str, str] = {}
    for duct in ctx.model.ducts:
        if len(duct.path) < 2:
            continue
        system = duct.system.value if hasattr(duct.system, "value") else str(duct.system)
        landed = False
        for index, point in ((0, duct.path[0]), (len(duct.path) - 1, duct.path[-1])):
            if not segment_meets_box(point, point, box):
                continue
            z = duct.z_m[index] if len(duct.z_m) > index else None
            if _reaches_vertically(z, obj.z_m, height_m):
                ends.setdefault(system, duct.tag)
                landed = True
                break
        if landed:
            continue
        for index in range(len(duct.path) - 1):
            if not segment_meets_box(duct.path[index], duct.path[index + 1], box):
                continue
            if len(duct.z_m) <= index + 1:
                through.setdefault(system, duct.tag)
                break
            low = min(duct.z_m[index], duct.z_m[index + 1])
            high = max(duct.z_m[index], duct.z_m[index + 1])
            if (height_m is None
                    or (low <= obj.z_m + height_m + JOINT_TOLERANCE_M
                        and high >= obj.z_m - JOINT_TOLERANCE_M)):
                through.setdefault(system, duct.tag)
                break
    return ends, through


def _port_stations(obj: ResolvedCanvasObject, ports: list[ServicePort]) -> str:
    """Where the declared ports land in plan, for the message. Never the verdict.

    They are placed with ``resolve/mep_ports``' transform off the RESOLVED placement, so
    what is printed is where the model actually thinks the collar is —
    which is exactly how a reader discovers that four of them are the same point.
    """
    seen: list[str] = []
    for port in ports:
        local = (port.position[0].meters, port.position[1].meters)
        x, y = place_port(obj, local)
        station = f"({x / M_PER_IN / 12:.2f}', {y / M_PER_IN / 12:.2f}')"
        if station not in seen:
            seen.append(station)
    return ", ".join(seen)


#: The one placement of a declared port — ``resolve/mep_ports``, which the ROUTER reads too
#: so a duct is re-routed to the same spigot this grades it against.
def _port_point(element: object, obj: ResolvedCanvasObject,
                port: ServicePort) -> tuple[float, float, float]:
    """The port's station in project coordinates, via ``resolve/mep_ports``' transform.

    Plan through the placement's rotation, z off the object's own base — which is the datum
    ``_reaches_vertically`` measures from, and the reason the z term is an addition here.
    """
    x, y = place_port(obj, (port.position[0].meters, port.position[1].meters))
    return x, y, obj.z_m + port.position[2].meters


def _lands_on(ctx: CheckContext, point: tuple[float, float, float],
              system: str) -> str | None:
    """The tag of a duct of ``system`` whose END is at ``point``, or None.

    An END, never a pass-through: an exact port is a spigot, and a duct crossing over one
    is not connected to it. The tolerance is ``JOINT_TOLERANCE_M``, the same figure
    ``mep.duct_connectivity`` joins two runs at — a port is a joint like any other.
    """
    x, y, z = point
    for duct in ctx.model.ducts:
        if len(duct.path) < 2:
            continue
        if (duct.system.value if hasattr(duct.system, "value") else str(duct.system)) != system:
            continue
        for index in (0, len(duct.path) - 1):
            px, py = duct.path[index]
            if max(abs(px - x), abs(py - y)) > JOINT_TOLERANCE_M:
                continue
            pz = duct.z_m[index] if len(duct.z_m) > index else None
            if pz is None or abs(pz - z) <= JOINT_TOLERANCE_M:
                return duct.tag
    return None


def undimensioned_ports_hint(ctx: CheckContext, point: tuple[float, float]) -> str | None:
    """What to do about two runs meeting at ``point`` when that is a machine whose type puts
    several air ports in one place; None anywhere else."""
    types = {entry.tag: entry for entry in ctx.plan.library.equipment_types}
    for obj in ctx.model.canvas_objects:
        machine = types.get(getattr(obj, "type_ref", None) or "")
        if machine is None or not obj.footprint:
            continue
        ports = [port for port in machine.ports
                 if port.service in AIR_SERVICE_DUCT_SYSTEM and not port.is_exact()]
        if len(ports) < 2 or len({port.position for port in ports}) == len(ports):
            continue
        if segment_meets_box(point, point, _case_box(obj.footprint)):
            return (f"{machine.tag} puts its {len(ports)} air ports at one place because their "
                    f"stations are not stated, so a duct may end anywhere on {obj.tag}'s case: "
                    "end each at its own spot, or give the type its data sheet's stations "
                    "(ServicePort.position with certainty=PortCertainty.EXACT)")
    return None


def _exact_findings(ctx: CheckContext, element: object, obj: ResolvedCanvasObject,
                    ports: list[ServicePort]) -> list[Finding]:
    """One finding per EXACT port: the connection is established, or it is not."""
    out: list[Finding] = []
    for port in ports:
        system = AIR_SERVICE_DUCT_SYSTEM[port.service].value
        point = _port_point(element, obj, port)
        tag = _lands_on(ctx, point, system)
        where = f"{plan_point(point)}, {height_from(ctx, obj.storey, point[2])}"
        if tag is not None:
            out.append(passed(
                CHECK_ID,
                f"{element.tag} port {port.tag} ({system}) is an exact connection: "
                f"{tag} ends on it at {where}", (element.tag, port.tag)))
        else:
            near, reach = _nearest_end(ctx, point, system, f"{element.tag}'s port {port.tag}")
            out.append(failed(
                CHECK_ID,
                f"{element.tag} port {port.tag} is a DIMENSIONED {system} port at {where} "
                f"and no {system} run ends there (within "
                f"{JOINT_TOLERANCE_M / M_PER_IN:.2f}\"). The port states its own station, "
                f"so this is a gap in the ductwork rather than a limit of the reading. {near}",
                (element.tag, port.tag), fix=reach or None))
    return out


def _nearest_end(ctx: CheckContext, point: tuple[float, float, float], system: str,
                 what: str) -> tuple[str, str]:
    """``(which end of this system is nearest and which way the port is, the move)``. An end
    already on another stated port is that port's, and is not offered."""
    from typehaus.resolve.mep_ports import placed_ports

    taken = [port.point for port in placed_ports(ctx.model) if port.exact]
    ends = [(math.dist((*duct.path[i], duct.z_m[i]), point), duct.tag, i, duct)
            for duct in ctx.model.ducts
            if len(duct.path) >= 2 and len(duct.z_m) == len(duct.path)
            and getattr(duct.system, "value", duct.system) == system
            for i in (0, len(duct.path) - 1)
            if not any(math.dist((*duct.path[i], duct.z_m[i]), at) <= JOINT_TOLERANCE_M
                       for at in taken)]
    if not ends:
        return f"No {system} run has an end free to take to it", ""
    _away, _tag, index, duct = min(ends, key=lambda end: end[:3])
    here = (*duct.path[index], duct.z_m[index])
    return (f"The nearest is {end_name(ctx, duct, index)} at {end_place(ctx, duct, index)}: "
            f"{what} is {delta_words(here, point)} of it",
            reach_text(ctx, "duct", duct, index, point, what))


@check(Tier.INTEGRITY, CHECK_ID)
def equipment_port_service(ctx: CheckContext) -> list[Finding]:
    """Every air port a machine declares is reached by a duct of that port's system."""
    types = {entry.tag: entry for entry in ctx.plan.library.equipment_types}
    objects = {obj.tag: obj for obj in ctx.model.canvas_objects}
    out: list[Finding] = []
    for element in ctx.plan.all_elements():
        if element.element_kind != "Equipment":
            continue
        machine_type = types.get(getattr(element, "type_ref", None) or "")
        obj = objects.get(element.tag)
        if machine_type is None or obj is None or not obj.footprint:
            continue
        ports = [port for port in machine_type.ports
                 if port.service in AIR_SERVICE_DUCT_SYSTEM]
        if not ports:
            continue
        exact = [port for port in ports if port.is_exact()]
        if exact:
            out.extend(_exact_findings(ctx, element, obj, exact))
        ports = [port for port in ports if not port.is_exact()]
        if not ports:
            continue
        wanted = {AIR_SERVICE_DUCT_SYSTEM[port.service].value for port in ports}
        height_m = case_height(ctx, obj.type_ref)
        ends, through = _arrivals(ctx, obj, height_m)
        arrived = ends or through
        how = "ends in" if ends else "passes through"
        stations = _port_stations(obj, ports)
        names = ", ".join(sorted(wanted))
        if not arrived:
            box = _case_box(obj.footprint)
            near, reach = "", ""
            if len(wanted) == 1:  # with more, which run belongs here is not known
                centre = [(low + high) / 2.0 for low, high in box]
                near, reach = _nearest_end(
                    ctx, (*centre, obj.z_m + (height_m or 0.0) / 2.0), next(iter(wanted)),
                    f"{element.tag}'s case")
                near = f". {near}"
            out.append(failed(
                CHECK_ID,
                f"{element.tag} declares {len(ports)} air port(s) — {names} — at {stations}, "
                "and no duct run of any system reaches its case: nothing was ever drawn to "
                "this machine, which no rule that iterates over duct ends can notice"
                f"{near}", (element.tag,), fix=reach or None))
            continue
        matched = sorted(wanted & set(arrived))
        if matched:
            served = ", ".join(f"{system} via {arrived[system]}" for system in matched)
            missing = sorted(wanted - set(arrived))
            note = ("" if not missing else
                    f"; no run arrives for {', '.join(missing)}, which "
                    f"{machine_type.tag} also declares")
            out.append(passed(
                CHECK_ID,
                f"{element.tag}'s declared air service is served: {served} "
                f"({how} the case){note}. The port(s) state no dimensioned station "
                "(certainty=approximate), so this is a service-level verdict: air reaches "
                "the machine, and no exact connection is established",
                (element.tag,)))
            continue
        out.append(unknown(
            CHECK_ID,
            f"{element.tag} declares {names} (per {machine_type.tag}) but the run(s) that "
            f"reach its case carry "
            f"{', '.join(f'{system} ({tag})' for system, tag in sorted(arrived.items()))}: "
            "the type is a reversible casting stated in one direction and placed in the "
            "other, and this model has no way to say so — the ports are a product fact, the "
            "placement is a house fact, and nothing reconciles them",
            (element.tag,)))
    if not out:
        return [not_applicable(
            CHECK_ID,
            "no placed Equipment names an EquipmentType declaring a supply, return, "
            "exhaust or outdoor-air ServicePort, so there is no port to serve", ())]
    return out
