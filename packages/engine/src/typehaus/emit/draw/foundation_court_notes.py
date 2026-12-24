"""S-100's notes for a cast court (#191): its steel sits at the soil face, and it is not
stable until its floor is in, so the order of work is part of the drawing."""

from __future__ import annotations

from typing import Any

from shapely.geometry import Polygon

from typehaus.emit.draw.structural_common import elevation_feet
from typehaus.quantities import M_PER_IN
from typehaus.resolve.compass import facade_name
from typehaus.resolve.model import ResolvedModel

_SIDES = {"west": (-1, 0), "south": (0, -1), "east": (1, 0), "north": (0, 1)}


def _size(metres: float) -> str:
    return f'{round(metres / M_PER_IN, 2):g}"' if metres > 1e-6 else "0"


def _place(model: ResolvedModel, ring: Any, inner: Any) -> str:
    """``40" x 12", 8" off the north wall and 32" off the west wall``: inside faces, true words."""
    x0, y0, x1, y1 = Polygon(ring).bounds
    a0, b0, a1, b1 = Polygon(inner).bounds
    site = model.plan.project.site
    offs = [("west", x0 - a0), ("east", a1 - x1)], [("south", y0 - b0), ("north", b1 - y1)]
    words = [f"{_size(gap)} off the {facade_name(_SIDES[side], site)} wall"
             for side, gap in (min(pair, key=lambda p: p[1]) for pair in offs)]
    return f"{_size(x1 - x0)} x {_size(y1 - y0)}, " + " and ".join(words)


def _notch(model: ResolvedModel, well: Any) -> str:
    """Where the wall is left low for the stair: width, side, sill, distance from a corner."""
    c = well.cast
    x0, y0, x1, y1 = Polygon(c.notch_ring).bounds
    a0, b0, a1, b1 = Polygon(well.inner_ring).bounds
    site = model.plan.project.site
    if x0 >= a1 - 1e-6 or x1 <= a0 + 1e-6:  # in an east or west wall
        side, width = ("east" if x0 >= a1 - 1e-6 else "west"), y1 - y0
        corner, gap = min((("south", y0 - b0), ("north", b1 - y1)), key=lambda p: p[1])
    else:
        side, width = ("north" if y0 >= b1 - 1e-6 else "south"), x1 - x0
        corner, gap = min((("west", x0 - a0), ("east", a1 - x1)), key=lambda p: p[1])
    corner_text = facade_name(_SIDES[corner], site)
    where = (f"tight to the {corner_text} wall" if gap < 1e-3
             else f"{_size(gap)} off the {corner_text} wall")
    return (f"Leave the {facade_name(_SIDES[side], site)} wall low for the stair: {_size(width)} "
            f"wide, {where}, top of concrete {elevation_feet(c.notch_sill_m)}.")


def _stair(model: ResolvedModel, ref: str | None) -> str | None:
    stair = next((s for s in model.plan.elements_of_kind("Stair") if s.tag == ref), None)
    span = getattr(stair, "published_stringer_span", None)
    if span is None:
        return None
    return (f"Sunken patio stair: {span.table} ({span.source}). {span.condition}. The gate at its "
            "head has a latch and never a lock: this is the way out of the basement (R310).")


def court_notes(model: ResolvedModel) -> list[str]:
    out = []
    for well in model.window_wells:
        c = well.cast
        if c is None:
            continue
        out.append(
            f"Sunken patio: pour its {_size(c.thickness_m)} walls and "
            f"{_size(c.footing_width_m)} x {_size(c.footing_depth_m)} footing "
            f"with the basement's, to the same top and bottom. Walls: "
            f"#{c.vertical_bar} @ {_size(c.vertical_spacing_m)} vertical, Grade "
            f"{c.bar_grade_ksi}, bar centers "
            f"{_size(c.bar_centre_from_soil_m)} from the SOIL face, not the open face; "
            f"{c.horizontal_rows} rows of #{c.horizontal_bar} horizontal, lapped 24\" round the "
            "corners and run 24\" into the basement wall."
            + (f" {_notch(model, well)}" if c.notch_ring is not None else ""))
        if c.lintel_bars and c.jamb_bars:
            out.append(
                f"Window into the sunken patio: ({c.lintel_bars[0]}) #{c.lintel_bars[1]} across "
                f"the head, 2\" up from the opening and 24\" past each side; "
                f"({c.jamb_bars[0]}) #{c.jamb_bars[1]} full height at each side. The wall bars the "
                "opening cuts are not replaced otherwise.")
        holes = "; ".join(_place(model, ring, well.inner_ring) for ring in c.opening_rings)
        out.append(
            "Sunken patio: raise the soil outside and the stone inside TOGETHER, in compacted "
            "lifts. Pour the slab tight to all four walls, and let it cure, before the last of "
            f"the outside fill. Slab {_size(c.slab_thickness_m)}, low edge "
            f"{elevation_feet(well.floor_z_m)}, falling "
            f"{c.slab_fall_in_per_ft:g}\" per foot away from the house."
            + (f" Form its openings and fill them with the same stone: {holes}." if holes else ""))
        if well.drain_column_m3:
            out.append(
                "Sunken patio drain: beside the house footing, dig a trench inside the patio down "
                "to the footing drain tile and fill it with the same washed stone, open to the "
                "stone above. No soil between.")
        if (stair := _stair(model, c.steps_ref)) is not None:
            out.append(stair)
    return out


__all__ = ["court_notes"]
