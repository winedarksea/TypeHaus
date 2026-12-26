"""ST-S2A's landing and the three steps from it up to the attic study's floor.

The spiral arrives 19.6" under the attic floor, where the roof still leaves headroom at x=311".
The kit's 31" platform is the landing's southeast corner; one L-shaped wood deck makes up its west
and north strips, and ``ST-A-STEPS`` climbs west from it to BM-S-GALLERY. Hand note:
``notes/study_landing.md``.

It all stands on the north wall and one 4x4 on the column's joist pack. There is no east post:
it would stand on the kit's base plate. Uids came from ``new_uid()``, as in ``study_gallery``.
"""

from params.second_deck import SPIRAL_CENTER
from params.study_gallery import GUARD, GUARD_X, LANDING
from plan.framing_standards import SUBFLOOR_FASTENING
from typehaus import (Beam, Connector, ConnectorKind, DeckLayer, FloorSystem, JoistSpec, Layer,
                      LayerFunction, Node, Post, Railing, RailingKind, Stair, ft, inch, pt)
from typehaus.geometry import rect

_FINISH = inch(1.5)  # 3/4" oak on 3/4" subfloor, as both studies
_LEVEL_2, _ATTIC = ft(10), ft(20)
_JOIST_TOP = LANDING - _FINISH

# Landing x 273 1/2"-311", y 69"-105 3/4" (the finished wall). The kit's plate is x 280"-311",
# y 69"-100". The floor runs on 3" under the first step, for the stringers' feet to stand on.
_FOOT, _WEST, _PLATE_W, _EAST = inch(270.5), inch(273.5), inch(280), SPIRAL_CENTER.x
_SOUTH, _PLATE_N, _NORTH = SPIRAL_CENTER.y, inch(100), inch(105.75)

# --- landing framing ----------------------------------------------------------------------
_POST_X, _POST_Y = inch(275.25), inch(72.75)

_NODES = [
    Node(uid="16NAFG720F", tag="N-S-LAND-NW", position=pt(_FOOT, inch(103.25)), open_end=True),
    Node(uid="6094MZ7AAN", tag="N-S-LAND-NE", position=pt(_EAST, inch(103.25)), open_end=True),
    Node(uid="7QFF4QPZBH", tag="N-S-LAND-SW", position=pt(_FOOT, inch(71.75)), open_end=True),
    Node(uid="5F8QK035G7", tag="N-S-LAND-SE", position=pt(_PLATE_W, inch(71.75)), open_end=True),
]

_BEAMS = [
    # The ledger, built solid: one 2x6 screwed to W-S-SS2's studs before the board goes on, three
    # more nailed to it, out to 1/4" off the kit's plate. The plate's north lags go in here.
    Beam(uid="DVHG6W5FTB", tag="BM-S-LAND-N", start_node="N-S-LAND-NW", end_node="N-S-LAND-NE",
         size="4-2x6", bearing_refs=("W-S-SS2",), top_elevation=_JOIST_TOP),
    # A 9 1/2" stub on the post's head: 6x6, or four 2x6 offcuts nailed up.
    Beam(uid="9HBAFN5SQ5", tag="BM-S-LAND-S", start_node="N-S-LAND-SW", end_node="N-S-LAND-SE",
         size="6x6", bearing_refs=("P-S-LAND",), top_elevation=_JOIST_TOP),
]

_POST = Post(uid="FJ3207MM9N", tag="P-S-LAND", position=pt(_POST_X, _POST_Y), size="4x4",
             height=_JOIST_TOP - inch(5.5) - _LEVEL_2, supported_by="BM-M-LAND-BLK",
             assembly="POST_PAINTED_SPF")

DECK = FloorSystem(
    uid="6D5AEPE666", tag="FS-A-LAND", top_elevation=_JOIST_TOP,
    # Two joists hung post stub to ledger: the west one under the steps' feet, the east one for
    # the plate's west lags.
    joists=JoistSpec(member="2x6", spacing=inch(8), direction="y",
                     bearing_refs=("BM-S-LAND-S", "BM-S-LAND-N")),
    subfloor=DeckLayer(material_ref="plywood-subfloor", thickness=inch(0.75),
                       nailing=SUBFLOOR_FASTENING),
    ceiling_below=(Layer(name="gwb-ceil", material_ref="gwb", thickness=inch(0.625),
                         function=LayerFunction.FINISH),),
    outline=rect(inch(271.25), inch(74.5), inch(279.25), inch(100.25)),
    # An L round the plate's west and north edges.
    subfloor_outline=(pt(_FOOT, _SOUTH), pt(_PLATE_W, _SOUTH), pt(_PLATE_W, _PLATE_N),
                      pt(_EAST, _PLATE_N), pt(_EAST, _NORTH), pt(_FOOT, _NORTH)),
    source="ST-S2A's landing round the kit's plate; notes/study_landing.md")

# The post stands half on the column's pack and half on this block, hung between the pack and the
# y=80" joist, webs packed out as at P-S-NOOK.
_BLOCK_S, _BLOCK_N = inch(72.46875), inch(78.84375)
_BLOCK_NODES = [
    Node(uid="KSRRV3JVCD", tag="N-M-LAND-BLK-S", position=pt(_POST_X, _BLOCK_S), open_end=True),
    Node(uid="WCP54XREYY", tag="N-M-LAND-BLK-N", position=pt(_POST_X, _BLOCK_N), open_end=True),
]
_BLOCK = Beam(uid="0X7Y27KR9W", tag="BM-M-LAND-BLK", start_node="N-M-LAND-BLK-S",
              end_node="N-M-LAND-BLK-N", size="3.5x11.875 LVL", bearing_refs=("FS-S-EAST",),
              assembly="BEAM_LVL", top_elevation=_LEVEL_2)
_BLOCK_HANGERS = [
    Connector(uid=uid, tag=tag, kind=ConnectorKind.JOIST_HANGER, position=pt(_POST_X, y),
              elevation=_LEVEL_2 - inch(5.9375), size="IUS3.56/11.88",
              connects=("BM-M-LAND-BLK", "FS-S-EAST", "P-S-LAND"))
    for uid, tag, y in (("63N201C830", "CN-M-HGR-LAND-S", _BLOCK_S + inch(1)),
                        ("91E3QAAADY", "CN-M-HGR-LAND-N", _BLOCK_N - inch(1)))
]

# --- the steps ------------------------------------------------------------------------------
# Three stringers. Their heads hang on BM-S-GALLERY's face, 3/4" packed out behind the top
# riser; the engine bills the LSCZ connectors.
STEPS = Stair(
    uid="30YKANXTNF", tag="ST-A-STEPS", from_storey="attic", to_storey="attic",
    base_elevation=LANDING, top_elevation=_ATTIC + _FINISH,
    width=_NORTH - _SOUTH, start=pt(_WEST, _SOUTH), run_direction="x", run_reversed=True,
    tread_depth=inch(11), nosing_depth=inch(1), tread_thickness=inch(1),
    riser_thickness=inch(0.75), stringer_spacing=inch(18.5), tread_material="oak-tread",
    riser_material="oak-riser")

# --- guards and rail ------------------------------------------------------------------------
GUARDS = [
    # South side of the steps and landing: from RL-A-STAIR's north post down to one post in a
    # bracket on BM-S-LAND-S. Its line stands outside y=69", so the way stays 36 3/4" clear.
    Railing(uid="CDF7EXVQ52", tag="RL-A-STEPS",
            path=(pt(GUARD_X, _SOUTH), pt(inch(277), _SOUTH)), start_post_ref="RL-A-STAIR",
            fascia_face_offset=inch(0), fascia_bracket_drop=inch(2), serves_stair="ST-A-STEPS",
            extend_stair_rake=True,
            **{**GUARD, "kind": RailingKind.METAL_FASCIA_MOUNT, "mount": "fascia",
               "base_elevation": LANDING}),
    # Between the kit's east rail and the wall: a 3/4" oak board, screwed to the landing's end
    # and a wall stud.
    Railing(uid="R54VFFGV5Z", tag="RL-A-LAND-E", type_ref="RAILING-OAK-END-BOARD",
            path=(pt(_EAST, _PLATE_N), pt(_EAST, _NORTH)),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=LANDING,
            post_spacing=inch(12), rail_count=0, mount="panel", infill="panel",
            infill_material="oak-trim"),
    # Three risers need no handrail (R311.7.8 starts at four); this one is for the low light.
    Railing(uid="D21DGSV29J", tag="RL-A-STEPS-HR", type_ref="RAILING-EXT-ALUMINUM-ADA-HANDRAIL",
            path=(pt(inch(277), inch(71.4)), pt(GUARD_X, inch(71.4))),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(34.25), base_elevation=LANDING,
            post_spacing=inch(72), rail_count=1, mount="post", assembly="RAILING_DARK_METAL",
            role="handrail", serves_stair="ST-A-STEPS", top_height=inch(34.25),
            graspable_profile="1.5in round — Type I",
            start_termination="newel", end_termination="newel"),
]

MAIN_ELEMENTS = [*_BLOCK_NODES, _BLOCK, *_BLOCK_HANGERS]
SECOND_ELEMENTS = [*_NODES, *_BEAMS, _POST]
ATTIC_ELEMENTS = [DECK, STEPS, *GUARDS]
