"""The order to open a set in the first time: site, main floor, the rest of the house, what it
stands on. The cover's START HERE list and the PDF's "First look" bookmarks are this one route.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING

from typehaus.emit.draw.view_index import ViewIndex

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

START_HERE = "START HERE"
FIRST_LOOK = "First look"
MAX_STOPS = 12
_FACES = ("elevation.north", "elevation.south", "elevation.east", "elevation.west")


@dataclass(frozen=True)
class Stop:
    """One sheet of the route, opened on the drawing it is there for."""

    number: str
    title: str
    bubble: str = ""


def reading_route(model: ResolvedModel, index: ViewIndex) -> tuple[Stop, ...]:
    """The first :data:`MAX_STOPS` sheets of the route this set prints, each sheet once."""
    stops: dict[str, Stop] = {}
    for view_id in _views(model, index):
        ref = index.ref(view_id)
        if ref is not None and ref.sheet not in stops:
            title = index.titles.get(ref.sheet, "")
            # A sheet of several plans or details opens on the one meant; a pair of elevations
            # opens whole.
            bubble = "" if ref.alone or view_id in _FACES else ref.bubble
            stops[ref.sheet] = Stop(ref.sheet, title, bubble)
    return tuple(stops.values())[:MAX_STOPS]


def _views(model: ResolvedModel, index: ViewIndex) -> Iterator[str]:
    """Every view the route would show, first to last; the end is what a big house loses."""
    def printed(prefix: str) -> list[str]:
        return [view_id for view_id in index.refs if view_id.startswith(prefix)]

    ground = _ground(model, index)
    plans = printed("plan.")
    yield from _known(index, ("site.plan",))
    yield from sorted(plans, key=lambda view_id: view_id != f"plan.{ground}")
    yield from _known(index, ("roof.plan", *_FACES))
    yield from printed("section.")[:1]
    yield from printed("foundation.plan")[:1]
    yield from _nearest(printed("framing."), ground)
    yield from _biggest_roof(model, printed("roof_framing."))
    yield from _nearest(printed("bracing."), ground)
    yield from _known(index, ("schedule.doors", "schedule.windows", "general.energy"))


def _known(index: ViewIndex, view_ids: Iterable[str]) -> list[str]:
    return [view_id for view_id in view_ids if view_id in index.refs]


def _ground(model: ResolvedModel, index: ViewIndex) -> str:
    """The storey elevations are measured from, of those with a floor plan."""
    levels = {s.tag: abs(s.elevation.meters) for s in model.plan.storeys
              if f"plan.{s.tag}" in index.refs}
    return min(levels, key=lambda tag: levels[tag]) if levels else ""


def _nearest(views: list[str], storey: str) -> list[str]:
    """The main floor's, else the first."""
    own = [view_id for view_id in views if view_id.partition(".")[2] == storey]
    return (own or views)[:1]


def _biggest_roof(model: ResolvedModel, views: list[str]) -> list[str]:
    area = {roof.tag: roof.deck_area_m2 or 0.0 for roof in model.roofs}
    return sorted(views, key=lambda view_id: -max(
        (area.get(tag, 0.0) for tag in view_id.partition(".")[2].split("+")), default=0.0))[:1]
