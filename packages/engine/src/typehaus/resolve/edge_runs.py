"""Authored edge runs — fascia, gutter, flashing, glazing trim — and downspouts as solids.

Split out of ``accessories.py``; the same plain :class:`ResolvedSolid` prisms in the shared IR.
"""

from __future__ import annotations

import math

from typehaus.model.enums import TrimKind
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry import circle_outline, rect_between
from typehaus.resolve.geometry_ir import GMesh
from typehaus.resolve.gutter_formed import resolve_formed_gutter
from typehaus.resolve.model import ResolvedModel, ResolvedSolid, SolidSweep
from typehaus.resolve.round_solids import PIPE_FACETS as _PIPE_FACETS
from typehaus.resolve.sweep import (
    carried_up,
    rect_profile,
    round_profile,
    sweep_plan_silhouette,
)
from typehaus.resolve.trim_bands import drip_edge_bands, open_channel_bands

# Trim ``TrimKind`` values collapse onto a small render/IFC category set.
_TRIM_CATEGORY = {
    "fascia": "fascia",
    # The vented eave panel, not the dropped box ``resolve/soffits.py`` mints as "soffit":
    # one is the siding contractor's trim, the other the drywaller's ceiling.
    "soffit": "eave_soffit",
    "gutter": "gutter",
    "downspout": "downspout",
    "drip_flashing": "flashing",
    "wrb_counterflashing": "flashing",
    # A beam cap is formed metal like the flashing family, but it caps an exposed beam in a
    # wall plane and is the siding contractor's, not the roofer's — the BOM has always
    # billed it under ``_SIDING_EDGE_TRIM``. Collapsed onto "flashing" it rode the roofing
    # trade and the sunken-garden caps showed under Roof in the viewer, so it keeps its own
    # label and its own trade, exactly as the wall corner below does.
    "beam_cap": "beam_cap",
    # A wall corner closure is formed metal like the flashing family but it is the siding
    # contractor's, not the roofer's, so it keeps its own label and rides the siding trade.
    "wall_corner": "wall_corner",
    "movement_joint": "movement_joint",  # the mason's sealant joint, not formed metal
    "joint_cover": "joint_cover",  # a walked-on strip, not formed metal
    # The glazing extrusions share the edge-run shape but not the flashing category: they
    # are an aluminium order billed by the lineal foot, and the take-off groups on this.
    "glazing_channel": "glazing_trim",
    "glazing_bar": "glazing_trim",
}


def edge_run_category(plan, el) -> str:
    """The solid category of an edge run. A ``MovementJoint`` on a wall is the mason's; one
    on a slab or an isolation board is a ``sealant_joint``, the siding crew's caulk."""
    if el.kind is TrimKind.MOVEMENT_JOINT and el.host_ref:
        host = plan.by_tag(el.host_ref) if plan is not None else None
        if host is not None and host.element_kind not in ("Wall", "FoundationWall"):
            return "sealant_joint"
    return _TRIM_CATEGORY.get(el.kind.value, "flashing")


def resolve_edge_run(model: ResolvedModel, el, storey: str) -> None:
    path = [p.xy_m for p in el.path]
    if len(path) < 2:
        return
    if el.kind is TrimKind.GUTTER and resolve_formed_gutter(model, el, storey):
        return  # a catalog gutter whose whole formed piece is transcribed
    category = edge_run_category(getattr(model, "plan", None), el)
    section = getattr(el, "section", None)
    if section is not None:
        if el.vertical:
            raise ValueError(f"{el.tag}: formed sections require a horizontal plan run")
        from typehaus.resolve.flashing_caps import formed_run_mesh
        from typehaus.resolve.flashing_solids import flashing_solid

        for i, (a, b) in enumerate(zip(path[:-1], path[1:], strict=True)):
            model.solids.append(flashing_solid(
                uid=f"{el.uid}-{i:02d}", tag=f"{el.tag}-{i + 1}", storey=storey,
                category=category, mesh=formed_run_mesh(el, a, b), material=el.material,
                host_ref=el.host_ref or el.tag, billed_elsewhere=False))
        return
    top = el.top_elevation.meters
    z0 = top - el.depth.meters
    half = el.thickness.meters / 2.0
    # Two of the kinds are *formed* metal, not extruded stock, and the boxes-only solid IR
    # can only say so by composing the section out of bands (see :mod:`.trim_bands`). The
    # rest are genuinely one band and fall through to the plain extrusion below.
    recipe = _BANDED_SECTIONS.get(el.kind)
    if recipe is not None:
        _resolve_banded_run(model, el, storey, path, category, top, half,
                            recipe(2.0 * half, el.depth.meters))
        return
    pieces = [(path, None)]
    if el.kind is TrimKind.FASCIA:
        from typehaus.resolve.railings.fascia_pads import pad_spans, split_run

        pieces = split_run(path, pad_spans(model, el))
    segments = [(a, b, pad) for piece, pad in pieces
                for a, b in zip(piece[:-1], piece[1:], strict=True)]
    for i, (a, b, pad) in enumerate(segments):
        outline = rect_between(a, b, -half, half)
        deck = next((floor for floor in model.floors if floor.tag == el.host_ref), None)
        mesh = None
        low, high = z0, top
        if el.kind is TrimKind.FASCIA and deck is not None and deck.deck_plane is not None:
            # A fascia has vertical ends and follows the rim's rise, rather than tilting
            # its thickness or leaving a level strip hanging below a sloped deck.
            from typehaus.resolve.connector_geometry.mesh import plate_mesh

            prism = plate_mesh(tuple((x/M_PER_IN, y/M_PER_IN, z0/M_PER_IN)
                                     for x, y in outline), (0, 0, el.depth.inches))
            mesh = GMesh(positions=tuple((x, y, z + deck.deck_lift_at(x, y))
                                        for x, y, z in prism.positions), triangles=prism.triangles)
            low, high = min(p[2] for p in mesh.positions), max(p[2] for p in mesh.positions)
        model.solids.append(ResolvedSolid(
            uid=f"{el.uid}-{i:02d}", tag=f"{el.tag}-{'PAD-' if pad else ''}{i + 1}",
            storey=storey, category=category, outline=outline, z0_m=low, z1_m=high,
            material=pad or el.material, body_mesh=mesh,
        ))


#: Which edge-run kinds resolve as a composed section rather than as one extruded band.
#: A gutter is an open-top U, not the solid billet of aluminium a single bar would draw —
#: nothing rain could fall *into*. A drip edge is a bent angle: a flat leg lapped
#: under the roofing and a turn-down that throws the water clear. Both are the same recipes
#: the roof's *derived* trim uses, so an authored run and a derived one cannot drift into
#: different-looking metal on the same house.
_BANDED_SECTIONS = {
    TrimKind.GUTTER: open_channel_bands,
    TrimKind.DRIP_FLASHING: drip_edge_bands,
}


def _resolve_banded_run(model: ResolvedModel, el, storey: str, path, category: str,
                        top: float, half: float, bands) -> None:
    """Lay a composed section's bands across the ``[-half, +half]`` span the bar occupied.

    The run stays exactly where it was authored; only its cross-section stops being solid.
    """
    for key, offset, band_t, bottom_drop, top_drop in bands:
        left, right = _cross_span(half, offset, band_t, el.back_side)
        for i, (a, b) in enumerate(zip(path[:-1], path[1:], strict=True)):
            model.solids.append(ResolvedSolid(
                uid=f"{el.uid}-{i:02d}-{key}", tag=f"{el.tag}-{i + 1}-{key.upper()}",
                storey=storey, category=category,
                outline=rect_between(a, b, left, right),
                z0_m=top - bottom_drop, z1_m=top - top_drop,
                material=el.material, group=f"{el.uid}-{i:02d}",
            ))


#: The gooseneck's straight stub under the trough floor, before its first elbow.
_OUTLET_STUB_M = 2.0 * M_PER_IN


def leader_profile(el, direction: tuple[float, float]):
    """The leader's section in the sweep frame of a run heading ``direction`` in plan."""
    hx, hy = el.half_extents_m()
    if el.section is None:
        return round_profile(hx, _PIPE_FACETS)
    ux, uy = abs(direction[0]), abs(direction[1])
    return rect_profile(2.0 * (uy * hx + ux * hy), 2.0 * (ux * hx + uy * hy))


def resolve_downspout(model: ResolvedModel, el, storey: str) -> None:
    """The leader from the gutter outlet down to its discharge.

    A plumb one is a prism, faceted like the vent riser (``accessories._resolve_vent``) or
    its box. One whose outlet is off the drop is swept as one run: a stub, a 45-degree rake
    back to the wall (steeper if the drop is short), and the drop.
    """
    z0, z1 = el.bottom_elevation.meters, el.top_elevation.meters
    if z1 - z0 <= 0.0:
        return
    hx, hy = el.half_extents_m()
    (cx, cy) = el.position.xy_m
    outlet = el.outlet.xy_m if el.outlet is not None else (cx, cy)
    offset = math.dist(outlet, (cx, cy))
    # A drop too short for elbows, or an offset inside one leader depth, stays plumb.
    if offset > _OUTLET_STUB_M and z1 - z0 > 4.0 * _OUTLET_STUB_M:
        rake = min(offset, z1 - z0 - 2.0 * _OUTLET_STUB_M)
        knee = z1 - _OUTLET_STUB_M
        path = ((*outlet, z1), (*outlet, knee), (cx, cy, knee - rake), (cx, cy, z0))
        direction = ((cx - outlet[0]) / offset, (cy - outlet[1]) / offset)
        sweep = SolidSweep(path=path, profile=leader_profile(el, direction),
                           vertical_up=carried_up(path))
        model.solids.append(ResolvedSolid(
            uid=f"{el.uid}-00", tag=el.tag, storey=storey, category="downspout",
            outline=sweep_plan_silhouette(sweep), z0_m=z0, z1_m=z1, material=el.material,
            sweep=sweep))
        return
    outline = (circle_outline((cx, cy), hx, _PIPE_FACETS) if el.section is None else
               ((cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)))
    model.solids.append(ResolvedSolid(
        uid=f"{el.uid}-00", tag=el.tag, storey=storey, category="downspout",
        outline=outline, z0_m=z0, z1_m=z1, material=el.material))


def _cross_span(half: float, offset: float, band_t: float,
                back_side: str) -> tuple[float, float]:
    """A band's ``[left, right]`` offsets, given where its inboard end sits.

    The band recipes measure offsets from the section's *inboard* end. ``rect_between``
    measures from the path's left-hand normal, so when the building is on the left the two
    frames run in opposite directions and the offsets have to be mirrored — not merely
    relabelled.
    """
    if back_side == "left":
        right = half - offset
        return right - band_t, right
    left = -half + offset
    return left, left + band_t
