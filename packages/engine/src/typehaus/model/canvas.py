"""Normalized read contract shared by the canvas, schedules, and interchange adapters."""

from __future__ import annotations

from collections.abc import Collection
from math import atan2, degrees
from typing import Any

from typehaus.model.built_in_bookcase import built_in_bookcase_parts
from typehaus.model.placeable_symbols import (
    PART_COLORS,
    lamp_role,
    model_parts,
    part_hex,
    plan_symbol_strokes,
)
from typehaus.model.placeable_symbols._frame import (
    DEPTH_CYLINDER_SEGMENTS,
    PART_SURFACE_PROPERTIES,
    is_counter_part,
)
from typehaus.model.placeables import PlacementStrategy
from typehaus.model.plan import PlanModel
from typehaus.model.symbol_lookup import model_symbol_for
from typehaus.resolve.geometry import opening_center, wall_frame

_TYPE_COLLECTIONS = (
    ("door_types", "opening", "Door", PlacementStrategy.OPENING_HOSTED),
    ("window_types", "opening", "Window", PlacementStrategy.OPENING_HOSTED),
    ("furniture_types", "furniture", "Furniture", PlacementStrategy.FREE_PLACED),
    ("fixture_types", "plumbing", "Fixture", PlacementStrategy.FREE_PLACED),
    ("appliance_types", "appliance", "Appliance", PlacementStrategy.FREE_PLACED),
    ("equipment_types", "mechanical", "Equipment", PlacementStrategy.FREE_PLACED),
    ("register_types", "mechanical", "Register", PlacementStrategy.FREE_PLACED),
    ("electrical_device_types", "electrical", "ElectricalDevice", PlacementStrategy.FREE_PLACED),
)

# Sauna symbols also serve non-sauna benches: their seat and supports are actual wood,
# while generic furniture's ``wood-dark`` remains an intentional shadow approximation.
MATERIAL_WOOD_ROLES = frozenset({"wood", "sauna-wood", "sauna-wood-dark"})
# Roles whose ``material_refs`` material, when it states a colour, replaces the palette.
MATERIAL_COLOR_ROLES = frozenset({"fabric", "device-face"})


def wood_material(item: Any, materials: dict[str, Any]) -> Any | None:
    """The catalog material a type's ``wood`` parts are built from, when it names one with a
    colour. The viewer and the glTF export both read the part colour through this."""
    ref = getattr(item, "wood_material_ref", None)
    material = materials.get(ref) if ref else None
    return material if material is not None and material.color else None


def canvas_object_types(plan: PlanModel, *,
                        parts_for: Collection[str] | None = None) -> list[dict[str, Any]]:
    """Return all catalog types with a uniform placement declaration.

    ``parts_for`` limits the 3D ``model_parts`` (the costly half) to those type tags; the
    rest get ``[]``. ``None`` builds them for every type."""
    materials = {material.tag: material for material in plan.library.materials}
    result: list[dict[str, Any]] = []
    for collection, domain, kind, default_strategy in _TYPE_COLLECTIONS:
        for item in getattr(plan.library, collection):
            footprint = getattr(item, "footprint", None)
            result.append({
                "tag": item.tag, "name": getattr(item, "name", item.tag),
                "domain": domain, "kind": kind,
                "placement": getattr(item, "placement", default_strategy).value,
                # One line covering all eight type collections — every one of them either
                # carries ``product_ref`` or inherits it from FurnitureType.
                "product_ref": getattr(item, "product_ref", None),
                "footprint_m": [part.meters for part in footprint] if footprint else None,
                "height_m": item.height.meters if hasattr(item, "height") else None,
                "footprint_shape_m": _polygon(getattr(item, "footprint_shape", None)),
                "clearances": [_clearance(zone) for zone in getattr(item, "clearances", ())],
                "mount": _mount(getattr(item, "mount", None)),
                "ports": [{"tag": port.tag, "service": port.service.value}
                          for port in getattr(item, "ports", ())],
                "plan_svg": (f"/asset/{item.plan_representation.svg}"
                             if getattr(item, "plan_representation", None) is not None
                             and item.plan_representation.svg else None),
                "model_glb": (f"/asset/{item.model_representation.glb}"
                              if getattr(item, "model_representation", None) is not None
                              and item.model_representation.glb else
                              f"/asset/{item.mesh.path}"
                              if getattr(item, "mesh", None) is not None else None),
                "model_primitive": (
                    item.model_representation.primitive
                    if getattr(item, "model_representation", None) is not None else None),
                "body_color": _face_color(item, materials),
                **_artwork(item),
                **_symbol_geometry(item, footprint, wood_material(item, materials), materials,
                                   with_parts=parts_for is None or item.tag in parts_for),
            })
    return result


def _artwork(item: Any) -> dict[str, str]:
    """The served image of a hanging whose type names one."""
    path = getattr(getattr(item, "model_representation", None), "artwork", None)
    return {"artwork": f"/asset/{path}"} if path else {}


def _face_color(item: Any, materials: dict[str, Any]) -> str | None:
    """A register's face finish hex, for its resolved face mesh; None draws it white."""
    material = materials.get(getattr(item, "face_material_ref", None))
    return material.color[:7] if material is not None and material.color else None


def _wood_part(role: str, wood: Any | None) -> dict[str, Any]:
    """A part's colour, and the material it is made of when it is the type's named wood."""
    if role in MATERIAL_WOOD_ROLES and wood is not None:
        return {"color": wood.color[:7], "material_ref": wood.tag}
    opacity = PART_COLORS[role][3]
    return {"color": part_hex(role), **({"opacity": opacity} if opacity < 1 else {}),
            **PART_SURFACE_PROPERTIES.get(role, {})}


def _generated_part_appearance(part, wood, materials):
    appearance = _wood_part(part["color"], wood)
    material = (materials or {}).get(part.get("material_ref"))
    if part["color"] == "faucet" and material is not None:
        if material.color:
            appearance.update(color=material.color[:7], material_ref=material.tag)
        polished = material.finish == "polished"
        appearance.update(PART_SURFACE_PROPERTIES["chrome" if polished else "brushed-nickel"])
    elif part["color"] in MATERIAL_COLOR_ROLES and material is not None and material.color:
        appearance.update(color=material.color[:7], material_ref=material.tag)
    return appearance


def _symbol_geometry(item: Any, footprint: Any, wood: Any | None = None,
                     materials: dict | None = None, *, with_parts: bool = True) -> dict[str, Any]:
    """Project a type's generated plan glyph and 3D massing into the wire contract.

    Colours resolve to hex *here*, so the UI needs no palette table of its own — the viewer
    and the glTF export read the same numbers instead of hand-mirrored constants. Geometry is
    in the symbol's local frame (origin at the footprint centre); every consumer already owns
    the rotate-and-translate, and ``placeable_symbols.place_local`` is that one transform.
    """
    bench = getattr(item, "built_in_bench", None)
    if bench is not None:
        from typehaus.model.bench_parts import bench_canvas_parts

        width, depth = bench.width.meters, bench.overall_depth_m
        return {"plan_strokes": [{"points": [[-width / 2, -depth / 2],
                                             [width / 2, -depth / 2],
                                             [width / 2, depth / 2],
                                             [-width / 2, depth / 2]],
                                  "closed": True, "weight": .18, "fill": None}],
                "model_parts": bench_canvas_parts(bench, materials or {})}
    bookcase = getattr(item, "built_in_bookcase", None)
    if bookcase is not None:
        parts = built_in_bookcase_parts(bookcase)
        return {
            # Board outlines let plan outputs show the stepped run and bay divisions instead
            # of a furniture bounding box.  Horizontal boards coincide in plan, so only backs,
            # dividers and closed-base fronts carry the drafting signal.
            "plan_strokes": [
                {"points": [list(point) for point in part.outline], "closed": True,
                 "weight": 0.18, "fill": None}
                for part in parts if part.role in {"back", "divider", "front_panel"}
            ],
            "model_parts": [
                {"center": list(part.center), "size": list(part.size),
                 **_wood_part("wood", (materials or {})[part.material_ref]
                              if part.material_ref else wood),
                 "role": part.role, "bay_index": part.bay_index}
                for part in parts
            ],
        }
    symbol = getattr(item, "plan_symbol", None)
    model_symbol = model_symbol_for(item)
    height = getattr(item, "height", None)
    if footprint is None:
        return {"plan_strokes": [], "model_parts": []}
    width_m, depth_m = (part.meters for part in footprint)
    height_m = height.meters if height is not None else 0.0
    lamp = lamp_role(getattr(item, "cct_k", None))
    track = getattr(item, "track_lighting", None)
    if track is not None:
        from typehaus.model.placeable_symbols._track_lighting import track_geometry

        strokes, parts = track_geometry(track)
    elif getattr(item, "curtain_track", None) is not None:
        from typehaus.model.placeable_symbols._curtain_track import curtain_track_type_geometry

        strokes, parts = curtain_track_type_geometry(item)
    else:
        # Not one build for both halves: some builders' strokes do read the height.
        strokes = plan_symbol_strokes(symbol, width_m, depth_m,
                air_handler_installation=getattr(item, "air_handler_installation", None),
                shower_enclosure=getattr(item, "shower_enclosure", None))
        parts = model_parts(model_symbol, width_m, depth_m, height_m,
                air_handler_installation=getattr(item, "air_handler_installation", None),
                shower_assembly=getattr(item, "shower_assembly", None),
                shower_enclosure=getattr(item, "shower_enclosure", None),
                            ports=getattr(item, "ports", ()),
                            material_refs=getattr(getattr(item, "model_representation", None),
                                                  "material_refs", None)) if with_parts else ()
    return {
        "plan_strokes": [{"points": [list(point) for point in stroke["points"]],
                          "closed": stroke["closed"], "weight": stroke["weight"],
                          "fill": part_hex(_lamp(stroke["fill"], lamp)) if stroke["fill"] else None}
                         for stroke in strokes],
        # Ring outlines and oriented primitives are opt-in, keeping ordinary box models small.
        # ``role: counter`` lets a viewer drop the symbol's counter under a drawn slab.
        "model_parts": [{"center": list(part["center"]), "size": list(part["size"]),
                         **_generated_part_appearance({**part, "color": _lamp(part["color"], lamp)},
                                                     wood, materials),
                         **({"material_ref": part["material_ref"]}
                            if "material_ref" in part else {}),
                         **({"role": "counter"} if is_counter_part(part)
                            else {"role": "tapestry"} if part["color"] == "tapestry" else {}),
                         **({"shape": part["shape"], "radial_segments": DEPTH_CYLINDER_SEGMENTS}
                            if part["shape"] == "cylinder-depth" else {}),
                         **({"shape": "mesh", "mesh": part["mesh"]} if "mesh" in part else {}),
                         **({"points": [list(point) for point in part["points"]]}
                            if part["points"] else {})}
                        for part in parts],
    }


def _lamp(role: str, lamp: str) -> str:
    """Swap the generic ``lamp`` role for the type's colour-temperature bin.

    Builders emit ``lamp`` because they only know a size; the CCT lives on the product
    type, which is only in hand here and in the glTF emitter's ``_add_canvas_parts``. Both
    apply this same substitution — the two must agree, or the viewer and the export
    disagree about what a 4000K can looks like.
    """
    return lamp if role == "lamp" else role


def canvas_objects(plan: PlanModel) -> list[dict[str, Any]]:
    """Project authored placeables to a stable, domain-neutral inspection shape."""
    type_domains = {item["tag"]: item["domain"]
                    for item in canvas_object_types(plan, parts_for=())}
    objects: list[dict[str, Any]] = []
    for storey in plan.storeys:
        for item in plan.storey_elements(storey.tag):
            if item.element_kind not in {"Door", "Window", "RoughOpening", "Furniture", "Fixture",
                                         "Appliance", "Equipment", "Register", "ElectricalDevice"}:
                continue
            position = getattr(item, "position", None)
            location = getattr(item, "location", None)
            objects.append({
                "uid": item.uid, "tag": item.tag, "storey": storey.tag,
                "kind": item.element_kind, "type": getattr(item, "type_ref", None),
                "host_fixture_ref": getattr(item, "host_fixture_ref", None),
                "domain": type_domains.get(getattr(item, "type_ref", ""),
                                           item.element_kind.lower()),
                "room": getattr(item, "room", None),
                # OpeningPosition is an along-wall topology reference, not a Point2D.
                "position_m": list(position.xy_m) if hasattr(position, "xy_m") else None,
                "rotation": _rotation_degrees(getattr(item, "rotation", None)),
                "host": getattr(item, "host", None),
                "attachment": ({"wall": location.attachment.wall_ref,
                                "face": location.attachment.face}
                               if location is not None and location.attachment is not None
                               else None),
            })
    return objects


def resolved_canvas_objects(
    model: Any, provenance_of: Any = None, types: list[dict[str, Any]] | None = None
) -> list[dict[str, Any]]:
    """Serialize resolver-owned object geometry without exposing internal dataclasses.

    ``provenance_of`` is an optional ``tag -> provenance dict | None`` callable (the server
    passes ``model_json._provenance``). Canvas objects are *the* drag-and-move population, so
    without it the UI cannot tell a movable object from one authored in a file it can never
    write back to — the drag would appear to work and then revert. ``types`` is a prebuilt
    ``canvas_object_types`` (read only), so a payload builds it once.
    """
    if types is None:
        types = canvas_object_types(model.plan, parts_for=())
    type_metadata = {item["tag"]: item for item in types}
    prov_of = provenance_of if provenance_of is not None else (lambda _tag: None)
    from typehaus.resolve.suspension import hung_types

    luminaires = hung_types(model.plan.library)
    # A shower's leaf sweep (→ resolve/shower_enclosures.py), drawn like an opening's swing.
    door_swings = {r.tag: r.sector for r in model.shower_enclosures if r.sector}
    placeables = [{
        "uid": item.uid, "tag": item.tag, "storey": item.storey, "kind": item.kind,
        "type": item.type_ref, "domain": item.domain, "room": item.room,
        "position_m": list(item.position), "z_m": item.z_m, "rotation": item.rotation_degrees,
        **({"model_frame": {"origin": item.model_frame.origin, "up": item.model_frame.up}}
           if item.model_frame is not None else {}),
        "host": None,
        # The authored mount, not just the z_m resolved from it: the inspector edits the height
        # someone wrote, and needs its units and kind (wall/ceiling) to say so.
        "mount": _mount(item.mount),
        "host_fixture_ref": item.host_fixture_ref,
        # A hung body's cable and canopy (→ resolve/suspension.py), or null.
        "suspension": _suspension(item, luminaires.get(item.type_ref or "")),
        "attachment": ({"wall": item.attachment_wall, "face": item.attachment_face}
                       if item.attachment_wall is not None else None),
        "footprint": [list(point) for point in item.footprint],
        "required_clearances": [[list(point) for point in polygon]
                                for polygon in item.required_clearances],
        "recommended_clearances": [[list(point) for point in polygon]
                                   for polygon in item.recommended_clearances],
        "door_swing": [list(point) for point in door_swings.get(item.tag, ())],
        # Tag of the furniture set this object belongs to (a table and its chairs), or null.
        "placement_group": item.placement_group,
        # Feeding circuit for the placeables that consume power, else null.
        "circuit": item.circuit,
        "ports": type_metadata.get(item.type_ref, {}).get("ports", []),
        "plan_svg": type_metadata.get(item.type_ref, {}).get("plan_svg"),
        "model_glb": type_metadata.get(item.type_ref, {}).get("model_glb"),
        "model_primitive": type_metadata.get(item.type_ref, {}).get("model_primitive"),
        "provenance": prov_of(item.tag),
    } for item in model.canvas_objects]
    return [*_resolved_openings(model, type_metadata, prov_of), *placeables]


def _rotation_degrees(rotation: object | None) -> float | None:
    """Avoid leaking a quantity object over the JSON API."""
    return rotation.degrees if rotation is not None and hasattr(rotation, "degrees") else None


def _polygon(footprint: Any) -> list[list[float]] | None:
    return [[point.x.meters, point.y.meters] for point in footprint.points] if footprint else None


def _clearance(zone: Any) -> dict[str, Any]:
    record = {"footprint_m": _polygon(zone.footprint), "purpose": zone.purpose,
              "policy": zone.policy.value, "source": zone.source,
              "code_profile": zone.code_profile}
    if zone.occupant_types:
        record["occupant_types"] = list(zone.occupant_types)
    if zone.occupant_footprint is not None:
        record["occupant_footprint_m"] = _polygon(zone.occupant_footprint)
    return record


def _suspension(item: Any, product: Any) -> dict[str, Any] | None:
    from typehaus.resolve.suspension import suspension_draw

    draw = suspension_draw(item, product)
    if draw is None:
        return None
    record = {"z0_m": draw.z0_m, "z1_m": draw.z1_m, "cable_m": draw.cable_m,
              "canopy_m": draw.canopy_m, "canopy_thickness_m": draw.canopy_thickness_m,
              "from": item.suspended_from}
    if draw.points:
        record["points"] = [list(point) for point in draw.points]
    return record


def _mount(mount: Any) -> dict[str, Any] | None:
    if mount is None:
        return None
    return {"kind": mount.kind.value,
            "elevation_m": mount.elevation.meters if mount.elevation is not None else None,
            "drop_m": mount.drop.meters if mount.drop is not None else None,
            "recessed_into_host_surface": mount.recessed_into_host_surface}


def _resolved_openings(
    model: Any, type_metadata: dict[str, dict[str, Any]], prov_of: Any
) -> list[dict[str, Any]]:
    """Project hosted openings into the same read contract without weakening their topology."""
    wall_by_tag = {wall.tag: wall for wall in model.walls}
    records: list[dict[str, Any]] = []
    for opening in model.openings:
        wall = wall_by_tag.get(opening.host_wall)
        if wall is None:
            continue
        _origin, (ux, uy), (nx, ny), axis_length = wall_frame(wall)
        if axis_length <= 1e-9:
            continue
        center = opening_center(wall, opening)
        half_width, half_depth = opening.width_m / 2, wall.thickness_m / 2
        footprint = [(center[0] - ux * half_width - nx * half_depth,
                      center[1] - uy * half_width - ny * half_depth),
                     (center[0] + ux * half_width - nx * half_depth,
                      center[1] + uy * half_width - ny * half_depth),
                     (center[0] + ux * half_width + nx * half_depth,
                      center[1] + uy * half_width + ny * half_depth),
                     (center[0] - ux * half_width + nx * half_depth,
                      center[1] - uy * half_width + ny * half_depth)]
        metadata = type_metadata.get(opening.type_ref or "", {})
        records.append({
            "uid": opening.uid, "tag": opening.tag, "storey": wall.storey,
            "kind": opening.kind, "type": opening.type_ref, "domain": "opening", "room": None,
            "position_m": list(center), "z_m": wall.base_ref_z_m + opening.sill_m,
            "rotation": degrees(atan2(uy, ux)), "host": opening.host_wall,
            "attachment": None,
            "footprint": [list(point) for point in footprint],
            "required_clearances": [],
            "recommended_clearances": (
                [[list(point) for point in opening.swing_clearance]]
                if opening.swing_clearance else []),
            "framing_bumper": [list(point) for point in opening.framing_bumper], "ports": [],
            "plan_svg": metadata.get("plan_svg"), "model_glb": metadata.get("model_glb"),
            "model_primitive": metadata.get("model_primitive"),
            "provenance": prov_of(opening.tag),
        })
    return records
