"""Where the set cuts a house, and that a section the house draws renumbers none of the rest."""

from __future__ import annotations

import pytest

from typehaus.emit.draw.elevation_annotate import feet_inches_signed
from typehaus.emit.draw.section_cuts import _building_cuts, building_cuts, uncut_stairs
from typehaus.model.enums import SliceKind
from typehaus.model.views import Slice
from typehaus.quantities import ft, pt


def test_a_ridge_the_centre_cut_crosses_needs_no_cross_cut(catlin_model_ro):
    derived = [cut for cut in building_cuts(catlin_model_ro) if not cut.authored]
    assert [cut.id if cut.id == "section.garage" else cut.id.rsplit(".", 1)[0]
            for cut in derived] == ["section", "section.stair", "section.garage", "section.walls"]
    assert len(derived[1].stairs) == 2   # one cut for the stairs that stand one over the other
    # The court walls no section went through: the tall concrete ones and the block one, once.
    (cut,) = [cut for cut in derived if cut.walls]
    cores = {layer.material_ref for tag in cut.walls
             for layer in catlin_model_ro.wall(tag).layers if layer.function == "structure"}
    assert len(cores) == 2


def test_a_garage_section_gives_the_garages_own_levels(catlin_model_ro):
    from typehaus.emit.draw.section import build_annotated_section

    (cut,) = [cut for cut in building_cuts(catlin_model_ro) if cut.id == "section.garage"]
    words = [n.content for n in build_annotated_section(catlin_model_ro, cut.view).nodes
             if n.node == "text"]
    assert not [w for w in words if "SECOND FLOOR" in w or "MAIN FLOOR" in w]
    (plate,) = [w for w in words if w.startswith("Top of wall plate")]
    wall = max(w.z1_m for w in catlin_model_ro.walls if w.storey == "garage")
    assert plate.endswith(feet_inches_signed(wall))


@pytest.fixture(scope="module")
def starter_model(starter_dir):
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    return resolve(load_plan(starter_dir).plan)[0]


def test_the_cross_cut_shows_a_truss_and_an_authored_one_replaces_it(starter_model, monkeypatch):
    model = starter_model
    center, cross, stair, *patio = building_cuts(model)
    assert (center.id, cross.id) == ("section.center", "section.cross")
    assert not stair.authored and all(cut.authored for cut in patio)
    trusses = [m.p0[0] for roof in model.roofs for m in roof.members
               if m.category == "roof_truss" and not m.truss.gable]
    assert min(abs(x - cross.plane.station_m) for x in trusses) < 0.01

    mine = Slice(uid="TESTSEC001", tag="SL-MINE", kind=SliceKind.SECTION,
                 cut_origin=pt(ft(28), ft(0)), cut_direction="y")
    drawn = type(model.plan).elements_of_kind
    monkeypatch.setattr(type(model.plan), "elements_of_kind", lambda plan, kind: [
        *drawn(plan, kind), *([mine] if kind == "Slice" else [])])
    assert [cut.id for cut in _building_cuts(model)] == [
        center.id, stair.id, *(cut.id for cut in patio), "section.SL-MINE"]


def test_equal_eaves_print_one_overhang(starter_model):
    from typehaus.emit.draw.roof_tables import roof_length, roof_overhangs

    for roof in starter_model.roofs:
        if over := roof_overhangs(starter_model, roof):
            assert roof_length(over["south"]) == roof_length(over["north"])


def test_a_spiral_no_section_goes_through_is_named(catlin_model_ro, monkeypatch):
    model = catlin_model_ro
    assert uncut_stairs(model) == []
    left = tuple(cut for cut in building_cuts(model) if not cut.authored)
    monkeypatch.setattr("typehaus.emit.draw.section_cuts.building_cuts", lambda _model: left)
    assert [stair.spiral is not None for stair in uncut_stairs(model)] == [True]
