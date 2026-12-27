"""Which openings an opening detail stands for, and how deep each one's unit is.

One detail is drawn per wall and kind of opening, from the first unit found there; the others
may be another product. So the detail names the unit it draws and lists every mark sent to it
by frame depth, off the figure the schedule prints, and ``cover_faults`` reads both back.
"""

from __future__ import annotations

import re

from typehaus.emit.draw.detail_components.geometry import condition_opening, condition_walls
from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.detail_derive import DerivedDetail, derive_detail_slices
from typehaus.emit.draw.detail_enlarged import ENLARGED_OVERLAYS
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.scene import ArchDimension, Scene, Text
from typehaus.emit.draw.typography import model_in_per_pt
from typehaus.quantities import M_PER_IN
from typehaus.resolve.detail_keys import detail_keys

UNSTATED = "Not stated"
_HEAD = "Covers, by"
_KEY_PT = 9.4
_KEY_LINE_PT = 12.5
_KEY_PAD_IN = 0.10        #: paper under the key, and over it
#: One row of the key, ``2 15/16": W3, W8``, however the sheet carries it.
_ROW = re.compile(r"""((?:\d[\d' /-]*"|Not stated)): (\w+(?:, \w+)*)""")
_LETTERED = re.compile(r'^(?P<depth>.+") frame(?: \((?P<mark>\S+)\))?$')


def is_enlarged(derived: DerivedDetail) -> bool:
    """Whether ``derived``'s recipe also prints an enlarged head and sill."""
    return getattr(derived.transition, "overlay", None) in ENLARGED_OVERLAYS


def key_peers(model, derived, opening) -> list:
    """The openings keyed on this detail, of the drawn one's class (a passage riding a door
    key is on the window schedule's rough-opening table)."""
    tags = {tag for cond, key, _kind in detail_keys(model)
            if key == derived.key and cond.kind.value == "opening_perimeter"
            for tag in cond.element_tags}
    return [o for o in model.openings if o.tag in tags and o.is_door == opening.is_door
            and (o.kind == "window") == (opening.kind == "window")]


def _outboard_leg(model, assembly: str) -> tuple:
    """(material, thickness) of an assembly's layers from its outermost stud outward."""
    found = model.plan.library.resolve_assembly(assembly)
    layers = list(getattr(found, "layers", ()))
    cores = [i for i, layer in enumerate(layers) if layer.function.value == "structure"]
    if not cores:
        return ()
    return tuple((layer.material_ref, round(layer.thickness.meters, 5))
                 for layer in layers[cores[-1]:])


def borrowed_detail(model, derived) -> DerivedDetail | None:
    """O5-104: a liner recipe (the plant room's) draws only the inside; its outboard leg is a
    standard wall's, so its head and sill are that wall's enlarged ones."""
    opening = condition_opening(model, derived.condition)
    walls = condition_walls(model, derived.condition)
    leg = _outboard_leg(model, walls[0].assembly) if walls else ()
    if opening is None or not leg or is_enlarged(derived):
        return None
    for other in derive_detail_slices(model):
        drawn = condition_opening(model, other.condition)
        hosts = condition_walls(model, other.condition)
        if (drawn is not None and hosts and drawn.kind == opening.kind and is_enlarged(other)
                and _outboard_leg(model, hosts[0].assembly) == leg):
            return other
    return None


def covered(model, derived) -> list:
    """Every opening sent to ``derived``: its own, then those of a detail that borrows it."""
    opening = condition_opening(model, derived.condition)
    if opening is None:
        return []
    found = key_peers(model, derived, opening)
    if derived.part is None:
        return found
    for other in derive_detail_slices(model):
        borrowed = borrowed_detail(model, other)
        if borrowed is not None and borrowed.key == derived.key:
            found += key_peers(model, other, condition_opening(model, other.condition))
    return found


def frame_depth_text(model, opening) -> str:
    """The frame depth of an opening's product as the schedules print it: a window type's, or
    a door's factory jamb; ``""`` where nothing states one."""
    if opening.kind == "window":
        spec = next((t for t in model.plan.library.window_types
                     if t.tag == opening.type_ref), None)
        depth = getattr(spec, "frame_depth", None)
        return dim_text(depth.inches) if depth is not None else ""
    doorway = opening.doorway
    placement = getattr(doorway, "exterior_placement", None)
    if placement is None or any("factory jamb depth" in gap for gap in doorway.unknown):
        return ""
    return dim_text(abs(placement.frame_outer_m - placement.frame_inner_m) / M_PER_IN)


def by_depth(model, openings) -> dict[str, str]:
    """``{'2 15/16"': "W3, W8"}``, the commonest depth first."""
    from typehaus.emit.draw.schedules.opening_facts import join_marks

    marks = opening_type_marks(model)
    groups: dict[str, list] = {}
    for opening in openings:
        groups.setdefault(frame_depth_text(model, opening) or UNSTATED, []).append(
            marks.get(opening.tag))
    ordered = sorted(groups.items(), key=lambda row: (row[0] == UNSTATED, -len(row[1]), row[0]))
    return {depth: join_marks(found) for depth, found in ordered}


def example_mark(model, derived, opening, value=None) -> str:
    """``" (W7)"`` where a string belongs to the drawn unit and not to every opening here;
    with ``value``, only where that figure differs between them."""
    openings = covered(model, derived)
    if value is not None:
        if len({value(o) for o in openings}) < 2:
            return ""
    elif len({o.type_ref for o in openings}) < 2:
        return ""
    mark = opening_type_marks(model).get(opening.tag)
    said = " ".join(filter(None, (mark, "example" if value is not None else "")))
    return f" ({said})" if said else ""


def cover_note(model, derived, opening) -> list[str]:
    """The whole-opening section's note: the marks it stands for and the one it draws."""
    from typehaus.emit.draw.schedules.opening_facts import join_marks

    marks = opening_type_marks(model)
    openings = covered(model, derived)
    found, drawn = join_marks(marks.get(o.tag) for o in openings), marks.get(opening.tag)
    if drawn is None or found == drawn:
        return []
    note = f"Covers {found} ({drawn} drawn)."
    depths = by_depth(model, openings)
    if len(depths) > 1 and not is_enlarged(derived):
        note += " Frame depth: " + "; ".join(
            f"{depth} at {said}" for depth, said in depths.items() if depth != UNSTATED) + "."
    return [note]


def cover_lines(model, derived) -> list[str]:
    """The key in an enlarged head or sill's cell."""
    opening = condition_opening(model, derived.condition)
    if derived.part is None or derived.part == "jamb" or opening is None:
        return []
    mark = opening_type_marks(model).get(opening.tag)
    what = "jamb" if opening.is_door else "frame"
    seats = {round(abs(o.window_seat.outer_m), 3) if o.window_seat is not None
             and o.window_seat.outer_m is not None else None for o in covered(model, derived)}
    depths = by_depth(model, covered(model, derived))
    # What changes from one to the next: the frame reaches further in, off one outer face.
    same = ", all from one outer face" if len(depths) > 1 and len(seats) == 1 and None not in \
        seats else ""
    return [f"{_HEAD} {what} depth{same}" + (f" ({mark} is drawn):" if mark else ":"),
            *(f"{depth}: {marks}" for depth, marks in
              depths.items())]


def with_cover_key(model, derived, scene: Scene) -> Scene:
    """``scene`` with its key in the lower left of its cell, under the drawing; in its notes
    where the drawing leaves no room for it there."""
    lines, frame, crop = cover_lines(model, derived), scene.frame, derived.view.crop
    if not lines or frame is None or crop is None:
        return scene
    per_in, pitch = 12.0 / frame.scale, _KEY_LINE_PT * model_in_per_pt(frame.scale)
    _x, _y, w, h = frame.viewport
    left, foot = frame.center[0] - w / 2.0 * per_in, frame.center[1] - h / 2.0 * per_in
    top = foot + _KEY_PAD_IN * per_in + len(lines) * pitch
    if top + _KEY_PAD_IN * per_in > min(c.xy_m[1] for c in crop) / M_PER_IN:
        return scene.model_copy(update={"notes": (*scene.notes, "\n".join(lines))})
    key = tuple(Text(anchor=(left + 0.05 * per_in, top - (i + 0.5) * pitch), content=line,
                     height_pt=_KEY_PT, layer="A-ANNO-TEXT")
                for i, line in enumerate(lines))
    return scene.model_copy(update={"nodes": (*scene.nodes, *key)})


def scheduled_depth_only(model, opening, scene: Scene) -> Scene:
    """``scene`` without a frame string that measures other than the schedule prints."""
    want = frame_depth_text(model, opening)
    return scene.model_copy(update={"nodes": tuple(
        node for node in scene.nodes if not (
            isinstance(node, ArchDimension) and (found := _LETTERED.match(node.text or ""))
            and found["depth"] != want))})


def cover_faults(model, derived, scene: Scene) -> list[tuple[str, str]]:
    """``(mark, what disagrees)``: every row the schedule sends to this enlarged detail must
    find its own depth lettered here, and the drawn unit must measure what its row says."""
    from typehaus.emit.draw.callouts import detail_view_id
    from typehaus.emit.draw.schedules.opening_facts import detail_refs
    from typehaus.emit.draw.view_index import view_index

    here = view_index(model).cite(detail_view_id(derived))
    opening = condition_opening(model, derived.condition)
    if derived.part is None or opening is None or not here:
        return []
    marks = opening_type_marks(model)
    said: dict[str, set[str]] = {}
    for line in [n.content for n in scene.nodes if isinstance(n, Text)] + [
            note for note in scene.notes if note.startswith(_HEAD)]:
        for depth, found in _ROW.findall(line):
            for mark in found.split(", "):
                said.setdefault(mark, set()).add(depth)
    faults = []
    refs = detail_refs(model)
    for other in model.openings:
        ref, mark = refs.get(other.tag), marks.get(other.tag)
        if ref is None or mark is None or here not in (ref.head, ref.sill):
            continue
        want = frame_depth_text(model, other) or UNSTATED
        if said.get(mark) != {want}:
            faults.append((mark, f"the schedule says {want}, {here} says "
                           + (" and ".join(sorted(said.get(mark, ()))) or "nothing")))
    for node in scene.nodes:
        match = _LETTERED.match(node.text or "") if isinstance(node, ArchDimension) else None
        want = frame_depth_text(model, opening)
        if match is not None and match["depth"] != want:
            faults.append((marks.get(opening.tag) or "the drawn unit",
                           f"the schedule says {want or 'nothing'}, the drawing at {here} "
                           f"measures {match['depth']}"))
    return list(dict.fromkeys(faults))

