"""Fit catalog bodies to the member faces already located by the joint resolvers."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import cast

from shapely.geometry import Point, Polygon

from typehaus.hardware.catalog import ROLE_RIDGE_PLATE_STRAP, ROLE_RIDGE_TIE_STRAP, house_hanger
from typehaus.hardware.connector_dimensions import HEAVY_ANGLES, STEEL_GAUGE_THICKNESS_IN
from typehaus.joints.model import Joint
from typehaus.model import Beam, Connector, Element, KneeBrace
from typehaus.model.enums import ConnectorKind
from typehaus.planmath import centerline_endpoints
from typehaus.quantities import M_PER_IN
from typehaus.resolve.connector_geometry.catalog import connector_mesh
from typehaus.resolve.connector_geometry.embedded_straps import on_sill_face, strap_frame
from typehaus.resolve.connector_geometry.mesh import box_mesh, transform_mesh
from typehaus.resolve.connector_geometry.plate_angle import is_plate_angle, plate_angle_body
from typehaus.resolve.connector_geometry.roof_straps import roof_strap_mesh
from typehaus.resolve.connector_geometry.tie_frames import framing_face, tie_frame
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.geometry_ir import GMesh, Vec2, Vec3
from typehaus.resolve.kbs_geometry import kbs_mesh
from typehaus.resolve.model import (
    FramedMember,
    ResolvedBrace,
    ResolvedConstructionReturn,
    ResolvedFloor,
    ResolvedModel,
    ResolvedRoof,
    ResolvedSolid,
    ResolvedWall,
)

HANGER_PREFIXES = ("LUS", "LUC", "LSSR", "LRU", "LSC", "IUS", "HHUS", "THA", "HUC", "HU")
BASE_PREFIXES = ("ABU", "CBSTQ")
CAP_PREFIXES = ("PC", "CCQ", "AC", "ACE")
BEAM_CATEGORIES = frozenset({"beam", "ridge_beam", "header", "trimmer", "rim", "joist"})
FACE_PLATE_PARTS = frozenset({"LTP4", "LTP4Z"})


def _direction(start: Vec2, end: Vec2) -> Vec2:
    dx, dy = end[0] - start[0], end[1] - start[1]
    run = math.hypot(dx, dy)
    if run <= 0.0:
        raise ValueError("a connector support needs a nonzero member axis")
    direction = (dx / run, dy / run)
    # A support has an unoriented axis. Pick a stable half-plane for symmetric bodies.
    return direction if direction[0] > 0 or (direction[0] == 0 and direction[1] > 0) \
        else (-direction[0], -direction[1])


def _centroid(outline: Sequence[Vec2]) -> Vec2:
    return cast(Vec2, tuple(sum(point[i] for point in outline) / len(outline) for i in range(2)))


def _width(outline: Sequence[Vec2], across: Vec2) -> float:
    offsets = [point[0] * across[0] + point[1] * across[1] for point in outline]
    return max(offsets) - min(offsets)


@dataclass
class ConnectorPlacementIndex:
    """One index per resolve; hundreds of ties must not rescan all framing each time."""

    model: ResolvedModel

    def __post_init__(self) -> None:
        self.solids: dict[str, ResolvedSolid] = {
            solid.tag: solid for solid in self.model.solids
            if not solid.category.startswith("connector")}
        self.members: dict[str, FramedMember] = {
            f"{member.parent_uid}:{member.child_key}": member
            for member in self.model.all_members()}
        self.returns_by_tag: dict[str, list[tuple[ResolvedConstructionReturn, Polygon]]] = {}
        for ret in self.model.construction_returns:
            self.returns_by_tag.setdefault(ret.tag, []).append((ret, Polygon(ret.outline)))
        self.elements: dict[str, Element] = {
            element.tag: element for element in self.model.plan.all_elements()}
        self.hosts: dict[str, ResolvedRoof | ResolvedFloor | ResolvedWall | ResolvedBrace] = {
            host.tag: host for collection in (self.model.roofs, self.model.floors,
                                              self.model.walls, self.model.braces)
            for host in collection}
        self.knee_bands: dict[str, tuple[FramedMember, bool]] = {}
        for brace in self.model.braces:
            element = self.elements.get(brace.tag)
            if isinstance(element, KneeBrace):
                for end in ("top", "bot"):
                    self.knee_bands[f"{element.uid or element.tag}-band-{end}"] = (
                        brace.members[0], end == "top")

    def direction(self, tag: str) -> Vec2 | None:
        member = self.members.get(tag)
        if member is not None:
            return _direction(member.p0, member.p1)
        wall = self.model.wall(tag)
        if wall is not None:
            return _direction(*wall.axis)
        solid = self.solids.get(tag)
        if solid is not None and len(solid.outline) >= 3:
            return _direction(*centerline_endpoints(list(solid.outline)))
        return None

    def return_at(self, tag: str, point: Vec2, z_m: float,
                  tangent: Vec2 | None = None) -> ResolvedConstructionReturn | None:
        """Return tags name a construction detail, so location disambiguates its runs.

        Near a corner a point lies inside both crossing plates; ``tangent`` then prefers
        the run that runs along it.
        """
        candidates = self.returns_by_tag.get(tag, ())
        if not candidates:
            return None
        location = Point(point)

        def crossing(ret: ResolvedConstructionReturn) -> float:
            if tangent is None:
                return 0.0
            run = _direction(*centerline_endpoints(list(ret.outline)))
            return 0.0 if abs(run[0] * tangent[0] + run[1] * tangent[1]) > 0.5 else 1e-3

        return min(candidates, key=lambda pair: pair[1].distance(location)
                   + abs(pair[0].z0_m - z_m) + crossing(pair[0]))[0]

    def support_width(self, tag: str | None, tangent: Vec2, *, point: Vec2 | None = None,
                      z_m: float | None = None) -> float | None:
        tag = cast(str, tag)
        member = self.members.get(tag)
        if member is not None:
            return member.plan_width_m or cross_section(member.profile).width_m
        solid: ResolvedSolid | ResolvedConstructionReturn | None = self.solids.get(tag)
        if solid is None and point is not None and z_m is not None:
            solid = self.return_at(tag, point, z_m)
        if solid is not None:
            return _width(solid.outline, (-tangent[1], tangent[0]))
        wall = self.model.wall(tag)
        if wall is not None:
            plates = [member for member in wall.members
                      if member.category in ("plate", "top_plate", "bottom_plate")]
            if plates:
                return cross_section(plates[0].profile).depth_m
            return wall.thickness_m
        return None


def _onto_face(index: ConnectorPlacementIndex, carrier: str, point: Vec2, outward: Vec2,
               width_m: float) -> Vec2:
    """``point`` moved along ``outward`` onto the carrier's face on the carried side."""
    member = index.members.get(carrier)
    solid = index.solids.get(carrier)
    ends = ((member.p0, member.p1) if member is not None else
            centerline_endpoints(list(solid.outline)) if solid is not None
            and len(solid.outline) >= 3 else None)
    if ends is None:
        return (point[0] + outward[0] * width_m / 2, point[1] + outward[1] * width_m / 2)
    run = _direction(ends[0][:2], ends[1][:2])
    normal = (-run[1], run[0])
    cos = normal[0] * outward[0] + normal[1] * outward[1]
    if cos < 0:
        normal, cos = (-normal[0], -normal[1]), -cos
    if cos < 0.3:
        return (point[0] + outward[0] * width_m / 2, point[1] + outward[1] * width_m / 2)
    inset = (point[0] - ends[0][0]) * normal[0] + (point[1] - ends[0][1]) * normal[1]
    step = (width_m / 2 - inset) / cos
    return (point[0] + outward[0] * step, point[1] + outward[1] * step)


def solid_with_body(solid: ResolvedSolid, mesh: GMesh) -> ResolvedSolid:
    """Keep the picking envelope synchronized with the body every renderer exports."""
    xs, ys, zs = zip(*mesh.positions, strict=True)
    return replace(solid, body_mesh=mesh,
                   outline=[(min(xs), min(ys)), (max(xs), min(ys)),
                            (max(xs), max(ys)), (min(xs), max(ys))],
                   z0_m=min(zs), z1_m=max(zs))


def _connected_beam(index: ConnectorPlacementIndex,
                    references: Sequence[str]) -> ResolvedSolid | None:
    return next((index.solids[tag] for tag in references
                 if tag in index.solids and index.solids[tag].category in BEAM_CATEGORIES), None)


def _authored_hanger_frame(index: ConnectorPlacementIndex, element: Element | None,
                          point: Vec2, z_m: float
                          ) -> tuple[Vec2, float, Vec2 | None, float | None, float | None]:
    """An authored hanger names a carried beam; its real end and soffit define the seat."""
    beam = _connected_beam(index, cast(Connector, element).connects)
    if beam is None:
        return point, z_m, None, None, None
    ends = centerline_endpoints(list(beam.outline))
    near_index = min(range(2), key=lambda i: math.dist(point, ends[i]))
    near, far = ends[near_index], ends[1 - near_index]
    run = math.dist(near, far)
    outward = ((far[0] - near[0]) / run, (far[1] - near[1]) / run)
    across = (outward[1], -outward[0])
    # A beam stopped short of its carrier (off a base strap's heads) still hangs from the face.
    carrier = next((index.solids[tag] for tag in cast(Connector, element).connects
                    if tag in index.solids and index.solids[tag] is not beam), None)
    if carrier is not None and len(carrier.outline) >= 3:
        gap = Point(near).distance(Polygon(carrier.outline))
        if 0.0 < gap <= 0.5 * M_PER_IN:
            near = (near[0] - outward[0] * gap, near[1] - outward[1] * gap)
    return near, beam.z0_m, outward, _width(beam.outline, across), beam.z1_m - beam.z0_m


def authored_hanger_section(index: ConnectorPlacementIndex,
                            element: Connector) -> tuple[float, float] | None:
    """``(width_m, depth_m)`` of the beam an authored hanger carries, off its resolved solid."""
    _, _, outward, width, depth = _authored_hanger_frame(index, element,
                                                         element.position.xy_m, 0.0)
    return (width, depth) if outward is not None and width is not None and depth else None


def _roof_slope(index: ConnectorPlacementIndex, references: Sequence[str]) -> float:
    for tag in references:
        roof = index.hosts.get(tag)
        if roof is None:
            roof = next((host for host in index.model.roofs
                         if any(f"{member.parent_uid}:{member.child_key}" == tag
                                for member in host.members)), None)
        if roof is not None:
            slopes = []
            for member in roof.members:
                run = math.dist(member.p0, member.p1)
                if run > 0.0 and member.z1_end_m is not None:
                    slopes.append(abs(math.atan2(member.z1_end_m - member.z1_m, run)))
            if slopes:
                return max(slopes)
    return 0.0


def _member_at_joint(index: ConnectorPlacementIndex, references: Sequence[str],
                     point: Vec2) -> FramedMember | None:
    members = [member for tag in references if tag in index.hosts
               for member in index.hosts[tag].members
               if member.category in ("rafter", "joist", "truss", "roof_truss", "ridge_beam")]
    members.extend(index.members[tag] for tag in references if tag in index.members)
    if not members:
        return None
    # Endpoint distance also works for bearing intersections: use the segment projection.
    from typehaus.planmath import distance_point_to_segment

    return min(members, key=lambda member: distance_point_to_segment(point, member.p0, member.p1))


def _standoff_pack_body(index: ConnectorPlacementIndex, solid: ResolvedSolid,
                        element: Connector) -> GMesh | None:
    """A shim pack is a solid standing on what it names below, up through its authored
    centre: twice the centre's height over that top. No support under it keeps the marker."""
    centre = (solid.z0_m + solid.z1_m) / 2
    tops = [index.solids[tag].z1_m for tag in element.connects
            if tag in index.solids and index.solids[tag].category not in BEAM_CATEGORIES
            and index.solids[tag].z1_m < centre]
    if not tops:
        return None
    bottom = max(tops)
    height_in = 2 * (centre - bottom) / M_PER_IN
    xs, ys = zip(*solid.outline, strict=True)
    half_x, half_y = (max(xs) - min(xs)) / 2 / M_PER_IN, (max(ys) - min(ys)) / 2 / M_PER_IN
    return transform_mesh(box_mesh((-half_x, -half_y, 0.0), (half_x, half_y, height_in)),
                          origin_m=(*_centroid(solid.outline), bottom))


def _trimmed_strap_in(index: ConnectorPlacementIndex, references: Sequence[str],
                      z_m: float) -> float | None:
    """An embedded strap's exposed height trimmed at its beam's top (the low end's, on a
    tilted beam): above it the deck framing sits, so the crew cuts it there."""
    beam = _connected_beam(index, references)
    element = index.elements.get(beam.tag) if beam is not None else None
    if not isinstance(element, Beam):
        return None
    top = cast(ResolvedSolid, beam).z0_m + cross_section(element.size).depth_m
    return (top - z_m) / M_PER_IN if top > z_m else None


def _knee_body(member: FramedMember, top: bool) -> GMesh:
    """Fold the existing KBS stamping around the actual post/soffit and brace faces."""
    run = math.dist(member.p0, member.p1)
    ux, uy = (member.p1[0] - member.p0[0]) / run, (member.p1[1] - member.p0[1]) / run
    inward = (-uy, ux, 0.0)
    width = cross_section(member.profile).width_m
    point = member.p1 if top else member.p0
    z_m = cast(float, member.z1_end_m) if top else member.z1_m
    heel = (point[0] - inward[0] * width / 2, point[1] - inward[1] * width / 2, z_m)
    root = math.sqrt(2.0)
    sign = -1.0 if top else 1.0
    support_axis = (-ux, -uy, 0.0) if top else (0.0, 0.0, -1.0)
    support_face = (0.0, 0.0, 1.0) if top else (-ux, -uy, 0.0)
    return kbs_mesh(heel, support_axis, support_face,
                    (sign * ux / root, sign * uy / root, sign / root),
                    (ux / root, uy / root, -1.0 / root), inward)


def _body_at_joint(index: ConnectorPlacementIndex, solid: ResolvedSolid,
                   joint: Joint | None) -> GMesh | None:
    part = (solid.product or "").upper().strip()
    if part == "KBS1Z" and solid.uid in index.knee_bands:
        return _knee_body(*index.knee_bands[solid.uid])
    if joint is not None and is_plate_angle(joint, part):
        return plate_angle_body(index, joint)
    element = index.elements.get(solid.tag)
    if isinstance(element, Connector) and element.kind is ConnectorKind.BEARING_STANDOFF:
        return _standoff_pack_body(index, solid, element)
    if isinstance(element, Connector) and element.roof_mount is not None:
        roof = cast(ResolvedRoof, index.hosts[element.roof_mount])
        return roof_strap_mesh(roof, element.position.xy_m, part)
    references = joint.members if joint is not None else getattr(element, "connects", ())
    point = joint.point if joint is not None else _centroid(solid.outline)
    z_m = joint.z_m if joint is not None else (solid.z0_m + solid.z1_m) / 2
    axis = joint.axis if joint is not None else getattr(element, "axis", None)
    # A leading "-" turns the part to the opposite face ("-y": the beam's west face).
    tangent = {"y": (0.0, 1.0), "-y": (0.0, -1.0), "-x": (-1.0, 0.0)}.get(axis, (1.0, 0.0))
    if axis is None:
        beam = _connected_beam(index, references)
        tangent = cast(Vec2, index.direction(beam.tag) if beam is not None \
            else next((index.direction(tag) for tag in references
                       if index.direction(tag) is not None), tangent))
    x_axis: Vec3 = (*tangent, 0.0)
    y_axis: Vec3 = (-tangent[1], tangent[0], 0.0)
    z_axis: Vec3 = (0.0, 0.0, 1.0)
    member_width_m = joint.member_width_m if joint else None
    member_depth_m = joint.height_m if joint else None
    slope = joint.slope_radians if joint else 0.0
    support_width_m = None
    strap_length_in, spoon_in, jog_in = None, None, 0.0

    own = house_hanger(part, index.model.plan)
    if own is not None or part.startswith(HANGER_PREFIXES):
        if joint is not None:
            outward = joint.outward_xy
            z_m = joint.seat_z_m if joint.seat_z_m is not None else z_m
        else:
            point, z_m, outward, member_width_m, member_depth_m = _authored_hanger_frame(
                index, element, point, z_m)
        if outward is not None:
            tangent = (outward[1], -outward[0])
            x_axis, y_axis = (*tangent, 0.0), (*outward, 0.0)
        if references:
            # Authored refs name the carried beam first; a derived joint names its carrier.
            support_ref = references[0] if joint else next(
                (tag for tag in references if index.solids.get(tag) is not
                 _connected_beam(index, references)), references[0])
            support_width_m = index.support_width(support_ref, tangent)
            if joint is not None and outward is not None and support_width_m is not None:
                # y=0 is the carrier face; move the datum by what is left to it.
                point = _onto_face(index, support_ref, point, outward, support_width_m)
    elif part.startswith(BASE_PREFIXES):
        if joint is not None and len(references) > 1:
            support = index.solids.get(references[1])
            wall = index.model.wall(references[1])
            if support is not None:
                z_m = support.z1_m
            elif wall is not None:
                z_m = wall.z1_m
    elif part.startswith(CAP_PREFIXES):
        beam = _connected_beam(index, references)
        if beam is not None:
            member_width_m = _width(beam.outline, (-tangent[1], tangent[0]))
            member_depth_m = beam.z1_m - beam.z0_m
            # An end cap is one-sided: its leaves run from the beam's end into its span.
            centre = _centroid(beam.outline)
            if part.startswith("ACE") and sum(
                    (centre[i] - point[i]) * x_axis[i] for i in range(2)) < 0:
                x_axis = (-x_axis[0], -x_axis[1], 0.0)
                y_axis = (-y_axis[0], -y_axis[1], 0.0)
    elif part.startswith("LSTA") and joint is not None and joint.role == ROLE_RIDGE_TIE_STRAP:
        slope = _roof_slope(index, references)
        # Level across the beam top, which is flush with the rafter tops at its faces.
        member_width_m = index.support_width(references[0], tangent) if references else None
    elif part.startswith("LSTA") and joint is not None and joint.role == ROLE_RIDGE_PLATE_STRAP:
        slope = _roof_slope(index, references)  # folded over the peak: no flat across a beam
    elif part.startswith("THD"):
        beam = _connected_beam(index, references)
        wall = next((index.model.wall(tag) for tag in references
                     if index.model.wall(tag) is not None), None)
        if beam is not None and wall is not None:
            wall_centre = _centroid(wall.axis)
            outward = (-tangent[1], tangent[0])
            if ((point[0] - wall_centre[0]) * outward[0]
                    + (point[1] - wall_centre[1]) * outward[1]) < 0:
                outward = (-outward[0], -outward[1])
            projection = max(x * outward[0] + y * outward[1] for x, y in beam.outline)
            offset = projection - point[0] * outward[0] - point[1] * outward[1]
            point = (point[0] + outward[0] * offset, point[1] + outward[1] * offset)
            x_axis, y_axis = (outward[1], -outward[0], 0.0), (*outward, 0.0)
    elif part.startswith(("H2.5", "H10")):
        member = _member_at_joint(index, references, point)
        if member is not None:
            centre = ((member.p0[0] + member.p1[0]) / 2,
                      (member.p0[1] + member.p1[1]) / 2)
            normal = (-tangent[1], tangent[0])
            if ((centre[0] - point[0]) * normal[0]
                    + (centre[1] - point[1]) * normal[1]) < 0:
                x_axis = (-tangent[0], -tangent[1], 0.0)
                y_axis = (tangent[1], -tangent[0], 0.0)
            member_width_m = member.plan_width_m or cross_section(member.profile).width_m
        support = _connected_beam(index, references)
        support_reference = support.tag if support is not None else (
            references[0] if references else None)
        support_width_m = index.support_width(support_reference, tangent)
        if support_width_m:
            wall = index.model.wall(cast(str, support_reference))
            face = framing_face(wall, y_axis) if wall is not None else None
            shift = (face - point[0] * y_axis[0] - point[1] * y_axis[1] if face is not None
                     else -support_width_m / 2)
            point = (point[0] + y_axis[0] * shift, point[1] + y_axis[1] * shift)
        if part.startswith("H2.5") and member_width_m:
            point = (point[0] + x_axis[0] * member_width_m / 2,
                     point[1] + x_axis[1] * member_width_m / 2)
    elif part == "LS30" and joint is not None:
        # The gable tie reaches the bottom flange, and its long heel runs with the rafter.
        member = _member_at_joint(index, references, point)
        if member is None:
            return None
        z_m -= cross_section(member.profile).depth_m
        x_axis, z_axis = z_axis, x_axis
    elif part.startswith("MASA") and joint is not None and references:
        run = index.return_at(references[0], point, z_m, tangent)
        if run is not None:
            member_width_m = _width(run.outline, y_axis[:2])
            member_depth_m = run.z1_m - run.z0_m
            point = on_sill_face(run.outline, point, y_axis)
    elif part.startswith("STHD") and references:
        x_axis, y_axis, spoon_in, jog_in = strap_frame(index, solid, part, references, point,
                                                       z_m, x_axis, y_axis, joint is not None)
    elif part.startswith("HETA") and joint is None:
        strap_length_in = _trimmed_strap_in(index, references, z_m)
    elif part.startswith("MSTC"):
        # A floor-to-floor strap stands plumb across the band: its length runs up.
        y_axis, z_axis = (0.0, 0.0, 1.0), (-y_axis[0], -y_axis[1], 0.0)
    elif part in FACE_PLATE_PARTS and references:
        widths = [index.support_width(tag, tangent, point=point, z_m=z_m) for tag in references]
        width = next((w for w in widths if w is not None), None)
        if width is not None:
            wall = index.model.wall(references[widths.index(width)])
            face = framing_face(wall, y_axis) if wall is not None else None
            if face is not None:  # on the framing face, under the foam and sheathing
                shift = face - point[0] * y_axis[0] - point[1] * y_axis[1]
            else:
                centre = _centroid(wall.axis) if wall is not None else point
                shift = sum((centre[i] - point[i]) * y_axis[i] for i in range(2)) - width / 2
            point = (point[0] + y_axis[0] * shift, point[1] + y_axis[1] * shift)
    elif part.startswith("HL"):
        beam = _connected_beam(index, references)
        if beam is not None and axis is not None:
            centre = _centroid(beam.outline)
            # Paired angles on opposite block faces have their concrete legs outside.
            if sum((point[i] - centre[i]) * y_axis[i] for i in range(2)) < 0:
                y_axis = cast(Vec3, tuple(-value for value in y_axis))
            dimensions = HEAVY_ANGLES.get(part.removesuffix("HDG"))
            if dimensions is not None:
                thickness_m = STEEL_GAUGE_THICKNESS_IN[dimensions.gauge] * M_PER_IN
                point = (point[0] + y_axis[0] * thickness_m,
                         point[1] + y_axis[1] * thickness_m)
                # These authored angle elevations name the centre of the upright leg.
                z_m += thickness_m - dimensions.vertical_leg_in * M_PER_IN / 2
        elif axis is None and len(references) == 2 and index.model.wall(references[1]) \
                is not None and (index.model.wall(references[0]) is not None
                                 or beam is not None):
            # A wall end or a beam meeting a wall face: a vertical heel (BM-BW-FE/W-G-S).
            wall_axis = cast(Vec2, index.direction(references[0]))
            x_axis = z_axis
            centre = _centroid(cast(ResolvedWall, index.model.wall(references[0])).axis
                               if beam is None else beam.outline)
            sign = 1.0 if sum((centre[i] - point[i]) * wall_axis[i] for i in range(2)) > 0 else -1.0
            y_axis = (sign * wall_axis[0], sign * wall_axis[1], 0.0)
            z_axis = (wall_axis[1], -wall_axis[0], 0.0)
            if beam is not None and sum((point[i] - centre[i]) * z_axis[i]
                                        for i in range(2)) < 0:  # the beam's other face
                z_axis = (-z_axis[0], -z_axis[1], 0.0)
    elif joint is None and (frame := tie_frame(index, part, references, point, axis, tangent)):
        x_axis, y_axis, z_axis = frame

    body = connector_mesh(part, member_width_in=member_width_m / M_PER_IN
                          if member_width_m is not None else None,
                          member_depth_in=member_depth_m / M_PER_IN
                          if member_depth_m is not None else None,
                          support_width_in=support_width_m / M_PER_IN
                          if support_width_m is not None else None, slope_radians=slope,
                          strap_length_in=strap_length_in, spoon_projection_in=spoon_in,
                          strap_jog_in=jog_in, own_hanger=own.hanger if own else None)
    return transform_mesh(body, origin_m=(*point, z_m), x_axis=x_axis, y_axis=y_axis,
                          z_axis=z_axis) if body is not None else None


def resolve_connector_bodies(model: ResolvedModel, joints_by_uid: dict[str, Joint]) -> None:
    """Replace known marker envelopes once, after authored and derived joints both exist."""
    model.embedded_straps = []  # strap_frame appends each STHD as it places it
    index = ConnectorPlacementIndex(model)
    for i, solid in enumerate(model.solids):
        if solid.body_mesh is not None or not solid.category.startswith("connector"):
            continue
        mesh = _body_at_joint(index, solid, joints_by_uid.get(solid.uid))
        if mesh is not None:
            model.solids[i] = solid_with_body(solid, mesh)
