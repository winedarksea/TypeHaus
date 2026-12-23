"""What a wall is built of beyond its studs, its R-value and its gypsum: the words that keep two
walls a builder builds differently from reading as one type.
"""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedLayer, ResolvedModel, ResolvedWall
from typehaus.takeoff.stone_pieces import inches_text

_COATING_M = 0.02 * M_PER_IN
#: What a room-side layer is called out for; gypsum and insulation have columns of their own.
_LINING = ("finish", "furring", "sheathing")
#: Never told apart by these: a coat, a gap, and the siding, which has its own rule.
_UNSAID = ("structure", "airgap", "cladding")
_ENGINEERED = {"laminated strand lumber": "LSL", "laminated veneer lumber": "LVL",
               "parallel strand lumber": "PSL"}


def room_sides(wall: ResolvedWall, outside: bool) -> list[list[ResolvedLayer]]:
    """The layers each side of the core, room face first; an outside wall has one such side."""
    layers = [layer for layer in wall.layers if layer.thickness_m > _COATING_M]
    core = next((i for i, layer in enumerate(layers) if layer.function == "structure"), 0)
    sides = [layers[:core], layers[core + 1:][::-1]]
    if outside:
        clad = next((i for i, side in enumerate(sides)
                     if any(layer.function == "cladding" for layer in side)), 1)
        del sides[clad]
    return sides


def stud_word(library, wall: ResolvedWall) -> str:
    """``LSL``, ``treated``, or ``""`` for the common stud."""
    core = next((la for la in wall.layers if la.function == "structure"), None)
    material = library.material(core.material_ref) if core is not None else None
    if material is None:
        return ""
    if getattr(material, "preservative_treated", False):
        return "treated"
    return next((short for name, short in _ENGINEERED.items()
                 if material.name.lower().startswith(name)), "")


def lining_words(model: ResolvedModel, wall: ResolvedWall, outside: bool) -> str:
    """``Resilient channel, one face``: what hangs on the studs besides gypsum."""
    library = model.plan.library
    said = _LINING[:2] if outside else _LINING
    sides = []
    for side in room_sides(wall, outside):
        words = dict.fromkeys(_said(model, layer) for layer in side
                              if layer.function in said and not _gypsum(library, layer))
        if words:
            sides.append(" on ".join(words))
    if len(sides) == 2 and sides[0] == sides[1]:
        return f"{_upper(sides[0])}, both faces"
    where = "room face" if outside else "one face"
    return "; ".join(f"{_upper(side)}, {where}" for side in sides)


def layer_words(model: ResolvedModel, wall: ResolvedWall) -> frozenset[str]:
    """Every layer that could tell this wall from one that otherwise reads alike."""
    out = set()
    for layer in wall.layers:
        if layer.function in _UNSAID or layer.thickness_m <= _COATING_M \
                and layer.function != "membrane":
            continue
        gypsum = _gypsum(model.plan.library, layer)
        out.add(f"{inches_text(_sixteenth(layer))} gypsum board" if gypsum
                else _said(model, layer))
    return frozenset(out)


def in_foam_forms(wall: ResolvedWall) -> bool:
    """Concrete poured between foam forms that stay: one foam on both faces of the core."""
    layers = wall.depth_layers()
    core = next((i for i, la in enumerate(layers) if la.function == "structure"), 0)
    beside: Sequence[ResolvedLayer] = (*layers[max(core - 1, 0):core], *layers[core + 1:core + 2])
    return len(beside) == 2 and beside[0].function == "insulation" \
        and beside[0].material_ref == beside[1].material_ref


def _gypsum(library, layer: ResolvedLayer) -> bool:
    return getattr(library.material(layer.material_ref), "gypsum_type", None) is not None


def _said(model: ResolvedModel, layer: ResolvedLayer) -> str:
    from typehaus.emit.draw.section_keys import _sheet, _words
    from typehaus.emit.draw.view_titles import _NOMINAL

    material = model.plan.library.material(layer.material_ref)
    if layer.function == "furring":
        if getattr(material, "hatch", "") == "lumber":
            depth = layer.thickness_m / M_PER_IN
            return f"{_NOMINAL.get(round(depth, 2)) or inches_text(_sixteenth(layer))} furring"
        words = _words(model, layer.material_ref)
        if words[:1].isdigit():   # a product whose name opens with its depth
            return words
    if layer.function == "membrane" or layer.is_cavity:
        return _words(model, layer.material_ref)
    return _sheet(model, layer.material_ref, layer.thickness_m / M_PER_IN)


def _sixteenth(layer: ResolvedLayer) -> float:
    return round(layer.thickness_m / M_PER_IN * 16.0) / 16.0


def _upper(text: str) -> str:
    return text[:1].upper() + text[1:]
