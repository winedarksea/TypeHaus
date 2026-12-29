"""Rooftop PV array (WS5): fit, plane geometry, IFC/glTF emission, hardware, wattage."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from typehaus.model import SolarPanel
from typehaus.quantities import inch
from typehaus.resolve import resolve
from typehaus.resolve.roof_geometry import roof_height_at


def _authored_panels(model) -> int:
    count = sum(isinstance(e, SolarPanel) for e in model.plan.all_elements())
    assert count
    return count


@pytest.fixture(scope="module")
def solar_ifc_path(catlin_solar_model_ro, tmp_path_factory) -> Path:
    """The solar variant's framed IFC; ``catlin_ifc_path`` is the house as drawn."""
    from typehaus.emit.ifc import emit_ifc

    out = tmp_path_factory.mktemp("solar-ifc") / "catlin.ifc"
    emit_ifc(catlin_solar_model_ro, out)
    return out


def test_every_authored_panel_resolves_and_is_billed(catlin_solar_model):
    panels = catlin_solar_model.solar_panels
    count, watts = _authored_panels(catlin_solar_model), sum(p.watts for p in panels)
    assert len(panels) == count and watts > 0
    west = [p for p in panels if p.tag.startswith("SP-A-PV-W")]
    east = [p for p in panels if p.tag.startswith("SP-A-PV-E")]
    assert west and east and len(west) + len(east) == count

    from typehaus.takeoff import solar_takeoff
    takeoff = solar_takeoff(catlin_solar_model)
    assert takeoff["panels"] == count
    assert takeoff["total_watts"] == watts
    assert sum(row["panels"] for row in takeoff["by_product"]) == count


def test_panels_ride_the_roof_plane(catlin_solar_model):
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

    roof = next(r for r in catlin_solar_model.roofs if r.tag == "RF-HOUSE")
    assembly = catlin_solar_model.plan.library.resolve_assembly(roof.assembly)
    skin_m = sum(layer.thickness.meters for layer in above_structure_layers(assembly))
    cos_slope = 1.0 / math.hypot(1.0, 6.0 / 12.0)
    clamp_m = inch(3).meters  # SolarPanel.standoff's default: clamp + rail off the plane
    seen: set[float] = set()
    for panel in catlin_solar_model.solar_panels:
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


def test_panels_stay_clear_of_ridge_and_eaves(catlin_solar_model):
    """Every module is inside the roof footprint and its hull is 18" (R324.6.2) off the ridge,
    the standoff lean included; the 36" pathway at the north rake is graded by
    code.R324_rooftop_pv_access."""
    roof = next(r for r in catlin_solar_model.roofs if r.tag == "RF-HOUSE")
    y_lo = min(p[1] for p in roof.footprint)
    y_hi = max(p[1] for p in roof.footprint)
    for panel in catlin_solar_model.solar_panels:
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
def test_missing_roof_ref_is_an_error(catlin_solar_model):
    from typehaus.model import SolarPanel, ft, inch, pt

    plan = catlin_solar_model.plan.with_elements("garage", (
        *catlin_solar_model.plan.storey_elements("garage"),
        SolarPanel(uid="TESTSPX002", tag="SP-G-BAD", roof_ref="RF-NOPE",
                   origin=pt(ft(4), ft(52)), width=inch(69.4), length=inch(44.6),
                   thickness=inch(1.2)),
    ))
    _model, findings = resolve(plan)
    errors = [f for f in findings if f.check_id == "integrity.solar_roof_ref"]
    assert errors and errors[0].severity.value == "error"


def test_ifc_solar_devices(catlin_solar_model_ro, solar_ifc_path: Path):
    ifcopenshell = pytest.importorskip("ifcopenshell")
    from typehaus.model.ids import derive_guid

    f = ifcopenshell.open(str(solar_ifc_path))
    devices = f.by_type("IfcSolarDevice")
    assert len(devices) == _authored_panels(catlin_solar_model_ro)
    assert all(d.PredefinedType == "SOLARPANEL" for d in devices)
    by_name = {d.Name: d for d in devices}
    panel = next(p for p in catlin_solar_model_ro.solar_panels if p.tag == "SP-A-PV-W1")
    # Guids derive from the uid, so a Revit reload updates in place.
    project_uuid = catlin_solar_model_ro.plan.project.project_uuid
    assert by_name["SP-A-PV-W1"].GlobalId == derive_guid(project_uuid, panel.uid)
    # The watts ride along as a pset for downstream consumers.
    pset = next(rel.RelatingPropertyDefinition for rel in by_name["SP-A-PV-W1"].IsDefinedBy
                if rel.RelatingPropertyDefinition.Name == "TypeHaus_Solar")
    props = {prop.Name: prop.NominalValue.wrappedValue for prop in pset.HasProperties}
    assert props["watts"] == panel.watts and props["roof_ref"] == "RF-HOUSE"


@pytest.mark.slow
def test_gltf_carries_the_array(catlin_solar_model):
    from typehaus.emit.gltf.emitter import emit_gltf_dict

    doc, _blob = emit_gltf_dict(catlin_solar_model)
    solar_nodes = [node for node in doc["nodes"]
                   if node.get("extras", {}).get("trade") == "electrical"
                   and node["name"].split("|")[-1].startswith("SPV")]
    assert len(solar_nodes) == _authored_panels(catlin_solar_model)


def test_pv_mounting_kits_are_billed(catlin_solar_model):
    from typehaus.takeoff import hardware_takeoff

    rows = hardware_takeoff(catlin_solar_model)
    pv = [row for row in rows if row["part_number"] == "S-5-PVKIT"]
    assert len(pv) == 1
    kits = 4 * _authored_panels(catlin_solar_model)
    assert pv[0]["count"] == kits
    # No plain S-5! is billed: every carrier on a nail-strip roof is an S-5-N.
    assert not [row for row in rows if row["part_number"] == "S-5!"]
    carriers = [row for row in rows if row["part_number"] == "S-5-N"
                and row["scope"] == "carried-mount"]
    assert [row["count"] for row in carriers] == [kits]


def test_model_json_serializes_solar(catlin_solar_model):
    from typehaus.server.model_json import model_to_dict

    payload = model_to_dict(catlin_solar_model)
    panels = payload["solar_panels"]
    assert len(panels) == _authored_panels(catlin_solar_model)
    assert all(len(p["corners_bottom"]) == 4 and len(p["corners_top"]) == 4 for p in panels)
    assert sum(p["watts"] for p in panels) == sum(p.watts for p in catlin_solar_model.solar_panels)


@pytest.mark.catlin
def test_the_house_as_drawn_is_roughed_in_only(catlin_model_ro):
    """No array, battery or inverter; the raceways are empty and the backup panel is fed
    from the main (``variants.toml`` ``solar-battery``; notes/backup_power.md section 0)."""
    plan = catlin_model_ro.plan
    assert not catlin_model_ro.solar_panels
    tags = {element.tag for element in plan.all_elements()}
    assert not tags & {"EQ-B-ESS-INV", "EQ-B-ESS-BATT", "RM-B-ESS", "ED-B-BACKUP-ENCL"}
    circuits = {c.tag: c for c in plan.library.circuits}
    assert not [c.tag for c in circuits.values() if c.backup_tier or c.source]
    panel = next(e for e in plan.all_elements() if e.tag == "ED-B-BACKUP-PANEL")
    assert panel.circuit == "CKT-BACKUP-FEEDER" and circuits[panel.circuit].breaker_amps == 50
    runs = {run.tag: run for run in catlin_model_ro.conduits}
    for tag in ("CD-B-ATTIC-RISER", "CD-A-PV-EAST", "CD-B-PV-INV", "CD-M-RSD-INIT",
                "CD-B-V2H-SPARE", "CD-B-V2H-GAP"):
        assert runs[tag].service is None and not runs[tag].circuits, tag
