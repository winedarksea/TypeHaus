"""Parametric glyph families — the builders furniture.py and appliances.py compose from.

Families, not bespoke functions per catalog entry: a loveseat is a sofa with two seats, a
nightstand is a dresser with one drawer row, and a dryer is a washer with a different door.
Each family returns *both* the drawn strokes and the 3D massing parts from one body, so the
arms you see in plan are the arms you see in the viewer.

Every dimension is expressed as a fraction of the type's own W/D/H, clamped by an absolute
limit where the real object has one (an arm is ~5" whatever the sofa's length). Symbols
therefore stay legible from a 22" end table to a 110" sectional without per-size tuning.

Nothing here leaves the W×D×H box: the footprint is the clearance and collision contract, so
a drawn handle stops at the front face rather than protruding through it.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from typehaus.model.placeable_symbols._frame import (
    DETAIL_WEIGHT,
    OUTLINE_WEIGHT,
    Part,
    Point,
    Stroke,
    arc,
    box,
    circle,
    clamp,
    depth_cylinder,
    line,
    polygon,
    prism,
    rect,
)

Geometry = tuple[tuple[Stroke, ...], tuple[Part, ...]]
Builder = Callable[[float, float, float], Geometry]

# Seat height is the one anthropometric constant every seat family shares (17"-19" for lounge
# and dining alike); everything else scales with the object.
SEAT_HEIGHT_M = 0.45
CUSHION_THICKNESS_M = 0.12
ARM_WIDTH_M = 0.14
BACK_DEPTH_M = 0.20
TOP_THICKNESS_M = 0.04
DINING_TABLE_CORNER_RADIUS_M = 0.05
DRAWER_FACE_DEPTH_M = 0.03
# Depth a pull/handle occupies at the front plane, and how far the door face sits behind it.
HANDLE_DEPTH_M = 0.02


def seating(*, arms: bool = True, seats: int = 3, back_depth_m: float = BACK_DEPTH_M) -> Builder:
    """Sofas, loveseats, armchairs and dining chairs: back band, optional arms, seat cushions."""

    def build(width: float, depth: float, height: float) -> Geometry:
        back_d = clamp(back_depth_m, 0.06, depth * 0.35)
        arm_w = clamp(ARM_WIDTH_M, 0.05, width * 0.22) if arms else 0.0
        seat_top = min(SEAT_HEIGHT_M, height * 0.55)
        cushion_t = min(CUSHION_THICKNESS_M, seat_top * 0.35)
        inner_w = width - 2 * arm_w
        inner_d = depth - back_d
        back_cy = depth / 2 - back_d / 2
        seat_cy = -depth / 2 + inner_d / 2

        strokes = [rect(0, 0, width, depth, fill="upholstery"),
                   rect(0, back_cy, width, back_d, fill="cushion")]
        parts = [box(0, back_cy, 0.0, height, width, back_d, "upholstery"),
                 box(0, seat_cy, 0.0, seat_top - cushion_t, inner_w, inner_d, "upholstery")]
        for sign in (-1, 1):
            if not arms:
                break
            arm_cx = sign * (width / 2 - arm_w / 2)
            strokes.append(rect(arm_cx, 0, arm_w, depth, fill="cushion"))
            parts.append(box(arm_cx, 0, 0.0, min(height * 0.72, seat_top + 0.22),
                             arm_w, depth, "upholstery"))
        seat_w = inner_w / max(1, seats)
        for index in range(max(1, seats)):
            seat_cx = -inner_w / 2 + seat_w * (index + 0.5)
            strokes.append(rect(seat_cx, seat_cy, seat_w * 0.94, inner_d * 0.94,
                                fill="cushion", weight=DETAIL_WEIGHT))
            parts.append(box(seat_cx, seat_cy, seat_top - cushion_t, seat_top,
                             seat_w * 0.96, inner_d * 0.96, "cushion"))
        return tuple(strokes), tuple(parts)

    return build


# The L a sectional makes: a back run across the full width, plus a chaise returning forward
# on the +x end. Fractions of the overall 110"x85" reference (35" deep run, 35" wide chaise).
SECTIONAL_RUN_DEPTH_FRACTION = 0.41
SECTIONAL_CHAISE_WIDTH_FRACTION = 0.32


def sectional_points(width: float, depth: float,
                     run_depth_fraction: float = SECTIONAL_RUN_DEPTH_FRACTION,
                     chaise_width_fraction: float = SECTIONAL_CHAISE_WIDTH_FRACTION,
                     ) -> tuple[Point, ...]:
    """The L outline shared by the sectional glyph and its catalog ``footprint_shape``.

    Exported so the drawn symbol and the resolver's collision footprint cannot drift.
    """
    run_d = depth * run_depth_fraction
    chaise_w = width * chaise_width_fraction
    return ((width / 2 - chaise_w, -depth / 2), (width / 2, -depth / 2),
            (width / 2, depth / 2), (-width / 2, depth / 2),
            (-width / 2, depth / 2 - run_d), (width / 2 - chaise_w, depth / 2 - run_d))


def sectional(*, run_depth_fraction: float = SECTIONAL_RUN_DEPTH_FRACTION,
              chaise_width_fraction: float = SECTIONAL_CHAISE_WIDTH_FRACTION) -> Builder:
    """An L-shaped sectional: a back run plus a chaise returning along one end."""

    def build(width: float, depth: float, height: float) -> Geometry:
        run_d = depth * run_depth_fraction
        chaise_w = width * chaise_width_fraction
        back_t = clamp(BACK_DEPTH_M, 0.06, min(run_d, chaise_w) * 0.35)
        seat_top = min(SEAT_HEIGHT_M, height * 0.55)
        cushion_t = min(CUSHION_THICKNESS_M, seat_top * 0.35)

        strokes = [polygon(sectional_points(width, depth, run_depth_fraction,
                                            chaise_width_fraction), fill="upholstery"),
                   rect(0, depth / 2 - back_t / 2, width, back_t, fill="cushion"),
                   rect(width / 2 - back_t / 2, 0, back_t, depth, fill="cushion")]
        parts = [box(0, depth / 2 - back_t / 2, 0.0, height, width, back_t, "upholstery"),
                 box(width / 2 - back_t / 2, 0, 0.0, height, back_t, depth, "upholstery")]
        # Two seat runs: the back run (west of the chaise) and the chaise itself.
        for cx, cy, run_w, seat_d, seats in (
            (-chaise_w / 2, depth / 2 - back_t - (run_d - back_t) / 2,
             width - chaise_w, run_d - back_t, 2),
            (width / 2 - back_t - (chaise_w - back_t) / 2, -back_t / 2,
             chaise_w - back_t, depth - back_t, 1),
        ):
            parts.append(box(cx, cy, 0.0, seat_top - cushion_t, run_w, seat_d, "upholstery"))
            for index in range(seats):
                cell = run_w / seats
                seat_cx = cx - run_w / 2 + cell * (index + 0.5)
                strokes.append(rect(seat_cx, cy, cell * 0.92, seat_d * 0.92,
                                    fill="cushion", weight=DETAIL_WEIGHT))
                parts.append(box(seat_cx, cy, seat_top - cushion_t, seat_top,
                                 cell * 0.94, seat_d * 0.94, "cushion"))
        return tuple(strokes), tuple(parts)

    return build


def pedestal_seat() -> Builder:
    """An office chair: a seat disc over a five-star caster base, with a back arc."""

    def build(width: float, depth: float, height: float) -> Geometry:
        base_r = min(width, depth) / 2
        seat_r = base_r * 0.62
        seat_cy = -depth * 0.05
        seat_top = min(SEAT_HEIGHT_M, height * 0.5)
        strokes = [circle(0, 0, base_r, weight=DETAIL_WEIGHT),
                   circle(0, seat_cy, seat_r, fill="upholstery")]
        for index in range(5):  # the five-star base, drawn as spokes out to the caster ring
            radians = math.radians(90 + index * 72)
            strokes.append(line((0, 0), (base_r * math.cos(radians),
                                         base_r * math.sin(radians))))
        strokes.append(arc(0, seat_cy, seat_r * 1.05, 200, 340))
        back_d = depth * 0.12
        base_h = min(0.04, height * 0.1)
        seat_t = min(0.07, seat_top * 0.3)
        parts = [box(0, 0, 0.0, base_h, base_r * 1.9, base_r * 1.9, "metal"),
                 box(0, 0, base_h, seat_top - seat_t, base_r * 0.22, base_r * 0.22, "metal"),
                 box(0, seat_cy, seat_top - seat_t, seat_top, seat_r * 1.9, seat_r * 1.9,
                     "cushion"),
                 box(0, depth / 2 - back_d / 2, seat_top, height, seat_r * 1.7, back_d,
                     "upholstery")]
        return tuple(strokes), tuple(parts)

    return build


def potted_plant(*, leaves: int = 5, pot_ratio: float = 0.30) -> Builder:
    """A houseplant: a terracotta pot with a canopy of leaf blades spread over the footprint.

    The glyph is the one case where the plan symbol must *not* be the object's outline. A
    canopy's true footprint is a circle, and the plain circle is already spoken for —
    ``round_slab`` owns it — so a filled disc here would put a side table in every corner a
    plant stands in. What distinguishes the two is the leaves: the pot is drawn small and
    filled at the centre, and ``leaves`` blades radiate from its rim out to the canopy radius
    as unfilled outlines, so the symbol never closes into a ring at the footprint edge.

    Each blade is a lens: its angular half-width goes ``sin(pi*t)`` along the blade, which is
    zero where it meets the pot and zero again at the tip, so a leaf is joined to the plant at
    one point and comes to a point at the other — the two things that make it read as a leaf
    rather than as a pie slice.

    ``pot_ratio`` is a share of the *height*, not of the plan: pots are sized by the root ball
    and the greenery is whatever grew out of it, so a 3'-6" ficus and a 1'-0" succulent in the
    same 30% pot are both proportioned right without a second catalog dimension. The default
    lands a 3'-6" plant in a ~12" pot, which is the 14" nursery pot it is actually sold in.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        canopy_r = min(width, depth) / 2.0
        pot_r = canopy_r * 0.48
        blades = max(3, leaves)
        strokes = [circle(0, 0, pot_r, fill="terracotta"),
                   circle(0, 0, pot_r * 0.76, weight=DETAIL_WEIGHT)]
        half_angle = math.pi / blades * 0.5
        for index in range(blades):
            axis = 2 * math.pi * index / blades + math.pi / 2  # one blade points to the back
            steps = 10
            points: list[Point] = []
            # Out along one edge of the lens and back along the other. The shared endpoints
            # (the rim joint at t=0, the tip at t=1) are visited once, not twice.
            for side, walk in ((-1, range(steps + 1)), (1, range(steps - 1, 0, -1))):
                for step in walk:
                    t = step / steps
                    radius = pot_r + (canopy_r - pot_r) * t
                    theta = axis + side * half_angle * math.sin(math.pi * t) * (1.0 - 0.5 * t)
                    points.append((radius * math.cos(theta), radius * math.sin(theta)))
            strokes.append(polygon(points, closed=True, fill=None, weight=DETAIL_WEIGHT))
            # The midrib. One line down each blade is what separates a leaf from a petal at
            # 1/4"=1' — five blobs around a circle read as a flower, five ribbed ones do not.
            strokes.append(line((pot_r * math.cos(axis), pot_r * math.sin(axis)),
                                (canopy_r * math.cos(axis), canopy_r * math.sin(axis))))

        pot_h = clamp(pot_ratio, 0.15, 0.7) * height
        # Two stacked boxes for the taper: the lower one inset all round, so the pot narrows
        # toward its base the way a thrown pot does. Boxes only — the family contract.
        rim_w = pot_r * 2
        parts = [box(0, 0, 0.0, pot_h * 0.42, rim_w * 0.72, rim_w * 0.72, "terracotta"),
                 box(0, 0, pot_h * 0.42, pot_h, rim_w, rim_w, "terracotta")]
        canopy_h = max(height - pot_h, height * 0.1)
        tiers = 3
        for tier in range(tiers):
            spread = 1.0 - 0.28 * tier  # widest at the pot, tapering to the growing tip
            parts.append(box(0, 0, pot_h + canopy_h * tier / tiers,
                             pot_h + canopy_h * (tier + 1) / tiers,
                             canopy_r * 2 * spread, canopy_r * 2 * spread, "foliage"))
        return tuple(strokes), tuple(parts)

    return build


def slab(*, leg_inset_m: float = 0.06, apron: bool = True,
         modesty_panel: bool = False, legs: bool = True) -> Builder:
    """Rectangular tables and desks: a top, an optional apron, four corner legs.

    ``legs=False`` is for a top that is carried by the WALL — cleats, a ledger, or fold-down
    brackets — and so has nothing standing on the floor to draw. Without it a wall-hung desk
    plots four legs it does not have, which reads in plan as floor the room does not have.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        inset = clamp(leg_inset_m, 0.02, min(width, depth) * 0.18)
        leg = clamp(min(width, depth) * 0.09, 0.04, 0.09)
        top_t = min(TOP_THICKNESS_M, height * 0.12)
        strokes = [rect(0, 0, width, depth, fill="wood")]
        parts = [box(0, 0, height - top_t, height, width, depth, "wood")]
        if apron:
            strokes.append(rect(0, 0, width - 2 * inset, depth - 2 * inset,
                                weight=DETAIL_WEIGHT))
            parts.append(box(0, 0, height - top_t - min(0.10, height * 0.14), height - top_t,
                             width - 2 * inset, depth - 2 * inset, "wood-dark"))
        for sx in (-1, 1) if legs else ():
            for sy in (-1, 1):
                cx = sx * (width / 2 - inset - leg / 2)
                cy = sy * (depth / 2 - inset - leg / 2)
                strokes.append(rect(cx, cy, leg, leg, fill="wood-dark", weight=DETAIL_WEIGHT))
                parts.append(box(cx, cy, 0.0, height - top_t, leg, leg, "wood-dark"))
        if modesty_panel:  # a desk reads as a desk because its back is closed
            parts.append(box(0, depth / 2 - inset, height * 0.35, height - top_t,
                             width - 2 * inset, 0.02, "wood-dark"))
        return tuple(strokes), tuple(parts)

    return build


def rounded_slab(*, leg_inset_m: float = 0.06, apron: bool = True,
                 corner_radius_m: float = DINING_TABLE_CORNER_RADIUS_M) -> Builder:
    """A rectangular table with a rounded top, optional apron, and four corner legs."""

    def build(width: float, depth: float, height: float) -> Geometry:
        inset = clamp(leg_inset_m, 0.02, min(width, depth) * 0.18)
        leg = clamp(min(width, depth) * 0.09, 0.04, 0.09)
        radius = clamp(corner_radius_m, 0.0, min(width, depth) * 0.25)
        top_t = min(TOP_THICKNESS_M, height * 0.12)
        outline = _rounded_rectangle_points(width, depth, radius)
        strokes = [polygon(outline, fill="wood")]
        parts = [prism(outline, height - top_t, height, "wood")]
        if apron:
            strokes.append(rect(0, 0, width - 2 * inset, depth - 2 * inset,
                                weight=DETAIL_WEIGHT))
            parts.append(box(0, 0, height - top_t - min(0.10, height * 0.14), height - top_t,
                             width - 2 * inset, depth - 2 * inset, "wood-dark"))
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx = sx * (width / 2 - inset - leg / 2)
                cy = sy * (depth / 2 - inset - leg / 2)
                strokes.append(rect(cx, cy, leg, leg, fill="wood-dark", weight=DETAIL_WEIGHT))
                parts.append(box(cx, cy, 0.0, height - top_t, leg, leg, "wood-dark"))
        return tuple(strokes), tuple(parts)

    return build


def _rounded_rectangle_points(width: float, depth: float, radius: float) -> tuple[Point, ...]:
    """Polygonise a rounded rectangle for the shared plan and extrusion geometry."""
    half_width, half_depth = width / 2, depth / 2
    if radius <= 0:
        return ((-half_width, -half_depth), (half_width, -half_depth),
                (half_width, half_depth), (-half_width, half_depth))

    corner_centres = (
        (half_width - radius, -half_depth + radius, -math.pi / 2),
        (half_width - radius, half_depth - radius, 0),
        (-half_width + radius, half_depth - radius, math.pi / 2),
        (-half_width + radius, -half_depth + radius, math.pi),
    )
    points: list[Point] = []
    arc_segments = 6
    for cx, cy, start_angle in corner_centres:
        for segment in range(arc_segments + 1):
            angle = start_angle + math.pi * segment / (2 * arc_segments)
            points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return tuple(points)


def round_slab(*, pedestal: bool = True) -> Builder:
    """A round table: a circular top over a central pedestal (or four legs)."""

    def build(width: float, depth: float, height: float) -> Geometry:
        radius = min(width, depth) / 2
        top_t = min(TOP_THICKNESS_M, height * 0.12)
        strokes = [circle(0, 0, radius, fill="wood"),
                   circle(0, 0, radius * 0.28, weight=DETAIL_WEIGHT)]
        parts = [box(0, 0, height - top_t, height, radius * 2, radius * 2, "wood")]
        if pedestal:
            base_h = min(0.04, height * 0.1)
            parts.append(box(0, 0, base_h, height - top_t, radius * 0.34, radius * 0.34,
                             "wood-dark"))
            parts.append(box(0, 0, 0.0, base_h, radius * 1.1, radius * 1.1, "wood-dark"))
        else:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    parts.append(box(sx * radius * 0.62, sy * radius * 0.62, 0.0,
                                     height - top_t, 0.07, 0.07, "wood-dark"))
        return tuple(strokes), tuple(parts)

    return build


def case(*, rows: int = 3, cols: int = 1, pulls: bool = True, color: str = "wood",
         face_color: str = "wood-dark",
         single_door_max_width_m: float | None = None) -> Builder:
    """Casegoods — dressers, chests, nightstands, media consoles, fitted wall/tall cabinets.

    Plan view of a case piece is its top; the drawer grid is drawn as the front-face band so
    the reader can tell which way the piece opens, which is the whole point of the symbol.

    ``face_color`` is the carcass colour in shadow, not a second material: doors and drawer
    fronts are the same stock as the box, and giving them their own role is what lets painted
    casework read as one colour without flattening into a single untextured slab.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        column_count = max(1, cols)
        if single_door_max_width_m is not None and width <= single_door_max_width_m:
            column_count = 1
        face_d = clamp(DRAWER_FACE_DEPTH_M, 0.015, depth * 0.2)
        front = -depth / 2
        face_cy = front + HANDLE_DEPTH_M + face_d / 2
        strokes = [rect(0, 0, width, depth, fill=color),
                   rect(0, front + (HANDLE_DEPTH_M + face_d) / 2, width,
                        HANDLE_DEPTH_M + face_d, fill=face_color, weight=DETAIL_WEIGHT)]
        carcass_d = depth - HANDLE_DEPTH_M - face_d
        top_t = min(0.02, height * 0.06)
        parts = [box(0, front + HANDLE_DEPTH_M + face_d + carcass_d / 2, 0.0, height - top_t,
                     width, carcass_d, color),
                 box(0, 0, height - top_t, height, width, depth, color)]
        cell_w = width / column_count
        cell_h = height * 0.94 / max(1, rows)
        for col in range(column_count):
            cx = -width / 2 + cell_w * (col + 0.5)
            if col:
                strokes.append(line((cx - cell_w / 2, front), (cx - cell_w / 2, depth / 2)))
            for row in range(max(1, rows)):
                cz = height * 0.03 + cell_h * (row + 0.5)
                parts.append(box(cx, face_cy, cz - cell_h * 0.46, cz + cell_h * 0.46,
                                 cell_w * 0.96, face_d, face_color))
                if not pulls:
                    continue
                pull_h = min(0.012, cell_h * 0.2)
                parts.append(box(cx, front + HANDLE_DEPTH_M / 2, cz - pull_h, cz + pull_h,
                                 cell_w * 0.36, HANDLE_DEPTH_M, "metal"))
                if row == 0:  # one drawn pull is enough to declare the front in plan
                    strokes.append(line((cx - cell_w * 0.18, front + HANDLE_DEPTH_M / 2),
                                        (cx + cell_w * 0.18, front + HANDLE_DEPTH_M / 2)))
        return tuple(strokes), tuple(parts)

    return build


def besta() -> Builder:
    """A low BESTA carcass on a 2x4 plinth with a wall-painted baseboard face.

    The type height is the assembled height, so the fixed IKEA body, frame, and top stay
    dimensionally honest when the unit is rendered in plan, elevation, or the 3D viewer.
    """
    frame_height_m = 0.0889  # 2x4 laid flat, 3 1/2"
    besta_body_height_m = 0.64135  # IKEA BESTA with doors, 25 1/4"
    countertop_thickness_m = 0.0254  # continuous 1" top
    baseboard_depth_m = 0.01905  # 3/4" proud of the frame, not the cabinet

    def build(width: float, depth: float, height: float) -> Geometry:
        # The IKEA numbers are the real assembled height; at that height (or taller) they
        # stay dimensionally honest, unscaled. A caller asking for something shorter (a
        # cramped placement, a test fixture) gets the same proportions scaled down rather
        # than a body that pokes through the top of its own declared box.
        nominal_total = frame_height_m + besta_body_height_m + countertop_thickness_m
        scale = min(1.0, height / nominal_total) if nominal_total > 1e-9 else 1.0
        frame_h = frame_height_m * scale
        body_h = besta_body_height_m * scale
        top_h = countertop_thickness_m * scale
        door_margin = 0.01 * scale
        body_top = frame_h + body_h
        top_top = min(height, body_top + top_h)
        front = -depth / 2
        door_depth = min(0.02, depth * 0.08)
        door_cy = front + door_depth / 2
        frame_depth = min(depth, 0.0889)
        baseboard_top = min(frame_h + 0.0127 * scale, height)
        strokes = [rect(0, 0, width, depth, fill="appliance-white"),
                   rect(0, front + door_depth / 2, width, door_depth,
                        fill="appliance-white", weight=DETAIL_WEIGHT)]
        parts = [
            box(0, 0, frame_h, body_top, width, depth, "appliance-white"),
            box(0, 0, body_top, top_top, width, depth, "porcelain"),
            box(0, depth / 2 - frame_depth / 2, 0, frame_h,
                width, frame_depth, "appliance-white"),
            box(0, front + baseboard_depth_m / 2, 0, baseboard_top,
                width, baseboard_depth_m, "appliance-white"),
        ]
        door_width = width / 2
        for index in range(2):
            center_x = -width / 2 + door_width * (index + 0.5)
            parts.append(box(center_x, door_cy, frame_h + door_margin, body_top - door_margin,
                             door_width * 0.96, door_depth, "appliance-white"))
            if index:
                strokes.append(line((center_x - door_width / 2, front),
                                    (center_x - door_width / 2, front + door_depth)))
        return tuple(strokes), tuple(parts)

    return build


def shelving(*, shelves: int = 5, body_color: str = "wood",
             back_color: str = "wood-dark", top_color: str = "wood") -> Builder:
    """A bookcase: two side panels, a back, and evenly spaced shelves."""

    def build(width: float, depth: float, height: float) -> Geometry:
        panel = min(clamp(depth * 0.12, 0.015, 0.03), depth * 0.3, width * 0.3,
                    height * 0.3)
        strokes = [rect(0, 0, width, depth, fill=top_color),
                   rect(0, 0, width - 2 * panel, depth - 2 * panel, weight=DETAIL_WEIGHT)]
        parts = [box(0, depth / 2 - panel / 2, 0.0, height, width, panel, back_color)]
        for sign in (-1, 1):
            parts.append(box(sign * (width / 2 - panel / 2), 0, 0.0, height, panel, depth,
                             body_color))
        count = max(2, shelves)
        for index in range(count):
            cz = clamp(height * index / (count - 1), panel / 2, height - panel / 2)
            parts.append(box(0, 0, cz - panel / 2, cz + panel / 2, width - 2 * panel, depth,
                             top_color if index == count - 1 else body_color))
        strokes.append(line((-width / 2 + panel, 0), (width / 2 - panel, 0)))
        return tuple(strokes), tuple(parts)

    return build


def drying_rack(*, bars: int = 5) -> Builder:
    """A fold-down wall drying rack: a mounting plate at ``+y`` and a ladder of bars.

    Stowed is what the footprint describes — the arms folded flat against the plate, which is
    why a 24" rack is 5" deep. Deployed they swing into the band the catalog type declares as
    a clearance zone, so the body stays the object and the swing stays the allowance.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        plate_d = clamp(depth * 0.30, 0.010, depth * 0.5)
        bar_t = clamp(min(depth, height) * 0.12, 0.006, min(depth - plate_d, height) * 0.4)
        bar_cy = -depth / 2 + max(bar_t / 2, (depth - plate_d) * 0.35)
        plate_cy = depth / 2 - plate_d / 2
        strokes = [rect(0, 0, width, depth, fill="wood"),
                   rect(0, plate_cy, width, plate_d, weight=DETAIL_WEIGHT),
                   # The bars stack in elevation, so in plan they are one line.
                   line((-width * 0.47, bar_cy), (width * 0.47, bar_cy))]
        parts = [box(0, plate_cy, 0.0, height, width, plate_d, "wood-dark")]
        count = max(2, bars)
        for index in range(count):
            cz = clamp(height * (index + 0.5) / count, bar_t / 2, height - bar_t / 2)
            parts.append(box(0, bar_cy, cz - bar_t / 2, cz + bar_t / 2, width * 0.94, bar_t,
                             "wood"))
        return tuple(strokes), tuple(parts)

    return build


def peg_rail(*, pegs: int = 6) -> Builder:
    """A wall plate with a row of round pegs projecting toward the room."""

    def build(width: float, depth: float, height: float) -> Geometry:
        plate_depth = min(clamp(depth * 0.22, 0.012, 0.025), depth * 0.4)
        plate_cy = depth / 2 - plate_depth / 2
        head_length = min(height * 0.18, depth * 0.15, (depth - plate_depth) * 0.4)
        head_radius = min(height * 0.11, width / max(2, pegs) * 0.12, depth * 0.12)
        shaft_radius = head_radius * 0.62
        count = max(2, pegs)
        margin = width * 0.075
        spacing = (width - 2 * margin) / (count - 1)
        peg_z = height * 0.52
        plate_front = depth / 2 - plate_depth
        head_cy = -depth / 2 + head_length / 2
        shaft_front = head_cy + head_length / 2
        shaft_length = max(0.0, plate_front - shaft_front)
        shaft_cy = (plate_front + shaft_front) / 2

        # The plan glyph is height-blind: size its heads off width and depth alone.
        plan_head_length = min(depth * 0.15, (depth - plate_depth) * 0.4)
        plan_head_radius = min(width / max(2, pegs) * 0.12, depth * 0.12)
        plan_head_cy = -depth / 2 + max(plan_head_length / 2, plan_head_radius)
        strokes = [rect(0, plate_cy, width, plate_depth, fill="wood")]
        parts = [box(0, plate_cy, 0.0, height, width, plate_depth, "wood")]
        for index in range(count):
            peg_x = -width / 2 + margin + spacing * index
            strokes.append(line((peg_x, plan_head_cy + plan_head_length / 2),
                                (peg_x, plate_front), weight=DETAIL_WEIGHT))
            strokes.append(circle(peg_x, plan_head_cy, plan_head_radius, fill="wood",
                                 weight=DETAIL_WEIGHT))
            if shaft_length > 0:
                parts.append(depth_cylinder(peg_x, shaft_cy, peg_z, shaft_radius,
                                            shaft_length, "wood"))
            parts.append(depth_cylinder(peg_x, head_cy, peg_z, head_radius,
                                        head_length, "wood"))
        return tuple(strokes), tuple(parts)

    return build


def sauna_bench(*, tiers: int = 1, upper_depth_fraction: float = 0.57) -> Builder:
    """A sauna bench: one seat platform per tier, stepping up toward the wall at ``+y``.

    The Law of Löyly is the whole of this family. The upper bench sits at the declared
    height and the lower one at half of it, so a 36" two-tier bench puts its foot bench at
    18" without either number being authored twice — and a bench that is resized stays
    proportioned rather than needing a second catalog dimension. A single-tier bench is the
    same platform with the whole depth to itself: the foot bench that returns along the next
    wall, or a lone bench in a small room.

    Boards run the length of the bench, so the drawn seams are lines parallel to the run —
    which is also what tells a reader in plan which way a bench faces.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        slab_t = min(TOP_THICKNESS_M, height * 0.18)
        leg = min(clamp(min(width, depth) * 0.09, 0.03, 0.08), width * 0.4)
        back = depth / 2
        # (far edge, near edge, top z) per tier, deepest-and-highest first: the upper bench
        # takes its share off the wall side, the lower bench whatever is left in front of it.
        if tiers >= 2:
            split = back - depth * clamp(upper_depth_fraction, 0.35, 0.75)
            bands = [(back, split, height), (split, -back, height / 2.0)]
        else:
            bands = [(back, -back, height)]
        # An 8'-6" run on two end panels is a diving board, not a bench: real sauna benches
        # carry an intermediate support roughly every 4'. Count scales with the run, so a
        # short foot bench still gets exactly its two ends.
        supports = max(2, int(width / 1.2) + 1)
        reach = width / 2 - leg / 2
        strokes = [rect(0, 0, width, depth, fill="sauna-wood")]
        parts: list[Part] = []
        for far, near, top in bands:
            band = far - near
            cy = (far + near) / 2.0
            parts.append(box(0, cy, top - slab_t, top, width, band, "sauna-wood"))
            for index in range(supports):
                cx = -reach + 2 * reach * index / (supports - 1)
                parts.append(box(cx, cy, 0.0, top - slab_t, leg, band, "sauna-wood-dark"))
            strokes.append(line((-width / 2, cy), (width / 2, cy)))
        if tiers >= 2:  # the step between the tiers, the one line a two-tier bench is read by
            strokes.append(line((-width / 2, bands[0][1]), (width / 2, bands[0][1]),
                                weight=OUTLINE_WEIGHT))
        return tuple(strokes), tuple(parts)

    return build


def bed(*, pillows: int = 2, headboard: bool = True) -> Builder:
    """A bed drawn the way plans draw one: mattress, turned-down sheet, pillows at the head.

    The head is at ``+y`` (the object's back), so a bed rotated to face into the room reads
    correctly without any per-instance flag.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        board_d = clamp(0.08, 0.03, depth * 0.08) if headboard else 0.0
        mattress_w = width * 0.94
        mattress_d = depth - board_d
        mattress_cy = -depth / 2 + mattress_d / 2
        mattress_top = min(0.62, height * 0.62)
        pillow_d = mattress_d * 0.16
        pillow_cy = mattress_cy + mattress_d / 2 - pillow_d / 2 - mattress_d * 0.03

        strokes = [rect(0, 0, width, depth, fill="wood"),
                   rect(0, mattress_cy, mattress_w, mattress_d, fill="mattress")]
        slab_t = min(0.22, mattress_top * 0.4)
        parts = [box(0, mattress_cy, 0.0, mattress_top - slab_t, mattress_w, mattress_d,
                     "wood"),
                 box(0, mattress_cy, mattress_top - slab_t, mattress_top, mattress_w,
                     mattress_d, "mattress")]
        if headboard:
            strokes.append(rect(0, depth / 2 - board_d / 2, width, board_d, fill="wood-dark"))
            parts.append(box(0, depth / 2 - board_d / 2, 0.0, height, width, board_d,
                             "wood-dark"))
        slot = mattress_w / max(1, pillows)
        for index in range(max(0, pillows)):
            cx = -mattress_w / 2 + slot * (index + 0.5)
            strokes.append(rect(cx, pillow_cy, slot * 0.86, pillow_d, fill="pillow",
                                weight=DETAIL_WEIGHT))
            parts.append(box(cx, pillow_cy, mattress_top,
                             min(height, mattress_top + max(0.01, height * 0.1)),
                             slot * 0.86, pillow_d, "pillow"))
        # The turned-down sheet: the line that makes a rectangle read as a bed.
        fold_y = mattress_cy + mattress_d * 0.16
        strokes.append(line((-mattress_w / 2, fold_y), (mattress_w / 2, fold_y)))
        return tuple(strokes), tuple(parts)

    return build


def screen(*, stand: bool = True) -> Builder:
    """A television panel, optionally raised above a pedestal stand."""

    def build(width: float, depth: float, height: float) -> Geometry:
        panel_t = clamp(depth * 0.16, 0.02, 0.06) if stand else depth
        panel_cy = depth / 2 - panel_t / 2
        base_h = min(0.05, height * 0.08)
        strokes = [rect(0, 0, width, depth, weight=DETAIL_WEIGHT),
                   rect(0, panel_cy, width, panel_t, fill="screen")]
        panel_bottom = height * 0.32 if stand else 0.0
        parts = [box(0, panel_cy, panel_bottom, height, width, panel_t, "screen")]
        if stand:
            strokes.append(rect(0, 0, width * 0.3, depth * 0.8, fill="wood-dark",
                                weight=DETAIL_WEIGHT))
            parts.append(box(0, 0, 0.0, base_h, width * 0.34, depth * 0.9, "wood-dark"))
            parts.append(box(0, panel_cy, base_h, height * 0.32, width * 0.1, panel_t,
                             "metal"))
        return tuple(strokes), tuple(parts)

    return build


def appliance_case(*, doors: int = 1, split: str = "vertical", handle: bool = True,
                   body: str = "appliance-white", porthole: bool = False,
                   porthole_per_door: bool = False, controls: bool = False) -> Builder:
    """The boxy white/steel goods: fridges, dishwashers, washers, dryers, microwaves.

    ``split`` picks how multiple doors divide the front face — ``"vertical"`` for a
    side-by-side refrigerator, ``"horizontal"`` for a freezer drawer under a fresh-food door.

    ``porthole_per_door`` gives each cell its own door glass instead of one centred on the
    whole face. A stacked laundry pair needs it: two machines, two doors, and a single
    porthole at mid-height would land on the seam between them.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        face_d = clamp(0.04, 0.015, depth * 0.14)
        front = -depth / 2
        face_cy = front + HANDLE_DEPTH_M + face_d / 2
        body_d = depth - HANDLE_DEPTH_M - face_d
        strokes = [rect(0, 0, width, depth, fill=body),
                   rect(0, front + (HANDLE_DEPTH_M + face_d) / 2, width,
                        HANDLE_DEPTH_M + face_d, weight=DETAIL_WEIGHT)]
        parts = [box(0, front + HANDLE_DEPTH_M + face_d + body_d / 2, 0.0, height, width,
                     body_d, body)]
        count = max(1, doors)
        glass_cells: list[tuple[float, float]] = []
        control_h = min(0.09, height * 0.12) if controls else 0.0
        if controls:  # the console band a washer/dryer wears across its back top
            parts.append(box(0, depth / 2 - face_d, height - control_h, height, width,
                             face_d * 2, "appliance-steel"))
        for index in range(count):
            if split == "vertical":
                cell_w = width / count
                cx = -width / 2 + cell_w * (index + 0.5)
                z0, z1 = 0.0, height - control_h
            else:
                cell_w, cx = width, 0.0
                span = (height - control_h) / count
                z0, z1 = span * index, span * (index + 1)
            parts.append(box(cx, face_cy, z0 + 0.005, z1 - 0.005, cell_w * 0.98, face_d, body))
            if split == "vertical" and index:
                strokes.append(line((cx - cell_w / 2, front), (cx - cell_w / 2, depth / 2)))
            elif split == "horizontal" and index:
                strokes.append(line((-width / 2, front + HANDLE_DEPTH_M + face_d),
                                    (width / 2, front + HANDLE_DEPTH_M + face_d)))
            if porthole and porthole_per_door:
                glass_cells.append((z0, z1))
            if not handle or porthole:
                continue
            handle_x = cx + (cell_w * 0.4 if count > 1 and index == 0 else -cell_w * 0.4)
            strokes.append(line((handle_x, front), (handle_x, front + HANDLE_DEPTH_M)))
            parts.append(box(handle_x, front + HANDLE_DEPTH_M / 2,
                             (z0 + z1) / 2 - (z1 - z0) * 0.3, (z0 + z1) / 2 + (z1 - z0) * 0.3,
                             0.03, HANDLE_DEPTH_M, "appliance-steel"))
        if porthole:  # front-loaders read by their door glass, not by a handle
            glass_r = min(width * 0.3, height * 0.4)
            drawn_r = min(width * 0.3, (depth - HANDLE_DEPTH_M) * 0.4)
            # One circle whatever the cell count: the doors of a stack are one above the
            # other, so in plan they coincide and a second outline would only be ink.
            strokes.append(circle(0, front + HANDLE_DEPTH_M + drawn_r, drawn_r,
                                  weight=DETAIL_WEIGHT))
            for z0, z1 in glass_cells or ((0.0, height),):
                cell_r = min(glass_r, (z1 - z0) * 0.4)
                cell_cz = (z0 + z1) / 2
                parts.append(box(0, front + HANDLE_DEPTH_M / 2, cell_cz - cell_r,
                                 cell_cz + cell_r, cell_r * 2, HANDLE_DEPTH_M, "glass"))
        return tuple(strokes), tuple(parts)

    return build


def counter_case(*, top_color: str = "counter", body: str = "wood",
                 kick_color: str = "wood-dark", toe_kick: bool = True,
                 cutout: tuple[float, float] | None = None) -> Builder:
    """A cabinet under a counter slab — the carcass a vanity or a sink base is built on.

    ``cutout`` turns it into a *sink* base: a fraction of the top's width and depth is left
    open and the carcass below becomes a shell rather than a solid. Without it, the counter
    slab and the carcass are opaque boxes that swallow whatever fixture drops into them — the
    sink is modelled, placed and then invisible. A base cabinet is the one piece of casework
    whose interior a viewer is entitled to see, and only because something hangs through it.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        top_t = min(TOP_THICKNESS_M, height * 0.08)
        kick = min(0.09, height * 0.12) if toe_kick else 0.0
        # The front-edge line is what makes a run of identical counter rectangles readable:
        # it declares which side opens into the room, exactly as ``vanity()`` draws it.
        front = -depth / 2 + min(0.02, depth * 0.2)
        strokes = [rect(0, 0, width, depth, fill=top_color),
                   line((-width / 2, front), (width / 2, front), weight=DETAIL_WEIGHT)]
        parts: list[Part] = []
        if cutout is None:
            parts.append(box(0, 0, height - top_t, height, width, depth, top_color))
            parts.append(box(0, 0.01, kick, height - top_t, width, depth - 0.02, body))
        else:
            open_w = width * clamp(cutout[0], 0.1, 0.94)
            open_d = depth * clamp(cutout[1], 0.1, 0.94)
            band_d = (depth - open_d) / 2
            band_w = (width - open_w) / 2
            for sign in (-1, 1):  # the counter, as four bands around the hole
                parts.append(box(0, sign * (depth / 2 - band_d / 2), height - top_t, height,
                                 width, band_d, top_color))
                parts.append(box(sign * (width / 2 - band_w / 2), 0, height - top_t, height,
                                 band_w, open_d, top_color))
            # The shell: back, two ends, floor, and a door face closing the front. Everything
            # a sink base actually is, and nothing in the middle where the bowls hang.
            panel = clamp(min(width, depth) * 0.04, 0.012, 0.03)
            carcass_top = height - top_t
            parts.append(box(0, depth / 2 - panel / 2, kick, carcass_top, width, panel, body))
            parts.append(box(0, -depth / 2 + panel / 2, kick, carcass_top, width, panel, body))
            for sign in (-1, 1):
                parts.append(box(sign * (width / 2 - panel / 2), 0, kick, carcass_top, panel,
                                 depth - 2 * panel, body))
            parts.append(box(0, 0, kick, kick + panel, width - 2 * panel, depth - 2 * panel,
                             body))
        if toe_kick:
            parts.append(box(0, 0.03, 0.0, kick, width * 0.98, depth - 0.06, kick_color))
        return tuple(strokes), tuple(parts)

    return build
