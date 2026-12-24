"""Elevation annotations — grade profile, material leaders, vertical dims (Phase 5).

The sheet-margin half of the hidden-line elevation. The projection and occlusion half is
``test_elevation_projection.py``.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from typehaus.emit.draw.elevation import annotate_elevation, build_elevation
from typehaus.emit.draw.lineweights import CUT_HEAVY
from typehaus.emit.draw.scene import ArchDimension, Polyline, Symbol, Text
from typehaus.quantities import M_PER_IN
from typehaus.resolve import resolve
from typehaus.source import load_plan


@pytest.fixture(scope="module")
def starter_model(starter_dir: Path):
    result = load_plan(starter_dir)
    model, findings = resolve(result.plan)
    errors = [f for f in findings if f.severity.value == "error"]
    assert not errors, errors
    return model


def _grade_profile(scene) -> Polyline:
    """The ground-line polyline itself, not one of its 45° hatch ticks."""
    runs = [n for n in scene.nodes if isinstance(n, Polyline) and n.layer == "L-SITE-GRAD"
            and n.lineweight == CUT_HEAVY]  # the hatch ticks are LIGHT two-point segments
    assert len(runs) == 1
    return runs[0]


def test_south_grade_line_is_flat_within_an_inch(catlin_model):
    """The soil plane here is flat; the drawing has to say so.

    It did not. The sampler captured every spot within 10' of the facade plane on *either*
    side, so R401.3's second ring — 9' out, 6" lower, a station about the fall *away* from
    the wall rather than a station along it — printed as a 4" V in the middle of the
    principal elevation. Only the two near-wall stations describe this ground line, and
    they differ by 1".
    """
    profile = _grade_profile(build_elevation(catlin_model, "south"))
    zs = [point[1] for point in profile.points]
    assert max(zs) - min(zs) <= 2.0  # model inches


def test_south_grade_line_carries_no_far_station(catlin_model):
    """The specific artefact: a vertex at the far ring's u, at the far ring's elevation."""
    profile = _grade_profile(build_elevation(catlin_model, "south"))
    assert not [p for p in profile.points if abs(p[0] - 18.0 * 12.0) < 1.0]
    assert not [p for p in profile.points if abs(p[1] - -(3.0 * 12.0 + 4.0)) < 1.0]


def test_north_grade_line_is_flat(catlin_model):
    profile = _grade_profile(build_elevation(catlin_model, "north"))
    assert len({round(point[1], 6) for point in profile.points}) == 1


@pytest.mark.parametrize("facing", ["east", "west"])
def test_side_grade_lines_never_dive_into_the_sunken_court(catlin_model, facing):
    """The court floor stands 9' *behind* both side facade planes and reads -9'-1".

    Captured as ground it ramped the east profile to -7'-4" and the west to -6'-0" — three
    to four feet of imaginary excavation against the principal side elevations. It is a
    structure spot, and structure is not soil.
    """
    profile = _grade_profile(build_elevation(catlin_model, facing))
    floor_in = catlin_model.plan.project.site.grade.meters / M_PER_IN
    assert min(point[1] for point in profile.points) >= floor_in - 6.0


def test_a_structure_spot_at_the_facade_is_not_ground_but_a_grade_spot_is(catlin_model):
    """``kind`` is the invariant, not the geometry: the same point, twice, two profiles.

    The bands alone fix today's sheets. They are not enough on their own —
    ``_dominant_plane_depth`` is area-derived and moves when the building does, and a court
    floor that lands inside the band would be drawn as soil again.
    """
    from test_site_checks import _model_with_site

    from typehaus.model.site import SpotElevation
    from typehaus.quantities import ft, pt

    base = _grade_profile(build_elevation(catlin_model, "south")).points
    at_facade = SpotElevation(position=pt(ft(20), ft(-2)), elevation=ft(-8),
                              kind="structure")
    spots = catlin_model.plan.project.site.spot_elevations

    structure = _model_with_site(catlin_model, spot_elevations=(*spots, at_facade))
    assert _grade_profile(build_elevation(structure, "south")).points == base

    ground = _model_with_site(
        catlin_model,
        spot_elevations=(*spots, at_facade.model_copy(update={"kind": "grade"})))
    moved = _grade_profile(build_elevation(ground, "south")).points
    assert moved != base
    assert min(point[1] for point in moved) < -8.0 * 12.0 + 1.0


def test_starter_grade_line_is_flat_off_one_spot_and_follows_several(starter_model):
    """One spot stands near the north wall; three stand near the south, along the front walk."""
    def heights(facing):
        points = _grade_profile(build_elevation(starter_model, facing)).points
        return {round(z, 3) for _u, z in points}

    assert heights("north") == {-27.0}
    assert heights("south") == {-27.5, -24.75, -25.0}


def _texts(scene) -> set[str]:
    return {node.content for node in scene.nodes if isinstance(node, Text)}


def test_finishes_are_keyed_and_named_in_words(catlin_model):
    """A letter stands on each finish; the key names the product, never a material tag or
    what is behind the cladding."""
    from typehaus.emit.draw.elevation import project_elevation
    from typehaus.emit.draw.elevation_finish_key import set_keys

    drawn = [project_elevation(catlin_model, facing) for facing in ("north", "west")]
    keys = set_keys(catlin_model, drawn)
    assert len(set(keys.finishes.values())) == len(keys.finishes)
    names = {material.tag for material in catlin_model.plan.library.materials}
    assert not {row.name for row in keys.finishes} & names
    foundation = next(row for row in keys.finishes if row.where == "House foundation")
    assert "coating" in foundation.name   # not the foam under it
    assert not [row.name for row in keys.finishes for word in ("plywood", "osb", "studs")
                if word in row.name.lower()]
    assert set(keys.finishes.values()) <= {
        t for f in ("north", "west") for t in _texts(annotate_elevation(
            catlin_model, project_elevation(catlin_model, f), 0.1875, keys))}


def test_the_ladder_carries_every_datum_and_the_height_from_grade(catlin_model):
    scene = build_elevation(catlin_model, "south")
    texts = _texts(scene)
    assert {"FINISHED GRADE -2'-10\"", "MAIN FLOOR", "Top of wall plate 9'-0 1/8\"",
            "Top of eave plate 20'-3 3/4\""} <= texts
    ridge = next(t for t in texts if t.startswith("ROOF RIDGE"))
    spans = sorted((n.p0[1], n.p1[1]) for n in scene.nodes if isinstance(n, ArchDimension))
    grade = catlin_model.plan.project.site.grade.meters / M_PER_IN
    assert any(lo == pytest.approx(grade) and hi - lo > 33 * 12 for lo, hi in spans), ridge


def test_the_ladder_clears_everything_drawn(catlin_model):
    scene = build_elevation(catlin_model, "east")
    right_edge = max(point[0] for n in scene.nodes if isinstance(n, Polyline)
                     and n.layer in {"A-WALL", "A-WALL-BEYD", "A-ROOF", "A-ROOF-TRIM"}
                     for point in n.points)
    markers = [n for n in scene.nodes if isinstance(n, Symbol) and n.name == "level-marker"]
    assert markers and min(marker.insert[0] for marker in markers) > right_edge


def test_no_lettering_overprints_and_none_is_small(catlin_model):
    """Every label, key and mark of a facade on its own paper, at 9 pt or more."""
    from shapely.geometry import box

    from typehaus.emit.draw.typography import CHAR_ASPECT, model_in_per_pt

    for facing in ("south", "east"):
        scene = build_elevation(catlin_model, facing)
        labels = [n for n in scene.nodes if isinstance(n, Text)]
        assert min(n.height_pt for n in labels) >= 9.0
        per = model_in_per_pt(0.1875)
        boxes = []
        for n in labels:
            w, h = len(n.content) * CHAR_ASPECT * n.height_pt * per, 0.8 * n.height_pt * per
            left = n.anchor[0] - (w / 2.0 if n.align == "center" else 0.0)
            boxes.append((n.content, box(left, n.anchor[1] - h / 2, left + w, n.anchor[1] + h / 2)))
        hits = [(a, c) for i, (a, shape) in enumerate(boxes) for c, other in boxes[i + 1:]
                if shape.intersects(other)]
        assert not hits, (facing, hits)


def test_elevation_dxf_round_trips(catlin_model, tmp_path: Path):
    import ezdxf

    from typehaus.emit.draw.dxf_writer import write_dxf

    path = write_dxf(build_elevation(catlin_model, "west"), tmp_path / "elevation.dxf")
    doc = ezdxf.readfile(path)
    assert doc.units == 1
    assert {"L-SITE-GRAD", "A-FNDN-ELEV", "A-DOOR-ELEV"} <= {la.dxf.name for la in doc.layers}


def test_the_foundation_below_grade_is_dashed_with_its_depth(catlin_model):
    scene = build_elevation(catlin_model, "south")
    buried = [n for n in scene.nodes if isinstance(n, Polyline) and n.layer == "A-FNDN-ELEV"]
    assert buried
    grade_z = catlin_model.plan.project.site.grade.meters / M_PER_IN
    for node in buried:
        assert node.linetype == "DASHED"
        assert max(point[1] for point in node.points) <= grade_z + 1e-6
    assert any("footing" in t.lower() and t.endswith("below grade")
               for t in _texts(scene))
    assert {"SL-SG-FIELD", "W-SG-S"} <= {node.tag for node in buried}   # the sunken court


def test_a_partial_elevation_shows_what_the_four_hide(catlin_model):
    """The wall behind the garage and the sunken court's are drawn, so no opening goes unseen."""
    from typehaus.emit.draw.elevation_sheet import ElevationSet

    whole = ElevationSet()
    north, south = (_texts(whole.scene(catlin_model, facing, 0.25)) for facing in
                    ("north", "south"))
    assert "HOUSE NORTH WALL, MAIN FLOOR" in north
    assert "HOUSE SOUTH WALL, BASEMENT" in south
    notes = [n for block in whole.blocks(catlin_model, ["north", "south"])
             for n in getattr(block, "notes", ())]
    assert not any("no elevation shows" in note for note in notes)


def test_the_four_elevations_share_one_scale(catlin_model):
    """C7-E5: one scale for the set, on the permit paper and on a paper too small for tables."""
    from typehaus.emit.draw.elevation_sheet import framed_elevations
    from typehaus.emit.draw.paper import ARCH_D, LEDGER

    for paper in (ARCH_D, LEDGER):
        scenes = framed_elevations(catlin_model, paper)
        labels = {scene.frame.scale_label for scene in scenes.values()}
        assert len(labels) == 1 and "N.T.S" not in labels.pop()
        for scene in scenes.values():   # the shortest level rung still holds its figure
            rungs = [abs(n.p1[1] - n.p0[1]) for n in scene.nodes if isinstance(n, ArchDimension)]
            assert min(rungs) * scene.frame.scale / 12.0 >= 0.5


def test_opening_tags_are_the_plan_marks_and_clear_each_other(catlin_model):
    """O4-010: an elevation mark reads the A-601/A-602 row its plan twin does, and the heights
    a mark does not key are tabulated."""
    from typehaus.emit.draw.plan_marks import MARK_LAYER, opening_type_marks

    scene = build_elevation(catlin_model, "south")
    tags = [n for n in scene.nodes if isinstance(n, Text) and n.layer == MARK_LAYER]
    marks = opening_type_marks(catlin_model)
    assert {marks["WIN-M-BED-S1"], marks["D-M-PORCH"]} <= {t.content for t in tags}
    assert "ROUGH OPENING HEIGHTS:" in scene.notes


pytestmark = pytest.mark.slow
