"""Assembly → finish-material reduction, shared where an element's *assembly* has to
collapse to one material ref.

A finish-only assembly (``POST_WHITE_PAINT``: one painted-lumber layer standing in for a
6x6's body) says what an element is made of, but a :class:`~typehaus.resolve.model.
FramedMember` carries a single ``material`` slot, not a layer stack. The reduction is the
one ``emit/gltf/palette.py::_solid_color`` already applies to solids with an assembly: the
STRUCTURE layer's material, falling back to the first layer. Factored here so the resolver
(a knee brace's diagonal) and the palette agree on which layer speaks for the assembly —
duplicating the index rule is how the .glb and the IFC would drift.
"""

from __future__ import annotations

from typing import Literal


def assembly_structure_material(plan, assembly_tag: str | None) -> str | None:
    """The material ref of ``assembly_tag``'s STRUCTURE layer (first layer when none is
    marked), or ``None`` for no/unknown assembly. Mirrors the assembly branch of
    ``emit/gltf/palette.py::_solid_color``."""
    if not assembly_tag:
        return None
    assembly = plan.library.resolve_assembly(assembly_tag)
    if assembly is None or not assembly.layers:
        return None
    idx = assembly.structure_index()
    return assembly.layers[idx if idx is not None else 0].material_ref


def solid_material_ref(plan, solid) -> str:
    """What a resolved solid is *made of* — its own ref, its assembly's, else a default.

    Shared with ``emit/draw/section.py::_solid_material`` and
    ``emit/gltf/palette.py::_solid_color`` — hatching a detail and colouring the GLB are
    different questions with the same answer, and defaulting to concrete is right for a
    footing and wrong for a composite deck, an aluminium extrusion or a glass baluster
    panel — all of which a detail exists to tell apart.

    The direct ref is read first because the assembly cannot answer for a solid that has no
    business having one: a guard's glass lite and its aluminium posts share one
    ``Railing.assembly``, and the whole point of the per-part material refs is that they are
    not the same material.

    Without either, the fallback reads the member's own *section*, because that is what
    actually says what it is made of: a "6x6" or a "2-2x8" is dressed lumber, a "12 round" is
    a sonotube-cast concrete pier. Slabs, footings and pads stay concrete.
    """
    if solid.material:
        return solid.material
    from_assembly = assembly_structure_material(plan, solid.assembly)
    if from_assembly:
        return from_assembly
    if solid.category in ("beam", "column"):
        element = plan.by_tag(solid.tag)
        size = getattr(element, "size", "") or ""
        if not size.strip().endswith("round"):
            return "spf"
    return "concrete"


def mineral_body(plan, material_ref: str | None) -> Literal["concrete", "masonry"] | None:
    """The pour or masonry a material is (``Material.mineral_body``), ``None`` for neither.

    ``concrete`` is also what a pour with no material of its own defaults to, so the bare ref
    reads as a pour whether or not the house's catalog carries the row."""
    if material_ref == "concrete":
        return "concrete"
    material = plan.library.material(material_ref) if material_ref else None
    return material.mineral_body if material is not None else None


def is_concrete(plan, material_ref: str | None) -> bool:
    return mineral_body(plan, material_ref) == "concrete"


def trade_material(plan, material_ref: str | None) -> str | None:
    """The ref ``vocabulary/trade_rules.solid_trades`` reads: ``concrete`` for a pour of any tag."""
    return "concrete" if is_concrete(plan, material_ref) else material_ref


def solid_trade_material(plan, solid) -> str | None:
    return trade_material(plan, solid_material_ref(plan, solid))


def structure_is_concrete(plan, assembly_tag: str | None) -> bool:
    """Is the assembly's STRUCTURE layer a pour: a cast column, wall or beam?"""
    return is_concrete(plan, assembly_structure_material(plan, assembly_tag))


def is_cast_beam(plan, element) -> bool:
    """A ``Beam`` poured in concrete — a grade beam or strut, not framing.

    Read off the assembly's STRUCTURE material, the same reduction that makes a sonotube
    ``Post`` a pour, so every consumer agrees on which beams are cast."""
    return (getattr(element, "element_kind", None) == "Beam"
            and structure_is_concrete(plan, getattr(element, "assembly", None)))


def is_flatwork(plan, element) -> bool:
    """A slab whose assembly declares ``role="flatwork"`` — a walk, patio or drive.

    It bears nothing, so the site plan draws it and neither a floor plan nor the foundation
    schedule does."""
    tag = getattr(element, "assembly", None)
    assembly = plan.library.resolve_assembly(tag) if tag else None
    return assembly is not None and assembly.role == "flatwork"
