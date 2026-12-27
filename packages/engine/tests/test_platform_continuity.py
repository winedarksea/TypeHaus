"""Platform framing leaves no unclad joist band (#43 follow-up).

``stacks_on`` is authored by hand, so it reached only half of catlin's second-storey
walls and the rest stopped a joist depth below the attic — a 12" ring of bare rim board
around the building. The regression that matters is the absence of the gap, not which
tags happen to need the geometric fallback.

The ring this was written to catch had one storey line it could not see: the test opened
with ``if lower.is_foundation: continue``, which excluded the basement-to-main line by
construction — the exact line that was open, ~108 LF of it, from the day the pour stopped
at the bearing seat 13 7/16" below the storey datum. ``extend_walls_to_foundation`` closes
it and the exclusion is gone.

The band is covered if *anything* on the wall line reaches the wall above, not only the
wall below. Catlin's south wall is why: the pour stops at the seat there too, but
``W-B-BRICK`` — a freestanding glazed wythe standing in front of it — runs all the way to
0'-0", so the band is clad and the framed wall above it must not be dragged down behind a
veneer.
"""

from __future__ import annotations

import math

import pytest

from typehaus.quantities import inch
from typehaus.resolve.orientation import storey_outward_sign
from typehaus.resolve.platform import _MAX_BAND_M


def _collinear_overlap(a, b, tol: float) -> bool:
    (ax0, ay0), (ax1, ay1) = a
    dx, dy = ax1 - ax0, ay1 - ay0
    span = math.hypot(dx, dy)
    ux, uy = dx / span, dy / span
    ts = []
    for (px, py) in b:
        ex, ey = px - ax0, py - ay0
        if abs(-uy * ex + ux * ey) > tol:
            return False
        ts.append(ux * ex + uy * ey)
    return min(max(ts), span) - max(min(ts), 0.0) > tol


def test_no_wall_line_leaves_a_bare_band_under_a_clad_wall(catlin_model):
    """Asked of the wall *line*, not of one wall, which is what lets it cover both ends.

    Written the other way round — for each lower wall, is anything above it? — it could only
    see the wall directly beneath, and neither end of catlin's south line has one: the pour
    stops at the bearing seat and it is ``W-B-BRICK``, a freestanding wythe standing in front
    of it, that runs up to meet ``W-M-S1``. Asking instead "does anything on this line reach
    the base of this wall" reads the veneer, the pour and the storey below with one rule.

    Restricted to clad walls, because bare rim board is an *envelope* condition: under an
    interior bearing wall the band is a joist bay over the basement, with no skin on either
    side of it that could be continuous.
    """
    walls = list(catlin_model.walls)
    gaps = []
    for upper in walls:
        if upper.is_foundation:
            continue
        if not any(ly.function == "cladding" for ly in upper.layers):
            continue
        tol = max(upper.thickness_m, 1e-3)
        below = [w.z1_m for w in walls
                 if w is not upper and w.z1_m <= upper.z0_m + 1e-6
                 and _collinear_overlap(upper.axis, w.axis, tol)]
        if not below:
            continue
        band = upper.z0_m - max(below)
        # Anything deeper than the guard is a real void, deliberately not absorbed.
        if 1e-6 < band <= _MAX_BAND_M:
            gaps.append((upper.tag, band))
    assert not gaps, gaps


def test_the_basement_to_main_line_is_clad_over_the_mudsill_and_rim(catlin_model):
    """The bug the exclusion above was hiding, pinned by name.

    The pour tops out at the bearing seat — mudsill + gasket + an 11 7/8" rim below the
    main-floor datum — and every ``W-M-*`` used to start at the datum. ``envelope_layer_
    takeoff`` bills per wall, so the band was a quantity shortfall (~121 SF of cladding, CI,
    WRB and sheathing on 108 LF), not a render artifact.
    """
    dropped = [w for w in catlin_model.walls if w.plate_base_z_m is not None]
    assert dropped, "no wall was extended down to its foundation"
    for wall in dropped:
        # The framing stays on the storey datum; only the skin moves.
        assert wall.plate_base_z_m > wall.z0_m
        assert wall.z0_m - wall.plate_base_z_m >= -_MAX_BAND_M
        assert wall.base_ref_z_m == wall.plate_base_z_m
        # An interior partition has no skin to lap and must not be extended.
        assert any(ly.function == "cladding" for ly in wall.layers), wall.tag

    band = {round((w.plate_base_z_m - w.z0_m) / inch(1).meters, 3) for w in dropped}
    assert band == {13.437}, band


def test_lifted_walls_keep_their_plate_at_the_old_ceiling(catlin_model):
    """The plate never rises above the body, and never sinks a whole storey below it.

    ``plate_top_z_m`` has TWO writers now. ``extend_walls_to_platform`` sets it where it
    lifts a wall through a joist band, and ``partition_top.apply_partition_tops`` sets it on
    every full-height interior partition — stopping the framing 3/4" under the structure
    over it. So ``<=`` rather than ``<``: a partition the second pass RAISED to meet the
    joist soffit (catlin's basement authors 8'-0" in a 8'-0 1/16" storey) takes its body up
    with it and the two end level, which is a wall with no band left, not a broken one.
    """
    lifted = [w for w in catlin_model.walls if w.plate_top_z_m is not None]
    assert lifted, "expected catlin walls to be extended to the platform above"
    for w in lifted:
        assert w.plate_top_z_m <= w.z1_m + 1e-9, w.tag
        assert w.z1_m - w.plate_top_z_m <= inch(24).meters, w.tag


def test_walls_stand_on_the_subfloor_and_bearing_studs_close_the_stack(catlin_model):
    """Decision #110, by hand: 3/4 seat + 1 1/2 sole + 102 7/8 stud + 3 top = 108 1/8".

    The seat is the deck top, the top plate the joist soffit; the authored attic
    ``RAFTER_PLATE`` base (240 3/4") is the author's and is not seated again.
    """
    def studs_in(tag):
        wall = catlin_model.wall(tag)
        return {round((m.z1_m - m.z0_m) / inch(1).meters, 4) for m in wall.members
                if m.child_key.startswith("stud-")}

    for tag, datum in (("W-M-C2", 0.0), ("W-M-E1", 0.0), ("W-S-E1", 120.0)):
        wall = catlin_model.wall(tag)
        assert wall.frame_base_z_m / inch(1).meters == pytest.approx(datum + 0.75), tag
        assert wall.base_ref_z_m / inch(1).meters == pytest.approx(datum), tag
        assert wall.plate_top_z_m / inch(1).meters == pytest.approx(datum + 108.125), tag
        assert 102.875 in studs_in(tag), tag
    assert 103.625 in studs_in("W-M-BAE")  # partition: one top plate, 3/4" under the soffit
    assert catlin_model.wall("W-A-E1").plate_seat_z_m is None

    # An exterior door seats too; only its skin stays cut to the datum.
    from typehaus.resolve.geometry_walls import layer_solids

    entry = next(o for o in catlin_model.openings if o.tag == "D-M-ENTRY")
    wall = catlin_model.wall(entry.host_wall)
    assert wall.base_ref_z_m + entry.sill_m == pytest.approx(wall.frame_base_z_m)

    def sill_tops(function):
        layer = next(ly for ly in wall.layers if ly.function == function)
        return {round(s.z1_m, 6) for s in layer_solids(wall, layer.polygon, [entry],
                                                       layer_name=layer.name)
                if s.z1_m < wall.frame_base_z_m + 1e-6}
    assert round(wall.frame_base_z_m, 6) in sill_tops("structure")
    assert sill_tops("cladding") == {round(wall.base_ref_z_m, 6)}


def test_catlin_exterior_loops_are_authored_counter_clockwise(catlin_model):
    """The mirror fix is load-bearing: catlin's storeys need the flip."""
    plan = catlin_model.plan
    assert storey_outward_sign(plan, "main") == -1.0
    assert storey_outward_sign(plan, "second") == -1.0
