"""An I-joist roof's end line: the gable wall's raked plate, or a joist where there is none."""

from __future__ import annotations

import copy
from dataclasses import replace
from itertools import pairwise
from types import SimpleNamespace

import pytest
from _box_plan import resolved
from _girt_shell_house import INT, girt_shell_plan
from _helpers import failed_findings

from typehaus.checks.structural import _gable_joint
from typehaus.checks.structural._gable_joint import nail_uplift_lb
from typehaus.checks.structural._gable_strip import strip_on
from typehaus.checks.structural.girt_block_backing import girt_block_backing
from typehaus.checks.structural.header_spans import (
    flat_2x4_nonbearing_header,
    header_span,
    wall_role_load,
)
from typehaus.checks.structural.interference import member_interference
from typehaus.checks.structural.uplift_path import uplift_path_coverage
from typehaus.findings import Result, Severity
from typehaus.hardware.catalog import ROLE_GABLE_PLATE_TIE
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.joints.gable import gable_end_ties
from typehaus.model import Beam, JoistSpec, Layer, LayerFunction, ft, inch
from typehaus.model.enums import StructuralRole
from typehaus.model.sheathing_nailing import SheathingNailing
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve import resolve
from typehaus.resolve.beam_bearings import BeamLine
from typehaus.resolve.beam_takedown import BeamTakedown
from typehaus.resolve.framing.header_choice import host_table
from typehaus.resolve.framing.header_tables import header_row
from typehaus.resolve.framing.roof_gable_edge import edge_strips_m, gable_edges
from typehaus.resolve.framing.roof_lines import GableFace, clear_gables, module_lines
from typehaus.resolve.header_line_load import header_line_load
from typehaus.resolve.header_loads import LoadIndex
from typehaus.resolve.roof_geometry import roof_height_at
from typehaus.wind_tables import roof_corner_suction_psf

_EAST_M = ft(20).meters


def _roof_of(plan, deck=(), **changes):
    """The shell under an 11 7/8" I-joist roof with no overhang; ``deck`` layers lie on it."""
    layer = INT.layers[0]
    joists = INT.model_copy(update={"tag": "RAFTERS", "layers": (layer.model_copy(update={
        "thickness": inch(11.875),
        "framing": layer.framing.model_copy(update={"member": "11.875 TJI 230"})}), *deck)})
    library = plan.library.model_copy(update={
        "assemblies": (*plan.library.assemblies, joists)})
    plan = plan.model_copy(update={"library": library})
    changes = {"assembly": "RAFTERS", "overhang": ft(0), **changes}
    return plan.with_elements("upper", tuple(
        e.model_copy(update=changes) if e.tag == "RF" else e for e in plan.elements["upper"]))


@pytest.fixture(scope="module")
def flush():
    return resolved(_roof_of(girt_shell_plan()))


def _stations(model):
    roof = model.roofs[0]
    return roof, sorted({m.p0[0] / M_PER_IN for m in roof.members if m.category == "rafter"})


def test_a_gable_with_plates_to_the_deck_takes_the_end_joists_place(flush) -> None:
    roof, stations = _stations(flush)
    walls = [w for w in flush.walls if w.tag.startswith(("W-U-2", "W-U-4"))]
    faces = [p[0] / M_PER_IN for w in walls for layer in w.layers
             if layer.function == "structure" for p in layer.polygon]
    inner = (max(x for x in faces if x < 120), min(x for x in faces if x > 120))
    spacing = stations[1] - stations[0]
    # No joist in either wall, and each end bay is no wider than the rest.
    assert inner[0] < stations[0] - 1.15 and stations[0] - inner[0] <= spacing
    assert inner[1] > stations[-1] + 1.15 and inner[1] - stations[-1] <= spacing

    for x in (0.0, _EAST_M):  # raked plate on the deck plane, eave face to eave face
        plates = sorted((sorted((m.p0[1], m.p1[1])), m) for w in walls for m in w.members
                        if abs(w.axis[0][0] - x) < 1e-6 and m.child_key == "plate-raked-0")
        joist = next(m for m in roof.members if m.category == "rafter")
        assert plates[0][0][0] <= joist.p0[1] + 1e-6
        assert plates[0][0][1] == pytest.approx(plates[1][0][0])
        for _run, plate in plates:
            assert plate.z1_m == pytest.approx(roof_height_at(roof, plate.p0), abs=1e-3)
            assert plate.z1_end_m == pytest.approx(roof_height_at(roof, plate.p1), abs=1e-3)
    assert not [f for f in failed_findings(member_interference(_ctx(flush)))
                if "RF" in f.element_tags]
    assert not failed_findings(girt_block_backing(_ctx(flush)))


def test_its_ties_reach_the_raked_plate_from_a_stud(flush) -> None:
    ends = gable_end_ties(flush, DEFAULT_HARDWARE_TAKEOFF_CONFIG.gable_end_ties)
    assert {end.wall_tag for end in ends} == {"W-U-2a", "W-U-2b", "W-U-4a", "W-U-4b"}
    for end in ends:
        assert end.role == ROLE_GABLE_PLATE_TIE and len(end.stations_m) >= 2
        wall = flush.wall(end.wall_tag)
        studs = [((m.p0[1] - wall.axis[0][1]) * (1 if wall.axis[1][1] > wall.axis[0][1] else -1))
                 for m in wall.members if m.p0 == m.p1 and m.category in ("stud", "corner", "king")]
        for station in end.stations_m:
            assert min(abs(abs(station - s) - inch(0.75).meters) for s in studs) < 1e-6


@pytest.mark.parametrize("sides", [("south", "north"), ("east", "west")])
def test_past_the_wall_the_end_joist_stands_against_the_gables_inner_face(sides) -> None:
    """An eave overhang over a flush rake, and a rake overhang past 6"."""
    plan = _roof_of(girt_shell_plan(), edge_overhangs=tuple((side, ft(1)) for side in sides))
    model, findings = resolve(plan)
    assert not [f for f in findings if f.severity is Severity.ERROR]
    roof, stations = _stations(model)
    lo, hi = gable_edges(model, roof)
    half = 2.3125 / 2
    assert stations[0] == pytest.approx(lo.hi / M_PER_IN + half, abs=0.01)
    assert stations[-1] == pytest.approx(hi.lo / M_PER_IN - half, abs=0.01)
    assert not failed_findings(member_interference(_ctx(model)))
    # Both slopes stand at every line, so each ridge pair is whole.
    assert sum(m.category == "rafter" for m in roof.members) == 2 * len(stations)


@pytest.mark.parametrize("carries", [True, False])
def test_at_any_length_no_line_stands_in_a_gable_and_no_bay_outgrows_the_spacing(carries) -> None:
    """One full spacing of house lengths, on the line positions. ``carries`` is a flush corner."""
    spacing, half, inner = 24.0, 2.3125 / 2, 6.0
    for length in range(360, 385):
        lines, dropped = clear_gables(module_lines(0, length, spacing, half), spacing, half,
                                      GableFace(inner, carries),
                                      GableFace(length - inner, carries))
        kept = [at for index, at in enumerate(lines) if index not in dropped]
        bays = [b - a for a, b in pairwise(kept)]
        assert min(bays) >= 4 * half - 1e-6 and max(bays) <= spacing + 1e-6, length
        ends = (kept[0] - half - inner, length - inner - half - kept[-1])
        assert min(ends) >= -1e-6 and max(ends) <= spacing - 2 * half + 1e-6, length
        # Past an overhang a joist stands within one flange of the studs.
        assert carries or max(ends) < 4 * half, length


@pytest.mark.parametrize("overhang", [(), (("south", ft(1)), ("north", ft(1)))])
def test_a_joist_line_just_short_of_the_far_gable_is_no_clash(overhang) -> None:
    """20' at 23.7" leaves a 3" remainder: the tenth line would stand in the studs."""
    plan = _roof_of(girt_shell_plan(), edge_overhangs=overhang, extra_lines=(inch(231.5),))
    assemblies = tuple(a if a.tag != "RAFTERS" else a.model_copy(update={"layers": (
        a.layers[0].model_copy(update={"framing": a.layers[0].framing.model_copy(
            update={"spacing": inch(23.7)})}),)}) for a in plan.library.assemblies)
    plan = plan.model_copy(update={"library": plan.library.model_copy(
        update={"assemblies": assemblies})})
    model, findings = resolve(plan)
    # 231 1/2" may stand by the dropped line at 237", but not by a moved end joist.
    said = [f for f in findings if f.severity is Severity.ERROR]
    assert [f.check_id for f in said] == (["integrity.roof_extra_line"] if overhang else [])
    assert not failed_findings(member_interference(_ctx(model)))


def test_the_strip_a_gable_carries_is_said_against_its_role() -> None:
    plan = _roof_of(girt_shell_plan())
    plan = plan.with_elements("upper", tuple(
        e.model_copy(update={"structural_role": StructuralRole.NONBEARING})
        if e.tag.startswith(("W-U-2", "W-U-4")) else
        e.model_copy(update={"header_spec": "flat 2x6 nonbearing", "sill_height": ft(7, 4)})
        if e.tag == "WIN-G" else e
        for e in plan.elements["upper"]))
    site = plan.project.site.model_copy(update={"ground_snow_load_psf": 50.0})
    plan = plan.model_copy(update={"project": plan.project.model_copy(update={"site": site})})
    model = resolved(plan)
    ctx = SimpleNamespace(plan=plan, model=model)
    [found] = [f for f in wall_role_load(ctx) if f.result is Result.ADVISORY]
    assert set(found.element_tags) == {"W-U-2a", "W-U-2b", "W-U-4a", "W-U-4b"}
    roof, stations = _stations(model)
    face = gable_edges(model, roof)[0].hi / M_PER_IN
    edge = min(p[0] for p in roof.footprint) / M_PER_IN
    plf = ((face + stations[0] - 2.3125 / 2) / 2 - edge) / 12 * (0.7 * 50 + 15)
    assert f"{plf:.0f} plf" in found.message
    [header] = [f for f in flat_2x4_nonbearing_header(ctx) if f.result is Result.ADVISORY]
    assert header.element_tags == ("WIN-G",) and f"alone under {plf:.0f} plf" in header.message


def test_a_deck_nails_uplift_is_the_nds_value() -> None:
    """1800 x 0.42^2 x 0.113 = 35.9 lb/in; ring 0.875" to 2.094" down is in the 1 1/2" ply."""
    assert nail_uplift_lb("RSRS-01 0.113x2.375", 0.42, 0.59375, 1.5, 0.42)[0] == pytest.approx(
        35.88 * 1.219 * 1.6, abs=0.1)
    # AWC's own table: an 8d common through 19/32" into SG 0.42 is 63 lb.
    assert nail_uplift_lb("8d common 0.131x2.5", 0.42, 0.59375, 3.0, 0.42)[0] == pytest.approx(
        63, abs=1)
    # The head bears on the deck, so a dense plate does not raise its pull-through:
    # pi x 0.234 x 0.42^2 x 1725 x 0.234 x 1.6 = 84 lb.
    dense = nail_uplift_lb("RSRS-01 0.113x2.375", 0.55, 0.59375, 1.5, 0.42)
    assert dense[0] == pytest.approx(84, abs=1) and "pull-through" in dense[1]
    assert isinstance(nail_uplift_lb("S8ACN", 0.42, 0.59375, 1.5, 0.42), str)


def test_an_overloaded_gable_joint_says_by_how_much(monkeypatch) -> None:
    """115 mph, B, 6:12: 33 psf over the 1.447' strip (``_STRIP``) is 47.7 plf. A ring nail through
    1/2" of deck has 1.125" of ring in the plate: 35.9 lb/in x 1.125" x 1.6 = 64.6 lb. At 4" o.c.
    that is 194 plf and holds; at 24" it is 32.3 plf, and 47.7 / 32.3 is 48% over."""
    def gables(edge_in, **roof):
        deck = Layer(name="deck", material_ref="cdx-plywood", thickness=inch(0.5),
                     function=LayerFunction.SHEATHING, nailing=SheathingNailing(
                         part="RSRS-01 0.113x2.375", edge_oc_in=edge_in, field_oc_in=edge_in))
        model = resolved(_roof_of(girt_shell_plan(), deck=(deck,), **roof))
        return lambda: [f for f in uplift_path_coverage(_ctx(model))
                        if f.element_tags[:1] == ("W-U-4a",) and "RF" in f.element_tags]

    read = gables(4.0)
    [holds] = read()
    assert holds.result is Result.PASS and "194 plf" in holds.message
    [short] = gables(24.0)()
    assert short.result is Result.FAIL and "break" not in short.message
    assert "over capacity: the deck's nails" in short.message
    assert "hold 32 plf and are asked for 48, 48% over" in short.message
    assert "nail the deck closer" in short.fix_hint and "bearing_ref" not in short.fix_hint
    # Past a rake overhang the suction is more than the roof field's table: said, not compared.
    [rake] = gables(4.0, edge_overhangs=(("east", ft(1)), ("west", ft(1))))()
    assert "no uplift demand is summed: the rake overhangs" in rake.message
    # The studs' ties are held to their own demand: 500 lb on a 355 lb SP6.
    monkeypatch.setattr(_gable_joint, "_demand", lambda *_a: (40.0, 500.0, 33.0, 1.2))
    [strap] = read()
    assert strap.result is Result.FAIL and "355 lb and are asked for 500, 41% over" in strap.message
    assert "studs closer" in strap.fix_hint


def test_the_roofs_corner_suction_is_the_codes_printed_row() -> None:
    """33 psf at 115 mph on 6:12, x 1.05 at 35 ft; each input goes up to a printed row."""
    assert roof_corner_suction_psf(115, "B", 30, 26.57) == pytest.approx(33.0)
    assert roof_corner_suction_psf(112, "B", 31, 26.57) == pytest.approx(33.0 * 1.05)
    assert roof_corner_suction_psf(115, "B", 61, 26.57) is None


def test_a_nonbearing_gables_window_header_is_read_under_its_strip() -> None:
    """The strip is roof load, so a header on edge there reads the table's roof row."""
    plan = _roof_of(girt_shell_plan())
    plan = plan.with_elements("upper", tuple(
        e.model_copy(update={"structural_role": StructuralRole.NONBEARING})
        if e.tag.startswith(("W-U-2", "W-U-4")) else
        e.model_copy(update={"header_spec": "2-2x6"}) if e.tag == "WIN-G" else e
        for e in plan.elements["upper"]))
    site = plan.project.site.model_copy(update={"ground_snow_load_psf": 50.0})
    plan = plan.model_copy(update={"project": plan.project.model_copy(update={"site": site})})
    [read] = [f for f in header_span(SimpleNamespace(plan=plan, model=resolved(plan)))
              if "WIN-G" in f.element_tags]
    assert read.result is Result.PASS and "strip of RF's deck" in read.message


#: The deck's edge to the studs' inner face, 6 5/8" + 6 5/8"; with a 12" rake the last joist stands
#: against that face, so the wall takes all of 12" + 6 5/8". A regular bay more is the estimate.
@pytest.mark.parametrize(("rake_in", "strip_in", "early_in"), [
    (0, 17.359, 20.094), (12, 18.625, 25.469)])
def test_a_bearing_gables_header_is_sized_under_its_strip_the_first_time(
        rake_in, strip_in, early_in) -> None:
    """The header is chosen before the roof is framed, on the widest strip its spacing allows; the
    finished roof's own strip then grades it, and would choose the same one."""
    plan = _roof_of(girt_shell_plan(), edge_overhangs=tuple(
        (side, inch(rake_in)) for side in ("east", "west")))
    plan = plan.with_elements("upper", tuple(
        e.model_copy(update={"structural_role": StructuralRole.BEARING})
        if e.tag.startswith("W-U-") else e for e in plan.elements["upper"]))
    site = plan.project.site.model_copy(update={"ground_snow_load_psf": 50.0})
    plan = plan.model_copy(update={"project": plan.project.model_copy(update={"site": site})})
    model = resolved(plan)
    [roof], ctx = model.roofs, _ctx(model)
    true, early = edge_strips_m(model, roof), edge_strips_m(model, replace(roof, members=()))
    assert true["W-U-4a"] / M_PER_IN == pytest.approx(strip_in, abs=0.001)
    assert early["W-U-4a"] / M_PER_IN == pytest.approx(early_in, abs=0.001)

    [read] = [f for f in header_span(ctx) if "WIN-G" in f.element_tags]
    assert read.result is Result.PASS and f"{strip_in / 12 * 50:.0f} plf" in read.message
    wall = model.wall("W-U-4a")
    [header] = [m for m in wall.members if m.category == "header" and m.opening_tag == "WIN-G"]
    [window] = [o for o in model.openings if o.tag == "WIN-G"]
    lo = window.center_along_m - window.width_m / 2
    table = host_table(LoadIndex.of(plan, model), 50.0, wall, SimpleNamespace(
        center_m=lo + window.width_m / 2, width_m=window.width_m, operation=None,
        pocket_run_m=0.0, pocket_sign=0))
    row = header_row(table, window.width_m / M_PER_IN, 5.5)
    assert row.size == header.profile
    # A wall whose layers state no weight is taken at a figure, and the read says which.
    index, below = LoadIndex.of(plan, model), model.wall("W-4")
    line = header_line_load(ctx, index, below, index.condition(below, 1.5, 3.0))
    assert "W-U-4b assumed at 10 psf" in line.basis


#: The west gable's strip, by hand. Studs' inner face 6 5/8"; the first joist stands at 16", its
#: 2 5/16" flange from 14.844": halfway is 10.734". The deck's edge is 6 5/8" the other side of
#: the axis, so 17.359" = 1.447'. At 15 psf dead and 0.7 x 50 = 35 psf snow: 21.7 + 50.6 plf.
_STRIP = (21.70, 50.63)


@pytest.fixture(scope="module")
def below():
    """The joists run south to north, so nothing frames onto the main storey's gable-end walls:
    W-4 (NONBEARING) and W-2 (BEARING) have only the gables over them. 50 psf ground snow."""
    plan = _roof_of(girt_shell_plan())
    plan = plan.with_elements("upper", tuple(
        e.model_copy(update={"joists": JoistSpec(direction="y", bearing_refs=(
            "W-1a", "W-1b", "W-3a", "W-3b"))}) if e.tag == "FS-1" else e
        for e in plan.elements["upper"]))
    roles = {"W-4": StructuralRole.NONBEARING, "W-2": StructuralRole.BEARING}
    plan = plan.with_elements("main", tuple(
        e.model_copy(update={"structural_role": roles[e.tag]}) if e.tag in roles else e
        for e in plan.elements["main"]))
    library = plan.library.model_copy(update={"materials": tuple(
        m.model_copy(update={"density": 500.0}) for m in plan.library.materials)})
    site = plan.project.site.model_copy(update={"ground_snow_load_psf": 50.0})
    plan = plan.model_copy(update={"library": library, "project": plan.project.model_copy(
        update={"site": site})})
    return SimpleNamespace(plan=plan, model=resolved(plan))


def test_the_wall_under_a_gable_carries_its_strip(below) -> None:
    """72.3 plf comes down through the gable onto the wall below, on top of the gable's weight."""
    index, wall = LoadIndex.of(below.plan, below.model), below.model.wall("W-4")
    load = index.condition(wall, 1.5, 3.0)
    assert load.carries and not load.bears_framing and set(load.via) == {"W-U-4a", "W-U-4b"}
    line = header_line_load(below, index, wall, load)
    assert line.snow_plf == pytest.approx(_STRIP[1], abs=0.01) and line.live_plf == 0
    gable = float(line.basis.rsplit("above ", 1)[1].split()[0])
    assert line.dead_plf == pytest.approx(gable + _STRIP[0], abs=0.51)

    # Before the roof is framed the end bay is a regular one: 16" less a flange, 6.844" to its
    # middle, past the 6 5/8" + 6 5/8" that is there already: 20.094" at 35 psf.
    unframed = copy.copy(below.model)
    unframed.roofs = [replace(roof, members=()) for roof in below.model.roofs]
    index = LoadIndex.of(below.plan, unframed)
    early = index.condition(wall, 1.5, 3.0)
    assert header_line_load(below, index, wall, early).snow_plf == pytest.approx(
        20.094 / 12 * 35, abs=0.01)

    [said] = [f for f in wall_role_load(below) if "W-4" in f.element_tags]
    assert said.result is Result.ADVISORY and "under a gable wall" in said.message
    assert "72 plf" in said.message
    # The BEARING one opposite has its load, so its door's header is read at the table.
    assert not [f for f in wall_role_load(below) if "W-2" in f.element_tags]
    [door] = [f for f in header_span(below) if "D-RAISED" in f.element_tags]
    assert door.result in (Result.PASS, Result.FAIL) and "Roof and ceiling" in door.message


def test_strips_end_to_end_are_not_one_load_and_stacked_ones_are(below) -> None:
    """Two roofs' gables over one long wall: a foot of it is under one of them, or under both."""
    index, wall = LoadIndex.of(below.plan, below.model), below.model.wall("W-4")
    whole = (0.0, ft(14).meters)
    [one] = index.condition(wall, *whole).edges
    other = replace(one, roof="RF-2")
    [filed] = [load for load in index.on["W-U-4b"] if load.edge is not None]
    index.on["W-U-4b"] = [replace(filed, edge=other)]
    assert len(index.condition(wall, *whole).edges) == 1
    index.on["W-U-4b"] = [filed, replace(filed, edge=other)]
    assert set(index.condition(wall, *whole).edges) == {one, other}


def test_a_gable_wall_under_another_wall_is_not_below_the_gable(below) -> None:
    index, wall = LoadIndex.of(below.plan, below.model), below.model.wall("W-4")
    load = index.condition(wall, 1.5, 3.0)
    assert load.via and strip_on(below.plan, load).below
    index.on["W-4"] = [load for load in index.on["W-U-4a"] if load.edge is not None]
    load = index.condition(wall, 1.5, 3.0)
    assert load.via and not strip_on(below.plan, load).below


def test_a_strip_is_no_building_width_beside_a_roof_of_unknown_width(below) -> None:
    index, wall = LoadIndex.of(below.plan, below.model), below.model.wall("W-4")
    alone = index.condition(wall, 1.5, 3.0)
    assert alone.building_width_m == pytest.approx(2 * alone.edges[0].width_m)
    [filed] = [load for load in index.on["W-U-4a"] if load.edge is not None]
    index.on["W-4"] = [replace(filed, source="RF-LOW", roofs=("RF-LOW",), edge=None)]
    assert index.condition(wall, 1.5, 3.0).building_width_m is None


def _beam_under_the_west_gable(ctx, drop=0.0):
    beam = Beam(uid="BM0000000G", tag="BM-G", start_node="N-U-4", end_node="N-U-1",
                size="3-1.75x11.875 LVL", bearing_refs=("W-3b", "W-1a"))
    line = BeamLine(ctx.plan, ctx.model, beam, ctx.model.wall("W-U-4a").frame_base_z_m - drop)
    return BeamTakedown(ctx, {"BM-G": line}).loads(line)


def test_a_beam_under_a_gable_carries_its_strip_once(below, flush) -> None:
    """The gable is two walls, 7' each: 72.3 plf over 14', and over no foot of it twice."""
    strips = [x for x in _beam_under_the_west_gable(below) if x.snow]
    assert [(x.dead, x.snow) for x in strips] == [pytest.approx(_STRIP, abs=0.01)] * 2
    runs = sorted((x.lo / M_PER_FT, x.hi / M_PER_FT) for x in strips)
    assert [end for run in runs for end in run] == pytest.approx([0, 7, 7, 14], abs=0.01)
    # Dropped under the joists the gable stands on, it carries the same.
    [floor] = [f for f in below.model.floors if f.tag == "FS-1"]
    drop = below.model.wall("W-U-4a").frame_base_z_m - min(
        m.z0_m for m in floor.members if m.category == "joist")
    assert drop > inch(8).meters
    assert _beam_under_the_west_gable(below, drop) == _beam_under_the_west_gable(below)
    # A site with no ground snow cannot size the strip, and the beam says so.
    bare = SimpleNamespace(plan=flush.plan.model_copy(update={"library": below.plan.library}),
                           model=flush)
    assert "no ground snow" in _beam_under_the_west_gable(bare)


def test_a_strip_counts_as_roof_beside_a_floor(flush) -> None:
    """Table R602.7(2) has no roof row, so an interior wall under both has no cell. The floor
    bears on W-2 here; without the strip the same wall reads the "One floor only" row."""
    index, wall = LoadIndex.of(flush.plan, flush), flush.wall("W-2")
    index.outdoor = frozenset()
    opening = SimpleNamespace(center_m=2.0, width_m=0.9, operation=None, pocket_run_m=0.0,
                              pocket_sign=0)
    assert "carrying roof" in host_table(index, 50.0, wall, opening)
    for tag in ("W-U-2a", "W-U-2b"):
        index.on[tag] = [load for load in index.on[tag] if load.edge is None]
    assert host_table(index, 50.0, wall, opening).row == "one_floor"


def test_under_no_gable_the_end_joist_stays_at_the_bearings_end() -> None:
    plan = _roof_of(girt_shell_plan())  # gable walls that stop level at the plate
    plan = plan.with_elements("upper", tuple(
        e.model_copy(update={"top": ft(8)}) if e.tag.startswith(("W-U-2", "W-U-4")) else e
        for e in plan.elements["upper"]))
    _roof, stations = _stations(resolved(plan))
    half = inch(2.3125 / 2).inches
    assert stations[0] == pytest.approx(half, abs=0.01)
    assert stations[-1] == pytest.approx(240 - half, abs=0.01)


def _ctx(model):
    prefs = SimpleNamespace(framing=SimpleNamespace(interference_tolerance_in=0.25))
    return SimpleNamespace(model=model, plan=model.plan, preferences=prefs)
