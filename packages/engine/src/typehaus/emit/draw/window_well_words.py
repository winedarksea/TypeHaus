"""An escape window's well as a crew builds it, read off its record: one table for the plan
and the window schedule."""

from __future__ import annotations

from collections.abc import Iterable

from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.plan_window_wells import well_title
from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.opening_facts import NONE, product_name
from typehaus.emit.draw.typography import feet_inches_m
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.model_window_well import ResolvedWindowWell

_WALLS = {"segmental_block": "Dry-stacked block", "corrugated_steel": "Corrugated steel liner",
          "cast_concrete": "Cast concrete, poured with the basement"}


def well_size(well: ResolvedWindowWell) -> str:
    return f"{feet_inches_m(well.width_m)} × {feet_inches_m(well.projection_m)}"


def well_blocks(model: ResolvedModel, openings: Iterable[str]) -> list[ScheduleBlock]:
    """One table to a way of building one, for the wells at ``openings``."""
    tags, marks = set(openings), opening_type_marks(model)
    built: dict[tuple, list[str]] = {}
    for well in model.window_wells:
        if well.opening_tag in tags:
            mark = marks.get(well.opening_tag, "")
            built.setdefault((well_title(well), _rows(model, well)), []).append(mark)
    return [ScheduleTable(f"{title} AT {', '.join(dict.fromkeys(at))}",
                          ("Part", "What to build"), rows)
            for (title, rows), at in built.items()]


def _rows(model: ResolvedModel, well: ResolvedWindowWell) -> tuple[tuple[str, str], ...]:
    above = well.rim_z_m - well.grade_m
    rim = (f"{feet_inches_m(abs(above))} {'above' if above > 0 else 'below'} finished ground"
           if abs(above) > 1e-3 else "At finished ground")
    rows = [("Inside, clear", f"{well_size(well)} out from the wall"),
            ("Rim to floor", feet_inches_m(well.depth_m)), ("Rim", rim),
            ("Floor", f"{feet_inches_m(well.sill_z_m - well.floor_z_m)} below the rough sill"),
            ("Walls", _walls(model, well)), _way_out(model, well), ("Drain", _drain(well)),
            ("Cover", _cover(well))]
    return tuple(rows)


def _way_out(model: ResolvedModel, well: ResolvedWindowWell) -> tuple[str, str]:
    if well.cast is None or well.cast.steps_ref is None:
        return "Ladder", _ladder(well)
    stair = next((s for s in model.stairs if s.tag == well.cast.steps_ref), None)
    return "Stair", "Not stated" if stair is None else (
        f"{stair.riser_count} risers, see the plan")


def _walls(model: ResolvedModel, well: ResolvedWindowWell) -> str:
    said = _WALLS.get(well.construction, well.construction.replace("_", " ").capitalize())
    if (name := product_name(model, well.product_ref)) != NONE:
        said += f", {name}"
    return said + (f", {well.courses} courses" if well.courses else "")


def _ladder(well: ResolvedWindowWell) -> str:
    if not well.ladder_rungs:
        return "None"
    return (f"{well.ladder_rungs} rungs {feet_inches_m(well.ladder_rung_width_m)} wide, "
            f"{feet_inches_m(well.ladder_spacing_m)} apart, fixed to the well wall")


def _drain(well: ResolvedWindowWell) -> str:
    slab = well.cast.slab_thickness_m if well.cast is not None else 0.0
    bed = f"{feet_inches_m(well.floor_z_m - slab - well.bottom_z_m)} of washed stone"
    if slab:
        bed += f" under a {feet_inches_m(slab)} slab"
    to = "the footing drain tile" if well.drain_tile else "the footing"
    return {"stone_to_footing_drain": f"{bed}, and a stone column down the wall to {to}",
            "standpipe": f"{bed}, and a standpipe to {to}"}.get(well.drain, bed)


def _cover(well: ResolvedWindowWell) -> str:
    if well.cover_product_ref is None and well.cover_releasable is None:
        return "None"
    return "Opens from inside without a key or tool" if well.cover_releasable else \
        "Release from inside not stated"
