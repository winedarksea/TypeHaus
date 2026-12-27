"""Where the girt wall's blocks, courses and opening frames land, on ``_girt_shell_house``.

Five claims a crew would otherwise find on site: a block is on a stud; a course is carried
end to end; it runs through a facade seam and butts at an L; every rough opening has its own
frame; nothing reaches into the glass. Catlin keeps one smoke test.
"""

from __future__ import annotations

import pytest
from _girt_shell_house import girt_shell
from _helpers import check_context

from typehaus.resolve.framing.furring import course_elevations
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.truss_wall import (
    FLANGE_BEARING,
    GirtFrame,
    truss_girt_bands,
    truss_kind,
)
from typehaus.resolve.geometry import sub, unit

IN = 0.0254
_STOCK_FACE = 3.5 * IN     # a course's height, a post's width, a block's face
#: Every other stud: what bounds a girt's unsupported run.
_BLOCK_SPACING = 32.0 * IN

#: Everything the framing solver emits as a vertical stick on (or beside) the stud module.
_STUDLIKE = ("stud", "king", "jack", "cripple", "corner", "trimmer")
#: And as a member running ALONG the wall: a block on one is on wood wherever it lands.
_HORIZONTAL = ("plate", "raked_plate", "header", "sill", "blocking")


def _girt_walls(model):
    return [w for w in model.walls if truss_kind(model.plan, w.assembly) == "girt"]


def _bands(model, wall):
    """``(inner, outer)`` band names; ``inner`` is None on a one-tier wall."""
    inner, outer = truss_girt_bands(model.plan, wall.assembly)
    return (inner.name if inner is not None else None), outer.name


def _tiers(model, wall):
    """``[(band name, tier)]`` for the tiers this wall actually has, interior → exterior."""
    inner_name, outer_name = _bands(model, wall)
    inner_pair = [(inner_name, "1")] if inner_name is not None else []
    return [*inner_pair, (outer_name, "2")]


def _frame(model, wall) -> GirtFrame:
    inner_name, outer_name = _bands(model, wall)
    resolved = {ly.name: ly for ly in wall.layers if ly.polygon}
    frame = GirtFrame.build(model.plan, wall,
                            resolved.get(inner_name) if inner_name else None,
                            resolved[outer_name], None, (None, None))
    assert frame is not None, wall.tag
    return frame


def _station(member, wall, end: int = 0):
    direction = unit(sub(wall.axis[1], wall.axis[0]))
    point = member.p0 if end == 0 else member.p1
    offset = sub(point, wall.axis[0])
    return offset[0] * direction[0] + offset[1] * direction[1]


def _tier(member) -> str | None:
    from typehaus.resolve.framing.truss_wall import girt_block_tier

    return girt_block_tier(member.child_key)


def _station_of(wall):
    direction = unit(sub(wall.axis[1], wall.axis[0]))

    def station(point):
        offset = sub(point, wall.axis[0])
        return offset[0] * direction[0] + offset[1] * direction[1]

    return station


def _courses(wall, band_name):
    """FIELD course segments of one band, as ``(z0, lo_station, hi_station, member)``.

    The rake nailer carries the same prefix and is deliberately not here: it has an
    elevation per station rather than one, so every consumer below — which pairs the two
    tiers by ``z0_m`` and asks whether a course is on the module — would read it as a
    course at whatever elevation its ``p0`` end happens to be. ``_rakes`` is its reader.
    """
    station = _station_of(wall)
    out = []
    for member in wall.members:
        if not member.child_key.startswith(f"strapping-{band_name}-"):
            continue
        if member.child_key.startswith(f"strapping-{band_name}-rake-"):
            continue
        lo, hi = sorted((station(member.p0), station(member.p1)))
        out.append((member.z0_m, lo, hi, member))
    return sorted(out)


def _raked(wall) -> bool:
    return wall.top_z0_m is not None and wall.top_z1_m is not None \
        and abs(wall.top_z0_m - wall.top_z1_m) > 1e-9


def _indexed(model, wall):
    """``(index, opening)`` as the framer keys them: a bore keeps its number."""
    framed = {o.tag for o in _openings(model, wall)}
    hosted = (o for o in model.openings if o.host_wall == wall.tag)
    return [(i, o) for i, o in enumerate(hosted) if o.tag in framed]


def _z_at(member, fraction: float) -> tuple[float, float]:
    """A member's ``(bottom, top)`` a given fraction along it, raked or not."""
    z0_end = member.z0_m if member.z0_end_m is None else member.z0_end_m
    z1_end = member.z1_m if member.z1_end_m is None else member.z1_end_m
    return (member.z0_m + (z0_end - member.z0_m) * fraction,
            member.z1_m + (z1_end - member.z1_m) * fraction)


def _openings(model, wall):
    """The openings the girt band is framed around (no bore, no blind recess)."""
    from typehaus.resolve.framing.openings import framed_around
    from typehaus.resolve.framing.truss_wall import truss_layer_name

    layer = truss_layer_name(model.plan, wall.assembly)
    return [op for op in model.openings
            if op.host_wall == wall.tag and framed_around(op, wall, layer)]


@pytest.fixture(scope="module")
def shell():
    return girt_shell()[1]


def _stud_laps(model) -> list[tuple[str, float, float]]:
    """``(wall, block station, lap)`` for each field block measured against a real stud.

    A block on a horizontal member, with no stud within 4" at its height, or in the last 6"
    of a band (a corner post of the wall next door) is not measured.
    """
    laps = []
    for wall in _girt_walls(model):
        studs = [(_station(m, wall), m.z0_m, m.z1_m) for m in wall.members
                 if m.category in _STUDLIKE]
        if len(studs) < 4:
            continue
        run = max(station for station, _z0, _z1 in studs)
        spanning = [(_station(m, wall), _station(m, wall, 1), m.z0_m, m.z1_m,
                     (m.z0_m if m.z0_end_m is None else m.z0_end_m) - m.z0_m)
                    for m in wall.members if m.category in _HORIZONTAL and m.p0 != m.p1]
        for block in wall.members:
            if block.category != "truss_block" or _tier(block) != "2":
                continue
            centre = _station(block, wall)
            if centre < 6.0 * IN or centre > run - 6.0 * IN:
                continue
            if any(min(a, b) - 1e-9 <= centre <= max(a, b) + 1e-9
                   and z0 + rise * (centre - a) / (b - a) < block.z1_m - 1e-9
                   and block.z0_m < z1 + rise * (centre - a) / (b - a) - 1e-9
                   for a, b, z0, z1, rise in spanning):
                continue
            at_height = [station for station, z0, z1 in studs
                         if z0 < block.z1_m - 1e-9 and block.z0_m < z1 - 1e-9]
            nearest = min(at_height, key=lambda s, c=centre: abs(s - c), default=None)
            if nearest is None or abs(nearest - centre) > 4.0 * IN:
                continue
            laps.append((wall.tag, centre / IN,
                         min(centre + 1.75 * IN, nearest + 0.75 * IN)
                         - max(centre - 1.75 * IN, nearest - 0.75 * IN)))
    return laps


def test_the_block_lands_on_the_stud_it_is_screwed_to(shell):
    laps = _stud_laps(shell)
    assert len(laps) > 40, "the field of the wall is what this measures"
    assert not [row for row in laps if row[2] < 1.5 * IN - 1e-6]  # the whole stud, every one


def test_the_block_is_three_plies_on_every_other_stud(shell):
    """4 1/2" of block (4" foam + 1/2" gap), 32" apart on the wall's 16" studs."""
    wall = shell.wall("W-U-1")
    field = [m for m in wall.members
             if m.category == "truss_block" and m.child_key.startswith("block-2-0")]
    assert {m.profile for m in field} == {"3-2x4"}
    assert all(cross_section(m.profile).width_m == pytest.approx(4.5 * IN) for m in field)
    studs = {round(_station(m, wall) / IN % 16.0, 3) for m in wall.members
             if m.category == "stud"}
    by_course: dict[float, list[float]] = {}
    for member in field:
        by_course.setdefault(round(member.z0_m, 9), []).append(_station(member, wall) / IN)
    assert len(by_course) > 2
    for stations in by_course.values():
        inner = sorted(stations)[1:-1]  # the end blocks sit where the course was cut
        assert {round(x % 16.0, 3) for x in inner} <= studs
        assert [b - a for a, b in zip(inner, inner[1:], strict=False)] == pytest.approx(
            [32.0] * (len(inner) - 1))


def _beside(model, wall, tier) -> list[tuple[float, float]]:
    """The blocks of the walls in line with ``wall``, on its stations."""
    (ox, oy), (dx, dy) = wall.axis[0], unit(sub(wall.axis[1], wall.axis[0]))
    return [(m.z0_m, _station(m, wall)) for other in _girt_walls(model) if other is not wall
            if all(abs((x - ox) * dy - (y - oy) * dx) < 1e-6 for x, y in other.axis)
            for m in other.members if m.category == "truss_block" and _tier(m) == tier]


def _carriage_faults(model) -> list[tuple[str, str, str]]:
    """Course segments with no block or post to bear on, or running past a module.

    A segment with no block of its own is legal only where both ends are carried: by a jamb
    post it butts, or the band's own edge where a neighbour's course runs through.
    """
    faults = []
    for wall in _girt_walls(model):
        butts = set()
        for opening in _openings(model, wall):
            half = opening.width_m / 2.0
            butts.add(round(opening.center_along_m - half - _STOCK_FACE, 6))
            butts.add(round(opening.center_along_m + half + _STOCK_FACE, 6))
        for band, tier in _tiers(model, wall):
            blocks = [(m.z0_m, _station(m, wall)) for m in wall.members
                      if m.category == "truss_block" and _tier(m) == tier]
            segments = _courses(wall, band)
            carried = butts | {round(min(s[1] for s in segments), 6),
                               round(max(s[2] for s in segments), 6)}
            for z0, lo, hi, member in segments:
                if member.board is not None:  # read whole, on every wall it crosses
                    lo, hi = sorted(_station_of(wall)(end) for end in member.board)
                on_it = sorted(station for z, station in blocks + _beside(model, wall, tier)
                               if abs(z - z0) < 0.5 * IN  # one set down to clear a rake's
                               and lo - 1.9 * IN <= station <= hi + 1.9 * IN)
                key = (wall.tag, member.child_key)
                if not on_it:
                    if not (round(lo, 6) in carried and round(hi, 6) in carried):
                        faults.append((*key, "nothing carries it"))
                    continue
                if max(on_it[0] - lo, hi - on_it[-1]) > _BLOCK_SPACING + 1e-6:
                    faults.append((*key, "an end runs past a module"))
                if any(b - a > _BLOCK_SPACING + _STOCK_FACE + 1e-6
                       for a, b in zip(on_it, on_it[1:], strict=False)):
                    faults.append((*key, "a bay past a module plus a board"))
    return faults


def test_every_course_segment_is_carried(shell):
    assert all(_courses(wall, _bands(shell, wall)[1]) for wall in _girt_walls(shell))
    assert not _carriage_faults(shell)


def test_the_framed_courses_are_the_elevations_the_blocker_reads(shell):
    """``course_elevations`` is the one list; a raked wall frames the LOW end of it."""
    open_free = 0
    for wall in _girt_walls(shell):
        outer = truss_girt_bands(shell.plan, wall.assembly)[1]
        expected = sorted(course_elevations(wall, outer.framing, _STOCK_FACE))
        framed = sorted({round(z, 9) for z, _lo, _hi, _m in _courses(wall, outer.name)})
        assert all(any(abs(z - e) < 1e-9 for e in expected) for z in framed), wall.tag
        if not _openings(shell, wall):
            open_free += 1
            assert framed == pytest.approx(expected[:len(framed)], abs=1e-9), wall.tag
            assert _raked(wall) or len(framed) == len(expected), wall.tag
    assert open_free >= 4


def test_courses_abut_at_a_facade_seam(shell):
    """A girt is ONE stick; the tee is an artifact of where the partition lands inside."""
    for tag, seam_x in (("W-1a", 120.0 * IN), ("W-1b", 120.0 * IN),
                        ("W-3a", 120.0 * IN), ("W-3b", 120.0 * IN)):
        wall, hits = shell.wall(tag), 0
        for z0, _lo, _hi, member in _courses(wall, _bands(shell, wall)[1]):
            ends = sorted((member.p0[0], member.p1[0]), key=lambda x: abs(x - seam_x))
            if abs(ends[0] - seam_x) < 6 * IN:
                hits += 1
                assert ends[0] == pytest.approx(seam_x, abs=0.02 * IN), (tag, z0)
        assert hits, tag


def test_courses_butt_at_an_l_corner(shell):
    """At an L the ``sheathing_through`` wall's course runs to the outer corner and the
    other's butts its back: the two footprints share an edge and never overlap."""
    from shapely.geometry import Polygon

    from typehaus.resolve.framing.footprint import member_footprint

    by_tag = {w.tag: w for w in shell.walls}
    girt_tags = {w.tag for w in _girt_walls(shell)}

    def end_courses(wall, node):
        """``{z0: (footprint, end point)}`` for each course ending at ``node``."""
        out = {}
        for z0, _lo, _hi, member in _courses(wall, _bands(shell, wall)[1]):
            end = min((member.p0, member.p1),
                      key=lambda p: (p[0] - node[0]) ** 2 + (p[1] - node[1]) ** 2)
            if (end[0] - node[0]) ** 2 + (end[1] - node[1]) ** 2 < (12 * IN) ** 2:
                out[round(z0, 6)] = (Polygon(member_footprint(member)[0]), end)
        return out

    checked = 0
    for junction in shell.junctions:
        tags = [item.wall_tag for item in junction.incidents]
        if junction.kind != "l" or not set(tags) <= girt_tags:
            continue
        through = by_tag[junction.sheathing_through]
        butting = by_tag[next(t for t in tags if t != through.tag)]
        run_ends = end_courses(through, junction.point)
        butt_ends = end_courses(butting, junction.point)
        for z0 in run_ends.keys() & butt_ends.keys():
            (run_fp, run_end), (butt_fp, butt_end) = run_ends[z0], butt_ends[z0]
            outer = max(_off(butting, p) for p in butt_fp.exterior.coords)
            inner = min(_off(through, p) for p in run_fp.exterior.coords)
            assert abs(_off(butting, run_end) - outer) < 1e-6, (
                f"{through.tag}@{z0 / IN:.1f}: through course stops short of the corner")
            assert abs(_off(through, butt_end) - inner) < 1e-6, (
                f"{butting.tag}@{z0 / IN:.1f}: butting course is off the through course")
            assert run_fp.intersection(butt_fp).area < 1e-9
            assert run_fp.boundary.intersection(butt_fp.buffer(1e-6)).length > IN
            checked += 1
    assert checked >= 40


def _off(wall, point) -> float:
    """Distance from ``wall``'s axis LINE (not segment) to ``point``."""
    (ax, ay), (bx, by) = wall.axis
    dx, dy = bx - ax, by - ay
    return abs((point[0] - ax) * dy - (point[1] - ay) * dx) / (dx * dx + dy * dy) ** 0.5


def test_every_rough_opening_has_a_jamb_post_in_every_band(shell):
    """Inner face ON the RO edge, in each band, so the flange bears and the reveal is wood."""
    bearing = FLANGE_BEARING.meters
    for wall in _girt_walls(shell):
        for index, opening in _indexed(shell, wall):
            half = opening.width_m / 2.0
            jambs = (opening.center_along_m - half, opening.center_along_m + half)
            for band, _tier_id in _tiers(shell, wall):
                for side, jamb in enumerate(jambs):
                    key = f"strapping-jamb-{band}-{index:03d}-{side}"
                    post = next((m for m in wall.members if m.child_key == key), None)
                    assert post is not None, f"{wall.tag}: no {key}"
                    inward = 1.0 if side == 0 else -1.0
                    face = _station(post, wall) + inward * _STOCK_FACE / 2.0
                    assert abs(face - jamb) <= bearing + 1e-9, (
                        f"{wall.tag} {key}: post face {abs(face - jamb) / IN:.2f}\" from the "
                        "RO edge")


def test_head_and_sill_courses_span_the_rough_opening(shell):
    """Post inner face to post inner face — the RO's own width, in every band."""
    checked = 0
    for wall in _girt_walls(shell):
        for index, opening in _indexed(shell, wall):
            z_sill = wall.base_ref_z_m + opening.sill_m
            z_head = z_sill + opening.height_m
            for band, _tier_id in _tiers(shell, wall):
                # A door's sill course sits a buck's thickness lower: flush buck, level pan.
                drop = 0.375 * IN if opening.kind == "door" else 0.0
                for name, z0 in (("head", z_head), ("sill", z_sill - _STOCK_FACE - drop)):
                    key = f"ladder-{name}-{band}-{index:03d}"
                    piece = next((m for m in wall.members if m.child_key == key), None)
                    if name == "sill" and opening.kind == "door" and opening.sill_m <= 0:
                        # Seated on what the wall stands on: no sill course and no buck sill.
                        assert piece is None and not any(
                            f"-sill-{index:03d}-" in m.child_key
                            or m.child_key == f"buck-sill-{index:03d}" for m in wall.members), key
                        continue
                    assert piece is not None, f"{wall.tag}: no {key}"
                    if name == "sill" and opening.kind == "door":
                        # The end-seated 2x6 sill beam tops out at the rough sill.
                        assert piece.z1_m == pytest.approx(z_sill, abs=1e-9), key
                        assert piece.z1_m - piece.z0_m == pytest.approx(5.5 * IN, abs=1e-9)
                    else:
                        assert piece.z0_m == pytest.approx(z0, abs=1e-9), key
                        assert piece.z1_m - piece.z0_m == pytest.approx(_STOCK_FACE, abs=1e-9)
                    assert piece.length_m == pytest.approx(opening.width_m, abs=1e-9), (
                        f"{wall.tag} {key}: spans {piece.length_m / IN:.1f}\" of a "
                        f"{opening.width_m / IN:.1f}\" RO")
                    checked += 1
    assert checked == 9  # head and sill, less the seated door's sill


def test_the_buck_lines_the_rough_opening_out_to_the_mount_plane(shell):
    """Four sides (three at a seated door), 6" from sheathing face to mount plane."""
    for wall in _girt_walls(shell):
        openings = _openings(shell, wall)
        bucks = [m for m in wall.members
                 if m.category == "buck" and not m.child_key.startswith("buck-fur-")]
        seated = sum(op.kind == "door" and op.sill_m <= 0 for op in openings)  # no sill leg
        assert len(bucks) == 4 * len(openings) - seated, wall.tag
        # A window's sill board runs on in over the rough sill: 1/2" gypsum to 12 1/2".
        sills = [m for m in bucks if m.child_key.startswith("buck-sill-")]
        windows = sum(op.kind == "window" for op in openings)
        assert sum(m.profile == "12x0.375 panel" for m in sills) == windows, wall.tag
        assert all(m.profile == "6x0.375 panel" for m in bucks
                   if m.profile != "12x0.375 panel"), wall.tag


def test_no_girt_member_stands_inside_a_rough_opening(shell):
    """Measured in plan AND elevation: a course above a head laps the opening in plan."""
    from typehaus.resolve.framing.footprint import member_footprint
    from typehaus.resolve.framing.truss_wall import TRUSS_CATEGORIES

    categories = set(TRUSS_CATEGORIES) | {"strapping"}
    intrusions: list[tuple[str, str, float]] = []
    for wall in _girt_walls(shell):
        direction = unit(sub(wall.axis[1], wall.axis[0]))
        for opening in _openings(shell, wall):
            half = opening.width_m / 2.0
            lo, hi = opening.center_along_m - half, opening.center_along_m + half
            z0 = wall.base_ref_z_m + opening.sill_m
            z1 = z0 + opening.height_m
            for member in wall.members:
                if member.category not in categories or member.category == "buck":
                    continue
                ring, _mz0, _mz1 = member_footprint(member)
                stations = [(x - wall.axis[0][0]) * direction[0]
                            + (y - wall.axis[0][1]) * direction[1] for x, y in ring]
                overlap = min(max(stations), hi) - max(min(stations), lo)
                if overlap <= 1e-6:
                    continue
                # A rake nailer's z band is read over the stations that lap the opening.
                near, far = min(stations), max(stations)
                span = far - near
                fractions = [0.0, 1.0] if span <= 1e-9 else [
                    (max(near, lo) - near) / span, (min(far, hi) - near) / span]
                bands = [_z_at(member, f) for f in fractions]
                mz0 = min(b[0] for b in bands)
                mz1 = max(b[1] for b in bands)
                if mz1 <= z0 + 1e-9 or mz0 >= z1 - 1e-9:
                    continue
                intrusions.append((wall.tag, member.child_key, overlap / IN))
    assert not intrusions, f"girt members standing in the glass: {intrusions[:8]}"


def test_the_rebuilt_frame_reads_the_band_the_members_were_placed_on(shell):
    wall = shell.wall("W-U-1")
    frame = _frame(shell, wall)
    course = next(m for m in wall.members
                  if m.child_key.startswith(f"strapping-{_bands(shell, wall)[1]}-"))
    assert frame.station_of(course) == pytest.approx(_station(course, wall), abs=1e-6)
    # Buck: sheathing face to girt face. Block: foam plus the vent gap, on every other stud.
    assert frame.buck_depth / IN == pytest.approx(6.0, abs=1e-6)
    assert (frame.band_in - frame.sheathing_face) / IN == pytest.approx(4.5, abs=1e-6)
    assert (frame.block_thickness["2"] / IN, frame.block_plies["2"]) == (pytest.approx(4.5), 3)
    assert frame.tiers == ("2",)
    assert frame.block_spacing / IN == pytest.approx(32.0, abs=1e-6)


@pytest.mark.parametrize("house", ["shell", pytest.param("catlin", marks=pytest.mark.catlin)])
def test_the_opening_support_check_passes(house, request):
    """The check re-derives from the resolved members that a flange lands on each post."""
    from typehaus.checks.structural.truss_wall import truss_wall_opening_support

    plan = girt_shell()[0] if house == "shell" else request.getfixturevalue("catlin_plan")
    model = girt_shell()[1] if house == "shell" else request.getfixturevalue("catlin_model")
    findings = truss_wall_opening_support(check_context(plan, model, profile=None))
    results = [f.result.value for f in findings]
    assert "pass" in results and "fail" not in results, [f.message for f in findings]


@pytest.mark.catlin
def test_catlins_girt_blocks_are_on_studs_and_every_course_is_carried(catlin_model):
    laps = _stud_laps(catlin_model)
    assert len(laps) > 500
    assert not [row for row in laps if row[2] < 0.75 * IN - 1e-6]
    # Only the end block of a short raked gable stub takes less than the whole stud.
    assert sum(row[2] < 1.5 * IN - 1e-6 for row in laps) <= 16
    assert not _carriage_faults(catlin_model)


@pytest.mark.catlin
def test_catlins_eave_closure_beside_a_lower_gable_owns_the_corner_square(catlin_model_ro):
    by_tag = {w.tag: w for w in catlin_model_ro.walls}
    girt = {w.tag for w in _girt_walls(catlin_model_ro)}
    closures = {s.member.child_key: s.member for s in catlin_model_ro.wall_skin_extensions}
    checked = 0
    for junction in catlin_model_ro.junctions:
        tags = [item.wall_tag for item in junction.incidents]
        if junction.kind != "l" or not set(tags) <= girt:
            continue
        through = by_tag[junction.sheathing_through]
        butting = by_tag[next(t for t in tags if t != through.tag)]
        band = _bands(catlin_model_ro, butting)[1]
        lone = closures.get(f"{butting.tag}-closure-0-{band}")
        if lone is None or f"{through.tag}-closure-0-{band}" in closures:
            continue
        end = min((lone.p0, lone.p1), key=lambda p: (p[0] - junction.point[0]) ** 2
                  + (p[1] - junction.point[1]) ** 2)
        face = max(_off(through, p) for p in next(
            ly for ly in through.layers if ly.name == band).polygon)
        assert abs(_off(through, end) - face) < 1e-6, f"{butting.tag}: closure short"
        checked += 1
    assert checked >= 2, "vacuity guard: W-S-E4 and W-S-W4's eave closures"
