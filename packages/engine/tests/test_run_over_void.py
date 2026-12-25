"""``mep.run_over_void`` — a run may not span a floor opening with nothing under it — and
``mep.run_route_efficiency``, on a 20' x 14' box with one opening in its floor.

The opening is x 8'-14', y 0'-9', so its south edge is under the south wall.
"""

from __future__ import annotations

import pytest
from _box_plan import box_floor, box_plan, resolved
from _helpers import recommendations

from typehaus.checks import run_from_model
from typehaus.checks.mep.routing import MIN_SPAN_FT, SIDE_STRAP_REACH_M, VOID_BUFFER_M
from typehaus.checks.registry import Tier, registered
from typehaus.findings import Result
from typehaus.model import (
    ConduitRun,
    DeckLayer,
    FloorOpening,
    FloorOpeningPurpose,
    PipeRun,
    PipeSystem,
    ft,
    inch,
    pt,
)
from typehaus.preferences import MepPreferences
from typehaus.resolve.framing.footprint import member_footprint

_IN = 0.0254
_VOID = (pt(ft(8), ft(0)), pt(ft(14), ft(0)), pt(ft(14), ft(9)), pt(ft(8), ft(9)))


def _conduit(tag: str, *points, z=None) -> ConduitRun:
    z = ft(0, -6) if z is None else z
    return ConduitRun(uid=f"CD{tag:0<8}"[:10], tag=tag, trade_size=inch(0.75),
                      path=tuple(pt(ft(x), ft(y)) for x, y in points),
                      start_elevation=z, end_elevation=z)


def _pipe(tag: str, *points, serves=()) -> PipeRun:
    return PipeRun(uid=f"PR{tag:0<8}"[:10], tag=tag, system=PipeSystem.WATER_COLD,
                   diameter=inch(0.75), path=tuple(pt(ft(x), ft(y)) for x, y in points),
                   elevations=tuple(ft(-4) for _ in points), serves=serves)


def _house(*runs, opening: bool = True):
    elements = [box_floor(openings=("FO",) if opening else (),
                          subfloor=DeckLayer(material_ref="wood", thickness=inch(0.75)))]
    if opening:
        elements.append(FloorOpening(uid="FO00000001", tag="FO", outline=_VOID,
                                     purpose=FloorOpeningPurpose.STAIR))
    return resolved(box_plan(*elements, *runs))


def _findings(model, check_id="mep.run_over_void"):
    report = run_from_model(model, [], tier=Tier.ADVISORY, only=check_id)
    return [f for f in report.findings if f.check_id == check_id]


def _failed(model) -> list:
    return [f for f in _findings(model) if f.result is Result.FAIL]


@pytest.fixture(scope="module")
def house():
    """``CD-CROSS`` spans the opening; the others are each supported or out of the floor."""
    return _house(
        _conduit("CD-CROSS", (4, 5), (18, 5)),
        _conduit("CD-WALL", (4, 0.2), (18, 0.2)),
        _conduit("CD-BELOW", (4, 6), (18, 6), z=ft(-3)),
        _conduit("CD-CLIP", (16, 7), (13.5, 7)),  # 0.4' past the east trimmer's reach
    )


def test_a_run_inside_a_wall_over_the_void_is_supported(house) -> None:
    assert not [f for f in _failed(house) if "CD-WALL" in f.element_tags]


def test_the_checks_are_registered() -> None:
    """A module nobody imports emits nothing, which reads like a clean report."""
    ids = {cid for cid, _ in registered(Tier.ADVISORY)}
    assert {"mep.run_over_void", "mep.run_route_efficiency"} <= ids


def test_only_the_run_across_the_open_void_fails(house) -> None:
    """Six feet of opening, less the 1" buffer and the clamp's reach at each trimmer."""
    [finding] = _failed(house)
    assert finding.element_tags == ("CD-CROSS", "FS-1")
    span = float(finding.message.split(" spans ")[1].split(" ft")[0])
    assert 5.0 < span < 6.0


def test_no_run_is_unknown_and_no_opening_passes() -> None:
    assert [f.result for f in _findings(_house())] == [Result.UNKNOWN]
    [finding] = _findings(_house(_conduit("CD-CROSS", (4, 5), (18, 5)), opening=False))
    assert finding.result is Result.PASS and "deck void" in finding.message


def test_a_run_lying_on_the_deck_is_graded_and_one_a_room_up_is_not() -> None:
    assert _failed(_house(_conduit("CD-ON", (4, 5), (18, 5), z=ft(0, 6))))
    assert not _failed(_house(_conduit("CD-UP", (4, 5), (18, 5), z=ft(3))))


def test_a_run_along_the_trimmer_line_is_not_a_span() -> None:
    assert not _failed(_house(_conduit("CD-EDGE", (14, 0), (14, 9))))
    assert pytest.approx(_IN) == VOID_BUFFER_M


def test_a_run_beside_a_face_is_clamped_to_it_and_one_away_is_not(house) -> None:
    """The reach is measured from the run's outside surface to the trimmer's face."""
    floor = house.floors[0]
    faces = [max(x for x, _ in member_footprint(m)[0]) for m in floor.members
             if m.category == "trimmer"]
    face = max(x for x in faces if x < 3.0)  # the west trimmer pack's face in the void
    radius = 0.92 / 2 * _IN  # 3/4" EMT
    for gap, fails in ((0.8, False), (1.5, True)):  # both past the buffer
        x = (face + radius + gap * _IN) / 0.3048
        assert bool(_failed(_house(_conduit("CD-SIDE", (x, 2), (x, 7))))) is fails, gap
    assert pytest.approx(_IN) == SIDE_STRAP_REACH_M


def test_a_short_nick_is_below_the_reporting_floor(house) -> None:
    assert not [f for f in _failed(house) if "CD-CLIP" in f.element_tags]
    assert 0 < MIN_SPAN_FT < 1.0


# --- mep.run_route_efficiency ---------------------------------------------------------


def test_a_detour_is_recommended_against_and_a_trunk_is_not_a_route() -> None:
    """A trunk (three or more terminals) is a tree flattened into one polyline."""
    detour = ((1, 1), (1, 12), (6, 12), (6, 1))
    model = _house(_pipe("PR-DIRECT", (1, 2), (19, 2), (19, 6)), _pipe("PR-DETOUR", *detour),
                   _pipe("PR-TRUNK", *[(x + 9, y) for x, y in detour],
                         serves=("A", "B", "C")),
                   _pipe("PR-STUB", (3, 3), (3, 9), (4, 9), (4, 3)), opening=False)
    findings = _findings(model, "mep.run_route_efficiency")
    named = {tag for f in recommendations(findings) for tag in f.element_tags}
    assert named == {"PR-DETOUR"}
    assert [f for f in findings if f.result is Result.PASS] or named
    assert MepPreferences().max_run_developed_over_straight == 2.5


# --- the reference house --------------------------------------------------------------


@pytest.mark.catlin
def test_catlin_has_no_run_spanning_a_void_or_taking_a_detour(catlin_model_ro) -> None:
    findings = _findings(catlin_model_ro)
    assert [f.result for f in findings] == [Result.PASS], [f.message for f in findings]
    routes = _findings(catlin_model_ro, "mep.run_route_efficiency")
    assert [f for f in routes if f.result is Result.PASS] and not recommendations(routes)
