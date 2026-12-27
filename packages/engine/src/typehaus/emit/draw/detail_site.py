"""What a printed detail names besides the layers: beams and blocking, a deep ceiling, a
floor's fall to its drain, and the drain pipe and stone under a footing."""

from __future__ import annotations

import math
from collections.abc import Iterable

from shapely.geometry import box

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.layer_words import _stock_words
from typehaus.emit.draw.lineweights import FAINT, LIGHT
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline
from typehaus.emit.draw.schedules.component_words import material_name
from typehaus.emit.draw.section_ceilings import dropped_ceilings
from typehaus.emit.draw.section_keys import _layer_words, _words
from typehaus.emit.draw.section_poche import _EARTH, _PATT, _STONE, Cut, _cropped, _polygon
from typehaus.emit.draw.structural_words import member_words, structure_words
from typehaus.emit.draw.typography import inches_fraction
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, union_all

_MIN_BED_IN = 1.0
_SIDES = 24
#: What a framed roof's odd pieces are, off the resolver's own connection words.
_PIECES = {"diaphragm:panel-edge-block": "{} blocking at the roof sheathing joints",
           "diaphragm:collector-block": "{} blocking, roof to beam"}


def round_drains(model: ResolvedModel, nodes: list[IRNode],
                 ) -> tuple[list[IRNode], list[Callout]]:
    """A drain pipe cut across is a circle, named once."""
    pipes = {s.uid for s in model.solids if s.category == "drain_tile"}
    out: list[IRNode] = []
    found = []
    for node in nodes:
        if not (isinstance(node, Polyline) and node.closed and node.uid in pipes):
            out.append(node)
            continue
        us, zs = [p[0] for p in node.points], [p[1] for p in node.points]
        wide, tall = max(us) - min(us), max(zs) - min(zs)
        middle = ((max(us) + min(us)) / 2.0, (max(zs) + min(zs)) / 2.0)
        if wide > 1.5 * tall:   # seen along its run
            out.append(node)
            continue
        turn = 2.0 * math.pi / _SIDES
        out.append(node.model_copy(update={"lineweight": LIGHT, "points": tuple(
            (middle[0] + tall / 2.0 * math.cos(turn * k),
             middle[1] + tall / 2.0 * math.sin(turn * k)) for k in range(_SIDES))}))
        found.append((tall, middle))
    if not found:
        return out, []
    size, at = min(found, key=lambda f: f[1][0])
    return out, [Callout(text=f"{dim_text(size)} perforated drain pipe", at=at, label=True)]


def beds(model: ResolvedModel, plane: CutPlane, crop, cut: Cut | None,
         ) -> tuple[list[IRNode], list[Callout]]:
    """The stone each footing in the cut is laid on."""
    shapes = []
    for bed in model.footing_beddings:
        if bed.z1_m - bed.stone_z0_m < _MIN_BED_IN * M_PER_IN:
            continue
        for u0, u1 in ring_intervals(tuple(map(tuple, bed.drawn_outline)), plane):
            shape = _cropped(box(u0, bed.stone_z0_m, u1, bed.z1_m), crop)
            if not shape.is_empty:
                shapes.append(box(*(v / M_PER_IN for v in shape.bounds)))
    if not shapes:
        return [], []
    stone = union_all(shapes)
    if cut is not None:
        stone = difference(stone, cut.solid.buffer(0.02))
    parts = [g for g in getattr(stone, "geoms", [stone]) if g.area > _MIN_BED_IN]
    if not parts:
        return [], []
    nodes: list[IRNode] = []
    for part in parts:
        ring = tuple(part.exterior.coords[:-1])
        nodes += [Hatch(boundary=ring, pattern="SOLID", layer=_PATT, fill=_STONE),
                  Polyline(points=ring, layer="A-WALL", closed=True, lineweight=FAINT)]
    return nodes, [Callout(text="Washed stone bed, see the foundation plan",
                           shape=max(parts, key=lambda g: g.area))]


_RIM_FILLS = ("detail-component:rim-cavity-foam", "detail-component:rim-cavity-batt")


def rim_seal(model: ResolvedModel, parts: Iterable[IRNode]) -> list[Callout]:
    """The sealant bands at a floor band's two plate lines, named once, and the rim's fills."""
    parts = list(parts)
    beads = [n for n in parts if isinstance(n, Polyline) and n.points
             and n.tag == "detail-component:rim-sealant-bead"]
    ring = max((n.points for n in beads), key=lambda ring: ring[0][1], default=None)
    returns = {r.uid: r for r in model.construction_returns}
    foam = {n.uid: n.points for n in parts if isinstance(n, Polyline) and n.points
            and n.tag in _RIM_FILLS and n.uid in returns}
    return [*([Callout(text="Sealant at both plate lines", label=True, at=_middle(ring))]
              if ring else []),
            *(Callout(text=f"{inches_fraction(returns[uid].thickness_m / M_PER_IN)} "
                           f"{material_name(model, returns[uid].material_ref)} in the rim",
                      label=True, at=_middle(points)) for uid, points in foam.items())]


def _middle(ring) -> tuple[float, float]:
    us, zs = [u for u, _z in ring], [z for _u, z in ring]
    return (min(us) + max(us)) / 2.0, (min(zs) + max(zs)) / 2.0


def over_earth(nodes: list[IRNode], stone: list[IRNode]) -> list[IRNode]:
    """``nodes`` with the stone laid on the soil and under all else."""
    first = next((i for i, n in enumerate(nodes)
                  if not (isinstance(n, Hatch) and n.fill == _EARTH)), len(nodes))
    return [*nodes[:first], *stone, *nodes[first:]]


def part_callouts(model: ResolvedModel, nodes: Iterable[IRNode], plane: CutPlane,
                  ) -> list[Callout]:
    """Beams, roof blocking, gutter, fascia and braces, one label per wording."""
    named = {**_beams(model), **_members(model)}
    found: dict[str, list] = {}
    drawn: dict[str, list] = {}
    for node in nodes:
        if isinstance(node, Polyline) and node.closed and (ring := _polygon(node.points)):
            drawn.setdefault(node.uid or "", []).append(ring)
            words = named.get(node.uid or "") or named.get(f"{node.uid}/{node.tag}")
            if words:
                found.setdefault(words, []).append(ring)
    out = []
    for words, rings in found.items():
        point = max(rings, key=lambda r: r.area).centroid
        out.append(Callout(text=words, at=(point.x, point.y), label=True))
    return [*out, *_ceilings(model, drawn), *_falls(model, drawn, plane)]


def _beams(model: ResolvedModel) -> dict[str, str]:
    out = {}
    for solid in model.solids:
        size = getattr(model.plan.by_tag(solid.tag), "size", None) \
            if solid.category == "beam" and not solid.derived else None
        if size:
            stock = structure_words(model, solid.assembly or "").lower()
            treated = "treated " if "treated" in stock or "kdat" in stock else ""
            glulam = "glulam " if "glulam" in stock else ""
            out[solid.uid] = f"{member_words(size)} {treated}{glulam}beam"
    return out


def _members(model: ResolvedModel) -> dict[str, str]:
    """``uid/child key -> words`` for the pieces a roof and a brace band are drawn with."""
    out = {}
    for roof in model.roofs:
        for piece in roof.members:
            words = _PIECES.get(piece.connection or "", "").format(member_words(piece.profile))
            if piece.category in ("gutter", "fascia"):
                words = piece.category.capitalize()
            if words:
                out[f"{roof.uid}/{piece.child_key}"] = words
    for band in model.braces:
        for piece in band.members:
            what = {"brace": "brace", "plate": "plate, brace band"}.get(piece.category)
            if what:
                out[f"{band.uid}/{piece.child_key}"] = f"{member_words(piece.profile)} {what}"
    return out


def _ceilings(model: ResolvedModel, drawn: dict[str, list]) -> list[Callout]:
    """A ceiling framed down from the floor over it, from the room up."""
    out = []
    for uid, ceiling in dropped_ceilings(model).items():
        if uid not in drawn:
            continue
        words = []
        for layer in ceiling.layers:
            spec = layer.framing
            if spec is not None and spec.member:
                gap = f" at {inches_fraction(spec.spacing.inches)}" if spec.spacing else ""
                kind = "strips" if spec.member.endswith(" panel") else "framing"
                words.append(f"{_stock_words(spec.member)} {kind}{gap}")
            elif text := _layer_words(model, layer, "joists"):
                words.append(text)
        out.append(Callout(text=f"Dropped ceiling, from the room up: {', '.join(words)}",
                           shape=max(drawn[ceiling.uid], key=lambda r: r.area), label=True))
    return out


def _falls(model: ResolvedModel, drawn: dict[str, list], plane: CutPlane) -> list[Callout]:
    """A floor dished to its drain: how far it falls, and how far off the drain stands."""
    out = []
    for solid in model.solids:
        if solid.dish is None or solid.uid not in drawn or solid.derived:
            continue
        off = abs(solid.dish.drain[1 if plane.axis == "x" else 0] - plane.station_m) / M_PER_IN
        where = f", {dim_text(off)} from this cut" if off >= 1.0 else ""
        out.append(Callout(
            text=f"Floor falls {dim_text(round(solid.dish.rise_m / M_PER_IN * 16) / 16)} "
                 f"to the floor drain{where}",
            shape=max(drawn[solid.uid], key=lambda r: r.area), label=True))
    return out


def tiers(model: ResolvedModel, cut: Cut) -> dict[str, str]:
    """``uid -> words`` of pours cast one on another as steps."""
    pours: dict[tuple, list] = {}
    for solid in model.solids:
        if solid.uid in cut.by_uid and solid.assembly and not solid.derived:
            pours.setdefault((solid.storey, solid.assembly), []).append(solid)
    out = {}
    for stack in pours.values():
        stack.sort(key=lambda s: s.z0_m)
        rests = [b for a, b in zip(stack, stack[1:], strict=False)
                 if abs(a.z1_m - b.z0_m) < 0.1 * M_PER_IN]
        if len(stack) < 2 or len(rests) != len(stack) - 1:
            continue
        deep = {dim_text((s.z1_m - s.z0_m) / M_PER_IN) for s in stack}
        words = _words(model, stack[0].material or "concrete")
        each = f", {min(deep)} each" if len(deep) == 1 else ""
        out |= {s.uid: f"{len(stack)} {words} tiers{each}" for s in stack}
    return out
