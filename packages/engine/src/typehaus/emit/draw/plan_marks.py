"""Opening schedule marks and their bubbles.

Full authoring tags are under the writers' 4 pt legibility floor at any plan scale, so the
drawing marks *which schedule row*, not the tag, and the schedule says the rest.

**One mark per (type, RO, frame)** (C7-E3): the number is the type's (``D1..Dn``, ``W1..Wn``
by sorted type tag), and a type built at more than one rough opening or frame takes a letter
per variant (``D13a``, ``D13b``), sorted by size. A bubble therefore resolves to rows that
are all one unit at one RO, and the letters of one type never renumber another type. An
opening with no ``type_ref`` gets no mark — A-601 prints ``RO`` for it and nothing is drawn.

The bubble is a ``Polyline``, not a ``Symbol``: both writers dispatch symbols by name off a
closed vocabulary (``SYMBOL_NAMES_WITH_DEDICATED_GLYPH``) and an unlisted name is drawn as
a *window glass bar*, not as nothing — so a new glyph is a writer change, and a mark bubble
does not need one. A circle reads window, a hexagon reads door, which is the ordinary
split.
"""

from __future__ import annotations

import math

from shapely.geometry import Point, Polygon

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.scene import Polyline, SceneBuilder, Text
from typehaus.emit.draw.typography import CHAR_ASPECT, TAG_PT, model_in_per_pt
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.model_window_seat import window_frame_dimensions

MARK_LAYER = "A-ANNO-SYMB"

#: Radius of a mark bubble, model inches — sized to hold a three-character mark at
#: ``TAG_PT`` at the scale plan annotation reserves against.
BUBBLE_RADIUS_IN = 3.0 * TAG_PT * CHAR_ASPECT * model_in_per_pt(PLAN_RESERVATION_SCALE)

#: How far off the wall a bubble's centre stands, meters — clear of the glazing bar and of
#: the door leaf, on the wall's outward normal.
BUBBLE_STANDOFF_M = 0.30

_CIRCLE_SEGMENTS = 16


def opening_type_marks(model: ResolvedModel) -> dict[str, str]:
    """``opening tag -> mark`` for every typed opening: ``D13``, or ``D13a`` where the type
    has more than one (RO, frame) variant."""
    variants: dict[str, set[tuple]] = {}
    for opening in model.openings:
        if opening.type_ref is not None:
            variants.setdefault(opening.type_ref, set()).add(_variant(opening))
    is_door = {o.type_ref: o.is_door for o in model.openings if o.type_ref is not None}
    marks: dict[tuple[str, tuple], str] = {}
    for prefix, door in (("D", True), ("W", False)):
        tags = sorted(tag for tag in variants if is_door[tag] is door)
        for index, tag in enumerate(tags, start=1):
            keys = sorted(variants[tag], key=lambda k: tuple(-1 if v is None else v
                                                             for v in k))
            for letter, key in zip("abcdefghijklmnopqrstuvwxyz", keys, strict=False):
                marks[tag, key] = f"{prefix}{index}" + (letter if len(keys) > 1 else "")
    return {o.tag: marks[o.type_ref, _variant(o)]
            for o in model.openings if o.type_ref is not None}


def _variant(opening) -> tuple:
    """(RO, frame, jamb) in sixteenths: what makes two openings of one type different rows.
    An extended jamb is a different order line from the same stock set as-is."""
    def sixteenths(*lengths_m: float | None) -> tuple[int | None, ...]:
        return tuple(None if v is None else round(v / M_PER_IN * 16) for v in lengths_m)

    sizing = opening.sizing
    if sizing is None:
        frame = window_frame_dimensions(opening)
        return sixteenths(opening.width_m, opening.height_m,
                          *(frame[:2] if frame is not None else (None, None)))
    unit = sizing.installed_unit or (None, None)
    return (*sixteenths(sizing.rough_w_m, sizing.rough_h_m, *unit, sizing.jamb_stock_m,
                        sizing.jamb_extension_m or None), sizing.jamb_material_ref or "",
            sizing.extension_material_ref or "")


def preferred_normal(center: tuple[float, float], normal: tuple[float, float],
                     rooms: list[Polygon]) -> tuple[float, float]:
    """Which side of the wall the bubble goes on: the side that lands in a room.

    ``wall_frame``'s normal is the wall's own left-hand normal, not an outward one — it
    follows the authored axis direction, so on catlin's west wall it points out of the
    building and on the east wall it points into it. Taking it as given put four window
    bubbles out in the west dimension tier and the rest inside. A bubble belongs on the
    occupied side, so the test is occupancy: prefer whichever offset point falls inside a
    room on this storey, and keep the wall's own normal when neither or both do (an
    exterior wall with unbuilt space each side has no better answer).
    """
    plus = Point(center[0] + normal[0] * BUBBLE_STANDOFF_M,
                 center[1] + normal[1] * BUBBLE_STANDOFF_M)
    minus = Point(center[0] - normal[0] * BUBBLE_STANDOFF_M,
                  center[1] - normal[1] * BUBBLE_STANDOFF_M)
    in_plus = any(room.contains(plus) for room in rooms)
    in_minus = any(room.contains(minus) for room in rooms)
    return (-normal[0], -normal[1]) if in_minus and not in_plus else normal


def emit_opening_mark(b: SceneBuilder, mark: str, center: tuple[float, float],
                      normal: tuple[float, float], is_door: bool,
                      uid: str) -> tuple[float, float, float, float]:
    """Draw one bubbled mark standing off ``center`` along the wall's outward ``normal``.

    Returns the bubble's ``(minx, miny, maxx, maxy)`` box in metres. A mark stands *into*
    the room it serves, which is where the room's own label block sits, and on catlin's
    main floor ``CLG 8'-11 1/2"`` ran straight through ``D14``. The block is the thing that
    can move — a mark is tied to its opening — so the block is the thing that gets told
    where the bubbles are.
    """
    at = (center[0] + normal[0] * BUBBLE_STANDOFF_M,
          center[1] + normal[1] * BUBBLE_STANDOFF_M)
    ux, uz = _in(at)
    sides = 6 if is_door else _CIRCLE_SEGMENTS
    # A hexagon is drawn point-up so it cannot be mistaken for the circle at small scale.
    phase = math.pi / 2 if is_door else 0.0
    points = tuple(
        (ux + BUBBLE_RADIUS_IN * math.cos(phase + 2 * math.pi * i / sides),
         uz + BUBBLE_RADIUS_IN * math.sin(phase + 2 * math.pi * i / sides))
        for i in range(sides)
    )
    b.add(Polyline(points=points, layer=MARK_LAYER, closed=True, lineweight=REFERENCE, uid=uid))
    b.add(Text(anchor=(ux, uz), content=mark, height_pt=TAG_PT,
               layer=MARK_LAYER, align="center"))
    radius_m = BUBBLE_RADIUS_IN * M_PER_IN
    return (at[0] - radius_m, at[1] - radius_m, at[0] + radius_m, at[1] + radius_m)
