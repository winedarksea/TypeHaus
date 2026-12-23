"""The connections a detail draws, named with the mark the hardware schedule gives them."""

from __future__ import annotations

import re

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_components.ridge import ridge_beam_member
from typehaus.emit.draw.detail_strap import strap_words
from typehaus.emit.draw.hardware_marks import hardware_items
from typehaus.emit.draw.scene import IRNode, Polyline, Pt
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.roof_ridge_closure import RIDGE_PLATE_CONNECTION
from typehaus.resolve.model import ResolvedModel

#: What the overlay drew -> the take-off role it stands for, and where it goes.
_DRAWN = (
    ("ridge-strap", "ridge_plate_strap", "strap over the peak, each opposing joist pair"),
    ("ridge-h8", "ijoist_roof_tie", "tie, joist to plate, each joist, through the web stiffener"),
    ("ridge-plate-screw", "ridge_plate_screw", "screws, ridge plate to the wall's top plates"),
)


def hardware_callouts(model: ResolvedModel, nodes: list[IRNode]) -> list[Callout]:
    """One callout per connection drawn; a part the take-off does not count is not named."""
    drawn: dict[str, list[tuple[Pt, ...]]] = {}
    for node in nodes:
        if isinstance(node, Polyline) and node.tag:
            drawn.setdefault(node.tag.removeprefix("detail-component:"), []).append(node.points)
    straps = [s for s in model.embedded_straps if s.tag in drawn]
    if not straps and not any(tag in drawn for tag, *_rest in _DRAWN):
        return []
    marks = {row["role"]: (item.mark, item.part)
             for item in hardware_items(model) for row in item.rows}
    sheet = view_index(model).cite("schedule.hardware")
    out = []
    for tag, role, where in _DRAWN:
        if tag not in drawn or role not in marks:
            continue
        mark, part = marks[role]
        ring = max(drawn[tag], key=lambda ring: ring[0][0])
        cited = f" ({mark} on {sheet})" if sheet else ""
        out.append(Callout(text=f"{part} {where}{cited}", at=_on(ring), label=True))
    of_part = {item.part: item.mark for item in hardware_items(model)}
    for part in dict.fromkeys(s.part for s in straps):
        strap = next(s for s in straps if s.part == part)
        ring = min(drawn[strap.tag], key=lambda r: min(z for _u, z in r))
        cited = f" ({of_part[part]} on {sheet})" if sheet and part in of_part else ""
        out.append(Callout(text=f"{part} hold-down strap, cast in the wall, "
                                f"{strap_words(model, strap)}{cited}",
                           at=_cast(ring, strap.line_z_m / M_PER_IN), label=True))
    return [*out, *_ridge_members(model, drawn)]


def _cast(ring: tuple[Pt, ...], line: float) -> Pt:
    """Half way down the leg in the concrete, below its embedment ``line``."""
    shape = Polygon(ring).buffer(0)
    u0, low, u1, _top = shape.bounds
    leg = shape.intersection(box(u0, (low + line) / 2.0 - 0.5, u1, (low + line) / 2.0 + 0.5))
    if leg.is_empty:
        return _on(ring)
    at = leg.representative_point()
    return (at.x, at.y)


def _ridge_members(model: ResolvedModel, drawn) -> list[Callout]:
    """The bearing plate, the stiffeners and the closure block of a plate-borne ridge."""
    out = []
    plate = next((m for r in model.roofs if (m := ridge_beam_member(r)) is not None
                  and m.connection == RIDGE_PLATE_CONNECTION and m.child_key in drawn), None)
    if plate is None:
        return []
    size = re.sub(r"\.5(?=\D|$)", " 1/2", plate.profile).replace("x", " x ")
    out.append(Callout(text=f"{size} ridge plate, beveled top, bears on the wall",
                       at=_middle(drawn[plate.child_key][0]), label=True))
    stiff = [ring for tag, rings in drawn.items() if tag.endswith("-ridge-stiffener")
             for ring in rings]
    if stiff:
        out.append(Callout(text="Beveled web stiffeners, each joist, both sides of the web",
                           at=_middle(min(stiff, key=lambda ring: ring[0][0])), label=True))
    if "ridge-closure" in drawn:
        out.append(Callout(text="Closure block between joists, beyond",
                           at=_middle(drawn["ridge-closure"][0]), label=True))
    return out


def _on(ring: tuple[Pt, ...]) -> Pt:
    """A point on the part itself: a bent strap's middle is air."""
    shape = Polygon(ring).buffer(0)
    point = Point(_middle(ring))
    if shape.is_empty or shape.contains(point):
        return (point.x, point.y)
    a, _z0, c, _z1 = shape.bounds
    chord = shape.intersection(LineString([(a + 0.8 * (c - a), _z0 - 1.0),
                                           (a + 0.8 * (c - a), _z1 + 1.0)]))
    inside = chord.centroid if not chord.is_empty else shape.representative_point()
    return (inside.x, inside.y)


def _middle(ring: tuple[Pt, ...]) -> Pt:
    us, zs = [u for u, _z in ring], [z for _u, z in ring]
    return ((min(us) + max(us)) / 2.0, (min(zs) + max(zs)) / 2.0)
