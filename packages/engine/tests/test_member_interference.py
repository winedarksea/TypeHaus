"""Framing bearing-stack fix + model-wide interference guard (plan: framing
interference warning + deck bearing-stack fix).

- unit: ``member_footprint`` returns a thickness-wide ring + z-band per member kind.
- integration: the resolved catlin deck stacks post → beam → joist, and the outer
  joist spans cantilever 6" past the outer beams.
- regression: ``structural.member_interference`` reports zero findings from the deck
  bearing stack once the arithmetic is correct.
"""

from __future__ import annotations


import pytest

from typehaus.checks import build_context
from typehaus.checks.structural.interference import member_interference
from typehaus.quantities import inch
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember
from typehaus.source import load_plan
from _helpers import CATLIN as CATLIN_DIR, failed_findings


_DECK_PREFIXES = ("SGFS", "BM-SG", "FS-SG", "PT-SG")


def _ring_extent(ring):
    xs = [x for x, _ in ring]
    ys = [y for _, y in ring]
    return max(xs) - min(xs), max(ys) - min(ys)


# --------------------------------------------------------------------------- unit
def test_member_footprint_horizontal_is_thickness_wide():
    cs = cross_section("2x8")
    # A 2x8 joist running along +x from (0,0) to (3,0).
    m = FramedMember("F", "joist", "joist", "2x8", (0.0, 0.0), (3.0, 0.0),
                     z0_m=-cs.depth_m, z1_m=0.0, length_m=3.0)
    ring, z_lo, z_hi = member_footprint(m)
    dx, dy = _ring_extent(ring)
    assert dx == pytest.approx(3.0, abs=1e-6)          # along the span
    assert dy == pytest.approx(cs.width_m, abs=1e-6)   # thickness, not depth
    assert (z_lo, z_hi) == pytest.approx((-cs.depth_m, 0.0))


def test_member_footprint_vertical_is_width_by_depth():
    cs = cross_section("6x6")
    # A vertical 6x6 post oriented along +y.
    m = FramedMember("F", "post", "column", "6x6", (0.0, 0.0), (0.0, 0.0),
                     z0_m=0.0, z1_m=2.4, length_m=2.4, orient=(0.0, 1.0))
    ring, z_lo, z_hi = member_footprint(m)
    dx, dy = _ring_extent(ring)
    assert dx == pytest.approx(cs.width_m, abs=1e-6)
    assert dy == pytest.approx(cs.depth_m, abs=1e-6)
    assert (z_lo, z_hi) == pytest.approx((0.0, 2.4))


def test_member_footprint_raked_member_spans_min_max_z():
    m = FramedMember("F", "rafter", "rafter", "2x8", (0.0, 0.0), (4.0, 0.0),
                     z0_m=1.0, z1_m=1.2, length_m=4.0, z0_end_m=2.5, z1_end_m=2.7)
    _ring, z_lo, z_hi = member_footprint(m)
    assert z_lo == pytest.approx(1.0)
    assert z_hi == pytest.approx(2.7)


# -------------------------------------------------------------------- integration


def test_deck_stacks_post_beam_joist(catlin_model):
    """post -> beam -> joist, measured AT A STATION rather than off the bounding box.

    BM-SG-BLW tilts 2 5/8" over its run for drainage (``Beam.top_rise_end``), so its
    ``z0_m``/``z1_m`` are the whole run's Z extent and comparing either against one joist is
    comparing two different places. The sweep path is what says where the member is at a
    given plan y, and FS-SG-BALCONY's field rises with it.
    """
    tol = inch(0.25).meters
    solids = {s.tag: s for s in catlin_model.solids}
    post, beam = solids["PT-SG-BF1"], solids["BM-SG-BLW"]
    deck = next(f for f in catlin_model.floors if f.tag == "FS-SG-BALCONY")

    (_x0, y0, cz0), (_x1, y1, cz1) = beam.sweep.path
    depth = (beam.z1_m - beam.z0_m) - abs(cz1 - cz0)

    def centre_at(y):
        return cz0 + (cz1 - cz0) * (y - y0) / (y1 - y0)

    # The post's top one SS316 pack (3/4", catlin STANDOFF_PACK_IN, C3-E13) under the beam
    # soffit directly over it.
    pack = inch(0.75).meters
    assert abs(post.z1_m + pack - (centre_at(post.outline[0][1]) - depth / 2.0)) < tol

    # Every joist's underside against the beam top at that joist's own y: the field is a
    # staircase on a tilted beam, so this holds at all eighteen or at none.
    for joist in (m for m in deck.members if m.category == "joist"):
        assert abs((centre_at(joist.p0[1]) + depth / 2.0) - joist.z0_m) < tol


def test_joists_span_both_beams_and_cantilever_nine_inches(catlin_model):
    # Two edge beams 18' o.c. (the centre line retired, 2026-09) -> one 18' span, each end
    # cantilevered 9" past its beam: 216 + 9 + 9 = 234" = 19'-6", one continuous stick.
    # 9", not 6", since 2026-09-03: at 6" the deck edge (and TR-SG-FASCIA's drip with it)
    # landed exactly on the outer face of the 12" columns, so the balcony shed water straight
    # down the concrete.
    # The stick is cut to the rims' inboard faces (F3-108): half a 2x12 rim off each tip.
    deck = next(f for f in catlin_model.floors if f.tag == "FS-SG-BALCONY")
    spans = {round(m.length_m, 3) for m in deck.members if m.category == "joist"}
    expected = round(inch(216).meters + 2 * inch(9).meters - inch(1.5).meters, 3)
    assert spans == {expected}


# --------------------------------------------------------------------- regression
def test_deck_bearing_stack_has_no_interference(catlin_ctx):
    ctx = catlin_ctx
    deck_findings = [
        f for f in member_interference(ctx)
        if any(t.startswith(_DECK_PREFIXES) for t in f.element_tags)
    ]
    assert not deck_findings, [f.message for f in deck_findings]


def test_stair_support_framing_reports_no_interference(catlin_ctx):
    """The landing posts, winder newel/carriages and turn header must be *joints*, not
    clashes. Sharper than the global ceiling below: it cannot be satisfied by the check
    happening to stay under five findings elsewhere."""
    ctx = catlin_ctx
    # A member's label is "{parent_uid}:{child_key}", so match the stair's uid.
    stair_uids = {stair.uid for stair in ctx.model.stairs}
    stair_findings = [f for f in member_interference(ctx)
                      if any(t.split(":")[0] in stair_uids for t in f.element_tags)]
    assert not stair_findings, [f.message for f in stair_findings]


def test_balcony_knee_braces_are_not_a_clash(catlin_ctx):
    """The braces leave the post *face* and stop at the soffit, so nothing overlaps.

    Both ends are where a clash would come from: an end buried in the 6x6 shares more plan
    area than the tolerance allows (and sits too far inside the column for the butt-joint
    exemption), and a brace run past the soffit would share volume with the member it braces.
    """
    ctx = catlin_ctx
    brace_findings = [f for f in member_interference(ctx)
                      if any("KB-SG" in tag or "GIRT" in tag for tag in f.element_tags)]
    assert not brace_findings, [f.message for f in brace_findings]


@pytest.mark.catlin
def test_catlin_framing_interference_stays_near_zero(catlin_ctx):
    """Guards the ~2662 -> 0 cleanup (correct stud orientation, slope-aware z, intended
    corner/tee/bearing/stair joints), then the centreline exclusion-band fix that took the
    last two same-wall stud/king clashes to zero. A small ceiling keeps it robust to
    model tweaks. The roof-seat FAILs (``_rafter_seat``) are pinned by name in
    test_interference_blind_spots.py and excluded here."""
    ctx = catlin_ctx
    findings = [f for f in member_interference(ctx) if f.code_ref is None]
    assert len(findings) <= 2, [f.message for f in findings]


def test_tudor_posts_within_their_wall_are_not_a_clash(catlin_ctx):
    """The suite's two elm timbers stand in W-S-W3's stud line (``Post.within_wall``):
    the framer cuts the plates and studs around them, so their shared volume with that
    one wall's framing is the cut, not an elevation bug. The clearance is authored —
    remove ``within_wall`` and the same posts report against all three plates."""
    ctx = catlin_ctx
    tudor = [f for f in member_interference(ctx)
             if any("TUDOR" in tag for tag in f.element_tags)]
    assert not tudor, [f.message for f in tudor]


# A window opening's own framing pack, by child-key prefix ("king-0-l0", "header-0", …).
_OPENING_FRAMING_KEYS = ("king-", "jack-", "header-", "sill-")


@pytest.mark.catlin
@pytest.mark.slow
def test_catlin_window_member_overlaps_pinned_at_zero():
    """The residual window/member overlaps, pinned (plans/TODO.md "Windows: 8 residual").

    Measured with the junction-proximity clear disabled — the honest metric the TODO
    records, since every one of these sat at a junction and would otherwise be silently
    cleared. The history, because a count going to zero is worth being able to re-derive:

    - 3 originally. 2 of them were at one T: CSW148's king stud against the neighbouring
      walls' end studs (CSW145:stud-008, CSW146:stud-000), and they went when the
      door-module pass moved twenty-two openings onto their host wall's stud grid.
    - 1 raked, the last: CSW141:king-0-r0 (W-S-CLN-S) against CSF601AAAA's bottom plate —
      SF-S-DUCT's north end, which reached y=34'-0". On 2026-09-04 the HP1 move recut that
      box to y=27'-8" and the two stopped sharing any volume at all. Incidental to that
      change, not aimed at.

    The count is the regression guard; the docstring is the map for whoever moves it."""
    # Its own context, not ``catlin_ctx``: this test empties ``ctx.model.junctions``
    # and a shared model must never be mutated.
    ctx, _ = build_context(load_plan(CATLIN_DIR).plan, CATLIN_DIR)
    ctx.model.junctions = []  # disable the junction-proximity clear
    window_findings = [
        f for f in member_interference(ctx)
        if any(t.split(":")[-1].startswith(_OPENING_FRAMING_KEYS)
               for t in f.element_tags)
    ]
    # LOWERED 3 -> 1 -> 0, twice by side effect and never by widening the pin. The point of
    # the pin is that a regression shows up as a number going the wrong way, and zero is the
    # only value from which that is unambiguous.
    assert window_findings == [], sorted(
        f.element_tags for f in window_findings)


def _stair_beside_wall_member(kind: str):
    """A stringer running along a wall member of ``kind``, sharing its volume.

    The overlap is the D3 offset every stair member on catlin has against the wall beside
    it: stair framing is laid out to the host wall's *axis*, so it sits inside the stud
    cavity. ``_STAIR_SUPPORT`` clears that for studs, plates and headers; ``sill`` — the
    bottom of a rough opening, the same wall framing on the same centreline — was missing
    from the set, so a flight running past a window would have reported. No catlin wall
    beside a stair hosts an opening, which is exactly why the gap was invisible here.
    """
    from types import SimpleNamespace

    stringer = FramedMember("ST-1", "stringer-0", "stringer", "2x12", (0.0, 0.0), (3.0, 0.0),
                            z0_m=0.9, z1_m=1.2, length_m=3.0)
    wall_member = FramedMember("W-1", kind, kind, "2x6", (0.02, 0.0), (2.0, 0.0),
                               z0_m=1.0, z1_m=1.14, length_m=2.0)
    model = SimpleNamespace(all_members=lambda: [stringer, wall_member], solids=(),
                            junctions=())
    prefs = SimpleNamespace(framing=SimpleNamespace(interference_tolerance_in=0.25))
    return SimpleNamespace(model=model, preferences=prefs)


def test_stair_past_a_rough_opening_sill_is_not_a_clash():
    """Regression for the missing ``sill`` entry in ``_STAIR_SUPPORT``."""
    from typehaus.checks.structural.interference import _STAIR_SUPPORT

    assert "sill" in _STAIR_SUPPORT
    assert not failed_findings(member_interference(_stair_beside_wall_member("sill")))
    # Same geometry, same wall: the neighbouring stud and header were always cleared, so
    # the sill was the odd one out rather than the fixture being too permissive.
    for cleared in ("stud", "header", "king"):
        found = member_interference(_stair_beside_wall_member(cleared))
        assert not failed_findings(found), cleared


def test_a_stringer_buried_in_a_beam_is_still_a_clash():
    """The ``sill`` clearance must not neuter the rule: a stringer sharing volume with a
    beam is a genuine elevation bug and still reports."""
    assert failed_findings(member_interference(_stair_beside_wall_member("beam")))


def test_check_still_flags_a_genuine_overlap():
    """The many intended-joint clears must not neuter the check: two beams sharing the
    same volume, away from any wall junction, is a real clash and must still report."""
    from types import SimpleNamespace

    a = FramedMember("B1", "beam", "beam", "2x10", (0.0, 0.0), (3.0, 0.0),
                     z0_m=0.0, z1_m=0.24, length_m=3.0)
    b = FramedMember("B2", "beam", "beam", "2x10", (0.5, 0.0), (3.5, 0.0),
                     z0_m=0.1, z1_m=0.34, length_m=3.0)
    model = SimpleNamespace(all_members=lambda: [a, b], solids=(), junctions=())
    prefs = SimpleNamespace(framing=SimpleNamespace(interference_tolerance_in=0.25))
    ctx = SimpleNamespace(model=model, preferences=prefs)
    assert failed_findings(member_interference(ctx))


def test_a_jamb_pack_in_a_corner_pack_is_a_clash_even_at_the_junction():
    """D-S-BATH1's derived king ran into W-S-BA-E1B's corner pack at N-S-BA1: two walls'
    studs may lap at a junction, an opening's king may not."""
    from types import SimpleNamespace

    def ctx(kind):
        king = FramedMember("W-A", f"{kind}-0", kind, "2x6", (0.0, 0.0), (0.0, 0.0),
                            z0_m=0.0, z1_m=2.4, length_m=2.4, orient=(1.0, 0.0))
        stud = FramedMember("W-B", "corner-end", "stud", "2x6", (0.02, 0.0), (0.02, 0.0),
                            z0_m=0.0, z1_m=2.4, length_m=2.4, orient=(0.0, 1.0))
        junction = SimpleNamespace(point=(0.0, 0.0))
        model = SimpleNamespace(all_members=lambda: [king, stud], solids=(),
                                junctions=(junction,))
        prefs = SimpleNamespace(framing=SimpleNamespace(interference_tolerance_in=0.25))
        return SimpleNamespace(model=model, preferences=prefs)

    assert failed_findings(member_interference(ctx("king")))
    assert not failed_findings(member_interference(ctx("stud")))


def _flush_candidates(joist_kind: str):
    """A deck member of ``joist_kind`` hung flush in its own pinned beam."""
    from shapely.geometry import box

    from typehaus.checks.structural.interference import _Candidate

    joist = _Candidate("FS-1:joist-000", box(0.0, 0.0, 3.0, 0.04), 0.0, 0.184,
                       seg=((0.0, 0.02), (3.0, 0.02)), kind=joist_kind, parent="FS-1")
    beam = _Candidate("BM-1", box(-0.1, -0.05, 3.1, 0.02), 0.0, 0.184,
                      seg=((-0.1, 0.0), (3.1, 0.0)), kind="beam", parent="BM-1")
    return joist, beam


def test_a_sistered_ply_hangs_flush_where_its_joist_does():
    """A reinforcing ply is the same stock in the same hanger as the line it doubles.

    ``_flush_framed_pairs`` keys on the *floor system*, so both plies of a reinforced line
    belong to the same authored pair — but the resolver gives the extra plies category
    ``sister_joist``, which the kind test used to exclude. On catlin that is PT-SG-BR2's
    3-ply cluster against the two flush front beams: two findings for a joinery detail the
    single-ply line beside it is already cleared for.
    """
    from typehaus.checks.structural.interference import _flush_framed_into_beam

    pairs = {("FS-1", "BM-1")}
    for kind in ("joist", "sister_joist"):
        joist, beam = _flush_candidates(kind)
        assert _flush_framed_into_beam(joist, beam, pairs), kind
        assert _flush_framed_into_beam(beam, joist, pairs), kind  # order-independent
    # Still authored, never guessed: an unpinned beam (absent from the pair set) reports.
    joist, beam = _flush_candidates("sister_joist")
    assert not _flush_framed_into_beam(joist, beam, set())


def test_a_named_hanger_clears_exactly_the_pair_it_names():
    """``_hung_pairs``/``_hung_from``: the clearance is authored, never guessed.

    A hanger has no geometry — the steel saddle's flange has no representation — so a beam
    hung off a column still reads as sharing volume with it however correct the connection
    is, and ``bearing_refs`` does nothing about that (it is a statement about load path, not
    about where the wood stops). The only thing that clears the pair is an author naming it.

    catlin's two north-entry seat beams are the worked case: each runs 2 3/4" into the 6x6
    canopy column it lands on, and CN-BW-HGR-CW / -CNW are what say so.
    """
    from shapely.geometry import box

    from typehaus.checks.structural.interference import _Candidate, _hung_from

    beam = _Candidate("BM-BW-HOUSE-SEAT", box(0.0, 0.0, 1.0, 0.1), 0.0, 0.2,
                      seg=((0.0, 0.05), (1.0, 0.05)), kind="beam", parent="BM-1")
    column = _Candidate("PT-BW-CW", box(-0.07, -0.02, 0.07, 0.12), 0.0, 2.0,
                        seg=((0.0, 0.05), (0.0, 0.05)), kind="column", parent="PT-1")
    hung = {frozenset(("BM-BW-HOUSE-SEAT", "PT-BW-CW"))}
    assert _hung_from(beam, column, hung)
    assert _hung_from(column, beam, hung)  # order-independent
    # The same beam against a column nobody connected it to is still reported.
    other = _Candidate("PT-BW-CNW", column.poly, 0.0, 2.0, seg=column.seg,
                       kind="column", parent="PT-2")
    assert not _hung_from(beam, other, hung)
    assert not _hung_from(beam, column, set())


def test_a_beam_driven_into_a_column_is_not_a_butt_joint():
    """``_butt_joint``'s ``column`` clause is gone — 2026-09-15.

    A column collapses to a POINT in this test (``_solid_segment`` returns its centroid
    twice), so "an endpoint lands on the other's axis" was satisfied by any member driven
    halfway into one. What that cleared was interpenetration, which is the single bug class
    this module exists to find. A genuine bearing joint never needed the clause: the
    ``tol_z`` gate upstream clears it on near-zero vertical overlap, before this is reached.

    Worked from catlin's BM-BW-SCSILL, which ran 2 3/4" into each of two 6x6 columns over
    its full 7 1/4" depth and was invisible for precisely this reason. A rim and a
    plate/plate lap are still cleared — those are the clauses that remain.
    """
    from shapely.geometry import box

    from typehaus.checks.structural.interference import _butt_joint, _Candidate

    tol = inch(0.5).meters
    # A column centred on the origin; its "segment" is its centroid, twice over.
    column = _Candidate("PT-BW-CW", box(-0.07, -0.07, 0.07, 0.07), 0.0, 2.0,
                        seg=((0.0, 0.0), (0.0, 0.0)), kind="column", parent="PT-1")
    # A beam running away from that centroid — an end landing exactly ON it.
    beam = _Candidate("BM-BW-SCSILL", box(-0.02, 0.0, 0.02, 1.0), 0.0, 0.184,
                      seg=((0.0, 0.0), (0.0, 1.0)), kind="beam", parent="BM-1")
    assert not _butt_joint(beam, column, tol)
    assert not _butt_joint(column, beam, tol)  # order-independent

    # The surviving clauses still clear what they always did.
    rim = _Candidate("RIM-1", beam.poly, 0.0, 0.184, seg=beam.seg, kind="rim",
                     parent="RIM-1")
    assert _butt_joint(rim, column, tol)
    plate_a = _Candidate("PL-A", box(0.0, 0.0, 1.0, 0.09), 0.0, 0.038,
                         seg=((0.0, 0.045), (1.0, 0.045)), kind="plate", parent="W-1")
    plate_b = _Candidate("PL-B", box(0.455, 0.0, 0.545, 1.0), 0.0, 0.038,
                         seg=((0.5, 0.045), (0.5, 1.0)), kind="plate", parent="W-2")
    assert _butt_joint(plate_a, plate_b, tol)


def test_a_wall_header_in_its_own_raked_plate_is_a_clash():
    """D-A-POCKET's 2-2x8 ran 4.6" up through W-A-STU-N's raked plates and was cleared as a
    floor-opening header bearing on a plate. Only another parent's plate still clears."""
    from shapely.geometry import box

    from typehaus.checks.structural.interference import _Candidate, _intended_framing_joint

    header = _Candidate("W-A:header-0", box(0.0, 0.0, 1.0, 0.09), 2.0, 2.18,
                        seg=((0.0, 0.045), (1.0, 0.045)), kind="header", parent="W-A")

    def plate(parent):
        return _Candidate(f"{parent}:plate-raked-0", box(0.0, 0.0, 1.0, 0.09), 2.1, 2.5,
                          seg=((0.0, 0.045), (1.0, 0.045)), kind="raked_plate",
                          parent=parent)

    assert not _intended_framing_joint(header, plate("W-A"))
    assert _intended_framing_joint(header, plate("FS-1"))


def test_a_jamb_pack_at_a_corner_takes_it_and_shares_the_pack(catlin_ctx):
    """A corner stud a jamb pack would overlap is not framed. At N-S-BA1 the corner stays
    W-S-BA-E1B's since W-S-BD-N1B went NONBEARING (owner, 2026-11-06): a deflection-gapped
    partition never takes a full-height wall's L (it carries BM-S-BATH-E there), so
    D-S-BATH1 moved 2" west and its east king butts that wall's corner stud, clear of it."""
    from typehaus.resolve.framing.corner_jamb_packs import drop_corner_studs_in_packs
    from typehaus.resolve.framing.corners import CornerStud

    model = catlin_ctx.model
    junction = next(j for j in model.junctions if j.node_tag == "N-S-BA1")
    assert junction.framing_owner == "W-S-BA-E1B"
    pack_east = max(m.p0[0] for m in model.wall("W-S-BD-N1B").members
                    if m.category in ("jack", "king"))
    assert pack_east + inch(0.75).meters <= inch(117.25).meters + 1e-6

    studs = (CornerStud(1.0, 0.04), CornerStud(1.1, 0.04))
    assert drop_corner_studs_in_packs(studs, [(0.9, 1.02)]) == (studs[1],)


def test_a_rafter_seats_on_the_beam_its_roof_bears_on_and_on_no_other():
    """A 4:12 rafter over a 3" beam dips an inch across it: the same birdsmouth it takes on a
    wall plate, held to the same quarter of its depth."""
    from shapely.geometry import box

    from typehaus.checks.structural._interference_geom import _Candidate
    from typehaus.checks.structural._rafter_seat import (
        WallReadings,
        grade_seat,
        roof_and_bearing,
    )

    width, plumb, run = inch(3).meters, inch(5.8).meters, 3.0
    rafter = _Candidate("RF:rafter-000", box(0.0, 0.0, run, 0.04), 2.0, 2.0 + run / 3 + plumb,
                        seg=((0.0, 0.02), (run, 0.02)), kind="rafter", parent="RF",
                        zends=(2.0, 2.0 + plumb, 2.0 + run / 3, 2.0 + run / 3 + plumb))

    def verdict(notch_in, bearings):
        beam = _Candidate("BM-1", box(1.0, -1.0, 1.0 + width, 1.0), 1.0,
                          2.0 + 1.0 / 3 + inch(notch_in).meters,
                          seg=((1.0 + width / 2, -1.0), (1.0 + width / 2, 1.0)),
                          kind="beam", parent="BM-1")
        walls = WallReadings({}, {}, {}, bearings)
        pair = roof_and_bearing(beam, rafter, frozenset(), walls)
        return pair and grade_seat(*pair, rafter.poly.intersection(beam.poly), walls, 0.006)

    named = frozenset({("RF", "BM-1")})
    assert verdict(1.0, named).holds
    assert not verdict(2.0, named).holds
    assert verdict(1.0, frozenset()) is None
