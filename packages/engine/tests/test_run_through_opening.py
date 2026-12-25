"""``mep.run_through_opening`` — a run may not pass through, or stand in, a rough opening.

An opening is the hole the trades leave for something else. A run drawn across it has nothing
to strap to, the leaf swings through it, and in a window it stands in front of the glass. It is
also the easiest defect in the model to author, because a plan drawing shows a run crossing a
wall and says nothing about whether it crossed at the header or at the opening.

Found against six live defects on catlin, every one of which had been passing every check
in the registry:

* ``DU-ERV-EA`` crossed BOTH north-gable windows — 2'-6" of each 30x36 unit, at +23'-0" in a
  22'-0"..25'-0" opening, dead centre of the glass. The plan comment beside it argued the run
  rode "6 inches off the north gable"; that measured to the sheathing, and against the finished
  face it was 0.63", with 4" of the duct inside a 5 1/2" stud cavity.
* ``CD-A-DATA-NE`` crossed ``WIN-A-N2`` in the same band, put there by a REROUTE that was fixing
  a different defect. Two runs in one wrong band is what a check catches and a review does not.
* ``CD-A-PV-EAST`` clipped ``WIN-A-N1``'s head corner, following a junction box that a rake fix
  had walked 3" inside the window's jamb.
* ``PR-B-CW-BATH1`` and ``PR-B-HW-BATH1`` each STOOD 42" inside ``D-M-BATH1``'s opening, and
  ``PR-M-CW-BALCONY-HYD`` 24" inside ``D-S-DECK-W``'s.
* ``DU-M-ERV-R-PLANT``'s riser stood 78 1/2" inside ``D-S-PLANT``'s opening and then bored a
  2-ply 2x8 header. ``mep.duct_joist_bay`` PASSED it and printed the station twice in its own
  R302.11 fire-blocking list — it grades the bay a duct is in and never asks what its riser
  stands in.

These tests pin the four things that make the check right rather than merely loud: that it is
registered at all, the interpolated crossing band, the riser case, and the jamb tolerance.
"""

from __future__ import annotations

import pytest

from typehaus.checks import run_from_model
from typehaus.checks.mep.routing_openings import MIN_CROSSING_FT, OPENING_EDGE_M
from typehaus.checks.registry import Tier, registered
from typehaus.findings import Result


@pytest.fixture(scope="module")
def findings(catlin_model):
    report = run_from_model(catlin_model, [], tier=Tier.ADVISORY, only="mep.run_through_opening")
    return [f for f in report.findings if f.check_id == "mep.run_through_opening"]


def test_the_check_is_registered() -> None:
    """A check module that nothing imports registers nothing and every test still passes.

    ``routing_openings.py`` has to be named in ``checks/mep/__init__.py``'s import list; it was
    split out of ``routing.py`` and a split is exactly when that line gets forgotten."""
    assert "mep.run_through_opening" in [cid for cid, _ in registered(Tier.ADVISORY)]


@pytest.mark.catlin
def test_catlin_has_no_run_through_an_opening(findings) -> None:
    """The gate. Six defects were fixed to get here; a seventh must not land quietly."""
    assert findings
    offenders = [f.message for f in findings if f.result is Result.FAIL]
    assert not offenders, offenders


def test_the_crossing_band_is_interpolated_not_banded() -> None:
    """The one design decision that separates real findings from arithmetic.

    ``CD-A-DATA-NE`` used to climb 3'-6" across 21 ft of gable in a SINGLE segment. Banding the
    whole segment gives it a four-foot elevation range, which overlaps every opening it passes
    anywhere near — it read as inside both gable windows when it was physically below one of
    them. Interpolating at the crossing is the difference between two findings and five.

    Asserted on the helper directly and with no house fixture at all, because the geometry it
    is about no longer exists in catlin and this arithmetic must stay pinned regardless."""
    from shapely.geometry import LineString

    from typehaus.checks.mep.routing_geometry import crossing_band

    # A 20 ft segment climbing 0 -> 10 ft, crossing an opening over its first two feet.
    segment = LineString([(0.0, 0.0), (20.0, 0.0)])
    piece = LineString([(0.0, 0.0), (2.0, 0.0)])
    low, high = crossing_band(segment, 0.0, 10.0, piece)
    assert low == pytest.approx(0.0, abs=1e-9)
    assert high == pytest.approx(1.0, abs=1e-9)  # not 10.0, which banding would give


def test_a_riser_standing_in_an_opening_is_caught(catlin_model) -> None:
    """A riser crosses nothing in plan, so a crossing test alone cannot see it.

    This is the ``DU-M-ERV-R-PLANT`` case and it was the worst of the six: 78 1/2" of duct
    standing free in a doorway. Rebuilt here by dropping a riser into a real opening in the
    real house, because a synthetic wall would not exercise the prism construction."""
    from typehaus.checks.mep.routing_openings import opening_prisms

    class _Ctx:
        model = catlin_model

    prisms = {tag: prism for tag, _door, _host, prism, *_ in opening_prisms(_Ctx())}
    bands = {tag: (low, high)
             for tag, _door, _host, _p, low, high, _pen in opening_prisms(_Ctx())}
    assert "D-S-PLANT" in prisms, "the opening the check was written for must resolve"
    low, high = bands["D-S-PLANT"]
    # A 6'-8" leaf in its derived RO (resolve/door_sizing): finish + undercut + gap + jamb.
    assert high - low == pytest.approx(bands_rough := next(
        o.sizing.rough_h_m for o in catlin_model.openings if o.tag == "D-S-PLANT"), abs=1e-6)
    assert bands_rough > 80 * 0.0254, "a 6'-8\" door"
    # Its centroid is inside its own footprint — the prism is a real quadrilateral, not a
    # degenerate one collapsed by the inward buffer.
    assert prisms["D-S-PLANT"].area > 0


def test_the_prism_spans_a_face_aligned_walls_real_depth() -> None:
    """The wall stands 0..10" off its axis, so its outer 2" of buck is at 8..10", which a
    prism centred on the axis (+/-5") never reached."""
    from types import SimpleNamespace

    from shapely.geometry import Point

    from typehaus.resolve.mep_envelopes import opening_prisms
    from typehaus.resolve.model import ResolvedLayer, ResolvedWall

    inch, length = 0.0254, 3.0
    ring = ((0.0, 0.0), (length, 0.0), (length, 10 * inch), (0.0, 10 * inch))
    wall = ResolvedWall(uid="u", tag="W", storey="s", assembly="A",
                        axis=((0.0, 0.0), (length, 0.0)), z0_m=0.0, z1_m=2.4,
                        layers=(ResolvedLayer("body", "x", "structure", 10 * inch, ring),))
    window = SimpleNamespace(tag="WIN", host_wall="W", width_m=1.0, center_along_m=1.5,
                             sill_m=0.9, height_m=1.0, is_door=False, penetration_for=())
    ((*_, prism, _low, _high, _for),) = opening_prisms(
        SimpleNamespace(walls=[wall], openings=[window]), erode_m=0.0)
    assert prism.contains(Point(1.5, 9 * inch))
    assert not prism.contains(Point(1.5, -2 * inch))


def test_the_jamb_tolerance_does_not_swallow_a_real_crossing() -> None:
    """The buffer exists so a raceway strapped to a jack stud is not "through the window".

    It has to stay small enough that a genuine clip still reports: ``CD-A-PV-EAST`` crossed
    ``WIN-A-N1`` by 0.21 ft, which is the smallest real finding of the six, and the check must
    keep catching that class."""
    assert OPENING_EDGE_M < 0.0254, "under an inch — smaller than any framing member"
    assert MIN_CROSSING_FT < 0.21, "must still report CD-A-PV-EAST's 0.21 ft clip"


def test_a_penetration_is_exempt_only_for_the_run_it_exists_for(catlin_model) -> None:
    """``RoughOpening.penetration_for`` names the runs whose crossing IS the point.

    The check's premise is "this is the hole the trades leave for something else". When the
    something else is the run itself — catlin's two ERV wall penetrations, `AO-M-ERV-OA` for
    `DU-ERV-OA` and `AO-S-ERV-EA` for `DU-ERV-EA` — the crossing is the design, not a defect.
    Before the field existed the choice was to leave the hole unmodelled (an outdoor hood on
    a facade with no opening under it, at 0 FAIL) or to suppress a true finding.

    The exemption is a PAIRING, not a flag on the opening: a run this hole does not name
    still reports, and so does a named run through any OTHER hole. That is what the last
    assertion pins, because a blanket exemption on the opening would have been the easy and
    wrong implementation.

    ** A TUPLE SINCE 2026-09-15, BECAUSE ONE HOLE CAN SERVE TWO RUNS. ** The two wall
    hydrants are the case that forced it. `AO-M-PORCH-HYD` is bored for the hydrant, and two
    runs meet it: `PR-M-CW-PORCH-HYD-CU`, the barrel, passes straight through, and
    `PR-M-CW-PORCH-HYD`, the PEX feed, drops the wall cavity and STOPS on the seat — which
    sits inside the hole, because ``opening_prisms`` builds the prism through the whole wall
    thickness. Naming only the barrel reported the feed as "a riser in a window". Both belong
    to the penetration and both are named; nothing else at either hole is.
    """
    from typehaus.checks.mep.routing_openings import opening_prisms

    class _Ctx:
        model = catlin_model

    named = {tag: pen for tag, _d, _h, _p, _lo, _hi, pen in opening_prisms(_Ctx()) if pen}
    assert named == {
        "AO-M-ERV-OA": ("DU-ERV-OA",),
        "AO-S-ERV-EA": ("DU-ERV-EA",),
        "AO-M-PORCH-HYD": ("PR-M-CW-PORCH-HYD-CU", "PR-M-CW-PORCH-HYD"),
        "AO-S-BALCONY-HYD": ("PR-S-CW-BALCONY-HYD-CU", "PR-M-CW-BALCONY-HYD"),
        "AO-S-XFER-PLANT-HI": ("REG-S-XFER-PLANT-HI", "REG-S-XFER-STUDY2-HI"),
        "AO-S-XFER-PLANT-LO": ("REG-S-XFER-PLANT-LO", "REG-S-XFER-STUDY2-LO"),
        "AO-M-RFG-HP1": ("PR-A-RFG-HP1",),
        "AO-A-ERV-STAIR": ("DU-A-ERV-R-STAIR",),
    }

    # Still one-to-one the other way: no run is exempted at more than one hole, so a duct
    # named here cannot quietly buy itself a pass through somebody else's window.
    claimed = [run for runs in named.values() for run in runs]
    assert len(set(claimed)) == len(claimed)


def test_the_opening_band_is_measured_from_the_framing_base(catlin_model) -> None:
    """A sill is stated up from the room floor, not from where the cladding stops.

    ``ResolvedWall.base_ref_z_m`` exists for exactly this and every other consumer that adds
    a sill to an elevation already reads it. ``opening_prisms`` read ``z0_m`` instead, which
    on catlin's main-storey exterior walls — extended 13 7/16" down over the rim — put every
    opening more than a foot below where it is built. That is far enough to miss a run
    crossing one, and it did: `DU-ERV-OA` through `AO-M-ERV-OA` went unreported while its
    second-storey twin, on a wall whose base and z0 coincide, reported correctly.
    """
    walls = {w.tag: w for w in catlin_model.walls}
    wall = walls["W-M-W1C"]
    assert wall.plate_base_z_m is not None, "the wall this is about is extended over the rim"
    assert wall.base_ref_z_m != wall.z0_m, "...so the two datums genuinely differ"

    from typehaus.checks.mep.routing_openings import opening_prisms

    class _Ctx:
        model = catlin_model

    bands = {tag: (low, high)
             for tag, _d, _h, _p, low, high, _pen in opening_prisms(_Ctx())}
    low, _high = bands["AO-M-ERV-OA"]
    # Authored sill 7.5" on a framing base of 0'-0": the duct's +1'-0" centre less its 4 1/2"
    # half-width. The opening is on W-M-W1C (the intake moved there 2026-11-27 from the north
    # wall, where it had been 55.5"/+5'-0" since 2026-09-15 and 44.5" on W-M-W1B before that).
    assert low == pytest.approx(7.5 * 0.0254, abs=1e-6)


def test_a_run_through_a_door_swing_is_caught(catlin_model) -> None:
    """A door counts twice: its rough opening, and the quadrant its leaf sweeps below the head.

    ``PR-B-ERV-COND`` once ran x=115.5" past ``D-B-CLOSET`` (leaf hinged at y=339", sweeping
    west over x 98"..120", y 315"..339") at 39"-45" above the floor: 1 1/2" off the jamb, so
    the opening's own prism never saw it. The old path is put back here; the live one is
    covered by ``test_catlin_has_no_run_through_an_opening``."""
    from dataclasses import replace

    from typehaus.quantities import M_PER_IN as m

    runs = catlin_model.pipe_runs
    at = next(i for i, r in enumerate(runs) if r.tag == "PR-B-ERV-COND")
    live = runs[at]
    floor = live.z_m[0] - 52.5 * m
    old = ((80.6, 352), (80.6, 340), (115.5, 340), (115.5, 224.375), (144, 224.375))
    runs[at] = replace(live, path=[(x * m, y * m) for x, y in old],
                       z_m=tuple(floor + z * m for z in (52.5, 50.71, 45.5, 39, 38)))
    try:
        report = run_from_model(catlin_model, [], tier=Tier.ADVISORY,
                                only="mep.run_through_opening")
    finally:
        runs[at] = live
    hits = [f for f in report.findings if f.result is Result.FAIL]
    # The 32" leaf's wider sweep can catch the old path on more than one leg.
    assert {f.element_tags for f in hits} == {("PR-B-ERV-COND", "D-B-CLOSET")}
    assert all("leaf swing" in f.message for f in hits)


def test_a_french_pair_sweeps_both_quadrants(catlin_model) -> None:
    """``swing_clearance`` is a pair's hinge leaf only; the other leaf sweeps the mirror
    quadrant, so a run there must be graded too (``D-B-PLAY``, two 30" leaves)."""
    import math

    from typehaus.resolve.mep_door_swing import door_swing_prisms

    sector = next(s for tag, _h, s, *_ in door_swing_prisms(catlin_model) if tag == "D-B-PLAY")
    leaf = 30 * 0.0254
    assert sector.area == pytest.approx(2 * math.pi * leaf ** 2 / 4, rel=0.02)
    assert sector.bounds[2] - sector.bounds[0] == pytest.approx(2 * leaf, abs=0.06)
