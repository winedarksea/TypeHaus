"""The order an exterior opening is flashed in, and the parts a detail of one names.

Every step stands for a piece the model resolves round the opening, and every size is the one
its geometry is built at (``FLASHING``). A piece that is not there takes no step.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_components.door_pan import has_installed_pan
from typehaus.emit.draw.detail_components.geometry import (
    is_weather_exposed,
    layer_intervals,
    outermost_with_function,
)
from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.layer_words import _words
from typehaus.emit.draw.scene import IRNode, Polyline
from typehaus.emit.draw.schedules.component_words import material_name
from typehaus.emit.draw.section_poche import _polygon, _thickness
from typehaus.quantities import M_PER_IN
from typehaus.resolve.flashing_config import FLASHING
from typehaus.resolve.model import ResolvedModel

PAN, MEMBRANE = "opening_sill_pan", "opening_flashing_membrane"
HEAD, BAR, BUCK = "opening_head_flashing", "opening_termination_bar", "opening_buck"
ORDER_HEAD = "Flashing order:"
_HEAD_TRIM = ("OPENING_HEAD_CAP", "OPENING_HEAD", "OPENING_HEAD_DRIP_FLASHING",
              "DOOR_HEAD_CUSTOM")


@dataclass(frozen=True)
class Step:
    key: str        #: "pan", "membrane", "foam", "unit", "head" or "strip"
    words: str


def _in(meters: float) -> str:
    return dim_text(meters / M_PER_IN)


def parts_of(model: ResolvedModel, opening) -> dict[str, object]:
    """``category or product -> solid`` of what is resolved round ``opening``."""
    out: dict[str, object] = {}
    for solid in model.solids:
        if solid.host_ref == opening.tag:
            out.setdefault(solid.category, solid)
            if solid.product:
                out.setdefault(solid.product, solid)
    return out


def flashing_steps(model: ResolvedModel, wall, opening) -> list[Step]:
    """The steps in lapping order, low before high; none where nothing keeps water out."""
    from typehaus.resolve.concrete_window_buck import concrete_window_frame
    from typehaus.resolve.opening_flashing import opening_flashing_frame

    parts = parts_of(model, opening)
    membrane = parts.get(MEMBRANE)
    # A wall with no weather face draws none of it, so no order is given there.
    if membrane is None or not (BUCK in parts or is_weather_exposed(wall)):
        return []
    frame = opening_flashing_frame(model, wall, opening) \
        or concrete_window_frame(model, wall, opening)
    if frame is None:
        return []
    skin = material_name(model, membrane.material)
    pan = parts.get(PAN)
    same = pan is not None and pan.material == membrane.material
    sill = [Step("pan", f"Sill pan of {material_name(model, pan.material)}: back dam "
                 f"{_in(FLASHING.back_dam_m)} high, {_in(FLASHING.end_dam_m)} up each jamb, "
                 "sloped to drain out")] if pan is not None else _door_pan(model, opening)
    if same and not frame.outie:
        skin = "the same membrane"
    elif same:
        sill = [Step("pan", sill[0].words.replace(skin, "the same membrane"))]
    if BUCK in parts:
        buck = [Step("membrane", f"Jambs, then head: {skin} from the buck onto the wall's "
                     "waterproofing" + (", over the pan's turned-up ends" if sill else ""))]
        bar = [Step("head", f"Termination bar over the cut edge of the "
                    f"{_drain_board(model, wall)} above the head")] if BAR in parts else []
        return [*sill, *buck, Step("unit", "Set the window or door"), *bar]
    sheath, water = _face(model, wall, "sheathing"), _water(model, wall)
    if frame.outie:
        on = "the buck" if frame.buck else "the faces of the opening"
        first = [Step("membrane", f"Before the foam: {skin} on {on} and "
                      f"{_in(FLASHING.raccoon_band_m)} onto the {sheath}, all round"),
                 Step("foam", f"{water[:1].upper()}{water[1:]}, lapped over that membrane"), *sill]
    else:
        over = ", over the pan's turned-up ends" if sill else ""
        first = [*sill, Step("membrane", f"Jambs, then head: {skin} on the faces of the opening "
                             f"and {_in(FLASHING.perimeter_lap_m)} onto the {water}{over}")]
    steps = [*first, Step("unit", "Set the window or door")]
    head = parts.get(HEAD) or next((parts[p] for p in _HEAD_TRIM if p in parts), None)
    if head is not None:
        steps += [Step("head", f"Head flashing: {material_name(model, head.material)}, its back "
                       f"leg flat on the {water}"),
                  Step("strip", f"Strip of {skin} over that back leg: "
                       f"{_in(FLASHING.head_strip_lap_m)} down the metal and "
                       f"{_in(FLASHING.head_strip_lap_m)} up the {water}")]
    return steps


def _door_pan(model: ResolvedModel, opening) -> list[Step]:
    """The pan that comes with a catalog sill, in the material its installation names."""
    if not has_installed_pan(model, opening):
        return []
    sill = opening.doorway.exterior_placement.specification.catalog_installation
    return [Step("pan", f"Sill pan of {_words(model, sill.pan_material_ref)}: turned up at the "
                 "back and at each jamb, under the sill, draining out")]


def _face(model: ResolvedModel, wall, function: str) -> str:
    layers = [la for la in wall.depth_layers() if la.function == function and la.material_ref]
    return _words(model, layers[-1].material_ref) if layers else "wall"


def _water(model: ResolvedModel, wall) -> str:
    """The layer the wall sheds water on, as a crew names it."""
    layers = [la for la in wall.depth_layers() if "water" in la.control
              and la.function != "cladding" and la.material_ref]
    return _words(model, layers[-1].material_ref) if layers else _face(model, wall, "sheathing")


def _drain_board(model: ResolvedModel, wall) -> str:
    found = next((la for la in wall.layers if la.function == "drainage"), None)
    return _words(model, found.material_ref) if found is not None else "drainage board"


def opening_of(model: ResolvedModel, derived) -> tuple | None:
    """``(wall, opening)`` of an opening's detail."""
    from typehaus.emit.draw.detail_derive import _condition_opening, _host_wall

    if derived is None or derived.condition.kind.value != "opening_perimeter":
        return None
    opening = _condition_opening(model, derived.condition)
    wall = _host_wall(model, derived.condition)
    return (wall, opening) if opening is not None and wall is not None else None


def order_note(steps: list[Step]) -> list[str]:
    """The numbered list among a detail's notes, one note of several lines."""
    return ["\n".join([ORDER_HEAD, *(
        f"{i}. {step.words}." for i, step in enumerate(steps, 1))])] if len(steps) > 1 else []


def flashing_notes(model: ResolvedModel, derived) -> list[str]:
    """The order for a cut that draws the pieces: a door inside a garage passes no cladding."""
    here = opening_of(model, derived)
    if here is None or not (BUCK in parts_of(model, here[1]) or outermost_with_function(
            layer_intervals(here[0], derived.direction, derived.station), "cladding")):
        return []
    return order_note(flashing_steps(model, *here))


def step_of(steps: list[Step], key: str) -> str:
    """`` (step 2)`` where the order holds that part."""
    at = next((i for i, step in enumerate(steps, 1) if step.key == key), None)
    return f" (step {at})" if at is not None and len(steps) > 1 else ""


def part_labels(model: ResolvedModel, wall, opening, nodes: Iterable[IRNode]) -> list[Callout]:
    """The pan, the buck, the head flashing and the stool of a head or sill, where drawn."""
    steps = flashing_steps(model, wall, opening)
    found: dict[str, Polyline] = {}
    for node in nodes:
        if isinstance(node, Polyline) and node.tag and node.points:
            for name, tags in _DRAWN.items():
                if re.match(tags, node.tag) and _size(node) > _size(found.get(name)):
                    found[name] = node
    out = []
    if steps and "pan" in found:
        out.append(Callout(text=f"Sill pan{step_of(steps, 'pan')}", at=_flat_at(found["pan"]),
                           label=True))
    if "head" in found and steps:
        out.append(Callout(text=f"Head flashing{step_of(steps, 'head')}",
                           at=_flat_at(found["head"]), label=True))
    if "buck" in found:
        out.append(Callout(text=buck_words(model, opening, found["buck"]),
                           at=_middle(found["buck"].points), label=True))
    stool = next((s for s in model.window_stools if s.window_ref == opening.tag), None)
    if stool is not None and "stool" in found:
        wood = material_name(model, stool.material_ref)
        out.append(Callout(text=f"{_in(stool.thickness_m)} {wood} stool",
                           at=_middle(found["stool"].points), label=True))
    return out


_DRAWN = {"pan": r"detail-component:opening-sill-pan$",
          "head": r"detail-component:opening-head-(flashing|cap)$",
          "buck": r"(buck-(sill|head)-\d|detail-component:opening-buck$)",
          "stool": r"detail-component:opening-unit-stool"}


def buck_words(model: ResolvedModel, opening, node: Polyline) -> str:
    """``3/8" plywood buck``: the piece drawn, by its own thickness."""
    solid = parts_of(model, opening).get(BUCK)
    stock = "treated" if solid is not None else "plywood"
    ring = _polygon(node.points)
    assert ring is not None
    return f"{dim_text(round(_thickness(node.points) * 16) / 16)} {stock} buck"


def _size(node: Polyline | None) -> float:
    if node is None:
        return -1.0
    us, zs = [u for u, _z in node.points], [z for _u, z in node.points]
    return max(us) - min(us) + max(zs) - min(zs)


def _flat_at(node: Polyline) -> tuple[float, float]:
    """The middle of a bent sheet's longest flat run."""
    points, half = node.points, len(node.points) // 2
    if node.closed and len(points) == 2 * half and half > 1:   # drawn as its middle line
        points = tuple(((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0) for a, b in zip(
            points[:half], reversed(points[half:]), strict=True))
    runs = zip(points, points[1:], strict=False)
    a, b = max(runs, key=lambda r: abs(r[1][0] - r[0][0]))
    return (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0


def _middle(ring) -> tuple[float, float]:
    us, zs = [u for u, _z in ring], [z for _u, z in ring]
    return (min(us) + max(us)) / 2.0, (min(zs) + max(zs)) / 2.0
