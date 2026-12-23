"""Placeable bodies join the collision set: what a machine shares volume with, and what it
stands on.

* ``structural.placeable_interference`` — an Equipment body (``resolve/placeable_bodies``)
  entering a hard obstacle (``SolidCategory.collision == "hard"``: walls, decks, pours,
  beams, posts, runs, soffits, other bodies). WARN severity, FAIL result. Touching is not
  entering: the body is shrunk by 1/4" first. The only other pardon is a **relation** — the
  host wall, the ``soffit_ref``, a ``Connector.connects``, an authored ``*_ref``, or an exact
  service-matched pipe endpoint at a declared Equipment port — never a proximity guess.
* ``structural.equipment_support`` — a FLOOR-mounted body's underside, probed at its four
  plan quadrants against every ``supports_on_top`` top and every room's finished floor at
  the body's base. PASS at 3+ quadrants carried, FAIL at none, UNKNOWN in between.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from shapely.geometry import MultiPoint, Polygon, box

from typehaus.checks._authoring import advisory_fail, failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check, shared
from typehaus.findings import Finding
from typehaus.model.enums import AIR_SERVICE_DUCT_SYSTEM
from typehaus.quantities import inch
from typehaus.resolve.model import ResolvedCanvasObject, ResolvedModel
from typehaus.resolve.overlay import union_all
from typehaus.resolve.ownership import run_body_owners
from typehaus.resolve.placeable_bodies import (
    bodied,
    body_prism,
    installation_prisms,
    part_outline,
)
from typehaus.resolve.solid_categories import SOLID_CATEGORIES
from typehaus.resolve.sweep import sweep_legs

_CLASH = "structural.placeable_interference"
_SUPPORT = "structural.equipment_support"
_TOL_M = inch(0.25).meters
_SEAT_TOL_M = inch(0.5).meters
_MIN_AREA_M2 = inch(1).meters ** 2
# A 3/4" pipe shrunk by the touch tolerance is 0.55" wide: a square inch would hide it.
_PART_MIN_AREA_M2 = inch(0.125).meters ** 2
_SEAT_MIN_M2 = inch(0.25).meters ** 2
_EXACT_PORT_TOLERANCE_M = inch(0.125).meters


@dataclass(frozen=True)
class Obstacle:
    tag: str
    kind: str
    shape: Polygon
    z0_m: float
    z1_m: float
    owner_tag: str | None = None  # a routed run's tag, for each of its solids

    @property
    def owner(self) -> str:
        """The authored element: the run for a run solid, else the solid's own tag."""
        return self.owner_tag or self.tag


def _hard(kind: str) -> bool:
    row = SOLID_CATEGORIES.get(kind)
    return row is not None and row.collision == "hard"


def _carries(kind: str) -> bool:
    row = SOLID_CATEGORIES.get(kind)
    return row is not None and row.supports_on_top


def _poly(ring) -> Polygon | None:
    if len(ring) < 3:
        return None
    shape = Polygon(ring)
    if not shape.is_valid:
        shape = shape.buffer(0)
    return shape if shape.area > 1e-9 else None


_RUN_CATEGORY_PREFIXES = ("pipe_", "duct_", "conduit_")


def _owner_tag(solid, owners: dict[str, str]) -> str | None:
    """The authored element a run-body solid belongs to, else None."""
    if solid.uid in owners:
        return owners[solid.uid]
    if (solid.sweep is None or not solid.category.startswith(_RUN_CATEGORY_PREFIXES)
            or not _hard(solid.category)):
        return None
    # Runs of an authored element (grounding, device drops, heat leads) name it in host_ref;
    # solids older than that carry it as the tag without its ``-RUN``.
    return solid.host_ref or solid.tag.removesuffix("-RUN")


def _solid_obstacles(model: ResolvedModel) -> Iterator[Obstacle]:
    owners = run_body_owners(model)
    for solid in model.solids:
        owner = _owner_tag(solid, owners)
        if solid.sweep is not None:
            for start, end in sweep_legs(solid.sweep):
                points = [*start, *end]
                hull = MultiPoint([(x, y) for x, y, _ in points]).convex_hull
                if hull.area > 1e-9:
                    zs = [z for _, _, z in points]
                    yield Obstacle(solid.tag, solid.category, hull, min(zs), max(zs), owner)
            continue
        shape = _poly(solid.outline)
        if shape is not None:
            yield Obstacle(solid.tag, solid.category, shape, solid.z0_m, solid.z1_m, owner)


def obstacles(model: ResolvedModel) -> list[Obstacle]:
    """Every solid of every kind, filtered by the caller: hard ones or carrying ones."""
    out = list(_solid_obstacles(model))
    for wall in model.walls:
        for layer in wall.body_layers():
            shape = _poly(layer.polygon)
            if shape is not None:
                z0 = layer.z0_m if layer.z0_m is not None else wall.z0_m
                z1 = layer.z1_m if layer.z1_m is not None else wall.z1_m
                out.append(Obstacle(wall.tag, "wall", shape, z0, z1))
    for floor in model.floors:
        shape = _poly(floor.deck_outline)
        if shape is not None and floor.deck_z1_m > floor.deck_z0_m:
            for void in floor.deck_voids:
                hole = _poly(void)
                if hole is not None:
                    shape = shape.difference(hole)
            out.append(Obstacle(floor.tag, "floor", shape, floor.deck_z0_m, floor.deck_z1_m))
    for obj in bodied(model):
        prism = body_prism(obj)
        if prism is not None:
            out.append(Obstacle(obj.tag, "equipment", Polygon(prism.ring),
                                prism.z0_m, prism.z1_m))
    return out


def _ref_values(element) -> Iterator[str]:
    for name in type(element).model_fields:
        if not (name.endswith(("_ref", "_refs")) or name == "connects"):
            continue
        value = getattr(element, name, None)
        if isinstance(value, str):
            yield value
        elif isinstance(value, (tuple, list)):
            yield from (v for v in value if isinstance(v, str))


_VENT_END_M = 0.0508  # mep.appliance_vent_reach's 2"


def relations(ctx: CheckContext, tags: set[str]) -> dict[str, set[str]]:
    """tag -> references and exact service-port connections, in either direction."""
    out: dict[str, set[str]] = {tag: set() for tag in tags}
    for element in ctx.plan.all_elements():
        refs = set(_ref_values(element))
        own = getattr(element, "tag", None)
        if own in out:
            out[own] |= refs
        # A Connector joins everything it names to everything else it names.
        joined = set(getattr(element, "connects", ()) or ())
        for tag in joined & tags:
            out[tag] |= joined
        for tag in refs & tags:
            if own:
                out[tag].add(own)

    # A pipe endpoint placed on an exact, service-matched equipment port is a declared
    # physical connection. The product station and pipe endpoint must agree in all three
    # axes; proximity to the body alone never pardons a pipe that crosses it.
    from typehaus.resolve.mep_ports import placed_ports

    ports = [port for port in placed_ports(ctx.model)
             if port.exact and port.equipment_tag in out]
    for run in ctx.model.pipe_runs:
        system = str(getattr(run.system, "value", run.system))
        if not run.path:
            continue
        endpoints = []
        if run.z_m:
            endpoints.extend(((run.path[0][0], run.path[0][1], run.z_m[0]),
                              (run.path[-1][0], run.path[-1][1], run.z_m[-1])))
        else:
            if run.z_start_m is not None:
                endpoints.append((*run.path[0], run.z_start_m))
            if run.z_end_m is not None:
                endpoints.append((*run.path[-1], run.z_end_m))
        for port in ports:
            if port.service != system:
                continue
            for endpoint in endpoints:
                if max(abs(endpoint[axis] - port.point[axis]) for axis in range(3)) \
                        <= _EXACT_PORT_TOLERANCE_M:
                    out[port.equipment_tag].add(run.tag)
                    break
    # A burner vent ending in its terminal (``vent_of_ref`` + ``serves``): reach grades it.
    for vent in getattr(ctx.model, "appliance_vents", ()):
        if vent.terminal_tag in out and (vent.terminal_offset_m or 0.0) <= _VENT_END_M:
            out[vent.terminal_tag] |= set(vent.runs)
    return out


def _air_systems(ctx: CheckContext, obj: ResolvedCanvasObject) -> set[str]:
    """Duct systems a machine's declared air ports connect: a port is a relation to every run
    of its service (``mep.equipment_port_service`` grades which). Return and exhaust are one
    family, as ``resolve/mep_envelopes.joinable`` has them."""
    machine = next((t for t in ctx.plan.library.equipment_types if t.tag == obj.type_ref),
                   None)
    systems = {AIR_SERVICE_DUCT_SYSTEM[port.service].value for port in
               (machine.ports if machine is not None else ())
               if port.service in AIR_SERVICE_DUCT_SYSTEM}
    if systems & {"return", "exhaust"}:
        systems |= {"return", "exhaust"}
    return systems


def _hosts(obj: ResolvedCanvasObject) -> set[str]:
    return {obj.attachment_wall} if obj.attachment_wall else set()


@check(Tier.STRUCTURAL, _CLASH)
def placeable_interference(ctx: CheckContext) -> list[Finding]:
    bodies = bodied(ctx.model)
    if not bodies:
        return [not_applicable(_CLASH, "the plan has no Equipment")]
    hard = [o for o in obstacles(ctx.model) if _hard(o.kind)]
    related = relations(ctx, {obj.tag for obj in bodies})
    products = {p.tag: p for p in ctx.plan.library.equipment_types}
    units = {e.tag: e for e in ctx.plan.all_elements() if e.element_kind == "Equipment"}
    out: list[Finding] = []
    graded = 0
    for obj in bodies:
        prism = body_prism(obj)
        if prism is None:
            out.append(unknown(_CLASH, f"{obj.tag}'s type states no height, so its body "
                                       "cannot be graded", tags=(obj.tag,),
                               fix="author a height on its EquipmentType"))
            continue
        graded += 1
        pardoned = related[obj.tag] | _hosts(obj) | {obj.tag}
        air = _air_systems(ctx, obj)
        # A relation pardons the cabinet's contact (a connector, a neck); installed parts
        # outside it answer only to their own unit and the drain leaving the outlet tee.
        drain = getattr(units.get(obj.tag), "pan_drain_ref", None)
        pieces = [("body", Polygon(prism.ring), prism.z0_m, prism.z1_m),
                  *installation_prisms(obj, products.get(obj.type_ref))]
        hits: dict[tuple[str, str], float] = {}
        for label, shape, bottom, top in pieces:
            core = shape.buffer(-_TOL_M, join_style="mitre")
            z0, z1 = bottom + _TOL_M, top - _TOL_M
            if core.is_empty or z1 <= z0:
                continue
            excused = pardoned if label == "body" else {obj.tag, drain}
            for other in hard:
                if (other.owner in excused or other.z1_m <= z0 or other.z0_m >= z1
                        or (label == "body" and other.kind.startswith("duct_")
                            and other.kind[5:] in air)):
                    continue
                if not core.intersects(other.shape):
                    continue
                area = core.intersection(other.shape).area
                if area > (_MIN_AREA_M2 if label == "body" else _PART_MIN_AREA_M2):
                    key = (label, other.tag)
                    hits[key] = max(hits.get(key, 0.0), area)
        for (label, tag), area in sorted(hits.items()):
            what = "body" if label == "body" else f"installed {label}"
            sq_in = area / _MIN_AREA_M2
            shown = f"{sq_in:.0f}" if sq_in >= 1 else f"{sq_in:.2f}"
            out.append(advisory_fail(
                _CLASH, f"{obj.tag}'s {what} shares {shown} sq in of plan "
                        f"with {tag} over their common height", tags=(obj.tag, tag),
                fix="move the unit, or author the relation that makes the contact intended"))
    if not any(f.result.value == "fail" for f in out):
        out.append(passed(_CLASH, f"{graded} Equipment bodies and their installed parts clear "
                                  "every hard solid"))
    return out


def _quadrants(shape: Polygon) -> list[Polygon]:
    x0, y0, x1, y1 = shape.bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    boxes = (box(x0, y0, cx, cy), box(cx, y0, x1, cy), box(x0, cy, cx, y1), box(cx, cy, x1, y1))
    return [shape.intersection(b) for b in boxes]


def _seats(ctx: CheckContext, carriers: list[Obstacle], z0: float) -> list[Polygon]:
    """Every carrying top and room floor within reach of the body's underside."""
    from typehaus.resolve.room_floor import room_finished_floor_elevation

    seats = [o.shape for o in carriers if abs(o.z1_m - z0) <= _SEAT_TOL_M]
    floors = shared(ctx, "placeable_interference.floors", lambda: [
        (shape, room_finished_floor_elevation(ctx.model, room)) for room in ctx.model.rooms
        if (shape := _poly(room.clear_face or room.axis_face)) is not None])
    seats.extend(shape for shape, floor in floors if abs(floor - z0) <= _SEAT_TOL_M)
    return seats


def _installation_seats(ctx, carriers, obj, product):
    """Internal support rails carry a case only when the pan itself bears on a surface."""
    from typehaus.model.placeable_symbols import model_parts

    if (product is None or product.air_handler_installation is None
            or obj.body_z0_m is None or product.model_representation is None):
        return []
    parts = model_parts(
        product.model_representation.symbol,
        *(v.meters for v in (*product.footprint, product.height)),
        air_handler_installation=product.air_handler_installation)
    pan = next(p for p in parts if p.get("role") == "flexx:emergency-pan-floor")
    bottom = obj.z_m + pan["center"][2] - pan["size"][2] / 2
    under = _seats(ctx, carriers, bottom)
    if not union_all(under).buffer(_SEAT_TOL_M).covers(part_outline(pan, obj)):
        return []
    return [part_outline(p, obj) for p in parts if p.get("role") == "flexx:pitch-shim"
            and abs(obj.z_m + p["center"][2] + p["size"][2] / 2
                    - obj.body_z0_m) <= _SEAT_TOL_M]


@check(Tier.STRUCTURAL, _SUPPORT)
def equipment_support(ctx: CheckContext) -> list[Finding]:
    standing = [obj for obj in bodied(ctx.model)
                if obj.mount is None or obj.mount.kind.value == "floor"]
    if not standing:
        return [not_applicable(_SUPPORT, "no Equipment is floor-mounted")]
    carriers = [o for o in obstacles(ctx.model) if _carries(o.kind)]
    products = {p.tag: p for p in ctx.plan.library.equipment_types}
    equipment = {e.tag: e for e in ctx.plan.all_elements() if e.element_kind == "Equipment"}
    bodies = {o.tag: o for o in bodied(ctx.model)}
    out: list[Finding] = []
    for obj in standing:
        z0 = obj.body_z0_m if obj.body_z0_m is not None else obj.z_m
        host = bodies.get(getattr(equipment.get(obj.tag), "installed_in_ref", None))
        if (host is not None and host.tag != obj.tag and body_prism(host) is not None
                and Polygon(host.footprint).covers(Polygon(obj.footprint))
                and host.body_z0_m - _SEAT_TOL_M <= z0
                and obj.body_z1_m is not None
                and (obj.body_z1_m <= host.body_z1_m + _SEAT_TOL_M
                     or abs(z0 - host.body_z1_m) <= _SEAT_TOL_M)):  # inside it, or seated on it
            continue
        seats = _seats(ctx, carriers, z0)
        seats += _installation_seats(ctx, carriers, obj, products.get(obj.type_ref))
        # Seated on the machine it names but wider than it (a coil one size over its furnace).
        if (host is not None and host.tag != obj.tag and body_prism(host) is not None
                and abs(z0 - host.body_z1_m) <= _SEAT_TOL_M):
            seats.append(Polygon(host.footprint))
        body = Polygon(obj.footprint)
        centre = body.centroid
        carried = sum(1 for q in _quadrants(body)
                      if any(q.intersection(s).area > _SEAT_MIN_M2 for s in seats))
        centred = any(s.covers(centre) for s in seats)
        if carried >= 3:
            continue
        if carried == 0 and not centred:
            out.append(failed(
                _SUPPORT, f"{obj.tag} is floor-mounted at {z0 / inch(1).meters:.1f}\" with "
                          "nothing under its body at that height", tags=(obj.tag,),
                fix="model what it stands on (a pad, a stand's rails), or correct "
                    "Mount.elevation to the top of it"))
        else:
            out.append(unknown(
                _SUPPORT, f"{obj.tag} is carried under {carried} of its 4 quadrants",
                tags=(obj.tag,)))
    if not out:
        out.append(passed(_SUPPORT, f"all {len(standing)} floor-mounted Equipment bodies "
                                    "bear on a surface under 3+ quadrants"))
    return out
