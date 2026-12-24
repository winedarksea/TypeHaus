"""Countertop slab prisms shared by the viewer (model.json), the GLB and the IFC.

A slab is drawn in its own material. Explicit fixture cutouts replace a sink base's
schematic centred counter and a seam-bonded vanity's deck; other basin hosts keep their own
cut-out counter and the slab leaves their footprints clear. Every emitter consumes the same
rings and holes.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import Point, Polygon

from typehaus.model.placeable_symbols._solid_surface_vanity import (
    CABINET_BOTTOM_IN,
    CABINET_DEPTH_IN,
    CABINET_HEIGHT_IN,
    REFERENCE_DEPTH_IN,
    TOP_THICKNESS_IN,
    deck_height,
)
from typehaus.model.symbol_lookup import model_symbol_for
from typehaus.resolve.fillet import filleted_ring
from typehaus.resolve.geometry_ir import GPrism
from typehaus.resolve.model import ResolvedCountertop, ResolvedModel
from typehaus.resolve.overlay import union_all

_SINK_BASES = frozenset({"sink-base", "sektion-axstad-kitchen-sink",
                         "sektion-vallstena-kitchen-sink"})
#: Plan symbols whose own counter is cut round a bowl; the slab leaves their footprint alone.
SINK_SYMBOLS = _SINK_BASES | {"vanity"}
#: Plan or model symbols whose counter a declared cutout over them hands to the slab: a sink
#: base's centred schematic, a seam-bonded vanity's deck (its bowl mouth is the cutout).
_BONDED_VANITIES = frozenset({"solid-surface-vanity", "sektion-vanity", "sektion-vanity-indy"})
_CUTOUT_REPLACES = _BONDED_VANITIES | _SINK_BASES

_PLACEABLE_TYPE_COLLECTIONS = ("furniture_types", "fixture_types", "appliance_types",
                               "equipment_types")


def _plan_symbols(model: ResolvedModel) -> dict[str, tuple[str | None, str | None]]:
    """Type tag -> (plan symbol, model symbol)."""
    return {item.tag: (getattr(item, "plan_symbol", None), model_symbol_for(item))
            for name in _PLACEABLE_TYPE_COLLECTIONS
            for item in getattr(model.plan.library, name)}


def slab_hosts(model: ResolvedModel) -> dict[str, str]:
    """Placeable tag -> its replacement slab, including bases with explicit fixture holes."""
    symbols = _plan_symbols(model)
    objects = {obj.tag: obj for obj in model.canvas_objects}
    hosted: dict[str, str] = {}
    for top in sorted(model.countertops, key=lambda item: item.tag):
        for tag in top.hosts:
            obj = objects.get(tag)
            if obj is not None and not _keeps_symbol_counter(obj, top, symbols):
                hosted.setdefault(tag, top.tag)
    return hosted


def _keeps_symbol_counter(obj: Any, top: ResolvedCountertop,
                         symbols: dict[str, Any]) -> bool:
    plan_symbol, model_symbol = symbols.get(obj.type_ref or "", (None, None))
    if _CUTOUT_REPLACES & {plan_symbol, model_symbol} and any(
        Polygon(ring).intersects(Polygon(obj.footprint)) for ring in top.cutouts
    ):
        # An explicitly placed opening replaces the host's own counter or deck.
        return False
    return plan_symbol in SINK_SYMBOLS


def _vanity_deck(product_type: Any, symbol: str) -> float:
    return deck_height(product_type.height.meters,
                       "indy" if symbol.endswith("-indy") else "genta")


def vanity_cabinet(product_type: Any) -> tuple[float, float, float] | None:
    """``(depth, bottom, top)`` of a bonded vanity's cabinet box as drawn, metres off its
    base; ``None`` for a type whose envelope is its cabinet."""
    symbol = model_symbol_for(product_type)
    if symbol not in _BONDED_VANITIES:
        return None
    reach = CABINET_BOTTOM_IN + CABINET_HEIGHT_IN
    unit = _vanity_deck(product_type, symbol) / (reach + TOP_THICKNESS_IN)
    depth = product_type.footprint[1].meters * CABINET_DEPTH_IN / REFERENCE_DEPTH_IN
    return depth, CABINET_BOTTOM_IN * unit, reach * unit


def countertop_top_z(model: ResolvedModel, top: ResolvedCountertop) -> float | None:
    """The slab's top: the highest host counter (a vanity's deck, not its spout)."""
    objects = {obj.tag: obj for obj in model.canvas_objects}
    types = {item.tag: item for name in _PLACEABLE_TYPE_COLLECTIONS
             for item in getattr(model.plan.library, name)}
    tops = []
    for tag in top.hosts:
        obj = objects.get(tag)
        if obj is None or obj.body_z1_m is None:
            continue
        product_type = types.get(obj.type_ref)
        symbol = model_symbol_for(product_type)
        if symbol in _BONDED_VANITIES:
            # Overall fixture height includes the spout; the overhang meets the bonded deck.
            tops.append(obj.body_z1_m - product_type.height.meters
                        + _vanity_deck(product_type, symbol))
        else:
            tops.append(obj.body_z1_m)
    return max(tops) if tops else None


def countertop_prisms(model: ResolvedModel, top: ResolvedCountertop,
                      symbols: dict[str, Any] | None = None) -> tuple[GPrism, ...]:
    """Filleted slab less fixture openings, drilled holes and retained basin hosts.

    The corners are ``resolve/fillet.py``'s, the same arcs ``haus countertops`` cuts.
    """
    symbols = symbols if symbols is not None else _plan_symbols(model)
    objects = {obj.tag: obj for obj in model.canvas_objects}
    hosts = [objects[tag] for tag in top.hosts if tag in objects]
    z1 = countertop_top_z(model, top)
    if len(top.outline) < 3 or z1 is None or top.thickness_m <= 0:
        return ()
    z0 = z1 - top.thickness_m
    radii = top.corner_radii_m if len(top.corner_radii_m) == len(top.outline) else ()
    slab = Polygon(filleted_ring(top.outline, radii) if radii else top.outline)
    sinks = [Polygon(obj.footprint) for obj in hosts
             if _keeps_symbol_counter(obj, top, symbols) and len(obj.footprint) >= 3]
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
