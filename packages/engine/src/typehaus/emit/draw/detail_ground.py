"""The ground a printed detail stands in: soil only where there is soil, stone up against the
slab it carries, and the open well in front of a basement window.
"""

from __future__ import annotations

from collections.abc import Sequence

from shapely.geometry import LineString, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.lineweights import CUT_HEAVY
from typehaus.emit.draw.scene import Hatch, IRNode
from typehaus.emit.draw.section_poche import (
    _EARTH,
    _FOAM,
    _PATT,
    _STONE,
    Cut,
    _cropped,
    _fill,
    _polygon,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.model_window_well import ResolvedWindowWell
from typehaus.resolve.overlay import difference, union_all
from typehaus.resolve.slab_layers import CATEGORY as SUB_SLAB

_SOIL = "detail-component:soil"
_GRADE = "detail-component:grade-line"
_LAID_IN = 8.0      #: stone this far under a slab is the slab's own bed


def wells(model: ResolvedModel, plane: CutPlane, crop,
          ) -> list[tuple[BaseGeometry, ResolvedWindowWell]]:
    """The air of each window well in the cut, model inches, and the well it is."""
    out = []
    for well in model.window_wells:
        for u0, u1 in ring_intervals(tuple(map(tuple, well.inner_ring)), plane):
            shape = _cropped(box(u0, well.floor_z_m, u1, well.rim_z_m), crop)
            if not shape.is_empty and shape.area > 0.0:
                out.append((box(*(v / M_PER_IN for v in shape.bounds)), well))
    return out


def dug(model: ResolvedModel, plane: CutPlane, crop, cut: Cut, nodes: Sequence[IRNode],
        part: str | None = None) -> tuple[list[IRNode], list[Callout]]:
    """``nodes`` with no soil in a well or in an opening through a foundation wall, and each
    slab's stone up against it. A window's head leaves naming the well to its sill."""
    open_air = wells(model, plane, crop)
    below = [box(*cut.by_uid[w.uid].bounds) for w in model.walls
             if w.is_foundation and w.uid in cut.by_uid]
    if (taken := [*(shape for shape, _well in open_air), *below]) and not cut.earth.is_empty:
        cut.earth = difference(cut.earth, union_all(taken))
    kept = [*_fill(cut.earth, _EARTH),
            *(n for n in nodes if not (isinstance(n, Hatch) and n.fill == _EARTH))]
    said = [Callout(text="Window well, open above its stone floor" if well.cast is None
                    else "Sunken patio, open above its slab",
                    at=(shape.centroid.x, shape.centroid.y), label=True)
            for shape, well in open_air]
    return _bedded(_under_slab(model, plane, kept), cut), [] if part == "head" else said[:1]


def _under_slab(model: ResolvedModel, plane: CutPlane, nodes: list[IRNode]) -> list[IRNode]:
    """Each layer under a slab as what it is: board insulation, or stone and base course."""
    layers = []
    for solid in model.solids:
        if solid.category == SUB_SLAB:
            found = model.plan.library.material(solid.material or "")
            fill = _FOAM if getattr(found, "r_per_inch", 0.0) else _STONE
            layers += [(box(u0 / M_PER_IN, solid.z0_m / M_PER_IN, u1 / M_PER_IN,
                            solid.z1_m / M_PER_IN).buffer(0.05), fill)
                       for u0, u1 in ring_intervals(tuple(map(tuple, solid.outline)), plane)]
    out = []
    for node in nodes:
        if layers and isinstance(node, Hatch) and node.pattern == "SOLID" and not node.material \
                and node.fill != _EARTH and (shape := _polygon(node.boundary)) is not None:
            fill = next((f for area, f in layers if area.covers(shape)), node.fill)
            node = node.model_copy(update={"fill": fill})
        out.append(node)
    return out


def without_soil(nodes: Sequence[IRNode]) -> list[IRNode]:
    """The drain and its stone; the soil and grade come off the ground surface."""
    return [n for n in nodes if getattr(n, "pattern", "") != "soil"
            and getattr(n, "tag", "") not in (_SOIL, _GRADE)]


def grade_line(nodes: Sequence[IRNode]) -> list[IRNode]:
    """The finished grade without its ticks: the soil has a texture of its own."""
    return [n for n in nodes if getattr(n, "lineweight", None) == CUT_HEAVY]


def _bedded(nodes: list[IRNode], cut: Cut) -> list[IRNode]:
    """A slab may fall and its stone is modeled level: the stone follows the slab here."""
    laid = [cut.solid, *(shape for n in nodes if isinstance(n, Hatch)
                         and n.fill not in (_STONE, _EARTH)
                         and (shape := _polygon(n.boundary)) is not None)]
    over = union_all(laid)
    out: list[IRNode] = []
    moved: dict[tuple, tuple] = {}
    for node in nodes:
        ring = getattr(node, "boundary", None) or getattr(node, "points", None)
        if isinstance(node, Hatch) and node.fill == _STONE and len(node.boundary) == 4 \
                and (shape := _polygon(node.boundary)) is not None:
            u0, z0, u1, z1 = shape.bounds
            a, b = (_gap(over, u0 + k * (u1 - u0), z1) for k in (0.25, 0.75))
            west, east = a - (b - a) / 2.0, b + (b - a) / 2.0
            if max(a, b) > 0.05:
                moved[node.boundary] = ((u0, z0 + west), (u1, z0 + east), (u1, z1 + east),
                                        (u0, z1 + west))
                out.append(Hatch(boundary=node.boundary, pattern="SOLID", layer=_PATT,
                                 fill=_EARTH))
        if ring in moved:
            name = "boundary" if isinstance(node, Hatch) else "points"
            node = node.model_copy(update={name: moved[ring]})
        out.append(node)
    return out


def _gap(solid: BaseGeometry, u: float, z: float) -> float:
    """From ``z`` up to the underside of what is cut over it, 0 for nothing near."""
    met = solid.intersection(LineString([(u, z), (u, z + _LAID_IN)]))
    return 0.0 if met.is_empty else max(0.0, met.bounds[1] - z)
