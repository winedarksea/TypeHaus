"""Bounds of placeables and openings as the IFC emitter places them (the baseline side)."""

from __future__ import annotations

from typehaus.resolve.geometry_ir import GSweep
from typehaus.resolve.model import ResolvedModel


def point_bounds(
    points: list[tuple[float, float]], z0: float, z1: float,
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    if not points:
        return ((0.0, 0.0, (z0 + z1) / 2), (0.0, 0.0, z1 - z0))
    # ``points`` is a list of 2-tuples by annotation and by every caller, so the transpose
    # is square; strict= turns a stray 3-tuple into a loud error instead of a dropped axis.
    xs, ys = zip(*points, strict=True)
    minimum, maximum = (min(xs), min(ys), z0), (max(xs), max(ys), z1)
    return (tuple((minimum[index] + maximum[index]) / 2 for index in range(3)),
            tuple(maximum[index] - minimum[index] for index in range(3)))  # type: ignore[return-value]


def _emitted_parts_bounds(model: ResolvedModel, item, hosted_countertops, base_z_m: float):
    """Bounds of a placeable the emitter draws from its type's parts, else None."""
    from typehaus.emit.ifc.placeable_parts import ifc_parts

    library = model.plan.library
    product = next((t for t in (
        *library.furniture_types, *(library.equipment_types if item.kind == "Equipment" else ()),
        *library.fixture_types, *library.appliance_types) if t.tag == item.type_ref), None)
    parts = ifc_parts(product, slab_hosted=item.tag in hosted_countertops)
    return (None if parts is None
            else _parts_bounds(parts, item.position, item.rotation_degrees, base_z_m))


def _parts_bounds(parts, position, rotation_degrees: float, base_z_m: float, *, frame=None):
    """Bounds of generated placeable parts, placed as the emitter places them."""
    from typehaus.model.placeable_symbols import place_local

    local_vertices: list[tuple[float, float, float]] = []
    for part in parts:
        mesh = part.get("mesh")
        if mesh is not None:
            local_vertices.extend(mesh["positions"])
            continue
        center_x, center_y, center_z = part["center"]
        size_x, size_y, size_z = part["size"]
        if part.get("points"):  # an extruded ring, as parts_representation draws it
            local_vertices.extend((x, y, center_z + dz * size_z / 2)
                                  for x, y in part["points"] for dz in (-1, 1))
            continue
        local_vertices.extend(
            (center_x + x * size_x / 2, center_y + y * size_y / 2,
             center_z + z * size_z / 2)
            for x, y, z in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))
        )
    if not local_vertices:
        return point_bounds([], base_z_m, base_z_m)
    world_xy = place_local([(x, y) for x, y, _z in local_vertices],
                           (0.0, 0.0) if frame else position,
                           rotation_degrees)
    if frame:
        world = [frame.point(x, y, point[2])
                 for (x, y), point in zip(world_xy, local_vertices, strict=True)]
        return point_bounds([(x, y) for x, y, _ in world],
                       min(point[2] for point in world), max(point[2] for point in world))
    z_values = [base_z_m + z for _x, _y, z in local_vertices]
    return point_bounds(world_xy, min(z_values), max(z_values))


def _cased_filling(opening, door_type) -> bool:
    """Whether the emitter sweeps this door's own solids (``emit/ifc/architectural``)."""
    product = door_type.bookcase_door if door_type is not None else None
    return (opening.doorway is not None or opening.cased_product is not None
            or bool(door_type and (door_type.hardware or door_type.field_finish))
            or (product is None and bool(opening.effective_frame_material_ref
                                         or opening.effective_leaf_material_ref)))


def _cased_door_bounds(model: ResolvedModel, opening):
    """Bounds of a cased or doorway door's solids, as ``cased_door_representation`` sweeps them."""
    points: list[tuple[float, float]] = []
    zs: list[float] = []
    for part in model.geometry.by_uid(opening.uid).parts:
        if part.key.startswith("hardware:"):
            continue  # emitted as its own IfcDiscreteAccessory
        for solid in part.solids:
            if isinstance(solid, GSweep):
                ex, ey, _ = solid.extrude
                for x, y, z in solid.profile:
                    points += [(x, y), (x + ex, y + ey)]
                    zs.append(z)
            else:
                points += [tuple(point) for point in solid.ring]
                zs += [solid.z0_m, solid.z1_m]
    return point_bounds(points, min(zs), max(zs))
