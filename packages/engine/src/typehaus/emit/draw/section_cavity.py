"""What the geometry IR deliberately does not carry — the fills, drawn by hand.

``geometry_build`` gives a cavity no solid: a batt shares its host structure layer's
polygon, so a second solid there would z-fight the studs in 3D. That omission is right for
the model and wrong for a *section*, because a batt between studs is exactly what the
drawing is cut to show — a roof that reads as 11-7/8" of solid timber is not a drawing of
this roof. So the fills are drawn here, from the resolved layer, unoutlined, and clipped to
the bay they actually occupy.

The opening split lives here for the same reason. ``geometry_walls.layer_solids`` jamb-splits
every layer that *has* a solid; a cavity has none, so the split around a window has to happen
on this side or the batt draws straight across the glass.

The real fix for the wall case is to emit the cavity as a solid inset to the framing bay,
which does not z-fight. That is its own geometry change with its own risk, and until it lands
this module is the honest statement of what the section knows that the IR does not.
"""

from __future__ import annotations

from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.palette import aia_layer, library_hatch
from typehaus.emit.draw.scene import Hatch, Polyline
from typehaus.emit.draw.section_clip import clip_polygon, clip_rect, quad_nodes, rect_nodes
from typehaus.emit.draw.section_labels import DrawnBand
from typehaus.emit.draw.section_rim import outside_floors
from typehaus.model.enums import LayerFunction
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.roof_gable_edge import gable_edges
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.geometry_walls import cuts_layer
from typehaus.resolve.intervals import subtract
from typehaus.resolve.roof_geometry import (
    roof_plane_z,
    roof_ridge_coordinate,
    roof_slope_factor,
)
from typehaus.resolve.roof_layer_setbacks import assembly_layer_spans, structure_datum_m


def emit_wall_cavity(b, model, wall, plane: CutPlane, crop, is_detail, min_draw,
                     wall_top, joints=None) -> None:
    """The batt between the studs, which the IR deliberately does not carry.

    ``geometry_build._wall_geometry`` skips cavity layers because a second solid on the
    structure layer's own polygon would z-fight it in 3D. For a section that omission is
    wrong — a batt between studs is exactly what the drawing is cut to show — so the fill is
    drawn here from the resolved layer, **unoutlined**, the way the roof's ``_CavityBand``
    is. The real fix is to emit the cavity as a solid *inset to the framing bay*, which does
    not z-fight; that is its own geometry change with its own risk.
    """
    openings = [op for op in model.openings if op.host_wall == wall.tag]
    for layer in wall.layers:
        if not layer.is_cavity or not layer.polygon:
            continue
        term = joints.termination(wall.uid, layer.name) if joints is not None else None
        band_z0, band_z1 = layer.band(wall)
        pattern = library_hatch(model.plan.library, layer.material_ref, layer.function)
        aia = aia_layer(layer.function)
        tag = f"{wall.tag}/{layer.name}"
        for (u0, u1) in ring_intervals(layer.polygon, plane):
            top_left = term.z(u0) if term is not None else min(wall_top, band_z1)
            top_right = term.z(u1) if term is not None else min(wall_top, band_z1)
            rect = clip_rect(u0, u1, band_z0, max(top_left, top_right), crop)
            if rect is None:
                continue
            ru0, ru1, rz0, rz1 = rect
            if is_detail and 0 < (ru1 - ru0) < min_draw:
                grow = (min_draw - (ru1 - ru0)) / 2.0
                ru0, ru1 = ru0 - grow, ru1 + grow
            if abs(top_left - top_right) > 1e-6:
                b.extend(quad_nodes(ru0, ru1, rz0, min(top_left, rz1), min(top_right, rz1),
                                    aia, pattern, wall.uid, tag,
                                    material=layer.material_ref, outline=False))
                continue
            # The IR jamb-splits every depth layer; a cavity has no IR solid, so the split
            # around an opening has to happen here or the batt draws across the window.
            cutting = [op for op in openings if cuts_layer(wall, layer.name, op)]
            for (z0, z1, void) in opening_splits(wall, cutting, plane.axis,
                                                  plane.station_m, rz0, rz1, skin=True):
                if void:
                    continue
                for a, c, floor in outside_floors(model, plane, (u0, u1), (z0, z1)):
                    b.extend(rect_nodes(ru0, ru1, a, c, aia, "airgap" if floor else pattern,
                                        wall.uid, tag, outline=False,
                                        material=None if floor else layer.material_ref))

def opening_splits(wall, openings, direction, station, z0, z1, skin=False):
    """Split a wall's z-band where the cut passes through an opening.

    ``skin``: a non-structure layer, cut from the datum under a seated exterior door
    (``skin_sill_m``, as ``geometry_walls.layer_solids`` does).
    """
    (sx, sy), (ex, ey) = wall.axis
    length = ((ex - sx) ** 2 + (ey - sy) ** 2) ** 0.5
    if length < 1e-9:
        return [(z0, z1, False)]
    # Station of the cut along the wall axis (only meaningful when the cut crosses it).
    a0, a1 = (sy, ey) if direction == "x" else (sx, ex)
    if (a0 - station) * (a1 - station) > 0:
        return [(z0, z1, False)]
    denominator = (a1 - a0) or 1e-12
    t = (station - a0) / denominator
    s = t * length
    bands: list[tuple[float, float, bool]] = []
    cut_openings = [
        op for op in openings
        if op.center_along_m - op.width_m / 2 <= s <= op.center_along_m + op.width_m / 2
    ]
    if not cut_openings:
        return [(z0, z1, False)]
    op = cut_openings[0]
    head_z = wall.base_ref_z_m + op.sill_m + op.height_m
    skin_sill = getattr(op, "skin_sill_m", None) if skin else None
    sill_z = wall.base_ref_z_m + (op.sill_m if skin_sill is None else skin_sill)
    if sill_z > z0:
        bands.append((z0, min(sill_z, z1), False))
    v0, v1 = max(sill_z, z0), min(head_z, z1)
    if v1 > v0:
        bands.append((v0, v1, True))
    if head_z < z1:
        bands.append((max(head_z, z0), z1, False))
    return bands or [(z0, z1, False)]

def emit_wall_coatings(b, model, wall, plane: CutPlane, crop, wall_top) -> None:
    """A coating has no solid in the IR (zero depth): it draws as a stroke on its host face,
    unhatched, broken where the cut passes through an opening."""
    openings = [op for op in model.openings if op.host_wall == wall.tag]
    for layer in wall.layers:
        if not layer.coating:
            continue
        z0, z1 = layer.band(wall)
        for (u0, _u1) in ring_intervals(layer.polygon, plane):
            for (s0, s1, void) in opening_splits(wall, openings, plane.axis, plane.station_m,
                                                 z0, min(z1, wall_top), skin=True):
                rect = None if void else clip_rect(u0 - 1e-9, u0 + 1e-9, s0, s1, crop)
                if rect is None:
                    continue
                u = u0 / M_PER_IN
                b.add(Polyline(points=((u, rect[2] / M_PER_IN), (u, rect[3] / M_PER_IN)),
                               layer=aia_layer(layer.function), lineweight=REFERENCE,
                               uid=wall.uid, tag=f"{wall.tag}/{layer.name}",
                               material=layer.material_ref))


def _rafter_plan_span(model, roof, plane: CutPlane) -> tuple[float, float] | None:
    """The rafters' in-section (u) extent — where the framed structure actually ends.

    A zero-overhang roof's structure layer stops at the rafters' plumb-cut tails (the
    bearing wall's stud face), well inboard of a footprint edge that laps the wall
    cladding. A gable whose raked plates reach the deck bounds its end bay where no joist
    stands beside it. ``None`` when the roof has no rafter members (a truss roof's structure
    band keeps the footprint; its fill is ``_truss_attic``'s).
    """
    axis = 0 if plane.axis == "x" else 1
    coords = [point[axis] for member in roof.members if member.category == "rafter"
              for point in (member.p0, member.p1)]
    if not coords:
        return None
    lo, hi = min(coords), max(coords)
    if plane.axis == roof.ridge_direction:
        for gable in gable_edges(model, roof):
            if gable.carries(plane.station_m):
                lo, hi = (min(lo, gable.hi), hi) if gable.end < lo else (lo, max(hi, gable.lo))
    return lo, hi

def _truss_attic(roof, plane: CutPlane):
    """``(u_lo, u_hi, ceiling_z, chord_drop)`` for a truss roof's attic; ``None`` for rafters.

    The attic is the box the trusses bound: bearing to bearing (the tails are overhang, not
    attic) and first truss to last. Its floor is the bottom chord's underside (the plate
    top), which the ceiling hangs from; ``chord_drop`` is the top chord's plumb depth under
    the roof plane. ``()`` for a station outside that box: a truss roof, nothing to fill.
    """
    from typehaus.resolve.framing.profiles import cross_section
    from typehaus.resolve.framing.roof_gable import ROOF_TRUSS_CATEGORY
    from typehaus.resolve.framing.truss_sticks import top_chord_frame

    trusses = [m for m in roof.members
               if m.category == ROOF_TRUSS_CATEGORY and m.truss is not None]
    if not trusses:
        return None
    points = [point for m in trusses for point in (m.p0, m.p1)]
    perps = [plane.perp_of(point) for point in points]
    if not min(perps) <= plane.station_m <= max(perps):
        return ()
    us = [plane.u_of(point) for point in points]
    drop = top_chord_frame(trusses[0], cross_section(trusses[0].profile))[3]
    return min(us), max(us), min(m.z0_m for m in trusses), drop


def _level_fill(a, b_, z0, z1, underside, ridge_u):
    """Blown fill is LEVEL: ``z0..z1`` from ``a`` to ``b_``, capped by the roof's underside."""
    knots = [a] + ([ridge_u] if ridge_u is not None and a < ridge_u < b_ else []) + [b_]
    us = set(knots)
    for (p, q) in zip(knots, knots[1:], strict=False):
        zp, zq = underside(p), underside(q)
        if (zp - z1) * (zq - z1) < 0:  # the fill's top meets the chord here
            us.add(p + (q - p) * (z1 - zp) / (zq - zp))
    top = [(u, max(z0, min(z1, underside(u)))) for u in sorted(us)]
    return [(a, z0), (b_, z0)] + list(reversed(top))


def roof_cavity_bands(asm, library):
    """``(layer, d0, d1)`` for each cavity fill, in the same datum frame.

    The batt between the rafters is not a layer of its own — it shares the bay's depth — so
    ``geometry_build`` does not give it a solid (it would z-fight the structure) and the IR
    cannot answer for it. It is the difference between a roof that reads as 11-7/8" of solid
    timber and one that reads as a batt between rafters, which is what the section is cut to
    show, so it is drawn here from the assembly. Held to the ceiling side: the remaining bay
    depth stays open.

    **A bay may hold several fills** (flash-and-batt), and they stack outward from the
    ceiling side in authored order — which is why the walk carries its own cursor rather
    than measuring every band off ``c0``. Drawing only the first would put the batt on the
    section and leave the 5" of foam against the deck invisible, on the one drawing whose
    whole job is to show what is in the bay.
    """
    datum = structure_datum_m(asm, library)
    bands = []
    for (layer, c0, c1) in assembly_layer_spans(asm, library):
        fills = getattr(layer, "cavity_fills", ())
        cursor = c0
        for fill in fills:
            depth = (fill.thickness.meters if fill.thickness is not None else c1 - c0)
            bands.append((_CavityBand(layer, fill, len(fills) > 1),
                          datum - (cursor + depth), datum - cursor))
            cursor += depth
    return bands


class _CavityBand:
    """A cavity fill dressed as a ``Layer`` so one band loop draws both.

    It borrows the host structure layer's function on purpose: the fill is clipped by the
    rafter plan span, exactly as its bay is, and carries no edge setback of its own.
    """

    __slots__ = ("name", "material_ref", "function", "_cavity")

    def __init__(self, host, cavity, named=False) -> None:
        # One fill borrows the bay's name ("rafter fill") because there is nothing to tell
        # it apart from; where a bay holds SEVERAL, the material is the only thing that
        # distinguishes two bands drawn one above the other, so it goes in the label — the
        # section's ladder would otherwise print "rafter fill" twice and name neither.
        self.name = f"{host.name} fill ({cavity.material_ref})" if named else \
            f"{host.name} fill"
        self.material_ref = cavity.material_ref
        self.function = host.function
        self._cavity = cavity

def roof_structure_band(asm, library):
    """``(layer, d0, d1)`` for the structure itself, in the same datum-down frame.

    Not drawn here — the rafters are drawn as *members*, which is the whole reason
    ``roof_parts`` stops at the structure. It is measured here anyway because the ladder
    still has to name the joist depth, and the bay outline this yields is the outline those
    members were cut to: the drawn rafter and this band coincide at every station.
    """
    datum = structure_datum_m(asm, library)
    return [(layer, datum - c1, datum - c0)
            for (layer, c0, c1) in assembly_layer_spans(asm, library)
            if layer.function is LayerFunction.STRUCTURE]


def emit_roof_cavity(b, model, roof, asm, plane: CutPlane, crop, library,
                     empty=()) -> list[DrawnBand]:
    """The bay fill, as a sloped band under the structure datum, clipped to the rafters.

    A truss roof's fill is blown onto the ceiling instead: level, and held to the attic
    the trusses bound (``_truss_attic``). Over the ``empty`` spans the rafters carry no fill:
    it lies on the flat ceiling below.

    Returns what it drew, so the ladder can aim at the outlines rather than at a second
    derivation of where they ought to be.
    """
    # ``False`` = measure the outline for the ladder but draw no fill: see
    # ``roof_structure_band``.
    bands = ([(entry, True) for entry in roof_cavity_bands(asm, library)]
             + [(entry, False) for entry in roof_structure_band(asm, library)])
    if not bands:
        return []
    intervals = ring_intervals(tuple(roof.footprint), plane)
    if not intervals:
        return []
    ridge_u = roof_ridge_coordinate(roof)
    slope_along_cut = (
        (roof.ridge_direction == "y" and plane.axis == "x")
        or (roof.ridge_direction == "x" and plane.axis == "y")
    )
    structure_span = _rafter_plan_span(model, roof, plane)
    attic = _truss_attic(roof, plane) if any(fill for (_band, fill) in bands) else None
    fill_base = max((d1 for ((_layer, _d0, d1), fill) in bands if fill), default=0.0)
    slope = roof_slope_factor(roof)
    drawn: list[DrawnBand] = []

    def plane_z(u: float) -> float:
        return roof_plane_z(roof, u if slope_along_cut else plane.station_m)

    def top_line(a: float, b_: float) -> list[tuple[float, float]]:
        fold = ([ridge_u] if slope_along_cut and ridge_u is not None and a < ridge_u < b_
                else [])
        return [(u, plane_z(u)) for u in ([a] + fold + [b_])]

    for (whole, ((layer, d0, d1), fill)) in ((i, band) for i in intervals for band in bands):
        for (u0, u1) in subtract(*whole, list(empty)) if fill and empty else [whole]:
            a, b_ = u0, u1
            if structure_span is not None:
                a, b_ = max(a, structure_span[0]), min(b_, structure_span[1])
            if b_ - a < 1e-9:
                continue
            if fill and attic is not None:
                # Blown attic fill: level on the ceiling, bearing to bearing, never sloped.
                if not attic:
                    continue
                a, b_ = max(u0, attic[0]), min(u1, attic[1])
                if b_ - a < 1e-9:
                    continue
                base = attic[2] + fill_base - d1
                polygon = _level_fill(a, b_, base, base + d1 - d0,
                                      lambda u: plane_z(u) - attic[3],
                                      ridge_u if slope_along_cut else None)
            else:
                # The depths are perpendicular to the plane; a section offsets vertically.
                top = top_line(a, b_)
                polygon = ([(u, z - d0 * slope) for (u, z) in top]
                           + [(u, z - d1 * slope) for (u, z) in reversed(top)])
            clipped = clip_polygon(polygon, crop)
            if len(clipped) < 3:
                continue
            pts = tuple((u / M_PER_IN, z / M_PER_IN) for (u, z) in clipped)
            if fill:
                b.add(Hatch(boundary=pts,
                            pattern=library_hatch(library, layer.material_ref,
                                                  layer.function.value)
                            or "batt",
                            layer="A-WALL-PATT", uid=roof.uid, material=layer.material_ref))
            name, depth = layer.name, (d1 - d0) / M_PER_IN
            framing = getattr(layer, "framing", None)
            if not fill and getattr(framing, "roof_frame", None) == "truss":
                # A truss's depth varies along it; the layer's is a placeholder (F4-006).
                name, depth = f"{name} ({framing.chord_member or framing.member} chords)", 0.0
            drawn.append(DrawnBand(name, depth, pts))
    return drawn
