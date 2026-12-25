"""S-100's notes for a cast court (#191): its steel sits at the soil face, and it is not
stable until its floor is in, so the order of work is part of the drawing."""

from __future__ import annotations

import math
from typing import Any

from shapely.affinity import rotate
from shapely.geometry import LineString, Polygon

from typehaus.emit.draw.structural_common import elevation_text
from typehaus.quantities import M_PER_IN
from typehaus.resolve.compass import facade_name
from typehaus.resolve.model import ResolvedModel

_SIDES = {"west": (-1, 0), "south": (0, -1), "east": (1, 0), "north": (0, 1)}


def _size(metres: float) -> str:
    return f'{round(metres / M_PER_IN, 2):g}"' if metres > 1e-6 else "0"


def _turn(inner: Any) -> float:
    """Radians the court stands off the plan axes, by its longest side: 0 for a square house."""
    ring = [*inner, inner[0]]
    dx, dy = max(((b[0] - a[0], b[1] - a[1]) for a, b in zip(ring, ring[1:], strict=False)),
                 key=lambda d: math.hypot(*d))
    off = math.atan2(dy, dx)
    off -= round(off / (math.pi / 2)) * math.pi / 2
    return off if abs(off) > 1e-6 else 0.0


def _bounds(ring: Any, turn: float) -> tuple[float, float, float, float]:
    """The ring's extent along the court's own walls."""
    shape = Polygon(ring)
    return (rotate(shape, -turn, origin=(0, 0), use_radians=True) if turn else shape).bounds


def _side_name(model: ResolvedModel, side: str, turn: float) -> str:
    x, y = _SIDES[side]
    c, s = math.cos(turn), math.sin(turn)
    return facade_name((x * c - y * s, x * s + y * c), model.plan.project.site)


def _place(model: ResolvedModel, ring: Any, inner: Any) -> str:
    """``40" x 12", 8" off the north wall and 32" off the west wall``: inside faces, true words."""
    turn = _turn(inner)
    x0, y0, x1, y1 = _bounds(ring, turn)
    a0, b0, a1, b1 = _bounds(inner, turn)
    offs = [("west", x0 - a0), ("east", a1 - x1)], [("south", y0 - b0), ("north", b1 - y1)]
    words = [f"{_size(gap)} off the {_side_name(model, side, turn)} wall"
             for side, gap in (min(pair, key=lambda p: p[1]) for pair in offs)]
    return f"{_size(x1 - x0)} x {_size(y1 - y0)}, " + " and ".join(words)


def _notch(model: ResolvedModel, well: Any) -> str:
    """Where the wall is left low for the stair: width, side, sill, distance from a corner."""
    c = well.cast
    turn = _turn(well.inner_ring)
    x0, y0, x1, y1 = _bounds(c.notch_ring, turn)
    a0, b0, a1, b1 = _bounds(well.inner_ring, turn)
    if x0 >= a1 - 1e-6 or x1 <= a0 + 1e-6:  # in an east or west wall
        side, width = ("east" if x0 >= a1 - 1e-6 else "west"), y1 - y0
        corner, gap = min((("south", y0 - b0), ("north", b1 - y1)), key=lambda p: p[1])
    else:
        side, width = ("north" if y0 >= b1 - 1e-6 else "south"), x1 - x0
        corner, gap = min((("west", x0 - a0), ("east", a1 - x1)), key=lambda p: p[1])
    corner_text = _side_name(model, corner, turn)
    where = (f"tight to the {corner_text} wall" if gap < 1e-3
             else f"{_size(gap)} off the {corner_text} wall")
    return (f"Leave the {_side_name(model, side, turn)} wall low for the stair: {_size(width)} "
            f"wide, {where}, top of concrete {elevation_text(c.notch_sill_m)}.")


_GATE_REACH_M = 1.0   #: a gate this near the stair stands at its head


def _gated(model: ResolvedModel, stair: Any) -> bool:
    built = next((s for s in model.stairs if s.tag == stair.tag), None)
    if built is None or len(built.outline) < 3:
        return False
    flight = Polygon(built.outline)
    return any(rail.gate and LineString([p.xy_m for p in rail.path]).distance(flight)
               <= _GATE_REACH_M for rail in model.plan.elements_of_kind("Railing"))


def _stair(model: ResolvedModel, ref: str | None, name: str) -> str | None:
    stair = next((s for s in model.plan.elements_of_kind("Stair") if s.tag == ref), None)
    span = getattr(stair, "published_stringer_span", None)
    if span is None:
        return None
    gate = (" The gate at its head has a latch and never a lock: this is the way out of the "
            "basement (R310)." if _gated(model, stair) else "")
    return f"{name} stair: {span.table} ({span.source}). {span.condition}.{gate}"


def _steel(c: Any) -> str:
    lap = (f", lapped {_size(c.bar_lap_m)} round the corners and run {_size(c.bar_lap_m)} into "
           "the basement wall" if c.bar_lap_m else "")
    return f"{c.horizontal_rows} rows of #{c.horizontal_bar} horizontal{lap}."


def _over_window(c: Any) -> str:
    up = f", {_size(c.lintel_cover_m)} up from the opening" if c.lintel_cover_m else ""
    past = f"{' and' if up else ','} {_size(c.bar_lap_m)} past each side" if c.bar_lap_m else ""
    return (f"({c.lintel_bars[0]}) #{c.lintel_bars[1]} across the head{up}{past}; "
            f"({c.jamb_bars[0]}) #{c.jamb_bars[1]} full height at each side. The wall bars the "
            "opening cuts are not replaced otherwise.")


def court_notes(model: ResolvedModel) -> list[str]:
    out = []
    for well in model.window_wells:
        c = well.cast
        if c is None:
            continue
        name, lower = well.name, well.name.lower()
        out.append(
            f"{name}: pour its {_size(c.thickness_m)} walls and "
            f"{_size(c.footing_width_m)} x {_size(c.footing_depth_m)} footing "
            f"with the basement's, to the same top and bottom. Walls: "
            f"#{c.vertical_bar} @ {_size(c.vertical_spacing_m)} vertical, Grade "
            f"{c.bar_grade_ksi}, bar centers "
            f"{_size(c.bar_centre_from_soil_m)} from the SOIL face, not the open face; "
            f"{_steel(c)}"
            + (f" {_notch(model, well)}" if c.notch_ring is not None else ""))
        if c.lintel_bars and c.jamb_bars:
            out.append(f"Window into the {lower}: {_over_window(c)}")
        holes = "; ".join(_place(model, ring, well.inner_ring) for ring in c.opening_rings)
        out.append(
            f"{name}: raise the soil outside and the stone inside TOGETHER, in compacted "
            "lifts. Pour the slab tight to all four walls, and let it cure, before the last of "
            f"the outside fill. Slab {_size(c.slab_thickness_m)}, low edge "
            f"{elevation_text(well.floor_z_m)}, falling "
            f"{c.slab_fall_in_per_ft:g}\" per foot away from the house."
            + (f" Form its openings and fill them with the same stone: {holes}." if holes else ""))
        if well.drain_column_m3:
            out.append(
                f"{name} drain: beside the house footing, dig a trench inside it down "
                "to the footing drain tile and fill it with the same washed stone, open to the "
                "stone above. No soil between.")
        if (stair := _stair(model, c.steps_ref, name)) is not None:
            out.append(stair)
    return out


__all__ = ["court_notes"]
