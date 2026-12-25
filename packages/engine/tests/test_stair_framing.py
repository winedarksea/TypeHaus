"""Stair framing regression coverage (raked stringers, split-landing platforms, well
partition, wall bearing, winder turn framing — plans: "stairs aren't framed properly" and
"stair landing & winder support framing").

Guards the U-stair rebuild: no coincident members, split-landing riser budget
(lower treads · landing · landing+riser · upper treads · arrival), raked stringers that
never read as floor-to-floor prisms, a framed well partition, deduplicated landing-platform
joists, and hanger bands that bear at the landing rather than the arrival deck.

Then the support pass: every landing corner is either ledgered onto a host wall or posted
down to the subfloor (this used to be reachable only on concrete), the host is the wall
that actually carries the run rather than whichever was declared first, and the winder turn
is a real frame — newel, two raked carriages, and the header the straight flight springs on.
"""

from __future__ import annotations

import math
import uuid
from dataclasses import replace
from types import SimpleNamespace

import pytest

from typehaus.checks.structural.stairs import stair_riser_uniformity
from typehaus.emit.draw.scene import Polyline
from typehaus.findings import Result
from typehaus.model import (
    Assembly,
    Building,
    FloorOpening,
    FloorSystem,
    FoundationWall,
    FramingSpec,
    JoistSpec,
    Layer,
    LayerFunction,
    Library,
    Material,
    Node,
    PlanModel,
    Project,
    Site,
    Stair,
    Storey,
    Wall,
    degF,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import StructuralRole
from typehaus.quantities import M_PER_IN
from typehaus.resolve import resolve
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.stairs.walkline import intermediate_step_elevations


@pytest.fixture(scope="module")
def basement_stair(catlin_model):
    return next(stair for stair in catlin_model.stairs if stair.tag == "ST-B2M")


@pytest.fixture(scope="module")
def main_stair(catlin_model):
    """ST-M2S: a level U landing springing off a framed deck."""
    return next(stair for stair in catlin_model.stairs if stair.tag == "ST-M2S")


def _subfloor(catlin_model, stair) -> float:
    """The walking surface this flight springs from.

    Never the storey datum where the flight states its own ends, which in catlin is now
    every flight: a storey elevation is the TOP OF JOISTS and the surface underfoot is the
    subfloor plus its finish above that, so the two differ by 15/16" on a plank floor and
    1 1/2" on an oak one. ST-G-SERVICE is the older reason for the same rule — a step-down
    within the garage storey, from the slab at -2'-10" to a threshold at 0'-0", whose base
    is 1'-10" *below* the garage datum (the ICF stem top), so reading the datum here would
    assert its stringers never drop below a plane they start under. ``ResolvedStair``
    carries what the flight actually resolved against.
    """
    if stair.base_elevation_m is not None:
        return stair.base_elevation_m
    storey = catlin_model.plan.storey(stair.storey)
    assert storey is not None
    return storey.elevation.meters


def _landing_zone(stair) -> tuple[float, float]:
    """ST-B2M's landing zone in the run direction: past the lower flight's end, inside the well.

    Derived from the flight, not from the opening's far edge: FO-M-STAIR's north edge moved
    4 7/8" past the landing to bear its trimmer on W-B-N2 (2026-09-23), which the landing
    does not follow. Assumes +y run from the outline's south edge (ST-B2M's start).
    """
    assert stair.run_direction == "y" and not stair.run_reversed
    ys = [point[1] for point in stair.outline]
    lower_treads = (stair.riser_count - 3 + 1) // 2
    return min(ys) + stair.going_depth_m * lower_treads, max(ys)


# ------------------------------------------------------------------ 1. no coincidences
def test_no_two_stair_members_are_coincident(catlin_model):
    """Kills both historical coincidence bugs: the byte-identical step-between-landings /
    landing-upper pair, and the min()-clamped duplicate landing joists."""
    for stair in catlin_model.stairs:
        seen = {}
        for member in stair.members:
            if member.category == "hanger":
                continue  # a ledger is connector geometry, drawn on a flush stringer's own line
            key = (member.p0, member.p1, round(member.z0_m, 6), round(member.z1_m, 6))
            assert key not in seen, (
                f"{stair.tag}: {member.child_key} coincides with {seen[key]}")
            seen[key] = member.child_key


# ----------------------------------------------------------------- 2. U riser budget
def test_u_stair_landings_split_one_riser_apart_inside_the_landing_zone(
        catlin_model, basement_stair):
    stair = basement_stair
    riser = stair.riser_height_m
    subfloor = _subfloor(catlin_model, stair)
    members = {member.child_key: member for member in stair.members}
    lower, upper = members["landing-lower"], members["landing-upper"]
    lower_treads = (stair.riser_count - 3 + 1) // 2
    # A separately finished landing's substrate sits below its walking face.
    assert lower.z1_m + stair.finish_thickness_m == pytest.approx(
        subfloor + riser * (lower_treads + 1))
    assert upper.z1_m - lower.z1_m == pytest.approx(riser)
    zone_lo, zone_hi = _landing_zone(stair)
    for landing in (lower, upper):
        for point in (landing.p0, landing.p1):
            assert zone_lo - 1e-6 <= point[1] <= zone_hi + 1e-6, landing.child_key
    # The step between the landings IS the riser between them — no separate member.
    assert "step-between-landings" not in members
    # Top upper tread ends one riser below the arrival deck.
    arrival = subfloor + riser * stair.riser_count
    top_tread = max((m for m in stair.members if m.child_key.startswith("tread-upper-")),
                    key=lambda m: m.z0_m)
    assert top_tread.z1_m + stair.finish_thickness_m == pytest.approx(arrival - riser)


# ---------------------------------------------------------------- 3. raked stringers
def test_stringers_are_raked_and_never_drop_below_the_subfloor(catlin_model):
    """Every CUT-STRINGER flight. A box carriage is a different member and a different rule.

    ``ST-BW-ENTRY`` went ``carriage="box"`` and then ``carriage="cast"`` on 2026-09-10 —
    four cast concrete tiers on a compacted base — and AN-BW-TIERS says "no stringers" in as
    many words: DCA 6 forbids a stringer bearing on a pad not founded below frost, and the
    tiers are how the north entry avoids one. It therefore resolves no stringer at all,
    which is why it is excluded here rather than exempted from the assertions below.

    **Every exclusion here is EARNED, and the earning is the point.** A cut-stringer flight
    that quietly stopped resolving stringers fails the last assertion; a box flight that
    quietly stopped resolving rims fails its branch; and a CAST flight that resolves no
    treads is the one that would slip through silently, because an empty members tuple looks
    like a stair somebody forgot rather than one somebody poured. So the cast branch asserts
    the treads — which is also what every code rule that grades this flight measures.
    """
    from typehaus.resolve.stairs.winder_support import floating_support

    for stair in catlin_model.stairs:
        if stair.spiral is not None:
            continue  # the kit's column carries it
        # Off a floating finish the carriage bears on the sheet beneath it (C1 E4).
        subfloor = floating_support(catlin_model, catlin_model.plan.by_tag(stair.tag),
                                    _subfloor(catlin_model, stair), stair.members)
        stringers = [m for m in stair.members if m.category == "stringer"]
        carriage = catlin_model.plan.by_tag(stair.tag).carriage
        if carriage == "cast":
            assert not stringers, stair.tag
            assert not [m for m in stair.members if m.category == "landing_framing"]
            treads = [m for m in stair.members if m.category == "tread"]
            assert len(treads) == stair.riser_count - 1, stair.tag
            assert {m.material for m in treads} == {"concrete"}, stair.tag
            continue
        if carriage == "box":
            assert not stringers, stair.tag
            # A box tier carries its treads on rims and joists instead; a flight with
            # neither carriage is a flight held up by nothing.
            assert [m for m in stair.members if m.category == "landing_framing"], stair.tag
            continue
        assert stringers, stair.tag
        for stringer in stringers:
            assert stringer.z0_end_m is not None and stringer.z1_end_m is not None, (
                f"{stair.tag}:{stringer.child_key} is not raked")
            low = min(z for _, z in stringer.elevation_profile)
            # A flight at the edge of a well runs on down to the ledger on its trimmer.
            flight = stringer.child_key.split("-")[1]
            seat = min((m.z1_m for m in stair.members if m.connection == f"stringer-foot:{flight}"
                        and stringer.connection is None), default=subfloor)
            assert low >= min(subfloor, seat) - 1e-6, f"{stair.tag}:{stringer.child_key}"
            # A raked stringer is never a full-height prism over its run.
            span = max(stringer.z1_m, stringer.z1_end_m) - min(stringer.z0_m,
                                                               stringer.z0_end_m)
            rise = stair.riser_height_m * stair.riser_count
            assert (max(stringer.z1_m - stringer.z0_m,
                        stringer.z1_end_m - stringer.z0_end_m) < rise - 1e-6), (
                f"{stair.tag}:{stringer.child_key} reads as a floor-to-floor prism")
            assert span <= rise + 1e-6


def test_lower_flight_stringers_top_out_at_the_landing_bearing(catlin_model,
                                                               basement_stair):
    stair = basement_stair
    subfloor = _subfloor(catlin_model, stair)
    lower_treads = (stair.riser_count - 3 + 1) // 2
    landing_z = subfloor + stair.riser_height_m * (lower_treads + 1)
    # The stringer tops out at the landing's *notch* line — the deck it carries sits on it,
    # dropped by its stock and covering. ST-B2M buys 1" ply and adds 1/2" carpet; the
    # deck and the treads must be dropped by the same total amount or
    # the two risers at the landing differ by the difference. Read off the deck rather than
    # off the authored number: the member is the output this pins.
    deck = next(m for m in stair.members if m.child_key.startswith("landing-lower"))
    stock = deck.z1_m - deck.z0_m
    assert stock == pytest.approx(inch(1).meters)
    held_run = max(math.dist(m.p0, m.p1) for m in stair.members if m.connection is not None
                   and m.child_key.startswith("stringer-lower-"))
    for stringer in (m for m in stair.members
                     if m.child_key.startswith("stringer-lower-")):
        # A free one runs on past the riser board to the face of the board it hangs on.
        slope = (stringer.z1_end_m - stringer.z1_m) / math.dist(stringer.p0, stringer.p1)
        past = max(0.0, math.dist(stringer.p0, stringer.p1) - held_run)
        assert stringer.z1_end_m - slope * past == pytest.approx(
            landing_z - stock - stair.finish_thickness_m)


# ----------------------------------------------------------------- 4. well partition
def test_well_partition_is_framed_between_subfloor_and_arrival(catlin_model,
                                                               basement_stair):
    stair = basement_stair
    subfloor = _subfloor(catlin_model, stair)
    arrival = subfloor + stair.riser_height_m * stair.riser_count
    partition = [m for m in stair.members if m.category == "partition"]
    keys = {m.child_key for m in partition}
    assert "well-partition-plate-bottom" in keys and "well-partition-plate-top" in keys
    studs = [m for m in partition if m.child_key.startswith("well-partition-stud-")]
    assert len(studs) >= 2
    for member in partition:
        assert member.z0_m >= subfloor - 1e-9, member.child_key
        assert member.z1_m <= arrival + 1e-9, member.child_key
    for stud in studs:
        assert stud.p0 == stud.p1 and stud.orient is not None, stud.child_key
    assert "well-partition" not in {m.child_key for m in stair.members}


def _authored_column_at(model, point, underside=None) -> bool:
    """An authored column whose footprint holds ``point`` (and, given ``underside``, rises
    past it): ``bearing.py`` derives no landing post there."""
    for solid in model.solids:
        if solid.category != "column":
            continue
        xs, ys = [p[0] for p in solid.outline], [p[1] for p in solid.outline]
        if (min(xs) - 1e-6 <= point[0] <= max(xs) + 1e-6
                and min(ys) - 1e-6 <= point[1] <= max(ys) + 1e-6
                and (underside is None or solid.z0_m < underside <= solid.z1_m + 1e-6)):
            return True
    return False


def _column_centre(model, point) -> tuple[float, float]:
    """The plan centre of the authored column holding ``point``."""
    for solid in model.solids:
        xs, ys = [p[0] for p in solid.outline], [p[1] for p in solid.outline]
        if (solid.category == "column" and min(xs) - 1e-6 <= point[0] <= max(xs) + 1e-6
                and min(ys) - 1e-6 <= point[1] <= max(ys) + 1e-6):
            return ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)
    raise AssertionError(point)


@pytest.mark.parametrize("tag", ["ST-B2M", "ST-M2S"])
def test_well_partition_runs_to_the_landing_corner_post(catlin_model, tag):
    """The landing end stud stands face-to-face against the corner post; both plates reach it.

    ``tol``: ``bearing.corner_key`` stands the post on a 0.1 mm-rounded point.
    """
    tol = 1e-4
    stair = next(s for s in catlin_model.stairs if s.tag == tag)
    along = 1 if stair.run_direction == "y" else 0
    partition = [m for m in stair.members if m.category == "partition"]
    cross = partition[0].p0[1 - along]
    posts = [m.p0 for m in stair.members if m.child_key.startswith("landing-post-")
             and m.p0[1 - along] == pytest.approx(cross, abs=tol)]
    if not posts:  # an authored column carries the corner (ST-B2M, P-M-STRWELL-SS)
        corners = [p for m in stair.members if m.child_key.startswith("landing-rim-")
                   for p in (m.p0, m.p1) if p[1 - along] == pytest.approx(cross, abs=tol)]
        posts = [_column_centre(catlin_model, p) for p in corners
                 if _authored_column_at(catlin_model, p)]
    studs = [m for m in partition if m.child_key.startswith("well-partition-stud-")
             and m.child_key != "well-partition-stud-head"]
    post = min(posts, key=lambda p: min(abs(p[along] - s.p0[along]) for s in studs))
    end = min(studs, key=lambda s: abs(s.p0[along] - post[along]))
    post_half = cross_section("4x4").width_m / 2.0
    stud_half = cross_section("2x4").width_m / 2.0
    assert abs(post[along] - end.p0[along]) == pytest.approx(post_half + stud_half,
                                                                abs=tol)
    # The end stud's far face, and so the post's face, is the flight's last riser line.
    riser_line = max(m.p1[along] for m in stair.members if m.connection is not None
                     and m.child_key.startswith("stringer-lower-"))  # a free one runs a riser board on
    assert end.p0[along] + stud_half == pytest.approx(riser_line, abs=tol)
    # Both plates run under the end stud to its far face (well_wall may carry one on).
    face = end.p0[along] + math.copysign(stud_half, post[along] - end.p0[along])
    for key in ("well-partition-plate-bottom", "well-partition-plate-top"):
        plate = next(m for m in partition if m.child_key == key)
        near = min((plate.p0[along], plate.p1[along]),
                   key=lambda s: abs(s - post[along]))
        assert abs(near - end.p0[along]) >= abs(face - end.p0[along]) - 1e-6, key
    # No partition member reaches into the post, in plan and height.
    lo, hi = post[along] - post_half, post[along] + post_half
    top = next((m.z1_m for m in stair.members if m.child_key.startswith("landing-post-")
                and m.p0 == post), None)
    for solid in catlin_model.solids:  # an authored column: its own footprint and top
        span, side = [p[along] for p in solid.outline], [p[1 - along] for p in solid.outline]
        if (solid.category == "column" and min(span) - tol <= post[along] <= max(span) + tol
                and min(side) - tol <= post[1 - along] <= max(side) + tol):
            lo, hi, top = min(span), max(span), solid.z1_m
    for member in partition:
        pad = stud_half if member.p0 == member.p1 else 0.0
        m_lo = min(member.p0[along], member.p1[along]) - pad
        m_hi = max(member.p0[along], member.p1[along]) + pad
        clear = m_hi <= lo + tol or m_lo >= hi - tol
        assert clear or (top is not None and member.z0_m >= top - tol), member.child_key


# --------------------------------------------------------------- 5. landing platforms
def test_landing_platforms_have_unique_joists_edge_joists_deck_and_rims(basement_stair):
    stair = basement_stair
    for name in ("lower", "upper"):
        deck = next(m for m in stair.members if m.child_key == f"landing-{name}")
        assert deck.profile.startswith("deck ")
        # The platform's own depth: R311.7.6 floors the authored landing_depth at the
        # flight width, so read it off the deck rather than restating the authored number.
        depth = deck.length_m
        joists = [m for m in stair.members
                  if m.child_key.startswith(f"landing-joist-{name}-")]
        positions = sorted(round(joist.p0[1], 6) for joist in joists)
        assert len(positions) == len(set(positions)), f"duplicate {name} landing joists"
        # The near edge joist stands inside the deck, its face on the edge the head riser
        # board is fastened to; the far one stays centred on its bearing.
        span_lo = min(deck.p0[1], deck.p1[1])
        offsets = [position - span_lo for position in positions]
        # The lower one is the 1 3/4" LVL the flight's stringers hang on.
        assert offsets[0] == pytest.approx(inch(0.875 if name == "lower" else 0.75).meters)
        assert offsets[-1] == pytest.approx(depth)
        spacings = [b - a for a, b in zip(offsets, offsets[1:])]
        assert all(spacing <= inch(16).meters + 1e-9 for spacing in spacings)
        rims = [m for m in stair.members if m.child_key.startswith(f"landing-rim-{name}-")]
        # Two rim lines; the partition one is cut at the well posts' faces (post_cuts.py).
        assert len({round(rim.p0[0], 6) for rim in rims}) == 2
        for rim in rims:
            assert rim.z1_m == pytest.approx(deck.z0_m)  # framing tops at the deck


# ------------------------------------------------------------ 6. wall hangers
def test_basement_lower_hanger_bears_at_the_landing(catlin_model, basement_stair):
    """W-B-CN is framed since decision #112, so the lower flight hangs on a 2x10 ledger
    (concrete hangers: ``test_a_concrete_host_hangs_a_band_that_follows_the_rake``)."""
    stair = basement_stair
    members = {m.child_key: m for m in stair.members}
    lower_hangers = [m for m in stair.members
                     if m.category == "hanger"
                     and "stringer-lower" in m.child_key]
    assert lower_hangers
    for hanger in lower_hangers:
        assert hanger.connection == "framed-wall-ledger:W-B-CN"
        assert hanger.child_key.startswith("ledger-")
        stringer = members[hanger.child_key.removeprefix("ledger-W-B-CN-")]
        assert stringer.connection == hanger.connection
        # The ledger top follows the raked stringer down to the landing substrate (carpet
        # depth below the riser schedule), never ``max(z0, z1)`` of a full prism.
        assert hanger.z1_end_m == pytest.approx(stringer.z1_end_m)
        assert hanger.z1_end_m == pytest.approx(-1.503, abs=0.001)  # 1/4" carpet since 2026-11-01


def test_a_u_split_buys_the_stock_it_states_and_moves_no_riser(basement_stair):
    """``tread_thickness`` on a turned flight: the boards thin, the walking faces do not.

    It was straight-only for as long as only ``straight.py`` applied the drop, which left
    ST-B2M — carpet over cushion on a U-split — unable to say it buys 1" of ply and billing
    1 1/2" of substrate it never orders. Every walking surface in ONE flight shares the
    stock: the treads and both landing decks, or the two risers at a landing differ by the
    amount the deck was not dropped. The winder layout's 1" is ``test_winder_rules.py``'s.
    """
    walking = {"tread", "winder", "landing"}
    stated = [m for m in basement_stair.members if m.category in walking]
    assert stated
    assert {round(m.z1_m - m.z0_m, 6) for m in stated} == {round(inch(1).meters, 6)}
    # The faces are still one design riser apart, springing included — the thing the drop
    # exists to protect. ``arrival_elevation_m`` is the floor the flight was drawn to meet.
    faces = sorted(m.z1_m + basement_stair.finish_thickness_m for m in stated)
    rise = basement_stair.riser_height_m
    for lower, upper in zip(faces, faces[1:], strict=False):
        assert upper - lower == pytest.approx(rise) or upper == pytest.approx(lower)
    assert faces[0] == pytest.approx(basement_stair.base_elevation_m + rise)
    assert faces[-1] == pytest.approx(basement_stair.arrival_elevation_m - rise)


# ------------------------------------------------------------------- 7. cross-sections
def test_stair_profiles_parse_to_explicit_cross_sections():
    hanger = cross_section("hanger")
    assert (hanger.width_m, hanger.depth_m) == (
        pytest.approx(inch(1.5).meters), pytest.approx(inch(8.0).meters))
    tapered = cross_section("tapered tread")
    assert (tapered.width_m, tapered.depth_m) == (
        pytest.approx(inch(1.5).meters), pytest.approx(inch(11.25).meters))
    deck = cross_section("deck 42x1.5")
    assert (deck.width_m, deck.depth_m) == (
        pytest.approx(inch(42).meters), pytest.approx(inch(1.5).meters))
    post = cross_section("4x4")
    assert (post.width_m, post.depth_m) == (
        pytest.approx(inch(3.5).meters), pytest.approx(inch(3.5).meters))


def test_riser_walk_is_continuous_one_riser_steps(catlin_model, basement_stair):
    """Walking the flight bottom-to-top hits every riser exactly once: treads, lower
    landing, upper landing, upper treads, arrival — no 2-riser jump anywhere.

    The walk is measured on the finished faces above each substrate, so the
    first and last risers match the flight's own. ``structural.stair_riser_uniformity``
    makes the same measurement for every stair in the model.
    """
    stair = basement_stair
    subfloor = _subfloor(catlin_model, stair)
    walk = sorted(m.z1_m + stair.finish_thickness_m for m in stair.members
                  if m.category == "tread" or m.child_key in ("landing-lower",
                                                              "landing-upper"))
    arrival = subfloor + stair.riser_height_m * stair.riser_count
    walk.append(arrival)
    previous = subfloor
    for elevation in walk:
        assert elevation - previous == pytest.approx(stair.riser_height_m, abs=1e-6)
        previous = elevation
    assert math.isclose(previous, arrival, abs_tol=1e-9)


# ------------------------------------------------------- 8. landing corner load path
def _connection_endpoints(stair) -> set[tuple[float, float]]:
    """Plan points carried by a wall — either concrete ledger or framed-wall ledger."""
    out: set[tuple[float, float]] = set()
    for member in stair.members:
        if member.connection is None:
            continue
        if member.connection.startswith(("concrete-wall-hanger:", "framed-wall-ledger:")):
            out.update((round(p[0], 4), round(p[1], 4)) for p in (member.p0, member.p1))
    return out


def test_every_landing_platform_corner_is_supported(catlin_model):
    """The one test that would have caught the bug: ST-M2S's landing platforms had real
    framing (deck + joists + rims) resting on nothing, because the whole support pass sat
    inside a foundation-walls-only branch."""
    for stair in catlin_model.stairs:
        rims = [m for m in stair.members if m.child_key.startswith("landing-rim-")
                and not m.child_key.startswith("landing-rim-winder")]
        if not rims:
            continue
        subfloor = _subfloor(catlin_model, stair)
        carried = _connection_endpoints(stair)
        posts = [m for m in stair.members if m.p0 == m.p1 and m.orient is not None]
        for rim in rims:
            underside = rim.z0_m
            for point in (rim.p0, rim.p1):
                key = (round(point[0], 4), round(point[1], 4))
                if key in carried or _authored_column_at(catlin_model, point, underside):
                    continue
                # A post seats on the structural sheet under the walking surface, never on
                # a floating plank laid round it. Its footprint holds the corner: a well
                # post stands under the landing, against the partition's end.
                beneath = [p for p in posts
                           if all(abs(p.p0[i] - point[i])
                                  <= cross_section(p.profile).width_m / 2.0 + 1e-6
                                  for i in (0, 1))
                           and subfloor - inch(1.0).meters <= p.z0_m <= subfloor + 1e-6
                           # A post slotted for the LVL is two pieces, one stick.
                           and max(q.z1_m for q in posts if q.p0 == p.p0) >= underside - 1e-6]
                assert beneath, (
                    f"{stair.tag}: {rim.child_key} corner {key} bears on nothing")


def test_framed_wall_bearing_picks_the_longest_host(main_stair):
    """W-M-C4B overlaps the east stringer by 3 5/8" and is declared first; W-M-C5 carries
    6'-9" of it. First-match-wins picked the 3 5/8" clip.

    ST-M2S turns left, so the east lane is the *lower* flight and the west lane the upper
    one — the two hosts are the same walls either way, since handedness only swaps which
    flight occupies which lane.

    ** THE RIM AND THE STRINGER NOW NAME DIFFERENT SEGMENTS, AND THAT IS THE RULE WORKING.
    ** W-M-C5 split at N-M-PAN1 (y=32'-9") on 2026-08-24 for RM-M-PANTRY. The stringer runs
    the length of the flight and still shares most of it with the SOUTH half, which keeps
    the tag; landing-rim-lower-1 runs y 31'-10 3/8"..34'-10 3/8" and now shares 25 3/8" with
    W-M-C5B against 10 5/8" with W-M-C5, so longest-host correctly re-hosts it, and its ledger
    runs through the split to carry the rim's whole length.
    """
    members = {m.child_key: m for m in main_stair.members}
    # The two skirted wall stringers stand off their walls on a spacer, not a ledger.
    assert members["stringer-lower-2"].connection == "framed-wall-spacer:W-M-C5"
    assert members["landing-rim-lower-1"].connection == "framed-wall-ledger:W-M-C5B"
    assert members["stringer-upper-0"].connection == "framed-wall-spacer:W-M-STRW"
    assert members["landing-rim-upper-0"].connection == "framed-wall-ledger:W-M-STRW"
    # A wall-side rim flush on its host's face is its own ledger: no second board in it.
    assert not any(key.startswith("ledger-") and "landing-" in key for key in members)


def test_framed_hosts_emit_ledger_boards_flush_with_the_wall_face(catlin_model,
                                                                  main_stair):
    """A framed host now carries its stringer/rim on a real ledger board, not an
    annotation alone — but never one drawn on the wall's *centreline* (that would be
    geometry invented inside the stud cavity, the old reason nothing was emitted).
    The board sits flush against the host's face on the member's side: half its own 1.5"
    thickness off that face.

    The face is read from the resolved layer polygons, not from ``axis ± thickness/2``.
    On a wall whose ``alignment`` names a *face* — every exterior wall in this house —
    the axis is not the centre, so the arithmetic version lands mid-wall on one side and
    outside the building on the other. ST-S2A's winder carriage is ledgered on W-S-E1,
    which is exactly such a wall.
    """
    walls = {wall.tag: wall for wall in catlin_model.walls}
    for stair in catlin_model.stairs:
        for member in stair.members:
            if member.category != "hanger":
                continue
            assert member.connection is not None
            if member.child_key.startswith("hanger-winder-"):
                assert member.connection.startswith("winder-box-rim:")
                assert member.material == "steel"
            elif member.child_key.startswith("hanger-"):
                assert member.connection.startswith("concrete-wall-hanger:"), member.child_key
            else:
                assert member.child_key.startswith("ledger-"), member.child_key
                assert member.connection.startswith("framed-wall-ledger:"), member.child_key
                host = walls[member.connection.split(":", 1)[1]]
                (ax, ay), (bx, by) = host.axis
                cross = 0 if abs(bx - ax) < 1e-6 else 1
                depth = [point[cross] for layer in host.depth_layers()
                         for point in layer.polygon]
                near, far = min(depth), max(depth)
                face = far if member.p0[cross] >= (near + far) / 2.0 else near
                assert abs(member.p0[cross] - face) == pytest.approx(
                    inch(0.75).meters), member.child_key
                # And never inside the wall: the board hangs off the face, not in the bays.
                assert not near < member.p0[cross] < far, member.child_key
    # ST-M2S's framed hosts each carry landing framing fastened as its own ledger.
    ledger_hosts = {m.connection.split(":", 1)[1] for m in main_stair.members
                    if m.category == "landing_framing"
                    and (m.connection or "").startswith("framed-wall-ledger:")}
    assert {"W-M-C5B", "W-M-N2", "W-M-STRW"} <= ledger_hosts


def test_skirted_wall_stringers_stand_on_a_spacer_below_the_skirt(catlin_model, main_stair):
    """A skirted stringer is held a flat 2x4 off the studs (notes/stair_skirt_basis.md §6): the
    spacer sits on the stud face, the stringer on the spacer, the skirt in the pocket between,
    and the spacer's top runs a constant 2.671" under the skirt's bottom edge (both boards at
    their true plumb depth)."""
    walls = {wall.tag: wall for wall in catlin_model.walls}
    members = {m.child_key: m for m in main_stair.members}
    spacers = [m for m in main_stair.members if m.child_key.startswith("spacer-")]
    assert {m.child_key for m in spacers} == {"spacer-W-M-C5-stringer-lower-2",
                                             "spacer-W-M-STRW-stringer-upper-0"}
    for spacer in spacers:
        host = walls[spacer.connection.removeprefix("framed-wall-spacer:")]
        stringer = members[spacer.child_key.removeprefix(f"spacer-{host.tag}-")]
        studs = [p[0] for layer in host.depth_layers() if layer.function == "structure"
                 for p in layer.polygon]
        stud_face = max(studs) if spacer.p0[0] > max(studs) else min(studs)
        assert abs(spacer.p0[0] - stud_face) == pytest.approx(inch(0.75).meters)
        assert abs(stringer.p0[0] - stud_face) == pytest.approx(inch(2.25).meters)
        assert spacer.category == "blocking" and spacer.profile == "2x4"
    lower = members["spacer-W-M-C5-stringer-lower-2"]
    # From where the stringer's bottom edge leaves the subfloor under the floating plank to
    # its head.
    assert (lower.p0[1], lower.p1[1]) == pytest.approx((inch(322.040).meters,
                                                         inch(382.375).meters), abs=1e-5)
    assert lower.z0_m == pytest.approx(inch(0.75).meters)
    skirt = members["skirt-lower-right"]
    s0 = skirt.p0[1]
    bottom = [(s, z) for s, z in skirt.elevation_profile if s > 1e-9]
    (sa, za), (sb, zb) = sorted(bottom, key=lambda p: p[1])[:2]
    edge_at = lambda y: za + (zb - za) * (y - s0 - sa) / (sb - sa)  # noqa: E731
    for y, top in ((lower.p0[1], lower.z1_m), (lower.p1[1], lower.z1_end_m)):
        assert edge_at(y) - top == pytest.approx(inch(2.6714).meters, abs=1e-5)


def test_no_stair_member_is_degenerate(catlin_model):
    """A member is a line in plan or a vertical with a real height — never a point with
    no z-extent (the shape a collapsed/clipped carriage would take)."""
    for stair in catlin_model.stairs:
        for member in stair.members:
            if member.p0 != member.p1:
                continue
            assert member.orient is not None, f"{stair.tag}:{member.child_key}"
            assert member.z1_m - member.z0_m > 1e-6, f"{stair.tag}:{member.child_key}"


@pytest.mark.slow
def test_plan_symbols_skip_zero_length_stair_members(catlin_floorplan, catlin_model):
    """A vertical post/newel is a point in plan; drawing it as a polyline emits a
    zero-length A-STAIR entity that reads as a stray tick."""
    for storey in catlin_model.plan.storeys:
        for node in catlin_floorplan(storey.tag).nodes:
            if not isinstance(node, Polyline) or node.layer != "A-STAIR":
                continue
            (x0, y0), (x1, y1) = node.points[0], node.points[-1]
            assert math.hypot(x1 - x0, y1 - y0) > 1e-9, node.tag


# ------------------------------------------- 8b. the 2D plan symbol is surfaces only
#
# `_emit_stairs` draws one polyline per member whose category is in {tread, winder,
# landing}. A half-landing is a deck board + 2x8 joists on a 16" grid + two perimeter rims,
# all categorised "landing" — so that filter alone quietly becomes a framing plan: ~12
# stray A-STAIR polylines per U-stair landing zone, reading as uneven tread marks and a
# split down the middle of each landing.

def _stair_polylines(catlin_model, catlin_floorplan, storey: str, stair_uid: str) -> list:
    """The MEMBER polylines of one stair on one plan — its walking surfaces, nothing else.

    A denylist on ``-direction`` is not enough any more: the symbol also draws its break
    line, its travel line, an arrowhead, a start tick, a well ring and two side edges per
    flight, and every one of them would leak into the counts below. The allowlist is
    "the tag is a member's ``child_key``", which is exactly what these tests are about.
    """
    keys = {member.child_key for stair in catlin_model.stairs if stair.uid == stair_uid
            for member in stair.members}
    return [node for node in catlin_floorplan(storey).nodes
            if isinstance(node, Polyline) and node.layer == "A-STAIR"
            and node.uid == stair_uid and node.tag in keys]


@pytest.mark.parametrize("storey", ["basement", "main"])
def test_a_u_stair_plan_draws_its_surfaces_and_none_of_its_framing(catlin_floorplan, catlin_model,
                                                                    storey):
    """Only walking surfaces reach A-STAIR — never the framing under a landing.

    This was ``len(drawn) == len(surfaces)``, and it cannot be that any more: on the
    basement plan the flight is CUT at the 4'-0" plan cut plane, and on main most of it is
    OCCLUDED by ST-M2S coming up the same well. WHICH surfaces appear is now owned by
    ``test_stair_plan_symbol.py``. The subject here survives untouched: the joists, rims
    and posts under a landing are ``landing_framing``, they belong on a framing plan, and
    drawing them put ~12 stray polylines through every landing zone that read as uneven
    tread marks and a split down the middle.
    """
    stair = next(s for s in catlin_model.stairs if s.tag == "ST-B2M")
    surfaces = [m for m in stair.members if m.category in ("tread", "winder", "landing")]
    framing = [m for m in stair.members
               if m.category == "landing_framing" and m.p0 != m.p1]
    assert framing, "the landing is still framed — the fix is in how it is drawn"

    drawn = {node.tag for node in
             _stair_polylines(catlin_model, catlin_floorplan, storey, stair.uid)}
    assert drawn, storey
    assert drawn <= {m.child_key for m in surfaces}
    # The framing is what used to leak through; name it explicitly so a future filter
    # change that re-admits it fails here rather than on someone's permit set.
    assert not drawn & {m.child_key for m in framing}


def test_a_landing_draws_as_its_outline_not_its_axis(catlin_floorplan, catlin_model):
    """A landing's plan symbol is the platform, not a centreline down the middle of it.

    The deck is a ``deck WxT`` board with an axis and a real width, so a single polyline
    along its axis bisects the platform — one half of the reported "weird splits on
    landings". The rectangle is the axis swept by that width.
    """
    stair = next(s for s in catlin_model.stairs if s.tag == "ST-B2M")
    decks = {m.child_key: m for m in stair.members if m.category == "landing"}
    assert len(decks) == 2  # two half-landings, one riser apart

    # ON MAIN, not basement. ST-B2M's two landing decks sit at -57.9" and -50.5", both
    # ABOVE the basement plan's cut plane at -61.4" — so neither is drawn there any more.
    # Main is the plan ST-B2M arrives at, where both draw whole and unoccluded.
    drawn = {node.tag: node for node in
             _stair_polylines(catlin_model, catlin_floorplan, "main", stair.uid)}
    # ST-B2M runs in y, so the deck's axis is its depth and its board width is across x.
    # (They are close but not equal — 39¾" deep by 42" wide — so an axis-agnostic check
    # would pass on a rectangle drawn the wrong way round.)
    assert stair.run_direction == "y"
    for key, deck in decks.items():
        node = drawn[key]
        assert node.closed and len(node.points) == 4, key
        across = max(p[0] for p in node.points) - min(p[0] for p in node.points)
        along = max(p[1] for p in node.points) - min(p[1] for p in node.points)
        assert across == pytest.approx(
            cross_section(deck.profile).width_m / M_PER_IN, rel=1e-6), key
        assert along == pytest.approx(deck.length_m / M_PER_IN, rel=1e-6), key


def test_tread_marks_along_a_flight_are_evenly_spaced(catlin_floorplan, catlin_model):
    """The complaint was "uneven stair marks". The tread math was never wrong — the
    landing joists sat on a 16" grid that terminated on the flight width (0, 16", 32",
    39¾" for ST-B2M), so a 16/16/7¾ pattern butted against ~11" tread marks. With the
    framing out of the drawing, every gap in a flight is one going.

    Over every storey and every stair now, rather than one flight of one stair on one
    plan: no plan shows both flights of a U-stair any more (that is the point — the near
    one hides the far one), so the question has to be asked of whatever a plan does draw.
    """
    seen = 0
    for storey in (s.tag for s in catlin_model.plan.storeys):
        for stair in catlin_model.stairs:
            drawn = _stair_polylines(catlin_model, catlin_floorplan, storey, stair.uid)
            cross = 0 if stair.run_direction == "y" else 1   # the axis a mark spans
            along = 1 - cross
            flights: dict[str, list[float]] = {}
            for node in drawn:
                if not node.tag.startswith("tread"):
                    continue
                flights.setdefault(node.tag.rsplit("-", 1)[0], []).append(
                    node.points[0][along])
            for flight, marks in flights.items():
                if len(marks) < 2:
                    continue
                seen += 1
                gaps = [b - a for a, b in zip(sorted(marks), sorted(marks)[1:])]
                assert max(gaps) - min(gaps) < 1e-6, (storey, stair.tag, flight, gaps)
                # ...and that one gap is the resolved going, not some other spacing.
                assert gaps[0] == pytest.approx(
                    stair.going_depth_m / M_PER_IN, rel=1e-6), (storey, stair.tag, flight)
    assert seen >= 6, "no plan drew a measurable flight — the symbol drew nothing"


@pytest.mark.parametrize("flight,storey", [("lower", "basement"), ("upper", "main")])
def test_tread_marks_are_flush_with_the_flight_ends(catlin_floorplan, catlin_model, flight, storey):
    """The drawn grid follows physical noses, with their projection at flight boundaries.

    The old symbols drew each board's *centreline*, half a going past its riser — so
    every flight showed a (going - nosing)/2 sliver at the springing and
    (going + nosing)/2 against the landing, framing 10" interiors with 4.5"/5.5" ends.
    The risers were uniform; the drawing said they were not.

    ** EACH FLIGHT AGAINST ITS OWN LANDING, AND ON THE PLAN THAT DRAWS IT. ** ``max(upper)
    == landing-lower's edge`` was passing because of a resolver bug: the upper flight was
    laid out backwards from the LOWER flight's line, so the two only coincided while the
    tread counts were equal (notes/u_stair_split_landing.md). ST-B2M is the stair here
    because it is the one whose lower flight the basement plan draws below the cut and
    whose upper flight and both landings main draws whole.
    """
    stair = next(s for s in catlin_model.stairs if s.tag == "ST-B2M")
    drawn = {node.tag: node for node in
             _stair_polylines(catlin_model, catlin_floorplan, storey, stair.uid)}
    along = 1 if stair.run_direction == "y" else 0
    going = stair.going_depth_m / M_PER_IN
    marks = sorted(node.points[0][along] for tag_, node in drawn.items()
                   if tag_.startswith(f"tread-{flight}-"))
    assert len(marks) >= 2, (flight, storey)
    landing = next(m for m in stair.members if m.child_key == f"landing-{flight}")
    near_edge = landing.p0[along] / M_PER_IN     # the landing's edge toward its flight
    # A head riser's board and carpet stand past its line, against the landing edge or the
    # arrival header (notes/stair_nosing_basis.md).
    board = 0.75 + stair.finish_thickness_m / M_PER_IN
    if flight == "lower":
        springing = min(point[along] for point in stair.outline) / M_PER_IN
        # The first mark sits ON the springing edge and the last one a going before the
        # landing it climbs onto.
        assert min(marks) == pytest.approx(springing - stair.nosing_depth_m / M_PER_IN, abs=1e-6)
        assert max(marks) == pytest.approx(near_edge - board - going - stair.nosing_depth_m / M_PER_IN, abs=1e-6)
    else:
        # The upper flight leaves its own landing's near edge. That first riser face is
        # DRAWN BY THE LANDING RECTANGLE — one line per riser face, one owner per line —
        # so the first mark of its own is one going in from it.
        assert max(marks) == pytest.approx(near_edge + stair.nosing_depth_m / M_PER_IN, abs=1e-6)
        # ...and its arrival nosing is the well ring's own edge, so the last mark is one
        # going short of the deck edge rather than on it.
        arrival = min(point[along] for point in stair.outline) / M_PER_IN
        assert min(marks) == pytest.approx(arrival + board + going + stair.nosing_depth_m / M_PER_IN, abs=1e-6)


# ------------------------------------- 8c. each flight meets the storey edge it arrives at
#
# notes/u_stair_split_landing.md is the hand-worked oracle for both of these.

@pytest.mark.parametrize("tag", ["ST-B2M", "ST-M2S"])
def test_a_u_split_upper_flight_lands_on_the_storey_edge_it_meets(catlin_model, tag):
    """The upper flight's arrival nosing IS the arrival deck's edge — no strip of well left.

    It used to be laid out backwards from the LOWER flight's line, which is the same line
    only while the two carry the same number of treads. ST-M2S carries 7 and 6, so its head
    stopped one going short and left a 10" x 3'-6 3/8" strip of open ``FO-S-STAIR`` at the
    top of the stair. ``code.R311_7_5_1_stair_end_risers`` passed it — it compares
    elevations and never plan position — and ST-B2M (15 risers, 6/6) was clean, which is
    why nothing caught it.
    """
    stair = next(s for s in catlin_model.stairs if s.tag == tag)
    along = 1 if stair.run_direction == "y" else 0
    going = stair.going_depth_m
    upper = sorted((m for m in stair.members
                    if m.child_key.startswith("tread-upper-")),
                   key=lambda m: m.z1_m)
    arrival_edge = min(point[along] for point in stair.outline)
    # The top tread's riser face is one going in from the head riser's face, and that board
    # (and its carpet) stands against the deck edge: the walking line runs the last going
    # out to the stairhead nosing (notes/stair_nosing_basis.md).
    board = 0.75 * 0.0254 + stair.finish_thickness_m
    assert upper[-1].riser_line[0][along] == pytest.approx(arrival_edge + board + going,
                                                           abs=1e-9)


@pytest.mark.parametrize("tag", ["ST-B2M", "ST-M2S"])
def test_paired_landings_share_the_far_edge(catlin_model, tag):
    """The two half-landings stay flush at the far end of their shared well.

    That flushness is what makes the 180° crossing work and what holds the opening budget
    fixed — ``_stair_fits_opening`` still binds on ``landing_depth + going * lower_treads``.
    An odd tread split buys the upper half-landing one going of extra depth; a level
    landing with equal runs gives both halves equal depth.
    """
    stair = next(s for s in catlin_model.stairs if s.tag == tag)
    along = 1 if stair.run_direction == "y" else 0
    decks = {m.child_key: m for m in stair.members if m.category == "landing"}
    lower, upper = decks["landing-lower"], decks["landing-upper"]
    odd = (stair.riser_count - (2 if stair.layout == "u_level_landing" else 3)) % 2
    assert upper.length_m - lower.length_m == pytest.approx(
        stair.going_depth_m * odd, abs=1e-9), stair.tag
    assert min(lower.length_m, upper.length_m) >= inch(36).meters - 1e-9
    # Flush at the far end of the well, however deep either one is.
    assert max(lower.p0[along], lower.p1[along]) == pytest.approx(
        max(upper.p0[along], upper.p1[along]), abs=1e-9)


# ------------------------------------------------------- 9b. dropped tread boards
@pytest.mark.catlin
def test_every_catlin_stair_has_uniform_risers(catlin_model):
    """The built risers, not the design number: ``riser_height_m`` is rise / count and can
    never disagree with itself, so only the generated members can show a stair you cannot
    walk."""
    ctx = SimpleNamespace(model=catlin_model)
    findings = stair_riser_uniformity(ctx)
    assert len(findings) == len(catlin_model.stairs)
    assert all(finding.result is Result.PASS for finding in findings), (
        [finding.message for finding in findings])


def test_every_stair_walks_from_its_source_floor_to_its_destination_floor(catlin_model):
    """A generated member, not the design arithmetic, is the floor-to-floor contract."""
    for stair in catlin_model.stairs:
        source = catlin_model.plan.storey(stair.storey)
        target = catlin_model.plan.storey(stair.to_storey)
        assert source is not None and target is not None
        # A flight's own ends where it states them (ST-G-SERVICE, a step-down within one
        # storey), the storey table where it does not — every flight that rises from one
        # floor to the next.
        springing = (stair.base_elevation_m if stair.base_elevation_m is not None
                     else source.elevation.meters)
        arrival = (stair.arrival_elevation_m if stair.arrival_elevation_m is not None
                   else target.elevation.meters)
        surfaces = intermediate_step_elevations(stair)
        expected = [springing + stair.riser_height_m * step
                    for step in range(1, stair.riser_count)]
        assert surfaces == pytest.approx(expected, abs=1e-6), stair.tag
        assert springing + stair.riser_count * stair.riser_height_m == pytest.approx(
            arrival, abs=1e-6)


def test_a_tread_stacked_on_its_step_elevation_fails_riser_uniformity(catlin_model):
    """The defect ``_notch_z`` fixes, reconstructed: put every board back *on* its step
    elevation instead of dropping it to it, and the first riser grows by the board
    thickness while the last shrinks by the same — 9.03" and 6.03" against
    a 7.5321" design riser.

    Without this the check could be satisfied by a stair with no boards at all.
    """
    def is_walking_surface(member) -> bool:
        if member.category in ("tread", "winder"):
            return True
        return member.child_key in ("landing-lower", "landing-upper")

    stair = next(s for s in catlin_model.stairs if s.tag == "ST-M2S")
    stacked = replace(stair, members=tuple(
        replace(member, z0_m=member.z1_m, z1_m=member.z1_m + inch(1.5).meters)
        if is_walking_surface(member) else member
        for member in stair.members))
    findings = stair_riser_uniformity(SimpleNamespace(model=SimpleNamespace(
        stairs=[stacked])))
    assert [finding.result for finding in findings] == [Result.FAIL]
    assert "R311.7.5.1" in findings[0].message
    assert "9.03" in findings[0].message and "6.03" in findings[0].message


# ------------------------------------------------------------ 10. synthetic bearing
def _stair_plan(*, near_wall_offset=None, near_wall_role=StructuralRole.BEARING,
                **stair_fields) -> PlanModel:
    """A minimal main→second straight stair inside a 20x14 box of framed walls.

    No concrete anywhere, so it exercises exactly the path catlin's ST-M2S takes.
    ``near_wall_offset`` adds a 4.75" partition parallel to (and that far off) the
    y=0 stringer.
    """
    ext = Assembly(tag="EXT", layers=(
        Layer(name="stud", material_ref="wood", thickness=inch(5.5),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
    ))
    part = Assembly(tag="PART", layers=(
        Layer(name="stud", material_ref="wood", thickness=inch(4.75),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x4")),
    ))
    project = Project(
        name="Stair", project_uuid=uuid.UUID("00000000-0000-4000-8000-0000000000a1"),
        site=Site(lat=44.9, lon=-93.2, elevation=ft(830), design_temp_heating=degF(-15),
                  design_temp_cooling=degF(90)), building=Building(name="Stair"))
    main = Storey(uid="STMAIN0001", tag="main", elevation=ft(0), default_ceiling_height=ft(9))
    second = Storey(uid="STSEC00001", tag="second", elevation=ft(9),
                    default_ceiling_height=ft(9))
    nodes = tuple(
        Node(uid=f"N{i:09d}", tag=f"N-{i}", position=position)
        for i, position in enumerate((
            pt(ft(0), ft(0)), pt(ft(20), ft(0)), pt(ft(20), ft(14)), pt(ft(0), ft(14)),
        ), 1))
    walls = tuple(
        Wall(uid=f"W{i:09d}", tag=f"W-{i}", start_node=f"N-{start}", end_node=f"N-{end}",
             assembly="EXT", top=ft(9))
        for i, (start, end) in enumerate(((1, 2), (2, 3), (3, 4), (4, 1)), 1))
    extra: tuple = ()
    if near_wall_offset is not None:
        extra = (
            Node(uid="N000000101", tag="N-101", position=pt(ft(0), -near_wall_offset)),
            Node(uid="N000000102", tag="N-102", position=pt(ft(20), -near_wall_offset)),
            Wall(uid="W000000101", tag="W-NEAR", start_node="N-101", end_node="N-102",
                 assembly="PART", top=ft(9), structural_role=near_wall_role),
        )
    stair = Stair(uid="SR00000001", tag="S-1", floor_opening="FO-1", from_storey="main",
                  to_storey="second", width=ft(3), run_direction="x",
                  start=pt(ft(0), ft(0)), **stair_fields)
    plan = PlanModel(project=project, library=Library(
        materials=(Material(tag="wood", name="Wood", r_per_inch=1.25),),
        assemblies=(ext, part)), storeys=(main, second))
    second_elements = (
        FloorOpening(uid="FO00000001", tag="FO-1", outline=(
            pt(ft(0), ft(0)), pt(ft(14), ft(0)), pt(ft(14), ft(3)), pt(ft(0), ft(3)))),
        FloorSystem(uid="FS00000001", tag="FS-1", joists=JoistSpec(), openings=("FO-1",)),
    )
    return (plan.with_elements("main", (*nodes, *walls, *extra, stair))
                .with_elements("second", second_elements))


def _resolved_stair(plan):
    model, findings = resolve(plan)
    stair = next((s for s in model.stairs if s.tag == "S-1"), None)
    return stair, findings


def test_authored_stair_bearing_refs_promote_a_nonbearing_wall():
    """``bearing_refs`` grants permission it never restricts: W-1 carries the y=0
    stringer geometrically, but its authored role is UNKNOWN until the stair vouches."""
    stair, _ = _resolved_stair(_stair_plan())
    stringer = next(m for m in stair.members if m.child_key == "stringer-0")
    assert stringer.connection is None

    stair, findings = _resolved_stair(_stair_plan(bearing_refs=("W-1",)))
    assert not [f for f in findings if f.check_id == "integrity.stair_bearing"]
    stringer = next(m for m in stair.members if m.child_key == "stringer-0")
    assert stringer.connection == "framed-wall-ledger:W-1"


def test_missing_stair_bearing_ref_is_an_error():
    stair, findings = _resolved_stair(_stair_plan(bearing_refs=("W-NOPE",)))
    assert stair is None
    errors = [f for f in findings if f.check_id == "integrity.stair_bearing"]
    assert len(errors) == 1 and "W-NOPE" in errors[0].message


@pytest.mark.parametrize("fields", [
    {"tread_depth": inch(10), "nosing_depth": inch(0)},
    {"tread_depth": inch(12), "nosing_depth": inch(0.5)},
])
def test_invalid_tread_and_nosing_combinations_are_rejected(fields):
    stair, findings = _resolved_stair(_stair_plan(**fields))
    assert stair is None
    assert any(finding.check_id in {"integrity.stair_geometry", "integrity.stair_nosing"}
               for finding in findings)



def test_a_concrete_host_hangs_a_band_that_follows_the_rake():
    """A stringer beside a pour hangs on a ``concrete-wall-hanger`` band whose top tracks the
    raked stringer top end to end. An 8" pour 4" off the y=0 stringer puts its face on it."""
    plan = _stair_plan()
    concrete = Assembly(tag="CONC8", layers=(Layer(
        name="concrete", material_ref="concrete", thickness=inch(8),
        function=LayerFunction.STRUCTURE),))
    plan = plan.model_copy(update={"library": plan.library.model_copy(update={
        "materials": (*plan.library.materials,
                      Material(tag="concrete", name="Concrete", r_per_inch=0.08)),
        "assemblies": (*plan.library.assemblies, concrete)})})
    pour = (Node(uid="N000000101", tag="N-101", position=pt(ft(0), -inch(4)), open_end=True),
            Node(uid="N000000102", tag="N-102", position=pt(ft(20), -inch(4)), open_end=True),
            FoundationWall(uid="W000000101", tag="W-CONC", start_node="N-101",
                           end_node="N-102", assembly="CONC8", top_elevation=ft(9),
                           bottom_elevation=ft(-1)))
    plan = plan.with_elements("main", (*plan.storey_elements("main"), *pour))
    stair, findings = _resolved_stair(plan)
    assert not [f for f in findings if f.severity.value == "error"]
    members = {m.child_key: m for m in stair.members}
    stringer, band = members["stringer-0"], members["hanger-W-CONC-stringer-0"]
    assert stringer.connection == band.connection == "concrete-wall-hanger:W-CONC"
    assert band.z1_end_m is not None and band.z1_end_m > band.z1_m
    assert (band.z1_m, band.z1_end_m) == pytest.approx((stringer.z1_m, stringer.z1_end_m))


def test_a_wall_four_inches_off_the_stringer_is_not_a_host():
    """Locks the tolerance to the wall's own depth instead of a flat 0.20 m: a 4.75"
    partition reaches 2.375" + a tread board, so it cannot carry a stringer 4" away."""
    stair, _ = _resolved_stair(_stair_plan(near_wall_offset=inch(4)))
    stringer = next(m for m in stair.members if m.child_key == "stringer-0")
    assert stringer.connection is None
    # Two inches away it is within reach, so the rejection is the tolerance, not the wall.
    stair, _ = _resolved_stair(_stair_plan(near_wall_offset=inch(2)))
    stringer = next(m for m in stair.members if m.child_key == "stringer-0")
    assert stringer.connection == "framed-wall-ledger:W-NEAR"


def test_well_wall_past_the_corner_post_is_framed(catlin_model):
    """W-B-WELL runs on past ST-B2M's corner post: ``well_wall`` frames the slot between the
    two posts with a plate pair and a stud under and over the landing rims, at each end."""
    stair = next(s for s in catlin_model.stairs if s.tag == "ST-B2M")
    ext = [m for m in stair.members if m.child_key.startswith("well-partition-ext-")]
    rims = [m for m in stair.members if m.child_key.startswith("landing-rim-")
            and abs(m.p0[0] - ext[0].p0[0]) < 1e-6]
    studs = [m for m in ext if "-stud-" in m.child_key]
    assert sum("-plate-" in m.child_key for m in ext) == 2
    assert len(studs) == 4
    under, over = min(r.z0_m for r in rims), max(r.z1_m for r in rims)
    assert sum(abs(s.z1_m - under) < 1e-6 for s in studs) == 2
    assert sum(s.z0_m >= over - 1e-6 for s in studs) == 2
