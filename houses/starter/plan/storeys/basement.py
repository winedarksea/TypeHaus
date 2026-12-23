# haus: editable
# Unfinished full basement (decision 164): 8" cast walls 8'-0" tall, waterproofed and
# dimple-boarded outside, exposed TSX-8500 inside; strip footings in tiled stone beds that
# drain to SM-RADON; a 4" slab on a 10-mil retarder and 4" of stone; an egress window.
#
# Datums: the main deck's joists top out at 0'-0"; 11 7/8" I-joists on a 1 1/2" PT sill put
# the wall top at -1'-1 3/8" and the 8'-0" pour's foot at -9'-1 3/8". The slab bears on the
# footings' inside lip, so its top (the storey datum) is 4" up, at -8'-9 3/8".
#
# The centre bearing line (y=13') is a full-height 2x6 bearing wall on its own footing from
# x=11'-4" to the stair foot (the basement stair's south stringer needs a wall to hang on,
# DCA 6's 6'-0" sawn span), with a flush LVL either side of it (BM-MAIN-W/-E, storey main)
# bearing on the end pours' sills.
from typehaus import (
    Alarm,
    AlarmKind,
    BarSpec,
    DrainTile,
    Footing,
    FootingBedding,
    FoundationWall,
    Node,
    Occupancy,
    Railing,
    RailingKind,
    ReinforcementSpec,
    Room,
    Slab,
    Stair,
    StructuralRole,
    Wall,
    Window,
    WindowWell,
    face,
    from_node,
    ft,
    inch,
    pt,
)

NODES = [
    Node(uid="7MX03HXC40", tag="N-B-1", position=pt(ft(0), ft(0))),
    Node(uid="R3GR0CSAS8", tag="N-B-2", position=pt(ft(36), ft(0))),
    Node(uid="FJD41CNC84", tag="N-B-3", position=pt(ft(36), ft(26))),
    Node(uid="FWFZFEN7AN", tag="N-B-4", position=pt(ft(0), ft(26))),
    # Stair walls: free-standing, so each end is an open end.
    Node(uid="N9XB7GGJGV", tag="N-B-STR-S1", position=pt(ft(11, 4), ft(13)), open_end=True),
    Node(uid="7PJ4EZD6WN", tag="N-B-STR-S2", position=pt(ft(25, 4.375), ft(13)), open_end=True),
    Node(uid="442ZC6YDVQ", tag="N-B-STR-N1", position=pt(ft(14, 4), ft(16, 6)), open_end=True),
    Node(uid="6P6FS467FD", tag="N-B-STR-N2", position=pt(ft(25, 6), ft(16, 6)), open_end=True),
]

# Minn. R. 1309.0404 / IRC R404.1.3.2: Table R404.1.2(8)'s verticals, 1 1/4" at most off the
# inside face, and Table R404.1.2(1)'s two #4 rows for a wall 8' or less (notes §5).
_FW_STEEL = ReinforcementSpec(
    bars=(BarSpec(role="vertical", bar=6, spacing=inch(43.0), face="interior"),
          BarSpec(role="horizontal", bar=4, count=2, face="interior")),
    cover=inch(1.25),
    source="IRC Table R404.1.2(8) verticals, R404.1.3.3.7.2 location; Table R404.1.2(1) horizontals: one #4 within 12 in. of the top, one near mid-height",
)

# The pour's outside face is on the node line, under the framed wall's stud face; each
# perimeter footing centres on the pour, 4" in from that line (not on the foam).
WALLS = [
    FoundationWall(uid="BYG2EZ3RJN", tag="W-B-S", start_node="N-B-1", end_node="N-B-2",
                   assembly="FOUNDATION_WALL_8_WP_DIMPLE_POLYISO", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-109.375),
                   lateral_support="top_and_bottom",
                   vertical_reinforcement='#6 @ 43" o.c.',
                   reinforcement=_FW_STEEL),
    FoundationWall(uid="0VDR0XP2DM", tag="W-B-E", start_node="N-B-2", end_node="N-B-3",
                   assembly="FOUNDATION_WALL_8_WP_DIMPLE_POLYISO", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-109.375),
                   lateral_support="top_and_bottom",
                   vertical_reinforcement='#6 @ 43" o.c.',
                   reinforcement=_FW_STEEL),
    FoundationWall(uid="B0DTR3DQ39", tag="W-B-N", start_node="N-B-3", end_node="N-B-4",
                   assembly="FOUNDATION_WALL_8_WP_DIMPLE_POLYISO", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-109.375),
                   lateral_support="top_and_bottom",
                   vertical_reinforcement='#6 @ 43" o.c.',
                   reinforcement=_FW_STEEL),
    FoundationWall(uid="S39XER0TWF", tag="W-B-W", start_node="N-B-4", end_node="N-B-1",
                   assembly="FOUNDATION_WALL_8_WP_DIMPLE_POLYISO", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-109.375),
                   lateral_support="top_and_bottom",
                   vertical_reinforcement='#6 @ 43" o.c.',
                   reinforcement=_FW_STEEL),
    # Full height: FS-MAIN's joists bear on it between the two flush beams, which land on its ends.
    Wall(uid="S479C4V9CX", tag="W-B-STR-S", start_node="N-B-STR-S1", end_node="N-B-STR-S2",
         assembly="INT_2X6_BRG", structural_role=StructuralRole.BEARING),
    # The stair's north side, up to the main deck; it also carries FO-BSMT-STAIR's header.
    Wall(uid="KB3Q7Q8DTY", tag="W-B-STR-N", start_node="N-B-STR-N1", end_node="N-B-STR-N2",
         assembly="INT_2X4_PARTITION", structural_role=StructuralRole.BEARING),
]

FOOTINGS = [
    # One #4 bar the length of the strip: the concrete-encased electrode (NEC 250.52(A)(3)),
    # not reinforcement (R403.1 reads the strip as plain).
    Footing(uid="EGWV3BP741", tag="FT-B-S", under="W-B-S", width=inch(20), depth=inch(8), offset=inch(4),
            assembly="FOOTING_CAPILLARY_COAT",
            reinforcement=ReinforcementSpec(cover=inch(3), bars=(
                BarSpec(role="electrode", bar=4, count=1, coating="black"),))),
    Footing(uid="3XKQN4RZ6N", tag="FT-B-E", under="W-B-E", width=inch(20), depth=inch(8), offset=inch(4),
            assembly="FOOTING_CAPILLARY_COAT"),
    Footing(uid="KD07DXGYGQ", tag="FT-B-N", under="W-B-N", width=inch(20), depth=inch(8), offset=inch(4),
            assembly="FOOTING_CAPILLARY_COAT"),
    Footing(uid="GGZXK738FD", tag="FT-B-W", under="W-B-W", width=inch(20), depth=inch(8), offset=inch(4),
            assembly="FOOTING_CAPILLARY_COAT"),
    # BM-MAIN-W/-E land on W-B-STR-S: girder_footing/FT-B-STR-S grades it at 1,500 psf
    # (notes/starter_basis.md §5). 18" keeps the plain strip's projection under T; 32" x 14"
    # passes that average but not the soil under the beam ends (§5).
    Footing(uid="Y8175TP336", tag="FT-B-STR-S", under="W-B-STR-S", width=inch(40), depth=inch(18),
            center_on="wall", assembly="FOOTING_STRIP"),
    # The stair wall carries no girder: Table R403.1(1) at 1,500 psf asks 19" x 6".
    Footing(uid="PP4Z389Z1T", tag="FT-B-STR-N", under="W-B-STR-N", width=inch(20), depth=inch(9),
            center_on="wall", assembly="FOOTING_STRIP"),
]

# The perimeter beds: each ring's tile runs both faces of its footing (inside it lies in the
# slab's stone, the interior tile), and the four rings touch at the corners as one body of
# stone that SM-RADON sits in. The stair footings retain nothing and take no tile.
BEDDINGS = [
    FootingBedding(uid="3GS2ZV2HDV", tag="FB-B-S", host_ref="FT-B-S", undercut=inch(6),
                   drain_tile_spec=DrainTile(diameter=inch(4), discharge="SM-RADON")),
    FootingBedding(uid="1TPTJD5WSV", tag="FB-B-E", host_ref="FT-B-E", undercut=inch(6),
                   drain_tile_spec=DrainTile(diameter=inch(4), discharge="SM-RADON")),
    FootingBedding(uid="BDWEN7CWFB", tag="FB-B-N", host_ref="FT-B-N", undercut=inch(6),
                   drain_tile_spec=DrainTile(diameter=inch(4), discharge="SM-RADON")),
    FootingBedding(uid="NGRDYFYVPX", tag="FB-B-W", host_ref="FT-B-W", undercut=inch(6),
                   drain_tile_spec=DrainTile(diameter=inch(4), discharge="SM-RADON")),
]

SLABS = [
    Slab(uid="GK3KAMK31W", tag="SL-B-FLOOR", kind="pour", thickness=inch(4),
         assembly="SLAB_4_XPS2_POLY10_STONE4",
         outline=(pt(inch(8), inch(8)), pt(inch(424), inch(8)), pt(inch(424), inch(304)),
                  pt(inch(8), inch(304)))),
]

# Under ST-MAIN, climbing west to the passage; both stringers hang on the stair walls.
STAIRS = [
    Stair(uid="93570DTJ5E", tag="ST-BSMT", floor_opening="FO-BSMT-STAIR", from_storey="basement",
          to_storey="main", width=inch(36), run_direction="x", run_reversed=True,
          start=pt(inch(304.375), inch(159.5)), riser_thickness=inch(0.75),
          # Sealed slab to the main deck's 3/4" subfloor + 0.12" vinyl sheet (R311.7.5.1).
          base_elevation=inch(-105.375), top_elevation=inch(0.87),
          head_nosing_material="oak",
          bearing_refs=("W-B-STR-S", "W-B-STR-N")),
]

# R310.1 reaches every basement in MN. A 30x36 casement, its sill 44" off the wall base (the
# footing top), 40" off the slab. Its well is derived (decision 172, plan/window_wells.py):
# block courses from 16" under the sill, rim 4 5/8" over the grade at the wall, 50" deep, so it
# takes a ladder (R310.2.3.1). Its stone drains down the wall face to the footing tile.
OPENINGS = [
    Window(uid="98T3JVMPZ0", tag="WIN-B-EGRESS", host="W-B-N", type_ref="WT-3036",
           position=from_node("N-B-3", inch(72)), sill_height=inch(44)),
]

WELLS = [
    WindowWell(uid="7FKA7GA80D", tag="WW-B-EGRESS", serves_opening="WIN-B-EGRESS",
               drain="stone_to_footing_drain"),
]

ROOMS = [
    Room(uid="7SPY3HC020", tag="RM-Basement", seed=pt(ft(6), ft(6)),
         occupancy=Occupancy.UTILITY, floor_finish="sealed-concrete",
         exposed_services="an unfinished basement leaves its services exposed"),
]

ALARMS = [
    Alarm(uid="C1XHMR162A", tag="AL-Basement", kind=AlarmKind.COMBO, smoke_sensor="photoelectric", room="RM-Basement",
          circuit="CKT-ALARMS"),
]

RAILINGS = [
    # R311.7.8: one wall rail, 1.55" clear of the north wall's finish face.
    Railing(uid="D3CNDSHEJ3", tag="RL-BSMT", path=(pt(inch(304.375), inch(193.125)), pt(inch(174.375), inch(193.125))),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=inch(-105.375),
            post_spacing=inch(48), post_size="2x2", rail_count=1, mount="wall",
            role="handrail", serves_stair="ST-BSMT", top_height=inch(36),
            graspable_profile="1.9in round — Type I", type_ref="RAILING-WALL-HANDRAIL",
            start_termination="wall_return", end_termination="wall_return"),
]
