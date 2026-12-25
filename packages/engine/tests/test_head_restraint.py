"""What holds a cast column's head (``engineering/head_restraint.py``), each case both ways, on
the box house: sunken_garden_piers.md §4h."""

from __future__ import annotations

import pytest
from _box_plan import box_roof
from _cast_deck_plan import cast_deck, column, context, wall_ties

from typehaus.engineering.head_restraint import _braced_along, head_restraint
from typehaus.model import Beam, KneeBrace, Node, Wall, ft, pt

_DECK = "FS-DECK"


def _held(ctx) -> dict[str, str | None]:
    return {t: head_restraint(ctx, t) for t in ("PT-SW", "PT-SE", "PT-NW", "PT-NE")}


def _floor(**fields) -> tuple:
    """``cast_deck`` with its floor's fields replaced, and its joists' where given."""
    joists = fields.pop("bearing_refs", None)
    *frame, deck = cast_deck(with_guard=False)
    if joists:
        fields["joists"] = deck.joists.model_copy(update={"bearing_refs": joists})
    return (*frame, deck.model_copy(update=fields))


def _wall(tag: str, start: str, x: float, y: float, **fields) -> tuple:
    """A wall from node ``start`` to a new open end; ``start`` "" stands it alone."""
    ends = [Node(uid=f"NX{tag[-1]:0>8}", tag=f"NX-{tag}", position=pt(ft(x), ft(y)), open_end=True)]
    if not start:
        ends.append(Node(uid=f"NY{tag[-1]:0>8}", tag=f"NY-{tag}", position=pt(ft(x), ft(y + 8)),
                         open_end=True))
    return (*ends, Wall(uid=f"WX{tag[-1]:0>8}", tag=tag, start_node=start or f"NY-{tag}",
                        end_node=f"NX-{tag}", assembly="EXT", top=ft(9), **fields))


@pytest.mark.parametrize(("wall", "extra", "held"), [
    ("W-2", (), True),
    ("W-ALONE", _wall("W-ALONE", "", 30.0, 26.0), False),
    ("W-WING", _wall("W-WING", "N-2", 30.0, 0.0), True),
    ("W-GUARD", _wall("W-GUARD", "N-2", 30.0, 0.0, guard=True), False),
])
def test_only_a_wall_the_building_braces_holds_a_beam(wall, extra, held) -> None:
    ends = tuple(Node(uid=f"NB{i:0>8}", tag=f"NB-{i}", position=pt(ft(x), ft(30.0)))
                 for i, x in enumerate((30.0, 60.0)))
    beam = Beam(uid="BMC0000001", tag="BM-C", start_node="NB-0", end_node="NB-1",
                size="5.5x11.875", bearing_refs=(wall, "PT-C"))
    ctx = context(*column("C", 60.0, 30.0), *ends, beam, *extra)
    assert head_restraint(ctx, "PT-C") == (f"BM-C, which lands in {wall}" if held else None)


@pytest.mark.parametrize("service", ["floor", "deck"])
def test_a_platform_on_columns_alone_is_held_only_by_a_path_to_a_wall(service) -> None:
    alone = context(*_floor(service=service))
    assert set(_held(alone).values()) == {None}
    hung = _held(context(*_floor(service=service, bearing_refs=("BM-S", "W-3"))))
    assert hung["PT-SW"] == hung["PT-SE"] == "FS-DECK, which bears on W-3"
    assert hung["PT-NW"] is None  # its beam carries nothing now
    tied = _held(context(*_floor(service=service), *wall_ties()))
    assert set(tied.values()) == {"FS-DECK, tied to W-2"}


def test_a_roof_holds_its_posts_through_the_house_wall_it_bears_on() -> None:
    frame = [e.model_copy(update={"top_elevation": ft(9)}) if isinstance(e, Beam) else e
             for e in cast_deck(with_guard=False)[:-1]]
    porch = box_roof(bearing_refs=("W-3", "BM-S"))
    assert _held(context(*frame, porch))["PT-SW"] == "RF, which bears on W-3"
    alone = box_roof(bearing_refs=("BM-S", "BM-N"))
    assert set(_held(context(*frame, alone)).values()) == {None}


def _brace(tag: str, post: str, x: float, y: float, axis: str, beam: str) -> KneeBrace:
    return KneeBrace(uid=f"KB{tag[-1]:0>8}", tag=tag, position=pt(ft(x), ft(y)), axis=axis,
                     soffit_elevation=ft(6), leg=ft(2), connects=(post, beam))


def test_braces_hold_in_their_own_direction_and_only_the_frame_they_are_on() -> None:
    east_west = _brace("KB-1", "PT-SW", 40.0, 0.0, "x", "BM-S")
    north_south = _brace("KB-2", "PT-NE", 50.0, 8.0, "y", _DECK)
    deck = _floor()
    assert set(_held(context(*deck, east_west)).values()) == {None}
    assert all("knee braces" in how for how in
               _held(context(*deck, east_west, north_south)).values())
    apart = context(*deck, east_west, north_south, *column("FAR", 60.0, 30.0))
    assert head_restraint(apart, "PT-FAR") is None
    # With no floor the beam ties only its own two posts, and only along its run.
    bare = context(*deck[:-1], east_west)
    assert [_braced_along(bare, t, "x") for t in ("PT-SW", "PT-SE", "PT-NE")] == [
        True, True, False]
    assert not _braced_along(bare, "PT-SE", "y")
