"""Plan lettering at the NCS 3/32" floor, masonry openings to their edges, planter captions.

TODO: "Plan lettering other than dimensions", "Openings in the basement's concrete walls",
"The OPEN TO BELOW terrace labels on A-102".
"""

from __future__ import annotations

from types import SimpleNamespace

from typehaus.emit.draw import build_floorplan
from typehaus.emit.draw._shared import _facade_stations, is_masonry_host, masonry_word
from typehaus.emit.draw.callouts import callout_nodes
from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.keyed_notes import bubble_nodes
from typehaus.emit.draw.plan_labels import ROOM_LAYER
from typehaus.emit.draw.plan_marks import MARK_LAYER
from typehaus.emit.draw.scene import Text
from typehaus.emit.draw.typography import (
    DIM_STRING_PT,
    ROOM_NAME_PT,
    TAG_PT,
    feet_inches_8th,
    level_feet_inches,
)
from typehaus.model.materials import Material
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedLayer, ResolvedOpening, ResolvedWall
from typehaus.takeoff.cost_facts import fact_trade
from typehaus.takeoff.solid_sections import STATED_TRADE
from typehaus.vocabulary.trade_rules import stated_trades

#: A house's own block, named for its face, not its body.
_SPLIT_FACE = Material(tag="split-face-veneer-unit", name="Split face", mineral_body="masonry")
_LIBRARY = SimpleNamespace(materials=[_SPLIT_FACE],
                           material=lambda ref: {_SPLIT_FACE.tag: _SPLIT_FACE}.get(ref))
_PLAN = SimpleNamespace(library=_LIBRARY)


def _texts(scene, layer=None):
    return [n for n in scene.nodes if isinstance(n, Text) and (layer is None or n.layer == layer)]


def test_tags_bubbles_and_room_blocks_are_at_least_3_32(catlin_floorplan):
    assert TAG_PT >= DIM_STRING_PT and ROOM_NAME_PT > TAG_PT
    scene = catlin_floorplan("main")
    rooms = _texts(scene, ROOM_LAYER)
    marks = _texts(scene, MARK_LAYER)
    assert rooms and marks
    assert min(t.height_pt for t in rooms + marks) >= DIM_STRING_PT
    assert max(t.height_pt for t in rooms) == ROOM_NAME_PT
    bubbles = [n for n in callout_nodes((0.0, 0.0), "1", "A-501")
               + bubble_nodes("K1", (0.0, 0.0)) if isinstance(n, Text)]
    assert all(t.height_pt >= DIM_STRING_PT for t in bubbles)


def test_flatwork_and_its_pockets_draw_on_the_site_plan_not_the_floor_plan(catlin_model):
    """Walks and the drive are site work. On A-101 the drive set the sheet extent and
    dropped it to 3/16"; on C-101 every slab and all 18 pockets are drawn."""
    from typehaus.emit.draw.siteplan import build_site_plan

    flatwork = {"SL-WK-A", "SL-WK-B", "SL-WK-C", "SL-WK-D", "SL-DW-DRIVE"}
    plan = build_floorplan(model_at_level(catlin_model, "main"), "main", dimension_scale=0.25)
    plan_tags = {getattr(n, "tag", None) for n in plan.nodes}
    assert not plan_tags & flatwork
    assert not {t for t in plan_tags if t and t.startswith("FO-WK-")}
    assert "PLANTER" not in [t.content for t in _texts(plan, "A-ANNO-TEXT")]
    site_tags = [getattr(n, "tag", None) for n in build_site_plan(catlin_model).nodes]
    assert flatwork <= set(site_tags)
    assert sum(1 for t in site_tags if t and t.startswith("FO-WK-")) == 18


def _wall(material: str) -> ResolvedWall:
    layer = ResolvedLayer(name="core", material_ref=material, function="structure",
                          thickness_m=0.2, polygon=())
    return ResolvedWall(uid="W", tag="W-1", storey="b", assembly="A",
                        axis=((0.0, 0.0), (6.0, 0.0)), layers=(layer,), z0_m=0.0, z1_m=2.4)


class _Model:
    plan = _PLAN

    def __init__(self, wall):
        self.openings = [ResolvedOpening(
            uid="O", tag="O-1", host_wall=wall.tag, type_ref=None, width_m=36 * M_PER_IN,
            height_m=1.0, sill_m=1.0, center_along_m=3.0, kind="window", is_door=False)]
        self._wall = wall

    def wall(self, tag):
        return self._wall


def test_a_concrete_wall_opening_is_dimensioned_to_its_edges():
    half = 18 * M_PER_IN
    concrete, framed = _wall("concrete"), _wall("spf")
    assert is_masonry_host(_PLAN, concrete) and not is_masonry_host(_PLAN, framed)
    refs = ("cast-concrete", "cmu", "brick-face", "rubblestone", "spf")
    assert [masonry_word(_PLAN, ref) for ref in refs] == [
        "concrete", "block", "brick", "stone", ""]
    stations = _facade_stations([concrete], _Model(concrete), 0, 1, 0.0, 0.0, 6.0)
    assert [round(s, 6) for s in stations] == [0.0, round(3.0 - half, 6),
                                               round(3.0 + half, 6), 6.0]
    assert _facade_stations([framed], _Model(framed), 0, 1, 0.0, 0.0, 6.0) == [0.0, 3.0, 6.0]


def test_a_house_named_block_is_masonry_on_the_drawing_and_on_the_bill():
    assert masonry_word(_PLAN, _SPLIT_FACE.tag) == "block"
    assert is_masonry_host(_PLAN, _wall(_SPLIT_FACE.tag))
    row = {"material": _SPLIT_FACE.tag, STATED_TRADE: stated_trades(_LIBRARY)}
    assert fact_trade("wall_structure", row) == "masonry"


def test_a_tight_room_takes_its_short_label_before_a_smaller_size():
    """MUD CLOSET at 1/4": a 63" x 29" closet, its door bubble over the middle (D1-109)."""
    from typehaus.emit.draw.plan_labels import _block_box, _overlaps, _place_block

    i = M_PER_IN
    ring = [(6.5 * i, 323.8 * i), (69.8 * i, 323.8 * i), (69.8 * i, 353.2 * i),
            (6.5 * i, 353.2 * i)]
    bubble = [(25.3 * i, 328.0 * i, 56.7 * i, 359.4 * i)]
    at, block = (38.1 * i, 338.5 * i), [("MUD CLOSET", ROOM_NAME_PT)]
    _, plain = _place_block(at, block, ring, bubble, scale=0.25, spill=True)
    anchor, short = _place_block(at, block, ring, bubble, scale=0.25, spill=True,
                                 short="MUD CL.")
    assert plain[0][0] == "MUD CLOSET"
    assert short == [("MUD", ROOM_NAME_PT), ("CL.", ROOM_NAME_PT)]
    assert not _overlaps(_block_box(anchor, short, 0.25), bubble)
    # A room the full name fits never abbreviates.
    assert _place_block(at, block, ring, [], scale=0.25, spill=True,
                        short="MUD CL.")[1] == block



def test_a_shrunk_name_reserves_its_own_pitch():
    """ESS at 3/16": a 42" x 50" closet whose door bubble leaves a 14" strip, too low for a
    12 pt line's pitch and enough for 9.5 pt's (and the STUDY CLOSET slot is snapped to)."""
    from typehaus.emit.draw.plan_labels import _block_box, _overlaps, _place_block

    i = M_PER_IN
    ring = [(74.4 * i, 374.4 * i), (116.5 * i, 374.4 * i), (116.5 * i, 424.0 * i),
            (74.4 * i, 424.0 * i)]
    bubble = [(68.1 * i, 388.3 * i, 120.0 * i, 419.7 * i)]
    anchor, lines = _place_block((95.9 * i, 399.7 * i), [("ESS", ROOM_NAME_PT)], ring, bubble,
                                 scale=0.1875, spill=True)
    assert lines == [("ESS", TAG_PT)]
    assert not _overlaps(_block_box(anchor, lines, 0.1875), bubble)

def test_a_void_caption_leaves_its_room_a_slot_for_the_name(catlin_model_ro, monkeypatch):
    """A-102 at 1/4": FO-M-ERV-OA fills two thirds of MECH (63" x 23") and D16a stands in the
    rest. Centred, ``CHASE`` left the name nowhere; it now drops so ``MECH`` stacks above."""
    from typehaus.emit.draw import plan_labels, plan_voids
    from typehaus.emit.draw.floorplan import _emit_openings
    from typehaus.emit.draw.floorplan_sheet import framed_floorplan
    from typehaus.emit.draw.paper import ARCH_D
    from typehaus.emit.draw.plan_labels import _block_box, _overlaps
    from typehaus.emit.draw.scene import SceneBuilder

    for module in (plan_labels, plan_voids):  # a one-word name, whatever the house calls it
        monkeypatch.setattr(module, "room_name", lambda _m, tag: plan_labels.room_display_name(tag))
    scene = framed_floorplan(catlin_model_ro, "main", ARCH_D)
    scale = scene.frame.scale
    level = model_at_level(catlin_model_ro, "main")
    walls = {w.tag for w in level.walls if w.storey == "main"}
    marks = _emit_openings(SceneBuilder(name="m", units="in"), level, walls, "main")

    def box(content, layer):
        node = next(n for n in _texts(scene, layer) if n.content == content
                    and n.anchor[0] < 70 and 400 < n.anchor[1] < 430)
        return _block_box(tuple(v * M_PER_IN for v in node.anchor),
                          [(content, node.height_pt)], scale)

    name, chase = box("MECH", ROOM_LAYER), box("CHASE", "A-ANNO-TEXT")
    assert not _overlaps(name, [chase, *marks])
    assert not _overlaps(chase, marks)


def test_a_length_drops_its_zero_feet_and_a_level_keeps_them():
    said = {3.25: '3 1/4"', -7.625: '-7 5/8"', 0.5: '1/2"', 0.0: "0'-0\"", 48.0: "4'-0\"",
            106.5: "8'-10 1/2\"", 12.0: "1'-0\"", -0.01: "0'-0\"", 6.0: '6"'}
    assert {value: feet_inches_8th(value) for value in said} == said
    assert level_feet_inches(-7.625) == "-0'-7 5/8\"" and level_feet_inches(0.0) == "0'-0\""
