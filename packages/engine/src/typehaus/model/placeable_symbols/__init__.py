"""Generated plan symbols and 3D massing for catalog placeables — one geometry source.

TypeHaus ships every default placeable as a bare W×D×H rectangle: one ``<rect>`` on the 2D
canvas, one closed polyline on the sheets, one flat-coloured box in the viewer and in the glTF
export. The *imported asset* path (``plan_representation.svg`` / ``model_representation.glb``)
is the only escape hatch, and it needs a real product file per type.

This package is the default, no-asset-required alternative: a type names a ``plan_symbol`` and
gets a drawn plan glyph plus a boxy multi-colour massing. Geometry is generated **once, here,
in Python**, and streamed to every renderer as plain coordinate data through
``model/canvas.canvas_object_types()``. That deliberately does *not* follow the
``doorSymbols.ts`` ↔ ``door_symbols.py`` hand-mirrored precedent — ~30 glyphs are too many to
keep in sync by convention, and the UI's own rule is that it never re-measures the design.

Pure functions over floats, with no model imports, so ``model/canvas.py``, ``emit/draw/`` and
``emit/gltf/`` can all depend on it without a layering inversion.

``registry.py`` holds one row per name: the builder and the facts that follow from what it
draws. An unknown or ``None`` symbol yields ``()`` from both entry points.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typehaus.model.air_handler_installation import AirHandlerInstallation
    from typehaus.model.drain_trap import DrainTrapSetout
    from typehaus.model.placeables import ServicePort
    from typehaus.model.shower_assembly import ShowerAssemblySpec
    from typehaus.model.shower_enclosure import ShowerEnclosure

from typehaus.model.placeable_symbols import (  # noqa: F401 - each registers its symbols
    _kitchen_appliances,
    appliances,
    furniture,
    lighting,
    receptacles,
    switches,
)
from typehaus.model.placeable_symbols._access_panel import (
    flush_access_panel,
    snap_in_access_panel,
)
from typehaus.model.placeable_symbols._air_handler_installation import (
    installation_strokes,
    installed_parts,
)
from typehaus.model.placeable_symbols._ceramic_fan_heater import ceramic_fan_heater
from typehaus.model.placeable_symbols._fireplace_insert import fireplace_insert
from typehaus.model.placeable_symbols._fixed_ladder import fixed_ladder, fixed_ladder_flush
from typehaus.model.placeable_symbols._floor_hatch import floor_hatch
from typehaus.model.placeable_symbols._frame import (
    PART_COLORS,
    Part,
    Point,
    Stroke,
    lamp_role,
    part_hex,
    with_material_refs,
)
from typehaus.model.placeable_symbols._gfci_in_use_cover import (
    gfci_in_use_cover,
    gfci_in_use_cover_15a,
)
from typehaus.model.placeable_symbols._infrared_heater import infrared_heater
from typehaus.model.placeable_symbols._sheet_metal_plenum import plenum_parts, sheet_metal_plenum
from typehaus.model.placeable_symbols._thermostat import thermostat
from typehaus.model.placeable_symbols.plumbing import GENERIC_SHOWERS, shower, vanity
from typehaus.model.placeable_symbols.registry import (
    register_symbols,
    symbol_names,
    symbol_row,
)

__all__ = ["PART_COLORS", "Part", "Stroke", "lamp_role", "model_parts",
           "part_hex", "place_local", "plan_symbol_strokes", "symbol_geometry",
           "symbol_names"]

register_symbols({
    "receptacle-gfci-in-use-cover": gfci_in_use_cover,
    "receptacle-gfci-in-use-cover-15a": gfci_in_use_cover_15a,
    "infrared-heater": infrared_heater,
    "ceramic-fan-heater": ceramic_fan_heater,
    "thermostat": thermostat,
    "fireplace-insert": fireplace_insert,
})
register_symbols({
    "fixed-ladder": fixed_ladder,
    "fixed-ladder-flush": fixed_ladder_flush,
    "floor-hatch": floor_hatch,
}, ifc_parts=True)
register_symbols({
    "access-panel-flush": flush_access_panel,
    "access-panel-door": snap_in_access_panel,
})
register_symbols({"sheet-metal-plenum": sheet_metal_plenum}, ported_parts=plenum_parts)

# Strokes are height-independent by contract; this is what the plan entry point passes so a
# single builder can still compute its parts.
_NOMINAL_HEIGHT = 1.0


def symbol_geometry(symbol: str | None, width_m: float, depth_m: float, height_m: float,
                    *, shower_enclosure: ShowerEnclosure | None = None,
                    countertop_cutout: Sequence[Point] | None = None,
                    ) -> tuple[tuple[Stroke, ...], tuple[Part, ...]]:
    """Both halves of a symbol at a concrete size. ``()``/``()`` when it has no builder."""
    row = symbol_row(symbol)
    builder = row.builder if row is not None else None
    if shower_enclosure is not None and symbol in GENERIC_SHOWERS:
        builder = shower(**GENERIC_SHOWERS[symbol], enclosure=shower_enclosure)
    if countertop_cutout and symbol == "vanity":
        builder = vanity(countertop_cutout)
    if builder is None or width_m <= 0 or depth_m <= 0 or height_m <= 0:
        return (), ()
    return builder(float(width_m), float(depth_m), float(height_m))


def plan_symbol_strokes(symbol: str | None, width_m: float,
                        depth_m: float, *,
                        air_handler_installation: AirHandlerInstallation | None = None,
                        shower_enclosure: ShowerEnclosure | None = None,
                        countertop_cutout: Sequence[Point] | None = None,
                        ) -> tuple[Stroke, ...]:
    """The drawn plan glyph for ``symbol`` at a W×D footprint, in the local frame."""
    strokes = symbol_geometry(symbol, width_m, depth_m, _NOMINAL_HEIGHT,
                              shower_enclosure=shower_enclosure,
                              countertop_cutout=countertop_cutout)[0]
    if air_handler_installation is not None:
        strokes += installation_strokes(air_handler_installation, width_m, depth_m)
    return strokes


def model_parts(symbol: str | None, width_m: float, depth_m: float,
                height_m: float, *, shower_assembly: ShowerAssemblySpec | None = None,
                shower_enclosure: ShowerEnclosure | None = None,
                material_refs: Mapping[str, str] | None = None,
                ports: Sequence[ServicePort] = (),
                air_handler_installation: AirHandlerInstallation | None = None,
                drain_trap: DrainTrapSetout | None = None,
                countertop_cutout: Sequence[Point] | None = None,
                ) -> tuple[Part, ...]:
    """The generated 3D parts for ``symbol`` at a W×D×H size, in the local frame."""
    row = symbol_row(symbol)
    parts = (row.ported_parts(width_m, depth_m, height_m, ports)
             if row is not None and row.ported_parts
             else symbol_geometry(symbol, width_m, depth_m, height_m,
                                  shower_enclosure=shower_enclosure,
                                  countertop_cutout=countertop_cutout)[1])
    if air_handler_installation is not None:
        parts = installed_parts(parts, air_handler_installation, width_m, depth_m, height_m)
    if drain_trap is not None and row is not None and row.trapped_parts:
        parts = row.trapped_parts(drain_trap, width_m, depth_m, height_m)
    if shower_assembly is not None:
        from typehaus.model.placeable_symbols._shower_hardware import shower_hardware_parts

        # Generic shells fit their catalog box. An assembly's actual end-face setout
        # puts the thin surround behind the control plane instead of burying its trim.
        parts = tuple({**part, "center": (
            part["center"][0] + math.copysign(part["size"][0], part["center"][0]),
            *part["center"][1:])} if part.get("role") == "shower:end-wall" else part
                      for part in parts)
        parts += shower_hardware_parts(shower_assembly)
    return with_material_refs(parts, material_refs)


def place_local(points: Sequence[Point], position: tuple[float, float],
                rotation_degrees: float) -> list[Point]:
    """Lift local-frame points into plan space.

    Mirrors ``resolve/placeables._transformed_polygon`` exactly — the resolver bakes rotation
    into ``footprint`` but not into symbol geometry, so every consumer applies the same
    rotate-then-translate here instead of re-deriving it.
    """
    radians = math.radians(rotation_degrees)
    cos, sin = math.cos(radians), math.sin(radians)
    return [(position[0] + x * cos - y * sin, position[1] + x * sin + y * cos)
            for x, y in points]
