"""The words beside a printed detail: each layer the cut shows, once, as a builder names it."""

from __future__ import annotations

import re
from collections.abc import Iterable

from shapely.geometry import box

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.detail_visible import OWN
from typehaus.emit.draw.layer_words import (
    _framing_words,
    _layer_words,
    _layers,
    _sheet,
    _words,
    panel_words,
)
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline
from typehaus.emit.draw.section_poche import Cut, _polygon
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all
from typehaus.resolve.roof_lid import built_assemblies
from typehaus.resolve.solid_categories import is_pour_slab

_MIN_IN2 = 1.0          #: a sliver at the crop's edge is not named
SLIVER_IN = 1.0         #: nor a wall layer only this much of which enters the window
_STUDS_IN2 = 20.0       #: enough stud to point at
_STICK_IN = 18.0        #: a chord or rafter shorter than this is seen end on


def seen_along(model: ResolvedModel, nodes: Iterable[IRNode]) -> set[tuple]:
    """Outlines of wall layers the cut runs along instead of across: a face, not a build-up."""
    walls = {w.uid: w for w in model.walls}
    out = set()
    for node in nodes:
        if isinstance(node, Polyline) and node.closed and node.uid in walls and node.points:
            us = [u for u, _z in node.points]
            if node.layer != "S-FRAM" and max(us) - min(us) > (
                    2.0 * walls[node.uid].thickness_m / M_PER_IN + 6.0):
                out.add(node.points)
    return out


def layer_callouts(model: ResolvedModel, nodes: Iterable[IRNode], cut: Cut | None,
                   along: set[tuple] = frozenset()) -> list[Callout]:
    """Wall and roof layers, floors, slabs and footings: one label per wording."""
    nodes = list(nodes)
    hosts = {w.uid: (w, "studs") for w in model.walls}
    hosts |= {r.uid: (r, "rafters") for r in model.roofs}
    drawn: dict[tuple[str, str], list] = {}
    for node in nodes:
        if (isinstance(node, Polyline) and node.closed and node.uid in hosts and node.tag
                and node.points not in along and "/" in node.tag
                and (ring := _polygon(node.points)) is not None):
            drawn.setdefault((node.uid, node.tag.partition("/")[2]), []).append(ring)
    found: dict[str, list] = {}
    owns: dict[str, str] = {}
    floors = [cut.by_uid[f.uid].bounds for f in model.floors if f.uid in cut.by_uid
              and not cut.by_uid[f.uid].is_empty] if cut is not None else []
    for uid, (host, framing) in hosts.items():
        for text, shape, own in _named(
                model, host, framing,
                {name: rings for (u, name), rings in drawn.items() if u == uid}, floors):
            found.setdefault(text, []).append(shape)
            owns[text] = own
    for ring in (r for points in sorted(along) if (r := _polygon(points)) is not None):
        found.setdefault("Partition running along the cut", []).append(ring)
    for text, shape in _rafters(model, nodes):
        found.setdefault(text, []).append(shape)
        owns[text] = OWN["rafters"]
    if cut is not None:
        for text, shape, own in (*_floors(model, cut, nodes), *_pours(model, cut)):
            found.setdefault(text, []).append(shape)
            owns[text] = own
    out = []
    for text, shapes in found.items():
        shape = max(shapes, key=lambda s: s.area)
        out.append(Callout(text=text, shape=shape, own=owns.get(text, "")))
    return out


def _named(model, host, framing: str, rings: dict[str, list], floors=()):
    """``(words, shape, own pieces)`` for each layer drawn; two sheets of one material read as one.
    Studs are named clear of the ``floors``, whose rim stands in the same band."""
    merged: list[list] = []
    for name, shapes in rings.items():
        layer = _spec(model, host, name)
        if layer is None:
            continue
        if any(m[0] is layer for m in merged):
            next(m for m in merged if m[0] is layer)[2].extend(shapes)
            continue
        merged.append([layer, layer.thickness.inches, list(shapes)])
    order = {id(layer): i for i, layer in enumerate(_layers(model, host.assembly))}
    merged.sort(key=lambda m: order[id(m[0])])
    joined: list[list] = []
    for layer, inches, shapes in merged:
        last = joined[-1] if joined else None
        if (last is not None and layer.framing is None and last[0].framing is None
                and last[0].material_ref == layer.material_ref
                and order[id(layer)] - last[3] == 1):
            last[1] += inches
            last[2] += shapes
            last[3] = order[id(layer)]
            continue
        joined.append([layer, inches, shapes, order[id(layer)]])
    named: list[tuple] = []
    for layer, inches, shapes, index in joined:
        last = named[-1] if named else None
        if last is not None and index - last[4] == 1 and (
                panel := panel_words(model, (last[0], last[3]), (layer, inches))):
            named[-1] = (layer, panel, last[2] + shapes, inches, index)
            continue
        named.append((layer, _layer_words(model, layer, framing, inches), shapes, inches, index))
    for layer, words, shapes, _inches, _index in named:
        shape = union_all(shapes)
        if layer.framing is not None:
            shape = _clear_of(shape, floors)
        if words and shape.area > 0.0 and (
                framing == "rafters" or shape.bounds[3] - shape.bounds[1] > SLIVER_IN):
            own = "" if layer.framing is None else OWN[
                framing if layer.function.value == "structure" else "furring"]
            yield _tidy(words), shape, own


def _clear_of(shape, floors):
    """``shape`` above and below each floor's depth, or whole where little would be left."""
    u0, _z0, u1, _z1 = shape.bounds
    clear = shape
    for _a, low, _b, high in floors:
        clear = clear.difference(box(u0 - 1.0, low, u1 + 1.0, high))
    return clear if clear.area > _STUDS_IN2 else shape


def _rafters(model, nodes: list[IRNode]):
    """Each roof's framing and what fills its bays, off the members and fills drawn: a fill
    this cut does not show is not named (rafters over an insulated flat have none)."""
    for roof in model.roofs:
        layer = next((la for la in _layers(model, roof.assembly)
                      if la.function.value == "structure"), None)
        if layer is None:
            continue
        fills = {f.material_ref for f in layer.cavity_fills}
        rings = [ring for node in nodes if getattr(node, "uid", None) == roof.uid
                 and ((isinstance(node, Hatch) and node.material in fills)
                      or (isinstance(node, Polyline) and node.closed
                          and re.fullmatch(r"(rafter|truss)-\d+", node.tag or "")))
                 and (ring := _polygon(getattr(node, "points", None) or node.boundary))]
        filled = {node.material for node in nodes if isinstance(node, Hatch)
                  and getattr(node, "uid", None) == roof.uid and node.material in fills}
        long = [ring for ring in rings if _span(ring) > _STICK_IN]
        if long or filled:
            words = _layer_words(model, layer.model_copy(update={"cavity": tuple(
                f for f in layer.cavity_fills if f.material_ref in filled)}), "rafters")
            if filled and len(built_assemblies(model, roof)) > 1:  # aim at a bay that is filled
                rings = [ring for node in nodes if isinstance(node, Hatch)
                         and node.uid == roof.uid and node.material in filled
                         and (ring := _polygon(node.boundary))]
            if words:
                yield _tidy(words), union_all(rings)
        elif rings:   # one stick cut across: it, not the roof
            truss = any(m.truss is not None for m in roof.members)
            yield "Roof truss" if truss else "Rafter", max(rings, key=lambda r: r.area)


def _span(ring) -> float:
    u0, z0, u1, z1 = ring.bounds
    return max(u1 - u0, z1 - z0)


def _spec(model, host, name: str):
    """The assembly layer a drawn piece belongs to: a cut piece adds to its layer's name."""
    best = [la for la in _layers(model, host.assembly)
            if name == la.name or name.startswith(f"{la.name}-")]
    return max(best, key=lambda la: len(la.name)) if best else None


def _floors(model, cut: Cut, nodes: list[IRNode]):
    decks: dict[str, list] = {}
    for node in nodes:
        if isinstance(node, Polyline) and node.closed and node.tag == "deck" \
                and (ring := _polygon(node.points)) is not None:
            decks.setdefault(node.uid or "", []).append(ring)
    for floor in model.floors:
        shape = cut.by_uid.get(floor.uid)
        joists = getattr(model.plan.by_tag(floor.tag), "joists", None)
        if shape is None or joists is None or shape.area < _MIN_IN2:
            continue
        words = _framing_words(joists.member, joists.spacing, "joists", None)
        deck = getattr(model.plan.by_tag(floor.tag), "subfloor", None)
        if deck is not None and floor.uid in decks:
            words = f"{_sheet(model, deck.material_ref, deck.thickness.inches)} on {words}"
            yield _tidy(words), union_all(decks[floor.uid]), OWN["deck"]
        else:   # its joists alone, over a window that stops under the sheet
            yield _tidy(words), shape, OWN["joists"]


def _pours(model, cut: Cut):
    from typehaus.emit.draw.detail_site import tiers

    steps = tiers(model, cut)
    for solid in model.solids:
        shape = cut.by_uid.get(solid.uid)
        if shape is None or shape.area < _MIN_IN2 or solid.derived:
            continue
        own = re.escape(solid.tag)
        if solid.uid in steps:
            yield _tidy(steps[solid.uid]), shape, own
        elif is_pour_slab(solid.category):
            words = _words(model, solid.material or "concrete")
            deep = dim_text((solid.z1_m - solid.z0_m) / M_PER_IN)
            yield _tidy(f"{deep} {words} slab"), shape, own
        elif solid.category == "footing":
            z0, z1 = solid.z0_m, solid.z1_m
            yield (f"{dim_text((z1 - z0) / M_PER_IN)} footing, see the foundation plan", shape,
                   own)


def _tidy(words: str) -> str:
    """Sentence case, and a fraction never parted from its inch."""
    words = re.sub(r"\bslab slab\b", "slab", words)
    size = re.match(r'(\d[\d /]*")\s', words)
    if size and words.count(size.group(1)) > 1:   # the product's own name repeats its size
        words = size.group(0) + re.sub(rf"(?<![\d ])\s*{re.escape(size.group(1))}", "",
                                       words[size.end():]).strip()
    return re.sub(r"(\d) (\d+/\d)", "\\1\u00a0\\2", words[:1].upper() + words[1:])


def continuity_note(model: ResolvedModel, transition, walls, rim: bool = True) -> str | None:
    """What stays unbroken across the joint, as one general note; ``rim`` is whether the
    house fills that floor's rim."""
    by_place: dict[str, list[str]] = {}
    for claim in getattr(transition, "continuity", ()) or ():
        if claim.to_face == "rim-insulation" and not rim:
            continue
        start, end = (_face_words(model, walls, f) for f in (claim.from_face, claim.to_face))
        place = start if start == end else f"{start} to {end}"
        by_place.setdefault(place, []).append(str(getattr(claim.control, "value", claim.control)))
    if not by_place:
        return None
    parts = [f"{' and '.join(controls)} at the {place}" for place, controls in by_place.items()]
    return f"Keep unbroken across this joint: {'; '.join(parts)}."


def _face_words(model, walls, face: str) -> str:
    name, _, side = face.rpartition("-")
    where = {"ext": "outer face of the ", "int": "inner face of the "}.get(side)
    if where is None:
        name, where = face, ""
    for wall in walls:
        for layer in _layers(model, wall.assembly):
            if layer.name == name:
                return where + _words(model, layer.material_ref)
    return where + {"wrb": "water-resistive barrier"}.get(name, name.replace("-", " "))
