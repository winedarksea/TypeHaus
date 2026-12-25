"""G-003's key to the materials the sections and details cut, drawn with their own pens.

A textured material's name and marks both come from ``detail_textures.TEXTURES``, so the key
cannot show one hatch and a detail another.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator

from typehaus.emit.draw.detail_textures import TEXTURES, kind_of, textured
from typehaus.emit.draw.lineweights import CUT_HEAVY, LIGHT
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline
from typehaus.emit.draw.section_poche import _EARTH, _material, family_drawn, laid_in_units
from typehaus.model.enums import LayerFunction
from typehaus.resolve.model import ResolvedModel

TITLE = "MATERIALS CUT IN SECTIONS AND DETAILS"
#: The materials told by tone or a printed pattern. Families drawn alike share a row.
_POURED = ((("concrete",), "Concrete"), (("masonry",), "Brick, block or stone"))
_THIN_GOODS = ((("gypsum",), "Gypsum board"), (("siding",), "Siding"),
               (("metal", "membrane"), "Metal and membranes, a dark line"))
_IN_SECTIONS = "Batt insulation on a building section"
_SAMPLE_IN = (36.0, 7.0)   #: the piece of material a sample shows
_WIDE = {"wood": 11.25}    #: a stick is cut across no wider than this
_DEEP = {"metal": 0.38, "membrane": 0.38, "siding": 1.2, "sheet": 2.0}
_PER_IN = 1.0 / 26.0       #: its scale on the sheet: 1/2" = 1'-0", near enough

Sample = Callable[[float, float], list[IRNode]]


def material_samples(model: ResolvedModel) -> list[tuple[str, Sample]]:
    """``(words, draw(middle x, middle y))`` of each material this house is built of."""
    library = model.plan.library
    found: dict[str, str] = {}
    for ref in sorted(set(_cut_materials(model))):
        piece = _piece(ref, _SAMPLE_IN[0], _DEEP["membrane"])
        family = family_drawn(piece, library)
        if family == "concrete" and laid_in_units(ref, library):
            family = "masonry"
        drawn = _material(piece, library)[0]
        kind = kind_of(drawn, library) if isinstance(drawn, Hatch) else None
        found.setdefault(kind or family or "", ref)

    def sample(kind: str, marks: bool = True) -> Sample:
        wide, deep = _WIDE.get(kind, _SAMPLE_IN[0]), _DEEP.get(kind, _SAMPLE_IN[1])
        nodes = _material(_piece(found[kind], wide, deep), library)
        if marks:
            nodes = textured([*nodes, _edge(wide, deep, "S-FRAM")], library, 1.0 / _PER_IN)
        return _sample(nodes, wide, deep)

    def plain(rows) -> list[tuple[str, Sample]]:
        shown = [(next((f for f in families if f in found), None), words)
                 for families, words in rows]
        return [(words, sample(family)) for family, words in shown if family is not None]

    out = plain(_POURED)
    for kind, (_marks, words) in TEXTURES.items():
        if kind in found:
            out.append((words, sample(kind)))
        if kind == "batt" and kind in found:
            out.append((_IN_SECTIONS, sample(kind, marks=False)))
    out += plain(_THIN_GOODS)
    if any(solid.category == "footing" for solid in model.solids):
        out.append((f"{TEXTURES['soil'][1]}, under the finished grade line", _earth(library)))
    return out


def _cut_materials(model: ResolvedModel) -> Iterator[str]:
    """Every solid layer of the walls, roofs and floors standing in the house, and its pours."""
    from typehaus.resolve.roof_lid import built_assemblies
    from typehaus.resolve.slab_layers import CATEGORY
    from typehaus.resolve.solid_categories import is_pour_category

    refs = {item.assembly for item in (*model.walls, *model.solids) if item.assembly}
    stacks = [model.plan.library.resolve_assembly(ref) for ref in refs]
    for assembly in (*stacks, *(b for roof in model.roofs for b in built_assemblies(model, roof))):
        for layer in getattr(assembly, "layers", ()):
            if layer.function is not LayerFunction.AIRGAP:
                yield layer.material_ref
            yield from (fill.material_ref for fill in layer.cavity_fills)
    for solid in model.solids:
        if solid.material and (solid.category == CATEGORY or is_pour_category(solid.category)):
            yield solid.material


def _piece(ref: str, wide: float, deep: float) -> Hatch:
    return Hatch(boundary=((0.0, 0.0), (0.0, deep), (wide, deep), (wide, 0.0)), pattern="",
                 material=ref)


def _edge(wide: float, deep: float, layer: str = "A-WALL") -> Polyline:
    return Polyline(points=((0.0, 0.0), (0.0, deep), (wide, deep), (wide, 0.0)), closed=True,
                    layer=layer, lineweight=LIGHT)


def _sample(nodes: list[IRNode], wide: float, deep: float) -> Sample:
    def draw(x: float, y: float) -> list[IRNode]:
        def at(point) -> tuple[float, float]:
            return (x + (point[0] - wide / 2.0) * _PER_IN, y + (point[1] - deep / 2.0) * _PER_IN)

        framed = nodes if deep < 1.0 else [*nodes, _edge(wide, deep)]
        return [node.model_copy(update={name: tuple(at(p) for p in getattr(node, name))})
                for node in framed for name in
                (("boundary",) if isinstance(node, Hatch) else ("points",))]
    return draw


def _earth(library) -> Sample:
    wide, deep = _SAMPLE_IN
    low, high = -deep / 2.0, deep / 2.0   # a row of marks falls on 0
    soil = Hatch(boundary=((0.0, low), (0.0, high), (wide, high), (wide, low)), pattern="SOLID",
                 fill=_EARTH)
    grade = Polyline(points=((0.0, high), (wide, high)), layer="L-SITE-GRAD",
                     lineweight=CUT_HEAVY)
    nodes = [*textured([soil], library, 1.0 / _PER_IN), grade]

    def draw(x: float, y: float) -> list[IRNode]:
        return _sample(nodes, wide, deep)(x, y + high * _PER_IN)[:-1]   # no box: it runs on
    return draw
