"""Corner packs and small-opening framing (plans/TODO.md §Framing follow-ups).

- unit: an L corner produces a three-stud pack — two studs in the owner wall plus the
  butting wall's end stud — none of which overlap in plan.
- unit: a 14" opening at 16" o.c. gets no header *and* keeps the two studs flanking it.
- unit: the stud-interruption analysis every consumer shares.
- integration: catlin's real corners and its four 14" bathroom windows.
"""

from __future__ import annotations

import math
import uuid
from dataclasses import replace
from types import SimpleNamespace

import pytest
from _box_plan import box_plan

from typehaus.checks.structural.checks import corner_style_matches_preference
from typehaus.findings import Result
from typehaus.model import (
    Assembly, Building, Library, Material, Node, PlanModel, Project, Site, Storey, Wall,
    degF, ft, pt,
)
from typehaus.model.assembly import FramingSpec, Layer
from typehaus.model.enums import LayerFunction
from typehaus.quantities import inch
from typehaus.resolve import resolve
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.openings import WallOpening, frame_opening
from typehaus.resolve.framing.solver import _framing_axis, frame_wall
from typehaus.resolve.framing.stud_module import opening_stud_module
from typehaus.resolve.geometry import sub, unit
from typehaus.resolve.model import ResolvedLayer, ResolvedWall

_STUD_THICKNESS = inch(1.5).meters
_STUD_DEPTH = inch(3.5).meters
_MODULE = inch(16).meters
_VERTICAL_CATEGORIES = ("stud", "corner", "king", "jack")


def _mitred_wall(length_m: float, neighbour_band_m: float, at_start: bool) -> ResolvedWall:
    """A wall whose structure polygon is mitred at one end, as the junction solver leaves it.

    The mitre spans the shared corner square: projected onto the axis it runs from the far
    face of the neighbour's band to its near face, which is what the corner rule reads.
    """
    half = _STUD_DEPTH / 2.0
    if at_start:
        polygon = ((0.0, -half), (neighbour_band_m, half),
                   (length_m, half), (length_m, -half))
    else:
        polygon = ((0.0, -half), (0.0, half),
                   (length_m - neighbour_band_m, half), (length_m, -half))
    layer = ResolvedLayer(name="stud", material_ref="spf", function="structure",
                          thickness_m=_STUD_DEPTH, polygon=polygon)
    return ResolvedWall(uid="W1", tag="W-TEST", storey="MAIN", assembly="TEST_ASM",
                        axis=((0.0, 0.0), (length_m, 0.0)), layers=(layer,),
                        z0_m=0.0, z1_m=2.5)


def _plan_double(corner_style: str = "3-stud"):
    layer = Layer(name="stud", material_ref="spf", thickness=inch(3.5),
                  function=LayerFunction.STRUCTURE,
                  framing=FramingSpec(member="2x4", corner_style=corner_style))
    return SimpleNamespace(
        library=SimpleNamespace(resolve_assembly=lambda tag: SimpleNamespace(layers=(layer,)))
    )


def _stations(members, direction=(1.0, 0.0)) -> dict:
    return {m.child_key: m.p0[0] * direction[0] + m.p0[1] * direction[1]
            for m in members if m.p0 == m.p1}


# ------------------------------------------------------------------ corner unit tests
def test_owner_wall_end_stud_stops_at_the_far_face_of_the_corner_square():
    band = inch(5.5).meters
    rw = _mitred_wall(4.0, band, at_start=True)
    members = frame_wall(_plan_double(), rw, openings=[], corner_start=True)
    stations = _stations(members)
    # Flush with the far face of the neighbour's band: half a stud inboard of it.
    assert stations["stud-000"] == pytest.approx(_STUD_THICKNESS / 2.0, abs=1e-9)
    # The supplemental corner stud packs face-to-face inboard of it — three studs total at
    # the corner once the neighbour's own end stud butts the other side.
    assert stations["corner-start"] == pytest.approx(_STUD_THICKNESS * 1.5, abs=1e-9)


def test_butting_wall_end_stud_stops_at_the_near_face_of_the_corner_square():
    band = inch(5.5).meters
    rw = _mitred_wall(4.0, band, at_start=True)
    members = frame_wall(_plan_double(), rw, openings=[], butting_start=True)
    stations = _stations(members)
    assert stations["stud-000"] == pytest.approx(band + _STUD_THICKNESS / 2.0, abs=1e-9)
    assert not [m for m in members if m.category == "corner"]


def test_corner_plates_lap_opposite_ways_so_they_never_double_in_the_corner():
    band = inch(5.5).meters
    rw = _mitred_wall(4.0, band, at_start=True)
    members = frame_wall(_plan_double(), rw, openings=[], corner_start=True)
    plates = {m.child_key: m for m in members if m.category == "plate"}
    # Bottom + lower top plate run through the corner square the wall owns; the cap plate
    # laps back so the neighbour's cap can run over it.
    assert plates["plate-bottom"].p0[0] == pytest.approx(0.0, abs=1e-9)
    assert plates["plate-top-0"].p0[0] == pytest.approx(0.0, abs=1e-9)
    assert plates["plate-top-1"].p0[0] == pytest.approx(band, abs=1e-9)


def test_a_rakes_toe_too_low_for_a_stud_gets_no_corner_stud():
    rw = replace(_mitred_wall(4.0, inch(5.5).meters, at_start=True),
                 top_z0_m=inch(3).meters, top_z1_m=2.5)
    members = frame_wall(_plan_double(), rw, openings=[], corner_start=True)
    assert not [m for m in members if m.category == "corner"]
    assert all(m.length_m > 0 for m in members)


@pytest.mark.parametrize(("toe_in", "style", "built"), [
    # The rake rises 0.61 in/in: at the stud, 2 1/4" in, its plates' underside is 1.36" + the
    # toe - 3", against a sole 1 1/2" high, and a piece under 3" cannot be nailed. The second of
    # a 4-stud pair stands 1 1/2" further in.
    (6.0, "3-stud", 0), (6.3, "3-stud", 1), (5.4, "4-stud", 1), (5.0, "4-stud", 0)])
def test_the_corner_check_expects_the_studs_a_rakes_toe_has_room_for(toe_in, style, built):
    """The check once read the plates' TOP against the sole, and called a bare toe a FAIL."""
    plan = _plan_double(style)
    plan.by_tag = lambda tag: SimpleNamespace(tag=tag)
    bare = replace(_mitred_wall(4.0, inch(5.5).meters, at_start=True),
                   top_z0_m=inch(toe_in).meters, top_z1_m=2.5)
    members = frame_wall(plan, bare, openings=[], corner_start=True)
    corner = [m for m in members if m.category == "corner"]
    assert len(corner) == built
    assert all(m.length_m >= inch(3).meters - 1e-9 for m in corner)

    def said(members):
        rw = replace(bare, members=tuple(members))
        ends = [SimpleNamespace(wall_tag=t, endpoint="start") for t in ("W-TEST", "W-X")]
        model = SimpleNamespace(
            walls=[rw], wall=lambda tag: rw if tag == rw.tag else None,
            junctions=[SimpleNamespace(kind="l", framing_owner="W-TEST", incidents=ends)])
        return corner_style_matches_preference(SimpleNamespace(
            plan=plan, model=model,
            preferences=SimpleNamespace(framing=SimpleNamespace(corner=style))))

    assert Result.FAIL not in [f.result for f in said(members)]
    if built:  # one that has room and was not built is still a FAIL
        [short] = said(m for m in members if m is not corner[0])
        assert short.result is Result.FAIL and f"{built} expected" in short.message


# -------------------------------------------------------- sole-plate break unit tests
def _door_wall(sill_m: float):
    """A 4 m wall with a 3 ft door centred at 2 m, whose sill sits at ``sill_m``."""
    rw = _mitred_wall(4.0, 0.0, at_start=True)
    opening = SimpleNamespace(center_m=2.0, width_m=ft(3).meters, height_m=ft(6, 8).meters,
                              sill_m=sill_m, is_door=True, operation=None, tag=None,
                              header_spec=None, pocket_run_m=0.0, pocket_sign=0)
    return opening, frame_wall(_plan_double(), rw, openings=[opening])


def test_an_opening_below_the_framing_base_cuts_the_sole_plate_at_its_jambs():
    """A garage door onto a slab has no floor under it, so it has no bottom plate either."""
    opening, members = _door_wall(sill_m=-0.5)
    plates = sorted((m for m in members if m.child_key.startswith("plate-bottom")),
                    key=lambda m: m.p0[0])
    assert [m.child_key for m in plates] == ["plate-bottom-0", "plate-bottom-1"]
    half = opening.width_m / 2.0
    # The cut lands exactly on the rough-opening edges, so each jamb pack still has a plate
    # end to bear on.
    assert plates[0].p1[0] == pytest.approx(opening.center_m - half, abs=1e-9)
    assert plates[1].p0[0] == pytest.approx(opening.center_m + half, abs=1e-9)
    assert plates[1].p0[0] - plates[0].p1[0] == pytest.approx(opening.width_m, abs=1e-9)


def test_a_door_on_the_framing_base_leaves_the_sole_plate_whole():
    """The regression that stops a looser reading of the rule.

    An ordinary door's threshold sits ON the bottom plate — ``sill_m == 0`` — and the plate
    runs through underneath it. Reading the predicate as "at or below the plate top" would
    re-frame every door in the house and churn every member id with it, so the key is
    asserted exactly: one member, still called ``plate-bottom``.
    """
    _opening, members = _door_wall(sill_m=0.0)
    plates = [m for m in members if m.child_key.startswith("plate-bottom")]
    assert [m.child_key for m in plates] == ["plate-bottom"]


# ------------------------------------------------------- post-in-wall plate-cut tests
_POST_HALF = inch(5.5).meters / 2.0  # a 6x6's face-to-face half-width along the axis


def _post_wall(centre_m: float):
    """A 4 m wall with one 6x6's band centred at ``centre_m``, and its members."""
    rw = _mitred_wall(4.0, 0.0, at_start=True)
    bands = ((centre_m, _POST_HALF),)
    return bands, frame_wall(_plan_double(), rw, openings=[], post_bands=bands)


def test_a_post_in_the_stud_line_cuts_every_plate_course_at_its_faces():
    """``Post.within_wall``'s own promise: the framer cuts the plates around the post.

    All THREE courses, not just the bottom one — an opening below the framing base breaks
    only the sole plate (the top plate runs over a garage door), but a 6x6 standing in the
    wall interrupts the whole stack. And the cut lands flush on the post faces, unwidened,
    because that is where the framer saws it.
    """
    bands, members = _post_wall(2.0)
    centre, half = bands[0]
    for course in ("plate-bottom", "plate-top-0", "plate-top-1"):
        plates = sorted((m for m in members if m.child_key.startswith(course)),
                        key=lambda m: m.p0[0])
        assert [m.child_key for m in plates] == [f"{course}-0", f"{course}-1"], course
        assert plates[0].p1[0] == pytest.approx(centre - half, abs=1e-9)
        assert plates[1].p0[0] == pytest.approx(centre + half, abs=1e-9)
    # And the module parts around it: no stud centreline lands inside the post, nor within
    # half its own face of it, which is what ``post_keepouts`` widens the band to buy.
    keepout = half + _STUD_THICKNESS / 2.0
    verticals = [m for m in members if m.category in _VERTICAL_CATEGORIES]
    assert verticals, "the fixture wall should still frame studs"
    assert not [m for m in verticals if abs(m.p0[0] - centre) < keepout - 1e-9]


def test_a_post_at_the_wall_end_trims_the_plate_rather_than_splitting_it():
    """The single-segment key convention, which every wall in every house depends on.

    A band straddling station 0 leaves a residue shorter than the wall's own thickness on
    the near side, which ``_plate_segments`` drops as a sliver. One segment is left, so the
    course keeps its historical key — ``plate-bottom``, not ``plate-bottom-0``. Anything
    else churns the member id of every plate in the model.
    """
    bands, members = _post_wall(0.0)
    for course in ("plate-bottom", "plate-top-0", "plate-top-1"):
        plates = [m for m in members if m.child_key.startswith(course)]
        assert [m.child_key for m in plates] == [course], course
        assert plates[0].p0[0] == pytest.approx(bands[0][1], abs=1e-9)


def test_a_wall_with_no_post_in_it_keeps_every_plate_key_unchanged():
    """The regression guard for the convention above, stated from the other side."""
    rw = _mitred_wall(4.0, 0.0, at_start=True)
    members = frame_wall(_plan_double(), rw, openings=[])
    assert sorted(m.child_key for m in members if m.category == "plate") == [
        "plate-bottom", "plate-top-0", "plate-top-1"]


# ---------------------------------------------------------- small-opening unit tests
def _fourteen_inch_window_wall():
    """A 4 m wall with a 14" window centred on the bay between the 4th and 5th studs."""
    rw = _mitred_wall(4.0, 0.0, at_start=True)
    center = 4.5 * _MODULE
    opening = SimpleNamespace(center_m=center, width_m=inch(14).meters,
                              height_m=inch(36).meters, sill_m=inch(24).meters,
                              is_door=False, operation=None, tag=None)
    members = frame_wall(_plan_double(), rw, openings=[opening])
    return center, members


def test_fourteen_inch_window_gets_no_header_but_keeps_both_flanking_studs():
    center, members = _fourteen_inch_window_wall()
    assert not [m for m in members if m.category in ("header", "king", "jack")]
    half = inch(7).meters
    stations = sorted(m.p0[0] for m in members if m.category == "stud")
    left = [s for s in stations if s <= center - half + 1e-9]
    right = [s for s in stations if s >= center + half - 1e-9]
    assert left and right, "the bay's bounding studs must survive a header-free opening"
    assert max(left) == pytest.approx(4 * _MODULE, abs=1e-9)
    assert min(right) == pytest.approx(5 * _MODULE, abs=1e-9)


def test_header_free_sill_and_head_bear_on_the_flanking_studs():
    _center, members = _fourteen_inch_window_wall()
    sill = next(m for m in members if m.category == "sill")
    head = next(m for m in members if m.child_key.startswith("roughhead-"))
    clear_bay = _MODULE - _STUD_THICKNESS
    for member in (sill, head):
        assert member.length_m == pytest.approx(clear_bay, abs=1e-9)
        assert member.p0[0] == pytest.approx(4 * _MODULE + _STUD_THICKNESS / 2, abs=1e-9)


def _thirty_inch_window_wall():
    """A 4 m wall with a 30" window on a stud line: the header/jack/king path."""
    rw = _mitred_wall(4.0, 0.0, at_start=True)
    center = 4 * _MODULE
    opening = SimpleNamespace(center_m=center, width_m=inch(30).meters,
                              height_m=inch(36).meters, sill_m=inch(24).meters,
                              is_door=False, operation=None, header_spec=None, tag=None,
                              pocket_run_m=0.0, pocket_sign=0)
    return rw, frame_wall(_plan_double(), rw, openings=[opening])


def test_opening_pack_is_framed_from_the_wall_base_not_the_stud_bearing_line():
    """A sill height is measured from ``base_ref_z_m``; a jack bears a plate above it.

    The solver hands ``frame_opening`` one elevation for both jobs, and reading it as the
    sill datum framed every opening in a house 1 1/2" above the hole every other emitter
    cut — the wall body, the buck, the furring, the IFC void. On top of that the rough
    sill was emitted upward from the sill line rather than hanging under it, another
    1 1/2", which is what left a 2x6 lying across the glass of each window.
    """
    rw, members = _thirty_inch_window_wall()
    plate_h = inch(1.5).meters
    sill_line = rw.base_ref_z_m + inch(24).meters
    head_line = sill_line + inch(36).meters

    sill = next(m for m in members if m.category == "sill")
    assert sill.z1_m == pytest.approx(sill_line, abs=1e-9), "the sill's TOP is the RO"
    assert sill.z0_m == pytest.approx(sill_line - plate_h, abs=1e-9)

    header = next(m for m in members if m.category == "header")
    assert header.z0_m == pytest.approx(head_line, abs=1e-9), "the header bears ON the head"

    # …and the members that genuinely stand on the bottom plate did not move with it.
    for category in ("jack", "king"):
        member = next(m for m in members if m.category == category)
        assert member.z0_m == pytest.approx(rw.base_ref_z_m + plate_h, abs=1e-9)
    cripple = next(m for m in members if m.child_key.startswith("cripple-sill-"))
    assert cripple.z0_m == pytest.approx(rw.base_ref_z_m + plate_h, abs=1e-9)
    assert cripple.z1_m == pytest.approx(sill.z0_m, abs=1e-9), "cripples carry the sill"


def test_a_header_free_opening_bears_on_its_neighbours_jamb_pack_not_through_it():
    """A jamb pack bears, and the module no longer knows where it is.

    ``opening_exclusions`` removes the module studs a pack replaces, and the pack itself
    stands where its rough opening puts it — off the module. So a narrow opening searching
    ``stud_stations`` for the framing either side of it looked straight THROUGH its
    neighbour's pack to the next module line: a 7" hole in the bay beside a 30" window ran
    its rough sill and head nailer 46 1/2", from the module stud on one side, across both
    kings, both jacks and the whole window, to the module stud on the far side. Two members
    floating over a rough opening, and nothing reported it.

    Measured here rather than described: the clear bay is the module stud's inner face to
    the pack's outer king's inner face, and that is exactly what both members must span.
    """
    rw = _mitred_wall(6.0, 0.0, at_start=True)
    wide = WallOpening(center_m=inch(108).meters, width_m=inch(30).meters,
                       height_m=inch(48).meters, sill_m=inch(36).meters,
                       is_door=False, operation=None, tag=None)
    # Wholly inside the bay west of that pack, so it takes the header-free path: its RO runs
    # 81 7/8"..88 7/8", clear of the module stud at 80" and of the pack's outer king.
    narrow_center = inch(85.375).meters
    narrow = WallOpening(center_m=narrow_center, width_m=inch(7).meters,
                         height_m=inch(7).meters, sill_m=inch(24).meters,
                         is_door=False, operation=None, tag=None)
    members = frame_wall(_plan_double(), rw, openings=[wide, narrow])

    half_stud = inch(0.75).meters
    studs = [m.p0[0] for m in members if m.category == "stud"]
    kings = [m.p0[0] for m in members if m.category == "king"]
    assert kings, "the 30\" window must actually produce a pack for this to test anything"
    left_face = max(s for s in studs if s < narrow_center) + half_stud
    right_face = min(k for k in kings if k > narrow_center) - half_stud

    sill = next(m for m in members if m.child_key == "sill-1")
    head = next(m for m in members if m.child_key == "roughhead-1")
    for member in (sill, head):
        assert member.p0[0] == pytest.approx(left_face, abs=1e-9)
        assert member.p1[0] == pytest.approx(right_face, abs=1e-9), (
            "the run must stop at the neighbour's king, not carry on to the next module "
            "stud beyond it")
    # And the whole point: neither member crosses any framing.
    for station in kings + [m.p0[0] for m in members if m.category == "jack"]:
        assert not (sill.p0[0] < station < sill.p1[0]), (
            f"the sill spans a member at {station}")


def test_header_free_opening_registers_on_the_same_lines():
    """The bay path frames the same two elevations — and it is the only framing in the
    hole, so a misplaced sill there is the whole of what a small window shows."""
    rw = _mitred_wall(4.0, 0.0, at_start=True)
    _center, members = _fourteen_inch_window_wall()
    plate_h = inch(1.5).meters
    sill_line = rw.base_ref_z_m + inch(24).meters

    sill = next(m for m in members if m.category == "sill")
    assert sill.z1_m == pytest.approx(sill_line, abs=1e-9)
    assert sill.z0_m == pytest.approx(sill_line - plate_h, abs=1e-9)
    # The head nailer is the mirror image: it sits ON the head, backing it from above.
    head = next(m for m in members if m.child_key.startswith("roughhead-"))
    assert head.z0_m == pytest.approx(sill_line + inch(36).meters, abs=1e-9)


def test_an_opening_that_reaches_the_floor_gets_no_rough_sill():
    """A cased opening with ``sill_m == 0`` has the bottom plate as its sill. Emitting a
    member anyway laid a 2x4 across the threshold, an inch and a half off the floor."""
    rw = _mitred_wall(4.0, 0.0, at_start=True)
    opening = SimpleNamespace(center_m=2.5 * _MODULE, width_m=inch(30).meters,
                              height_m=inch(80).meters, sill_m=0.0,
                              is_door=False, operation=None, header_spec=None, tag=None,
                              pocket_run_m=0.0, pocket_sign=0)
    members = frame_wall(_plan_double(), rw, openings=[opening])
    assert not [m for m in members if m.category == "sill"]
    header = next(m for m in members if m.category == "header")
    assert header.z0_m == pytest.approx(rw.base_ref_z_m + inch(80).meters, abs=1e-9)


def test_header_free_opening_with_no_bounding_studs_adds_its_own_pair():
    # The bay's studs can be missing — a neighbouring opening's jamb pack takes them, or the
    # opening sits past the last module station. The sill and head nailer bear on them, so
    # the header-free path adds the pair itself rather than leaving them floating.
    rw = _mitred_wall(4.0, 0.0, at_start=True)
    opening = SimpleNamespace(center_m=2.5 * _MODULE, width_m=inch(14).meters,
                              height_m=inch(36).meters, sill_m=inch(24).meters,
                              is_door=False, operation=None, tag=None)
    out = frame_opening(rw, (1.0, 0.0), (0.0, 0.0), opening, "2x4", 0.0,
                        lambda _station: 2.4, 0, _MODULE, stud_stations=())
    flanking = [m for m in out if m.child_key.startswith("flank-")]
    assert len(flanking) == 2
    assert not [m for m in out if m.category == "header"]
    assert all(m.category == "stud" for m in flanking)


# --------------------------------------------------------- stud-module analysis tests
@pytest.mark.parametrize(
    "width_in, center_in, expected_interrupted, expected_minimum",
    [
        (14, 8, 0, 0),     # fits inside one bay
        (14, 0, 1, 0),     # same window on a stud line: cuts the stud it straddles
        (15, 8, 2, 1),     # 15" > the 14.5" clear bay: cuts 1/4" into each flanking stud
        (30, 0, 1, 1),     # centred on a stud line, as intended
        (30, 8, 2, 1),     # off-centre: one stud more than its width requires
    ],
)
def test_stud_interruption_counts(width_in, center_in, expected_interrupted,
                                  expected_minimum):
    module = opening_stud_module(inch(center_in).meters, inch(width_in).meters,
                                 _MODULE, _STUD_THICKNESS)
    assert module.interrupted == expected_interrupted
    assert module.minimum_interrupted == expected_minimum
    assert module.straddles_awkwardly is (expected_interrupted > expected_minimum)


def test_stud_module_describes_the_awkward_case_with_its_offset():
    module = opening_stud_module(inch(8).meters, inch(30).meters, _MODULE, _STUD_THICKNESS)
    text = module.describe()
    assert "interrupts 2 studs at 16\" o.c." in text
    assert "instead of 1" in text
    assert module.ideal_label == "stud line"


# --------------------------------------------------- per-end corner-style integration
def _box_plan(**wall_fields) -> PlanModel:
    """A bare 20x14 box of framed walls — four L corners, ``wall_fields`` on every wall."""
    return box_plan(**wall_fields)


def test_authored_per_end_corner_style_reaches_the_framing_solver():
    """The 4-stud override authored on ``Wall.corner_style_start/end`` doubles every
    supplemental corner stud the box's owned ends emit, end for end."""
    def corner_keys(model):
        return sorted((wall.tag, member.child_key) for wall in model.walls
                      for member in wall.members if member.category == "corner")

    base, _ = resolve(_box_plan())
    boxed, _ = resolve(_box_plan(corner_style_start="4-stud", corner_style_end="4-stud"))
    base_keys = corner_keys(base)
    boxed_keys = corner_keys(boxed)
    assert base_keys, "the box must own some L corners"
    assert not [key for _tag, key in base_keys if key.endswith("-2")]
    # Same owned ends, one extra stud at each of them, nothing else moved.
    assert [key for key in boxed_keys if not key[1].endswith("-2")] == base_keys
    assert len(boxed_keys) == 2 * len(base_keys)


def test_end_only_corner_style_override_reaches_its_owner():
    """``corner_style_end="4-stud"`` authored ALONE (no matching ``corner_style_start``).

    On a CCW box every wall's ``end`` butts the next wall's ``start`` — the shape catlin's
    real exterior loop is authored in, and four-for-four the reason a 4-stud override
    authored only on ``corner_style_end`` used to take effect nowhere: the wall that
    authors it never owns that corner (``topology.py`` gives L ownership to the wall that
    *starts* there), so the style has to travel to the neighbour that owns it instead of
    being read off the owning wall's own fields.
    """
    def corner_keys(model):
        return sorted((wall.tag, member.child_key) for wall in model.walls
                      for member in wall.members if member.category == "corner")

    base, _ = resolve(_box_plan())
    boxed, _ = resolve(_box_plan(corner_style_end="4-stud"))
    base_keys = corner_keys(base)
    boxed_keys = corner_keys(boxed)
    assert base_keys, "the box must own some L corners"
    assert [key for key in boxed_keys if not key[1].endswith("-2")] == base_keys
    assert len(boxed_keys) == 2 * len(base_keys)


def test_corner_style_on_an_open_end_reports_a_finding_instead_of_a_silent_no_op():
    """An authored override at an end that is not an L corner at all (here: an open end,
    no closing wall) has nothing to take effect on, even after Change 2's owner/butting
    fix — an L corner is the only shape this style ever governs. That must be a reported
    finding, not silence, the same way an uneditable authoring location is."""
    ext = Assembly(tag="EXT", layers=(
        Layer(name="stud", material_ref="wood", thickness=inch(5.5),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
    ))
    project = Project(
        name="OpenEnd", project_uuid=uuid.UUID("00000000-0000-4000-8000-0000000000c5"),
        site=Site(lat=44.9, lon=-93.2, elevation=ft(830), design_temp_heating=degF(-15),
                  design_temp_cooling=degF(90)), building=Building(name="OpenEnd"))
    main = Storey(uid="STMAIN00C5", tag="main", elevation=ft(0),
                  default_ceiling_height=ft(9))
    nodes = (
        Node(uid="NC50000001", tag="N-1", position=pt(ft(0), ft(0)), open_end=True),
        Node(uid="NC50000002", tag="N-2", position=pt(ft(10), ft(0)), open_end=True),
    )
    wall = Wall(uid="WC50000001", tag="W-1", start_node="N-1", end_node="N-2",
               assembly="EXT", top=ft(9), corner_style_end="4-stud")
    plan = PlanModel(project=project, library=Library(
        materials=(Material(tag="wood", name="Wood", r_per_inch=1.25),),
        assemblies=(ext,)), storeys=(main,))
    plan = plan.with_elements("main", (*nodes, wall))
    _model, findings = resolve(plan)
    orphaned = [f for f in findings
               if f.check_id == "structural.corner_style_not_an_l_corner"]
    assert len(orphaned) == 1, findings
    assert orphaned[0].severity.value == "warn"
    assert orphaned[0].result.value == "fail"
    assert orphaned[0].element_tags == ("W-1",)


# ------------------------------------------------------------------- catlin integration
@pytest.fixture(scope="module")
def catlin_resolved(catlin_plan, catlin_model_ro, catlin_resolve_findings):
    model = catlin_model_ro
    findings = catlin_resolve_findings
    assert not [f for f in findings if f.severity.value == "error"]
    return model


def _corner_pack(model, junction, radius_m):
    """Vertical members of the junction's own walls within ``radius_m`` of the node.

    Scoped to the incident walls on purpose: walls of other storeys stack at the same plan
    coordinates, and their studs are not part of this corner's pack.
    """
    incident = {item.wall_tag for item in junction.incidents}
    out = []
    for wall in model.walls:
        if wall.tag not in incident:
            continue
        for member in wall.members:
            if member.category not in _VERTICAL_CATEGORIES:
                continue
            if math.hypot(member.p0[0] - junction.point[0],
                          member.p0[1] - junction.point[1]) <= radius_m:
                out.append((wall.tag, member))
    return out


@pytest.mark.catlin
def test_every_framed_catlin_corner_carries_a_three_stud_pack(catlin_resolved):
    from shapely.geometry import Polygon

    framed = {wall.tag for wall in catlin_resolved.walls if wall.members}
    corners = [j for j in catlin_resolved.junctions
               if j.kind == "l" and {i.wall_tag for i in j.incidents} <= framed and framed]
    assert corners, "catlin must still have framed L corners to check"
    for junction in corners:
        pack = _corner_pack(catlin_resolved, junction, inch(10).meters)
        # A RAFTER PLATE frames no studs (FramingSpec.wall_frame="plate"), so an L where a
        # gable meets one of the attic's four plates has only the gable's own pack to find —
        # and a corner post the plate cannot contribute to is not a corner this rule can
        # grade. Skipped rather than weakened: the framed corners still carry three.
        incident_walls = [wall for incident in junction.incidents
                          if (wall := catlin_resolved.wall(incident.wall_tag)) is not None]
        if any(not any(m.category == "stud" for m in wall.members)
               for wall in incident_walls):
            continue
        incident_tags = {wall.tag for wall in incident_walls}
        supported_frame = any(
            opening.host_wall in incident_tags
            and ({opening.frame_start_support_wall, opening.frame_end_support_wall} - {None})
            & incident_tags for opening in catlin_resolved.openings)
        # A cassette replaces the host's third corner stud; its perpendicular wall
        # keeps the two solid studs supporting the strike end.
        assert len(pack) >= (2 if supported_frame else 3), (
            junction.node_tag, [m.child_key for _t, m in pack])
        # The studs of a corner pack touch; they must never share plan area.
        polygons = [Polygon(member_footprint(member)[0]) for _tag, member in pack]
        for i, a in enumerate(polygons):
            for b in polygons[i + 1:]:
                assert a.intersection(b).area < 1e-5, junction.node_tag


@pytest.mark.catlin
def test_catlin_small_windows_have_no_header_and_keep_their_flanking_studs(catlin_resolved):
    walls = {wall.tag: wall for wall in catlin_resolved.walls}
    small = [o for o in catlin_resolved.openings
             if not o.is_door and o.framing_required
             and o.width_m <= inch(14).meters + 1e-9]
    # This is a stud-framing rule, so it only applies to windows in framed walls. A 14" RO
    # in a poured wall has no bay to fit between and no stud to avoid breaking.
    # The split is on *stud-bearing* members, not on having any member at all: the sauna
    # liner's horizontal 1x4 furring strapping frames nothing — a wall can have members and
    # still have no bay to fit a window between. Split rather than filtered so a framed wall
    # can never quietly drop out of the checks below by losing its framing.
    def _is_framed(wall):
        return any(member.category in _VERTICAL_CATEGORIES for member in wall.members)

    concrete = [o for o in small if not _is_framed(walls[o.host_wall])]
    framed = [o for o in small if _is_framed(walls[o.host_wall])]
    # AO-B-BRICK-WIN, the reveal through the glazed-brick veneer, is the only one left:
    # a single brick wythe has no members, so there is no bay to fit between and no stud to
    # break. **WIN-B-SAUNA crossed over on 2026-08-28** — it took WT-1424 in 2026-07-30 for
    # its *size* while its host was concrete, and its host is a 2x6 stud wall now. That is
    # not a loosening: it means the window is held to every per-window rule below, and
    # putting it there is what moved it 9" onto its bay centre (2'-6" -> 3'-3" off the
    # corner). A 14" RO chosen for size and a 14" RO chosen for the module are the same
    # window; only now the module has an opinion about where it sits.
    # None since 2026-11-24: the brick wythe (and AO-B-BRICK-WIN) is variant court-face-brick.
    assert [o.tag for o in concrete] == [], [o.tag for o in concrete]
    # The original 5 became 15 as the 14" family took over the places where a bigger unit
    # never fit, then 13 when the 2026-08-01 gable pass retired the south gable's corner
    # pair (WIN-A-S1/S4), then 12 when the 2026-08-15 west facade pass retyped WIN-M-BATH2
    # up to a 27" WT-2736-T. That one is the family's limit rather than a counterexample:
    # a 14" RO centres on a *bay centre* and a 27" one on a *stud line*, 8" apart, so a 14"
    # unit can never stack in a column with a 27" one — and BATH2 had to join a column.
    # What is left on 14": the two
    # surviving gable flankers (WIN-A-S2/S3, now WT-1448 — 48" tall but still a 14" RO, so
    # still headerless and still counted here — WT-1436 since 2026-08-29), and the four
    # 5' knee-wall windows (WIN-A-W-S/W-N, WIN-A-E-S/E-N), which are gone with the knee
    # walls. Every one of them still passes the per-window checks
    # below — which is the whole reason the facade work could use this size so freely, and
    # why growing the flankers 24" taller cost the framing nothing.
    # 13 since 2026-08-24: WIN-M-KIT-E, the kitchen's second small window, on the east
    # wall at y=34'-0" over FURN-M-KIT-N4's counter. Its presence in THIS list rather than
    # the header list is the whole point of choosing 34'-0" — 408" off N-M-SE is 8" mod 16",
    # a bay centre on the merged W-M-E1's own grid, so a 14" RO drops into the bay whole.
    # 15 after the west-facade recomposition: WIN-M-BATH1-W and WIN-S-VANITY-W form the
    # exact y=24'-4" service-window column, each wholly inside the corresponding clear bay.
    #
    # **18 on 2026-08-27, and all three additions are the same argument the family was
    # bought for.** WIN-A-S1/WIN-A-S4 revive the south gable's corner pair — the tags the
    # 2026-08-01 pass retired — at 3'-4"/32'-8", bay centres on their hosts' grids and an
    # exact mirror about the ridge; they can never column with the 4'-0"/32'-0" stud line
    # every storey below sits on, and that 8" miss is the permanent price of a 14" RO, not
    # an authoring slip. WIN-S-BED3 retyped 27x36 -> 14x24 and left the east second-storey
    # row for exactly the opposite reason: at y=34'-0" it columns with WIN-M-KIT-E, which
    # is already in this list for choosing that station, and with WIN-A-E-N above it.
    # A three-storey column is available to this family only on a bay centre, which is why
    # BED3 had to become a 14" unit to join one.
    # 19 on 2026-08-28: WIN-B-SAUNA, per the note above.
    #
    # ** 13 ON 2026-08-29, AND SIX OF THE SEVENTEEN WERE THE ATTIC'S. ** The attic went 6:12
    # on a rafter plate: the four eave units (WIN-A-W-S/W-N, WIN-A-E-S/E-N) lost their hosts
    # outright — a 1 1/2" plate has nothing to glaze — and the south gable's corner pair
    # (WIN-A-S1/S4) lost its wall to the rake, which leaves 21 1/2" at x 3'-4". The two
    # surviving flankers retyped WT-1448 -> WT-1436 and moved 10'-0"/26'-0" -> 12'-8"/23'-4",
    # which is a shorter unit on a new bay centre and changes nothing about this rule: a 14"
    # RO lands wholly inside a bay at either station, headerless.
    #
    # The 14" family is doing LESS work in this house than it was, and the reason is the one
    # this whole list documents — the family exists for places a bigger unit will not fit,
    # and the attic stopped being such a place by losing the walls rather than by gaining
    # room.
    #
    # ** 12 ON 2026-08-30: WIN-S-BATH-N CAME OUT, AND IT IS THE FIRST DELIBERATE DELETION IN
    # THIS LIST. ** Every earlier subtraction lost its HOST — the four eave units and the
    # gable corner pair had no wall left to sit in once the attic went 6:12 on a rafter
    # plate. This one had a perfectly good wall: a WT-1424-T on W-S-N3 at a 4'-0" sill, the
    # hall bath's north unit, removed because it was not wanted. RM-S-BATH1 keeps
    # WIN-S-BATH-W — the same 14" tempered unit, on the west wall — so the room is still
    # glazed and the house still checks 0 FAIL.
    #
    # Nothing about the RULE this test states changes, which is the point of re-pinning
    # rather than loosening: a 14" RO still lands wholly inside a bay and still takes no
    # header, no jacks and no kings. There is simply one fewer place in the house that needs
    # a unit too small to break a stud.
    #
    # ** 12 -> 13 -> 12 -> 13 ON 2026-09-06, AND THE TAG IS THE SAME ONE TWICE. ** A
    # WIN-S-BED3-N was first added as a WT-1436 at x 23'-4" to fill the lower-east corner
    # the three existing north windows left empty, then withdrawn: the facade was squared
    # instead by MOVING the four windows already there onto one rectangle (WIN-A-N1 /
    # WIN-S-STAIR-N to 12'-0", WIN-A-N2 / WIN-S-HALL-N to 24'-0"). See storeys/attic.py's
    # north-gable note for why that is buildable under the 6:12 rake.
    #
    # The 13th is the WIN-S-BED3-N that stands now: a WT-1424 at x 34'-0" on W-S-N1, the
    # twin of WIN-S-BED3 on the same room's east wall, wrapping the north-east corner the
    # way WIN-M-KITCH-N and WIN-M-KIT-E wrap it one storey down. It is in THIS list rather
    # than the header list for the family's usual reason and nothing special: 408" is
    # 8 mod 16, so the 14" RO falls wholly inside one bay. Same tag, different station,
    # different type, different argument — and this one took RM-S-BED3 off R303.1
    # Exception 1, which the 23'-4" unit had also done and the moves had given back.
    #
    # ** 13 -> 15 ON 2026-09-11, AND THE TWO NEW ONES ARE NOT WINDOWS. ** `AO-M-ERV-OA` and
    # `AO-S-ERV-EA` are the ERV's two outdoor penetrations, 7" square holes through the west
    # wall for a 6" duct and its flashed curb (`plan/mep_erv_outdoor.py`). They are in this list for
    # the family's own reason and no other: a 7" RO lands wholly inside a bay, so it takes no
    # header, no jack and no king, and the bay's bounding studs carry its rough sill. They
    # belong here precisely BECAUSE the rule is about width against the module and says
    # nothing about what fills the hole — which is what makes a duct penetration and a 14"
    # window the same framing problem.
    #
    # ** 17 ON 2026-09-15, AND THE TWO ADDITIONS ARE THE PARAGRAPH ABOVE AGAIN. **
    # `AO-M-PORCH-HYD` and `AO-S-BALCONY-HYD` are the wall hydrants' 2 1/2" barrel bores
    # (plan/mep_supply.py). They join for exactly the reason the ERV pair did: each lands
    # wholly inside a bay, takes no header, no jack and no king, and leaves the bay's
    # bounding studs to carry its rough sill. FX-M-PORCH-HYD had to MOVE to earn that — at
    # 12'-0" it was dead on stud-006 and its barrel was bored through the stud — and 12'-8"
    # is the clear bay's centre to the nearest inch.
    #
    # Note this list and the CLADDING framing part company here, and deliberately: a bore
    # is a stud-framing problem (it is a hole in a bay) and NOT a cladding one (it grows no
    # buck, jamb post or course — `resolve/framing/furring.frames_the_cladding`). The rule
    # this test states is why: it is about width against the module and says nothing about
    # what fills the hole. The cladding rule is about a board being wider than the hole.
    # 19 since 2026-11-12: RM-S-PLANT's two 10x6 transfer sleeves, each inside one W-S-C1 bay.
    # 17 since 2026-11-16: WIN-S-BED3 rejoined the 27" row and WIN-S-BED3-N was deleted.
    # 19 since 2026-11-20: the lineset bores AO-M-RFG-HP1 / -HP3 (plan/mep_linesets.py), 4"
    # holes each inside one W-M-N1 / W-M-N2 bay — the hydrant pair's reason again.
    # 20 since 2026-11-20: AO-A-ERV-STAIR, the 4 1/2" stair-top ERV pickup in one W-A-BA-E bay.
    # 19 since 2026-12-14: HP3's lineset enters through the rim, so AO-M-RFG-HP3 is gone.
    # 17 since 2026-12-27: WIN-A-S2/-S3 grew to 27 1/2" and take headers.
    # 15 since 2026-12-29: the garage windows are gone.
    assert len(framed) == 15, [o.tag for o in framed]
    for opening in framed:
        wall = walls[opening.host_wall]
        start, end = _framing_axis(wall)
        direction = unit(sub(end, start))
        def station(point, start=start, direction=direction) -> float:
            return ((point[0] - start[0]) * direction[0]
                    + (point[1] - start[1]) * direction[1])

        stations = [station(member.p0) for member in wall.members
                    if member.category in _VERTICAL_CATEGORIES]
        low = opening.center_along_m - opening.width_m / 2
        high = opening.center_along_m + opening.width_m / 2
        assert [s for s in stations if s <= low + 1e-9], opening.tag
        assert [s for s in stations if s >= high - 1e-9], opening.tag
        # PROJECT the header onto the wall axis before comparing it to `center_along_m`,
        # which is a distance ALONG the wall. This used to read `(m.p0[0] + m.p1[0]) / 2`
        # — a raw x — which is only comparable to a station on an EAST-WEST wall that
        # starts at x=0. On a north-south wall it compares an x against a y: W-M-E1's
        # members all sit at x=36'-0" (10.97 m), so every header on that wall matched every
        # opening within 1 m of 10.97, and WIN-M-KIT-E (station 10.36 m) was reported as
        # headered by WIN-M-EAST-MID's header 16 feet away. It has no header — its stud
        # stations at 33'-4" and 34'-8" are both intact, which is the assertion above.
        # ** OVERLAP, NOT PROXIMITY — 2026-09-15. ** "within 1 m of the centre" is the same
        # shape of bug as the axis mix-up above, just in the other coordinate, and the 2 1/2"
        # hydrant bores found it: AO-M-PORCH-HYD sits at 152" and WIN-M-BED-S1's header spans
        # 158 3/4"..193 1/4", whose MIDPOINT is 24" away — inside the metre, and reported as
        # this bore's header. A header is this opening's only if it actually stands over it,
        # so the test is now the overlap it always meant.
        headers = []
        for m in wall.members:
            if m.category != "header":
                continue
            span = sorted((station(m.p0), station(m.p1)))
            if span[0] < high - 1e-9 and span[1] > low + 1e-9:
                headers.append(m)
        assert not headers, opening.tag


# --------------------------------------------------- FramingSpec.wall_frame="plate"
#
# A course of lumber laid flat is not a short stud wall. In a story-and-a-half the roof
# bears on a 2x laid flat on the attic subfloor and there is no knee wall at all — but that
# course still has to be a Wall, because it closes the storey's room loop and it is what the
# roof's bearing_refs name. At 1 1/2" tall the ordinary solver emits a sole plate, two top
# plates stacked down through it, and studs of negative length, silently.

def _flat_plate_wall(height_m: float) -> ResolvedWall:
    half = _STUD_DEPTH / 2.0
    polygon = ((0.0, -half), (0.0, half), (2.0, half), (2.0, -half))
    layer = ResolvedLayer(name="plate", material_ref="spf", function="structure",
                          thickness_m=_STUD_DEPTH, polygon=polygon)
    return ResolvedWall(uid="W9", tag="W-PLATE", storey="ATTIC", assembly="PLATE_ASM",
                        axis=((0.0, 0.0), (2.0, 0.0)), layers=(layer,),
                        z0_m=0.0, z1_m=height_m)


def _plan_plate(wall_frame: str = "plate"):
    layer = Layer(name="plate", material_ref="spf", thickness=inch(3.5),
                  function=LayerFunction.STRUCTURE,
                  framing=FramingSpec(member="2x4", wall_frame=wall_frame,
                                      double_top_plate=wall_frame != "plate"))
    return SimpleNamespace(
        library=SimpleNamespace(resolve_assembly=lambda tag: SimpleNamespace(layers=(layer,)))
    )


def test_a_plate_framed_wall_is_one_course_and_no_studs():
    members = frame_wall(_plan_plate(), _flat_plate_wall(inch(1.5).meters), openings=[])
    assert [m.child_key for m in members] == ["plate-bottom"]
    assert not [m for m in members if m.category != "plate"]


def test_the_plate_course_fills_the_wall_rather_than_assuming_a_2x_thickness():
    """The wall's height IS the lumber's thickness for this layer, so a 3" course draws 3"
    — not a 1 1/2" plate with a 1 1/2" void above it."""
    members = frame_wall(_plan_plate(), _flat_plate_wall(inch(3).meters), openings=[])
    plate = members[0]
    assert plate.z0_m == pytest.approx(0.0)
    assert plate.z1_m == pytest.approx(inch(3).meters)


def test_a_stud_wall_shorter_than_its_plate_stack_frames_no_studs_at_all():
    """The bug the field exists to make unnecessary: without wall_frame="plate", a 1 1/2"
    wall's studs come out with a NEGATIVE length and its top courses stack down through
    the sole plate.

    Since 2026-09-20 the stud-line minimum at ``frame_wall``'s return refuses them — a
    negative length is shorter than 3" like any other offcut — so the wall frames plates
    and nothing else. That is not the plate arm being 'fixed' by clamping: the arithmetic
    below is untouched and the condition is still REPORTED, by the wall-level UNKNOWN the
    next test pins. What this pins is that the silence is not silent.
    """
    members = frame_wall(_plan_plate(wall_frame="studs"),
                         _flat_plate_wall(inch(1.5).meters), openings=[])
    assert not [m for m in members if m.category == "stud"]
    assert [m for m in members if m.category == "plate"], "the plates are still framed"


def test_a_too_short_stud_wall_reports_unknown_rather_than_framing_in_silence():
    from typehaus.resolve.framing.solver import _short_wall_finding

    findings = _short_wall_finding(_plan_plate(wall_frame="studs"),
                                   _flat_plate_wall(inch(1.5).meters))
    assert [f.check_id for f in findings] == ["integrity.wall_shorter_than_plates"]
    assert findings[0].result.name == "UNKNOWN"
    assert "wall_frame='plate'" in findings[0].fix_hint


def test_a_plate_framed_wall_does_not_trip_the_short_wall_finding():
    from typehaus.resolve.framing.solver import _short_wall_finding

    assert _short_wall_finding(_plan_plate(), _flat_plate_wall(inch(1.5).meters)) == []


@pytest.mark.parametrize(("node", "host"), [
    ((2.0, 0.0), "through"), ((2.0, 0.5), None), ((5.0, 0.0), None)])
def test_a_free_end_inside_a_wall_running_square_past_it_butts_that_wall(node, host):
    """The node may sit on the through wall's axis without splitting it; the end stud must not
    then stand among that wall's own studs."""
    from typehaus.resolve.framing.corners import through_wall_at

    walls = [SimpleNamespace(tag="own", storey="main", axis=((2.0, 3.0), node)),
             SimpleNamespace(tag="through", storey="main", axis=((0.0, 0.0), (4.0, 0.0)))]
    band = ((0.0, -0.05), (4.0, -0.05), (4.0, 0.05), (0.0, 0.05))
    junction = SimpleNamespace(storey="main", point=node, incidents=(
        SimpleNamespace(wall_tag="own", direction=(0.0, 1.0)),))
    model = SimpleNamespace(walls=walls)
    assert through_wall_at(model, junction, {"own": band, "through": band}) == host
    junction.incidents[0].direction = (1.0, 0.0)
    assert through_wall_at(model, junction, {"own": band, "through": band}) is None


@pytest.mark.parametrize(("node", "host"), [((2.5, 2.5), "through"), ((4.0, 1.0), None)])
def test_an_angled_through_wall_is_read_by_its_band_not_its_bounding_box(node, host):
    from typehaus.resolve.framing.corners import through_wall_at

    r = math.sqrt(0.5)
    away = (node[0] + r, node[1] - r)
    walls = [SimpleNamespace(tag="own", storey="main", axis=(away, node)),
             SimpleNamespace(tag="through", storey="main", axis=((0.0, 0.0), (5.0, 5.0)))]
    band = ((0.05, -0.05), (5.05, 4.95), (4.95, 5.05), (-0.05, 0.05))
    junction = SimpleNamespace(storey="main", point=node, incidents=(
        SimpleNamespace(wall_tag="own", direction=(r, -r)),))
    model = SimpleNamespace(walls=walls)
    assert through_wall_at(model, junction, {"own": band, "through": band}) == host
