"""A box round one right-angle winder flight, ``ST-W``: the winder layout's own house.

No reference house has to keep a winder for the layout to stay covered. The stair and its
hand figures are ``docs/winder-stair-geometry.md``. Storeys ``lower`` (0'), ``main`` (10') and
``upper`` (20') stand on one ring of walls. The flight enters north along the east wall,
turns west on three winders under the intact ``FS-UPPER`` deck, and climbs twelve treads
through ``FO-W`` to ``RM-LOFT``; its south side stands open over ``RM-STUDY``.
"""

from __future__ import annotations

import uuid

import typehaus.library as catalog
from typehaus.model import (
    Assembly,
    Building,
    DeckLayer,
    ElectricalDevice,
    FloorOpening,
    FloorOpeningPurpose,
    FloorSystem,
    JoistReinforcement,
    JoistSpec,
    Layer,
    LayerFunction,
    Library,
    Location,
    LuminaireType,
    Material,
    MillworkStandard,
    Mount,
    MountKind,
    Node,
    Occupancy,
    PlanModel,
    Project,
    PublishedSpan,
    Railing,
    RailingType,
    Room,
    Site,
    Stair,
    Storey,
    Wall,
    WallAttachment,
    WallMountSpec,
    WinderFramingSpec,
    WinderTurnSpec,
)
from typehaus.model.enums import DeviceKind, LuminaireForm, RailingKind, StructuralRole
from typehaus.quantities import degF, ft, inch, pt

EAST_FACE, NORTH_FACE = 281.375, 105.75  # the finish faces the turn stands against
SOUTH_EDGE = 69.625  # FO-W's south edge, the flight's own open face
HEAD = 112.375  # FO-W's west edge, where the flight arrives


def _in(*points):
    return tuple(pt(inch(x), inch(y)) for x, y in points)


TURN = WinderTurnSpec(
    footprint=_in((0, 0), (0, 48.25), (48.25, 48.25), (48.25, 12.25), (36, 12.25), (36, 0)),
    inner_boundary=_in((36, 0), (36, 7.3125), (36, 12.25), (40.9375, 12.25), (48.25, 12.25)),
    riser_lines=(_in((36, 0), (0, 0)), _in((36, 7.3125), (0, 27.3125)),
                 _in((40.9375, 12.25), (20.9375, 48.25)), _in((48.25, 12.25), (48.25, 48.25))))

WINDER_STAIR = Stair(
    uid="STWINDER01", tag="ST-W", floor_opening="FO-W", from_storey="main", to_storey="upper",
    width=ft(3), newel_profile=None, base_elevation=inch(121.5), top_elevation=inch(241.5),
    layout="right_angle_winder", turn_direction="left", run_direction="x", run_reversed=True,
    winder_count=3, tread_thickness=inch(1), riser_thickness=inch(0.75), winder_turn=TURN,
    winder_framing=WinderFramingSpec(
        subdeck_thickness=inch(0.75), subdeck_material="plywood-subfloor", rim_profile="2x8",
        support_spacing=inch(16), departing_rim_plies=2),
    bearing_refs=("W-E-main", "W-N-main"),
    start=pt(inch(EAST_FACE), inch(57.5)),
    stringer_profile="1.75x11.875 LSL", stringer_material="lsl", stringer_spacing=inch(18),
    underside_material="gwb",
    published_stringer_span=PublishedSpan(
        source="Weyerhaeuser #9010 (June 2021) p.4, 1-Ply TimberStrand LSL Stringers",
        table="1 3/4\" 1.55E, 11 7/8\", 36\" tread width, 3 stringers: 11'-8\"",
        member="1.75x11.875 LSL", span=ft(11, 8), spacing=inch(18), carried_span=ft(3),
        load_psf=52.0, deflection_limit="L/360", min_throat_in=5.75,
        condition="riser 7 3/4\" max, tread 10\" min"))

_FASCIA_Y = 69.625
RAILINGS = (
    # Three guards share the open side: the raked bay, the skirt west of its newel, and the
    # deck guard over both. One wall rail wraps the turn and follows the flight.
    Railing(uid="RLFLIGHT01", tag="RL-FLIGHT", type_ref="RAILING-INT-STAIR-GUARD",
            path=_in((181.5, _FASCIA_Y), (233.125, _FASCIA_Y)),
            kind=RailingKind.METAL_FASCIA_MOUNT, height=inch(36), base_elevation=ft(10),
            post_spacing=inch(55), post_size="3x3", rail_count=2, mount="fascia",
            fascia_face_offset=inch(-0.125), fascia_bracket_drop=inch(1.5),
            assembly="RAIL-METAL", role="guard", serves_stair="ST-W", top_height=inch(36),
            infill="balusters", baluster_spacing=inch(4)),
    Railing(uid="RLSKIRT001", tag="RL-SKIRT", type_ref="RAILING-SKIRT",
            path=_in((180, _FASCIA_Y), (140.75, _FASCIA_Y)), height=inch(34),
            base_elevation=ft(10), post_spacing=inch(48), rail_count=0, mount="panel",
            panel_top_elevation=inch(227.375), role="guard", serves_stair="ST-W",
            infill="panel"),
    Railing(uid="RLDECK0001", tag="RL-DECK", type_ref="RAILING-INT-STAIR-GUARD",
            path=_in((EAST_FACE, 67.125), (HEAD, 67.125)),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=inch(241.5),
            post_spacing=inch(60), post_size="3x3", rail_count=2, mount="surface",
            assembly="RAIL-METAL", role="guard", infill="balusters",
            baluster_spacing=inch(4)),
    Railing(uid="RLHAND0001", tag="RL-HAND", type_ref="RAILING-WALL-HANDRAIL",
            path=_in((278.875, 32.25), (278.875, 65), (278.875, 103.25), (231, 103.25),
                     (199, 103.25), (166, 103.25), (123, 103.25), (113.125, 103.25)),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=ft(20),
            post_spacing=inch(48), post_size="2x2", rail_count=1, mount="wall",
            assembly="RAIL-METAL", role="handrail", serves_stair="ST-W", top_height=inch(36),
            graspable_profile="1.9in round — Type I", start_termination="wall_return",
            end_termination="wall_return"),
)


def _library() -> Library:
    wall = catalog.INT_2X6_BRG_HALF
    metal = Assembly(tag="RAIL-METAL", layers=(
        Layer(name="rail", material_ref="rail-metal", thickness=inch(3),
              function=LayerFunction.STRUCTURE),))
    return Library(
        materials=(*catalog.ALL_MATERIALS,
                   Material(tag="rail-metal", name="Rail metal"),
                   Material(tag="tread-oak", name="Oak tread, 5/4", species="oak",
                            requires_custom_milling=True, nominal_quarters=5,
                            milling_profile="bullnose"),
                   Material(tag="riser-oak", name="Oak riser, 4/4", species="oak",
                            requires_custom_milling=True, nominal_quarters=4,
                            milling_profile="S4S"),
                   Material(tag="skirt-board", name="Skirt board", species="poplar")),
        assemblies=(wall, catalog.INT_2X4_PARTITION_HALF, metal),
        railing_types=(*catalog.ALL_RAILING_TYPES,
                       RailingType(tag="RAILING-WALL-HANDRAIL", name="Round wall rail",
                                   rail_diameter=inch(1.9), bracket_spacing_max=inch(54),
                                   wall_mount=WallMountSpec(
                                       bracket_product="BRACKET-1", return_product="RETURN-1",
                                       source="test")),
                       RailingType(tag="RAILING-SKIRT", name="Skirt panel",
                                   infill_material="skirt-board", panel_thickness=inch(0.75))),
        electrical_device_types=(
            LuminaireType(tag="LT-SCONCE", name="Stair sconce", footprint=(inch(9), inch(4)),
                          height=inch(3.5), form=LuminaireForm.SCONCE),))


def _ring(storey: str) -> list:
    """W-S/E/N/W-<storey>: the east and north room faces stand on the turn's own edges."""
    east, north = EAST_FACE + 3.25, NORTH_FACE + 2.25  # half a 6 1/2" and a 4 1/2" wall
    corners = {"SW": (0, 0), "SE": (east, 0), "NE": (east, north), "NW": (0, north)}
    sides = (("S", "SW", "SE"), ("E", "SE", "NE"), ("N", "NE", "NW"), ("W", "NW", "SW"))
    below = {"main": "lower", "upper": "main"}.get(storey)
    return [
        *(Node(uid=f"N{key}{storey:X<7}"[:10].upper(), tag=f"N-{key}-{storey}",
               position=pt(inch(x), inch(y))) for key, (x, y) in corners.items()),
        *(Wall(uid=f"W{side}{storey:X<8}"[:10].upper(), tag=f"W-{side}-{storey}",
               start_node=f"N-{a}-{storey}", end_node=f"N-{b}-{storey}", top=ft(9),
               assembly="INT_2X4_PARTITION_HALF" if side == "N" else "INT_2X6_BRG_HALF",
               structural_role=(StructuralRole.BEARING if side in "EW"
                                else StructuralRole.UNKNOWN),
               stacks_on=f"W-{side}-{below}" if below else None) for side, a, b in sides)]


def _floor(uid, tag, below, **fields) -> FloorSystem:
    return FloorSystem(
        uid=uid, tag=tag, subfloor=DeckLayer(material_ref="plywood-subfloor",
                                             thickness=inch(0.75)),
        ceiling_below=(Layer(name="ceil", material_ref="gwb", thickness=inch(0.625),
                             function=LayerFunction.FINISH),),
        joists=JoistSpec(member="11.875 I-joist", spacing=inch(16), direction="x",
                         bearing_refs=(f"W-W-{below}", f"W-E-{below}"),
                         line_overrides=((inch(64), inch(66)),) if tag == "FS-UPPER" else ()),
        **fields)


def _room(uid, tag, occupancy) -> Room:
    return Room(uid=uid, tag=tag, seed=pt(ft(3), ft(3)), occupancy=occupancy, floor_finish="oak")


def _switch(uid, tag, wall, elevation, at) -> ElectricalDevice:
    return ElectricalDevice(
        uid=uid, tag=tag, kind=DeviceKind.SWITCH, room="RM-STUDY" if "main" in wall else "RM-LOFT",
        location=Location(attachment=WallAttachment(
            wall_ref=wall, face="left", distance_from_start=inch(at))),
        mount=Mount(kind=MountKind.WALL, elevation=elevation))


def winder_plan(*, stair: Stair = WINDER_STAIR, drop=(), replace=()) -> PlanModel:
    """The house, less the tags in ``drop`` and with ``replace``'s elements swapped in by tag."""
    storeys = tuple(
        Storey(uid=f"ST{tag:X<8}".upper(), tag=tag, elevation=ft(z), default_ceiling_height=ft(9))
        for tag, z in (("lower", 0), ("main", 10), ("upper", 20)))
    opening = FloorOpening(
        uid="FOWINDER01", tag="FO-W", purpose=FloorOpeningPurpose.STAIR,
        cuts_ceiling_below=True, bearing_refs=("W-E-main",),
        outline=_in((HEAD, SOUTH_EDGE), (EAST_FACE, SOUTH_EDGE), (EAST_FACE, NORTH_FACE),
                    (HEAD, NORTH_FACE)))
    sconce = ElectricalDevice(
        uid="EDSCONCE01", tag="ED-SCONCE", kind=DeviceKind.LIGHT, type_ref="LT-SCONCE",
        room="RM-STUDY", controlled_by=("ED-SW-FOOT", "ED-SW-HEAD"), serves_stair="ST-W",
        location=Location(attachment=WallAttachment(
            wall_ref="W-N-main", face="left", distance_from_start=inch(80))),
        mount=Mount(kind=MountKind.WALL, elevation=ft(7, 6)))
    elements = {
        "lower": [*_ring("lower"), _room("RMCELLAR01", "RM-CELLAR", Occupancy.STORAGE)],
        "main": [
            *_ring("main"), _room("RMSTUDY001", "RM-STUDY", Occupancy.OFFICE),
            # Two sistered full-span plies carry the departing-rim reactions.
            _floor("FSMAIN0001", "FS-MAIN", "lower", reinforcements=(JoistReinforcement(
                at=pt(inch(230.375), inch(66.875)), plies=3, blocking=True,
                source="ST-W departing-rim reactions"),)),
            sconce, _switch("EDSWFOOT01", "ED-SW-FOOT", "W-E-main", inch(48), 20)],
        "upper": [
            *_ring("upper"), _room("RMLOFT0001", "RM-LOFT", Occupancy.OFFICE),
            opening, _floor("FSUPPER001", "FS-UPPER", "main", openings=("FO-W",)),
            _switch("EDSWHEAD01", "ED-SW-HEAD", "W-N-upper", inch(48), 200),
            *RAILINGS, stair,
            MillworkStandard(uid="MWWINDER01", tag="MW-1", stool_material_ref="riser-oak",
                             stool_thickness=inch(1), stool_overhang=inch(0.75),
                             stool_horn=inch(1), max_board_width=inch(18),
                             tread_material_ref="tread-oak", tread_stairs=("ST-W",),
                             riser_material_ref="riser-oak")],
    }
    swap = {e.tag: e for e in replace}
    return PlanModel(
        project=Project(
            name="Winder", project_uuid=uuid.UUID("00000000-0000-4000-8000-0000000000c1"),
            site=Site(lat=44.9, lon=-93.2, elevation=ft(830), design_temp_heating=degF(-15),
                      design_temp_cooling=degF(90)), building=Building(name="Winder")),
        library=_library(), storeys=storeys,
        elements={tag: tuple(swap.get(e.tag, e) for e in rows if e.tag not in drop)
                  for tag, rows in elements.items()})
