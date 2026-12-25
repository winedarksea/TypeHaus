"""Goodman GM9S96 upflow gas furnace and CAPTA cased coil, front toward -y.

Read from SS-GM9S96/GC9S96 (2/22) and IOG-2029A: two front doors (burner above, blower
below); gas, high-voltage and the condensate hose through either side panel, shipped left
(``left`` = local -x, viewed from the front); those stations are schematic. The 2 in. flue
and intake stubs stand on top at the front (SS-GM9S96 p.5, ``TOP_STUB_*``), in front of the
coil set back flush (#179). Side fittings project at most ``SIDE_PROJECTION_IN``.
"""

from __future__ import annotations

from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import DETAIL_WEIGHT, Part, box, line, rect
from typehaus.model.placeable_symbols._round_hardware import round_cylinder
from typehaus.model.placeable_symbols.registry import register_symbol

FURNACE_IN = (17.5, 28.75, 34.625)  # the B cabinet; the 14 in. A scales from it
COIL_IN = (17.5, 21.0, 22.0)
SIDE_PROJECTION_IN = 1.25  # test allowance, shared by both symbols
FRONT_PROJECTION_IN = 1.0  # coil condensate stub
#: SS-GM9S96 p.5: stub centres off the front (flue 2 in., intake 2 5/8 in.), the flue 1 7/8 in.
#: in from the right side, the intake C (by cabinet width A) to its left; ~3/4 in. proud.
TOP_STUB_FRONT_IN = {"furnace:flue": 2.0, "furnace:intake": 2.625}
TOP_STUB_SIDE_IN, TOP_STUB_RISE_IN = 1.875, 0.75
TOP_STUB_C_IN = {14.0: 10.5, 17.5: 13.875, 21.0: 17.375, 24.5: 20.875}
DOOR_SPLIT_IN = 18.6  # lower (blower) door top; the burner door starts a seam above


def _kit(width, depth, height, reference):
    sx, sy, sz = (a / b for a, b in zip((width, depth, height), reference, strict=True))

    def solid(x0, x1, y0, y1, z0, z1, color, role=None) -> Part:
        part = box((x0 + x1) / 2 * sx, (y0 + y1) / 2 * sy, z0 * sz, z1 * sz,
                   (x1 - x0) * sx, (y1 - y0) * sy, color)
        if role:
            part["role"] = role
        return part

    def pipe(x, y, z, radius, length, color, role=None) -> Part:
        """A stub along local x, ``length`` long starting at the panel face ``x``."""
        sign = -1 if x < 0 else 1
        part = round_cylinder(((x + sign * length / 2) * sx, y * sy, z * sz),
                              radius * min(sy, sz), length * sx, axis=0, color=color)
        if role:
            part["role"] = role
        return part

    return solid, pipe, (sx, sy, sz)


@register_symbol("goodman-gm9s96-upflow")
def goodman_gm9s96(width: float, depth: float, height: float) -> Geometry:
    solid, pipe, (sx, sy, _) = _kit(width, depth, height, FURNACE_IN)
    half_w, half_d, h = FURNACE_IN[0] / 2, FURNACE_IN[1] / 2, FURNACE_IN[2]
    front = -half_d
    door_w = half_w - 0.4
    parts = [
        solid(-half_w, half_w, front + 0.9, half_d, 0.0, h - 0.5, "furnace-cabinet",
              "furnace:case"),
        # Dark plate behind the doors: the reveal round and between them.
        solid(-half_w, half_w, front + 0.6, front + 0.9, 0.3, h - 0.5, "furnace-seam",
              "furnace:reveal"),
        solid(-half_w + 0.3, half_w - 0.3, front + 0.9, half_d - 0.3, 0.0, 0.3, "furnace-seam"),
        solid(-door_w, door_w, front + 0.3, front + 0.6, 0.6, DOOR_SPLIT_IN, "furnace-cabinet",
              "furnace:blower-door"),
        solid(-door_w, door_w, front + 0.3, front + 0.6, DOOR_SPLIT_IN + 0.8, h - 1.0,
              "furnace-cabinet", "furnace:burner-door"),
        # Pulls on the free edge of each door (schematic).
        solid(3.0, 7.0, front, front + 0.3, DOOR_SPLIT_IN - 2.2, DOOR_SPLIT_IN - 1.4, "metal",
              "furnace:pull"),
        solid(3.0, 7.0, front, front + 0.3, DOOR_SPLIT_IN + 2.2, DOOR_SPLIT_IN + 3.0, "metal",
              "furnace:pull"),
        # Sight glass and status window, upper left of the burner door.
        solid(-6.5, -2.5, front + 0.2, front + 0.3, h - 7.5, h - 5.5, "screen",
              "furnace:sight-glass"),
        # Rating plate on the blower door.
        solid(-6.5, -1.5, front + 0.25, front + 0.3, 8.0, 11.0, "appliance-white",
              "furnace:rating-plate"),
    ]
    # Supply flange: a folded rim round the top opening, where the coil casing seats.
    for x0, x1, y0, y1 in ((-half_w + 0.5, half_w - 0.5, front + 1.5, front + 1.7),
                           (-half_w + 0.5, half_w - 0.5, half_d - 0.7, half_d - 0.5),
                           (-half_w + 0.5, -half_w + 0.7, front + 1.5, half_d - 0.5),
                           (half_w - 0.7, half_w - 0.5, front + 1.5, half_d - 0.5)):
        parts.append(solid(x0, x1, y0, y1, h - 0.5, h, "metal", "furnace:supply-flange"))
    # Left panel: gas where the run lands (mid-depth, 20 in.), flue and intake high.
    left = -half_w
    parts += [
        pipe(left, 0.0, 20.0, 0.55, 1.0, "metal-black", "furnace:gas-inlet"),
        pipe(left, 0.0, 20.0, 0.75, 0.3, "metal", "furnace:gas-grommet"),
        # Drain, right panel: either side is allowed, and the pump stands on this one.
        pipe(half_w, -12.0, 9.5, 0.45, 0.9, "plastic-white", "furnace:condensate"),
        # 7/8 in. high-voltage hole, junction box behind it inside the burner compartment.
        pipe(left, -7.0, 24.0, 0.45, 0.3, "metal", "furnace:hv-bushing"),
    ]
    # Top stubs at their dimensioned stations (real inches, not scaled with the box).
    inch = 0.0254
    flue_x = width / 2 - TOP_STUB_SIDE_IN * inch
    wide_in = width / inch
    centres = TOP_STUB_C_IN.get(round(wide_in, 3), TOP_STUB_C_IN[17.5] * wide_in / 17.5) * inch
    stub_z = height - TOP_STUB_RISE_IN / 2 * inch  # the coupling tops out at the catalog H
    for x, role in ((flue_x, "furnace:flue"), (flue_x - centres, "furnace:intake")):
        stub_y = -depth / 2 + TOP_STUB_FRONT_IN[role] * inch
        stub = round_cylinder((x, stub_y, stub_z), 1.19 * inch, TOP_STUB_RISE_IN * inch,
                              axis=2, color="plastic-white")
        stub["role"] = role
        parts.append(stub)
    strokes = (rect(0, 0, width, depth, fill="appliance-steel"),
               line((-width / 2, -depth / 2 + 0.9 * sy), (width / 2, -depth / 2 + 0.9 * sy)),
               rect(0, -depth / 2 + 0.45 * sy, width * 0.9, 0.3 * sy, weight=DETAIL_WEIGHT))
    return strokes, tuple(parts)


@register_symbol("goodman-capta-coil")
def goodman_capta_coil(width: float, depth: float, height: float) -> Geometry:
    """Cased upflow A-coil: painted casing, front access panel, line and drain stubs."""
    solid, pipe, (sx, sy, sz) = _kit(width, depth, height, COIL_IN)
    half_w, half_d, h = COIL_IN[0] / 2, COIL_IN[1] / 2, COIL_IN[2]
    front = -half_d
    parts = [
        solid(-half_w, half_w, front + 0.4, half_d, 0.0, h, "furnace-cabinet", "coil:case"),
        solid(-half_w + 0.5, half_w - 0.5, front, front + 0.4, 0.5, h - 4.5, "furnace-cabinet",
              "coil:access-panel"),
        solid(-half_w + 0.5, half_w - 0.5, front + 0.3, front + 0.4, h - 4.5, h - 4.0,
              "furnace-seam", "coil:seam"),
        solid(-half_w, half_w, front + 0.4, front + 0.55, 0.0, 0.3, "furnace-seam"),
        solid(2.0, 6.5, front, front + 0.4, 12.0, 13.0, "metal", "coil:access-pull"),
    ]
    left = -half_w
    parts += [pipe(left, -4.0, 13.0, 0.4, SIDE_PROJECTION_IN, "brass", "coil:vapor"),
              pipe(left, -4.0, 11.0, 0.2, SIDE_PROJECTION_IN, "brass", "coil:liquid")]
    # Primary condensate, 3/4 in. PVC out the front (port direction (0, -1, 0)).
    drain = round_cylinder((-5.0 * sx, (front - 0.5) * sy, 2.0 * sz), 0.45 * min(sx, sz),
                           FRONT_PROJECTION_IN * sy, axis=1, color="plastic-white")
    drain["role"] = "coil:condensate"
    parts.append(drain)
    strokes = (rect(0, 0, width, depth, fill="appliance-steel"),
               line((-width / 2, -depth / 2 + 0.4 * sy), (width / 2, -depth / 2 + 0.4 * sy)))
    return strokes, tuple(parts)
