"""The hold-down straps and bolts a pour takes, on the foundation plan that forms it.

The mark is the braced wall plan's. The place is measured in concrete, from the corner the
sleeves are, because on the day there is no framing to measure from.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from shapely.geometry import Point

from typehaus.emit.draw.braced_wall_marks import hold_downs, sheet_lines
from typehaus.emit.draw.foundation_geometry import (
    concrete_polygon,
    structure_box,
    structures,
)
from typehaus.emit.draw.foundation_marks import FoundationMarks, foundation_walls
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.structural_words import fastener_words
from typehaus.emit.draw.view_index import view_index
from typehaus.hardware.catalog import allowable_for_model
from typehaus.resolve.model import ResolvedModel

_REACH_M = 0.1   #: a strap stands on the framing's face, this near the concrete it is cast in


@dataclass(frozen=True)
class CastHold:
    """One device set before a pour."""

    mark: str
    tag: str
    anchor: str                #: the product cast in: the strap itself, or the bolt
    carries: str               #: the hold-down on that bolt, "" for a strap
    depth_in: float | None
    at: tuple[float, float]
    host: str                  #: the tag of the foundation wall it is cast in


def cast_holds(model: ResolvedModel) -> tuple[CastHold, ...]:
    """Every placed hold-down with a strap or a bolt in a foundation wall, in mark order."""
    return memo(model, ("cast_holds", len(model.embedded_straps)), lambda: _cast_holds(model))


def _cast_holds(model: ResolvedModel) -> tuple[CastHold, ...]:
    straps = {strap.tag: strap for strap in model.embedded_straps}
    out: dict[str, CastHold] = {}
    for primary, _here in model.plan.levels():
        for hold in hold_downs(model, primary.tag, sheet_lines(model, primary.tag)):
            strap = straps.get(hold.tag)
            at = strap.entry_xy if strap is not None else hold.at
            if at is None or (strap is None and not hold.anchor) or hold.tag in out:
                continue
            host = strap.core_tag if strap is not None else _host(model, at)
            if host:
                out[hold.tag] = CastHold(
                    hold.mark, hold.tag, hold.part if strap is not None else hold.anchor,
                    "" if strap is not None else hold.part,
                    hold.embedment_in if strap is not None else None, at, host)
    return tuple(out.values())


def _host(model: ResolvedModel, at: tuple[float, float]) -> str:
    spot = Point(at)
    near = [(concrete_polygon(wall).distance(spot), wall.tag) for wall in foundation_walls(model)]
    gap, tag = min(near, default=(1.0, ""))
    return tag if gap <= _REACH_M else ""


def holds_schedule(model: ResolvedModel, marks: FoundationMarks) -> ScheduleTable:
    boxes = structures(model)
    rows, holds = [], cast_holds(model)
    for hold in holds:
        box = structure_box(boxes, hold.at)
        east, north = ((hold.at[0] - box[0], hold.at[1] - box[1]) if box is not None else hold.at)
        what = f"{hold.anchor} bolt for {hold.carries}" if hold.carries else f"{hold.anchor} strap"
        rows.append((hold.mark, what, marks.wall.get(hold.host, "—"), _depth(hold),
                     feet_inches(max(east, 0.0)), feet_inches(max(north, 0.0))))
    notes = ["East and north are to the center from the outside southwest corner of the "
             "foundation it is in. Tie each in place before the pour."]
    notes += [f"{part}: {words}." for part in dict.fromkeys(h.anchor for h in holds if h.carries)
              if (load := allowable_for_model(part)) is not None
              and (words := _bolt_words(load.fasteners))]
    if holds and (where := view_index(model).series("bracing")):
        notes.append(f"What each one holds down: {where}.")
    return ScheduleTable(
        title="HOLD-DOWNS CAST IN THE CONCRETE",
        columns=("MARK", "SET", "IN", "DEPTH", "EAST", "NORTH"), rows=tuple(rows),
        notes=tuple(notes) if rows else ())


def _depth(hold: CastHold) -> str:
    if hold.depth_in is not None:
        return f'{hold.depth_in:g}"'
    load = allowable_for_model(hold.anchor)
    found = re.search(r"l_e ([\d][\d\-/ ]*) in", load.fasteners) if load is not None else None
    return f'{found[1]}"' if found else "Maker's line"


def _bolt_words(text: str) -> str:
    """The catalog's setting rule for a cast-in bolt, its embedment left to the table."""
    return fastener_words(re.sub(r"\bl_e [\d\-/ ]+ in, ", "", text))
