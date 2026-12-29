"""Installed connector bodies, picking bounds and export parity on the shared house."""

import dataclasses
import math

import pytest
from _helpers import assert_wire_mesh

from typehaus.findings import Result
from typehaus.hardware.catalog import ROLE_EMBEDDED_STRAP_HOLDOWN, ROLE_GABLE_PLATE_TIE
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.joints.derive import derived_joints
from typehaus.joints.markers import MARKER_RULES
from typehaus.joints.model import marker_uid
from typehaus.quantities import M_PER_IN
from typehaus.resolve.connector_geometry.fasteners import fastener_mesh
from typehaus.resolve.connector_geometry.placement import ConnectorPlacementIndex, _onto_face
from typehaus.resolve.connector_geometry.tie_frames import framing_face
from typehaus.resolve.connector_markers import resolve_connector_markers

SIMPSON_PREFIXES = ("LUS", "IUS", "LSSR", "LSC", "THA", "HU", "HHUS", "H2.5", "H10",
                    "ABU", "CBSTQ", "CCQ", "PC", "AC", "ACE", "HL", "L50", "STHD",
                    "HETA", "MASA", "DTT", "LSTA", "MSTA", "MSTC", "LTP", "A35", "LS30", "KBS",
                    "THD")


def _simpson_solids(model):
    return [solid for solid in model.solids if solid.category.startswith("connector")
            and (solid.product or "").startswith(SIMPSON_PREFIXES)]


def test_every_displayed_simpson_connector_has_a_dimensioned_body(catlin_model_ro):
    solids = _simpson_solids(catlin_model_ro)
    # > 600 until 2026-10-09, when 40 MASA and 34 derived STHD left the brick beam, the
    # slab partitions and the run ends that were not exterior corners.
    assert len(solids) > 550
    assert all(solid.body_mesh and solid.body_mesh.triangles for solid in solids)
    assert {"LUS26-2Z", "LUS28Z", "THA422", "ABU44", "LTP4", "THD50600H6SS", "MSTC52"} <= {
        solid.product for solid in solids}


def test_a_colliding_marker_uid_is_reported_not_raised(catlin_model_ro):
    bare = dataclasses.replace(catlin_model_ro, solids=[])
    joint = next(j for j in derived_joints(bare, DEFAULT_HARDWARE_TAKEOFF_CONFIG)
                 if j.role in MARKER_RULES and MARKER_RULES[j.role].draw)
    taken = dataclasses.replace(catlin_model_ro.solids[0], uid=marker_uid(joint.key))
    model = dataclasses.replace(catlin_model_ro, solids=[taken])
    finding = next(f for f in resolve_connector_markers(model)
                   if f.check_id == "resolve.connector_markers")
    assert finding.result is Result.FAIL and taken.uid in finding.message


def test_connector_picking_bounds_follow_actual_meshes(catlin_model_ro):
    for solid in _simpson_solids(catlin_model_ro):
        xs, ys, zs = zip(*solid.body_mesh.positions, strict=True)
        assert all(math.isfinite(value) for point in solid.body_mesh.positions for value in point)
        assert solid.z0_m == pytest.approx(min(zs)), solid.tag
        assert solid.z1_m == pytest.approx(max(zs)), solid.tag
        assert min(x for x, _ in solid.outline) == pytest.approx(min(xs)), solid.tag
        assert max(y for _, y in solid.outline) == pytest.approx(max(ys)), solid.tag


def test_hanger_seats_use_carried_member_ends_and_face_into_them(catlin_model_ro):
    index = ConnectorPlacementIndex(catlin_model_ro)
    solids = {solid.uid: solid for solid in _simpson_solids(catlin_model_ro)}
    tested = []
    for joint in derived_joints(catlin_model_ro, DEFAULT_HARDWARE_TAKEOFF_CONFIG):
        # A corner STHD and a gable's plate tie carry outward_xy too, but hang no member.
        if joint.outward_xy is None \
                or joint.role in (ROLE_EMBEDDED_STRAP_HOLDOWN, ROLE_GABLE_PLATE_TIE) \
                or marker_uid(joint.key) not in solids:
            continue
        member = index.members[joint.carried_member_key]
        end = min(range(2), key=lambda i: math.dist(joint.point, (member.p0, member.p1)[i]))
        expected_seat = member.z0_m if end == 0 or member.z0_end_m is None else member.z0_end_m
        assert joint.seat_z_m == pytest.approx(expected_seat)
        solid = solids[marker_uid(joint.key)]
        outward = joint.outward_xy
        tangent = (0.0, 1.0) if joint.axis == "y" else (1.0, 0.0)
        # A hung end stops on the carrier centreline (a beam) or at its face (a header).
        face = _onto_face(index, joint.members[0], joint.point, outward,
                          index.support_width(joint.members[0], tangent))
        support_face_offset = sum((face[i] - joint.point[i]) * outward[i] for i in range(2))
        local = [(sum((p[i] - joint.point[i]) * outward[i] for i in range(2)),
                  p[2] - joint.seat_z_m) for p in solid.body_mesh.positions]
        assert max(y for y, _ in local) - support_face_offset > M_PER_IN - 1e-9, solid.tag
        # The seat starts at the support face.
        assert any(y > support_face_offset
                   and abs(z - (y - support_face_offset)
                           * math.tan(joint.slope_radians)) < 1e-8
                   for y, z in local), solid.tag
        tested.append(outward)
    assert len(tested) > 50
    assert any(a[0] * b[0] + a[1] * b[1] < -0.99 for a in tested for b in tested)


def test_opposite_ridge_ties_have_separate_markers(catlin_model_ro):
    joints = [joint for joint in derived_joints(catlin_model_ro, DEFAULT_HARDWARE_TAKEOFF_CONFIG)
              if joint.part == "H8"]
    markers = {solid.uid for solid in catlin_model_ro.solids if solid.product == "H8"}
    assert len(joints) == len({joint.key for joint in joints}) == len(markers) == 72


def test_canopy_joint_straps_follow_the_roof_and_cross_the_garage_joint(catlin_model_ro):
    from typehaus.resolve.roof_geometry import roof_height_at

    roof = next(r for r in catlin_model_ro.roofs if r.tag == "RF-BW-CANOPY")
    solids = {s.tag: s for s in catlin_model_ro.solids}
    # No JOINT-4: a flat strap cannot seat on the ridge (canopy_garage_diaphragm.md §3b).
    for station in (1, 2, 3, 5, 6, 7):
        tag = f"CN-BW-JOINT-{station}"
        element = catlin_model_ro.plan.by_tag(tag)
        solid = solids[tag]
        _, y = element.position.xy_m
        assert element.roof_mount == roof.tag
        assert element.elevation is None
        assert solid.z0_m > roof.bearing_z_m
        assert min(p[1] for p in solid.body_mesh.positions) == pytest.approx(y - 12 * M_PER_IN)
        assert max(p[1] for p in solid.body_mesh.positions) == pytest.approx(y + 12 * M_PER_IN)
        # Both ends sit on the plane: no spurious ridge bend along the strap's length.
        on_plane = [p for p in solid.body_mesh.positions
                    if abs(p[2] - roof_height_at(roof, p[:2])) < 1e-8]
        assert len(on_plane) >= 4, tag
        assert any(p[1] < y for p in on_plane) and any(p[1] > y for p in on_plane), tag


def test_canopy_joint_nailers_fill_the_resolved_truss_gap(catlin_model_ro):
    roofs = {r.tag: r for r in catlin_model_ro.roofs}
    last_canopy_y = max(m.p0[1] for m in roofs["RF-BW-CANOPY"].members
                        if m.category == "roof_truss")
    garage_gable_y = min(m.p0[1] for m in roofs["RF-GARAGE"].members
                         if m.category == "roof_truss")
    strap_y = catlin_model_ro.plan.by_tag("CN-BW-JOINT-6").position.xy_m[1]
    # Last truss y 496", garage wall line 518 5/8" (the strap). The gable frame stands behind
    # its 7/16" ZIP: centre 518.625 + 0.4375 + 0.75 = 519.8125" (canopy_garage_diaphragm.md 3b).
    assert strap_y - last_canopy_y == pytest.approx(22.625 * M_PER_IN)
    assert garage_gable_y - last_canopy_y == pytest.approx(23.8125 * M_PER_IN)
    assert strap_y - 12 * M_PER_IN > last_canopy_y
    nailers = [m for m in roofs["RF-BW-CANOPY"].members
               if m.child_key == "joint-nailer-CN-BW-JOINT-6-south"]
    assert len(nailers) == 1
    assert nailers[0].p0[1] == pytest.approx(last_canopy_y + 0.75 * M_PER_IN)
    assert nailers[0].p1[1] == pytest.approx(garage_gable_y - 0.75 * M_PER_IN)


def test_canopy_eave_plates_share_header_and_blocking_attachment_faces(catlin_model_ro):
    from shapely.geometry import Point, Polygon

    roof = next(r for r in catlin_model_ro.roofs if r.tag == "RF-BW-CANOPY")
    header = next(s for s in catlin_model_ro.solids if s.tag == "BM-BW-RW")
    from typehaus.engineering.collector_attachment import collector_attachment_missing

    clips = [catlin_model_ro.plan.by_tag(f"CN-BW-EAVE-{i}") for i in range(1, 7)]
    assert not collector_attachment_missing(catlin_model_ro, roof.tag, header.tag, clips)
    blocks = [m for m in roof.members if "collector-block-BM-BW-RW" in m.child_key]
    assert len(blocks) == 3
    assert all(m.section_ring is not None for m in blocks)
    face = Polygon(header.outline).boundary
    solids = {s.tag: s for s in catlin_model_ro.solids}
    for station in range(1, 7):
        plate = solids[f"CN-BW-EAVE-{station}"]
        facing_wood = [p for p in plate.body_mesh.positions
                       if face.distance(Point(p[:2])) < 1e-8]
        assert any(header.z0_m < p[2] < header.z1_m for p in facing_wood)
        assert any(p[2] > header.z1_m for p in facing_wood)
    # The east plate, on "-y", lands on BM-BW-RE's WEST (inboard) face, where its block is.
    east = next(s for s in catlin_model_ro.solids if s.tag == "BM-BW-RE")
    plate = catlin_model_ro.plan.by_tag("CN-BW-EAVE-E")
    assert not collector_attachment_missing(catlin_model_ro, roof.tag, east.tag, [plate])
    west_face = min(p[0] for p in east.outline)
    assert max(p[0] for p in solids["CN-BW-EAVE-E"].body_mesh.positions) == pytest.approx(
        west_face, abs=1e-6)


def test_derived_lateral_plates_are_on_the_sill_face(catlin_model_ro):
    index = ConnectorPlacementIndex(catlin_model_ro)
    solids = {solid.uid: solid for solid in _simpson_solids(catlin_model_ro)}
    tested = 0
    for joint in derived_joints(catlin_model_ro, DEFAULT_HARDWARE_TAKEOFF_CONFIG):
        if joint.role != "lateral_tie_plate":
            continue
        tangent = (0.0, 1.0) if joint.axis == "y" else (1.0, 0.0)
        outward = (-tangent[1], tangent[0])
        width = index.support_width(joint.members[0], tangent, point=joint.point, z_m=joint.z_m)
        solid = solids[marker_uid(joint.key)]
        offsets = [sum((p[i] - joint.point[i]) * outward[i] for i in range(2))
                   for p in solid.body_mesh.positions]
        wall = catlin_model_ro.wall(joint.members[0])
        face = framing_face(wall, (*outward, 0.0)) if wall is not None else None
        expected = (-width / 2 if face is None
                    else face - sum(joint.point[i] * outward[i] for i in range(2)))
        assert max(offsets) == pytest.approx(expected), solid.tag
        tested += 1
    assert tested > 100


def test_lateral_plate_bodies_clear_the_bedroom_door(catlin_model_ro):
    model = catlin_model_ro
    opening = next(opening for opening in model.openings if opening.tag == "D-M-BED2")
    wall = model.wall(opening.host_wall)
    origin, end = wall.axis
    length = math.dist(origin, end)
    tangent = tuple((end[i] - origin[i]) / length for i in range(2))
    jamb_start = opening.center_along_m - opening.width_m / 2
    jamb_end = opening.center_along_m + opening.width_m / 2
    sill = wall.base_ref_z_m + opening.sill_m
    head = sill + opening.height_m
    solids = {solid.uid: solid for solid in _simpson_solids(model)}
    plates = [joint for joint in derived_joints(model, DEFAULT_HARDWARE_TAKEOFF_CONFIG)
              if joint.role == "lateral_tie_plate" and joint.members[0] == wall.tag]
    assert plates, "the wall still needs lateral ties outside the door"
    for joint in plates:
        body = solids[marker_uid(joint.key)].body_mesh
        along = [sum((point[i] - origin[i]) * tangent[i] for i in range(2))
                 for point in body.positions]
        elevations = [point[2] for point in body.positions]
        assert (max(along) <= jamb_start or min(along) >= jamb_end
                or max(elevations) <= sill or min(elevations) >= head)


def test_wall_end_angles_have_vertical_heels(catlin_model_ro):
    solids = {solid.tag: solid for solid in catlin_model_ro.solids}
    # The FE angles (HL43HDG, L 3"), one per face (G5, 2026-11-23).
    for tag in ("CN-BW-GSTIE-LO", "CN-BW-GSTIE-HI"):
        solid = solids[tag]
        assert solid.z1_m - solid.z0_m == pytest.approx(3.0 * M_PER_IN)
        assert min(y for _, y, _ in solid.body_mesh.positions) < (
            catlin_model_ro.plan.by_tag(tag).position.xy_m[1] - 3 * M_PER_IN)


def test_sill_anchors_use_their_local_run_despite_repeated_detail_tags(catlin_model_ro):
    index = ConnectorPlacementIndex(catlin_model_ro)
    solids = {solid.uid: solid for solid in _simpson_solids(catlin_model_ro)}
    for joint in derived_joints(catlin_model_ro, DEFAULT_HARDWARE_TAKEOFF_CONFIG):
        if joint.part != "MASAZ":
            continue
        run = index.return_at(joint.members[0], joint.point, joint.z_m)
        assert run.z0_m == pytest.approx(joint.z_m)
        mesh = solids[marker_uid(joint.key)].body_mesh
        assert min(math.dist(joint.point, p[:2]) for p in mesh.positions) < 4 * M_PER_IN


def test_embedded_strap_holdowns_are_cast_inside_a_core(catlin_model_ro):
    """Below the pour top every STHD vertex is in concrete, not EPS or past a wall end."""
    from shapely.geometry import Point, Polygon

    from typehaus.hardware.connector_dimensions import EMBEDDED_STRAPS
    from typehaus.resolve.connector_geometry.ties import strap_part

    cores = [Polygon(layer.polygon).buffer(1e-6) for wall in catlin_model_ro.walls
             if wall.is_foundation for layer in wall.layers
             if layer.function == "structure" and layer.polygon]
    straps = [s for s in _simpson_solids(catlin_model_ro) if s.product.startswith("STHD")]
    assert len(straps) >= 6
    for solid in straps:
        positions = solid.body_mesh.positions
        depth_m = EMBEDDED_STRAPS[strap_part(solid.product)].embedment_depth_in * M_PER_IN
        pour_m = min(p[2] for p in positions) + depth_m
        for p in positions:
            if p[2] < pour_m - 1e-6:
                assert any(core.contains(Point(p[:2])) for core in cores), solid.tag


def test_derived_post_base_seats_clear_the_timber(catlin_model_ro):
    solids = {solid.tag: solid for solid in catlin_model_ro.solids}
    for tag in ("P-M-STRWELL-S", "P-M-STRWELL-SS"):
        post = solids[tag]
        support = solids[catlin_model_ro.plan.by_tag(tag).supported_by]
        assert post.z0_m - support.z1_m > M_PER_IN


def test_json_and_geometry_ir_share_connector_triangles(catlin_model_ro):
    from typehaus.server.model_json import model_to_dict

    payload = model_to_dict(catlin_model_ro)
    serialized = {solid["uid"]: solid for solid in payload["solids"]}
    for solid in _simpson_solids(catlin_model_ro):
        body = serialized[solid.uid]["body_mesh"]
        assert_wire_mesh(body, solid.body_mesh.positions, solid.body_mesh.triangles)
        element = catlin_model_ro.geometry.by_uid(solid.uid)
        assert any(solid.body_mesh == body for part in element.parts for body in part.solids)


def test_ifc_preserves_dimensioned_connectors_as_tessellation(catlin_model_ro, catlin_ifc_path):
    ifcopenshell = pytest.importorskip("ifcopenshell")
    exported = ifcopenshell.open(str(catlin_ifc_path))
    fasteners = {element.Name: element for element in exported.by_type("IfcElement")}
    for solid in _simpson_solids(catlin_model_ro):
        body = fasteners[solid.tag].Representation.Representations[0]
        assert body.RepresentationType == "Tessellation", solid.tag
        face_set = body.Items[0]
        assert len(face_set.CoordIndex) == len(solid.body_mesh.triangles)
        assert tuple(tuple(p) for p in face_set.Coordinates.CoordList) == solid.body_mesh.positions


def test_titen_stock_shaft_length_and_wrench_size():
    mesh = fastener_mesh("THD50600H6SS")
    assert min(y for _, y, _ in mesh.positions) == pytest.approx(-6 * M_PER_IN)
    assert max(z for _, y, z in mesh.positions if y > 0) == pytest.approx(0.375 * M_PER_IN)
    assert fastener_mesh("THD50600H4SS") == mesh
    assert fastener_mesh("THD999") is None

pytestmark = pytest.mark.slow
