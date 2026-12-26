"""A catalog type's drawn geometry: its plan strokes and its 3D parts, off every spec it carries.

The one place that decides which builder draws a type. The viewer, glTF, IFC, the self-diff and
the checks only place and colour what comes back, so a new spec-driven builder is added here.
Everything is in the symbol's local frame (``placeable_symbols.place_local`` lifts it into plan).
"""

from __future__ import annotations

from typing import Any

from typehaus.model.placeable_symbols import (
    Part,
    Stroke,
    model_parts,
    plan_symbol_strokes,
    symbol_row,
)
from typehaus.model.placeable_symbols._frame import is_counter_part
from typehaus.model.symbol_lookup import model_symbol_for
from typehaus.model.types import EquipmentType


def _size_m(item: Any) -> tuple[float, float, float] | None:
    footprint, height = getattr(item, "footprint", None), getattr(item, "height", None)
    if footprint is None:
        return None
    return (*(side.meters for side in footprint), height.meters if height is not None else 0.0)


def _cutout_m(item: Any) -> tuple[tuple[float, float], ...] | None:
    """The type's countertop hole in local metres, ``None`` when it authors none."""
    cutout = getattr(item, "countertop_cutout", None)
    return tuple(p.xy_m for p in cutout.points) if cutout is not None else None


def type_parts(item: Any, *, slab_hosted: bool = False) -> tuple[Part, ...]:
    """The type's 3D parts, ``()`` when nothing draws it.

    ``slab_hosted`` drops the symbol's own counter: a countertop slab draws it instead. A part
    with ``material_coloured`` is a made board or pad: its colour is its material's own.
    """
    if getattr(item, "built_in_bench", None) is not None:
        from typehaus.model.bench_parts import bench_parts

        return tuple({**part.geometry, "material_ref": part.material_ref, "role": part.name,
                      "material_coloured": True,
                      "grain_axis": (0, 0, 1) if part.grain_direction == "vertical"
                      else (1, 0, 0)} for part in bench_parts(item.built_in_bench))
    if getattr(item, "built_in_bookcase", None) is not None:
        from typehaus.model.built_in_bookcase import built_in_bookcase_parts

        return tuple({"center": part.center, "size": part.size, "color": "wood",
                      "points": tuple(part.outline), "shape": "board", "role": part.role,
                      "bay_index": part.bay_index,
                      **({"material_ref": part.material_ref, "material_coloured": True}
                         if part.material_ref else {})}
                     for part in built_in_bookcase_parts(item.built_in_bookcase))
    size = _size_m(item)
    if size is None:
        return ()
    if getattr(item, "track_lighting", None) is not None:
        from typehaus.model.placeable_symbols._track_lighting import track_geometry

        parts = track_geometry(item.track_lighting)[1]
    elif getattr(item, "curtain_track", None) is not None:
        from typehaus.model.placeable_symbols._curtain_track import curtain_track_type_geometry

        parts = curtain_track_type_geometry(item)[1]
    else:
        parts = model_parts(
            model_symbol_for(item), *size,
            air_handler_installation=getattr(item, "air_handler_installation", None),
            countertop_cutout=_cutout_m(item),
            drain_trap=getattr(item, "drain_trap", None),
            shower_assembly=getattr(item, "shower_assembly", None),
            shower_enclosure=getattr(item, "shower_enclosure", None),
            ports=getattr(item, "ports", ()),
            material_refs=getattr(getattr(item, "model_representation", None),
                                  "material_refs", None))
    return tuple(part for part in parts if not is_counter_part(part)) if slab_hosted else parts


def type_strokes(item: Any) -> tuple[Stroke, ...]:
    """The type's drawn plan glyph, ``()`` when it has none."""
    bench = getattr(item, "built_in_bench", None)
    if bench is not None:
        width, depth = bench.width.meters / 2, bench.overall_depth_m / 2
        return ({"points": ((-width, -depth), (width, -depth), (width, depth), (-width, depth)),
                 "closed": True, "weight": 0.18, "fill": None},)
    if getattr(item, "built_in_bookcase", None) is not None:
        # Board outlines let plan outputs show the stepped run and bay divisions instead
        # of a furniture bounding box.  Horizontal boards coincide in plan, so only backs,
        # dividers and closed-base fronts carry the drafting signal.
        return tuple({"points": part["points"], "closed": True, "weight": 0.18, "fill": None}
                     for part in type_parts(item)
                     if part["role"] in {"back", "divider", "front_panel"})
    size = _size_m(item)
    if size is None:
        return ()
    if getattr(item, "track_lighting", None) is not None:
        from typehaus.model.placeable_symbols._track_lighting import track_geometry

        return track_geometry(item.track_lighting)[0]
    if getattr(item, "curtain_track", None) is not None:
        from typehaus.model.placeable_symbols._curtain_track import curtain_track_type_geometry

        return curtain_track_type_geometry(item)[0]
    return plan_symbol_strokes(
        getattr(item, "plan_symbol", None), *size[:2],
        air_handler_installation=getattr(item, "air_handler_installation", None),
        shower_enclosure=getattr(item, "shower_enclosure", None),
        countertop_cutout=_cutout_m(item))


def is_horizontal_air_handler(item: EquipmentType) -> bool:
    """Laid flat over a pan: it states that installation, or its drawing says it owes one."""
    if item.air_handler_installation is not None:
        return True
    row = symbol_row(model_symbol_for(item))
    return row is not None and row.horizontal_air_handler


def draws_ifc_parts(item: Any) -> bool:
    """Whether the IFC body is the type's parts, not the prism of its footprint: a spec builds
    it, the equipment names its own 3D symbol, or its symbol's row says so."""
    if isinstance(item, EquipmentType) and getattr(
            item.model_representation, "symbol", None):
        return True
    if any(getattr(item, spec, None) is not None for spec in
           ("built_in_bench", "track_lighting", "curtain_track", "shower_assembly",
            "air_handler_installation")):
        return True
    row = symbol_row(model_symbol_for(item))
    return row is not None and row.ifc_parts
