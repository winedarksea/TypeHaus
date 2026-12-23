"""G-003's key to the materials the sections and details cut, drawn with the sections' own pens."""

from __future__ import annotations

from collections.abc import Callable, Iterator

from typehaus.emit.draw.lineweights import CUT_HEAVY, LIGHT
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline
from typehaus.emit.draw.section_poche import _EARTH, _material, family_drawn
from typehaus.model.enums import LayerFunction
from typehaus.resolve.model import ResolvedModel

TITLE = "MATERIALS CUT IN SECTIONS AND DETAILS"
#: What each family is called, in the key's order. Families drawn alike share a row.
_WORDS = (
    (("concrete",), "Concrete"),
    (("masonry",), "Brick, block or stone"),
    (("gravel",), "Crushed stone"),
    (("lumber", "osb"), "Wood framing and wood panels"),
    (("batt",), "Insulation in the framing"),
    (("foam",), "Foam insulation"),
    (("gypsum",), "Gypsum board"),
    (("siding",), "Siding"),
    (("metal", "membrane"), "Metal and membranes, a dark line"),
)
_SAMPLE_IN = (36.0, 7.0)   #: the piece of material a sample shows
_THIN = {"metal": 0.38, "membrane": 0.38, "siding": 1.2}   #: a sheet good's own thickness
_PER_IN = 1.0 / 26.0       #: its scale on the sheet: 1/2" = 1'-0", near enough

Sample = Callable[[float, float], list[IRNode]]


def material_samples(model: ResolvedModel) -> list[tuple[str, Sample]]:
    """``(words, draw(middle x, middle y))`` of each material this house is built of."""
    library = model.plan.library
    found: dict[str, str] = {}
    for ref in sorted(set(_cut_materials(model))):
        family = family_drawn(_piece(ref, _THIN["membrane"]), library)
        if family == "concrete" and "concrete" not in ref:
            family = "masonry"
        found.setdefault(family or "", ref)
    out: list[tuple[str, Sample]] = []
    for families, words in _WORDS:
        family = next((f for f in families if f in found), None)
        if family is not None:
            deep = _THIN.get(family, _SAMPLE_IN[1])
            out.append((words, _sample(_material(_piece(found[family], deep), library), deep)))
    if any(solid.category == "footing" for solid in model.solids):
        out.append(("Earth, under the finished grade line", _earth))
    return out


def _cut_materials(model: ResolvedModel) -> Iterator[str]:
    """Every solid layer of the walls, roofs and floors standing in the house, and its pours."""
    from typehaus.resolve.slab_layers import CATEGORY
    from typehaus.resolve.solid_categories import is_pour_category

    refs = {item.assembly for item in (*model.walls, *model.roofs, *model.solids)
            if item.assembly}
    for ref in refs:
        assembly = model.plan.library.resolve_assembly(ref)
        for layer in getattr(assembly, "layers", ()):
            if layer.function is not LayerFunction.AIRGAP:
                yield layer.material_ref
            yield from (fill.material_ref for fill in layer.cavity_fills)
    for solid in model.solids:
        if solid.material and (solid.category == CATEGORY or is_pour_category(solid.category)):
            yield solid.material


def _piece(ref: str, deep: float) -> Hatch:
    wide = _SAMPLE_IN[0]
    return Hatch(boundary=((0.0, 0.0), (0.0, deep), (wide, deep), (wide, 0.0)), pattern="",
                 material=ref)


def _sample(nodes: list[IRNode], deep: float) -> Sample:
    def draw(x: float, y: float) -> list[IRNode]:
        def at(point) -> tuple[float, float]:
            return (x + (point[0] - _SAMPLE_IN[0] / 2.0) * _PER_IN,
                    y + (point[1] - deep / 2.0) * _PER_IN)

        moved = [node.model_copy(update={name: tuple(at(p) for p in getattr(node, name))})
                 for node in nodes for name in
                 (("boundary",) if isinstance(node, Hatch) else ("points",))]
        if deep < 1.0:
            return moved
        ring = ((0.0, 0.0), (_SAMPLE_IN[0], 0.0), (_SAMPLE_IN[0], deep), (0.0, deep))
        return [*moved, Polyline(points=tuple(at(p) for p in ring), closed=True, layer="A-WALL",
                                 lineweight=LIGHT)]
    return draw


def _earth(x: float, y: float) -> list[IRNode]:
    wide, deep = (v * _PER_IN / 2.0 for v in _SAMPLE_IN)
    ring = ((x - wide, y - deep), (x + wide, y - deep), (x + wide, y + deep), (x - wide, y + deep))
    return [Hatch(boundary=ring, pattern="SOLID", fill=_EARTH),
            Polyline(points=ring[2:], layer="L-SITE-GRAD", lineweight=CUT_HEAVY)]
