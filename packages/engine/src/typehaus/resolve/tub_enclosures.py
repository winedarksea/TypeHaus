"""Fit tub batts and lower returns once, for the viewer and both exchange formats.

Wall batts are display geometry of already billed cavity fill. Lower returns are new
construction and bill by their net horizontal area. No insulation carries the bath.
"""

from shapely.geometry import Point, Polygon, box

from typehaus.findings import Finding, Result, Severity
from typehaus.model.placeable_symbols import place_local
from typehaus.model.placeable_symbols.registry import BathShell, symbol_row
from typehaus.model.symbol_lookup import model_symbol_for
from typehaus.quantities import inch
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.geometry_members import member_box
from typehaus.resolve.model import ResolvedSolid
from typehaus.resolve.overlay import polygons, union_all

GEOMETRY_TOLERANCE_M = 1e-7
#: How far off a room wall a deck may stop and still be served through it.
DECK_WALL_GAP_M = inch(0.5).meters
#: How far such a panel's end may stand past the deck's: behind the side wall's board in the
#: corner, plus a flush panel's 1/2 in. lap on the framing round its hole.
PANEL_END_LAP_M = inch(1.5).meters
ENCLOSURE_CATEGORIES = frozenset({"tub_batt", "tub_insulation_return", "tub_mortar_bed"})


def _bath_shell(product_type) -> BathShell:
    """The drawn shell, or the whole footprint where the drawing states none."""
    row = symbol_row(model_symbol_for(product_type))
    if row is not None and row.bath_shell is not None:
        return row.bath_shell
    return BathShell(support=lambda support_width, support_depth, _width: _rectangle(
                         support_width, support_depth),
                     section=lambda _fraction, width, depth: _rectangle(width, depth),
                     bottom=lambda width, depth: (width, depth))


def _rectangle(width, depth):
    x, y = width/2, depth/2
    return (-x, -y), (x, -y), (x, y), (-x, y)


def _placed(ring, tub):
    return Polygon(place_local(ring, tub.position, tub.rotation_degrees))


def _emit(model, fixture, category, key, polygon, z0, z1, material, derived):
    for index, piece in enumerate(sorted(polygons(polygon), key=lambda p: p.bounds)):
        if piece.area <= GEOMETRY_TOLERANCE_M**2 or z1-z0 <= GEOMETRY_TOLERANCE_M:
            continue
        model.solids.append(ResolvedSolid(
            uid=f"{fixture.uid}-{key}-{index}", tag=f"{fixture.tag}:{key}-{index}",
            storey=fixture.storey, category=category,
            outline=list(piece.exterior.coords)[:-1],
            voids=tuple(list(ring.coords)[:-1] for ring in piece.interiors),
            z0_m=z0, z1_m=z1, material=material, derived=derived,
            host_ref=fixture.tag))


def _frame(wall):
    origin, tangent, normal, run = wall_frame(wall)

    def local(point):
        delta = (point[0]-origin[0], point[1]-origin[1])
        return (sum(delta[i]*tangent[i] for i in range(2)),
                sum(delta[i]*normal[i] for i in range(2)))

    def world(station, offset):
        return tuple(origin[i]+station*tangent[i]+offset*normal[i] for i in range(2))

    return local, world, run


def _wall_batts(model, fixture, wall, panels, spec, enclosure_walls):
    local, world, _run = _frame(wall)
    cavity = [layer for layer in wall.layers if layer.is_cavity
              and layer.material_ref == spec.insulation_material_ref]
    if len(cavity) != 1:
        raise ValueError(f"{wall.tag} must have one {spec.insulation_material_ref} cavity")
    layer = cavity[0]
    coordinates = [local(point) for point in layer.polygon]
    s0, s1 = min(p[0] for p in coordinates), max(p[0] for p in coordinates)
    d0, d1 = min(p[1] for p in coordinates), max(p[1] for p in coordinates)
    if abs(d1-d0-spec.batt_thickness.meters) > GEOMETRY_TOLERANCE_M:
        raise ValueError(f"{wall.tag} cavity depth differs from the enclosure batt thickness")
    z0, z1 = layer.band(wall)
    cuts = []
    # A mitred cavity can enter the adjoining wall's plates at the corner. Subtract
    # both walls' physical framing, not just members owned by this wall.
    for member in (m for other in enclosure_walls for m in other.members):
        solid = member_box(member)
        if solid is None:
            raise ValueError(f"Unsupported enclosure framing member {member.child_key}")
        corners = solid.corners_bottom + solid.corners_top
        depths = [local(point)[1] for point in corners]
        if min(depths) >= d1-GEOMETRY_TOLERANCE_M or max(depths) <= d0+GEOMETRY_TOLERANCE_M:
            continue
        stations = [local(point)[0] for point in corners]
        elevations = [point[2] for point in corners]
        cuts.append((min(stations), min(elevations), max(stations), max(elevations)))
    # The access panel is a placed product rather than a RoughOpening. Its opening must
    # nevertheless remove the batts; clearing a whole wall-depth prism also preserves access.
    for panel in panels:
        if panel.attachment_wall != wall.tag:
            continue
        panel_points = [local(point) for point in panel.footprint]
        cuts.append((min(p[0] for p in panel_points), panel.body_z0_m,
                     max(p[0] for p in panel_points), panel.body_z1_m))
    available = box(s0, z0, s1, z1).difference(union_all([box(*cut) for cut in cuts]))
    stations = sorted({s0, s1, *(max(s0, min(s1, x)) for cut in cuts for x in (cut[0], cut[2]))})
    heights = sorted({z0, z1, *(max(z0, min(z1, z)) for cut in cuts for z in (cut[1], cut[3]))})
    # Sweep exact framing boundaries, merging equal spans vertically. This produces bay
    # pieces rather than triangles and leaves plates and partial-depth blocking unobscured.
    rectangles = {}
    for bottom, top in zip(heights[:-1], heights[1:], strict=True):
        spans = []
        for left, right in zip(stations[:-1], stations[1:], strict=True):
            if right-left <= GEOMETRY_TOLERANCE_M or top-bottom <= GEOMETRY_TOLERANCE_M:
                continue
            if available.covers(Point((left+right)/2, (bottom+top)/2)):
                if spans and abs(spans[-1][1]-left) < GEOMETRY_TOLERANCE_M:
                    spans[-1] = (spans[-1][0], right)
                else:
                    spans.append((left, right))
        for left, right in spans:
            key = (left, right)
            if key in rectangles and abs(rectangles[key][-1][1]-bottom) < GEOMETRY_TOLERANCE_M:
                rectangles[key][-1][1] = top
            else:
                rectangles.setdefault(key, []).append([bottom, top])
    for index, ((left, right), bands) in enumerate(sorted(rectangles.items())):
        footprint = Polygon([world(left, d0), world(right, d0), world(right, d1), world(left, d1)])
        footprint = footprint.intersection(Polygon(layer.polygon))
        for band, (bottom, top) in enumerate(bands):
            _emit(model, fixture, "tub_batt", f"{wall.tag}-batt-{index}-{band}",
                  footprint, bottom, top, spec.insulation_material_ref, True)


def _house_wall_reach(ref, wall, local, stations, deck, tub):
    """Depths a panel in a room wall must keep clear: that wall to the tub's centre.

    The deck dies into the wall, so the panel can open from the room behind it.
    """
    depths = [local(point)[1] for layer in wall.depth_layers() for point in layer.polygon]
    outline = [local(point) for point in deck.outline]
    along, across = [p[0] for p in outline], [p[1] for p in outline]
    gap = max(min(across)-max(depths), min(depths)-max(across))
    if (gap > DECK_WALL_GAP_M or min(stations) < min(along)-PANEL_END_LAP_M
            or max(stations) > max(along)+PANEL_END_LAP_M):
        raise ValueError(f"Access panel {ref} does not open into the tub enclosure")
    near = min(across) if min(across) > min(depths) else max(across)
    return near, local(tub.position)[1]


def _fit_enclosure(model, fixture, spec):
    canvas = {item.tag: item for item in model.canvas_objects}
    tub = canvas[fixture.tag]
    panels = [canvas[ref] for ref in spec.access_panel_refs]
    walls = [model.wall(ref) for ref in spec.knee_wall_refs]
    if any(wall is None for wall in walls):
        raise ValueError("Enclosure knee wall reference is unresolved")
    deck = next((solid for solid in model.solids if solid.tag == spec.deck_ref), None)
    if deck is None:
        raise ValueError("Enclosure deck reference is unresolved")
    fixture_type = next((item for item in model.plan.library.fixture_types
                         if item.tag == fixture.type_ref), None)
    if fixture_type is None:
        raise ValueError("Tub fixture type is unresolved")
    bath = _bath_shell(fixture_type)
    width, depth = (dimension.meters for dimension in fixture_type.footprint)
    height = fixture_type.height.meters
    if spec.insulation_material_ref not in {m.tag for m in model.plan.library.materials}:
        raise ValueError("Enclosure insulation material reference is unresolved")
    if (any(wall.storey != tub.storey for wall in walls)
            or any(panel.storey != tub.storey for panel in panels)
            or deck.storey != tub.storey):
        raise ValueError("Enclosure parts must share the tub's storey")
    floor_z = min(wall.z0_m for wall in walls)
    seat_z = tub.z_m
    if abs(seat_z-floor_z-spec.mortar_bed_thickness.meters) > GEOMETRY_TOLERANCE_M:
        raise ValueError("Tub support seat must meet the mortar bed on the subfloor")
    stated = (spec.support_width, spec.support_depth)
    support_width, support_depth = (
        own if size is None else size.meters
        for size, own in zip(stated, bath.bottom(width, depth), strict=True))
    support = _placed(bath.support(support_width, support_depth, width), tub)
    # This bottom-basin envelope is an explicit visualization assumption, not bearing design.
    _emit(model, tub, "tub_mortar_bed", "mortar-bed", support, floor_z,
          floor_z+spec.mortar_bed_thickness.meters,
          spec.mortar_material_ref, True)
    strips = []
    for wall in walls:
        _wall_batts(model, tub, wall, panels, spec, walls)
        local, world, _run = _frame(wall)
        points = [local(point) for layer in wall.depth_layers() for point in layer.polygon]
        side = 1 if local(tub.position)[1] > sum(p[1] for p in points)/len(points) else -1
        face = (max if side > 0 else min)(p[1] for p in points)
        lo, hi = min(p[0] for p in points), max(p[0] for p in points)
        far = face+side*spec.lower_return_projection.meters
        strips.append(Polygon([world(lo, face), world(hi, face), world(hi, far), world(lo, far)]))
    corridors = []
    margin = spec.service_side_clearance.meters
    for ref, panel in zip(spec.access_panel_refs, panels, strict=True):
        location = getattr(model.plan.by_tag(ref), "location", None)
        attachment = getattr(location, "attachment", None)
        panel_wall = model.wall(getattr(attachment, "wall_ref", None) or "")
        if panel_wall is None:
            raise ValueError(f"Access panel {ref} must be attached to a wall")
        local, world, _run = _frame(panel_wall)
        stations = [local(point)[0] for point in panel.footprint]
        offsets = [local(point)[1] for point in deck.outline]
        if panel_wall not in walls:
            offsets = _house_wall_reach(ref, panel_wall, local, stations, deck, tub)
        corridors.append(Polygon([world(s, d) for s, d in (
            (min(stations)-margin, min(offsets)), (max(stations)+margin, min(offsets)),
            (max(stations)+margin, max(offsets)), (min(stations)-margin, max(offsets)))]))
    top_z = floor_z+spec.lower_return_thickness.meters
    # Subtract the largest shell section within the entire return height. This conservative
    # trim avoids hidden shell penetration without approximating a taper as many thin slices.
    fraction = (top_z-tub.z_m)/height
    shell = _placed(bath.section(fraction, width, depth), tub)
    clearance = spec.shell_clearance.meters
    returns = union_all(strips).intersection(Polygon(deck.outline)).difference(
        union_all([support.buffer(clearance), shell.buffer(clearance)])).difference(
        union_all(corridors))
    _emit(model, tub, "tub_insulation_return", "lower-return", returns, floor_z, top_z,
          spec.insulation_material_ref, False)


def resolve_tub_enclosures(model):
    """Invalid referenced construction produces a finding and no partial enclosure."""
    findings = []
    for storey in model.plan.storeys:
        for fixture in model.plan.storey_elements(storey.tag):
            spec = getattr(fixture, "tub_enclosure", None)
            if spec is None:
                continue
            start = len(model.solids)
            try:
                _fit_enclosure(model, fixture, spec)
            except (KeyError, ValueError) as error:
                del model.solids[start:]
                findings.append(Finding(check_id="integrity.tub_enclosure", severity=Severity.ERROR,
                                        result=Result.FAIL, message=str(error),
                                        element_tags=(fixture.tag,)))
    return findings
