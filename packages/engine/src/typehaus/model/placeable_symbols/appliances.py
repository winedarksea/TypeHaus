"""Appliance, mechanical and electrical glyphs.

Most of these are boxes with a door, so they come straight from ``appliance_case``. The
exceptions earn their own builders: a range is read by its burner pattern, a water heater by
its round tank, and a grille or a panel is read by its louvers/breakers — none of which a
door-and-handle family can express.
"""

from __future__ import annotations

from typehaus.model.fixture_class import FixtureClass
from typehaus.model.placeable_symbols._countertop_microwave import countertop_microwave
from typehaus.model.placeable_symbols._espresso_machine import espresso_machine
from typehaus.model.placeable_symbols._families import Builder, Geometry, appliance_case
from typehaus.model.placeable_symbols._frame import (
    DETAIL_WEIGHT,
    box,
    circle,
    clamp,
    line,
    prism,
    rect,
)
from typehaus.model.placeable_symbols._harvia_cilindro import harvia_cilindro_pc110e
from typehaus.model.placeable_symbols._laundry_tower import laundry_tower
from typehaus.model.placeable_symbols._liftmaster_87504 import liftmaster_87504
from typehaus.model.placeable_symbols._mini_split_head import mini_split_head
from typehaus.model.placeable_symbols._plant_reservoir import (
    plant_irrigation_rack,
    plant_leak_sensors,
    plant_reservoir,
)
from typehaus.model.placeable_symbols._rheem_proterra import rheem_proterra_plugin_80
from typehaus.model.placeable_symbols._tea_kettle import tea_kettle
from typehaus.model.placeable_symbols.registry import register_symbols


def cooktop(*, burners: int = 4, oven: bool = True) -> Builder:
    """A range: the burner pattern that says "cooking" plus a control strip and oven door."""

    def build(width: float, depth: float, height: float) -> Geometry:
        control_d = clamp(depth * 0.14, 0.04, 0.10)
        cook_d = depth - control_d
        cook_cy = -depth / 2 + cook_d / 2
        burner_r = min(width, cook_d) * 0.20
        deck_t = min(0.03, height * 0.2)
        columns = 2 if burners >= 4 else 1
        rows = max(1, burners // max(1, columns))
        strokes = [rect(0, 0, width, depth, fill="appliance-steel"),
                   rect(0, depth / 2 - control_d / 2, width, control_d, weight=DETAIL_WEIGHT)]
        # 3D: steel carcass, black glass top, black door + drawer. Every face sits on its own
        # plane (door proud of the carcass, rings proud of the glass) so nothing z-fights.
        handle_d = clamp(depth * 0.03, 0.0, 0.025) if oven else 0.0
        door_t = min(0.02, depth * 0.2) if oven else 0.0
        body_y0 = -depth / 2 + handle_d + door_t
        top = height - deck_t
        parts = [box(0, (body_y0 + depth / 2) / 2, 0.0, top, width, depth / 2 - body_y0,
                     "appliance-steel"),
                 box(0, 0, top, height - 0.0015, width, depth, "metal-black")]
        for column in range(columns):
            for row in range(rows):
                cx = -width / 2 + width * (column + 0.5) / columns
                cy = cook_cy - cook_d / 2 + cook_d * (row + 0.5) / rows
                strokes.append(circle(cx, cy, burner_r, weight=DETAIL_WEIGHT))
                parts.append(prism(circle(cx, cy, burner_r)["points"], height - 0.0015, height,
                                   "luminaire-housing"))
        if oven:  # door + warming drawer, both black, with a steel bar handle on the door
            strokes.append(line((-width * 0.4, -depth / 2 + door_t),
                                (width * 0.4, -depth / 2 + door_t)))
            face_w, face_y = width - 0.012, body_y0 - door_t / 2
            door_z0 = height * 0.22
            parts.append(box(0, face_y, door_z0, top - 0.008, face_w, door_t, "metal-black"))
            parts.append(box(0, face_y, height * 0.04, door_z0 - 0.008, face_w, door_t,
                             "metal-black"))
            bar = min(0.009, height * 0.01)
            handle_z = clamp(top - 0.05, door_z0 + bar, top - bar)
            parts.append(box(0, -depth / 2 + handle_d / 2, handle_z - bar, handle_z + bar,
                             width * 0.8, handle_d, "appliance-steel"))
        return tuple(strokes), tuple(parts)

    return build


def canopy_hood() -> Builder:
    """A range hood, drawn as it is seen in plan — from below.

    The reader is looking up at the underside, so the glyph is the canopy outline, the grease
    filter panel inside it, and the blower. Massing is the canopy box plus the chimney that
    carries it to the wall; a recirculating hood has no duct, so nothing leaves that chimney.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        fan_r = min(width, depth) * 0.18
        strokes = [rect(0, 0, width, depth, fill="appliance-steel"),
                   rect(0, 0, width * 0.5, depth * 0.5, weight=DETAIL_WEIGHT),
                   circle(0, 0, fan_r, weight=DETAIL_WEIGHT)]
        canopy_h = height * 0.45
        filter_t = min(0.02, canopy_h * 0.3)
        parts = [box(0, 0, filter_t, canopy_h, width, depth, "appliance-steel"),
                 box(0, 0, 0.0, filter_t, width * 0.5, depth * 0.5, "metal"),
                 # Chimney flush to the object's back (+y), where the wall is.
                 box(0, depth * 0.3, canopy_h, height, width * 0.4, depth * 0.4,
                     "appliance-steel")]
        return tuple(strokes), tuple(parts)

    return build


def tank(*, insulated: bool = True) -> Builder:
    """A water heater: a round tank in plan, massed as a box (massing here stays boxy)."""

    def build(width: float, depth: float, height: float) -> Geometry:
        radius = min(width, depth) / 2
        strokes = [circle(0, 0, radius, fill="appliance-white"),
                   circle(0, 0, radius * 0.82, weight=DETAIL_WEIGHT)]
        parts = [box(0, 0, 0.0, height * 0.92, radius * 1.9, radius * 1.9,
                     "appliance-white" if insulated else "appliance-steel"),
                 box(0, 0, height * 0.92, height, radius * 1.5, radius * 1.5, "metal")]
        return tuple(strokes), tuple(parts)

    return build


def air_handler() -> Builder:
    """A furnace / air handler: a cabinet with a filter slot and a supply plenum on top."""

    def build(width: float, depth: float, height: float) -> Geometry:
        strokes = [rect(0, 0, width, depth, fill="appliance-steel"),
                   rect(0, 0, width * 0.86, depth * 0.86, weight=DETAIL_WEIGHT),
                   line((-width / 2, -depth / 2 + depth * 0.18),
                        (width / 2, -depth / 2 + depth * 0.18))]
        filter_t = min(0.03, depth * 0.2)
        parts = [box(0, 0, 0.0, height * 0.86, width, depth, "appliance-steel"),
                 box(0, 0, height * 0.86, height, width * 0.78, depth * 0.78, "metal"),
                 box(0, -depth / 2 + filter_t / 2, height * 0.1, height * 0.24, width * 0.9,
                     filter_t, "appliance-white")]
        return tuple(strokes), tuple(parts)

    return build


def outdoor_condenser(*, grille_bars: int = 5) -> Builder:
    """An outdoor heat-pump condenser with its fan guard and front coil grille.

    A generic equipment box disappears against an exterior wall in the 3D view. The fan
    guard is the useful plan-scale cue; the raised top band and front grille make the same
    distinction survive an oblique 3D view without claiming a product-specific casing.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        top_h = height * 0.12
        grille_t = min(depth * 0.12, 0.035)
        fan_r = min(width, depth) * 0.27
        strokes = [rect(0, 0, width, depth, fill="appliance-steel"),
                   circle(0, 0, fan_r, weight=DETAIL_WEIGHT)]
        for index in range(1, max(2, grille_bars)):
            x = -width * 0.43 + width * 0.86 * index / max(2, grille_bars)
            strokes.append(line((x, -depth * 0.42), (x, depth * 0.42)))
        parts = [box(0, 0, 0.0, height - top_h, width, depth, "appliance-steel"),
                 # The shallow, contrasting top reads as the fan guard from above.
                 box(0, 0, height - top_h, height, width * 0.88, depth * 0.88, "metal"),
                 # Keep the coil grille within the declared footprint at the front face.
                 box(0, -depth / 2 + grille_t / 2, height * 0.12, height * 0.78,
                     width * 0.90, grille_t, "metal")]
        return tuple(strokes), tuple(parts)

    return build


def sauna_heater(*, stone_columns: int = 3, stone_rows: int = 3) -> Builder:
    """An electric sauna heater: a steel casing carrying an open bed of stones.

    The stones are the symbol. A heater drawn as a plain box is indistinguishable from the
    water heater standing three rooms away, and the stones are also the thing the room is
    planned around — they are what the upper bench has to sit level with and what the guard
    clearance is measured from. Drawn as a fixed grid rather than a scatter, because the
    glyph has to be byte-identical on every build.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        casing_w, casing_d = width * 0.94, depth * 0.94
        bed_w, bed_d = casing_w * 0.82, casing_d * 0.82
        columns, rows = max(1, stone_columns), max(1, stone_rows)
        stone_r = min(bed_w / columns, bed_d / rows) * 0.34
        strokes = [rect(0, 0, width, depth, fill="appliance-steel"),
                   rect(0, 0, bed_w, bed_d, fill="stone", weight=DETAIL_WEIGHT)]
        for column in range(columns):
            for row in range(rows):
                cx = -bed_w / 2 + bed_w * (column + 0.5) / columns
                cy = -bed_d / 2 + bed_d * (row + 0.5) / rows
                strokes.append(circle(cx, cy, stone_r, segments=10, weight=DETAIL_WEIGHT))
        # The stones sit *in* the top of the casing, not on a shelf above it. The collar
        # around them is four rails rather than one box: a box would enclose the stone bed
        # and hide the only part of this object anyone recognises it by.
        bed_z0 = height * 0.82
        rail_w, rail_d = (casing_w - bed_w) / 2, (casing_d - bed_d) / 2
        parts = [box(0, 0, 0.0, bed_z0, width, depth, "appliance-steel"),
                 box(0, 0, bed_z0, height, bed_w, bed_d, "stone")]
        for sign in (-1, 1):
            parts.append(box(sign * (bed_w + rail_w) / 2, 0, bed_z0, height, rail_w, casing_d,
                             "appliance-steel"))
            parts.append(box(0, sign * (bed_d + rail_d) / 2, bed_z0, height, bed_w, rail_d,
                             "appliance-steel"))
        return tuple(strokes), tuple(parts)

    return build


def meter_socket() -> Builder:
    """A utility meter socket: a grey ringless can with the glass register on its face.

    Not ``panel_board`` at a smaller size and not ``safety_switch`` either — what identifies a
    meter from the driveway is the round glass register on the cover, which neither of those
    has, and the can itself is plain galvanised steel rather than the domain fallback yellow.
    The dome is drawn *into* the front face rather than standing proud of it: the authored
    footprint is the product's overall size, which is what a clearance check measures.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        # The plan circle is the can's register seen from above, so it is sized off the
        # footprint alone — strokes are height-independent by contract. The massed dome takes
        # the same radius, capped so it cannot run off the top or bottom of a shallow can.
        dome_r = min(width, depth) * 0.42
        dome_cz = height * 0.6
        dome_rz = min(dome_r, height * 0.35)
        dome_t = min(depth * 0.5, dome_r)
        strokes = [rect(0, 0, width, depth, fill="metal"),
                   circle(0, 0, dome_r, fill="glass", weight=DETAIL_WEIGHT)]
        parts = [box(0, 0, 0.0, height, width, depth, "metal"),
                 box(0, -depth / 2 + dome_t / 2, dome_cz - dome_rz, dome_cz + dome_rz,
                     dome_r * 2, dome_t, "glass")]
        return tuple(strokes), tuple(parts)

    return build


def panel_board() -> Builder:
    """A load centre: the enclosure and its deadfront (no breakers, no plug-on SPD)."""

    def build(width: float, depth: float, height: float) -> Geometry:
        strokes = [rect(0, 0, width, depth, fill="appliance-steel"),
                   line((0, -depth / 2), (0, depth / 2))]
        face_t = min(0.02, depth * 0.2)
        parts = [box(0, 0, 0.0, height, width, depth, "appliance-steel"),
                 box(0, -depth / 2 + face_t / 2, height * 0.08, height * 0.92, width * 0.86,
                     face_t, "metal")]
        return tuple(strokes), tuple(parts)

    return build


def safety_switch() -> Builder:
    """A NEMA 3R disconnect: a small grey enclosure with a rain hood and a side lever.

    Not ``panel_board`` at a smaller size — a load centre is read by its breaker columns, and
    a disconnect has none. What identifies one on site is the operating handle hanging off the
    right-hand side and the hood that sheds water off the cover, so both are the glyph. Both
    are drawn *inside* the declared W x D: the authored footprint is the product's overall
    size, handle and hood included, which is what a clearance check has to measure.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        handle_t = clamp(width * 0.14, 0.015, 0.05)
        handle_cx = width / 2 - handle_t / 2
        body_w = width - handle_t
        body_cx = -handle_t / 2
        body_d = depth * 0.82
        body_cy = depth / 2 - body_d / 2  # the enclosure sits back against its wall
        body_z1 = height * 0.9
        strokes = [rect(body_cx, body_cy, body_w, body_d, fill="metal"),
                   rect(body_cx, body_cy, body_w * 0.8, body_d * 0.62, weight=DETAIL_WEIGHT),
                   rect(handle_cx, body_cy, handle_t, body_d * 0.42,
                        fill="luminaire-housing", weight=DETAIL_WEIGHT)]
        parts = [box(body_cx, body_cy, 0.0, body_z1, body_w, body_d, "metal"),
                 box(body_cx, 0, body_z1, height, body_w, depth, "metal"),
                 box(handle_cx, body_cy, height * 0.38, height * 0.68, handle_t,
                     body_d * 0.42, "luminaire-housing")]
        return tuple(strokes), tuple(parts)

    return build


def junction_box() -> Builder:
    """A weatherproof junction box: the can and its gasketed blank cover.

    It exists for the colour as much as the outline. An un-symboled electrical device falls
    back to the domain amber, and an amber cube on a gable reads as a live device; a NEMA 3R
    can is grey galvanised steel with a slightly lighter cover plate, which is what this
    draws. Nothing goes inside the glyph because nothing is visible inside the box — a blank
    cover is exactly what identifies one — so the plan is the can with the lid inset in it,
    and the cover stands on the face away from the wall the way ``safety_switch``'s does.
    """

    def build(width: float, depth: float, height: float) -> Geometry:
        cover_t = min(0.008, depth * 0.2)
        strokes = [rect(0, 0, width, depth, fill="metal"),
                   rect(0, 0, width * 0.72, depth * 0.72, weight=DETAIL_WEIGHT)]
        parts = [box(0, cover_t / 2, 0.0, height, width, depth - cover_t, "metal"),
                 box(0, -depth / 2 + cover_t / 2, height * 0.06, height * 0.94,
                     width * 0.88, cover_t, "appliance-steel")]
        return tuple(strokes), tuple(parts)

    return build


def spd() -> Builder:
    """A surge protective device: a small enclosure with a bolt mark on its face.

    The bolt (a Z-shaped zigzag) is what separates it from the blank junction box at plan
    scale; the 3D body is the same can with a darker face plate."""

    def build(width: float, depth: float, height: float) -> Geometry:
        cover_t = min(0.008, depth * 0.2)
        top, mid, bot = depth * 0.3, 0.0, -depth * 0.3
        zig = [(-width * 0.18, top), (width * 0.12, top), (-width * 0.12, mid),
               (width * 0.18, mid), (-width * 0.12, bot)]
        strokes = [rect(0, 0, width, depth, fill="metal"),
                   *(line(a, b, weight=DETAIL_WEIGHT) for a, b in zip(zig, zig[1:], strict=False))]
        parts = [box(0, cover_t / 2, 0.0, height, width, depth - cover_t, "metal"),
                 box(0, -depth / 2 + cover_t / 2, height * 0.06, height * 0.94,
                     width * 0.88, cover_t, "luminaire-housing")]
        return tuple(strokes), tuple(parts)

    return build


def grille(*, louvers: int = 5) -> Builder:
    """A supply/return register: the louver lines are the whole symbol."""

    def build(width: float, depth: float, height: float) -> Geometry:
        strokes = [rect(0, 0, width, depth, fill="metal")]
        for index in range(1, max(2, louvers)):
            cy = -depth / 2 + depth * index / max(2, louvers)
            strokes.append(line((-width * 0.46, cy), (width * 0.46, cy)))
        parts = [box(0, 0, 0.0, height, width, depth, "metal")]
        return tuple(strokes), tuple(parts)

    return build


register_symbols({
    "tea-kettle": tea_kettle,
    "espresso-machine": espresso_machine,
    "furnace": air_handler(),
    "heat-pump-outdoor": outdoor_condenser(),
    "heat-pump-indoor": mini_split_head,
    # An ERV/HRV core is the same read at plan scale as any other air-side cabinet — a box
    # with a filter slot and a plenum collar on top — so it shares the builder rather than
    # inventing a glyph that differs only in the label beside it.
    "erv": air_handler(),
    "water-heater": tank(),
    "rheem-proterra-plugin-80": rheem_proterra_plugin_80,
    "sauna-heater": sauna_heater(),
    "harvia-cilindro-pc110e": harvia_cilindro_pc110e,
    "panel": panel_board(),
    "meter": meter_socket(),
    "disconnect": safety_switch(),
    "junction-box": junction_box(),
    "spd": spd(),
    "register": grille(louvers=5),
})
register_symbols({"washer": appliance_case(doors=1, porthole=True, controls=True)},
                 fixture_class=FixtureClass.CLOTHES_WASHER)
register_symbols({"dryer": appliance_case(doors=1, porthole=True, controls=True)},
                 fixture_class=FixtureClass.CLOTHES_DRYER)
register_symbols({"washer-dryer-stacked": laundry_tower}, fixture_class=FixtureClass.LAUNDRY_TOWER)
register_symbols({"dishwasher": appliance_case(doors=1, body="appliance-steel")},
                 fixture_class=FixtureClass.DISHWASHER)
register_symbols({"range": cooktop(burners=4, oven=True)}, fixture_class=FixtureClass.RANGE)
# A French-door refrigerator: two fresh-food doors over a freezer drawer would need a
# nested split, so the pair of full-height doors is the honest simplification.
register_symbols({"refrigerator": appliance_case(doors=2, split="vertical",
                                                 body="appliance-steel")},
                 fixture_class=FixtureClass.REFRIGERATOR)
register_symbols({"hood": canopy_hood()}, fixture_class=FixtureClass.RANGE_HOOD)
register_symbols({"microwave": appliance_case(doors=1, body="appliance-steel"),
                  "countertop-microwave": countertop_microwave},
                 fixture_class=FixtureClass.MICROWAVE)
register_symbols({"liftmaster-87504-267-7ft": liftmaster_87504},
                 fixture_class=FixtureClass.GARAGE_DOOR_OPENER, ifc_parts=True)
register_symbols({
    "plant-reservoir": plant_reservoir,
    "plant-irrigation-rack": plant_irrigation_rack,
    "plant-leak-sensors": plant_leak_sensors,
}, ifc_parts=True)
