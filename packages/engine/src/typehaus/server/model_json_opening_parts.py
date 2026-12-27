"""Resolved opening parts for the live viewer, which extrudes these rings and derives none."""
from typehaus.resolve.door_plan_dimensions import door_plan_dimensions
from typehaus.resolve.geometry_bypass_doors import sliding_door_dimensions
from typehaus.resolve.geometry_ir import GPrism, GSweep
from typehaus.resolve.geometry_slice import sweep_mesh
from typehaus.resolve.opening_motion import motion_json
from typehaus.server.model_json_mesh import mesh_json

# The viewer draws these from the opening's ``doorway`` record (sections, installation boards).
_DOORWAY_KEYS = {"doorway", "installation"}


def _r(value: float) -> float:
    return round(value, 6)


def opening_parts_json(model, opening):
    """Every product part of ``opening``: frame, leaf, glass, casing, stops and hardware."""
    element = model.geometry.by_uid(opening.uid) if model.geometry is not None else None
    if element is None:
        return None
    parts = []
    for part in element.parts:
        if part.key.split(":")[0] in _DOORWAY_KEYS:
            continue
        solids = [dict(ring=[[_r(x), _r(y)] for x, y in solid.ring],
                       z0_m=_r(solid.z0_m), z1_m=_r(solid.z1_m))
                  for solid in part.solids if isinstance(solid, GPrism)]
        meshes = [sweep_mesh(solid) for solid in part.solids if isinstance(solid, GSweep)]
        if not solids and not meshes:
            continue
        entry = dict(key=part.key, material_key=part.material_key, solids=solids)
        if meshes:
            entry["meshes"] = [mesh_json(mesh.positions, mesh.triangles) for mesh in meshes]
        if part.catalog is not None:
            # Catalog role (hinge, passage, ...) and product name feed the inspector.
            entry.update({name: value for name, value in (
                ("material_ref", part.catalog.material_ref), ("role", part.catalog.role),
                ("name", part.catalog.name)) if value is not None})
        parts.append(entry)
    return parts or None


def sizing_json(sizing):
    """``resolve/door_sizing.DoorSizing`` for the viewer, which never re-derives it."""
    if sizing is None:
        return None
    from dataclasses import asdict

    out = asdict(sizing)
    out["basis"] = dict(sizing.basis)
    out["pocket_run_m"] = sizing.pocket_run_m
    return out


def door_dimensions_json(model, opening):
    """The plan glyph's dimensions (a hinged leaf's, a sliding pair's) and the motion."""
    return {"motion": motion_json(model, opening),
            "door_plan_dimensions": door_plan_dimensions_json(model, opening),
            "sliding_door_dimensions": sliding_door_dimensions_json(model, opening)}


def door_plan_dimensions_json(model, opening):
    """Physical glyph dimensions; the canvas only projects these resolved measurements."""
    from dataclasses import asdict

    wall = model.wall(opening.host_wall)
    if not opening.is_door or wall is None:
        return None
    return asdict(door_plan_dimensions(opening, wall))


def sliding_door_dimensions_json(model, opening):
    """A sliding pair's leaves and jambs in plan, or None for any other operation."""
    from dataclasses import asdict

    from typehaus.model.enums import DoorOperation

    wall = model.wall(opening.host_wall)
    if not opening.is_door or wall is None:
        return None
    door_type = next((t for t in model.plan.library.door_types if t.tag == opening.type_ref), None)
    if door_type is None or door_type.operation is not DoorOperation.SLIDE:
        return None
    return asdict(sliding_door_dimensions(opening, wall))
