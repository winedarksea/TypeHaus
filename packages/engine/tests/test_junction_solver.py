"""Plan-junction geometry is shared by drawings, 3D, framing, DXF, and IFC."""

from __future__ import annotations

import math

from shapely.geometry import Polygon
from shapely.ops import unary_union

from typehaus.model import (
    Assembly,
    CavityFill,
    FramingSpec,
    Layer,
    LayerFunction,
    Library,
    Material,
    Node,
    PlanModel,
    Storey,
    Wall,
    ft,
    inch,
    pt,
)
from typehaus.resolve import resolve
from typehaus.server.model_json import model_to_dict


def _library() -> Library:
    materials = tuple(Material(tag=tag, name=tag) for tag in (
        "gwb", "spf", "wool", "osb", "foam", "metal", "poly",
    ))
    interior = Assembly(tag="INT", layers=(
        Layer(name="gwb-a", material_ref="gwb", thickness=inch(0.625),
              function=LayerFunction.FINISH),
        Layer(name="stud", material_ref="spf", thickness=inch(3.5),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x4"),
              cavity=CavityFill(material_ref="wool")),
        Layer(name="gwb-b", material_ref="gwb", thickness=inch(0.625),
              function=LayerFunction.FINISH),
    ))
    exterior = Assembly(tag="EXT", layers=(
        Layer(name="stud", material_ref="spf", thickness=inch(5.5),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x6"),
              cavity=CavityFill(material_ref="wool")),
        Layer(name="sheathing", material_ref="osb", thickness=inch(0.5),
              function=LayerFunction.SHEATHING),
        Layer(name="foam", material_ref="foam", thickness=inch(4),
              function=LayerFunction.INSULATION),
        Layer(name="cladding", material_ref="metal", thickness=inch(0.5),
              function=LayerFunction.CLADDING),
    ))
    # A second, different interior assembly that shares the SPF bearing material — a mixed
    # junction the solver resolves by structural continuity, not by a matching layer name.
    plumbing = Assembly(tag="PLUMB", layers=(
        Layer(name="gwb-a", material_ref="gwb", thickness=inch(0.625),
              function=LayerFunction.FINISH),
        Layer(name="wet-stud", material_ref="spf", thickness=inch(5.5),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
        Layer(name="gwb-b", material_ref="gwb", thickness=inch(0.625),
              function=LayerFunction.FINISH),
    ))
    # Gypsum over a poly vapour retarder: the retarder runs on behind a tee branch.
    lined = Assembly(tag="EXTG", layers=(
        Layer(name="gwb-a", material_ref="gwb", thickness=inch(0.5),
              function=LayerFunction.FINISH),
        Layer(name="poly", material_ref="poly", thickness=inch(0.0625),
              function=LayerFunction.MEMBRANE),
        *exterior.layers,
    ))
    return Library(materials=materials, assemblies=(interior, exterior, plumbing, lined))


def _plan(project, coordinates, edges) -> PlanModel:
    storey = Storey(uid="STJUNCTION", tag="main", elevation=ft(0),
                    default_ceiling_height=ft(9))
    nodes = [
        Node(uid=f"JN{index:08d}", tag=tag, position=pt(ft(x), ft(y)),
             open_end=tag != "C")
        for index, (tag, (x, y)) in enumerate(coordinates.items())
    ]
    walls = [
        Wall(uid=f"JW{index:08d}", tag=tag, start_node=start, end_node=end,
             assembly=assembly, top=ft(9))
        for index, (tag, start, end, assembly) in enumerate(edges)
    ]
    return PlanModel(project=project, library=_library(), storeys=(storey,)).with_elements(
        "main", [*nodes, *walls]
    )


def test_same_assembly_l_corner_miters_every_layer_and_cavity(project) -> None:
    plan = _plan(
        project,
        {"C": (0, 0), "E": (10, 0), "NE": (10, 10), "N": (0, 10)},
        [
            ("W-E", "C", "E", "EXT"), ("W-NE", "E", "NE", "EXT"),
            ("W-N", "N", "C", "EXT"), ("W-NW", "NE", "N", "EXT"),
        ],
    )
    model, findings = resolve(plan)
    assert not [finding for finding in findings if finding.severity.value == "error"]
    junction = next(item for item in model.junctions if item.node_tag == "C")
    assert junction.kind == "l" and junction.supported

    east, north = model.wall("W-E"), model.wall("W-N")
    assert east is not None and north is not None
    for layer_name in ("stud", "sheathing", "foam", "cladding"):
        first = Polygon(next(layer for layer in east.layers if layer.name == layer_name).polygon)
        second = Polygon(next(layer for layer in north.layers if layer.name == layer_name).polygon)
        assert first.is_valid and second.is_valid
        assert first.intersection(second).area < 1e-10
        assert first.distance(second) < 1e-9
    stud = next(layer for layer in east.layers if layer.name == "stud")
    cavity = next(layer for layer in east.layers if layer.name == "stud-cavity")
    assert cavity.polygon == stud.polygon
    assert any(member.category == "corner" for member in east.members)


def test_non_orthogonal_l_corner_has_no_miter_overlap(project) -> None:
    plan = _plan(
        project,
        {"C": (0, 0), "E": (10, 0), "D": (7, 7)},
        [("W-E", "C", "E", "INT"), ("W-D", "C", "D", "INT")],
    )
    model, _ = resolve(plan)
    walls = [model.wall(tag) for tag in ("W-E", "W-D")]
    polygons = [Polygon(next(layer for layer in wall.layers if layer.name == "stud").polygon)
                for wall in walls if wall is not None]
    assert polygons[0].intersection(polygons[1]).area < 1e-10
    assert polygons[0].distance(polygons[1]) < 1e-9


def test_mixed_exterior_partition_tee_butts_against_envelope(project) -> None:
    plan = _plan(
        project,
        {"L": (-10, 0), "C": (0, 0), "R": (10, 0), "B": (0, -10)},
        [
            ("W-L", "L", "C", "EXT"),
            ("W-R", "C", "R", "EXT"),
            ("W-B", "B", "C", "INT"),
        ],
    )
    model, findings = resolve(plan)
    junction = next(item for item in model.junctions if item.node_tag == "C")
    assert junction.kind == "t" and junction.supported
    assert not [finding for finding in findings
                if finding.check_id == "integrity.junction_fallback"]
    host = unary_union([
        Polygon(layer.polygon)
        for tag in ("W-L", "W-R")
        for layer in model.wall(tag).depth_layers()
    ])
    branch = unary_union([
        Polygon(layer.polygon) for layer in model.wall("W-B").depth_layers()
    ])
    assert host.intersection(branch).area < 1e-10
    assert host.distance(branch) < 1e-9
    assert any(member.category == "blocking" for tag in ("W-L", "W-R")
               for member in model.wall(tag).members)


def _stud_band(wall):
    return Polygon(next(ly for ly in wall.layers if ly.name == "stud").polygon)


def _pieces(wall, name):
    return [ly for ly in wall.layers if (ly.source_layer_name or ly.name) == name]


def test_tee_branch_frames_to_through_framing_and_cuts_its_board(project) -> None:
    plan = _plan(
        project,
        {"L": (-10, 0), "C": (0, 0), "R": (10, 0), "B": (0, -10)},
        [("W-L", "L", "C", "INT"), ("W-R", "C", "R", "INT"), ("W-B", "B", "C", "INT")],
    )
    model, _ = resolve(plan)
    through = [model.wall(tag) for tag in ("W-L", "W-R")]
    branch = model.wall("W-B")
    host = unary_union([_stud_band(wall) for wall in through])
    assert host.distance(_stud_band(branch)) < 1e-9
    assert host.intersection(_stud_band(branch)).area < 1e-10
    face_y = host.bounds[1]  # the through framing's branch-side (south) face
    plates = [m for m in branch.members if m.category == "plate"]
    assert plates and all(abs(max(m.p0[1], m.p1[1]) - face_y) < 1e-6 for m in plates)
    end_stud = max((m for m in branch.members if m.category == "stud"), key=lambda m: m.p0[1])
    assert abs(end_stud.p0[1] + inch(1.5).meters / 2 - face_y) < 1e-6
    # The south board is cut over the branch's 3 1/2" stud band; the north board is whole.
    south = [ly for wall in through for ly in wall.layers
             if (ly.source_layer_name or ly.name) in {"gwb-a", "gwb-b"}
             and Polygon(ly.polygon).centroid.y < face_y]
    north = [ly for wall in through for ly in wall.layers
             if (ly.source_layer_name or ly.name) in {"gwb-a", "gwb-b"}
             and Polygon(ly.polygon).centroid.y > 0]
    assert all("-tee-" not in ly.name for ly in north) and len(north) == 2
    covered = unary_union([Polygon(ly.polygon) for ly in south])
    gap = covered.envelope.difference(covered)
    assert abs(gap.area / inch(0.625).meters - inch(3.5).meters) < 1e-6
    branch_board = unary_union([Polygon(ly.polygon) for ly in branch.layers
                                if ly.function == "finish"])
    assert covered.intersection(branch_board).area < 1e-10


def test_tee_cut_stops_at_the_vapour_retarder_and_spares_the_weather_side(project) -> None:
    for branch_node, y, expected in (("B", -10, {"gwb-a"}), ("T", 10, set())):
        plan = _plan(
            project,
            {"L": (-10, 0), "C": (0, 0), "R": (10, 0), branch_node: (0, y)},
            [("W-L", "L", "C", "EXTG"), ("W-R", "C", "R", "EXTG"),
             ("W-X", branch_node, "C", "INT")],
        )
        model, _ = resolve(plan)
        through = [model.wall(tag) for tag in ("W-L", "W-R")]
        assert {ly.source_layer_name for wall in through for ly in wall.layers
                if "-tee-" in ly.name} == expected
        stud = _stud_band(model.wall("W-X"))
        body = unary_union([Polygon(ly.polygon) for wall in through for ly in wall.layers
                            if ly.function != "finish" and not ly.coating and not ly.is_cavity])
        assert stud.intersection(body).area < 1e-10
        poly = unary_union([Polygon(ly.polygon) for wall in through
                            for ly in _pieces(wall, "poly")])
        # Room side: it reaches the retarder. Weather side: it stops at the cladding.
        assert (poly.distance(stud) < 1e-6) == (branch_node == "B")


def test_x_junction_and_json_diagnostics_are_deterministic(project) -> None:
    plan = _plan(
        project,
        {"L": (-10, 0), "C": (0, 0), "R": (10, 0), "B": (0, -10), "T": (0, 10)},
        [
            ("W-L", "L", "C", "INT"), ("W-R", "C", "R", "INT"),
            ("W-B", "B", "C", "INT"), ("W-T", "C", "T", "INT"),
        ],
    )
    model, _ = resolve(plan)
    junction = next(item for item in model.junctions if item.node_tag == "C")
    assert junction.kind == "x"
    encoded = next(item for item in model_to_dict(model)["junctions"] if item["node"] == "C")
    assert encoded["through_walls"] == sorted(encoded["through_walls"])
    assert encoded["supported"] is True


def test_mixed_interior_tee_resolves_by_structural_continuity(project) -> None:
    # Two INT through walls (one continuous SPF bearing line) with a different-assembly SPF
    # branch: mixed assembly, no cladding, so it is neither same-assembly nor a basic mixed
    # tee — it resolves through the shared bearing role and the branch butts the host.
    plan = _plan(
        project,
        {"L": (-10, 0), "C": (0, 0), "R": (10, 0), "B": (0, -10)},
        [
            ("W-L", "L", "C", "INT"),
            ("W-R", "C", "R", "INT"),
            ("W-B", "B", "C", "PLUMB"),
        ],
    )
    model, findings = resolve(plan)
    junction = next(item for item in model.junctions if item.node_tag == "C")
    assert junction.kind == "t" and junction.supported
    assert not [f for f in findings if f.check_id == "integrity.junction_fallback"]
    host = unary_union([
        Polygon(layer.polygon)
        for tag in ("W-L", "W-R")
        for layer in model.wall(tag).depth_layers()
    ])
    branch = unary_union([
        Polygon(layer.polygon) for layer in model.wall("W-B").depth_layers()
    ])
    assert host.intersection(branch).area < 1e-10
    assert host.distance(branch) < 1e-9


def test_mixed_l_corner_shares_bearing_and_is_supported(project) -> None:
    plan = _plan(
        project,
        {"C": (0, 0), "E": (10, 0), "N": (0, 10)},
        [("W-E", "C", "E", "INT"), ("W-N", "C", "N", "PLUMB")],
    )
    model, findings = resolve(plan)
    junction = next(item for item in model.junctions if item.node_tag == "C")
    assert junction.kind == "l" and junction.supported
    assert not [f for f in findings if f.check_id == "integrity.junction_fallback"]
    east = Polygon(next(ly for ly in model.wall("W-E").layers if ly.name == "stud").polygon)
    north = Polygon(next(ly for ly in model.wall("W-N").layers
                         if ly.name == "wet-stud").polygon)
    assert east.intersection(north).area < 1e-10


def test_stacked_walls_at_one_node_split_into_elevation_tiers() -> None:
    from typehaus.resolve.model import JunctionIncident
    from typehaus.resolve.topology import _classify_tier, _tiers

    # Two walls sharing a plan point but not an elevation band — a guard stacked on a wall.
    lower = JunctionIncident("LOWER", "start", (1.0, 0.0), "CONC", -3.0, 0.0)
    upper = JunctionIncident("UPPER", "start", (1.0, 0.0), "RAIL", 0.0, 1.1)
    tiers = _tiers([lower, upper])
    assert len(tiers) == 2, "stacked walls must not fuse into one high-valence node"
    # A retaining wall poking a little above grade still fuses with its own run below.
    a = JunctionIncident("A", "start", (1.0, 0.0), "CONC", -3.0, 0.15)
    b = JunctionIncident("B", "end", (-1.0, 0.0), "CONC", -3.0, 0.0)
    assert len(_tiers([a, b])) == 1


def test_junction_solved_polygons_round_trip_through_dxf(project, tmp_path) -> None:
    import ezdxf

    from typehaus.emit.draw import build_floorplan, write_dxf

    plan = _plan(
        project,
        {"C": (0, 0), "E": (10, 0), "NE": (10, 10), "N": (0, 10)},
        [
            ("W-E", "C", "E", "EXT"), ("W-NE", "E", "NE", "EXT"),
            ("W-N", "N", "C", "EXT"), ("W-NW", "NE", "N", "EXT"),
        ],
    )
    model, _ = resolve(plan)
    path = write_dxf(build_floorplan(model, "main"), tmp_path / "junctions.dxf")
    document = ezdxf.readfile(path)
    polylines = list(document.modelspace().query("LWPOLYLINE"))
    wall_polylines = [
        polyline for polyline in polylines
        if polyline.has_xdata("TYPEHAUS") and polyline.closed
    ]
    assert wall_polylines
    for polyline in wall_polylines:
        polygon = Polygon([(point[0], point[1]) for point in polyline.get_points()])
        assert polygon.is_valid and polygon.area > 0


def test_l_corner_sheathing_butts_edge_to_face_rather_than_mitres(project) -> None:
    """The through wall's panel runs to its neighbour's outer sheathing face; the other
    wall's panel edge butts its back, with no overlap. Every other layer keeps its mitre."""
    plan = _plan(
        project,
        {"C": (0, 0), "E": (10, 0), "NE": (10, 10), "N": (0, 10)},
        [
            ("W-E", "C", "E", "EXT"), ("W-NE", "E", "NE", "EXT"),
            ("W-N", "N", "C", "EXT"), ("W-NW", "NE", "N", "EXT"),
        ],
    )
    model, _ = resolve(plan)
    junction = next(item for item in model.junctions if item.node_tag == "C")
    assert junction.sheathing_through == junction.framing_owner is not None
    run_inc = next(i for i in junction.incidents if i.wall_tag == junction.sheathing_through)
    butt_inc = next(i for i in junction.incidents if i.wall_tag != junction.sheathing_through)

    def ring(tag, name):
        wall = model.wall(tag)
        assert wall is not None
        return next(layer for layer in wall.layers if layer.name == name).polygon

    def reach(points, direction):
        return [(x - junction.point[0]) * direction[0] + (y - junction.point[1]) * direction[1]
                for x, y in points]

    run, butt = ring(run_inc.wall_tag, "sheathing"), ring(butt_inc.wall_tag, "sheathing")
    assert Polygon(run).intersection(Polygon(butt)).area < 1e-10
    assert len(run) == 4 and len(butt) == 4  # rectangles, no mitre vertex left behind
    assert abs(min(reach(run, run_inc.direction)) - min(reach(butt, run_inc.direction))) < 1e-6
    assert abs(min(reach(butt, butt_inc.direction)) - max(reach(run, butt_inc.direction))) < 1e-6
    # The foam over it still mitres: only sheathing runs through.
    foam = ring(run_inc.wall_tag, "foam")
    assert len({round(value, 6) for value in reach(foam, run_inc.direction)}) > 2


def test_sheathing_bills_off_its_polygon_not_the_node_axis(project) -> None:
    """Both take-offs bill the panel the 3D draws: its plan area over its thickness."""
    from typehaus.takeoff.envelope import envelope_layer_takeoff
    from typehaus.takeoff.sheet_goods import sheet_goods_takeoff

    plan = _plan(
        project,
        {"C": (0, 0), "E": (10, 0), "NE": (10, 10), "N": (0, 10)},
        [
            ("W-E", "C", "E", "EXT"), ("W-NE", "E", "NE", "EXT"),
            ("W-N", "N", "C", "EXT"), ("W-NW", "NE", "N", "EXT"),
        ],
    )
    model, _ = resolve(plan)
    drawn_m2 = sum(Polygon(layer.polygon).area / layer.thickness_m * (wall.z1_m - wall.z0_m)
                   for wall in model.walls for layer in wall.layers
                   if layer.name == "sheathing")
    axis_m2 = sum(math.dist(*wall.axis) * (wall.z1_m - wall.z0_m) for wall in model.walls)
    assert abs(drawn_m2 - axis_m2) > 0.01  # the corners are real, one way or the other
    sheet = next(row for row in sheet_goods_takeoff(model)
                 if row["scope"] == "exterior wall" and row["material"] == "osb")
    area = next(row for row in envelope_layer_takeoff(model)
                if row["function"] == "sheathing" and row["material"] == "osb")
    assert abs(float(sheet["net_area_sqft"]) - drawn_m2 * 10.7639) < 0.1
    assert sheet["net_area_sqft"] == area["net_area_sqft"]


def test_a_coating_goes_with_a_face_the_corner_clips_away(project) -> None:
    """A 2" stub's inside face is all mitre: its paint must not keep the raw corner run-out."""
    plan = _plan(project, {"A": (0, 0), "B": (0, 5), "C": (2 / 12, 5), "D": (8, 5)},
                 (("W-LONG", "A", "B", "INT"), ("W-STUB", "B", "C", "INT"),
                  ("W-ON", "C", "D", "INT")))
    paint = Material(tag="paint", name="paint", coating=True)
    coat = {"material_ref": "paint", "thickness": inch(0.01), "function": LayerFunction.FINISH}
    assemblies = tuple(
        a.model_copy(update={"layers": (Layer(name="paint-a", **coat), *a.layers,
                                        Layer(name="paint-b", **coat))})
        if a.tag == "INT" else a for a in plan.library.assemblies)
    plan = plan.model_copy(update={"library": plan.library.model_copy(update={
        "materials": (*plan.library.materials, paint), "assemblies": assemblies})})
    model, _ = resolve(plan)
    stub = next(w for w in model.walls if w.tag == "W-STUB")
    body = [x for ly in stub.layers if not ly.coating for x, _y in ly.polygon]
    coats = [ly for ly in stub.layers if ly.coating]
    assert len(coats) == 1
    assert min(x for x, _y in coats[0].polygon) >= min(body) - 1e-6
