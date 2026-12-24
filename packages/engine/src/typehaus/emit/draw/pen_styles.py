"""The matplotlib pens: layer ink and weight, linetypes, hatches, device markers.

Also the rule that a cut band's outline never prints thicker than the band.
"""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.emit.draw.door_symbols import DOOR_SYMBOL_NAMES
from typehaus.emit.draw.lineweights import PT_PER_MM, printed_pt
from typehaus.emit.draw.scene import Polyline, Pt
from typehaus.emit.draw.typography import paper_in_per_model_in
from typehaus.model.enums import DuctSystem

# Drawing-IR linetype → matplotlib linestyle. Anything unlisted draws solid, which is what
# an unrecognised CAD linetype should do rather than vanish.
_LINETYPE_MPL = {"CONTINUOUS": "-", "DASHED": "--", "HIDDEN": (0, (4, 2)),
                 "CENTER": (0, (8, 2, 2, 2)), "PHANTOM": (0, (10, 2, 2, 2, 2, 2))}

# AIA layer → matplotlib stroke color + width (points at final scale, roughly).
_LAYER_STYLE = {
    "A-WALL": ("#1a1a1a", 1.4),
    "A-WALL-FINI": ("#666666", 0.6),
    "A-WALL-INSU": ("#8a6d9a", 0.5),
    "A-WALL-PATT": ("#b0a060", 0.4),
    "S-FRAM": ("#8a5a20", 1.0),
    "A-DOOR": ("#a05a20", 0.9),
    "A-GLAZ": ("#3a6a8a", 0.7),
    # The printed A-1xx plan (``floor_sheet``): black for the building, screened for what moves.
    "A-WALL-PLAN": ("#1a1a1a", 0.7),
    "A-DOOR-PLAN": ("#1a1a1a", 0.7),
    "A-GLAZ-PLAN": ("#1a1a1a", 0.7),
    "A-FIXT-PLAN": ("#333333", 0.5),
    "A-CASE-PLAN": ("#333333", 0.5),
    "A-FURN-PLAN": ("#a6a6a6", 0.35),
    "A-OVHD-PLAN": ("#555555", 0.4),
    "A-STAIR-PLAN": ("#333333", 0.5),
    "A-FLOR-PLAN": ("#555555", 0.5),
    "A-ANNO-MTCH": ("#1a1a1a", 1.4),
    "A-ROOF": ("#2d3b46", 1.2),
    "A-AREA-IDEN": ("#333333", 0.0),
    "A-ANNO-DIMS": ("#204070", 0.6),
    "A-ANNO-TEXT": ("#333333", 0.6),
    "A-ANNO-SYMB": ("#555555", 0.6),
    # Keynote bubbles. Drawn heavier than the note text they key, because a bubble is a
    # navigation aid a reader scans the drawing for — the same reason a door mark is.
    "A-ANNO-KEYN": ("#204070", 0.7),
    "S-WALL-BRCE": ("#111111", 1.4),   # braced wall lines, panels and hold-downs
    "S-WALL-CNTX": ("#808080", 0.5),   # walls that only locate them
    "A-ANNO-REFR": ("#204070", 0.6),
    "A-FLR-HEAT": ("#c05030", 0.35),
    "A-FIXT": ("#4d7080", 0.55),
    "A-SITE-ROOF": ("#2d3b46", 0.8),
    "A-SITE-WALL": ("#333333", 0.6),
    "A-SITE-FOUND": ("#777777", 0.4),
    "A-SITE-ANNO": ("#204070", 0.6),
    "S-FNDN": ("#1a1a1a", 1.2),
    "S-FNDN-FTNG": ("#444444", 0.5),
    "S-FNDN-ANCH": ("#111111", 0.5),
    "S-FNDN-RBAR": ("#111111", 0.7),   # bars a retaining wall section draws
    "S-FNDN-BEYD": ("#808080", 0.5),   # work past a match line
    "S-FNDN-MTCH": ("#1a1a1a", 1.6),
    "A-SLAB": ("#777777", 0.5),
    "S-COLS": ("#8a5a20", 0.9),
    "S-BEAM": ("#8a5a20", 0.9),
    "S-WALL": ("#707070", 0.9),
    "S-WALL-BELW": ("#aaaaaa", 0.3),
    "S-FRAM-OPEN": ("#a05a20", 0.5),
    # The architectural ring around the same hole — see the DXF table. Heavier than the
    # framing one because on A-1xx it is an edge a person could fall through, not a callout.
    "A-FLOR-OPEN": ("#a05a20", 0.7),
    "A-CLNG-OPEN": ("#a05a20", 0.5),  # a ceiling hatch overhead
    "A-WALL-BELW": ("#aaaaaa", 0.3),
    "P-SANR-PIPE": ("#6a4a2a", 0.6),
    "P-DOMW-PIPE": ("#3a6a8a", 0.6),
    # Stormwater (P-2xx drainage plans + the C-101 overlay): channel/leader in the domestic
    # blue family, buried tile and pits earth-toned like the sewer utility they join.
    "P-STRM-GUTR": ("#2a5a7a", 0.6),
    "P-STRM-LEDR": ("#2a5a7a", 0.7),
    "P-STRM-TILE": ("#6a5a3a", 0.5),
    "P-STRM-PIT": ("#5a4a2a", 0.7),
    "C-STRM-DRAN": ("#4a6a8a", 0.4),
    "C-STRM-BIOR": ("#3a6a5a", 0.5),
    "L-PLNT": ("#4a7a3a", 0.35),
    "L-PLNT-SYMB": ("#5a8a3a", 0.25),
    "M-HVAC-SDFF": ("#1f5f99", 0.6),
    "M-HVAC-RDFF": ("#a8501f", 0.6),
    "M-HVAC-EXHS": ("#5f661f", 0.6),
    "M-HVAC-OADF": ("#2a7a4a", 0.6),
    "M-HVAC-RFRG": ("#6a2a6a", 0.6),
    "M-EXHS-FLUE": ("#b04a1a", 0.6),
    "M-HVAC-CMBA": ("#1a8a8a", 0.6),
    "M-HVAC-EQPM": ("#1a1a1a", 0.8),
    "E-POWR-DEVC": ("#8a2a2a", 0.5),
    "E-POWR-CNDT": ("#b05050", 0.4),
    "E-GRND": ("#4a7a2a", 0.4),
    "E-COMM-DEVC": ("#1f6f7a", 0.5),
    "E-COMM-CNDT": ("#2f9aa8", 0.4),
    "E-LITE": ("#c08a00", 0.5),
    "E-LITE-COVE": ("#d06000", 0.8),
    "E-LITE-CIRC": ("#c8a040", 0.3),
    "C-PROP": ("#333333", 0.6),
    "C-PROP-SETB": ("#204070", 0.4),
    "C-UTIL-WATER": ("#3a6a8a", 0.4),
    "C-UTIL-SEWER": ("#6a4a2a", 0.4),
    "C-UTIL-GAS": ("#c08a00", 0.4),
    "C-UTIL-POWER": ("#8a2a2a", 0.4),
    "C-TOPO-ARRW": ("#5a8a5a", 0.4),
    "C-TOPO-GRAD": ("#5a8a5a", 0.5),
    "C-TOPO-MINR": ("#8aab8a", 0.25),
    "C-TOPO-IMPV": ("#9a8a70", 0.5),
    # C3 zoning annotation: an easement is a burden (red, like the power line it often
    # carries), erosion control is temporary work, the data table and the benchmark are
    # annotation.
    "C-PROP-EASE": ("#8a2a5a", 0.5),
    "C-EROS": ("#a06020", 0.5),
    "C-ANNO-TABL": ("#333333", 0.25),
    "C-ANNO-BMRK": ("#204070", 0.5),
    "L-SITE-GRAD": ("#3a3a3a", 0.7),
    "A-STAIR": ("#3a4a55", 0.7),
    "A-RAIL": ("#4a6a70", 0.6),
    "A-FURN": ("#8a7550", 0.45),
    "E-POWR": ("#8a2a2a", 0.5),
    "M-EQPT": ("#2a6a4a", 0.7),
    "A-ANNO-TABL": ("#333333", 0.5),
    "A-DETL-CMPT": ("#444444", 0.5),
    "A-DETL-TRMT": ("#7a5a3a", 0.5),
    # Elevation projection (→ elevation.py). A hidden-line elevation needs to say
    # how far away a thing is, and the only vocabulary a writer has for that is the
    # layer: the facade plane keeps A-WALL's weight, anything on a receding plane
    # goes lighter and greyer, and below-grade keeps the existing A-WALL-BELW.
    "A-WALL-BEYD": ("#707070", 0.5),
    "A-DOOR-ELEV": ("#1a1a1a", 0.7),
    "A-FNDN-ELEV": ("#606060", 0.7),   # foundation hidden below grade
    # Roof edge trim in ELEVATION — drip edge, box gutter, downspout, corner trim.
    # Not A-DETL-TRMT: that is the detail-card treatment layer, drawn at 3/4"=1'-0"
    # where a 1/2" leg is visible. Here the whole chain is one line on the eave.
    "A-ROOF-PATT": ("#9a9a9a", 0.35),   # shingle courses
    "A-ROOF-TRIM": ("#2d3b46", 0.7),
    "A-ROOF-DRAN": ("#333333", 0.6),
    "A-ROOF-SNOW": ("#333333", 0.6),
    "A-ROOF-SOLR": ("#333333", 0.6),
    "A-ROOF-VENT": ("#333333", 0.6),
    "A-ANNO-CLEAR": ("#333333", 0.6),
    # Sash frame, muntins and the dashed operation triangle, lighter than the
    # A-GLAZ opening outline they sit inside.
    "A-GLAZ-SASH": ("#5a8098", 0.4),
}
_HATCH_MPL = {
    "batt": "....", "osb": "//", "lumber": "\\\\", "concrete": "..", "SOLID": None,
    "rigid": "xx", "gypsum": None, "membrane": None, "metal": None, "none": None,
    "gravel": "oo", "soil": "..", "foam": "**", "glass": None,
    # ``Material.hatch`` families a house material can arrive with: siding is its fill
    # alone, masonry the slanted lines of a unit wall.
    "siding": None, "masonry": "//",
    # The ventilated mat under the standing seam — an open mesh, hatched as a crosshatch
    # so it reads as the mostly-air layer it is rather than as another membrane.
    "airgap": "xxxx",
}

# name -> (marker, color) for the simple device/register/equipment symbol vocabulary.
# Each colour matches the symbol's own AIA layer, so a marker never reads as a device from
# another discipline. A smoke/CO alarm is an annotation symbol (A-ANNO-SYMB) drawn as a
# hexagonal head — distinct from the round receptacle, and captioned SD/CO by the builder.
# A register is an arrow: up for air coming into the house's rooms, down for air leaving them.
_MARKER_STYLE = {
    **{f"register-{system.value}": ("^", "#1f5f99")
       if system in (DuctSystem.SUPPLY, DuctSystem.OUTDOOR_AIR) else ("v", "#a8501f")
       for system in DuctSystem},
    "receptacle": ("o", "#8a2a2a"), "gfci": ("D", "#8a2a2a"),
    "receptacle_240": ("s", "#8a2a2a"), "switch": ("$S$", "#c08a00"),
    "light": ("*", "#c08a00"), "panel": ("P", "#8a2a2a"),
    "spot-elev": ("+", "#5a8a5a"), "utility-entry": ("x", "#333333"),
    "level-marker": ("<", "#204070"), "alarm": ("h", "#555555"),
    "junction_box": ("$J$", "#8a2a2a"), "meter": ("$M$", "#8a2a2a"),
    "disconnect": ("$D$", "#8a2a2a"), "spd": ("$Z$", "#8a2a2a"),
    "led_driver": ("$Dr$", "#c08a00"), "led_controller": ("$C$", "#c08a00"),
    # Teal, not the power reds or the lighting amber — low-voltage is a third trade and the
    # E-COMM layer it draws on says so. "N" rather than the conventional data triangle
    # because ^/v are already the supply/return registers, and a third triangle in a fourth
    # colour is exactly the ambiguity a plan reader cannot resolve at 1/4" scale.
    "data_outlet": ("$N$", "#1f6f7a"),
}
# Symbols drawn by a branch of their own. Anything else falls through to the window-glass
# bar, so an unlisted name is not a missing glyph but a *wrong* one — how every smoke alarm
# came to be drawn as glazing. Tests assert the plan builders emit nothing outside this set.
SYMBOL_NAMES_WITH_DEDICATED_GLYPH = (
    DOOR_SYMBOL_NAMES | frozenset(_MARKER_STYLE)
    | frozenset({"post", "span-arrow", "sleeve", "cleanout"})
)


#: The thinnest a band outline is ever allowed to get. Below this a stroke stops being a
#: line and starts being a smudge, and a band drawn as a smudge is no clearer than a band
#: drawn as a bar.
_HAIRLINE_PT = 0.15

#: ``Polyline.lineweight`` is mm; ``_LAYER_STYLE`` above is printed points.
_PT_PER_MM = PT_PER_MM


def _is_convex(points: Sequence[Pt]) -> bool:
    """Whether the ring turns the same way at every vertex."""
    sign = 0
    n = len(points)
    for i in range(n):
        (x0, y0), (x1, y1), (x2, y2) = points[i], points[(i + 1) % n], points[(i + 2) % n]
        cross = (x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1)
        if abs(cross) < 1e-12:
            continue
        turn = 1 if cross > 0 else -1
        if sign and turn != sign:
            return False
        sign = turn
    return True


def _caliper_width_in(points: Sequence[Pt]) -> float:
    """Rotating calipers, one turn — **exact, and only for a convex ring.**

    The narrowest direction across a convex band is always perpendicular to one of its own
    edges, so projecting every vertex onto each edge normal and keeping the smallest spread
    is the answer. On a *non*-convex ring it is not merely approximate, it is wrong in the
    dangerous direction: for an L-shaped flashing profile every edge normal projects the
    whole shape, so a 1/2" leg reports as the 3-1/2" reach of the leg it turns off — which
    is why :func:`_min_printed_width_pt` does not call this on one.
    """
    best = float("inf")
    n = len(points)
    for i in range(n):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        length = (dx * dx + dy * dy) ** 0.5
        if length < 1e-9:
            continue
        nx, ny = -dy / length, dx / length
        spread = [px * nx + py * ny for (px, py) in points]
        best = min(best, max(spread) - min(spread))
    return 0.0 if best == float("inf") else best


def _strip_width_in(points: Sequence[Pt]) -> float:
    """Twice the area over the perimeter — the mean width of a strip of constant thickness.

    The measure for the shapes calipers cannot read: a flashing profile is a *thickened
    polyline*, an L or a Z or a five-leg step, and what "how wide is this band" means for one
    is the thickness of its legs. For a strip of thickness ``t`` whose legs total ``L``, the
    area is ``t·L`` and the perimeter is ``2L``, so ``2A/P`` returns ``t`` — near exactly for
    the long thin profiles this is reached for, and low rather than high for a stubby one,
    which is the safe way to be wrong: it thins the stroke instead of letting it swallow the
    band.
    """
    n = len(points)
    twice_area = 0.0
    perimeter = 0.0
    for i in range(n):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
        twice_area += x0 * y1 - x1 * y0
        perimeter += ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    if perimeter < 1e-9:
        return 0.0
    return abs(twice_area) / perimeter


def _min_printed_width_pt(points: Sequence[Pt], scale: float) -> float:
    """The narrowest dimension of a closed band, in printed points on a sheet at ``scale``.

    Two measures, because one ring vocabulary covers two shapes. A **layer band** is convex —
    a rectangle, or a rectangle with a sloped top — and rotating calipers answers it exactly.
    A **detail component** is a thickened polyline and is not convex; calipers reads a 1/2"
    flashing leg as the 3-1/2" span of the leg it turns off, so the cap never fired on the one
    family of shapes drawn with the heaviest line in the drawing. Every apron, drip edge, sill
    pan, L- and Z-flashing on the sheet had its own fill painted out by its own outline.
    """
    width_in = (_caliper_width_in(points) if _is_convex(points)
                else _strip_width_in(points))
    return width_in * paper_in_per_model_in(scale) * 72.0


def _band_linewidth(points: Sequence[Pt], lw: float, scale: float | None) -> float:
    """Cap a cut band's outline at half its own printed width.

    **A band's outline may never be thicker than the band.** The roof taught this one: at
    3/4" = 1'-0" the A-ROOF stroke is 1.2 pt and the ventilated mat is 1.1 pt of printed
    thickness, so the two edge strokes met in the middle and the mat, the underlayment and
    the drip below them came out as one navy smear where the drawing's whole job was to say
    which sheet lies on which. This is a paper-space rule and needs a sheet to be true
    against, so a frameless scene is left alone: without a chosen scale there is no printed
    width to compare a stroke to.
    """
    if scale is None or len(points) < 3:
        return lw
    width_pt = _min_printed_width_pt(points, scale)
    if width_pt <= 0.0:
        return lw
    return max(_HAIRLINE_PT, min(lw, width_pt * 0.5))


def _stroke_pt(node: Polyline) -> tuple[str, float]:
    """A polyline's ink and printed weight: **its own lineweight when it set one, the
    layer's default otherwise.**

    A drawing with one weight per layer cannot say which of two things on the same layer is
    nearer, and that is the whole vocabulary a hidden-line elevation, a plan poché and a
    detail depend on — so a node's own weight, when set, must win over the layer default
    instead of being thrown away in favour of ``_LAYER_STYLE[layer]``.

    A layer whose default weight is ``0.0`` is a layer that is **not stroked** — ``A-AREA-IDEN``
    carries room identification, not linework — and stays unstroked whatever a node asks for.
    That entry is a suppression, not a thin pen.

    Either weight prints through ``lineweights.PRINTED``.
    """
    color, layer_pt = _LAYER_STYLE.get(node.layer, ("#333", 0.6))
    if layer_pt <= 0.0:
        return color, 0.0
    if "lineweight" not in node.model_fields_set:
        return color, printed_pt(layer_pt / _PT_PER_MM)
    return color, printed_pt(node.lineweight)
