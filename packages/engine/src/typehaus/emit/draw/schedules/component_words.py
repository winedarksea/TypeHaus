"""Envelope components and equipment in plain words, for the general and energy sheets."""

from __future__ import annotations

import re
from collections.abc import Iterable

from typehaus.emit.draw.foundation_marks import foundation_marks, mark_list, mark_order
from typehaus.emit.draw.foundation_schedule import _layer_thickness
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.schedules.opening_facts import NONE, product_name, short_name
from typehaus.emit.draw.sheet_style import us_spelling
from typehaus.emit.draw.typography import inches_fraction
from typehaus.emit.draw.view_titles import _assembly_words, roof_name, sentence, storey_name
from typehaus.resolve.model import ResolvedModel, ResolvedRoom

_FEW_ROOMS = 2
_QUALIFIER = re.compile(r"[,(;:]| / | - ")
_ASIDE = re.compile(r"^(\S+)\s*\([^)]*\)(?=\s+\w)")   #: "Blown (loose-fill) fiberglass"


def join_words(names: Iterable[str]) -> str:
    listed = list(dict.fromkeys(names))
    return " and ".join([", ".join(listed[:-1]), listed[-1]] if len(listed) > 1 else listed)


def material_name(model: ResolvedModel, ref: str | None) -> str:
    """A material's catalog name up to its first qualifier; never its key."""
    found = model.plan.library.material(ref or "")
    name = found.name if found is not None else (ref or "").replace("-", " ")
    name = us_spelling(_QUALIFIER.split(_ASIDE.sub(r"\1", name))[0].strip())
    first, _, rest = name.partition(" ")  # a common noun takes no capital, a maker keeps its own
    common = first[1:].islower() and not any(c.isupper() for c in rest)
    return (name[:1].lower() + name[1:] if common else name) or NONE


def cladding_name(model: ResolvedModel, ref: str) -> str:
    assembly = model.plan.library.resolve_assembly(ref)
    layers = reversed(assembly.layers) if assembly is not None else ()
    found = next((la for la in layers if la.function.value == "cladding"), None)
    return material_name(model, found.material_ref) if found is not None else ""


def assembly_name(model: ResolvedModel, ref: str) -> str:
    """``2x6 wall with PBR panel``; a framed deck or roof by its members."""
    assembly = model.plan.library.resolve_assembly(ref)
    core = next((la for la in assembly.layers if la.function.value == "structure"), None) \
        if assembly is not None else None
    if core is not None and core.name in ("rafter", "truss", "joist"):
        return (f"{inches_fraction(core.thickness.inches)} "
                f"{'trusses' if core.name == 'truss' else f'{core.name}s'}")
    named, clad = sentence(_assembly_words(model, ref)), cladding_name(model, ref)
    return (f"{named.split(' with ')[0]} with {clad}" if " with " in named and clad
            else named) or NONE


def insulation_words(model: ResolvedModel, ref: str) -> str:
    """Every insulating layer, inside first: ``5 1/2" mineral wool in the framing``."""
    assembly = model.plan.library.resolve_assembly(ref)
    if assembly is None:
        return NONE
    said: dict[tuple[str, str, str], int] = {}

    def add(material: str, thick: str, where: str) -> None:
        name, found = material_name(model, material), model.plan.library.material(material)
        if found is not None and not any(word.islower() for word in name.split()):
            # A product's name alone does not say what it is: take its next words too.
            more = _QUALIFIER.split(us_spelling(found.name))[1:2]
            name = ", ".join([name, *(word.strip() for word in more if word.strip())])
        key = (thick, name, where)
        said[key] = said.get(key, 0) + 1

    for layer in assembly.layers:
        for fill in layer.cavity_fills:
            depth = fill.thickness or layer.thickness
            add(fill.material_ref, inches_fraction(depth.inches), " in the framing")
        if layer.function.value == "insulation":
            add(layer.material_ref, _layer_thickness(layer), "")
    return ", ".join((f"{count} layers of " if count > 1 else "") + f"{thick} {name}{where}"
                     for (thick, name, where), count in said.items()) or "None"


def wall_marks(model: ResolvedModel, ref: str) -> str:
    """The foundation plan's marks of the walls built to ``ref``."""
    marks = foundation_marks(model).wall
    found = {marks[w.tag] for w in model.walls if w.assembly == ref and w.tag in marks}
    return mark_list(sorted(found, key=mark_order)) if found else ""


def walls_where(model: ResolvedModel, ref: str) -> str:
    """The rooms the walls of ``ref`` enclose where they are few, else the levels."""
    return wall_places(model, {w.tag for w in model.walls if w.assembly == ref})


def wall_places(model: ResolvedModel, tags: set[str], few: int = _FEW_ROOMS) -> str:
    """The rooms these walls bound, up to ``few`` of them, else their levels."""
    levels = [s.tag for s in sorted(model.plan.storeys, key=lambda s: s.elevation.meters)
              if any(w.tag in tags and w.storey == s.tag for w in model.walls)]
    rooms = [r.tag for r, walls in memo(model, "walls round rooms", lambda: _room_walls(model))
             if r.storey in levels and not walls.isdisjoint(tags)]
    if 0 < len(rooms) <= few:
        return sentence(join_words(dict.fromkeys(room_name(model, r).lower() for r in rooms)))
    return sentence(join_words(storey_name(s).lower() for s in levels)) or NONE


def _room_walls(model: ResolvedModel) -> list[tuple[ResolvedRoom, frozenset[str]]]:
    from typehaus.resolve.room_walls import bounding_walls

    return [(r, frozenset(w.tag for w, _span in bounding_walls(model, r))) for r in model.rooms]


def level_words(model: ResolvedModel, tags: set[str]) -> str:
    """The levels these elements are drawn on."""
    return sentence(join_words(
        storey_name(s.tag).lower()
        for s in sorted(model.plan.storeys, key=lambda s: s.elevation.meters)
        if any(e.tag in tags for e in model.plan.storey_elements(s.tag)))) or NONE


def roofs_where(model: ResolvedModel, ref: str) -> str:
    return join_words(roof_name(model, r.tag) for r in model.roofs if r.assembly == ref) or NONE


def slab_words(model: ResolvedModel, tag: str) -> tuple[str, str, str]:
    """``(name, foundation plan mark, assembly)`` of a slab on the ground."""
    from typehaus.emit.draw.foundation_schedule import slab_use

    solid = next((s for s in model.solids if s.tag == tag), None)
    if solid is None:
        return "Slab", "", ""
    return slab_use(model, solid), foundation_marks(model).slab.get(tag, ""), solid.assembly or ""


def equipment_name(model: ResolvedModel, spec) -> str:
    """The product as it is ordered, or the type's own first words."""
    named = product_name(model, spec.product_ref) if spec.product_ref else NONE
    return named if named != NONE else short_name(spec.name)


def place_of(model: ResolvedModel, element) -> str:
    room = getattr(element, "room", None)
    return room_name(model, room) if room else "Outside"


def place_words(model: ResolvedModel, text: str) -> str:
    """Authored text with each room tag in it as the room's name."""
    for room in sorted(model.rooms, key=lambda r: -len(r.tag)):
        text = text.replace(room.tag, room_name(model, room.tag).lower())
    return text


def level_order(model: ResolvedModel, storey: str | None) -> float:
    return next((s.elevation.meters for s in model.plan.storeys if s.tag == storey), 0.0)
