"""Cut framing members — floors, walls, roofs — for the section (→ 30 §Details).

Split out of ``section.py`` unchanged. A member either crosses the cut plane (draw its
section face, sized from its profile) or runs *along* it at a station (draw its elevation,
raked if it carries end elevations). The birdsmouth notch, the I-joist flange lines and the
representative-rafter pick all live on this side because they are member conventions, not
assembly ones.
"""

from __future__ import annotations

from typehaus.emit.draw.lineweights import FAINT, LIGHT, PROFILE
from typehaus.emit.draw.palette import library_hatch
from typehaus.emit.draw.scene import Hatch, Polyline
from typehaus.emit.draw.section_clip import (
    clip_polygon,
    clip_rect,
    clip_segment,
    profile_band,
    rect_nodes,
)
from typehaus.emit.draw.section_sheet_metal import (
    SheetCut,
    emit_sheet_cuts,
    is_membrane,
    member_sheet_rank,
    sheet_members_by_uid,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane

_TRUSS_BAY_M = 0.65     #: a cut this far past the last common truss is still under the roof


def emit_framing_cuts(b, model, hosts, plane, crop, representative_roles=(),
                      sheet_cuts: list | None = None, stand_in_beyond: bool = False,
                      nearest_truss: bool = False) -> None:
    """Slice each host's ``<uid>::framing`` element — one loop for every family of stick.

    ``member_solid`` is the one member solid every emitter already shares, so the cut face
    is the same shape IFC sweeps and glTF draws — orient, rake, birdsmouth and all. A winder
    tread, whose plan outline is a trapezoid no box can express, rides through as its prism
    instead of being silently squared off.

    ``representative_roles`` names the roles that get the *nearest member* when none is cut.
    A rafter runs along the cut plane, so it draws only when one lands on the station — which
    a wall-midpoint cut rarely does, and an eave detail with no rafter in it is not an eave
    detail. ``nearest_station`` names and tests that logic. ``stand_in_beyond`` draws that
    member as a light outline beyond the cut instead (``JointPlan.stand_in_beyond``).
    ``nearest_truss`` draws the nearest roof truss running along a cut that falls between two:
    without it nothing stands on the plate.
    """
    from typehaus.resolve.geometry_slice import nearest_station, slice_part

    for host in hosts:
        element = model.geometry.by_uid(f"{host.uid}::framing")
        if element is None or _host_is_far(host, plane, crop):
            continue
        missed: dict[str, list] = {}
        cut: set[str] = set()
        trusses = _trusses_by_uid(host)
        near = _nearest_truss(trusses, plane) if nearest_truss else None
        sheets = sheet_members_by_uid(host)
        for part in element.parts:
            catalog = part.catalog
            if catalog is None:
                continue
            profiles = slice_part(part, plane)
            sheet = sheets.get(part.member_uid)
            if sheet is not None:
                cuts = [SheetCut(member_sheet_rank(sheet), tuple(profile.outline), host.uid,
                                 f"{catalog.name}", catalog.material_ref, is_membrane(sheet))
                        for profile in profiles]
                if sheet_cuts is None:
                    emit_sheet_cuts(b, cuts, crop)
                else:
                    sheet_cuts.extend(cuts)
                continue
            if part.member_uid in trusses and _emit_truss(
                    b, trusses[part.member_uid], part, plane, crop, host.uid,
                    model.plan.library, bool(profiles) or part.member_uid == near):
                continue
            if not profiles and catalog.role in representative_roles:
                if _u_span_overlaps_crop(part, plane, crop):
                    missed.setdefault(catalog.role, []).append(part)
                continue
            if profiles:
                cut.add(catalog.role)
            _emit_part_profiles(b, profiles, crop, host.uid, catalog, model.plan.library)
        for role, parts in missed.items():
            if role in cut or not _crosses(model, host, plane):
                continue  # one was cut, or the plane misses the host: no stand-in
            solids = [solid for part in parts for solid in part.solids]
            station = nearest_station(solids, plane)
            if station is None:
                continue
            stand_in = CutPlane(axis=plane.axis, station_m=station)
            for part in parts:
                if stand_in_beyond:
                    _emit_beyond_profiles(b, slice_part(part, stand_in), crop, host.uid,
                                          part.catalog.name)
                else:
                    _emit_part_profiles(b, slice_part(part, stand_in), crop, host.uid,
                                        part.catalog, model.plan.library)


def _crosses(model, host, plane) -> bool:
    """Whether the plane cuts the roof's own layers: a dormer behind it lends no rafter."""
    from typehaus.resolve.geometry_slice import slice_part

    element = model.geometry.by_uid(host.uid)
    return element is None or any(slice_part(part, plane) for part in element.parts)


def _trusses_by_uid(host) -> dict:
    """The host's trusses that carry a shape (a roof truss's ``TrussShape``, an open-web
    floor truss's ``OpenWebShape``), keyed as their IR part is."""
    from typehaus.resolve.framing.roof_gable import ROOF_TRUSS_CATEGORY
    from typehaus.resolve.geometry_members import member_uid

    return {member_uid(member): member for member in getattr(host, "members", ())
            if (member.category == ROOF_TRUSS_CATEGORY and member.truss is not None)
            or member.web is not None}


def _nearest_truss(trusses: dict, plane) -> str | None:
    """The uid of the roof truss along the cut nearest it, for a cut under the trusses."""
    away = {uid: truss.p0[plane.perp_index] - plane.station_m for uid, truss in trusses.items()
            if truss.truss is not None and not truss.truss.gable
            and abs(truss.p0[plane.perp_index] - truss.p1[plane.perp_index]) < 1e-6}
    if not away or not min(away.values()) - _TRUSS_BAY_M <= 0 <= max(away.values()) + _TRUSS_BAY_M:
        return None
    return min(away, key=lambda uid: abs(away[uid]))


def _emit_truss(b, member, part, plane, crop, uid, library, is_cut) -> bool:
    """A truss as its chords and webs, not its envelope box (``section_truss``)."""
    from typehaus.emit.draw.section_floor_truss import emit_floor_truss_cut
    from typehaus.emit.draw.section_truss import emit_truss_cut
    from typehaus.resolve.framing.profiles import cross_section

    catalog = part.catalog
    material = catalog.material_ref
    pattern = (library_hatch(library, material) or "metal") if material else "lumber"
    emit = emit_floor_truss_cut if member.web is not None else emit_truss_cut
    return emit(b, member, cross_section(member.profile), plane, crop, uid,
                          catalog.name, pattern, material, is_cut)


def emit_floor_deck_cuts(b, model, plane, crop) -> None:
    """The subfloor SHEET each floor carries, cut like any other body.

    ``emit_framing_cuts`` reaches ``<uid>::framing`` and a floor's deck is a separate IR
    element on the floor's own uid, so the sheet was drawn by nothing: every section in the
    house showed joists with bare air on top of them. It only became visible when the
    breezeway's walking surface stopped being a ``Slab`` — a Slab is a solid and solids are
    cut — and its detail lost the plank it is a detail of.
    """
    from typehaus.resolve.geometry_slice import slice_part

    for floor in model.floors:
        if _host_is_far(floor, plane, crop):
            continue
        element = model.geometry.by_uid(floor.uid)
        if element is None:
            continue
        for part in element.parts:
            if part.catalog is None:
                continue
            _emit_part_profiles(b, slice_part(part, plane), crop, floor.uid, part.catalog,
                                model.plan.library)


def emit_wall_skin_cuts(b, model, plane, crop) -> None:
    """Each wall's skin above its plate (``<uid>::skin``), cut in every mode as its layers are."""
    from typehaus.resolve.geometry_slice import slice_part
    from typehaus.resolve.model_wall_skin import wall_skin_uid

    for wall in model.walls:
        element = model.geometry.by_uid(wall_skin_uid(wall))
        if element is None or _host_is_far(wall, plane, crop):
            continue
        for part in element.parts:
            _emit_part_profiles(b, slice_part(part, plane), crop, wall.uid, part.catalog,
                                model.plan.library)


# How far a framing member may reach past its host's own plan outline: the wall→roof closure
# bands and the derived trim stand outboard of the wall they continue, and a rafter tail past
# the roof footprint. Generous on purpose — this is a *reject*, and a wrong reject silently
# deletes geometry from a drawing.
_HOST_MARGIN_M = 1.0


def _host_is_far(host, plane, crop) -> bool:
    """Whether every member of ``host`` is certainly outside this cut and its crop.

    One bbox test per host instead of a slice attempt per member. A detail's crop is a
    two-foot window on a sixty-foot building, so nearly every wall in the model is rejected
    here — which is what keeps the drawing stage from scaling with (details x members).
    """
    points = _host_plan_points(host)
    if not points:
        return False
    perps = [point[plane.perp_index] for point in points]
    if not (min(perps) - _HOST_MARGIN_M <= plane.station_m <= max(perps) + _HOST_MARGIN_M):
        return True
    if crop is None:
        return False
    (cu0, _z0), (cu1, _z1) = crop
    us = [point[plane.u_index] for point in points]
    return (max(us) + _HOST_MARGIN_M < min(cu0, cu1)
            or min(us) - _HOST_MARGIN_M > max(cu0, cu1))


def _host_plan_points(host):
    """The host's own plan outline: a wall's axis, a roof's footprint, a floor's deck."""
    axis = getattr(host, "axis", None)
    if axis is not None:
        return list(axis)
    for attribute in ("footprint", "deck_outline"):
        outline = getattr(host, attribute, None)
        if outline:
            return list(outline)
    return []


def _u_span_overlaps_crop(part, plane, crop) -> bool:
    """Whether the part's in-section span reaches the crop at all.

    Two rafters share every station at a gable (one per roof plane); only the one whose run
    is actually under the crop is the eave the detail is about.
    """
    if crop is None:
        return True
    (cu0, _z0), (cu1, _z1) = crop
    lo, hi = min(cu0, cu1), max(cu0, cu1)
    from typehaus.resolve.geometry_slice import perp_values

    us = [value for solid in part.solids
          for value in perp_values(solid, plane.u_index)]
    return bool(us) and min(us) <= hi and max(us) >= lo


def _emit_part_profiles(b, profiles, crop, uid, catalog, library=None) -> None:
    material = catalog.material_ref
    pattern = (library_hatch(library, material) or "metal") if material else "lumber"
    for profile in profiles:
        _emit_member_profile(b, profile, crop, uid, catalog.name, catalog.profile,
                             pattern, material)


def _emit_beyond_profiles(b, profiles, crop, uid, tag) -> None:
    """A stand-in member the cut misses, seen BEYOND it: a light outline, no hatch or flanges."""
    for profile in profiles:
        clipped = clip_polygon(profile.outline, crop)
        if len(clipped) >= 3:
            b.add(Polyline(points=tuple((u / M_PER_IN, z / M_PER_IN) for (u, z) in clipped),
                           layer="A-WALL-BEYD", closed=True, lineweight=LIGHT,
                           uid=uid, tag=tag))


def _emit_member_profile(b, profile, crop, uid, tag, member_profile, pattern,
                         material) -> None:
    """One cut face of one member: its outline, its hatch and its flange datums."""
    band = profile_band(profile)
    # ``max(top_left, top_right)`` squares a raked top off into a rectangle. That is harmless
    # for a member cut square to its run (the two tops are equal) and destroys the drawing of
    # one cut ALONG its rake — a drainage wedge sliced lengthwise came out as a 1" bar of
    # constant depth instead of the taper it is. So the rectangle path is for genuinely flat
    # tops only; anything raked draws as the polygon its cut face actually is.
    if band is not None and abs(band[3] - band[4]) <= 1e-9:
        u0, u1, z0, top_left, top_right = band
        rect = clip_rect(u0, u1, z0, max(top_left, top_right), crop)
        if rect is None:
            return
        b.extend(rect_nodes(*rect, "S-FRAM", pattern, uid, tag, material=material))
        b.extend(_member_flange_nodes(*rect, member_profile, uid, tag))
        return
    clipped = clip_polygon(profile.outline, crop)
    if len(clipped) < 3:
        return
    points = tuple((u / M_PER_IN, z / M_PER_IN) for (u, z) in clipped)
    b.add(Polyline(points=points, layer="S-FRAM", closed=True, lineweight=PROFILE,
                   uid=uid, tag=tag))
    b.add(Hatch(boundary=points, pattern=pattern, layer="A-WALL-PATT",
                uid=uid, material=material or "spf"))
    _emit_raked_flanges(b, profile, crop, uid, tag, member_profile)


def _emit_raked_flanges(b, profile, crop, uid, tag, member_profile) -> None:
    """Flange datums along a raked member's own top and bottom edges.

    An I-joist rafter is otherwise a plain outline; the two lines offset inward by the real
    flange thickness are what tell it apart from a solid sawn rafter at detail scale. The
    edges are read off the cut face itself — the highest and lowest point at each end — which
    keeps working now that a notched rafter's profile has six points rather than four.
    """
    from typehaus.resolve.framing.profiles import cross_section

    if not member_profile or len(profile.outline) < 4:
        return
    section = cross_section(member_profile)
    if (section.shape not in ("i_joist", "floor_truss", "roof_truss")
            or section.flange_thickness_m is None):
        return
    us = sorted({round(u, 9) for (u, _z) in profile.outline})
    if len(us) < 2:
        return
    u0, u1 = us[0], us[-1]
    left = [z for (u, z) in profile.outline if round(u, 9) == u0]
    right = [z for (u, z) in profile.outline if round(u, 9) == u1]
    if len(left) < 2 or len(right) < 2:
        return
    thickness = section.flange_thickness_m
    bottom, top = (min(left), min(right)), (max(left), max(right))
    if min(top[0] - bottom[0], top[1] - bottom[1]) <= 2.2 * thickness:
        return
    for (left_z, right_z) in ((bottom[0] + thickness, bottom[1] + thickness),
                              (top[0] - thickness, top[1] - thickness)):
        segment = clip_segment((u0, left_z), (u1, right_z), crop)
        if segment is None:
            continue
        (su0, sz0), (su1, sz1) = segment
        b.add(Polyline(points=((su0 / M_PER_IN, sz0 / M_PER_IN),
                               (su1 / M_PER_IN, sz1 / M_PER_IN)),
                       layer="S-FRAM", lineweight=FAINT, uid=uid, tag=f"{tag}/flange"))


def _emit_member_cuts(b, model, plane, crop, walls_and_floors=True,
                      sheet_cuts: list | None = None, stand_in_beyond: bool = False) -> None:
    """Draw the framing members crossing the cut (top plates, rafters, joists).

    ``walls_and_floors`` is the detail-mode gate. Roof members are outside it: the roof's
    assembly bands stop at the structure (``roof_parts`` builds only the layers above it), so
    the rafters *are* the roof's structure in every mode, not an extra.
    """
    if walls_and_floors:
        emit_framing_cuts(b, model, model.walls, plane, crop)
        # Braces and wedges host themselves; their sticks are real members and are cut like
        # any other. A drainage wedge used to be *synthesised* by the breezeway detail
        # vocabulary because nothing modelled it — now it is modelled, so it is cut.
        emit_framing_cuts(b, model, model.braces, plane, crop)
    emit_wall_skin_cuts(b, model, plane, crop)
    emit_framing_cuts(b, model, model.roofs, plane, crop, representative_roles=("rafter",),
                      sheet_cuts=sheet_cuts, stand_in_beyond=stand_in_beyond,
                      nearest_truss=walls_and_floors)


def _member_flange_nodes(u0, u1, z0, z1, profile, uid, tag) -> list:
    """Two thin flange-delineation lines so an I-joist reads as an I, not a solid bar.

    A cut I-joist member is otherwise a plain rectangle; the flange lines (offset from the
    top and bottom edges by the real flange thickness) are what tell it apart from sawn
    lumber at detail scale. Coordinates in metres, converted to inches like ``rect_nodes``.
    """
    from typehaus.resolve.framing.profiles import cross_section

    # A deck SHEET has no lumber profile at all — it is a thickness, not a section — so this
    # is reached with None the moment a non-member body comes through the same path.
    if not profile:
        return []
    section = cross_section(profile)
    if (section.shape not in ("i_joist", "floor_truss", "roof_truss")
            or section.flange_thickness_m is None):
        return []
    ft = section.flange_thickness_m
    if (z1 - z0) <= 2.2 * ft:
        return []
    nodes: list = []
    for z in (z0 + ft, z1 - ft):
        nodes.append(Polyline(points=((u0 / M_PER_IN, z / M_PER_IN), (u1 / M_PER_IN, z / M_PER_IN)),
                              layer="S-FRAM", lineweight=FAINT, uid=uid,
                              tag=f"{tag}/flange"))
    return nodes
