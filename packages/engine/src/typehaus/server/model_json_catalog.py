"""The authoring catalog and the variant catalog — what the house *could* be.

The rest of model.json describes the resolved house; this describes the palette the editor
draws from (window/door products, occupancies, materials, every resolved assembly) and the
named alternatives ``variants.toml`` declares. Split out because the two answer the same
question at different scales and neither is derived from resolved geometry: both are read
straight off the plan's library, so they change when the *library* changes, not when the
house does.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

from typehaus.model.canvas import canvas_object_types
from typehaus.resolve.model import ResolvedModel
from typehaus.server.model_json_mesh import mesh_json
from typehaus.server.model_json_shared import _enum_value, _provenance
from typehaus.source.provenance import Provenance

if TYPE_CHECKING:
    from typehaus.diff.variant_combine import CombinedVariant
    from typehaus.diff.variants import VariantCatalog


def load_variant_catalog(house_dir: Path | str | None) -> dict[str, Any]:
    """The payload's ``variants`` block for ``house_dir`` as drawn: what the picker offers.

    A house without a ``variants.toml`` declares none. A malformed one says why in ``error``
    rather than take down model.json emission (GET /model and the offline PWA ride on it).
    """
    from typehaus.diff.variants import VariantCatalog, load_catalog

    if house_dir is None:
        return variants_json(VariantCatalog())
    try:
        return variants_json(load_catalog(Path(house_dir)))
    except Exception as exc:  # noqa: BLE001 — reported in the payload, never breaks it
        return {**variants_json(VariantCatalog()), "error": str(exc)}


def variants_json(catalog: VariantCatalog,
                  selected: CombinedVariant | None = None) -> dict[str, Any]:
    """What ``variants.toml`` declares, plus the picks this model was built with."""
    return {
        "areas": [area.as_dict() for area in catalog.areas],
        "declared": [spec.as_dict() for spec in catalog.variants],
        "picks": list(selected.picks) if selected else [],
        "notes": list(selected.notes) if selected else [],
    }


def _catalog(model: ResolvedModel, provenance: Provenance | None) -> dict[str, Any]:
    """The authoring palette the UI's placement + assembly tools draw from.

    Everything the editor can *add* — window/door product types, the occupancy vocabulary,
    every library + project assembly with its resolved layer stack, and the material list —
    surfaced from the plan's :class:`~typehaus.model.plan.Library` so the client never has to
    hard-code a catalog. ``editable`` flags assemblies authored in the house's ``plan/``
    (provenance-tracked, so a layer edit can write back) versus shared ``library/`` presets
    the editor must duplicate before tweaking.
    """
    from typehaus.model.enums import Occupancy

    lib = model.plan.library
    from typehaus.resolve.door_product_spec import house_trim_standard

    standard = house_trim_standard(model.plan)
    assemblies: list[dict[str, Any]] = []
    for asm in lib.assemblies:
        resolved = lib.resolve_assembly(asm.tag)
        if resolved is None:
            continue
        prov = _provenance(provenance, asm.tag)
        assemblies.append({
            "tag": asm.tag,
            "editable": bool(prov and prov["editable"]),
            "provenance": prov,
            "stc": resolved.stc,
            "variant_of": asm.variant_of,
            "layers": [
                {"name": ly.name, "material": ly.material_ref,
                 "function": _enum_value(ly.function), "thickness_m": ly.thickness.meters}
                for ly in resolved.layers
            ],
        })
    return {
        "window_types": [
            {"tag": wt.tag, "width_m": wt.width.meters, "height_m": wt.height.meters,
             "operation": wt.operation, "product_ref": wt.product_ref}
            for wt in lib.window_types
        ],
        "door_types": [
            {"tag": dt.tag, "width_m": dt.width.meters, "height_m": dt.height.meters,
             "hardware": [dict(role=item.role, product_ref=item.product_ref,
                               quantity=item.quantity,
                               height_m=item.height.meters if item.height else None,
                               installation=item.installation) for item in dt.hardware],
             "jamb_framing": dt.jamb_framing.model_dump() if dt.jamb_framing else None,
             "field_finish": dt.field_finish,
             "operation": dt.operation, "exterior": dt.exterior, "glazed": dt.glazed,
             "frame_material_ref": dt.frame_material_ref, "leaf_material_ref": dt.leaf_material_ref,
             "rough_opening": ({"width_m": dt.rough_opening.width.meters,
                                "height_m": dt.rough_opening.height.meters}
                               if dt.rough_opening else None),
             "center_post": dt.center_post,
             # What placement turns into an opening start: the RO this type derives or
             # publishes (a pocket's passage). The viewer never re-derives it.
             "rough_w_m": _type_sizing(dt, standard).passage_w_m,
             "catalog_dimensions": ({
                 "unit_width_m": dt.catalog_dimensions.unit_width.meters,
                 "unit_height_m": dt.catalog_dimensions.unit_height.meters,
                 "source_url": dt.catalog_dimensions.source_url,
                 "source_drawing": dt.catalog_dimensions.source_drawing,
                 "assembly_confirmed": dt.catalog_dimensions.assembly_confirmed,
             } if dt.catalog_dimensions else None),
             "trimless": dt.trimless, "leaf_set": dt.leaf_set, "product_ref": dt.product_ref,
             **_door_facts(dt, standard),
             "bookcase_door": (None if dt.bookcase_door is None else {
                 "body_width_m": dt.bookcase_door.body_width.meters,
                 "body_height_m": dt.bookcase_door.body_height.meters,
                 "body_depth_m": dt.bookcase_door.body_depth.meters,
                 "casing_overall_width_m": dt.bookcase_door.casing_overall_width.meters,
                 "clear_passage_width_m": dt.bookcase_door.clear_passage_width.meters,
                 "hinge_side_clearance_m": dt.bookcase_door.hinge_side_clearance.meters,
                 "casing_lap_m": dt.bookcase_door.casing_lap.meters,
                 "clearance_envelope": {
                     "kind": "published_installation_clearance",
                     "hinge_side_m": dt.bookcase_door.hinge_side_clearance.meters,
                     "calculated_pivot_sweep": False,
                 },
                 "mounting_face": dt.bookcase_door.mounting_face,
                 "material_ref": dt.bookcase_door.material_ref,
                 "source": dt.bookcase_door.source,
             })}
            for dt in lib.door_types
        ],
        # The chosen-product catalog (model/product.py): identity only, and deliberately
        # no price — dollars reach the UI through the BOM, never through the palette. The
        # referring entries below carry ``product_ref``; this is what a ref resolves to.
        "products": [
            {"tag": pr.tag, "brand": pr.brand, "model": pr.model, "name": pr.name,
             "sku": pr.sku, "url": pr.url, "source": pr.source}
            for pr in lib.products
        ],
        # Trim profiles a solid's ``product`` key names, so the inspector can say "PBR Jamb".
        "trim_profiles": _used_trim_profiles(model),
        # Which type each guard names, so a railing's solids (host_ref = tag) reach its product.
        "railings": _railing_type_refs(model),
        "railing_types": [
            {"tag": rt.tag, "name": rt.name, "product_ref": rt.product_ref}
            for rt in lib.railing_types
        ],
        "plant_types": _used_plant_types(model),
        "occupancies": [o.value for o in Occupancy],
        # ``color``/``finish`` are the authored *appearance* of a material. Without them the
        # viewer can only guess a material's look from substrings in its tag (nordic/palette
        # familyOf), which cannot distinguish white brick from red — so they ship with the
        # catalog and take precedence there. ``hatch`` deliberately stays out: it is the 2D
        # cut-pattern key and already disagrees with the 3D family (face brick hatches as
        # "concrete"), so feeding it to the viewer would mis-classify masonry.
        # Both vapour fields cross the boundary, and they are not interchangeable:
        # ``permeability_perm_in`` is perm-*inch* (permeability, scales with depth) while
        # ``vapor_permeance_perms`` is the finished product's ASTM E96 permeance and takes
        # precedence. A consumer that saw only the first would divide a whole-sheet rating by a
        # thickness and invent a number nobody measured — so the resolution rule travels with
        # them (Material.vapor_permeance_at, mirrored in ui/src/model/vapor.ts). ``source`` rides
        # along because an unsourced permeance and a sourced one are not equally actionable.
        "materials": [
            {"tag": mat.tag, "name": mat.name, "r_per_inch": mat.r_per_inch,
             "permeability_perm_in": mat.permeability_perm_in,
             "vapor_permeance_perms": mat.vapor_permeance_perms,
             "density": mat.density, "source": mat.source,
             "color": mat.color, "paint_color": mat.paint_color, "finish": mat.finish,
             "coating": mat.coating,
             "species": mat.species, "wood_surface": mat.wood_surface,
             "milling_profile": mat.milling_profile,
             "surface": mat.surface.model_dump(mode="json") if mat.surface else None,
             "panel_face_grade": mat.panel_face_grade, "panel_core": mat.panel_core,
             "panel_veneer_species": mat.panel_veneer_species,
             "panel_nominal_thickness_in": mat.panel_nominal_thickness_in,
             "finish_thickness_in": mat.finish_thickness_in,
             "product_ref": mat.product_ref}
            for mat in lib.materials
        ],
        "assemblies": assemblies,
    }


def _used_trim_profiles(model: ResolvedModel) -> list[dict[str, Any]]:
    """Identity of the manufacturer trim profiles the model's solids actually reference."""
    from typehaus.library.trim.catalog import trim_profiles

    profiles = trim_profiles(model.plan)
    keys = sorted({solid.product for solid in model.solids if solid.product in profiles})
    return [{"key": key, "name": profiles[key].name, "maker": profiles[key].maker,
             "custom": profiles[key].custom,
             "part_numbers": sorted({row[3] for row in profiles[key].part_numbers})}
            for key in keys]


def _used_plant_types(model: ResolvedModel) -> list[dict[str, Any]]:
    """Names of the plant types actually planted: what a plant's ``type_ref`` resolves to."""
    planted = {plant.type_ref for plant in model.plants}
    return [{"tag": pt.tag, "botanical_name": pt.botanical_name, "cultivar": pt.cultivar,
             "common_name": pt.common_name}
            for pt in model.plan.library.plant_types if pt.tag in planted]


def _railing_type_refs(model: ResolvedModel) -> list[dict[str, Any]]:
    from typehaus.model.structure import Railing

    return [{"tag": el.tag, "type_ref": el.type_ref}
            for storey in model.plan.storeys
            for el in model.plan.storey_elements(storey.tag) if isinstance(el, Railing)]


def catalog_json(
    model: ResolvedModel,
    provenance: Provenance | None,
    variants: dict[str, Any] | None,
    types: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """The payload's catalog tail: the declared variants plus the authoring palette."""
    return {
        # Always present, so the UI reads one stable key (→ load_variant_catalog).
        "variants": variants if variants is not None else load_variant_catalog(None),
        "catalog": {**_catalog(model, provenance), **_placed_types(model, types)},
    }


def placed_type_tags(model: ResolvedModel) -> set[str]:
    return {item.type_ref for item in model.canvas_objects}


def _placed_types(model: ResolvedModel, types: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Every product type, with 3D parts only where something places it.

    A part's mesh moves to the shared ``meshes`` table and the part keeps its
    ``mesh_index``: the same bowl or rod recurs across types, and an unplaced type's massing
    was megabytes nothing drew. Plan strokes and metadata stay on every type. The items
    are mutated, so ``types`` must be this call's own copy.
    """
    placed = placed_type_tags(model)
    meshes: list[dict[str, Any]] = []
    indices: dict[tuple, int] = {}
    if types is None:
        types = canvas_object_types(model.plan, parts_for=placed)
    for item in types:
        if item["tag"] not in placed:
            item.pop("model_parts", None)
            continue
        for part in item.get("model_parts", ()):
            mesh = part.pop("mesh", None)
            if mesh is None:
                continue
            encoded = mesh_json(mesh["positions"], mesh["triangles"], mesh.get("normals"))
            key = (tuple(encoded["positions"]), tuple(encoded["triangles"]),
                   tuple(encoded.get("normals", ())))
            if key not in indices:
                indices[key] = len(meshes)
                meshes.append(encoded)
            part["mesh_index"] = indices[key]
    return {"canvas_object_types": types, "meshes": meshes}


def _door_facts(door_type, standard) -> dict[str, Any]:
    """What a door is bought as and how it hangs, for the inspector's door rows."""
    from typehaus.resolve.door_sizing import door_undercut_m

    spec = door_type.bypass_door
    # No undercut: a track hangs it, or its own frame holds it off the sill.
    track = (door_type.operation in ("slide", "bifold", "overhead")
             or door_type.access_frame is not None)
    return {
        "core": door_type.core, "function": door_type.function,
        "leaf_thickness_m": (door_type.leaf_thickness.meters
                             if door_type.leaf_thickness else None),
        "bottom_seal": door_type.bottom_seal, "self_closing": door_type.self_closing,
        "tempered": door_type.tempered, "fire_rating_minutes": door_type.fire_rating_minutes,
        "pocket_frame": door_type.pocket_frame,
        "undercut_m": None if track or door_type.exterior else door_undercut_m(
            door_type, standard),
        "bypass_door": None if spec is None else {
            "product_ref": spec.product_ref, "overlap_m": spec.overlap.meters,
            "lane_pitch_m": spec.lane_pitch.meters,
            "head_over_leaf_m": spec.head_over_leaf.meters,
            "floor_clearance_m": spec.floor_clearance.meters, "source": spec.source},
    }


def _type_sizing(door_type, standard):
    """A type's sizing at a bare opening: no hold, no floor build-up (width only)."""
    from types import SimpleNamespace

    from typehaus.resolve.door_sizing import door_sizing

    return door_sizing(SimpleNamespace(), door_type, standard, None, 0.0)
