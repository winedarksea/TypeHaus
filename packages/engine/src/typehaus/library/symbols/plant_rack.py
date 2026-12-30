"""Irrigation rack: Regency 460EG1236K22 wire shelving, two pumps below, a closed box above.

Shelving (36 x 12, 27 in posts, 3/4 in feet) and enclosure (VEVOR SP-CAG-435320) are at
published sizes. Pumps, strainers, filters, gauges, hoses and cords are approximate.
Local -y is the front; the suction side (+y) faces the reservoir.
"""

from typehaus.library.symbols.plant_reservoir import _box, _role, _scaled, _tube
from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import rect
from typehaus.model.placeable_symbols._round_hardware import round_cylinder
from typehaus.model.placeable_symbols.registry import register_symbol
from typehaus.quantities import M_PER_IN

RACK_IN = (36.0, 12.0, 27.75)
BOX_IN = (20.87, 7.87, 16.92)  # enclosure width, depth, height
LOWER_Z, UPPER_Z = 3.5, 10.5  # shelf top surfaces
SHELF_DROP = 1.25  # edge truss depth
BOX_FRONT = -5.0
WIRE = "epoxy-green"


def _round(x, y, z, radius, length, axis, color, role):
    center = (x * M_PER_IN, y * M_PER_IN, z * M_PER_IN)
    return _role(
        round_cylinder(center, radius * M_PER_IN, length * M_PER_IN, axis=axis, color=color), role
    )


def _shelving():
    role = "irrigation:rack"
    parts = []
    for x in (-17.25, 17.25):
        for y in (-5.25, 5.25):
            parts.append(_round(x, y, 0.375, 0.75, 0.75, 2, "metal", "irrigation:foot"))
            parts.append(_round(x, y, 14.25, 0.5, 27, 2, WIRE, "irrigation:upright"))
            parts += [
                _round(x, y, top - SHELF_DROP / 2, 0.7, 1.5, 2, WIRE, role)
                for top in (LOWER_Z, UPPER_Z)
            ]
    for top in (LOWER_Z, UPPER_Z):
        high, low = top - 0.14, top - SHELF_DROP + 0.14
        parts += [_box(x, 0, top - 0.14, top, 0.14, 11.5, WIRE, role) for x in range(-15, 16)]
        parts += [_box(0, y, top - 0.3, top - 0.14, 34.5, 0.16, WIRE, role) for y in (-2, 2)]
        for z in (high, low):
            parts += [_box(0, y, z - 0.14, z + 0.14, 34.5, 0.28, WIRE, role) for y in (-5.75, 5.75)]
            parts += [
                _box(x, 0, z - 0.14, z + 0.14, 0.28, 11.5, WIRE, role) for x in (-17.25, 17.25)
            ]
        for y in (-5.75, 5.75):
            zigzag = [(-17 + i * 34 / 16, y, high if i % 2 else low) for i in range(17)]
            parts += _tube(zigzag, role, WIRE, 0.1)
    return parts


def _zone(s):
    """One pump with its inlet strainer, outlet filter, gauge and hoses; ``s`` mirrors it."""
    z = LOWER_Z + 2.4  # motor and port axis
    port = s * 8.5  # between shelf wires, so the riser passes through
    parts = [
        _box(s * x, y, LOWER_Z, LOWER_Z + 0.5, 0.8, 0.8, "metal-black", "irrigation:pump-feet")
        for x in (3.5, 8.5)
        for y in (-1.7, 1.7)
    ]
    parts += [
        _box(s * 6, 0, LOWER_Z + 0.5, LOWER_Z + 0.65, 6.5, 4.5, "metal", "irrigation:pump-feet"),
        _round(s * 4.6, 0, z, 1.75, 5.5, 0, "appliance-steel", "irrigation:pump"),
        _round(s * 4.6, 0, z, 1.77, 3.2, 0, "appliance-white", "irrigation:pump-label"),
        _round(s * 1.6, 0, z, 1.45, 0.5, 0, "metal-black", "irrigation:pump-cap"),
        _box(
            s * 8.75,
            0,
            LOWER_Z + 0.1,
            LOWER_Z + 4.5,
            2.8,
            4.5,
            "metal-black",
            "irrigation:pump-head",
        ),
        _round(s * 10.4, 0, z, 1.6, 0.5, 0, "metal-black", "irrigation:pump-head"),
        _round(port, 2.6, z, 0.45, 0.7, 1, "plastic-gray", "irrigation:port"),
        _round(port, -2.6, z, 0.45, 0.7, 1, "plastic-gray", "irrigation:port"),
        # 255-323 twist-on strainer: black cap, clear bowl.
        _round(port, 3.2, z, 1.05, 0.5, 1, "metal-black", "irrigation:strainer"),
        _round(port, 4.0, z, 0.9, 1.3, 1, "glass", "irrigation:strainer-bowl"),
        # RBY075MPTX inline wye filter and the pressure test tee with its dial.
        _round(s * 12.9, -4.6, z, 0.75, 2.6, 0, "metal-black", "irrigation:filter"),
        _round(s * 11.4, -4.6, z, 0.55, 0.5, 0, "plastic-gray", "irrigation:filter-thread"),
        _round(s * 14.4, -4.6, z, 0.55, 0.5, 0, "plastic-gray", "irrigation:filter-thread"),
        _round(s * 15.7, -4.6, z, 0.5, 1.0, 0, "plastic-gray", "irrigation:test-tee"),
        _round(s * 15.7, -4.6, z + 0.9, 0.2, 1.0, 2, "chrome", "irrigation:test-tee"),
        _round(s * 15.7, -4.6, z + 2.2, 0.9, 0.8, 1, "chrome", "irrigation:gauge"),
        _round(s * 15.7, -5.03, z + 2.2, 0.75, 0.06, 1, "appliance-white", "irrigation:gauge-face"),
    ]
    parts += _tube(
        ((s * 12.6, -4.6, z), (s * 13.6, -4.6, z - 1.5)), "irrigation:filter", "metal-black", 0.45
    )
    parts += _tube(
        ((port, 4.6, z), (port, 5.0, z), (port, 5.0, 18), (port, 5.9, 18)),
        "irrigation:suction",
        radius=0.38,
    )
    parts += _tube(
        ((port, -2.9, z), (port, -4.6, z), (s * 11.2, -4.6, z)), "irrigation:outlet", radius=0.38
    )
    parts += _tube(
        (
            (s * 16.2, -4.6, z),
            (s * 16.2, 4.9, z),
            (s * 16.2, 4.9, 27.4),
            (s * 16.2, 5.9, 27.4),
        ),
        "irrigation:outlet",
        radius=0.35,
    )
    # Motor harness: box gland, down through the shelf, over the pump head to the motor.
    parts += _tube(
        (
            (s * 11, -0.5, 12.5),
            (s * 11.5, -0.5, 12.5),
            (s * 11.5, -0.5, 8.7),
            (s * 3, -0.5, 8.7),
            (s * 3, -0.5, z + 1.7),
        ),
        "irrigation:harness",
        radius=0.18,
    )
    return parts


def _enclosure():
    width, depth, height = BOX_IN
    top = UPPER_Z + height
    lid_back = BOX_FRONT + 1.1
    body_depth = depth - 1.1
    parts = [
        _box(
            0,
            lid_back + body_depth / 2,
            UPPER_Z,
            top,
            width,
            body_depth,
            "enclosure-gray",
            "irrigation:enclosure",
        ),
        _box(
            0,
            lid_back,
            UPPER_Z + 0.2,
            top - 0.2,
            width - 0.3,
            0.1,
            "plastic-gray",
            "irrigation:lid",
        ),
        _box(
            0,
            BOX_FRONT + 0.525,
            UPPER_Z,
            top,
            width,
            1.05,
            "enclosure-gray",
            "irrigation:lid",
        ),
        _box(
            0,
            BOX_FRONT - 0.06,
            UPPER_Z + 1.7,
            top - 1.7,
            width - 3.4,
            0.12,
            "enclosure-gray",
            "irrigation:lid",
        ),
    ]
    for z in (UPPER_Z + 4, top - 4):
        parts.append(
            _box(9.8, BOX_FRONT - 0.2, z - 0.8, z + 0.8, 0.8, 0.4, "chrome", "irrigation:latch")
        )
        parts.append(_round(-10.2, BOX_FRONT, z, 0.22, 2.2, 2, "plastic-gray", "irrigation:hinge"))
    parts += [
        _round(sign * 10.75, y, 12.5, 0.5, 0.7, 0, "metal-black", "irrigation:gland")
        for sign in (-1, 1)
        for y in (-2.5, -0.5, 1.5)
    ]
    # Rack supply cord to the power port, float wire to the tank, lead to the floor sensor.
    parts += _tube(
        ((-11, -2.5, 12.5), (-12, -2.5, 12.5), (-12, 4, 16), (-17, 4, 16)),
        "irrigation:cord",
        radius=0.2,
    )
    parts += _tube(
        ((-11, 1.5, 12.5), (-11.5, 1.5, 12.5), (-11.5, 4.3, 19), (-11.5, 5.9, 19)),
        "irrigation:float-wire",
        radius=0.12,
    )
    parts += _tube(
        ((11, 1.5, 12.5), (11.5, 1.5, 12.5), (11.5, 4.3, 11), (11.5, 4.3, 0.2), (11.5, 5.9, 0.2)),
        "irrigation:sensor-lead",
        radius=0.12,
    )
    return parts


@register_symbol("plant-irrigation-rack", ifc_parts=True)
def plant_irrigation_rack(width: float, depth: float, height: float) -> Geometry:
    parts = [*_shelving(), *_zone(-1), *_zone(1), *_enclosure()]
    sx, sy = width / RACK_IN[0], depth / RACK_IN[1]
    strokes = (
        rect(0, 0, width, depth, fill="metal"),
        rect(
            0, (BOX_FRONT + BOX_IN[1] / 2) * M_PER_IN * sy, BOX_IN[0] * M_PER_IN * sx,
            BOX_IN[1] * M_PER_IN * sy, fill="enclosure-gray",
        ),
    )
    return strokes, _scaled(parts, width, depth, height, RACK_IN)
