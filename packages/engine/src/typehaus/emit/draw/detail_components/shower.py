"""Shower detail vocabulary — recess, tile over backer, glass panel, HRV takeoff.

Reference: ``sauna_shower_basement_detail_ifc.png``; dimensions from
``saunashowerdetail.json`` ``shower`` via ``config``.

There is no shower *assembly* — a shower is a fixture standing in a room — so the
recognition gate is the fixture itself: a resolved canvas object whose ``FixtureType``
is classed a shower or a tub-shower (``fixture_class``), cut by the
section plane. A ``tub-shower`` is an integral insert and draws as one (``tub_shower``);
every other shower is derived from its footprint and the walls around it:

* **recess** — the 4" drop in the floor structure that makes the pan curbless, finished
  with a mortar bed falling to a center drain;
* **tile over backer** — 3/4" tile on 1" cement board, on whichever footprint edge a wall
  face actually abuts (read from the resolved walls, never assumed);
* **glass** — the 1/2" frameless panel on the open edge, floated a 1" gap above the pan
  so the drawn enclosure ventilates the way the built one must. A shower whose type says
  ``curtain`` has none;
* **HRV takeoff** — every run in ``model.ducts`` the plane cuts inside the crop, at its own
  elevation and size.

Every part self-gates on its subject being in the cut, and none of it mutates construction
geometry. Nodes are ``Polyline``/``Hatch`` only, tagged ``detail-component:<name>``.
Section coordinates: ``u`` is the in-section axis, ``z`` is world z, both in model inches.
"""

from __future__ import annotations

from itertools import pairwise

from typehaus.emit.draw.detail_components import config as cfg
from typehaus.emit.draw.detail_components.geometry import (
    rect_region,
    wall_cut_bounds_m,
)
from typehaus.emit.draw.detail_components.tub_shower import tub_shower_components
from typehaus.emit.draw.lineweights import PROFILE
from typehaus.emit.draw.scene import IRNode
from typehaus.model.fixture_class import SHOWERS, FixtureClass
from typehaus.model.placeable_symbols.symbol_classes import fixture_class
from typehaus.quantities import M_PER_IN


def _fixture_type(model, type_ref):
    return next((t for t in model.plan.library.fixture_types if t.tag == type_ref), None)


def shower_objects_in_cut(model, direction: str, station: float):
    """``(canvas_object, fixture_type, (u_lo_m, u_hi_m))`` per shower the plane crosses."""
    out = []
    for obj in model.canvas_objects:
        ftype = _fixture_type(model, obj.type_ref)
        if fixture_class(ftype) not in SHOWERS:
            continue
        if not obj.footprint:
            continue
        xs = [p[0] for p in obj.footprint]
        ys = [p[1] for p in obj.footprint]
        # ``direction`` is the u-axis; the cut plane is at ``station`` on the other axis.
        cross_lo, cross_hi = (min(xs), max(xs)) if direction == "y" else (min(ys), max(ys))
        if not (cross_lo <= station <= cross_hi):
            continue
        span = (min(ys), max(ys)) if direction == "y" else (min(xs), max(xs))
        out.append((obj, ftype, span))
    return out


def _walled_sides(model, direction: str, station: float, u_lo_m: float, u_hi_m: float,
                  z_lo_m: float, z_hi_m: float) -> set:
    """Which footprint ends ("low"/"high") a wall face abuts — those take backer + tile."""
    sides: set = set()
    tol = cfg.SHOWER_WALL_ABUT_TOLERANCE_M
    for wall in model.walls:
        wall_top = wall.top_z1_m if wall.top_z1_m is not None else wall.z1_m
        if wall.z0_m > z_hi_m or wall_top < z_lo_m:
            continue
        lo, hi = wall_cut_bounds_m(wall, direction, station)
        if lo is None:
            continue
        if lo <= u_lo_m <= hi or 0.0 <= u_lo_m - hi <= tol:
            sides.add("low")
        if lo <= u_hi_m <= hi or 0.0 <= lo - u_hi_m <= tol:
            sides.add("high")
    return sides


def shower_recess(u_lo: float, u_hi: float, floor_z: float) -> list[IRNode]:
    """The 4" curbless recess: a mortar bed dropped into the floor, draining at center."""
    nodes = rect_region(u_lo, floor_z - cfg.SHOWER_RECESS_IN, u_hi, floor_z,
                        "shower-recess", "sealant", None, lineweight=PROFILE)
    center = (u_lo + u_hi) / 2.0
    nodes += rect_region(center - cfg.SHOWER_DRAIN_WIDTH_IN / 2.0,
                         floor_z - cfg.SHOWER_RECESS_IN - cfg.SHOWER_DRAIN_DEPTH_IN,
                         center + cfg.SHOWER_DRAIN_WIDTH_IN / 2.0,
                         floor_z - cfg.SHOWER_RECESS_IN + cfg.SHOWER_DRAIN_DEPTH_IN,
                         "shower-drain", "metal-dark", "SOLID", lineweight=PROFILE)
    return nodes


def shower_wall_lining(u_lo: float, u_hi: float, floor_z: float, height: float,
                       walled: set) -> list[IRNode]:
    """Tile over cement backer on each walled side, plus the tiled pan surface.

    The backer goes against the wall face, the tile inboard of it, both running from the
    recess bottom to the enclosure top — tile stopping at the floor line would put the
    seam exactly where the water stands.
    """
    z0 = floor_z - cfg.SHOWER_RECESS_IN
    z1 = floor_z + height
    nodes: list[IRNode] = []
    linings = {"low": 0.0, "high": 0.0}
    for side, in_sign, face_u in (("low", 1.0, u_lo), ("high", -1.0, u_hi)):
        if side not in walled:
            continue
        backer_in = face_u + in_sign * cfg.SHOWER_BACKER_IN
        nodes += rect_region(face_u, z0, backer_in, z1,
                             "shower-backer", "gwb", "gypsum", lineweight=PROFILE)
        nodes += rect_region(backer_in, z0, backer_in + in_sign * cfg.SHOWER_TILE_IN, z1,
                             "shower-tile", "tile", "metal", lineweight=PROFILE)
        linings[side] = cfg.SHOWER_BACKER_IN + cfg.SHOWER_TILE_IN
    # Pan surface: tile across the recess top, between whatever wall linings exist.
    nodes += rect_region(u_lo + linings["low"], floor_z - cfg.SHOWER_TILE_IN,
                         u_hi - linings["high"], floor_z,
                         "shower-tile", "tile", "metal", lineweight=PROFILE)
    return nodes


def shower_glass(u_lo: float, u_hi: float, floor_z: float, height: float,
                 walled: set) -> list[IRNode]:
    """The 1/2" frameless panel on each open edge, floated 1" above the pan."""
    nodes: list[IRNode] = []
    for side, in_sign, edge_u in (("low", 1.0, u_lo), ("high", -1.0, u_hi)):
        if side in walled:
            continue
        nodes += rect_region(edge_u, floor_z + cfg.SHOWER_GLASS_GAP_IN,
                             edge_u + in_sign * cfg.SHOWER_GLASS_IN, floor_z + height,
                             "shower-glass", None, "glass", lineweight=PROFILE)
    return nodes


def _duct_cuts(duct, direction: str, station: float):
    """Where the plane cuts a duct's run: ``(u0, z0, u1, z1)`` in metres, a box per stretch."""
    half_w, half_d = duct.width_m / 2.0, duct.depth_m / 2.0
    across, along = (0, 1) if direction == "y" else (1, 0)
    run = [(point[across], point[along], z)
           for point, z in zip(duct.path, duct.z_m, strict=True)]
    for (c0, u0, z0), (c1, u1, z1) in pairwise(run):
        if abs(c1 - c0) < 1e-6:  # a riser, or a stretch lying in the plane
            if abs(c0 - station) >= half_w:
                continue
            du, dz = (half_w, 0.0) if abs(u1 - u0) < 1e-6 else (0.0, half_d)
            yield min(u0, u1) - du, min(z0, z1) - dz, max(u0, u1) + du, max(z0, z1) + dz
        elif min(c0, c1) <= station <= max(c0, c1):
            t = (station - c0) / (c1 - c0)
            u, z = u0 + (u1 - u0) * t, z0 + (z1 - z0) * t
            yield u - half_w, z - half_d, u + half_w, z + half_d


def shower_hrv_duct(model, direction: str, station: float,
                    crop: tuple[float, float, float, float]) -> list[IRNode]:
    """Every resolved duct the plane cuts, at its own place and size, clipped to ``crop``
    (``u0, z0, u1, z1`` in inches). None in the crop, none drawn."""
    nodes: list[IRNode] = []
    for duct in model.ducts:
        for cut in _duct_cuts(duct, direction, station):
            u0, z0, u1, z1 = (v / M_PER_IN for v in cut)
            u0, z0, u1, z1 = (max(u0, crop[0]), max(z0, crop[1]),
                              min(u1, crop[2]), min(z1, crop[3]))
            if u0 < u1 and z0 < z1:
                nodes += rect_region(u0, z0, u1, z1,
                                     "shower-hrv-duct", "metal", "metal", lineweight=PROFILE)
    return nodes


def shower_components(model, crop, direction: str, station: float) -> list[IRNode]:
    """Everything the shower draws for one cut — recess, linings, glass, HRV takeoff."""
    if crop is None:
        return []
    (cu0, cz0), (cu1, cz1) = crop
    crop_u_lo, crop_u_hi = min(cu0, cu1) / M_PER_IN, max(cu0, cu1) / M_PER_IN
    crop_z_lo, crop_z_hi = min(cz0, cz1) / M_PER_IN, max(cz0, cz1) / M_PER_IN
    nodes: list[IRNode] = []
    found = False
    for obj, ftype, (u_lo_m, u_hi_m) in shower_objects_in_cut(model, direction, station):
        u_lo, u_hi = u_lo_m / M_PER_IN, u_hi_m / M_PER_IN
        if u_hi <= crop_u_lo or u_lo >= crop_u_hi:
            continue
        floor_z = obj.z_m / M_PER_IN
        if not (crop_z_lo <= floor_z <= crop_z_hi):
            continue
        found = True
        height = getattr(ftype, "height", None)
        height_in = height.meters / M_PER_IN if height is not None else cfg.SHOWER_ENCLOSURE_H_IN
        if fixture_class(ftype) is FixtureClass.TUB_SHOWER:
            # An integral insert: no recess, backer, tile or glass (I2-005).
            nodes += tub_shower_components(model, obj, ftype, direction, station)
            continue
        walled = _walled_sides(model, direction, station, u_lo_m, u_hi_m,
                               obj.z_m + 0.1, obj.z_m + 1.5)
        nodes += shower_recess(u_lo, u_hi, floor_z)
        nodes += shower_wall_lining(u_lo, u_hi, floor_z, height_in, walled)
        if getattr(ftype.shower_enclosure, "kind", None) != "curtain":
            nodes += shower_glass(u_lo, u_hi, floor_z, height_in, walled)
    if found:
        nodes += shower_hrv_duct(model, direction, station,
                                 (crop_u_lo, crop_z_lo, crop_u_hi, crop_z_hi))
    return nodes


def shower_overlay_for_slice(model, view) -> list[IRNode]:
    """Shower vocabulary for an authored ``Slice`` (documentation-only path).

    Same shape as ``sauna_overlay_for_slice``: the authored-Slice pipeline bypasses the
    derived detail machinery, so a hand-authored shower section would otherwise get none
    of the enclosure vocabulary. Self-gated on a shower fixture genuinely being in the
    cut; adds nothing to any other Slice and never mutates construction geometry.
    """
    if view.crop is None or view.cut_origin is None:
        return []
    direction = view.cut_direction or "x"
    station = view.cut_origin.xy_m[1] if direction == "x" else view.cut_origin.xy_m[0]
    crop = (view.crop[0].xy_m, view.crop[1].xy_m)
    return shower_components(model, crop, direction, station)
