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
    from typehaus.model.placeables import ServicePort
    from typehaus.model.shower_assembly import ShowerAssemblySpec
    from typehaus.model.shower_enclosure import ShowerEnclosure

from typehaus.model.fixture_class import FixtureClass
from typehaus.model.placeable_symbols import (  # noqa: F401 - each registers its symbols
    _kitchen_appliances,
    _sektion_kitchen,
    _sektion_vallstena,
    appliances,
    furniture,
    lighting,
    receptacles,
    switches,
)
from typehaus.model.placeable_symbols._badger_disposal import (
    badger_disposal,
    badger_disposal_with_dearborn_trap,
)
from typehaus.model.placeable_symbols._broan_hood import broan_recirculating_hood
from typehaus.model.placeable_symbols._ceramic_fan_heater import ceramic_fan_heater
from typehaus.model.placeable_symbols._eg4_storage import eg4_12kpv, eg4_wallmount_indoor
from typehaus.model.placeable_symbols._electric_hoist import electric_hoist
from typehaus.model.placeable_symbols._erv_wall_hood import erv_wall_hood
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
from typehaus.model.placeable_symbols._goodman_furnace import (
    goodman_capta_coil,
    goodman_gm9s96,
)
from typehaus.model.placeable_symbols._gree_flexx import gree_flexx_horizontal
from typehaus.model.placeable_symbols._gree_flexx_outdoor import gree_flexx_outdoor
from typehaus.model.placeable_symbols._ibtb_bar import ibtb_bar
from typehaus.model.placeable_symbols._imo_rsd_initiator import imo_ess_rsd01
from typehaus.model.placeable_symbols._infrared_heater import infrared_heater
from typehaus.model.placeable_symbols._led_controller import (
    gledopto_gl_c_001p,
    ikea_tradfri_driver,
    nema_4x_box,
)
from typehaus.model.placeable_symbols._led_driver_jbox import diode_odx_j
from typehaus.model.placeable_symbols._led_driver_potted import meanwell_hlg_100h
from typehaus.model.placeable_symbols._meter_main import meter_main_class320
from typehaus.model.placeable_symbols._midnite_mnspd import midnite_mnspd
from typehaus.model.placeable_symbols._nema_3r_boxes import comms_entrance_box, pv_junction_box
from typehaus.model.placeable_symbols._pan_tilt_camera import reolink_omvi_3i_ceiling
from typehaus.model.placeable_symbols._reolink_doorbell import reolink_doorbell_d340p
from typehaus.model.placeable_symbols._sheet_metal_plenum import plenum_parts, sheet_metal_plenum
from typehaus.model.placeable_symbols._siemens_fs140 import siemens_fs140
from typehaus.model.placeable_symbols._sunnersta import sunnersta_frame
from typehaus.model.placeable_symbols._swanstone_flex import swanstone_flex
from typehaus.model.placeable_symbols._thermostat import thermostat
from typehaus.model.placeable_symbols._unifi_access_point import (
    unifi_u6_pro_ceiling,
    unifi_u6_pro_wall,
)
from typehaus.model.placeable_symbols.plumbing import NEO_ANGLE_CUT_FRACTION, shower
from typehaus.model.placeable_symbols.registry import (
    register_symbols,
    symbol_names,
    symbol_row,
)

__all__ = ["PART_COLORS", "Part", "Stroke", "lamp_role", "model_parts",
           "part_hex", "place_local", "plan_symbol_strokes", "symbol_geometry",
           "symbol_names"]

# The two generic shower glyphs and their corner cut, redrawn off a ShowerEnclosure.
_GENERIC_SHOWERS = {"shower": None, "shower-neo-angle": NEO_ANGLE_CUT_FRACTION}
register_symbols({
    "receptacle-gfci-in-use-cover": gfci_in_use_cover,
    "receptacle-gfci-in-use-cover-15a": gfci_in_use_cover_15a,
    "eg4-12kpv": eg4_12kpv,
    "eg4-wallmount-indoor-280ah": eg4_wallmount_indoor,
    "renewaire-fa8-wall-hood": erv_wall_hood,
    "infrared-heater": infrared_heater,
    "ceramic-fan-heater": ceramic_fan_heater,
    "thermostat": thermostat,
    "reolink-omvi-3i-ceiling": reolink_omvi_3i_ceiling,
    "insinkerator-badger-5": badger_disposal,
    "badger-5-with-dearborn-p9703wbg": badger_disposal_with_dearborn_trap,
    "fireplace-insert": fireplace_insert,
    "goodman-gm9s96-upflow": goodman_gm9s96,
    "goodman-capta-coil": goodman_capta_coil,
    "gree-flexx-ultra-24-horizontal": gree_flexx_horizontal,
    "gree-flexx-ultra-24-outdoor": gree_flexx_outdoor,
    "sheet-metal-plenum": sheet_metal_plenum,
    "meanwell-hlg-100h": meanwell_hlg_100h,
    "diode-odx-j": diode_odx_j,
    "gledopto-gl-c-001p": gledopto_gl_c_001p,
    "ikea-tradfri-driver": ikea_tradfri_driver,
    "nema-4x-box": nema_4x_box,
    "imo-ess-rsd01": imo_ess_rsd01,
    "siemens-fs140": siemens_fs140,
    "midnite-mnspd": midnite_mnspd,
    "meter-main-class320": meter_main_class320,
    "nvent-erico-ibtb": ibtb_bar,
    "comms-entrance-box": comms_entrance_box,
    "pv-junction-box": pv_junction_box,
    "reolink-d340p-doorbell": reolink_doorbell_d340p,
})
register_symbols({
    "electric-hoist": electric_hoist,
    "unifi-u6-pro-ceiling": unifi_u6_pro_ceiling,
    "unifi-u6-pro-wall": unifi_u6_pro_wall,
    "fixed-ladder": fixed_ladder,
    "fixed-ladder-flush": fixed_ladder_flush,
    "floor-hatch": floor_hatch,
    "sunnersta-frame": sunnersta_frame,
}, ifc_parts=True)
register_symbols({"broan-bwp1304ss-recirculating": broan_recirculating_hood},
                 fixture_class=FixtureClass.RANGE_HOOD)
register_symbols({"swanstone-flex-3636": swanstone_flex},
                 fixture_class=FixtureClass.SHOWER, ifc_parts=True)

# Strokes are height-independent by contract; this is what the plan entry point passes so a
# single builder can still compute its parts.
_NOMINAL_HEIGHT = 1.0


def symbol_geometry(symbol: str | None, width_m: float, depth_m: float, height_m: float,
                    *, shower_enclosure: ShowerEnclosure | None = None,
                    ) -> tuple[tuple[Stroke, ...], tuple[Part, ...]]:
    """Both halves of a symbol at a concrete size. ``()``/``()`` when it has no builder."""
    row = symbol_row(symbol)
    builder = row.builder if row is not None else None
    if shower_enclosure is not None and symbol in _GENERIC_SHOWERS:
        builder = shower(corner_cut_fraction=_GENERIC_SHOWERS[symbol], enclosure=shower_enclosure)
    if builder is None or width_m <= 0 or depth_m <= 0 or height_m <= 0:
        return (), ()
    return builder(float(width_m), float(depth_m), float(height_m))


def plan_symbol_strokes(symbol: str | None, width_m: float,
                        depth_m: float, *,
                        air_handler_installation: AirHandlerInstallation | None = None,
                        shower_enclosure: ShowerEnclosure | None = None,
                        ) -> tuple[Stroke, ...]:
    """The drawn plan glyph for ``symbol`` at a W×D footprint, in the local frame."""
    strokes = symbol_geometry(symbol, width_m, depth_m, _NOMINAL_HEIGHT,
                              shower_enclosure=shower_enclosure)[0]
    if air_handler_installation is not None and symbol == "gree-flexx-ultra-24-horizontal":
        from typehaus.model.placeable_symbols._flexx_installation import installation_strokes

        strokes += installation_strokes(air_handler_installation, width_m, depth_m)
    return strokes


def model_parts(symbol: str | None, width_m: float, depth_m: float,
                height_m: float, *, shower_assembly: ShowerAssemblySpec | None = None,
                shower_enclosure: ShowerEnclosure | None = None,
                material_refs: Mapping[str, str] | None = None,
                ports: Sequence[ServicePort] = (),
                air_handler_installation: AirHandlerInstallation | None = None,
                ) -> tuple[Part, ...]:
    """The generated 3D parts for ``symbol`` at a W×D×H size, in the local frame."""
    parts = (plenum_parts(width_m, depth_m, height_m, ports)
             if symbol == "sheet-metal-plenum"
             else symbol_geometry(symbol, width_m, depth_m, height_m,
                                  shower_enclosure=shower_enclosure)[1])
    if air_handler_installation is not None and symbol == "gree-flexx-ultra-24-horizontal":
        from typehaus.model.placeable_symbols._flexx_installation import installed_flexx_parts
        from typehaus.model.placeable_symbols._gree_flexx import CABINET_IN

        parts = installed_flexx_parts(gree_flexx_horizontal(*CABINET_IN)[1],
                                      air_handler_installation, width_m, depth_m, height_m)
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
