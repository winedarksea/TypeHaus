"""The study void: spiral stair, gallery beam, hoist nook, ties and guards, in one place.

``FO-A-STAIR`` (storeys/attic.py) opens the study to the roof, x 246"-425 3/8", wall to wall in
y. What stands in or round it is here, because the pieces only work together:

* ``BM-S-GALLERY`` carries the attic joists cut at x=246" and is the well's west rim.
* ``FS-A-NOOK`` fills the southwest corner back in (x 246"-282", y to 42"), so the hoist has a
  floor to land loads on. The framing solver opens rectangles only: an L is a rectangle plus a
  smaller deck.
* The well's own south trimmer pack lies on W-S-S2's plates, carries both beams past the balcony
  door to W-S-C1 and W-S-E1, and is what spans the south wall sideways between them.
* ``BM-S-VOID-E`` closes the joist band under the rafter plate, where joist ends used to be.

Hand notes: ``notes/study_void.md`` (floor, tie), ``notes/spiral_column_load.md`` (column),
``notes/attic_hook.md`` (hoist). A module and not an editable file, as ``params/second_deck.py``:
the lines share constants. ``haus fmt`` never visits ``params/``; uids came from ``new_uid()``.
"""

from params.second_deck import SPIRAL_CENTER, TJI_230_FLOOR_SPAN
from library import MYLEN_CONDOR_60_CLEAR_WIDTH, MYLEN_CONDOR_60_TREAD_THICKNESS, mylen_condor_60
from plan.framing_standards import SUBFLOOR_FASTENING
from typehaus import (Beam, Connector, ConnectorKind, DeckLayer, FloorSystem, JoistSpec, Layer,
                      LayerFunction, Node, Post, Railing, RailingKind, Stair, ft, inch, pt)
from typehaus.geometry import rect
from typehaus.model.surface_mount import SurfacePostMount

# --- the spiral ---------------------------------------------------------------------------
_FINISH = inch(1.5)  # 3/4" oak on 3/4" subfloor, both studies
_LEVEL_2, _ATTIC = ft(10), ft(20)

SPIRAL = Stair(
    uid="RJM6314QY9", tag="ST-S2A", floor_opening="FO-A-STAIR",
    from_storey="second", to_storey="attic",
    base_elevation=_LEVEL_2 + _FINISH, top_elevation=_ATTIC + _FINISH,
    layout="spiral", turn_direction="right",
    width=MYLEN_CONDOR_60_CLEAR_WIDTH, tread_thickness=MYLEN_CONDOR_60_TREAD_THICKNESS,
    material="steel-black-powder",
    spiral=mylen_condor_60(
        center=SPIRAL_CENTER, tread_count=12, platform_quadrant="nw", platform_sides=("east",),
        # The gallery guard stops at the platform's south edge; two bars close to it.
        guard_ties=(pt(inch(243.5), inch(72.25)),),
        cover_material="epdm", cover_thickness=inch(0.125)))

# --- gallery beam, nook, ties ---------------------------------------------------------------
_LVL = "3.5x11.875 LVL"
_GALLERY_X, _NOOK_X, _EAST_X = inch(244.25), inch(280.25), inch(428)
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
    # Hung in FO-A-STAIR's two trimmer packs.
    Beam(uid="YJCGHJ3CH3", tag="BM-S-GALLERY", start_node="N-S-GAL-S", end_node="N-S-GAL-N",
         size=_LVL, assembly="BEAM_LVL", top_elevation=_ATTIC),
    Beam(uid="46PA2QDFQJ", tag="BM-S-NOOK-E", start_node="N-S-NOOK-S", end_node="N-S-NOOK-N",
         size=_LVL, bearing_refs=("P-S-NOOK",), assembly="BEAM_LVL", top_elevation=_ATTIC),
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
             height=inch(108.125), supported_by="BM-M-NOOK-BLK", assembly="POST_CONCEALED_SPF")

_HANGERS = [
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
    # Lines at y=12", 28" and 40.84", the last flange flush with the nook's edge.
    outline=rect(_GALLERY_X, inch(12), _NOOK_X, inch(40.84375)),
    subfloor_outline=rect(inch(246), _SOUTH, inch(282), _NOOK_Y),
    published_span=TJI_230_FLOOR_SPAN,
    source="fills the void's southwest corner beside the hoist; notes/study_void.md")

_NOOK_HANGERS = [
    Connector(uid="YQCJ4Y1FY0", tag="CN-A-HGR-NOOK-W", kind=ConnectorKind.JOIST_HANGER,
              position=pt(_GALLERY_X, inch(25.5)), size="IUS2.37/11.88",
              connects=("BM-S-GALLERY", "FS-A-NOOK")),
    Connector(uid="YHC4FX158P", tag="CN-A-HGR-NOOK-E", kind=ConnectorKind.JOIST_HANGER,
              position=pt(_NOOK_X, inch(25.5)), size="IUS2.37/11.88",
              connects=("BM-S-NOOK-E", "FS-A-NOOK")),
]

# --- guards ---------------------------------------------------------------------------------
_GUARD_X, _GUARD_Y, _GATE_X = inch(243.5), inch(39.5), inch(279.5)


def _mount(dx: float = 0.0, dy: float = 0.0) -> SurfacePostMount:
    """A 36" surface base: one screw pair in the LVL, the other in a 2x12 block beside it."""
    return SurfacePostMount(
        elevation=_ATTIC + _FINISH, substrate="wood",
        backing_size=(inch(7.25), inch(1.5), inch(11.25)),
        backing_offset=(inch(dx), inch(dy)), finish_thickness=_FINISH)


_GUARD = dict(
    type_ref="RAILING-INT-STAIR-GUARD", kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36),
    base_elevation=_ATTIC + _FINISH, post_spacing=inch(60), post_size="3x3", rail_count=2,
    mount="surface", assembly="RAILING_DARK_METAL",
    infill="balusters", baluster_spacing=inch(4))  # R312.1.3

GUARDS = [
    Railing(uid="ZRX43DK6G2", tag="RL-A-STAIR",
            path=(pt(_GUARD_X, inch(72.25)), pt(_GUARD_X, _GUARD_Y), pt(_GATE_X, _GUARD_Y)),
            surface_post_mounts=(_mount(dx=-1.75), _mount(dx=-1.75), _mount(dx=-1.75)), **_GUARD),
    # The lift-out section at the hoist: its two bases unscrew. Never out while anyone but the
    # crew is up here (notes/attic_hook.md).
    Railing(uid="2XSFRWVG9S", tag="RL-A-HOIST", path=(pt(_GATE_X, _GUARD_Y), pt(_GATE_X, inch(9))),
            start_post_ref="RL-A-STAIR", surface_post_mounts=(_mount(dx=-1.75), _mount(dx=-1.75)),
            **_GUARD),
]

MAIN_ELEMENTS = [*_BLOCK_NODES, _BLOCK]
SECOND_ELEMENTS = [*_NODES, *_BEAMS, _POST, *_HANGERS]
ATTIC_ELEMENTS = [NOOK_FLOOR, *_NOOK_HANGERS, *GUARDS, SPIRAL]
