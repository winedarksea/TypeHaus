"""The recessed outlet box behind a washer, drawn where the type's hot and cold ports are.

Illustrative envelope, not a maker's box; the standpipe is its own drain run.
"""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.model.enums import Service
from typehaus.model.placeable_symbols._frame import Part, box
from typehaus.model.placeables import ServicePort
from typehaus.quantities import M_PER_IN

BOX_MARGIN_IN = 3.0     # past each valve, and above and below them
BOX_DEPTH_IN = 3.5      # into the wall from its face
FACE_PROUD_IN = 1.0     # the ports sit this far behind the wall face
VALVE_IN = 1.25


def washer_outlet_parts(ports: Sequence[ServicePort]) -> tuple[Part, ...]:
    """Nothing without both a hot and a cold port."""
    water = {p.service: tuple(v.meters for v in p.position) for p in ports
             if p.service in (Service.WATER_HOT, Service.WATER_COLD)}
    if len(water) != 2:
        return ()
    hot, cold = water[Service.WATER_HOT], water[Service.WATER_COLD]
    x, y, z = ((a + b) / 2 for a, b in zip(hot, cold, strict=True))
    width = abs(hot[0] - cold[0]) + 2 * BOX_MARGIN_IN * M_PER_IN
    half = BOX_MARGIN_IN * M_PER_IN
    face = y - FACE_PROUD_IN * M_PER_IN
    depth = BOX_DEPTH_IN * M_PER_IN
    size = VALVE_IN * M_PER_IN
    parts = [box(x, face + depth / 2, z - half, z + half, width, depth, "plastic-white")]
    parts += [box(px, py - size / 2, pz - size / 2, pz + size / 2, size, size, "chrome")
              for px, py, pz in (hot, cold)]
    for part in parts:
        part["role"] = "washer:outlet-box"
    return tuple(parts)
