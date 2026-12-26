"""The study void: spiral stair, gallery beam, hoist nook, ties and guards, in one place.

``FO-A-STAIR`` (storeys/attic.py) opens the study to the roof, x 252 3/4"-425 3/8", wall to wall in
y. What stands in or round it is here, because the pieces only work together:

* ``BM-S-GALLERY`` carries the attic joists cut at x=252 3/4" and is the well's west rim.
* ``FS-A-NOOK`` fills the southwest corner back in (x 252 3/4"-282", y to 42"), so the hoist has a
  floor to land loads on. The framing solver opens rectangles only: an L is a rectangle plus a
  smaller deck.
* The well's own south trimmer pack lies on W-S-S2's plates, carries both beams past the balcony
  door to W-S-C1 and W-S-E1, and is what spans the south wall sideways between them.
* ``BM-S-VOID-E`` closes the joist band under the rafter plate, where joist ends used to be.

Hand notes: ``notes/study_void.md`` (floor), ``notes/spiral_column_load.md`` (column),
``notes/attic_hook.md`` (hoist). A module and not an editable file, as ``params/second_deck.py``:
the lines share constants. ``haus fmt`` never visits ``params/``; uids came from ``new_uid()``.
"""

from params.second_deck import SPIRAL_CENTER, TJI_230_FLOOR_SPAN
from library import MYLEN_CONDOR_60_CLEAR_WIDTH, MYLEN_CONDOR_60_TREAD_THICKNESS, mylen_condor_60
from plan.framing_standards import SUBFLOOR_FASTENING
from typehaus import (Beam, Connector, ConnectorKind, DeckLayer, FloorSystem, JoistSpec, Layer,
                      LayerFunction, Node, Post, PublishedSpan, Railing, RailingKind, Stair, ft, inch,
                      pt)
from typehaus.geometry import rect
from typehaus.model.surface_mount import SurfacePostMount

# --- the spiral ---------------------------------------------------------------------------
_FINISH = inch(1.5)  # 3/4" oak on 3/4" subfloor, both studies
_LEVEL_2, _ATTIC = ft(10), ft(20)
#: The landing's walking surface: three risers under the attic floor.
LANDING = _ATTIC + _FINISH - inch(19.6)

SPIRAL = Stair(
    uid="RJM6314QY9", tag="ST-S2A", floor_opening="FO-A-STAIR",
    from_storey="second", to_storey="attic",
    base_elevation=_LEVEL_2 + _FINISH, top_elevation=LANDING,
    layout="spiral", turn_direction="right",
    width=MYLEN_CONDOR_60_CLEAR_WIDTH, tread_thickness=MYLEN_CONDOR_60_TREAD_THICKNESS,
    material="steel-black-powder",
    spiral=mylen_condor_60(
        center=SPIRAL_CENTER, tread_count=10, platform_quadrant="nw", platform_sides=("east",),
        cover_material="epdm", cover_thickness=inch(0.125)))

# --- gallery beam, nook, ties ---------------------------------------------------------------
_LVL = "3.5x11.875 LVL"
_GALLERY_X, _NOOK_X, _EAST_X = inch(251), inch(280.25), inch(428)
#: FO-A-STAIR's south and north edges, and the nook's north one.
_SOUTH, _NORTH, _NOOK_Y = inch(5.25), inch(105.75), inch(42)

_NODES = [
    Node(uid="1Q0DN91H30", tag="N-S-GAL-S", position=pt(_GALLERY_X, _SOUTH), open_end=True),
    Node(uid="6B5TAX7Z4R", tag="N-S-GAL-N", position=pt(_GALLERY_X, _NORTH), open_end=True),
    Node(uid="T4T3CKWTRH", tag="N-S-NOOK-S", position=pt(_NOOK_X, _SOUTH), open_end=True),
    Node(uid="F3SFHFY96A", tag="N-S-NOOK-N", position=pt(_NOOK_X, _NOOK_Y), open_end=True),
    Node(uid="GPCVNZTRWH", tag="N-S-VOID-SE", position=pt(_EAST_X, _SOUTH), open_end=True),
    Node(uid="FETFC58F23", tag="N-S-VOID-NE", position=pt(_EAST_X, _NORTH), open_end=True),
]

_BEAMS = [
    # Hung in FO-A-STAIR's two trimmer packs, which bearing_refs names by the opening.
    Beam(uid="YJCGHJ3CH3", tag="BM-S-GALLERY", start_node="N-S-GAL-S", end_node="N-S-GAL-N",
         size=_LVL, bearing_refs=("FO-A-STAIR",), assembly="BEAM_LVL", top_elevation=_ATTIC,
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.8, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
             table="3-1/2\" (2-ply) x 11-7/8\", 9'-6\" span: Total Load 1,569 plf, Live Load L/360 1,446 plf",
             member="3.5x11.875 LVL", span=ft(9, 6), capacity_plf=1569.0, live_capacity_plf=1446.0,
             shear_lb=7900.0, deflection_limit="L/360",
             condition="span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; both ends hang in HHUS410 hangers; dry use; two 1-3/4 in plies nailed 2 rows 10d (0.131 x 3) at 12 in o.c. (p.28: 370 plf either outside member); notes/center_beams.md")),
    Beam(uid="46PA2QDFQJ", tag="BM-S-NOOK-E", start_node="N-S-NOOK-S", end_node="N-S-NOOK-N",
         size=_LVL, bearing_refs=("FO-A-STAIR", "P-S-NOOK"), assembly="BEAM_LVL",
         top_elevation=_ATTIC,
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.8, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
             table="3-1/2\" (2-ply) x 11-7/8\", 6' span: Total Load 2,848 plf, which controls (Live Load L/360 starred)",
             member="3.5x11.875 LVL", span=ft(6), capacity_plf=2848.0, live_capacity_plf=2848.0,
             shear_lb=7900.0, min_bearing_in=1.5, deflection_limit="L/360",
             condition="span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; the south end hangs in an HHUS410; end bearing on the post is p.26's 1-1/2 in at 2,000 lb or less; dry use; two 1-3/4 in plies nailed 2 rows 10d (0.131 x 3) at 12 in o.c. (p.28: 370 plf either outside member); notes/center_beams.md")),
    # Spans nothing: it lies on W-S-E1's plate and stands in for the cut joist ends.
    Beam(uid="0HRSMMPQ36", tag="BM-S-VOID-E", start_node="N-S-VOID-SE", end_node="N-S-VOID-NE",
         size="2-1.75x11.875 LVL", bearing_refs=("W-S-E1",), assembly="BEAM_LVL",
         top_elevation=_ATTIC),
]

# Under the post, which runs down through the sheet: a block between the y=32" and 48" joists. The
# lounge cans keep the bay, so no joist line can stand here.
_BLOCK_NODES = [
    Node(uid="YCTGVKKSXC", tag="N-M-NOOK-BLK-S", position=pt(_NOOK_X, inch(33.15625)),
         open_end=True),
    Node(uid="1WQ2T0ZZK3", tag="N-M-NOOK-BLK-N", position=pt(_NOOK_X, inch(46.84375)),
         open_end=True),
]
_BLOCK = Beam(uid="QJZX21G3RZ", tag="BM-M-NOOK-BLK", start_node="N-M-NOOK-BLK-S",
              end_node="N-M-NOOK-BLK-N", size=_LVL, assembly="BEAM_LVL", top_elevation=_LEVEL_2)

_POST = Post(uid="E6HD1PZ01W", tag="P-S-NOOK", position=pt(_NOOK_X, inch(40.25)), size="4x4",
             height=inch(108.125), supported_by="BM-M-NOOK-BLK", assembly="POST_PAINTED_SPF")

# The three beam ends hung in the well's packs, and the block's two ends on joist webs: pack each web
# out to its flange edges, both sides, before the hanger goes on. BM-S-NOOK-E's other end sits on
# P-S-NOOK. Where RL-A-HOIST's end block meets the hanger's side, relieve the block's back 1/8".
_HANGERS = [
    *(Connector(uid=uid, tag=tag, kind=ConnectorKind.JOIST_HANGER, position=pt(x, y),
                elevation=top - inch(5.9375), size=size, connects=joins)
      for uid, tag, x, y, top, size, joins in (
          ("FTTR0R8Y11", "CN-S-HGR-GAL-S", _GALLERY_X, inch(6.75), _ATTIC, "HHUS410",
           ("BM-S-GALLERY", "FO-A-STAIR")),
          ("1N7S0PK8E1", "CN-S-HGR-GAL-N", _GALLERY_X, inch(104.25), _ATTIC, "HHUS410",
           ("BM-S-GALLERY", "FO-A-STAIR")),
          ("0Z02S1N73P", "CN-S-HGR-NOOK-S", _NOOK_X, inch(6.75), _ATTIC, "HHUS410",
           ("BM-S-NOOK-E", "FO-A-STAIR")))),
    Connector(uid="QJVY3819HD", tag="CN-S-HGR-GALLERY", kind=ConnectorKind.JOIST_HANGER,
              position=pt(_GALLERY_X, inch(48)), size="IUS2.37/11.88",
              connects=("BM-S-GALLERY", "FS-ATTIC")),
]

NOOK_FLOOR = FloorSystem(
    uid="G53QZGC54Q", tag="FS-A-NOOK",
    joists=JoistSpec(member="11.875 TJI 230", spacing=inch(16), direction="x",
                     bearing_refs=("BM-S-GALLERY", "BM-S-NOOK-E")),
    subfloor=DeckLayer(material_ref="plywood-subfloor", thickness=inch(0.75),
                       nailing=SUBFLOOR_FASTENING),
    ceiling_below=(Layer(name="gwb-ceil", material_ref="gwb", thickness=inch(0.625),
                         function=LayerFunction.FINISH),),
    # Lines at y=12", 28" and 40.84", the last flange flush with the nook's edge; ends on the
    # two beams' faces.
    outline=rect(inch(252.75), inch(12), inch(278.5), inch(40.84375)),
    subfloor_outline=rect(inch(252.75), _SOUTH, inch(282), _NOOK_Y),
    published_span=TJI_230_FLOOR_SPAN,
    source="fills the void's southwest corner beside the hoist; notes/study_void.md")

_BLOCK_HANGERS = [
    Connector(uid=uid, tag=tag, kind=ConnectorKind.JOIST_HANGER, position=pt(_NOOK_X, y),
              elevation=_LEVEL_2 - inch(5.9375), size="IUS3.56/11.88",
              connects=("BM-M-NOOK-BLK", "FS-S-EAST", "P-S-NOOK"))
    for uid, tag, y in (("FRE94C0ZCT", "CN-M-HGR-BLK-S", inch(34.15625)),
                        ("06CCFB5MBS", "CN-M-HGR-BLK-N", inch(45.84375)))
]

_NOOK_HANGERS = [
    Connector(uid="YQCJ4Y1FY0", tag="CN-A-HGR-NOOK-W", kind=ConnectorKind.JOIST_HANGER,
              position=pt(_GALLERY_X, inch(25.5)), size="IUS2.37/11.88",
              connects=("BM-S-GALLERY", "FS-A-NOOK")),
    Connector(uid="YHC4FX158P", tag="CN-A-HGR-NOOK-E", kind=ConnectorKind.JOIST_HANGER,
              position=pt(_NOOK_X, inch(25.5)), size="IUS2.37/11.88",
              connects=("BM-S-NOOK-E", "FS-A-NOOK")),
]

# --- guards ---------------------------------------------------------------------------------
#: Where RL-A-STEPS's posts stand, outside the landing's south edge (params/study_landing.py).
STEP_GUARD_Y = inch(67.482)
GUARD_X, _GUARD_Y, _GATE_X = inch(250.25), inch(39.5), inch(279.5)


def _mount(along: float, across: float, dy: float = 0.0) -> SurfacePostMount:
    """A 4" base: its east screws in the LVL, its west ones in a 2x12 block on the LVL's west
    face, clear of the joist hangers. The block's size is along/across the rail."""
    return SurfacePostMount(
        elevation=_ATTIC + _FINISH, substrate="wood",
        backing_size=(inch(along), inch(across), inch(11.25)),
        backing_offset=(inch(-1.75), inch(dy)), finish_thickness=_FINISH)


GUARD = dict(
    type_ref="RAILING-INT-STAIR-GUARD", kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36),
    base_elevation=_ATTIC + _FINISH, post_spacing=inch(60), post_size="3x3", rail_count=2,
    mount="surface", assembly="RAILING_DARK_METAL",
    infill="balusters", baluster_spacing=inch(4))  # R312.1.3

GUARDS = [
    Railing(uid="ZRX43DK6G2", tag="RL-A-STAIR",
            path=(pt(GUARD_X, STEP_GUARD_Y), pt(GUARD_X, _GUARD_Y), pt(_GATE_X, _GUARD_Y)),
            # The corner's north-west screw takes the nook's edge joist; its block stops at the hanger.
            # The north post's block starts past the y=66" joist's hanger.
            surface_post_mounts=(_mount(3.5, 1.5, 2.7), _mount(1.5, 7.25), _mount(1.5, 7.25, -4.73)),
            **GUARD),
    # The lift-out section at the hoist: its two bases unscrew. Never out while anyone but the
    # crew is up here (notes/attic_hook.md).
    Railing(uid="2XSFRWVG9S", tag="RL-A-HOIST", path=(pt(_GATE_X, _GUARD_Y), pt(_GATE_X, inch(9))),
            start_post_ref="RL-A-STAIR", surface_post_mounts=(_mount(7.25, 1.5), _mount(5.1, 1.5, -0.9)),
            **GUARD),
]

MAIN_ELEMENTS = [*_BLOCK_NODES, _BLOCK, *_BLOCK_HANGERS]
SECOND_ELEMENTS = [*_NODES, *_BEAMS, _POST, *_HANGERS]
ATTIC_ELEMENTS = [NOOK_FLOOR, *_NOOK_HANGERS, *GUARDS, SPIRAL]
