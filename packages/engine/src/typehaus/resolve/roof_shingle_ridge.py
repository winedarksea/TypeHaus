"""A shingle roof's ridge as the roofer builds it: slot, vent, cap shingles (decision #175).

One ``RoofingStandard`` says what the maker prints; this lays it on one gable. A vented ridge
is a slot cut through the deck, underlayment and shingles (width off the ridge line, with or
without a ridge board), stopping short of the end wall (never over a rake overhang) and of a roof
the ridge dies into; the vent runs the whole ridge, or stops short of that roof; the cap
shingles run end to end over it. An unvented ridge gets the caps alone. Pieces nest: the
vent's underside is the shingles' top, the cap's the vent's top.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from shapely.geometry import Point, Polygon

from typehaus.model.enums import LayerFunction
from typehaus.model.spatial import Roof
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import panel_profile
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_edge_geometry import RidgeRun, roof_ridge_run, roof_slope
from typehaus.resolve.roof_geometry import roof_bearing_footprint, roof_height_at
from typehaus.resolve.roof_layer_setbacks import above_structure_layers
from typehaus.resolve.roof_vent_paths import roofing_standard

VENT_CONNECTION = "ridge:vent-body"
CAP_CONNECTION = "ridge:shingle-cap"
SHINGLE_RIDGE_CONNECTIONS = frozenset({VENT_CONNECTION, CAP_CONNECTION})
_LEVEL_M = 0.05  # a ridge end this close to another roof's surface dies into it
_EPS_M = 1e-4


@dataclass(frozen=True)
class RidgeLayout:
    """Stations along the ridge from ``ridge.p0`` (plan metres); slot/vent None when unvented."""

    ridge: RidgeRun
    length_m: float
    slot: tuple[float, float] | None
    slot_half_m: float
    vent: tuple[float, float] | None
    # A vented ridge whose standard names a vent but not its slot: nothing to cut or credit.
    undimensioned: bool = False


def _cladding_material(model: ResolvedModel, roof: ResolvedRoof):
    assembly = model.plan.library.resolve_assembly(roof.assembly) if roof.assembly else None
    layers = above_structure_layers(assembly)
    layer = next((lay for lay in reversed(layers) if lay.function is LayerFunction.CLADDING), None)
    material = model.plan.library.material(layer.material_ref) if layer is not None else None
    return layers, (material if getattr(material, "shingle", None) else None)


def _dies_into_roof(model: ResolvedModel, roof: ResolvedRoof, point) -> bool:
    return any(Point(point).distance(Polygon(other.footprint)) <= _EPS_M
               and abs(roof_height_at(other, point) - roof.ridge_z_m) <= _LEVEL_M
               for other in model.roofs if other.tag != roof.tag and len(other.footprint) >= 3)


def _end_wall_insets(model, roof, ridge, length: float) -> tuple[float, float]:
    """How far in from each ridge end its end wall stands: the rake overhang, else 0."""
    footprint = roof_bearing_footprint(model, roof)
    if footprint is None:
        return (0.0, 0.0)
    (x0, y0), (x1, y1) = ridge.p0, ridge.p1
    stations = [((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / length for x, y in footprint]
    return (max(min(stations), 0.0), max(length - max(stations), 0.0))


def shingle_ridge_layout(model: ResolvedModel, roof: ResolvedRoof) -> RidgeLayout | None:
    """The ridge's slot and vent stations, or None where the roof is not a shingle gable."""
    ridge = roof_ridge_run(roof)
    if ridge is None or _cladding_material(model, roof)[1] is None:
        return None
    standard = roofing_standard(model.plan)
    if standard is None:
        return None
    length = math.dist(ridge.p0, ridge.p1)
    element = model.plan.by_tag(roof.tag)
    trim = element.eave_trim if isinstance(element, Roof) else None
    needed = (standard.ridge_vent_width, standard.ridge_vent_height,
              standard.ridge_slot_half, standard.ridge_slot_half_board,
              standard.ridge_slot_end_wall, standard.ridge_slot_end_roof,
              standard.ridge_vent_past_slot, standard.ridge_vent_short_of_roof)
    if trim is None or not trim.soffit_vented or not standard.ridge_vent_material:
        return RidgeLayout(ridge, length, None, 0.0, None)
    if not all(needed):
        return RidgeLayout(ridge, length, None, 0.0, None, undimensioned=True)
    board = getattr(element, "ridge_seat", "") == "board"
    half = (standard.ridge_slot_half_board if board else standard.ridge_slot_half).meters
    ends = [_dies_into_roof(model, roof, p) for p in (ridge.p0, ridge.p1)]
    walls = _end_wall_insets(model, roof, ridge, length)
    lo, hi = (standard.ridge_slot_end_roof.meters if into_roof
              else inset + standard.ridge_slot_end_wall.meters
              for into_roof, inset in zip(ends, walls, strict=True))
    if length - lo - hi <= _EPS_M:
        return RidgeLayout(ridge, length, None, half, None)
    past, short = standard.ridge_vent_past_slot.meters, standard.ridge_vent_short_of_roof.meters
    vent = (max(lo - past, short) if ends[0] else 0.0,
            length - (max(hi - past, short) if ends[1] else 0.0))
    return RidgeLayout(ridge, length, (lo, length - hi), half, vent)


def ridge_slot_planes(model: ResolvedModel, roof: ResolvedRoof):
    """The roof's planes with the ridge slot cut from each side (``RoofPlane.slot``)."""
    from dataclasses import replace

    from typehaus.resolve.overlay import intersection

    layout = shingle_ridge_layout(model, roof)
    if layout is None or layout.slot is None:
        return roof.planes
    (x0, y0), (x1, y1) = layout.ridge.p0, layout.ridge.p1
    ux, uy = (x1 - x0) / layout.length_m, (y1 - y0) / layout.length_m
    nx, ny, half = -uy, ux, layout.slot_half_m
    a, b = layout.slot
    slot = Polygon([(x0 + ux * s + nx * d, y0 + uy * s + ny * d)
                    for s, d in ((a, -half), (b, -half), (b, half), (a, half))])
    planes = []
    for plane in roof.planes:
        cut = intersection(Polygon(plane.outline), slot)
        rings = tuple(tuple(poly.exterior.coords)[:-1] for poly in getattr(cut, "geoms", [cut])
                      if poly.geom_type == "Polygon" and poly.area > 1e-9)
        planes.append(replace(plane, slot=rings) if rings else plane)
    return tuple(planes)


def ridge_chevron(half_u: float, slope: float, thick_z: float):
    """A band over the ridge following the pitch: a ring in the run's (left-normal, up) frame,
    zero-based at its low edge."""
    return ((-half_u, 0.0), (0.0, slope * half_u), (half_u, 0.0),
            (half_u, thick_z), (0.0, slope * half_u + thick_z), (-half_u, thick_z))


def _chevron(half_u: float, slope: float, thick_z: float, lift: float, z0: float):
    """``(ring, bottom_z, top_z)``; ``lift`` raises its underside at the apex over the
    shingles' top ``z0``."""
    edge = z0 + lift - slope * half_u
    return ridge_chevron(half_u, slope, thick_z), edge, edge + slope * half_u + thick_z


def shingle_ridge_members(model: ResolvedModel, roof: ResolvedRoof,
                          layout: RidgeLayout) -> tuple[FramedMember, ...]:
    """The vent body (when vented) and the cap shingles over it, each one swept section."""
    standard = roofing_standard(model.plan)
    if standard is None or not (standard.ridge_cap_material and standard.ridge_cap_width
                                and standard.ridge_cap_exposure
                                and standard.ridge_cap_ply_thickness):
        return ()
    layers, _ = _cladding_material(model, roof)
    slope = abs(roof_slope(roof))
    factor = math.hypot(1.0, slope)
    z0 = layout.ridge.z_m + sum(lay.thickness.meters for lay in layers) * factor
    (x0, y0), (x1, y1) = layout.ridge.p0, layout.ridge.p1
    ux, uy = (x1 - x0) / layout.length_m, (y1 - y0) / layout.length_m

    def at(s: float) -> tuple[float, float]:
        return (x0 + ux * s, y0 + uy * s)

    def member(key, material, connection, s0, s1, half_u, thick, lift, width_m):
        ring, bottom, top = _chevron(half_u, slope, thick, lift, z0)
        return FramedMember(
            parent_uid=roof.uid, child_key=key, category="ridge_cap",
            profile=panel_profile(round(width_m / M_PER_IN, 3), round(thick / M_PER_IN, 3)),
            p0=at(s0), p1=at(s1), z0_m=bottom, z1_m=top, length_m=s1 - s0,
            connection=connection, material=material, section_ring=ring)

    members: list[FramedMember] = []
    lift = 0.0
    if layout.vent is not None:
        v0, v1 = layout.vent
        width, height = standard.ridge_vent_width.meters, standard.ridge_vent_height.meters
        lift = height * factor
        members.append(member("ridge-vent", standard.ridge_vent_material, VENT_CONNECTION,
                              v0, v1, width / 2.0 / factor, lift, 0.0, width))
    cap_w = standard.ridge_cap_width.meters
    plies = math.ceil(cap_w / standard.ridge_cap_exposure.meters - 1e-9)
    thick = plies * standard.ridge_cap_ply_thickness.meters * factor
    stretches = [("ridge-cap", 0.0, layout.length_m, 0.0)]
    if layout.vent is not None:  # the caps ride the vent's top; a stub short of it lies on shingles
        v0, v1 = layout.vent
        stretches = [("ridge-cap", v0, v1, lift)]
        stretches += [(f"ridge-cap-{end}", a, b, 0.0) for end, a, b in
                      (("lo", 0.0, v0), ("hi", v1, layout.length_m)) if b - a > _EPS_M]
    for key, s0, s1, raise_m in stretches:
        members.append(member(key, standard.ridge_cap_material, CAP_CONNECTION, s0, s1,
                              cap_w / 2.0 / factor, thick, raise_m, cap_w))
    return tuple(members)
