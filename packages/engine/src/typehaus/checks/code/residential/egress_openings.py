"""R310.1's openings one by one: the way out of each place that needs one, its clear size and
whose figure that is, and the habitable attic's own rule.

A window type with no product may still state a maker's published clear size. The frame that
size takes off, applied to the house's other windows of that operation with no size of their
own, says how far they would open: an estimate, which can show a window short and never passes
one."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from typehaus.checks.code.residential._common import (
    _fail,
    _na,
    _pass,
    _rooms_by_storey,
    _storey_is_below_grade,
    _unknown,
    _wall_is_exterior,
    _window_type,
    basement_rooms_needing_escape,
    opens,
)
from typehaus.checks.code.residential.egress import (
    _MIN_EGRESS_HEIGHT,
    _MIN_EGRESS_WIDTH,
    GRADE_AREA_SF,
    egress_window_rooms,
    is_escape_opening,
    min_escape_area_sf,
)
from typehaus.checks.code.residential.egress_storey import storey_escape
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import WindowOperation
from typehaus.resolve.model_window_seat import window_frame_dimensions

_SF_PER_M2 = 10.7639

PUBLISHED, ESTIMATED, NOT_STATED = "published", "estimated", "not stated"


@dataclass(frozen=True)
class EscapeOpening:
    """One opening a place's way out rests on."""

    tag: str
    place: str                              #: the sleeping room, else the storey
    clear: tuple[float, float] | None = None
    basis: str = PUBLISHED                  #: a door is its own clear size
    short: tuple[str, ...] = ()             #: what R310.2.1 it misses, in its own figures
    like: str = ""                          #: the window whose published size an estimate uses

    @property
    def good(self) -> bool:
        return self.basis == PUBLISHED and not self.short


def published_clear_m(opening, spec) -> tuple[float, float] | None:
    """The maker's published clear opening (R310.2.1), never a nominal size."""
    frame = window_frame_dimensions(opening)
    sizes = []
    for index, axis in enumerate(("width", "height")):
        exact = getattr(spec, f"net_clear_{axis}", None)
        deduction = getattr(spec, f"net_clear_{axis}_deduction", None)
        if exact is not None:
            sizes.append(exact.meters)
        elif deduction is not None and frame is not None:
            sizes.append(frame[index] - deduction.meters)
        else:
            return None
    return sizes[0], sizes[1]


def shortfalls(width_m: float, height_m: float, area_min_sf: float) -> tuple[str, ...]:
    at_grade = " at grade" if area_min_sf == GRADE_AREA_SF else ""
    return tuple(text for text, short in (
        ("20\" wide", width_m < _MIN_EGRESS_WIDTH.meters - 1e-6),
        ("24\" high", height_m < _MIN_EGRESS_HEIGHT.meters - 1e-6),
        (f"{area_min_sf:.1f} SF{at_grade}", width_m * height_m * _SF_PER_M2 < area_min_sf - 1e-6),
    ) if short)


def _likeness(ctx: CheckContext) -> dict[WindowOperation, tuple[str, float, float]]:
    """By operation, the least frame a published size takes off, and the window it is from."""
    out: dict[WindowOperation, tuple[str, float, float]] = {}
    for opening in ctx.model.openings:
        spec = _window_type(ctx, opening)
        if spec is None or spec.product_ref or None in (spec.net_clear_width,
                                                        spec.net_clear_height):
            continue
        frame, clear = window_frame_dimensions(opening), published_clear_m(opening, spec)
        if frame is None or clear is None:
            continue
        off = (frame[0] - clear[0], frame[1] - clear[1])
        if spec.operation not in out or off < out[spec.operation][1:]:
            out[spec.operation] = (opening.tag, *off)
    return out


def _read(ctx: CheckContext, likeness, opening, place: str) -> EscapeOpening:
    if opening.is_door:
        return EscapeOpening(opening.tag, place)
    area_sf = min_escape_area_sf(ctx, opening)
    spec = _window_type(ctx, opening)
    if spec is None:   # a bare wall opening: all of it is clear
        return EscapeOpening(opening.tag, place, (opening.width_m, opening.height_m))
    if (clear := published_clear_m(opening, spec)) is not None:
        return EscapeOpening(opening.tag, place, clear, short=shortfalls(*clear, area_sf))
    frame, found = window_frame_dimensions(opening), likeness.get(spec.operation)
    if frame is None or found is None or spec.product_ref:
        return EscapeOpening(opening.tag, place, basis=NOT_STATED)
    like, off_w, off_h = found
    clear = (frame[0] - off_w, frame[1] - off_h)
    return EscapeOpening(opening.tag, place, clear, ESTIMATED, shortfalls(*clear, area_sf), like)


def escape_openings(ctx: CheckContext) -> dict[str, EscapeOpening]:
    """Every opening R310.1 relies on. A place with one that is shown to pass relies on those
    alone; with none, on each that could be."""
    likeness, places = _likeness(ctx), {}
    by_tag = {opening.tag: opening for opening in ctx.model.openings}
    for tag, room in egress_window_rooms(ctx).items():
        places.setdefault(room, []).append(_read(ctx, likeness, by_tag[tag], room))
    rooms = _rooms_by_storey(ctx)
    for storey in ctx.plan.storeys:
        if basement_rooms_needing_escape(ctx, storey) and _storey_is_below_grade(ctx, storey):
            found, _notes = storey_escape(ctx, storey, rooms)
            if found is not None:
                places[storey.tag] = [_read(ctx, likeness, found, storey.tag)]
    for attic in habitable_attics(ctx):
        places[attic] = [_read(ctx, likeness, opening, attic)
                         for opening in _attic_openings(ctx, attic)]
    out: dict[str, EscapeOpening] = {}
    for found in places.values():
        for reading in [r for r in found if r.good] or found:
            out.setdefault(reading.tag, reading)
    return out


def shown_to_pass(ctx: CheckContext, opening) -> bool:
    """Its own published size, or a bare opening's, meets R310.2.1's sizes."""
    return _read(ctx, {}, opening, "").good


def too_small(ctx: CheckContext, tags: Iterable[str]) -> list[EscapeOpening]:
    """Those of ``tags`` an estimate shows short, where no published size carries the place."""
    if not _likeness(ctx):   # no published size to estimate by
        return []
    readings = escape_openings(ctx)
    found = [readings[tag] for tag in tags if tag in readings]
    return found if found and all(r.basis == ESTIMATED and r.short for r in found) else []


def shortfall_words(reading: EscapeOpening) -> str:
    width, height = reading.clear or (0.0, 0.0)
    return (f'{reading.tag} would open about {width / .0254:.1f}" x {height / .0254:.1f}" by '
            f"{reading.like}'s published size, short of {' and '.join(reading.short)}")


# --- habitable attics -------------------------------------------------------------------


def habitable_attics(ctx: CheckContext) -> list[str]:
    """The attics with a habitable room in them: over every storey with a braced wall line, and
    no storey themselves by R325.6."""
    from typehaus.checks.structural.bracing_eval import braced_storeys
    from typehaus.checks.structural.habitable_attic import habitable_attic_storeys

    out = []
    for building in dict.fromkeys(storey.building for storey in ctx.plan.storeys):
        braced = braced_storeys(ctx.model, building)
        out += habitable_attic_storeys(ctx.model, building, braced[-1] if braced else None)
    return out


def _outside_doors_and_windows(ctx: CheckContext, attic: str) -> list:
    rooms = _rooms_by_storey(ctx)
    return [opening for opening in ctx.model.openings
            if (opening.is_door or opening.type_ref is not None)
            and (wall := ctx.model.wall(opening.host_wall)) is not None
            and wall.storey == attic and _wall_is_exterior(ctx, wall, rooms)]


def _attic_openings(ctx: CheckContext, attic: str) -> list:
    """Its outside doors, and its windows that open and meet R310.2.1 at the size at hand."""
    return [opening for opening in _outside_doors_and_windows(ctx, attic)
            if opening.is_door or is_escape_opening(ctx, opening)]


@check(Tier.CODE, "code.R310_1_attic_egress")
def attic_egress(ctx: CheckContext) -> list[Finding]:
    """R310.1: a habitable attic needs an escape opening of its own.

    The 2018 IRC names habitable attics, and Minn. R. 1309.0310 keeps them (both read)."""
    cid, code = "code.R310_1_attic_egress", "R310.1"
    attics = habitable_attics(ctx)
    if not attics:
        return [_na(cid, "no attic of this house has a habitable room in it", (), code)]
    out = []
    for attic in attics:
        found = sorted(opening.tag for opening in _attic_openings(ctx, attic))
        if small := too_small(ctx, found):
            out.append(_unknown(cid, f"habitable attic {attic}: no window's clear opening is "
                                "stated, and " + "; ".join(map(shortfall_words, small)),
                                (attic, *found), "R310.2.1"))
        elif found:
            out.append(_pass(cid, f"habitable attic {attic} escapes through {', '.join(found)}",
                             code))
        elif untyped := sorted(opening.tag for opening in _outside_doors_and_windows(ctx, attic)
                               if opens(ctx, opening) is None):
            out.append(_unknown(cid, f"habitable attic {attic}: the type of "
                                f"{', '.join(untyped)} is not in the library, so whether it opens "
                                "is unread", (attic, *untyped), code))
        else:
            out.append(_fail(cid, f"habitable attic {attic} has no outside door, and no window "
                             "meeting R310.2.1 on an outside wall", (attic,), code))
    return out
