"""One row of the ``SolidCategory`` registry (:mod:`.solid_categories`); a leaf the table and
the registry both read."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SolidCategory:
    name: str
    #: The reader's name for it; ``None``: the viewer opens out ``name``'s underscores.
    label: str | None = None
    #: Shop-finished metal: the viewer lets it catch the environment light.
    metallic: bool = False
    #: The viewer/BOM trade before any material override. ``None``: not in the solid trade
    #: table (a non-solid IR kind, or a category that takes the fallback trade).
    trade: str | None = None
    #: What the generic IFC solid loop emits it as. ``None``: never reaches that loop (a
    #: routed run, a pipe accessory, a non-solid kind) and raises if it does.
    ifc_class: str | None = None
    ifc_predefined: str | None = None
    ifc_object_type: str | None = None
    #: The exterior-elevation drawing family; ``None`` is not drawn.
    elevation_family: str | None = None
    #: ``"element"`` / ``"accessory"`` in ``emit/finishes.py``'s key vocabulary, else ``None``.
    finish_group: str | None = None
    #: The product is billed in a dedicated BOM section; bid packages drop the solid's volume.
    billed_elsewhere: bool = False
    #: ``"cast"`` (a concrete material makes it a pour), ``"laid"`` (a non-concrete material
    #: says it is not one), ``"layer"`` (the material's own trade, a slab base course) or
    #: ``"finish"`` (the material's trade when it names one, else ``trade``).
    material_refile: str | None = None
    #: ``GPart.layer_group``, the viewer's visibility group; an insulation body is coloured by
    #: its own material.
    layer_group: str = "structure"
    #: A pour, for ``checks/structural/concrete_interference.py``.
    is_pour: bool = False
    #: ``"slab"`` for every category a ``Slab`` resolves to (``resolve/slab_kind.py``).
    slab_family: str | None = None
    #: Its top face carries a floor-mounted body (``structural.equipment_support``).
    supports_on_top: bool = False
    #: ``"hard"``: a placeable body may not enter it (``structural.placeable_interference``).
    collision: str | None = None
    #: A geometry-IR element kind that is not a ``ResolvedSolid`` category.
    non_solid: bool = False
    #: Further trades the solid also files under (a bed's column shows under drainage and
    #: earth alike); ``trade`` stays the primary.
    also_trades: tuple[str, ...] = ()
