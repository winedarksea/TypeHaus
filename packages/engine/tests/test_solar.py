"""Rooftop PV array (WS5): fit, plane geometry, IFC/glTF emission, hardware, wattage."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from typehaus.quantities import inch
from typehaus.resolve import resolve
from typehaus.resolve.roof_geometry import roof_height_at


def test_array_fit_and_wattage(catlin_model):
    """Portrait max fit: 9 modules per side of the ridge, 18 x 410 W = 7,380 W."""
    panels = catlin_model.solar_panels
    assert len(panels) == 18
    west = [p for p in panels if p.tag.startswith("SP-A-PV-W")]
    east = [p for p in panels if p.tag.startswith("SP-A-PV-E")]
    assert len(west) == 9 and len(east) == 9
    assert sum(p.watts for p in panels) == 7380.0

    from typehaus.takeoff import solar_takeoff
    takeoff = solar_takeoff(catlin_model)
    assert takeoff["panels"] == 18
    assert takeoff["total_watts"] == 7380
    assert takeoff["by_product"][0]["panels"] == 18


def test_panels_ride_the_roof_plane(catlin_model):
    """Every corner sits a clamp-standoff off the 6:12 plane, and the module's slope
    edge measures its true 44.6" while its plan projection is foreshortened.

    **The bounds are DERIVED from the roof's own stack, not transcribed.** They were a
    literal 0.18..0.32 m band until 2026-08-31, and the day ROOF's six inches of
    outsulation were deleted the modules came down with the roof and the band failed —
    correctly reporting a change that was not a defect. ``roof_height_at`` is the DECK plane
    and the module stands the above-structure stack plus a clamp off it, square to the plane:
    ``(stack + clamp) / cos`` straight up over any point.
    """
    from typehaus.resolve.roof_layer_setbacks import above_structure_layers

    roof = next(r for r in catlin_model.roofs if r.tag == "RF-HOUSE")
    assembly = catlin_model.plan.library.resolve_assembly(roof.assembly)
    skin_m = sum(layer.thickness.meters for layer in above_structure_layers(assembly))
    cos_slope = 1.0 / math.hypot(1.0, 6.0 / 12.0)
    clamp_m = inch(3).meters  # SolarPanel.standoff's default: clamp + rail off the plane
    seen: set[float] = set()
    for panel in catlin_model.solar_panels:
        for (x, y, z) in panel.corners_bottom:
            standoff = z - roof_height_at(roof, (x, y))
            seen.add(round(standoff, 9))
            assert standoff == pytest.approx((skin_m + clamp_m) / cos_slope), panel.tag
        # Slope-edge length in 3D vs plan (corners 0->3 span the down-slope edge).
        a, b = panel.corners_bottom[0], panel.corners_bottom[3]
        edge_3d = math.dist(a, b)
        edge_plan = math.dist(a[:2], b[:2])
        expected = 44.6 * 0.0254
        # One of the two edges adjacent to corner 0 is the slope edge; accept either ring
        # orientation by checking against corner 1 too.
        c = panel.corners_bottom[1]
        alt_3d = math.dist(a, c)
        assert (abs(edge_3d - expected) < 0.002 or abs(alt_3d - expected) < 0.002)
        assert edge_plan <= edge_3d + 1e-9
    # One plane, one clamp height: every corner of every module reads the same standoff.
    assert len(seen) == 1, sorted(seen)


@pytest.mark.parametrize("direction", ["x", "y"])
@pytest.mark.parametrize(("form", "station"), [
    ("gable", 2.0), ("gable", 6.0), ("shed", 2.0), ("shed", 6.0),
])
def test_the_roof_frame_falls_with_the_plane_it_stands_on(direction, form, station):
    """An 8 m span rising 2 m: 1:2 on each side of a gable, 1:4 all the way over a shed,
    whose midpoint is no ridge."""
    from typehaus.resolve.model import ResolvedRoof
    from typehaus.resolve.roof_frame import roof_frame_at

    roof = ResolvedRoof(uid="r", tag="RF", storey="main", form=form, eave_z_m=3, ridge_z_m=5,
                        footprint=[(0, 0), (8, 0), (8, 8), (0, 8)], ridge_direction=direction,
                        assembly="roof", surface_area_m2=64)
    point = (3.0, station) if direction == "x" else (station, 3.0)
    frame = roof_frame_at(roof, point)
    assert frame.slope == pytest.approx(0.5 if form == "gable" else 0.25)
    down = tuple(p + d for p, d in zip(point, frame.downhill, strict=False))
    assert roof_height_at(roof, down) - roof_height_at(roof, point) == pytest.approx(
        frame.downhill[2])
    assert frame.downhill[2] < 0 < frame.normal[2]
    assert sum(a * b for a, b in zip(frame.normal, frame.downhill, strict=True)) == pytest.approx(0)
    assert math.hypot(*frame.normal) == math.hypot(*frame.downhill) == pytest.approx(1)


def test_panels_stay_clear_of_ridge_and_eaves(catlin_model):
    """Every module is inside the roof footprint and its hull is 18" (R324.6.2) off the ridge,
    the standoff lean included; the 36" pathway at the north rake is graded by
    code.R324_rooftop_pv_access."""
    roof = next(r for r in catlin_model.roofs if r.tag == "RF-HOUSE")
    y_lo = min(p[1] for p in roof.footprint)
    y_hi = max(p[1] for p in roof.footprint)
    for panel in catlin_model.solar_panels:
        for (x, y, _z) in (*panel.corners_bottom, *panel.corners_top):
            assert y_lo <= y <= y_hi
            assert abs(x - 18 * 0.3048) >= 18 * 0.0254 - 1e-4


@pytest.mark.parametrize("form", ["GABLE", "SHED"])
def test_a_module_on_an_x_ridge_lies_on_its_plane_and_runs_downhill(form):
    """Catlin's gables both run "y". 6:12 over a 14' box: a gable falls south of its middle,
    a shed falls south from its north edge, so a module above mid-span still runs south."""
    from test_roof_eave_blocking import _plan

    from typehaus.model import Roof, RoofForm, SolarPanel, ft, pt

    start_ft = 6.0 if form == "GABLE" else 12.0
    plan = _plan(eave_blocking=None)
    panel = SolarPanel(uid="TESTSPX001", tag="SP", roof_ref="RF", origin=pt(ft(8), ft(start_ft)),
                       width=inch(69.4), length=inch(44.6), thickness=inch(1.2), watts=440.0)
    model, _ = resolve(plan.with_elements("main", [
        *(e.model_copy(update={"form": RoofForm[form]}) if isinstance(e, Roof) else e
          for e in plan.storey_elements("main")), panel]))
    roof, (module,) = model.roofs[0], model.solar_panels
    cos_slope = 1.0 / math.hypot(1.0, 0.5)
    xs, ys = ([c[i] for c in module.corners_bottom] for i in (0, 1))
    lean = inch(3).meters * 0.5 * cos_slope  # the 3" standoff, square to the plane
    assert max(xs) - min(xs) == pytest.approx(inch(69.4).meters)
    assert max(ys) == pytest.approx(ft(start_ft).meters - lean)
    assert max(ys) - min(ys) == pytest.approx(inch(44.6).meters * cos_slope)
    for x, y, z in module.corners_bottom:
        assert (z - roof_height_at(roof, (x, y))) * cos_slope == pytest.approx(inch(3).meters)


@pytest.mark.slow
def test_missing_roof_ref_is_an_error(catlin_model):
    from typehaus.model import SolarPanel, ft, inch, pt

    plan = catlin_model.plan.with_elements("garage", (
        *catlin_model.plan.storey_elements("garage"),
        SolarPanel(uid="TESTSPX002", tag="SP-G-BAD", roof_ref="RF-NOPE",
                   origin=pt(ft(4), ft(52)), width=inch(69.4), length=inch(44.6),
                   thickness=inch(1.2)),
    ))
    _model, findings = resolve(plan)
    errors = [f for f in findings if f.check_id == "integrity.solar_roof_ref"]
    assert errors and errors[0].severity.value == "error"


def test_ifc_solar_devices(catlin_model_ro, catlin_ifc_path: Path):
    ifcopenshell = pytest.importorskip("ifcopenshell")
    from typehaus.model.ids import derive_guid

    f = ifcopenshell.open(str(catlin_ifc_path))
    devices = f.by_type("IfcSolarDevice")
    assert len(devices) == 18
    assert all(d.PredefinedType == "SOLARPANEL" for d in devices)
    by_name = {d.Name: d for d in devices}
    panel = next(p for p in catlin_model_ro.solar_panels if p.tag == "SP-A-PV-W1")
    # Guids derive from the uid, so a Revit reload updates in place.
    project_uuid = catlin_model_ro.plan.project.project_uuid
    assert by_name["SP-A-PV-W1"].GlobalId == derive_guid(project_uuid, panel.uid)
    # The watts ride along as a pset for downstream consumers.
    pset = next(rel.RelatingPropertyDefinition for rel in by_name["SP-A-PV-W1"].IsDefinedBy
                if rel.RelatingPropertyDefinition.Name == "TypeHaus_Solar")
    props = {prop.Name: prop.NominalValue.wrappedValue for prop in pset.HasProperties}
    assert props["watts"] == 410.0 and props["roof_ref"] == "RF-HOUSE"


@pytest.mark.slow
def test_gltf_carries_the_array(catlin_model):
    from typehaus.emit.gltf.emitter import emit_gltf_dict

    doc, _blob = emit_gltf_dict(catlin_model)
    solar_nodes = [node for node in doc["nodes"]
                   if node.get("extras", {}).get("trade") == "electrical"
                   and node["name"].split("|")[-1].startswith("SPV")]
    assert len(solar_nodes) == 18


def test_pv_mounting_kits_are_billed(catlin_model):
    from typehaus.takeoff import hardware_takeoff

    rows = hardware_takeoff(catlin_model)
    pv = [row for row in rows if row["part_number"] == "S-5-PVKIT"]
    assert len(pv) == 1
    assert pv[0]["count"] == 72  # 4 kits x 18 modules
    # No plain S-5! is billed: every carrier on a nail-strip roof is an S-5-N (2026-10-27,
    # Image II). 72 carry the PV kits and 4 the east-eave ColorGard run; the wind clamps
    # are S-5-N Mini.
    assert not [row for row in rows if row["part_number"] == "S-5!"]
    carriers = [row for row in rows if row["part_number"] == "S-5-N"
                and row["scope"] == "carried-mount"]
    assert [row["count"] for row in carriers] == [72]
    snow_clamps = [row for row in rows if row["part_number"] == "S-5-N"
                   and row["scope"] == "snow-retention run"]
    assert [row["count"] for row in snow_clamps] == [4]
    mini = [row for row in rows if row["part_number"] == "S-5-N Mini"]
    assert sum(row["count"] for row in mini) == 21, "12 house roof + 9 garage/canopy roof"


def test_model_json_serializes_solar(catlin_model):
    from typehaus.server.model_json import model_to_dict

    payload = model_to_dict(catlin_model)
    panels = payload["solar_panels"]
    assert len(panels) == 18
    assert all(len(p["corners_bottom"]) == 4 and len(p["corners_top"]) == 4 for p in panels)
    assert sum(p["watts"] for p in panels) == 7380.0
