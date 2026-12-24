"""Resolve ``WallPaneling`` bands onto their room's bounding walls (→ model/paneling.py).

Each authored paneling becomes one :class:`ResolvedPaneling` per covered wall, its area
already net of architectural openings (an applied band stops at a cased door's casing);
apron leaves stay in the sheet order while their cutouts are removed from the fixed-face
geometry. Downstream consumers sum rather than re-intersect. Refs that resolve to nothing
are ERROR findings, never a silent zero — a typo'd room tag must not make a wainscot vanish
from the order (#32).
"""

from __future__ import annotations

from typehaus.findings import Finding, failed
from typehaus.model.plan import PlanModel
from typehaus.resolve.interior_trim_scope import cased, cased_side, casing_edges, trim_scope
from typehaus.resolve.model import ResolvedModel, ResolvedPaneling
from typehaus.resolve.paneling_access import tub_access_cutouts
from typehaus.resolve.room_walls import bounding_walls


def resolve_paneling(plan: PlanModel, model: ResolvedModel) -> list[Finding]:
    findings: list[Finding] = []
    materials = {material.tag for material in plan.library.materials}
    rooms = {room.tag: room for room in model.rooms}
    lines = {line.tag: line for line in model.layout_lines}
    deck_tops = _knee_wall_deck_tops(plan, model)
    coatings = frozenset(m.tag for m in plan.library.materials if getattr(m, "coating", False))
    access_cutouts = tub_access_cutouts(model)
    # Its findings are the trim pass's to report.
    trim, _ = trim_scope(plan, model)
    for storey in plan.storeys:
        for el in plan.storey_elements(storey.tag):
            if el.element_kind != "WallPaneling":
                continue
            line_ref = getattr(el, "layout_line", None)
            # Exactly one scope. Naming both would need a precedence rule nobody could
            # guess from the source, and naming neither is a band with no walls.
            if bool(el.room) == bool(line_ref):
                findings.append(_error(
                    el, f"paneling {el.tag} must name exactly one of room / layout_line "
                        f"(room={el.room!r}, layout_line={line_ref!r})"))
                continue
            room = rooms.get(el.room) if el.room else None
            line = lines.get(line_ref) if line_ref else None
            if el.room and room is None:
                findings.append(_error(el, f"paneling {el.tag} names no room {el.room!r}"))
                continue
            if line_ref and line is None:
                findings.append(_error(
                    el, f"paneling {el.tag} names no layout line {line_ref!r}"))
                continue
            if el.material_ref not in materials:
                findings.append(_error(
                    el, f"paneling {el.tag} names no material {el.material_ref!r}"))
                continue
            missing_substrates = [layer.material_ref for layer in el.substrates
                                  if layer.material_ref not in materials]
            if missing_substrates:
                findings.append(_error(el, f"unknown substrate materials {missing_substrates}"))
                continue
            walls = (_line_walls(model, line) if line is not None
                     else bounding_walls(model, room))
            if el.walls:
                known = {wall.tag for wall, _ in walls}
                scope = f"bound room {room.tag}" if room is not None \
                    else f"belong to layout line {line.tag}"
                for ref in el.walls:
                    if ref not in known:
                        findings.append(_error(
                            el, f"paneling {el.tag} restricts to {ref!r}, which does not "
                                f"{scope}"))
                walls = [(wall, span) for wall, span in walls if wall.tag in el.walls]
            spans_by_wall: dict[str, list] = {}
            for span in el.spans:
                spans_by_wall.setdefault(span.wall_ref, []).append(span)
            inner: set[str] = set()
            if room is not None:
                extra = _inner_walls(model, room, spans_by_wall, walls)
                inner = {wall.tag for wall, _ in extra}
                walls = walls + extra
            for ref in spans_by_wall:
                if ref not in {wall.tag for wall, _ in walls}:
                    scope = f"bound room {room.tag}" if room is not None \
                        else f"belong to layout line {line.tag}"
                    findings.append(_error(
                        el, f"paneling {el.tag} spans wall {ref!r}, which does not "
                            f"{scope} (or is excluded by walls=)"))
            offset = el.offset.meters if el.offset is not None else 0.0
            thickness_m = (el.thickness.meters if el.thickness is not None
                           else _band_thickness_m(plan, el.material_ref))
            # A band that replaces the finish replaces its paint film too.
            skip = coatings if el.replaces_wall_finish else frozenset()
            # Which side of its walls the band is on. A room-scoped band faces into its room,
            # judged per stretch beside the band (`_room_side_point`): one interior point for
            # the whole room puts an L's inner-corner wall on its far face. A line-scoped band
            # has no room to face, and which side of a facade line its band lands on is not
            # derivable from anything the model carries today — so those still resolve
            # area-only. Better no geometry than a band on the wrong face.
            for wall, (u0, u1) in walls:
                intervals = [(u0, u1)]
                if spans_by_wall:
                    if wall.tag not in spans_by_wall:
                        continue  # spans authored => only the named walls carry the band
                    # A knee wall's span may run past its axis ends: the face wraps the
                    # outside corner of the wall it meets (a waterfall's bonded corner).
                    intervals = [
                        ((span.start.meters, span.start.meters + span.length.meters)
                         if wall.tag in inner else
                         (max(u0, span.start.meters),
                          min(u1, span.start.meters + span.length.meters)))
                        for span in spans_by_wall[wall.tag]
                    ]
                # Band in wall-local z, up from the wall base (== the room floor), clamped
                # to the wall's own mean top so a 7'-6" sauna wall never bills 8' of band.
                # ``base_ref_z_m`` is what "the room floor" means once a wall is extended
                # down over the rim: the band and the opening subtraction below both live in
                # that frame, and mixing it with ``z0_m`` would offset one against the other.
                mean_top = ((wall.top_z0_m or wall.z1_m)
                            + (wall.top_z1_m or wall.z1_m)) / 2.0
                # ... and to the top PLATE where the wall was grown floor-to-floor
                # (``resolve/platform.py``). Panelling stops at the ceiling; the band above
                # the plate is the joist bay, which is exactly what the comment above
                # assumes the wall top is.
                if wall.plate_top_z_m is not None:
                    mean_top = min(mean_top, wall.plate_top_z_m)
                # A tub knee wall's face runs up the deck's edge to its finished top.
                mean_top = deck_tops.get(wall.tag, mean_top)
                wall_height = mean_top - wall.base_ref_z_m
                # A line-scoped band measures from the LINE's base, so the same authored
                # offset means the same elevation on every storey it crosses; the record
                # itself stays wall-local, which is what every consumer already reads.
                datum = 0.0 if line is None else line.base_z_m - wall.base_ref_z_m
                band_z0 = min(max(datum + offset, 0.0), wall_height)
                band_z1 = (wall_height if el.height is None
                           else min(datum + offset + el.height.meters, wall_height))
                if band_z1 - band_z0 <= 0.0:
                    continue
                openings = [o for o in model.openings if o.host_wall == wall.tag]
                for lo, hi in intervals:
                    if hi - lo <= 1e-6:
                        continue
                    face = next((span.face for span in spans_by_wall.get(wall.tag, ())
                                 if span.face), None)
                    toward = (None if room is None
                              else _face_point(wall, lo, hi, face) if face
                              else _room_side_point(room, wall, lo, hi))
                    panel_face = (None if toward is None else
                                  "left" if _room_side_sign(wall, toward) > 0 else "right")
                    # A replacing band is the face the casing nails to; only an applied one
                    # butts it.
                    holes = _holes(openings, None if el.replaces_wall_finish else trim,
                                   room, panel_face,
                                   wall.frame_base_z_m - wall.base_ref_z_m)
                    area = (hi - lo) * (band_z1 - band_z0)
                    for a, b, s0, s1 in holes:
                        du = min(hi, b) - max(lo, a)
                        dz = min(band_z1, s1) - max(band_z0, s0)
                        if du > 0.0 and dz > 0.0:
                            area -= du * dz
                    if area <= 0.0:
                        continue
                    outline = ([] if toward is None else
                               _band_outline(wall, lo, hi, toward, thickness_m,
                                             el.replaces_wall_finish, skip,
                                             el.finish_projection.meters if el.substrates
                                             else _FLUSH_REVEAL_M))
                    pieces = () if not outline else tuple(
                        (_band_outline(wall, a, b, toward, thickness_m,
                                       el.replaces_wall_finish, skip,
                                             el.finish_projection.meters if el.substrates
                                             else _FLUSH_REVEAL_M),
                         wall.base_ref_z_m + z0, wall.base_ref_z_m + z1)
                        for a, b, z0, z1 in _net_cells(
                            lo, hi, band_z0, band_z1, holes,
                            access_cutouts.get((wall.tag, panel_face), ())))
                    model.panelings.append(ResolvedPaneling(
                        uid=el.uid, tag=el.tag, storey=wall.storey,
                        room=room.tag if room is not None else None,
                        wall_tag=wall.tag, material_ref=el.material_ref,
                        area_m2=area, band_z0_m=band_z0, band_z1_m=band_z1,
                        run_m=hi - lo, replaces_wall_finish=el.replaces_wall_finish,
                        layout_line=line.tag if line is not None else None,
                        outline=outline,
                        # The record's own band is wall-local, measured up from
                        # ``base_ref_z_m``; geometry wants it absolute.
                        z0_m=None if not outline else wall.base_ref_z_m + band_z0,
                        z1_m=None if not outline else wall.base_ref_z_m + band_z1,
                        thickness_m=thickness_m,
                        pieces=pieces,
                    ))
                    if el.substrates and outline:
                        from typehaus.resolve.paneling_substrate import add_paneling_substrates

                        if not add_paneling_substrates(model, el, model.panelings[-1]):
                            findings.append(_error(
                                el, f"paneling {el.tag} has substrates, but wall {wall.tag} has "
                                    "no finish layer to replace"))
    from typehaus.resolve.paneling_trim import resolve_paneling_trim

    findings.extend(resolve_paneling_trim(plan, model))
    return findings


def _knee_wall_deck_tops(plan: PlanModel, model: ResolvedModel) -> dict[str, float]:
    """Knee wall tag -> its tub deck's finished top (absolute z), from ``TubEnclosureSpec``."""
    tops: dict[str, float] = {}
    for storey in plan.storeys:
        for fixture in plan.storey_elements(storey.tag):
            spec = getattr(fixture, "tub_enclosure", None)
            if spec is None:
                continue
            # The deck's top FINISH run is its own `slab_finish` solid (resolve/slab_layers.py).
            decks = [solid.z1_m for solid in model.solids
                     if solid.tag == spec.deck_ref or solid.tag.startswith(f"{spec.deck_ref}:")]
            if decks:
                tops.update(dict.fromkeys(spec.knee_wall_refs, max(decks)))
    return tops


def _holes(openings, trim, room, panel_face,
           seat_m: float = 0.0) -> list[tuple[float, float, float, float]]:
    """``(u0, u1, z0, z1)`` each opening takes out of a band, in wall-local frame.

    The rough opening, or with a trim scope a cased door's casing envelope on the band's
    face: the band butts the casing's outer edge rather than running under it. The casing
    is derived later (``interior_trim_casing``) from the same three helpers. A floor-level
    door (sill on the wall's plate seat, decision #110) cuts down to the datum: under it is
    subfloor, not wall.
    """
    out = []
    for o in openings:
        half, top = o.width_m / 2.0, o.height_m
        if (trim is not None and room is not None and o.is_door and panel_face
                and room.tag in trim.rooms):
            door_type = trim.door_types.get(o.type_ref or "")
            side = 1 if panel_face == "left" else -1
            if (cased(door_type) and o.tag not in trim.standard.uncased_doors
                    and cased_side(door_type, side)):
                inner, head = casing_edges(o, door_type, trim.standard)
                width = trim.standard.casing_width_for(room.tag, o.tag).meters
                half, top = inner + width, head + width
        bottom = min(o.sill_m, 0.0) if o.is_door and o.sill_m <= seat_m + 1e-6 else o.sill_m
        out.append((o.center_along_m - half, o.center_along_m + half, bottom, o.sill_m + top))
    return out


def _net_cells(lo: float, hi: float, z0: float, z1: float, holes,
               extra_cutouts=()) -> list:
    """The band's ``lo..hi`` x ``z0..z1`` rectangle minus ``holes``, as ``(u0, u1, z0, z1)``.

    Split along the wall at every hole edge; in each stretch keep the band's height less
    the holes covering it. The same holes the area subtracts, so drawing and billing
    punch the same holes.
    """
    holes = list(extra_cutouts) + [
        (a, b, s0, s1) for a, b, s0, s1 in holes
        if min(hi, b) - max(lo, a) > 1e-6 and min(z1, s1) - max(z0, s0) > 1e-6]
    cuts = sorted({lo, hi, *(u for a, b, _, _ in holes for u in (a, b) if lo < u < hi)})
    cells: list[tuple[float, float, float, float]] = []
    for u0, u1 in zip(cuts, cuts[1:], strict=False):
        mid = (u0 + u1) / 2.0
        spans = [(z0, z1)]
        for a, b, s0, s1 in holes:
            if not a < mid < b:
                continue
            spans = [part for (p0, p1) in spans
                     for part in ((p0, min(p1, s0)), (max(p0, s1), p1))
                     if part[1] - part[0] > 1e-6]
        cells.extend((u0, u1, p0, p1) for p0, p1 in spans)
    return cells



# What a band stands proud of the wall by, where its material states no stock thickness. Half
# an inch — a tile-and-thinset bed, a panel — and visual only: nothing in the takeoff reads it.
# A band's *area* is what gets ordered, and that is measured on the face, not through it.

def _inner_walls(model: ResolvedModel, room, spans_by_wall, walls) -> list:
    """Walls a span names that stand inside the room rather than bound it, whole-run.

    Only a span that says which ``face`` it is on qualifies: both faces of a knee wall are
    the room's, so no side can be derived. Anything else stays an unbounded-wall ERROR.
    """
    from shapely.geometry import LineString, Polygon

    known = {wall.tag for wall, _ in walls}
    inside = Polygon(room.clear_face).buffer(0.05)
    out = []
    for wall in model.walls:
        if (wall.tag in known or wall.storey != room.storey
                or not any(span.face for span in spans_by_wall.get(wall.tag, ()))):
            continue
        axis = LineString(wall.axis)
        if inside.covers(axis):
            out.append((wall, (0.0, axis.length)))
    return out


def _face_point(wall, lo: float, hi: float, face: str) -> tuple[float, float]:
    """A point off the middle of ``lo``..``hi`` on the named face of the wall."""
    from typehaus.resolve.geometry import add, normal, scale, sub, unit

    direction = unit(sub(wall.axis[1], wall.axis[0]))
    mid = add(wall.axis[0], scale(direction, (lo + hi) / 2.0))
    return add(mid, scale(normal(direction), 0.3 if face == "left" else -0.3))


def _room_side_point(room, wall, lo: float, hi: float) -> tuple[float, float]:
    """A point off the middle of the ``lo``..``hi`` stretch, on the room's side of the wall.

    The two probes either side of the axis are compared by distance to the room's clear
    face, so the answer is local to the band: right for every wall of an L.
    """
    from shapely.geometry import Point, Polygon

    from typehaus.resolve.geometry import add, normal, scale, sub, unit

    direction = unit(sub(wall.axis[1], wall.axis[0]))
    mid = add(wall.axis[0], scale(direction, (lo + hi) / 2.0))
    n = normal(direction)
    face = Polygon(room.clear_face)
    left, right = add(mid, scale(n, 0.3)), add(mid, scale(n, -0.3))
    return left if face.distance(Point(left)) <= face.distance(Point(right)) else right


_DEFAULT_BAND_THICKNESS_M = 0.0127
_FLUSH_REVEAL_M = 0.0015


def _band_thickness_m(plan: PlanModel, material_ref: str) -> float:
    """How thick to draw a band, from its material's nominal board stock where it has one.

    ``nominal_quarters`` names it outright; failing that, ``stock_bf_per_sqft`` (1.0 for
    4/4) stands in, which overstates a lapped profile by its face factor. Stock under 2"
    dresses 1/4" thinner (4/4 surfaces to 3/4", 5/4 to 1"), the figure a board stands proud
    by and the figure ``_SAUNA_LINER`` authors for its 5/4 liner.
    """
    material = next((m for m in plan.library.materials if m.tag == material_ref), None)
    quarters = getattr(material, "nominal_quarters", None) if material is not None else None
    nominal = (quarters / 4.0 if quarters else
               getattr(material, "stock_bf_per_sqft", None) if material is not None else None)
    if not nominal:
        return _DEFAULT_BAND_THICKNESS_M
    return max(0.003, (float(nominal) - 0.25) * 0.0254)


def _room_side_sign(wall, toward: tuple[float, float]) -> float:
    """+1 or -1: which way along the wall's plan normal the room lies.

    ``toward`` is a POINT inside the room, not a direction, so the test is against the vector
    from the wall's axis to it. Taking it as a direction (a bare dot with the point's
    coordinates) is the same arithmetic and silently right for a room north-east of the
    origin, which is why it wants saying: it flips for a wall whose room sits toward -x.
    """
    from typehaus.resolve.geometry import normal, sub, unit

    n = normal(unit(sub(wall.axis[1], wall.axis[0])))
    to_room = (toward[0] - wall.axis[0][0], toward[1] - wall.axis[0][1])
    return 1.0 if (n[0] * to_room[0] + n[1] * to_room[1]) >= 0.0 else -1.0


def _room_side_offset(wall, toward: tuple[float, float],
                      skip: frozenset[str] = frozenset()) -> float:
    """How far the wall's face stands off its axis, on the side ``toward`` points to.

    Measured from the wall's own resolved layer polygons: they are where its material is.
    Layers whose material is in ``skip`` (paint films under a replacing band) are ignored.
    """
    from typehaus.resolve.geometry import normal, sub, unit

    direction = unit(sub(wall.axis[1], wall.axis[0]))
    n = normal(direction)
    sign = _room_side_sign(wall, toward)
    x0, y0 = wall.axis[0]
    best = 0.0
    for layer in wall.layers:
        if layer.material_ref in skip:
            continue
        for (px, py) in layer.polygon:
            offset = ((px - x0) * n[0] + (py - y0) * n[1]) * sign
            best = max(best, offset)
    return best


def _band_outline(wall, lo: float, hi: float, toward: tuple[float, float],
                  thickness_m: float, replaces_finish: bool,
                  skip: frozenset[str] = frozenset(),
                  projection_m: float = _FLUSH_REVEAL_M):
    """The band's plan rectangle: the ``lo``..``hi`` stretch of the wall's room-side face.

    A band that *replaces* the wall finish occupies the depth that finish had, so it lies
    between the face and ``thickness_m`` back into the wall. A band added over the finish — a
    wainscot — stands proud of it by the same amount. Getting this backwards is visible: the
    tile splash would float off the sauna wall, and the wainscot would be buried in it.
    """
    from typehaus.resolve.geometry import add, rect_between, scale, sub, unit

    direction = unit(sub(wall.axis[1], wall.axis[0]))
    sign = _room_side_sign(wall, toward)
    face = _room_side_offset(wall, toward, skip)
    # A replacing band shifts _FLUSH_REVEAL_M proud: coplanar with the finish it meets, the
    # viewer z-fights the two faces.
    inner, outer = ((face - thickness_m + projection_m, face + projection_m)
                    if replaces_finish else (face, face + thickness_m))
    p0 = add(wall.axis[0], scale(direction, lo))
    p1 = add(wall.axis[0], scale(direction, hi))
    return [(float(x), float(y))
            for (x, y) in rect_between(p0, p1, inner * sign, outer * sign)]


def _line_walls(model: ResolvedModel, line) -> list:
    """``(wall, (u0, u1))`` for every member of ``line``, in the wall's own frame.

    The shape :func:`typehaus.resolve.room_walls.bounding_walls` returns, so the rest of
    this pass cannot tell the two scopes apart. The interval is the wall's whole run: a
    room shares only part of a wall's face and has to say which part, but a line's member
    *is* the run — that is what makes it a member.
    """
    from typehaus.resolve.geometry import length, sub

    out = []
    for member in line.members:
        wall = model.wall(member.wall_tag)
        if wall is None:
            continue
        out.append((wall, (0.0, length(sub(wall.axis[1], wall.axis[0])))))
    return out


def _error(el, message: str) -> Finding:
    return failed("integrity.paneling_ref", message, (el.tag,))
