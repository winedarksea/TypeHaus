"""The connections a detail draws, named with the mark the hardware schedule gives them."""

from __future__ import annotations

import re

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_components.ridge import ridge_beam_member
from typehaus.emit.draw.scene import IRNode, Polyline, Pt
from typehaus.emit.draw.view_index import view_index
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
    if not any(tag in drawn for tag, *_rest in _DRAWN):
        return []
    from typehaus.takeoff import hardware_takeoff

    marks = {row["role"]: (index, row["part_number"])
             for index, row in enumerate(hardware_takeoff(model), start=1)}
    sheet = view_index(model).cite("schedule.hardware")
    out = []
    for tag, role, where in _DRAWN:
        if tag not in drawn or role not in marks:
            continue
        mark, part = marks[role]
        ring = max(drawn[tag], key=lambda ring: ring[0][0])
        cited = f" (mark {mark} on {sheet})" if sheet else ""
        out.append(Callout(text=f"{part} {where}{cited}", at=_on(ring), label=True))
    return [*out, *_ridge_members(model, drawn)]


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
