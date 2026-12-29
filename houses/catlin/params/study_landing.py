"""ST-S2A's landing and the three steps from it up to the attic study's floor.

The spiral arrives 19.6" under the attic floor, where the roof still leaves headroom at x=311".
The kit's 31" platform is the landing's southeast corner; one L-shaped wood deck makes up its west
and north strips, and ``ST-A-STEPS`` climbs west from it to BM-S-GALLERY. Hand note:
``notes/study_landing.md``.

It all stands on the north wall and one 4x6 on the column's beam. There is no east post:
it would stand on the kit's base plate. Uids came from ``new_uid()``, as in ``study_gallery``.
"""

from params.second_deck import SPIRAL_CENTER
from params.study_gallery import GUARD_W, LANDING, foot_angles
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
# Wholly on BM-M-SPIRAL (y 65 1/2"-72 1/2"), north of P-S-NOOK and touching it,
# their east faces flush at x 279 1/2". Its 5 1/2" runs west, toward the steps' feet.
_POST_X, _POST_Y, _POST_HALF = inch(276.75), inch(70.75), inch(2.75)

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
    # A 9 1/2" stub on the post's head: 6x6, or four 2x6 offcuts nailed up. Two
    # SDWS22800DB into P-S-NOOK beside it hold it from tipping west over the post.
    Beam(uid="9HBAFN5SQ5", tag="BM-S-LAND-S", start_node="N-S-LAND-SW", end_node="N-S-LAND-SE",
         size="6x6", bearing_refs=("P-S-LAND",), top_elevation=_JOIST_TOP),
]

_POST = Post(uid="FJ3207MM9N", tag="P-S-LAND", position=pt(_POST_X, _POST_Y),
             size="5.5x3.5",  # a 4x6, its 5 1/2" in x
             height=_JOIST_TOP - inch(5.5) - _LEVEL_2, supported_by="BM-M-SPIRAL",
             assembly="POST_PAINTED_SPF")

# Authored: the engine straps a beam only to a post size its base catalog stocks.
_STRAP = Connector(uid="3BDA3DN8FK", tag="CN-S-STRAP-LAND", kind=ConnectorKind.HOLD_DOWN,
                   position=pt(_POST_X, _POST_Y), elevation=_JOIST_TOP - inch(5.5), size="KBS1Z",
                   axis="x", connects=("BM-S-LAND-S", "P-S-LAND"), source="notes/study_landing.md")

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
    # The landing's south side, under the nook floor's edge: a board to the kit's plate,
    # on the face of the nook's header. The nook's own
    # guard, RL-A-STAIR, stands over the rest and beside the steps.
    Railing(uid="DAAQDQBTR5", tag="RL-A-LAND-S", type_ref="RAILING-OAK-END-BOARD",
            path=(pt(_WEST, _SOUTH + inch(0.375)), pt(_PLATE_W, _SOUTH + inch(0.375))),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=LANDING,
            post_spacing=inch(12), rail_count=0, mount="panel", infill="panel",
            infill_material="oak-trim"),
    # Between the kit's east rail and the wall: a 3/4" oak board, screwed to the landing's end
    # and a wall stud.
    Railing(uid="R54VFFGV5Z", tag="RL-A-LAND-E", type_ref="RAILING-OAK-END-BOARD",
            path=(pt(_EAST, _PLATE_N), pt(_EAST, _NORTH)),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=LANDING,
            post_spacing=inch(12), rail_count=0, mount="panel", infill="panel",
            infill_material="oak-trim"),
    # Three risers need no handrail (R311.7.8 starts at four); this one is for the low light. Its two
    # brackets screw to RL-A-STAIR's posts, 3 1/2" south of it.
    Railing(uid="D21DGSV29J", tag="RL-A-STEPS-HR", type_ref="RAILING-EXT-ALUMINUM-ADA-HANDRAIL",
            path=(pt(inch(277), inch(71.4)), pt(GUARD_W, inch(71.4))),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(34.25), base_elevation=LANDING,
            post_spacing=inch(72), rail_count=1, mount="post", assembly="RAILING_DARK_METAL",
            role="handrail", serves_stair="ST-A-STEPS", top_height=inch(34.25),
            graspable_profile="1.5in round — Type I",
            start_termination="newel", end_termination="newel"),
]

SECOND_ELEMENTS = [*_NODES, *_BEAMS, _POST, _STRAP,
                   *foot_angles("P-S-LAND", "LAND", _POST_X, _POST_Y, ("668K7VPY0J", "DQF0T79ET6"),
                                _POST_HALF)]
ATTIC_ELEMENTS = [DECK, STEPS, *GUARDS]
