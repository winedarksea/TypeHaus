"""VALLSTENA kitchen casework: ``_sektion_kitchen``'s cabinets with flat slab fronts.

Set out for a 30" frame on 4 1/2" legs under a 1 1/2" top, 36" in all. Nothing behind a
closed front is drawn beyond the carcass. The fillers and side panels close the same runs.
"""

from functools import partial

from typehaus.library.symbols.sektion_frames import BASEBOARD_DEPTH_M
from typehaus.library.symbols.sektion_fronts import (
    DOOR_THICKNESS_M,
    PULL_DIAMETER_M,
    PULL_HOLE_SPACING_M,
    PULL_LENGTH_M,
    PULL_PROJECTION_M,
)
from typehaus.library.symbols.sektion_kitchen import (
    BASE_FRAME_M,
    TOE_RECESS_M,
    FrontStyle,
    sektion_kitchen_cabinet,
    sektion_kitchen_corner_base,
    sektion_kitchen_corner_wall,
)
from typehaus.library.symbols.sektion_layout import SektionCabinetConfiguration
from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import Part, box, rect
from typehaus.model.placeable_symbols._mesh import mesh_part
from typehaus.model.placeable_symbols._round_hardware import round_bar
from typehaus.model.placeable_symbols.registry import register_symbols
from typehaus.quantities import inch

LEG_IN = 4.5
LEG_M = inch(LEG_IN).meters
INSTALLED_BASE_M = inch(36).meters
# IKEA sells the 24" VALLSTENA wall cabinet with two doors, the 18" with one.
SINGLE_DOOR_MAX_IN = 18.0

_CUBE_FACES = (
    (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6),
    (3, 0, 4), (3, 4, 7), (4, 5, 6), (4, 6, 7), (0, 2, 1), (0, 3, 2),
)


def _block(x: tuple, y: tuple, z: tuple, color: str) -> Part:
    """A box as a mesh, so ``_place_front_parts`` can turn it onto a corner's face."""
    corners = [(px, py, pz) for pz in z
               for px, py in ((x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1]))]
    return mesh_part(corners, list(_CUBE_FACES), color)


def slab_front(
    width: float, front: float, thickness: float, bottom: float, top: float, *,
    center_x: float = 0.0,
) -> list[Part]:
    return [_block((center_x - width / 2, center_x + width / 2), (front, front + thickness),
                   (bottom, top), "appliance-white")]


def slab_pull(
    x: float, front: float, z: float, scale: float = 1.0, *, upright: bool = False
) -> list[Part]:
    """The BAGGANÄS pull without its washers: one round bar on two square stems."""
    radius = PULL_DIAMETER_M * scale / 2
    half, spacing = PULL_LENGTH_M * scale / 2, PULL_HOLE_SPACING_M * scale / 2
    bar_y = front - PULL_PROJECTION_M * scale + radius
    along = (0, 0, 1) if upright else (1, 0, 0)
    parts = [round_bar(*((x + sign * half * along[0], bar_y, z + sign * half * along[2])
                         for sign in (-1, 1)), radius)]
    stem = radius * 0.7  # inside the bar's round, so no stem corner breaks its face
    for sign in (-1, 1):
        cx, cz = x + sign * spacing * along[0], z + sign * spacing * along[2]
        parts.append(_block((cx - stem, cx + stem), (bar_y, front), (cz - stem, cz + stem),
                            "metal-black"))
    return parts


VALLSTENA = FrontStyle(
    face=slab_front,
    door_hardware=partial(slab_pull, upright=True),
    door_hardware_half_m=PULL_LENGTH_M / 2,
    door_hardware_span_m=inch(12).meters,
    drawer_hardware=slab_pull,
    single_door_max_in=SINGLE_DOOR_MAX_IN,
    base_support_m=LEG_M,
    substrate=False,
    shelves=False,
    corner_leaves_proud=True,
)


def _under_top(height: float) -> tuple[float, float]:
    """Leg height and frame top of a base this high, as the cabinets beside it scale."""
    scale = min(1.0, height / INSTALLED_BASE_M)
    return LEG_M * scale, (LEG_M + BASE_FRAME_M) * scale


def sektion_base_filler(width: float, depth: float, height: float) -> Geometry:
    """A strip in line with the doors, and its kick; the top over it is the slab's."""
    base, top = _under_top(height)
    thickness, board = min(DOOR_THICKNESS_M, depth / 8), min(BASEBOARD_DEPTH_M, depth / 8)
    recess = min(TOE_RECESS_M, depth / 4)
    return (rect(0, 0, width, depth, fill="appliance-white"),), (
        box(0, -depth / 2 - thickness / 2, base, top, width, thickness, "appliance-white"),
        box(0, -depth / 2 + recess + board / 2, 0, base, width, board, "appliance-white"),
        box(0, 0, top, height, width, depth, "counter"),
    )


def sektion_base_side_panel(width: float, depth: float, height: float) -> Geometry:
    """A full-depth panel to the floor, stopping under the slab that runs over it."""
    _, top = _under_top(height)
    return (rect(0, 0, width, depth, fill="appliance-white"),), (
        box(0, 0, 0, top, width, depth, "appliance-white"),
        box(0, 0, top, height, width, depth, "counter"),
    )


def _base(fronts: str = "doors") -> SektionCabinetConfiguration:
    return SektionCabinetConfiguration("base", fronts, support_height_in=LEG_IN)


# Not in KITCHEN_SEKTION_CONFIGURATIONS: these are bought as IKEA's complete sets, so no bill
# is derived from their fronts.
VALLSTENA_SEKTION_CONFIGURATIONS = {
    "sektion-vallstena-kitchen-base-door": _base(),
    "sektion-vallstena-kitchen-drawers": _base("drawers"),
    "sektion-vallstena-kitchen-sink": _base("sink"),
    "sektion-vallstena-kitchen-waste": _base("waste"),
    "sektion-vallstena-kitchen-wall": SektionCabinetConfiguration(),
}

SINK_BASE = "sektion-vallstena-kitchen-sink"
register_symbols({
    **{name: sektion_kitchen_cabinet(config, VALLSTENA)
       for name, config in VALLSTENA_SEKTION_CONFIGURATIONS.items()
       if name != SINK_BASE},
    # The 15"-deep high cabinet is catalogued 15 1/2" deep over its doors.
    "sektion-vallstena-kitchen-tall-shallow": sektion_kitchen_cabinet(
        SektionCabinetConfiguration("tall", support_height_in=LEG_IN), VALLSTENA,
        fronts_inside=True),
    "sektion-vallstena-kitchen-corner-base": partial(
        sektion_kitchen_corner_base, style=VALLSTENA),
    "sektion-vallstena-kitchen-corner-wall": partial(
        sektion_kitchen_corner_wall, style=VALLSTENA),
    "sektion-vallstena-kitchen-filler": sektion_base_filler,
    "sektion-vallstena-kitchen-side-panel": sektion_base_side_panel,
}, ifc_parts=True)
register_symbols({SINK_BASE: sektion_kitchen_cabinet(
                      VALLSTENA_SEKTION_CONFIGURATIONS[SINK_BASE], VALLSTENA)},
                 cuts_own_counter=True, ifc_parts=True)
