"""Countertop slab prisms shared by the viewer (model.json), the GLB and the IFC.

A slab is drawn in its own material. Explicit fixture cutouts replace a sink base's
schematic centred counter and a seam-bonded vanity's deck; other basin hosts keep their own
cut-out counter and the slab leaves their footprints clear. Every emitter consumes the same
rings and holes.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import Point, Polygon

from typehaus.model.placeable_symbols.registry import symbol_row
from typehaus.model.placeable_symbols.symbol_classes import stated_or_drawn
from typehaus.model.symbol_lookup import model_symbol_for
from typehaus.model.types import FurnitureType
from typehaus.resolve.fillet import filleted_ring
from typehaus.resolve.geometry_ir import GPrism
from typehaus.resolve.model import ResolvedCountertop, ResolvedModel
from typehaus.resolve.overlay import union_all

_PLACEABLE_TYPE_COLLECTIONS = ("furniture_types", "fixture_types", "appliance_types",
                               "equipment_types")


def _types(model: ResolvedModel) -> dict[str, Any]:
    return {item.tag: item for name in _PLACEABLE_TYPE_COLLECTIONS
            for item in getattr(model.plan.library, name)}


def slab_hosts(model: ResolvedModel) -> dict[str, str]:
    """Placeable tag -> its replacement slab, including bases with explicit fixture holes."""
    types = _types(model)
    objects = {obj.tag: obj for obj in model.canvas_objects}
    hosted: dict[str, str] = {}
    for top in sorted(model.countertops, key=lambda item: item.tag):
        for tag in top.hosts:
            obj = objects.get(tag)
            if obj is not None and not _keeps_own_counter(obj, top, types):
                hosted.setdefault(tag, top.tag)
    return hosted


def _keeps_own_counter(obj: Any, top: ResolvedCountertop, types: dict[str, Any]) -> bool:
    product_type = types.get(obj.type_ref or "")
    if not stated_or_drawn(product_type, "cuts_own_counter"):
        return False
    # A placed opening hands the counter to the slab, where the deck's height is known: a
    # cabinet's is its top, a basin's runs on to the spout unless its deck is stated.
    if isinstance(product_type, FurnitureType) or counter_deck_m(product_type) is not None:
        return not any(Polygon(ring).intersects(Polygon(obj.footprint)) for ring in top.cutouts)
    return True


def counter_deck_m(product_type: Any) -> float | None:
    """A vanity's deck off its base; ``None`` where neither the type nor its symbol says."""
    stated = getattr(product_type, "counter_deck_height", None)
    if stated is not None:
        return stated.meters
    row = symbol_row(model_symbol_for(product_type))
    if row is None or row.counter_deck is None:
        return None
    return row.counter_deck(product_type.height.meters)


def vanity_cabinet(product_type: Any) -> tuple[float, float, float] | None:
    """``(depth, bottom, top)`` of a bonded vanity's cabinet box as drawn, metres off its
    base; ``None`` for a type whose envelope is its cabinet."""
    row = symbol_row(model_symbol_for(product_type))
    if row is None or row.cabinet is None:
        return None
    return row.cabinet(product_type.footprint[1].meters, product_type.height.meters)


def countertop_top_z(model: ResolvedModel, top: ResolvedCountertop) -> float | None:
    """The slab's top: the highest host counter (a vanity's deck, not its spout)."""
    objects = {obj.tag: obj for obj in model.canvas_objects}
    types = _types(model)
    tops = []
    for tag in top.hosts:
        obj = objects.get(tag)
        if obj is None or obj.body_z1_m is None:
            continue
        product_type = types.get(obj.type_ref)
        if (deck := counter_deck_m(product_type)) is not None:
            # Overall fixture height includes the spout; the overhang meets the bonded deck.
            tops.append(obj.body_z1_m - product_type.height.meters + deck)
        else:
            tops.append(obj.body_z1_m)
    return max(tops) if tops else None


def countertop_prisms(model: ResolvedModel, top: ResolvedCountertop,
                      types: dict[str, Any] | None = None) -> tuple[GPrism, ...]:
    """Filleted slab less fixture openings, drilled holes and retained basin hosts.

    The corners are ``resolve/fillet.py``'s, the same arcs ``haus countertops`` cuts.
    """
    types = types if types is not None else _types(model)
    objects = {obj.tag: obj for obj in model.canvas_objects}
    hosts = [objects[tag] for tag in top.hosts if tag in objects]
    z1 = countertop_top_z(model, top)
    if len(top.outline) < 3 or z1 is None or top.thickness_m <= 0:
        return ()
    z0 = z1 - top.thickness_m
    radii = top.corner_radii_m if len(top.corner_radii_m) == len(top.outline) else ()
    slab = Polygon(filleted_ring(top.outline, radii) if radii else top.outline)
    sinks = [Polygon(obj.footprint) for obj in hosts
             if _keeps_own_counter(obj, top, types) and len(obj.footprint) >= 3]
    sinks.extend(Polygon(ring) for ring in top.cutouts)
    sinks.extend(Point(hole.center).buffer(hole.diameter_m / 2.0, quad_segs=4)
                 for hole in top.holes)
    if sinks:
        slab = slab.difference(union_all(sinks))
    parts = [slab] if slab.geom_type == "Polygon" else list(getattr(slab, "geoms", ()))
    return tuple(
        GPrism(ring=tuple((float(x), float(y)) for x, y in part.exterior.coords[:-1]),
               z0_m=z0, z1_m=z1,
               voids=tuple(tuple((float(x), float(y)) for x, y in hole.coords[:-1])
                           for hole in part.interiors))
        for part in parts
        if part.geom_type == "Polygon" and not part.is_empty and part.area > 1e-6)
