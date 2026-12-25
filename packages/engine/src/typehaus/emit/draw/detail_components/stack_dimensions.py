"""Detail dimension strings read off the resolved stack (C7-E4).

Every string measures resolved geometry — layer intervals, footing and floor members, the
opening's seat — so an assembly change re-labels the drawing. Strings print at 1/16": a
detail is where the fraction is the point.
"""

from __future__ import annotations

from typehaus.emit.draw.detail_components.below_grade import footing_under
from typehaus.emit.draw.detail_components.geometry import (
    floor_band_at,
    layer_intervals,
    outermost_with_function,
    wall_cut_bounds_m,
)
from typehaus.emit.draw.foundation_marks import foundation_marks
from typehaus.emit.draw.scene import ArchDimension, IRNode, NamedPoint, Text
from typehaus.emit.draw.typography import (
    DIM_STRING_PT,
    feet_inches_8th,
    level_feet_inches,
    model_in_per_pt,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.solid_categories import is_pour_category

_ROW_IN = 0.24      #: pitch of two dimension rows, paper inches
_DIM_CHAR = 0.58    #: printed character width per point of size


def dim_text(inches: float) -> str:
    """A detail string at 1/16" (I3-104: 84 1/16" headroom printed 7'-0 1/8"):
    ``6 5/8"`` under a foot, ``2'-10 1/16"`` over."""
    text = feet_inches_8th(abs(inches), denominator=16)
    if text.startswith("0'-"):
        text = text[3:]
    return text[2:] if text.startswith("0 ") else text


def dim(p0, p1, offset: float, text: str | None = None,
        along: float = 0.0) -> ArchDimension:
    """A linear string between two measured points; ``text`` defaults to the 1/16" length.

    ``along`` slides the label off a string too short to hold it (the writer leaders it)."""
    length = ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2) ** 0.5
    return ArchDimension(kind="linear", ends=(NamedPoint(xy=p0), NamedPoint(xy=p1)),
                         p0=p0, p1=p1, offset=offset, text_along=along,
                         text=text if text is not None else dim_text(length))


def footing_strings(model, wall, crop, direction: str, station: float,
                    note: bool = False, scale: float | None = None,
                    whole: bool = False, stands_for=(), printed: bool = False) -> list[IRNode]:
    """Footing width, depth and toes when it is in frame; else a size/bearing note (F5-011).

    ``stands_for``: every footing the drawing speaks for; where they differ it gives no figure.

    A junction crop often stops above the footing; the note under the wall still states
    the footing a reader would otherwise have to find on S-100.
    """
    footing = footing_under(model, wall) if wall is not None else None
    if footing is None:
        return []
    ivs = ring_intervals(footing.outline, CutPlane(axis=direction, station_m=station))
    w_lo, w_hi = wall_cut_bounds_m(wall, direction, station)
    if not ivs or w_lo is None:
        return []
    f_lo = min(min(iv) for iv in ivs) / M_PER_IN
    f_hi = max(max(iv) for iv in ivs) / M_PER_IN
    w_lo, w_hi = w_lo / M_PER_IN, w_hi / M_PER_IN
    core = outermost_with_function(layer_intervals(wall, direction, station), "structure")
    if core is not None:  # toes off the pour, not its insulation
        w_lo, w_hi = min(core[0], core[1]), max(core[0], core[1])
    top, bottom = footing.z1_m / M_PER_IN, footing.z0_m / M_PER_IN
    toes = (w_lo - f_lo, f_hi - w_hi)
    (cu0, cz0), (cu1, cz1) = crop
    lo_z, hi_z = min(cz0, cz1), max(cz0, cz1)
    if lo_z <= footing.z0_m and footing.z1_m <= hi_z:
        # Below the bedding: toe | wall | toe, then the overall; depth off the outer toe.
        chain_z, overall_z = bottom - 8.5, bottom - 13.0
        if scale is not None:   # rows stand off the bed by the lettering they carry
            row = _ROW_IN * 1.5 * 12.0 / scale
            low = _bed_bottom(model, footing, (f_lo, f_hi), lo_z / M_PER_IN,
                              CutPlane(axis=direction, station_m=station), row)
            chain_z = min(chain_z, low - row)
            overall_z = min(overall_z, chain_z - _ROW_IN * 12.0 / scale)
        # A building section's slab runs where the depth string would stand (``whole``).
        mark = foundation_marks(model).footing.get(footing.tag, "") if whole else ""
        size = f" x {dim_text(top - bottom)} footing {mark}" if whole else " ftg"
        nodes = [dim((f_lo, overall_z), (f_hi, overall_z), 0.0, dim_text(f_hi - f_lo) + size)]
        if not whole:
            u = f_lo - 6.0
            if _poured(model, footing, u, direction, station):
                u = f_hi + 6.0   # then, slabs both sides, inside the wider toe
                if _poured(model, footing, u, direction, station):
                    u = (w_hi + f_hi if toes[1] > toes[0] else f_lo + w_lo) / 2.0
            nodes.append(dim((u, bottom), (u, top), 0.0, f'{dim_text(top - bottom)} ftg'))
        stations = [f_lo, *(u for u, toe in ((w_lo, toes[0]),) if toe > 0.5),
                    *(u for u, toe in ((w_hi, toes[1]),) if toe > 0.5), f_hi]
        if len(stations) > 2:
            nodes += _toe_chain(stations, chain_z, scale)
        return nodes
    if not note:
        return []
    size = f"{dim_text(f_hi - f_lo)} x {dim_text(top - bottom)}"
    toe_texts = [dim_text(t) for t in toes if t > 0.5]
    level = _bearing(model, footing, stands_for)
    sheet = _plan_sheet(model)
    differ = len({_strip_size(s) for s in (footing, *stands_for)}) > 1
    if printed:
        text = (f"Footing sizes and bearing levels: see {sheet}." if differ else
                f"Footing {size}" + (f", toes {' and '.join(toe_texts)}" if toe_texts else "")
                + f", bearing level: {level or f'see {sheet}'}.")
    else:
        text = (f"FTG SIZES AND BEARING LEVELS: SEE {sheet}" if differ else
                f"FTG {size}" + (f" · TOES {' / '.join(toe_texts)}" if toe_texts else "")
                + f" · BRG EL. {level or f'SEE {sheet}'}")
    # Under the drawing, beside its caption: the wall stops above the footing in this view.
    return [Text(anchor=(min(cu0, cu1) / M_PER_IN, lo_z / M_PER_IN - 10.0), content=text,
                 height_pt=6.5, layer="A-ANNO-DIMS")]


def _bearing(model, footing, stands_for) -> str | None:
    """The one level all of them bear at, if there is one."""
    from typehaus.emit.draw.foundation_marks import STEP_ELEVATION_TOLERANCE_M, footing_steps

    shown = {s.tag for s in (footing, *stands_for)}
    levels = [s.z0_m for s in (footing, *stands_for)]
    if max(levels) - min(levels) <= STEP_ELEVATION_TOLERANCE_M and not any(
            {low.tag, up.tag} <= shown for low, up, _at in footing_steps(model)):
        return level_feet_inches(footing.z0_m / M_PER_IN)
    return None


def _plan_sheet(model) -> str:
    from typehaus.emit.draw.view_index import view_index

    return view_index(model).where("foundation.plan") or "the foundation plan"


def _strip_size(footing) -> tuple[float, float]:
    """Width and depth to the quarter inch: a strip's width is its box's short side."""
    from shapely.geometry import Polygon

    ring = Polygon(footing.outline).minimum_rotated_rectangle.exterior.coords
    short = min(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
                for a, b in zip(ring, ring[1:], strict=False))
    return round(short / M_PER_IN * 4) / 4, round((footing.z1_m - footing.z0_m) / M_PER_IN * 4) / 4


def footings_of(model, derived) -> list:
    """Every footing under a wall ``derived`` is drawn for, its twins' included."""
    from typehaus.emit.draw.detail_components.geometry import condition_walls
    from typehaus.emit.draw.detail_derive import derive_detail_slices
    from typehaus.resolve.detail_keys import detail_keys

    keys = {derived.key} | {d.key for d in derive_detail_slices(model)
                            if d.twin_of == derived.key}
    walls = {w.tag for cond, key, _kind in detail_keys(model) if key in keys
             for w in condition_walls(model, cond)}
    under = {e.tag for e in model.plan.elements_of_kind("Footing") if e.under in walls}
    return [s for s in model.solids if s.category == "footing" and s.tag in under]


def _bed_bottom(model, footing, span, crop_low: float, plane: CutPlane, row: float) -> float:
    """The foot of the stone under ``footing``, or of the drawing where that is close by."""
    low = footing.z0_m / M_PER_IN
    for bed in model.footing_beddings:
        for iv in ring_intervals(tuple(map(tuple, bed.outline)), plane):
            lo, hi = (u / M_PER_IN for u in sorted(iv))
            if lo < span[1] and hi > span[0] and abs(bed.z1_m - footing.z0_m) < 0.05:
                low = min(low, bed.stone_z0_m / M_PER_IN)
    return crop_low if low - row < crop_low else low


def _poured(model, footing, u: float, direction: str, station: float) -> bool:
    """Another pour stands at ``u`` at the footing's level: a string there reads as its."""
    plane = CutPlane(axis=direction, station_m=station)
    return any(lo <= u * M_PER_IN <= hi for solid in model.solids
               if solid.uid != footing.uid and is_pour_category(solid.category)
               and solid.z0_m < footing.z1_m and solid.z1_m > footing.z0_m
               for lo, hi in (sorted(iv) for iv in ring_intervals(solid.outline, plane)))


def _toe_chain(stations: list[float], z: float, scale: float | None) -> list[IRNode]:
    """Toe | wall | toe; an end segment too short for its string takes it outside, led back."""
    pairs = list(zip(stations, stations[1:], strict=False))
    out = []
    for i, (a, b) in enumerate(pairs):
        along = 0.0
        if scale is not None and i in (0, len(pairs) - 1):
            per_pt = model_in_per_pt(scale)
            wide = (len(dim_text(b - a)) * _DIM_CHAR + 1.0) * DIM_STRING_PT * per_pt
            if wide > b - a:
                along = (-1.0 if i == 0 else 1.0) * ((b - a) + wide) / 2.0
        out.append(dim((a, z), (b, z), 0.0, along=along))
    return out


def band_strings(model, lower, junction_z_m: float, crop, direction: str,
                 station: float, printed: bool = False) -> list[IRNode]:
    """The floor band at a rim, joists plus subfloor (F3-004), as a note under the drawing.

    A vertical string here lands on the layer ladder or the continuity column, whichever
    side it takes; the note beside the caption overprints neither. The subfloor is the band's
    own floor's sheet: the porch's 15/16" deck and the house's 3/4" share a datum."""
    band = floor_band_at(model, junction_z_m, direction, station, crop)
    if band is None or lower is None:
        return []
    z0, z1, floor = band
    deck = floor if floor.deck_outline and abs(floor.deck_z0_m - z1) < 0.01 else None
    top = deck.deck_z1_m if deck is not None else z1
    band_text, joist = dim_text((top - z0) / M_PER_IN), dim_text((z1 - z0) / M_PER_IN)
    subfloor = dim_text((top - z1) / M_PER_IN) if deck is not None else None
    if printed:
        text = (f"Floor band {band_text}: {joist} joist"
                + (f" and {subfloor} subfloor" if subfloor else "") + ".")
    else:
        text = (f"FLOOR BAND {band_text}: {joist} JOIST"
                + (f" + {subfloor} SUBFLOOR" if subfloor else ""))
    (cu0, cz0), (cu1, cz1) = crop
    return [Text(anchor=(min(cu0, cu1) / M_PER_IN, min(cz0, cz1) / M_PER_IN - 10.0),
                 content=text, height_pt=6.5, layer="A-ANNO-DIMS")]


def dimension_strings(model, derived, crop, direction, station,
                      part: str | None = None, printed: bool = False) -> list[IRNode]:
    """Every string a derived detail carries, by junction kind.

    ``printed``: a sheet's notes are sentences, a letter card's are drafting shorthand.

    An opening detail's crop holds the opening, not a junction: it takes the R.O. and the
    unit's own strings. Elsewhere: the floor band at a rim, and the footing (or its note)
    under a foundation wall.
    """
    from typehaus.emit.draw.detail_components.geometry import condition_walls
    from typehaus.emit.draw.detail_components.opening_unit import opening_strings

    walls = condition_walls(model, derived.condition)
    if derived.condition.kind.value == "opening_perimeter":
        return opening_strings(model, derived, walls[0] if walls else None, crop,
                               direction, station, part, printed)
    framed = next((w for w in walls if not w.is_foundation), None)
    concrete = next((w for w in walls if w.is_foundation), None)
    # No CI / stud / XPS strings across a stack: the layer ladder names every one of those
    # layers with its thickness, and a second tag floated off the wall (D2-009, F5-107).
    nodes: list[IRNode] = []
    if derived.condition.kind.value == "storey_stack" and "rim" in derived.key.split(":"):
        lower = min(walls, key=lambda w: w.z0_m) if walls else None
        if lower is not None:
            nodes += band_strings(model, lower, lower.z1_m, crop, direction, station,
                                  printed)
    footing_wall = concrete if concrete is not None else framed
    note = derived.condition.kind.value == "wall_foundation"
    nodes += footing_strings(model, footing_wall, crop, direction, station, note=note,
                             stands_for=footings_of(model, derived) if note else (),
                             printed=printed)
    return nodes


def wall_stack_strings(model, view, crop, direction: str, station: float,
                       scale: float | None = None) -> list[IRNode]:
    """The derived strings for an AUTHORED cut: each pour's footing in frame (its layers
    are the ladder's)."""
    from typehaus.emit.draw.detail_components.geometry import wall_in_frame

    (_u0, cz0), (_u1, cz1) = crop
    lo_z, hi_z = min(cz0, cz1), max(cz0, cz1)
    nodes: list[IRNode] = []
    for wall in model.walls:
        top = wall.top_z1_m if wall.top_z1_m is not None else wall.z1_m
        if not wall.is_foundation or top < lo_z or wall.z0_m > hi_z:
            continue
        if not wall_in_frame(wall, direction, station, crop):
            continue
        nodes += footing_strings(model, wall, crop, direction, station, scale=scale,
                                 whole=view.kind.value == "section")
    return nodes
