"""The study void: spiral stair, gallery beam, hoist nook, ties and guards, in one place.

``FO-A-STAIR`` (storeys/attic.py) opens the study to the roof, x 252 3/4"-425 1/2", wall to wall in
y. What stands in or round it is here, because the pieces only work together:

* ``BM-S-GALLERY`` carries the attic joists cut at x=252 3/4" and is the well's west rim.
* ``FS-A-NOOK`` fills the southwest corner back in (x 252 3/4"-279 1/2", y to the steps at 69"): the
  study's floor, and the hoist's place to land loads. East of 279 1/2" it would cover the spiral's
  top tread. The framing solver opens rectangles only: an L is a rectangle plus a smaller deck.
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
                      LayerFunction, Node, PlyFastening, Post, PublishedSpan, Railing, RailingKind, Stair,
                      ft, inch,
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
_GALLERY_X, _NOOK_X, _EAST_X = inch(251), inch(277.75), inch(428)
#: FO-A-STAIR's south and north pack faces, 5/8" behind its board, and the nook's north edge,
#: the steps' south side.
_SOUTH, _NORTH, _NOOK_Y = inch(5.875), inch(106.375), inch(69)
#: The line of the nook's north header and of the post under its corner; the nook's east edge.
_HDR_Y, _NOOK_E = inch(67.25), inch(279.5)

_NODES = [
    Node(uid="1Q0DN91H30", tag="N-S-GAL-S", position=pt(_GALLERY_X, _SOUTH), open_end=True),
    Node(uid="6B5TAX7Z4R", tag="N-S-GAL-N", position=pt(_GALLERY_X, _NORTH), open_end=True),
    Node(uid="T4T3CKWTRH", tag="N-S-NOOK-S", position=pt(_NOOK_X, _SOUTH), open_end=True),
    Node(uid="F3SFHFY96A", tag="N-S-NOOK-N", position=pt(_NOOK_X, _NOOK_Y), open_end=True),
    Node(uid="GPCVNZTRWH", tag="N-S-VOID-SE", position=pt(_EAST_X, _SOUTH), open_end=True),
    Node(uid="FETFC58F23", tag="N-S-VOID-NE", position=pt(_EAST_X, _NORTH), open_end=True),
    Node(uid="4H13HS2EQY", tag="N-S-NOOKHDR-W", position=pt(inch(252.75), _HDR_Y), open_end=True),
    Node(uid="KFY0EYGNPM", tag="N-S-NOOKHDR-E", position=pt(inch(276), _HDR_Y), open_end=True),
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
             condition="span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; both ends hang in HHUS410 hangers; dry use; two 1-3/4 in plies nailed 2 rows 10d (0.131 x 3) at 12 in o.c. (p.28: 370 plf either outside member); notes/center_beams.md",
             ply_fastening=PlyFastening(fastener="10d", rows=2, spacing=inch(12), part="10d 0.131x3"))),
    Beam(uid="46PA2QDFQJ", tag="BM-S-NOOK-E", start_node="N-S-NOOK-S", end_node="N-S-NOOK-N",
         size=_LVL, bearing_refs=("FO-A-STAIR", "P-S-NOOK"), assembly="BEAM_LVL",
         top_elevation=_ATTIC,
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.8, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
             table="3-1/2\" (2-ply) x 11-7/8\", 6' span: Total Load 2,848 plf, which controls (Live Load L/360 starred)",
             member="3.5x11.875 LVL", span=ft(6), capacity_plf=2848.0, live_capacity_plf=2848.0,
             shear_lb=7900.0, min_bearing_in=1.5, deflection_limit="L/360",
             condition="span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; the south end hangs in an HHUS410; end bearing on the post is p.26's 1-1/2 in at 2,000 lb or less; dry use; two 1-3/4 in plies nailed 2 rows 10d (0.131 x 3) at 12 in o.c. (p.28: 370 plf either outside member); notes/center_beams.md",
             ply_fastening=PlyFastening(fastener="10d", rows=2, spacing=inch(12), part="10d 0.131x3"))),
    # The nook's north edge, hung between the gallery beam and BM-S-NOOK-E.
    Beam(uid="TTDAY225H1", tag="BM-S-NOOK-N", start_node="N-S-NOOKHDR-W", end_node="N-S-NOOKHDR-E",
         size=_LVL, bearing_refs=("BM-S-GALLERY", "BM-S-NOOK-E"), assembly="BEAM_LVL",
         top_elevation=_ATTIC,
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.8, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
             table="3-1/2\" (2-ply) x 11-7/8\", 6' span: Total Load 2,848 plf, which controls (Live Load L/360 starred)",
             member="3.5x11.875 LVL", span=ft(6), capacity_plf=2848.0, live_capacity_plf=2848.0,
             shear_lb=7900.0, deflection_limit="L/360",
             condition="as BM-S-NOOK-E; both ends hang in HUCQ410-SDS (C-C-2026 p.160: 3,240 lb); notes/study_void.md",
             ply_fastening=PlyFastening(fastener="10d", rows=2, spacing=inch(12), part="10d 0.131x3"))),
    # Spans nothing: it lies on W-S-E1's plate and stands in for the cut joist ends.
    Beam(uid="0HRSMMPQ36", tag="BM-S-VOID-E", start_node="N-S-VOID-SE", end_node="N-S-VOID-NE",
         size="2-1.75x11.875 LVL", bearing_refs=("W-S-E1",), assembly="BEAM_LVL",
         top_elevation=_ATTIC),
]

# The post runs down through the sheet onto BM-M-SPIRAL, the whole of its end on it.
_POST = Post(uid="E6HD1PZ01W", tag="P-S-NOOK", position=pt(_NOOK_X, _HDR_Y), size="4x4",
             height=inch(108.125), supported_by="BM-M-SPIRAL", assembly="POST_PAINTED_SPF")

def foot_angles(post: str, name: str, x, y, uids: tuple[str, str],
                half=inch(1.75)) -> list[Connector]:
    """Two LS30Z angles, heel on the beam, on the post's west and east faces.
    Each position is the 3 3/8" heel's end (``connector_geometry/tie_frames``)."""
    return [Connector(uid=uid, tag=f"CN-S-FOOT-{name}-{side}", kind=ConnectorKind.TENSION_TIE,
                      position=pt(x + half * side_x, y - inch(dy)), elevation=ft(10), size="LS30Z", axis="y",
                      connects=(post, "BM-M-SPIRAL"), source="notes/spiral_column_load.md section 3")
            for uid, side, side_x, dy in zip(uids, "WE", (-1, 1), (-1.6875, 1.6875), strict=True)]


# The three beam ends hung in the well's packs, and the header's two on the beams. Where a guard's
# block meets a hanger's side, relieve the block's back 1/8".
_HANGERS = [
    *(Connector(uid=uid, tag=tag, kind=ConnectorKind.JOIST_HANGER, position=pt(x, y),
                elevation=top - inch(5.9375), size=size, connects=joins)
      for uid, tag, x, y, top, size, joins in (
          ("FTTR0R8Y11", "CN-S-HGR-GAL-S", _GALLERY_X, inch(7.375), _ATTIC, "HHUS410",
           ("BM-S-GALLERY", "FO-A-STAIR")),
          ("1N7S0PK8E1", "CN-S-HGR-GAL-N", _GALLERY_X, inch(104.875), _ATTIC, "HHUS410",
           ("BM-S-GALLERY", "FO-A-STAIR")),
          ("0Z02S1N73P", "CN-S-HGR-NOOK-S", _NOOK_X, inch(7.375), _ATTIC, "HHUS410",
           ("BM-S-NOOK-E", "FO-A-STAIR")))),
    *(Connector(uid=uid, tag=tag, kind=ConnectorKind.JOIST_HANGER, position=pt(x, _HDR_Y),
                elevation=_ATTIC - inch(5.9375), size="HUCQ410-SDS",
                connects=("BM-S-NOOK-N", on))
      # Flanges turned in: a step stringer's LSCZ stands beside one, BM-S-NOOK-E ends at the other.
      for uid, tag, x, on in (
          ("D87KJ8JZB3", "CN-S-HGR-NOOKN-W", inch(253.75), "BM-S-GALLERY"),
          ("JVCZMFGK20", "CN-S-HGR-NOOKN-E", inch(275), "BM-S-NOOK-E"))),
    # The post's foot: an angle on its west and east faces, clear of P-S-LAND's.
    *foot_angles("P-S-NOOK", "NOOK", _NOOK_X, _HDR_Y, ("AKXXHSYPRM", "TJ8QTDPB2W")),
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
    # Lines at y=12", 28", 44" and 60"; ends on the two beams' faces. BM-S-NOOK-N is the north edge.
    outline=rect(inch(252.75), inch(12), inch(276), inch(60)),
    subfloor_outline=rect(inch(252.75), inch(6.5), _NOOK_E, _NOOK_Y),
    published_span=TJI_230_FLOOR_SPAN,
    source="fills the void's southwest corner beside the hoist; notes/study_void.md")

_NOOK_HANGERS = [
    Connector(uid="YQCJ4Y1FY0", tag="CN-A-HGR-NOOK-W", kind=ConnectorKind.JOIST_HANGER,
              position=pt(_GALLERY_X, inch(36)), size="IUS2.37/11.88",
              connects=("BM-S-GALLERY", "FS-A-NOOK")),
    Connector(uid="YHC4FX158P", tag="CN-A-HGR-NOOK-E", kind=ConnectorKind.JOIST_HANGER,
              position=pt(_NOOK_X, inch(36)), size="IUS2.37/11.88",
              connects=("BM-S-NOOK-E", "FS-A-NOOK")),
]

# --- guards ---------------------------------------------------------------------------------
#: Guard centrelines: a 5" base stands 2 1/2" each way, flush with the sheet's edges.
GUARD_W, _GUARD_N, _GATE_X, _GUARD_Y = inch(252.75), inch(66.5), inch(277), inch(39.5)


def _mount(along: float, across: float, dy: float = 0.0, dx: float = -1.75) -> SurfacePostMount:
    """A base's screws take the LVL where one is under them and a 2x12 block on that LVL's face
    where none is, clear of the joist hangers. The block's size is along/across the rail."""
    return SurfacePostMount(
        elevation=_ATTIC + _FINISH, substrate="wood",
        backing_size=(inch(along), inch(across), inch(11.25)),
        backing_offset=(inch(dx), inch(dy)), finish_thickness=_FINISH)


GUARD = dict(
    type_ref="RAILING-INT-STAIR-GUARD", kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36),
    base_elevation=_ATTIC + _FINISH, post_spacing=inch(60), post_size="3x3", rail_count=2,
    mount="surface", assembly="RAILING_DARK_METAL",
    infill="balusters", baluster_spacing=inch(4))  # R312.1.3

GUARDS = [
    Railing(uid="ZRX43DK6G2", tag="RL-A-STAIR",
            path=(pt(GUARD_W, _GUARD_N), pt(_GATE_X, _GUARD_N), pt(_GATE_X, _GUARD_Y)),
            # On the header's south face, in the corner of the two beams, and south of the y=44"
            # joist's hanger.
            surface_post_mounts=(_mount(3.5, 1.5, -1.75, 2), _mount(3.5, 1.5, -2.75),
                                 _mount(6, 1.5, -0.9)),
            **GUARD),
    # The lift-out section at the hoist: its two bases unscrew. Never out while anyone but the
    # crew is up here (notes/attic_hook.md).
    Railing(uid="2XSFRWVG9S", tag="RL-A-HOIST", path=(pt(_GATE_X, _GUARD_Y), pt(_GATE_X, inch(9))),
            start_post_ref="RL-A-STAIR", surface_post_mounts=(_mount(7.25, 1.5), _mount(5.1, 1.5, -0.9)),
            **GUARD),
]

SECOND_ELEMENTS = [*_NODES, *_BEAMS, _POST, *_HANGERS]
ATTIC_ELEMENTS = [NOOK_FLOOR, *_NOOK_HANGERS, *GUARDS, SPIRAL]
