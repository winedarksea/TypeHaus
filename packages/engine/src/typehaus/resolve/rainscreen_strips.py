"""Panel ends over the cladding's trim, and the perforated strips some of them still need.

A metal panel takes no strip at a window, door head or base (owner, 2026-12-28): the trim's solid
seat already covers its voids, so the end hangs ``PANEL_END_GAP_IN`` over it, shut to insects and
free to drain.

A strip stays where the gap is wider than insects allow or spans a slot: at the BBD75 band the
lower panel stops 1" under the Transition Trim's seat and a strip across it is the cavity's
vented outlet (the upper panel hangs 1/4" over on none, ``notes/metal_trim_kit.md``). Over a
non-metal rainscreen's head flashing the cladding stands off as its maker asks, and a flat
perforated aluminium strip closes the cavity's foot under it (``opening_head_drip``).
"""

from __future__ import annotations

import math

from typehaus.model.enums import TrimKind
from typehaus.quantities import M_PER_IN
from typehaus.resolve.cladding_trim.band_joint import (
    authored_joints_m,
    band_joint,
    wall_band_joint,
)
from typehaus.resolve.cladding_trim.members import split_stock_run
from typehaus.resolve.cladding_trim.section import folded_section_mesh
from typehaus.resolve.metal_skin_profiles import SHEET_24_GA_M
from typehaus.resolve.model import ResolvedSolid
from typehaus.resolve.rainscreen_closures import (
    BUG_SCREEN_MATERIAL,
    BUG_SCREEN_SHEET_IN,
    BUG_SCREEN_STOCK_IN,
    opening_head_spans,
    rainscreen_band,
    screens_rainscreen_base,
)

STRIP_PRODUCT = "PANEL_END_STRIP"
BAND_OUTLET_PRODUCT = "BAND_OUTLET_STRIP"
#: A strip is cut this short of each edge of its seat, so its aluminium edge stands off the
#: steel legs (and the band girt's KDAT) it lies between; the gap is under the 1/8" hole.
STRIP_EDGE_CLEAR_IN = 1.0 / 32.0
#: A metal panel end over its trim's seat: at the 1/8" insect limit.
PANEL_END_GAP_IN = 0.125


def base_foot_drop_m(model, layer) -> float:
    """How far the base trim's foot has fallen under the panel's outer face (BBD75's 5 deg),
    where the slot over it is widest; 0 for a level foot or no kit base."""
    from typehaus.library.trim.catalog import kit_part, trim_profiles
    from typehaus.model.cladding_trim import TrimCondition

    material = next((m for m in model.plan.library.materials if m.tag == layer.material_ref),
                    None)
    key = material and kit_part(material, TrimCondition.BASE, model.plan)
    if not key:
        return 0.0
    (x1, z1), (x2, z2) = trim_profiles(model.plan)[key].section_in[1:3]
    return max(0.0, z1 - z2) / (x2 - x1) * min(layer.thickness_m, (x2 - x1) * M_PER_IN)


def hung_head_z(wall, opening) -> float | None:
    """Where the panel ends over a metal-trimmed window on a rainscreen, else ``None``."""
    seat = getattr(opening, "window_seat", None)
    if (opening.kind != "window" or seat is None or not seat.metal_trim
            or rainscreen_band(wall.layers) is None):
        return None
    return (wall.base_ref_z_m + opening.sill_m + opening.height_m - seat.head_drop_m
            + SHEET_24_GA_M + PANEL_END_GAP_IN * M_PER_IN)


def panel_hangs(model, wall) -> bool:
    """Whether ``wall`` is skinned in profiled metal, whose ends hang over solid trim."""
    from typehaus.resolve.board_batten import PANEL_PROFILES

    metals = {m.tag for m in model.plan.library.materials if m.finish in PANEL_PROFILES}
    return any(layer.function == "cladding" and layer.material_ref in metals
               for layer in wall.layers)


def hung_bases(model) -> set[str]:
    """Walls whose panel ends hang over the screened base's trim: no strip, no closure."""
    return {wall.tag for wall in model.walls
            if screens_rainscreen_base(model, wall) and panel_hangs(model, wall)}


def hung_heads(model) -> set[str]:
    """Openings whose panel end hangs over a window head trim: no strip, no closure."""
    return {o.tag for wall in model.walls for o in model.openings
            if o.host_wall == wall.tag and hung_head_z(wall, o) is not None}


def apply_band_joints(model) -> None:
    """Stamp each wall with the girt course behind each detailed panel joint, before any is laid.

    Only a joint the material's kit details is cut (``resolve/board_batten.py``), so only those
    are stamped (``furring.course_elevations`` lays them)."""
    from dataclasses import replace

    walls = []
    for wall in model.walls:
        girts = sorted({detail.girt_bottom(z) for layer in wall.layers
                        if layer.function == "cladding"
                        and (detail := band_joint(model.plan, layer.material_ref)) is not None
                        for z in authored_joints_m(model.plan, wall, layer)})
        walls.append(replace(wall, panel_joint_girts_m=tuple(girts)) if girts else wall)
    model.walls = walls


def _sheet(seat, origin, outward, along, length, thickness):
    """``seat`` = (dx, dz) from ``origin`` in (outward, up); the sheet's underside rests on it.
    ``folded_section_mesh`` thickens below a line run outward."""
    return folded_section_mesh(((0.0, thickness), (seat[0], seat[1] + thickness)), origin,
                               (*outward, 0.0), (0.0, 0.0, 1.0),
                               (along[0] * length, along[1] * length, 0.0), thickness)


def _solid(model, uid, tag, storey, host, product, category, material, mesh, length, stock):
    xs, ys, zs = zip(*mesh.positions, strict=True)
    model.solids.append(ResolvedSolid(
        uid=uid, tag=tag, storey=storey, category=category, material=material,
        product=product, host_ref=host, body_mesh=mesh, derived=True,
        outline=((min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))),
        z0_m=min(zs), z1_m=max(zs), trim_length_m=length,
        trim_stock_length_in=round(stock / M_PER_IN, 6) if stock else None))


def add_strip_run(model, *, uid, tag, storey, host, product, origin, outward, along, seat,
                  length) -> None:
    """A strip lying on its seat along ``length``, cut from stock and butted.

    ``seat`` is the full (outward, up) run between the legs; the strip is held
    ``STRIP_EDGE_CLEAR_IN`` off each end of it."""
    sheet = BUG_SCREEN_SHEET_IN * M_PER_IN
    run = math.hypot(*seat)
    clear = STRIP_EDGE_CLEAR_IN * M_PER_IN
    unit = (seat[0] / run, seat[1] / run)
    origin = (origin[0] + outward[0] * unit[0] * clear, origin[1] + outward[1] * unit[0] * clear,
              origin[2] + unit[1] * clear)
    seat = (unit[0] * (run - 2 * clear), unit[1] * (run - 2 * clear))
    for index, (start, end, stock) in enumerate(split_stock_run(
            length, (BUG_SCREEN_STOCK_IN * M_PER_IN,), 0.0)):
        point = (origin[0] + along[0] * start, origin[1] + along[1] * start, origin[2])
        piece = end - start
        _solid(model, f"{uid}-{index}", f"{tag}-{index + 1}", storey, host, product,
               TrimKind.BUG_SCREEN.value, BUG_SCREEN_MATERIAL,
               _sheet(seat, point, outward, along, piece, sheet), piece, stock)


def resolve_panel_end_strips(model) -> None:
    _base_strips(model)
    _head_strips(model)
    _band_strips(model)


def _base_strips(model) -> None:
    from typehaus.library.trim.catalog import trim_profiles
    from typehaus.resolve.cladding_trim.base import base_trim_spans

    for face, key, span, lo, hi, z, depth in base_trim_spans(model):
        if not screens_rainscreen_base(model, face.wall) or panel_hangs(model, face.wall):
            continue
        section = trim_profiles(model.plan)[key].section_in
        seat = tuple((b - a) * M_PER_IN for a, b in zip(section[1], section[2], strict=True))
        x, y = face.xy(lo, depth)
        add_strip_run(model, uid=f"{face.wall.uid}-basestrip-{span}",
                      tag=f"{face.wall.tag}-BASESTRIP-S{span}", storey=face.wall.storey,
                      host=face.wall.tag, product=STRIP_PRODUCT, origin=(x, y, z),
                      outward=face.n, along=face.d, seat=seat, length=hi - lo)


def _head_strips(model) -> None:
    """Door heads and the generic Z over a non-metal rainscreen."""
    from typehaus.library.trim.generic import HEAD_FLASHING_CLADDING_CLEARANCE_IN
    from typehaus.resolve.flashing_config import FLASHING
    from typehaus.resolve.opening_flashing import head_flashing_section, opening_flashing_frame
    from typehaus.resolve.opening_head_drip import DRIP_HEAD_PRODUCT

    heads = {s.host_ref: s.product for s in model.solids if s.category == "cladding_trim"
             and s.product in ("DOOR_HEAD_CUSTOM", DRIP_HEAD_PRODUCT)}
    for wall in model.walls:
        if panel_hangs(model, wall):
            continue
        for opening, _s0, _s1, _z in opening_head_spans(model, wall):
            product = heads.get(opening.tag)
            frame = opening_flashing_frame(model, wall, opening) if product else None
            if frame is None:
                continue
            head = head_flashing_section(wall, opening, frame, FLASHING)
            (water, bend), (front, seat_z) = head.points[1], head.points[2]

            def line(depth, water=water, bend=bend, front=front, seat_z=seat_z):
                return bend + (seat_z - bend) * (depth - water) / (front - water)

            # Over a generic Z the cladding stands clear of the flashing (James Hardie:
            # 1/4", uncaulked), and the strip under its bottom edge with it.
            lift = (HEAD_FLASHING_CLADDING_CLEARANCE_IN * M_PER_IN
                    if product == DRIP_HEAD_PRODUCT else 0.0)
            add_strip_run(model, uid=f"{opening.uid}-headstrip", tag=f"{opening.tag}-HEADSTRIP",
                          storey=wall.storey, host=opening.tag, product=STRIP_PRODUCT,
                          origin=frame.point(head.start, frame.mount, line(frame.mount) + lift),
                          outward=frame.outward, along=frame.along,
                          seat=(frame.clad - frame.mount, line(frame.clad) - line(frame.mount)),
                          length=head.span)


def band_screen_spans(model, wall) -> list[tuple[float, float, float]]:
    """``(joint z, s0, s1)`` along a rainscreened panel joint (``cladding_trim.bands``)."""
    from typehaus.resolve.cladding_trim.bands import band_spans

    return band_spans(model, wall) if rainscreen_band(wall.layers) is not None else []


def _band_strips(model) -> None:
    from typehaus.resolve.cladding_trim.runs import cladding_face

    for wall in model.walls:
        spans = band_screen_spans(model, wall)
        if not spans:
            continue
        detail = wall_band_joint(model.plan, wall)
        width = detail.profile.section_in[2][0] * M_PER_IN
        layer = next(ly for ly in wall.layers if ly.function == "cladding")
        face = cladding_face(wall, layer)
        for index, (joint, lo, hi) in enumerate(spans, 1):
            x, y = face.xy(lo)
            add_strip_run(model, uid=f"{wall.uid}-bandstrip-lower-{index}",
                          tag=f"{wall.tag}-BANDSTRIP-LOWER-{index}", storey=wall.storey,
                          host=wall.tag, product=BAND_OUTLET_PRODUCT,
                          origin=(x, y, detail.panel_top(joint)), outward=face.n, along=face.d,
                          seat=(width, 0.0), length=hi - lo)
