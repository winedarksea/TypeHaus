"""Where a hole really is in a stud, against ``notes/framing_bore_limits.md`` §17."""

from __future__ import annotations

import math
from dataclasses import replace
from types import SimpleNamespace

import pytest

from typehaus.checks.mep.wall_field import WallField
from typehaus.quantities import M_PER_IN as IN
from typehaus.resolve.mep_bore_geometry import leg_crossings
from typehaus.resolve.mep_bores import stud_bore, stud_cut
from typehaus.resolve.model import FramedMember

R = 0.4375


def _stud(profile="2x4", centre=(0.0, 0.0), orient=(1.0, 0.0),
          category="stud") -> FramedMember:
    at = (centre[0] * IN, centre[1] * IN)
    return FramedMember("w", "stud-000", category, profile, at, at, 0.0, 90 * IN, 90 * IN,
                        orient=orient)


def _cut(a, b, za=40.0, zb=40.0, stud=None, radius=R, others=()):
    wall = SimpleNamespace(members=[stud or _stud(), *others], z1_m=96 * IN,
                           axis=[(-1.0, 0.0), (1.0, 0.0)])
    cuts = leg_crossings(wall, (a[0] * IN, a[1] * IN), (b[0] * IN, b[1] * IN),
                         za * IN, zb * IN, radius * IN)
    return cuts[0] if cuts else None


@pytest.mark.parametrize(("profile", "bearing", "off", "ok", "edge"), [
    ("2x4", False, 0.0, True, "1.312"), ("2x4", False, 0.6, True, "0.71"),
    ("2x4", False, 0.75, False, "leaves 0.56"), ("2x6", True, 1.75, False, "leaves 0.56"),
    ("2x4", False, 2.0, False, '0.19" deep notch')])
def test_the_edge_is_measured_where_the_run_crosses(profile, bearing, off, ok, edge) -> None:
    for sign in (1, -1):
        cut = _cut((-8, sign * off), (8, sign * off), stud=_stud(profile))
        verdict = stud_cut(cut, bearing=bearing)
        assert verdict.ok is ok and edge in verdict.basis, verdict.basis
        assert ("P2603.2.1" in verdict.basis) is (off == 0.6)


@pytest.mark.parametrize(("off", "ok", "edge"), [(0.0, True, 0.812), (0.25, False, 0.562)])
def test_a_run_at_an_angle_loses_what_the_angle_takes(off, ok, edge) -> None:
    dy = 8 * math.tan(math.radians(30))
    cut = _cut((-8, off - dy), (8, off + dy))
    assert 1.75 - cut.crossing.offset_in - R == pytest.approx(edge, abs=0.001)
    assert stud_cut(cut, bearing=False).ok is ok


def test_a_run_across_the_wall_or_up_inside_a_stud_is_not_a_bore() -> None:
    across = _cut((0, -8), (0, 8))
    assert across.crossing.manner == "face" and stud_cut(across, bearing=False).ok is False
    clipped = _cut((0.75 + R - 0.3, -8), (0.75 + R - 0.3, 8))
    assert stud_cut(clipped, bearing=False).ok is False
    riser = _cut((0, 0), (0, 0), 20, 42)
    assert riser.crossing.manner == "length" and stud_cut(riser, bearing=False).ok is False
    hop = _cut((0, 0), (0, 0), 40, 41)
    assert hop.crossing.manner == "bore" and stud_cut(hop, bearing=False).ok is True


def test_a_touch_is_not_a_cut_and_a_staggered_stud_is_read_from_its_own_centre() -> None:
    row = _stud(centre=(0, 2.0))  # the other row, 2" over: its near face is at 0.25"
    assert stud_cut(_cut((-8, 0), (8, 0), stud=row), bearing=False).ok is False
    assert stud_cut(_cut((-8, -0.1), (8, -0.1), stud=row), bearing=False).ok is True


@pytest.mark.parametrize(("radius", "off", "ok", "deep"), [
    (R, 2.0, True, 0.1875), (0.95, 2.0, True, 0.70), (0.95, 1.0, False, 1.70)])
def test_a_cut_from_a_staggered_studs_inner_edge_is_a_notch(radius, off, ok, deep) -> None:
    """R602.6 lets a nonbearing stud lose 40% (1.40" of 3.50") to a notch, and a bearing one
    25%. With no second row the same pipe stands out of the framing, and that never passes."""
    row, line = _stud(centre=(0, off)), (0.0, 0.0)
    other = _stud(centre=(16, 0))
    cut = _cut((-8, line[0]), (8, line[1]), stud=row, radius=radius, others=[other])
    verdict = stud_cut(cut, bearing=False)
    assert verdict.ok is ok and verdict.actual_in == pytest.approx(deep)
    assert stud_cut(cut, bearing=True).ok is (deep <= 0.875)
    alone = _cut((-8, 0), (8, 0), stud=row, radius=radius)
    assert stud_cut(alone, bearing=False).ok is False


def test_an_angled_notch_is_as_deep_as_the_cut_reaches() -> None:
    """At 40 degrees, 2" off one row: 1.75 - (2 - 0.629 - 0.571) = 0.950", over a bearing
    stud's 0.875" and under a nonbearing one's 1.40"."""
    dy = 8 * math.tan(math.radians(40))
    for sign in (1, -1):
        cut = _cut((-8, -sign * dy), (8, sign * dy), stud=_stud(centre=(0, 2.0)),
                   others=[_stud(centre=(16, 0))])
        verdict = stud_cut(cut, bearing=True)
        assert cut.crossing.in_band and verdict.actual_in == pytest.approx(0.950, abs=0.001)
        assert verdict.ok is False and stud_cut(cut, bearing=False).ok is True


def test_a_deeper_jack_elsewhere_does_not_thicken_a_single_row_wall() -> None:
    """A pipe on the 2x4s' face stands half out of the wall, whatever a door's jacks are."""
    jack = _stud("2x6", centre=(48, 0), category="jack")
    for off in (1.75, -1.75):
        verdict = stud_cut(_cut((-8, off), (8, off), others=[jack]), bearing=True)
        assert verdict.ok is False and "standing out of the framing" in verdict.basis


def test_an_offset_nobody_can_measure_is_unknown_never_a_pass() -> None:
    cut = _cut((-8, 0.75), (8, 0.75), stud=_stud(orient=None))
    assert cut.crossing is None
    assert WallField.stud(SimpleNamespace(roles={}), "W", cut).ok is None
    assert stud_bore("2x4", 0.875, bearing=False, offset_in=None).ok is None


def test_the_worst_cut_is_the_one_furthest_over_its_own_limit() -> None:
    """An edge short by an inch outranks a hole 0.1" too big, whichever unit it is said in."""
    edge = stud_cut(_cut((-8, 1.4), (8, 1.4)), bearing=False)
    big = stud_bore("2x4", 2.2, bearing=False)
    assert edge.margin_in == pytest.approx(1.75 - 1.4 - R - 0.625)
    assert big.margin_in == pytest.approx(-0.1) and edge.margin_in < big.margin_in
    assert replace(big, margin_in=None).margin_in is None
