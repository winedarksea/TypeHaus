"""A ceiling framed down from the floor over it, cut layer by layer: the model holds its stack
as one body."""

from __future__ import annotations

from collections.abc import Iterable

from typehaus.emit.draw.lineweights import FAINT
from typehaus.emit.draw.palette import library_hatch
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedCeiling, ResolvedModel

DEEP_IN = 4.0            #: a finished ceiling thinner than this is one board
_LID = "detail-component:sauna-drop-ceiling"
_WOOD = "lumber"


def dropped_ceilings(model: ResolvedModel) -> dict[str, ResolvedCeiling]:
    return {c.uid: c for c in model.ceilings if c.z0_m is not None
            and sum(layer.thickness.inches for layer in c.layers) >= DEEP_IN}


def layered(nodes: Iterable[IRNode], model: ResolvedModel) -> list[IRNode]:
    """``nodes`` with each dropped ceiling's one fill replaced by its layers', room side down."""
    deep = dropped_ceilings(model)
    out: list[IRNode] = []
    cut: dict[tuple, ResolvedCeiling] = {}
    nodes = list(nodes)
    for node in nodes:
        if isinstance(node, Polyline) and node.closed and node.uid in deep:
            cut[node.points] = deep[node.uid]
    for node in nodes:
        found = cut.get(node.boundary) if isinstance(node, Hatch) else None
        out += [node] if found is None else _bands(node, found, model.plan.library)
    return out


def without_lids(nodes: Iterable[IRNode]) -> list[IRNode]:
    """``nodes`` less the component that sketches a ceiling ``layered`` draws."""
    nodes = list(nodes)
    rings = {n.points for n in nodes if isinstance(n, Polyline) and n.tag == _LID}
    return [n for n in nodes if getattr(n, "points", None) not in rings
            and getattr(n, "boundary", None) not in rings]


def _bands(node: Hatch, ceiling: ResolvedCeiling, library) -> list[IRNode]:
    us, zs = ([p[k] for p in node.boundary] for k in (0, 1))
    u0, u1, low, high = min(us), max(us), min(zs), max(zs)
    out: list[IRNode] = []
    z = (ceiling.z0_m or 0.0) / M_PER_IN
    for layer in ceiling.layers:
        z0, z = z, z + layer.thickness.inches
        a, b = max(z0, low), min(z, high)
        if b - a < 0.05:
            continue
        framed = layer.framing is not None
        ring = ((u0, a), (u1, a), (u1, b), (u0, b))
        out += [node.model_copy(update={
            "boundary": ring, "material": None if framed else layer.material_ref,
            "pattern": _WOOD if framed else library_hatch(library, layer.material_ref, None)
            or node.pattern}),
            Polyline(points=ring, layer="A-WALL", closed=True, lineweight=FAINT)]
    return out
