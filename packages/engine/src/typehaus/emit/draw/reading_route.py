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
    group: str = ""   #: the cover's heading over it


#: View family -> the group of the cover's list it belongs to.
_GROUPS = {**dict.fromkeys(("site", "plan", "roof"), "Site and plans"),
           **dict.fromkeys(("elevation", "section"), "Elevations and sections"),
           **dict.fromkeys(("foundation", "framing", "roof_framing", "bracing"), "Structure"),
           "schedule": "Openings", "general": "Energy"}


def reading_route(model: ResolvedModel, index: ViewIndex) -> tuple[Stop, ...]:
    """The route in this set, each sheet once; past :data:`MAX_STOPS` the sheets that matter
    least to a first reading give way."""
    stops: dict[str, tuple[int, Stop]] = {}
    for view_id, gives in _views(model, index):
        ref = index.ref(view_id)
        if ref is None:
            continue
        # A sheet of several plans or details opens on the one meant; a pair of elevations
        # opens whole.
        bubble = "" if ref.alone or view_id in _FACES else ref.bubble
        first = Stop(ref.sheet, index.titles.get(ref.sheet, ""), bubble,
                     _GROUPS[view_id.partition(".")[0]])
        kept, stop = stops.get(ref.sheet, (gives, first))
        stops[ref.sheet] = (min(kept, gives), stop)
    order = list(stops)
    going = sorted(order, key=lambda sheet: (-stops[sheet][0], -order.index(sheet)))
    dropped = set(going[:max(0, len(order) - MAX_STOPS)])
    return tuple(stop for sheet, (_gives, stop) in stops.items() if sheet not in dropped)


#: What gives way, last to first. A plan checker and a framer each need the ``_KEEP`` sheets.
_KEEP, _FLOOR_FRAMING, _STOREY, _FACE, _ROOF, _ENERGY, _MINOR_PLAN = range(7)


def _views(model: ResolvedModel, index: ViewIndex) -> Iterator[tuple[str, int]]:
    """Every view the route would show, first to last, and how soon its sheet gives way."""
    def printed(prefix: str) -> list[str]:
        return [view_id for view_id in index.refs if view_id.startswith(prefix)]

    ground = _ground(model, index)
    yield "site.plan", _KEEP
    if ground:
        yield f"plan.{ground}", _KEEP
    yield from _other_plans(model, index, ground)
    yield "roof.plan", _ROOF
    faces = _known(index, _FACES)
    yield from ((view_id, _FACE if n else _KEEP) for n, view_id in enumerate(faces))
    yield from ((view_id, _KEEP) for view_id in (
        *[*printed("section.cross"), *printed("section.")][:1], *printed("foundation.plan")[:1]))
    yield from ((view_id, _FLOOR_FRAMING) for view_id in _nearest(printed("framing."), ground))
    yield from ((view_id, _KEEP) for view_id in (
        *_biggest_roof(model, printed("roof_framing.")), *_nearest(printed("bracing."), ground),
        "schedule.doors", "schedule.windows"))
    yield "general.energy", _ENERGY


def _other_plans(model: ResolvedModel, index: ViewIndex, ground: str,
                 ) -> Iterator[tuple[str, int]]:
    """One plan a storey. An unheated storey, and the smallest past three, give way first; a
    part of a storey on a sheet of its own (a garage) is not on the route."""
    heated = {s.tag: sum(r.area_m2 for r in model.rooms if r.storey == s.tag and r.conditioned)
              for s in model.plan.storeys if s.tag != ground and f"plan.{s.tag}" in index.refs}
    main = sorted((tag for tag in heated if heated[tag] > 0.0), key=lambda tag: -heated[tag])[:2]
    for view_id in index.refs:
        head, _, tag = view_id.partition(".")
        if head == "plan" and tag in heated:
            yield view_id, _STOREY if tag in main else _MINOR_PLAN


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
    area = {roof.tag: roof.deck_area_m2 or roof.surface_area_m2 for roof in model.roofs}
    return sorted(views, key=lambda view_id: -max(
        (area.get(tag, 0.0) for tag in view_id.partition(".")[2].split("+")), default=0.0))[:1]
