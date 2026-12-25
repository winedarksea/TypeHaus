"""Configured SEKTION casework: nominal frame envelopes, door faces outside them.

The existing catalog depth is a frame/rail datum. Doors project 3/4 inch beyond it;
BAGGANÄS projects beyond the doors. Neither changes a cabinet's installation footprint.
A ``FrontStyle`` names the door line; ``_sektion_vallstena`` holds the slab-front one.
"""

from collections.abc import Callable
from dataclasses import dataclass
from math import atan2, cos, degrees, radians, sin

from typehaus.model.placeable_symbols._families import Builder, Geometry
from typehaus.model.placeable_symbols._frame import box, line, polygon, prism, rect
from typehaus.model.placeable_symbols._mesh import mesh_part
from typehaus.model.placeable_symbols._sektion import _inset_l, sektion_corner_points
from typehaus.model.placeable_symbols._sektion_corner_wall import sektion_corner_wall_points
from typehaus.model.placeable_symbols._sektion_frames import (
    sektion_carcass,
    sektion_leveling_legs,
    sektion_plinth,
)
from typehaus.model.placeable_symbols._sektion_fronts import (
    DOOR_THICKNESS_M,
    HARDWARE_EDGE_OFFSET_M,
    REVEAL_M,
    axstad_front,
    bagganas_knob,
    bagganas_pull,
)
from typehaus.model.placeable_symbols._sektion_layout import (
    DRAWER_STACK_COUNT,
    SINGLE_DOOR_MAX_WIDTH_IN,
    SektionCabinetConfiguration,
    front_layout,
)
from typehaus.model.placeable_symbols.registry import register_symbols
from typehaus.quantities import inch

BASE_SUPPORT_M = inch(3.5).meters
BASE_FRAME_M = inch(30).meters
COUNTER_M = inch(1.181).meters
TOE_RECESS_M = inch(3).meters
CORNER_LEG_M = inch(24).meters
INCH_M = inch(1).meters
SINK_OPENING_WIDTH_RATIO = 0.83
SINK_OPENING_DEPTH_RATIO = 0.78


@dataclass(frozen=True)
class FrontStyle:
    """One door line and how its kitchen is set out."""

    face: Callable = axstad_front
    door_hardware: Callable = bagganas_knob
    # Half the hardware's height, and the least door height that takes it full size.
    door_hardware_half_m: float = 0.0
    door_hardware_span_m: float = inch(6).meters
    drawer_hardware: Callable = bagganas_pull
    single_door_max_in: float = SINGLE_DOOR_MAX_WIDTH_IN
    # The leg a 36" installed base stands on.
    base_support_m: float = BASE_SUPPORT_M
    # False: the counter fills from frame top to 36", so a hosted slab replaces all of it.
    substrate: bool = True
    shelves: bool = True
    # True: a corner base's leaves stand proud of the frame, in line with the run beside it.
    corner_leaves_proud: bool = False


AXSTAD = FrontStyle()


def _doors(
    width, front, thickness, bottom, top, *, hinge_right=False, lift=False, knob_at_bottom=True,
    style=AXSTAD,
):
    count = 1 if width / INCH_M <= style.single_door_max_in + 1e-6 else 2
    parts = []
    for index in range(count):
        nominal_width = width / count
        face_width = nominal_width - min(REVEAL_M, nominal_width / 20)
        x = -width / 2 + nominal_width * (index + 0.5)
        parts.extend(style.face(face_width, front, thickness, bottom, top, center_x=x))
        offset = min(HARDWARE_EDGE_OFFSET_M, face_width / 4, (top - bottom) / 4)
        opening_sign = (-1 if hinge_right else 1) if count == 1 else (1 if index == 0 else -1)
        knob_x = x if lift else x + opening_sign * (face_width / 2 - offset / 2)
        scale = min(1.0, face_width / inch(6).meters, (top - bottom) / style.door_hardware_span_m)
        inset = offset + style.door_hardware_half_m * scale
        knob_z = bottom + inset if lift or knob_at_bottom else top - inset
        parts.extend(style.door_hardware(knob_x, front, knob_z, scale))
    return parts


def _counter(width, depth, bottom, top, sink=False):
    if not sink:
        return [box(0, 0, bottom, top, width, depth, "counter")]
    opening_w, opening_d = width * SINK_OPENING_WIDTH_RATIO, depth * SINK_OPENING_DEPTH_RATIO
    side = (width - opening_w) / 2
    end = (depth - opening_d) / 2
    return [
        *(
            box(sign * (opening_w + side) / 2, 0, bottom, top, side, depth, "counter")
            for sign in (-1, 1)
        ),
        *(
            box(0, sign * (opening_d + end) / 2, bottom, top, opening_w, end, "counter")
            for sign in (-1, 1)
        ),
    ]


def _counter_bottom(top, height, style):
    return height - min(COUNTER_M, (height - top) / 2) if style.substrate else top


def sektion_kitchen_cabinet(
    configuration: SektionCabinetConfiguration,
    style: FrontStyle = AXSTAD,
    *,
    fronts_inside: bool = False,
) -> Builder:
    """``fronts_inside``: the type's depth is over its doors, not to the frame front."""

    def build(width: float, depth: float, height: float) -> Geometry:
        installed_base = configuration.installation == "base"
        installed_tall = configuration.installation == "tall"
        support_height = inch(configuration.support_height_in).meters
        datum = style.base_support_m if installed_base else BASE_SUPPORT_M
        nominal = inch(36 if installed_base else 83.5).meters + support_height - datum
        scale = min(1.0, height / nominal) if installed_base or installed_tall else 1.0
        base = support_height * scale if installed_base or installed_tall else 0.0
        top = base + BASE_FRAME_M * scale if installed_base else height
        thickness = min(DOOR_THICKNESS_M, depth / 8)
        frame_front = -depth / 2 + thickness if fronts_inside else -depth / 2
        front = frame_front - thickness
        reveal = min(REVEAL_M, width / 20, (top - base) / 20)
        sink = configuration.fronts == "sink"
        garage = configuration.fronts == "garage"
        shelves = (
            ()
            if not style.shelves or configuration.fronts in ("sink", "garage", "drawers", "waste")
            else (base + (top - base) / 2,)
        )
        parts = sektion_carcass(
            width, depth, base, top, frame_front, shelves, include_top=not installed_base,
            include_bottom=not garage,
        )
        if base:
            support_builder = (
                sektion_leveling_legs if configuration.leveling_legs else sektion_plinth
            )
            recess = min(TOE_RECESS_M, depth / 4) + (thickness if fronts_inside else 0.0)
            parts.extend(support_builder(width, depth, base, recess=recess))
        if installed_base:
            counter_bottom = _counter_bottom(top, height, style)
            if style.substrate:
                # Substrate and frame-top rails leave the sink opening clear as well.
                substrate = _counter(width, depth, top, counter_bottom, sink)
                parts.extend({**part, "color": "appliance-white"} for part in substrate)
            parts.extend(_counter(width, depth, counter_bottom, height, sink))
        if configuration.fronts == "drawers":
            for index in range(DRAWER_STACK_COUNT):
                bottom = base + (top - base) * index / DRAWER_STACK_COUNT + reveal / 2
                upper = base + (top - base) * (index + 1) / DRAWER_STACK_COUNT - reveal / 2
                parts.extend(style.face(width - reveal, front, thickness, bottom, upper))
                parts.extend(
                    style.drawer_hardware(
                        0,
                        front,
                        (bottom + upper) / 2,
                        min(1.0, width / inch(8).meters, (upper - bottom) / inch(3).meters),
                    )
                )
        elif configuration.fronts == "waste":
            bottom, upper = base + reveal / 2, top - reveal / 2
            parts.extend(style.face(width - reveal, front, thickness, bottom, upper))
            pull_scale = min(1.0, width / inch(8).meters, (upper - bottom) / inch(3).meters)
            pull_drop = min(HARDWARE_EDGE_OFFSET_M, (upper - bottom) / 4)
            parts.extend(style.drawer_hardware(0, front, upper - pull_drop, pull_scale))
        elif configuration.fronts == "garage":
            # A lift-up front preserves headroom without an internal tambour coil.
            parts.extend(
                _doors(
                    width, front, thickness, base + reveal / 2, top - reveal / 2,
                    lift=True, style=style,
                )
            )
        else:
            divisions = (base, top)
            if installed_tall:
                # The bill's rows (front_layout); a scaled-down glyph keeps the 50" lower door
                # scaled, and authored fronts split the span in proportion.
                rows = front_layout(configuration, width / INCH_M, height / INCH_M).rows
                if configuration.tall_front_heights_in:
                    total_in = sum(row.height_in for row in rows)
                    divisions = (base,)
                    for row in rows:
                        divisions += (divisions[-1] + (top - base) * row.height_in / total_in,)
                else:
                    divisions = (base, base + inch(rows[0].height_in).meters * scale, top)
            for bottom, upper in zip(divisions, divisions[1:], strict=False):
                parts.extend(
                    _doors(
                        width,
                        front,
                        thickness,
                        bottom + reveal / 2,
                        upper - reveal / 2,
                        hinge_right=configuration.hinge_right,
                        lift=configuration.fronts == "lift",
                        knob_at_bottom=not installed_base and (not installed_tall or bottom > base),
                        style=style,
                    )
                )
        strokes = (
            rect(0, 0, width, depth, fill="appliance-white"),
            line((-width / 2, -depth / 2), (width / 2, -depth / 2)),
        )
        return strokes, tuple(parts)

    return build


def _place_front_parts(parts, x, y, angle):
    """Rotate front meshes onto a notch or diagonal without renderer-specific geometry."""
    c, s = cos(radians(angle)), sin(radians(angle))
    result = []
    for part in parts:
        positions = [
            (x + c * px - s * py, y + s * px + c * py, pz)
            for px, py, pz in part["mesh"]["positions"]
        ]
        result.append(mesh_part(positions, list(part["mesh"]["triangles"]), part["color"]))
    return result


def sektion_kitchen_corner_base(
    width: float, depth: float, height: float, *, style: FrontStyle = AXSTAD
) -> Geometry:
    scale = min(1.0, height / inch(36).meters)
    base, top = style.base_support_m * scale, (style.base_support_m + BASE_FRAME_M) * scale
    leg = min(CORNER_LEG_M, width * 0.8, depth * 0.8)
    ring = sektion_corner_points(width, depth, leg)
    nx, ny = width / 2 - leg, depth / 2 - leg
    thickness = min(DOOR_THICKNESS_M, depth / 8, width / 8)
    reveal = min(REVEAL_M, height / 40)
    counter_bottom = _counter_bottom(top, height, style)
    proud = thickness if style.corner_leaves_proud else 0.0
    parts = [
        prism(_inset_l(width, depth, leg, thickness - proud), base, top, "appliance-white"),
        prism(_inset_l(width, depth, leg, min(TOE_RECESS_M, leg / 4)), 0, base, "appliance-white"),
        *((prism(ring, top, counter_bottom, "appliance-white"),) if style.substrate else ()),
        prism(ring, counter_bottom, height, "counter"),
    ]
    # Bifold leaves occupy each notch face; one knob opens the coupled pair.
    for leaf_width, x, y, angle, knob in (
        (nx + width / 2 - proud, (-width / 2 + nx - proud) / 2, ny - proud, 0, True),
        # Turned 90 degrees, the leaf's thickness already runs outward from x.
        (ny + depth / 2 - proud, nx, (-depth / 2 + ny - proud) / 2, 90, False),
    ):
        face = style.face(leaf_width - reveal, 0, thickness, base + reveal / 2, top - reveal / 2)
        if knob:
            knob_scale = min(1.0, height / inch(12).meters, leaf_width / inch(6).meters)
            face.extend(
                style.door_hardware(
                    -leaf_width / 2 + min(HARDWARE_EDGE_OFFSET_M, leaf_width / 4),
                    0,
                    top - min(HARDWARE_EDGE_OFFSET_M, (top - base) / 4)
                    - style.door_hardware_half_m * knob_scale,
                    knob_scale,
                )
            )
        parts.extend(_place_front_parts(face, x, y, angle))
    return (polygon(ring, fill="appliance-white"),), tuple(parts)


def sektion_kitchen_corner_wall(
    width: float, depth: float, height: float, *, style: FrontStyle = AXSTAD
) -> Geometry:
    ring = sektion_corner_wall_points(width, depth)
    first, second = ring[:2]
    span = sum((second[i] - first[i]) ** 2 for i in (0, 1)) ** 0.5
    thickness = min(DOOR_THICKNESS_M, depth / 8, width / 8)
    reveal = min(REVEAL_M, height / 20, span / 20)
    door_width = min(inch(14.875).meters, span - reveal)
    # Cheeks remain behind the door's recess, so the relief is visible from the room.
    inset = thickness
    tangent = ((second[0] - first[0]) / span, (second[1] - first[1]) / span)
    inward = (-tangent[1], tangent[0])
    carcass_ring = (
        tuple(first[i] + inward[i] * inset for i in (0, 1)),
        tuple(second[i] + inward[i] * inset for i in (0, 1)),
        *ring[2:],
    )
    parts = [prism(carcass_ring, 0, height, "appliance-white")]
    face = _doors(
        door_width + reveal, -thickness, thickness, reveal / 2, height - reveal / 2, style=style
    )
    parts.extend(
        _place_front_parts(
            face,
            (first[0] + second[0]) / 2,
            (first[1] + second[1]) / 2,
            degrees(atan2(tangent[1], tangent[0])),
        )
    )
    return (polygon(ring, fill="appliance-white"),), tuple(parts)


# Symbol name -> configuration; the bill (library/placeables/sektion_parts) reads the same.
KITCHEN_SEKTION_CONFIGURATIONS = {
    "sektion-axstad-kitchen-base-door": SektionCabinetConfiguration("base"),
    "sektion-axstad-kitchen-base-door-raised": SektionCabinetConfiguration(
        "base", support_height_in=4.0625, leveling_legs=True),
    "sektion-axstad-kitchen-base-door-right": SektionCabinetConfiguration("base", hinge_right=True),
    "sektion-axstad-kitchen-drawers": SektionCabinetConfiguration("base", "drawers"),
    "sektion-axstad-kitchen-sink": SektionCabinetConfiguration("base", "sink"),
    "sektion-axstad-kitchen-waste": SektionCabinetConfiguration("base", "waste"),
    "sektion-axstad-kitchen-wall": SektionCabinetConfiguration(),
    "sektion-axstad-kitchen-lift": SektionCabinetConfiguration(fronts="lift"),
    "sektion-axstad-kitchen-tall": SektionCabinetConfiguration("tall"),
    "sektion-axstad-kitchen-tall-raised": SektionCabinetConfiguration(
        "tall", support_height_in=6, leveling_legs=True),
    "sektion-axstad-kitchen-tall-aligned": SektionCabinetConfiguration(
        "tall", tall_front_heights_in=(30, 40, 20)),
    "sektion-axstad-kitchen-garage": SektionCabinetConfiguration(fronts="garage"),
}

SINK_BASE = "sektion-axstad-kitchen-sink"
register_symbols({
    **{name: sektion_kitchen_cabinet(config)
       for name, config in KITCHEN_SEKTION_CONFIGURATIONS.items()
       if name != SINK_BASE},
    "sektion-axstad-kitchen-corner-base": sektion_kitchen_corner_base,
    "sektion-axstad-kitchen-corner-wall": sektion_kitchen_corner_wall,
}, ifc_parts=True)
register_symbols({SINK_BASE: sektion_kitchen_cabinet(KITCHEN_SEKTION_CONFIGURATIONS[SINK_BASE])},
                 cuts_own_counter=True, ifc_parts=True)
