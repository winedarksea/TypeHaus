"""What kind of wall is this? — the assembly predicates every construction finder asks.

A finder's ``applies_to`` predicate is nearly always a question about the *layers* of the
two assemblies meeting at a junction: is this concrete, is it real unit masonry (and not an
ICF core wearing a ``MasonrySpec``), which layer is the stud, which is the continuous
exterior insulation, which is the sauna's vapour liner. Those readings are shared here so
two finders cannot disagree about what "concrete" means — the foam return and the sill
plate must select the same set of walls or one of them bills a return that is not there.
"""

from __future__ import annotations

from typehaus.model.assembly import Assembly
from typehaus.model.enums import ControlLayer, LayerFunction
from typehaus.resolve.assembly_material import is_concrete, mineral_body


# --- assembly characterisation ------------------------------------------------
def _stack(asm: Assembly) -> list:
    return list(asm.default_lining) + list(asm.layers)


def _is_concrete(plan, asm: Assembly) -> bool:
    return any(is_concrete(plan, layer.material_ref) for layer in _stack(asm))


def _bears_as_masonry(plan, layer) -> bool:
    return (layer.function is LayerFunction.STRUCTURE
            and mineral_body(plan, layer.material_ref) == "masonry")


def is_veneer(plan, asm: Assembly) -> bool:
    """A masonry wythe standing off its own air space: tied back, it carries nothing.

    Framing in the same stack is what carries. Without it the assembly's ``role`` says, and
    where it says nothing, the layers: a wythe's assembly is the masonry, its gap, membranes
    and the masonry's own finish; a skin across the gap, a cladding, a lining or a second
    wythe there says the masonry is the wall being covered."""
    layers = asm.layers
    masonry = [i for i, layer in enumerate(layers) if _bears_as_masonry(plan, layer)]
    if asm.role == "veneer":
        return bool(masonry)
    gaps = [i for i, layer in enumerate(layers) if layer.function is LayerFunction.AIRGAP]
    if not masonry or not gaps or any(masonry[0] < gap < masonry[-1] for gap in gaps):
        return False
    others = [(i, layer.function) for i, layer in enumerate(layers) if i not in masonry]
    if any(function is LayerFunction.STRUCTURE for _i, function in others):
        return True
    if asm.role != "enclosure":
        return False

    def on_the_masonry(i: int) -> bool:
        return not any(min(i, masonry[0]) < gap < max(i, masonry[0]) for gap in gaps)

    return not asm.default_lining and all(
        function in (LayerFunction.AIRGAP, LayerFunction.MEMBRANE)
        or (function is LayerFunction.FINISH and on_the_masonry(i)) for i, function in others)


def is_brick_facing(plan, asm: Assembly | None) -> bool:
    """A veneer that is a wall of its own: the frame it faces is another wall, so it sets no
    floor's extent, no building's width and no structure of its own."""
    return asm is not None and is_veneer(plan, asm) and all(
        _bears_as_masonry(plan, layer) for layer in asm.layers
        if layer.function is LayerFunction.STRUCTURE)


def takes_sill(plan, asm: Assembly) -> bool:
    """Does framing over this wall land on a sill plate: a pour, or block that is no veneer?"""
    return _is_concrete(plan, asm) or (
        any(_bears_as_masonry(plan, layer) for layer in asm.layers) and not is_veneer(plan, asm))


def _is_masonry(plan, asm: Assembly) -> bool:
    """A true CMU/brick masonry wall — a unit-masonry layer that is not a concrete core.

    Excludes ICF (a concrete core that happens to carry a ``MasonrySpec`` for its unit
    take-off): that is a concrete foundation stem, billed by the foam return, not the
    masonry guard's corner return.
    """
    return any(layer.masonry is not None and not is_concrete(plan, layer.material_ref)
               for layer in _stack(asm))


def _framed_wood_layer(asm: Assembly):
    """The wood STRUCTURE (stud) layer of a framed wall, or None."""
    return next(
        (
            layer
            for layer in _stack(asm)
            if layer.function is LayerFunction.STRUCTURE and layer.framing is not None
        ),
        None,
    )


def _exterior_thermal_layers(asm: Assembly) -> list:
    """Continuous exterior insulation: INSULATION/THERMAL layers outboard of the structure."""
    structure_index = next(
        (i for i, layer in enumerate(asm.layers)
         if layer.function is LayerFunction.STRUCTURE),
        -1,
    )
    return [
        layer
        for i, layer in enumerate(asm.layers)
        if i > structure_index
        and layer.function is LayerFunction.INSULATION
        and ControlLayer.THERMAL in layer.control
    ]


def _liner_layer(asm: Assembly):
    """The vapour-control liner (foil-faced polyiso) of a sauna hot-side assembly, or None."""
    return next(
        (
            layer
            for layer in _stack(asm)
            if layer.function is LayerFunction.INSULATION
            and ControlLayer.VAPOR in layer.control
        ),
        None,
    )

