"""A-301's sheet annotation: level ladder, ground line, room names, assembly keys."""

from __future__ import annotations

import pytest

from typehaus.emit.draw.lineweights import CUT_HEAVY
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.scene import ArchDimension, Polyline, Symbol, Text
from typehaus.emit.draw.section import (
    build_annotated_section,
    build_center_section,
    build_section,
    center_section_view,
    section_plane,
)
from typehaus.emit.draw.section_keys import section_keys
from typehaus.emit.draw.section_levels import LEVEL_LAYER, rungs
from typehaus.emit.draw.section_poche import present
from typehaus.model.enums import SliceKind
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import ring_intervals


@pytest.fixture(scope="module")
def section(catlin_model_ro):
    return build_center_section(catlin_model_ro)


@pytest.fixture(scope="module")
def plane(catlin_model_ro):
    return section_plane(center_section_view(catlin_model_ro))


@pytest.fixture(scope="module")
def cut(catlin_model_ro, plane):
    bare = build_section(catlin_model_ro, center_section_view(catlin_model_ro))
    return present(bare, catlin_model_ro, plane, None)[1]


def test_authored_detail_slices_are_not_annotated(catlin_model_ro):
    """A detail is a fragment, not a sheet: no datum ladder, no ground line."""
    details = [v for v in catlin_model_ro.plan.elements_of_kind("Slice")
               if v.kind is SliceKind.DETAIL]
    assert details  # catlin authors detail slices — the guard would be vacuous otherwise
    for view in details:
        scene = build_section(catlin_model_ro, view)
        assert not [n for n in scene.nodes
                    if isinstance(n, Symbol) and n.name == "level-marker"]
        assert not [n for n in scene.nodes if getattr(n, "layer", "") == "L-SITE-GRAD"]


# --- 1. the level ladder -----------------------------------------------------------------
def test_every_level_line_is_words_then_one_elevation(section):
    lines = [line for n in section.nodes if isinstance(n, Text) and n.layer == LEVEL_LAYER
             for line in n.content.split("\n")]
    for expected in ("MAIN FLOOR", "Top of joists 0'-0\"", "Top of slab -9'-1 1/2\"",
                     "FINISHED GRADE -2'-10\""):
        assert expected in lines
    assert any(line.startswith("ROOF RIDGE") for line in lines)


def test_the_floor_string_adds_up(catlin_model_ro, section, plane, cut):
    chained = [r.z_in for r in rungs(catlin_model_ro, plane, cut) if r.chained]
    strings: dict[float, float] = {}
    for d in section.nodes:
        if isinstance(d, ArchDimension) and abs(d.p1[0] - d.p0[0]) < 1e-6:
            strings[d.p0[0]] = strings.get(d.p0[0], 0.0) + abs(d.p1[1] - d.p0[1])
    assert any(total == pytest.approx(max(chained) - min(chained), abs=1e-6)
               for total in strings.values())


# --- 2. the ground line ------------------------------------------------------------------
def test_grade_line_is_drawn_outboard_of_the_building_only(section):
    """A section's ground stops at the foundation — it must not cross the basement."""
    # By lineweight, not by flatness: the layer also carries the 45° hatch ticks, and those
    # are LIGHT where a ground run is CUT_HEAVY. A run is no longer guaranteed flat (see
    # ``test_section_ground_runs_are_flat_at_the_soil_plane``), so flatness cannot be the
    # thing that picks it out.
    ground = [n for n in section.nodes
              if isinstance(n, Polyline) and n.layer == "L-SITE-GRAD"
              and n.lineweight == CUT_HEAVY]
    assert len(ground) == 2  # one run each side of the house
    left, right = sorted(ground, key=lambda n: n.points[0][0])
    walls = [n for n in section.nodes if getattr(n, "layer", "") in {"A-WALL", "S-FNDN"}]
    inner_lo = min(p[0] for n in walls for p in n.points)
    inner_hi = max(p[0] for n in walls for p in n.points)
    assert max(p[0] for p in left.points) <= inner_hi
    assert min(p[0] for p in right.points) >= inner_lo


def test_section_ground_meets_the_house_at_the_site_grade(section, catlin_model_ro):
    """Each run is the finished-grade surface on the cut: the site grade at the foundation,
    falling away from it."""
    grade = catlin_model_ro.plan.project.site.grade.meters / M_PER_IN
    runs = sorted((n for n in section.nodes
                   if isinstance(n, Polyline) and n.layer == "L-SITE-GRAD"
                   and n.lineweight == CUT_HEAVY), key=lambda n: n.points[0][0])
    left, right = runs
    assert left.points[-1][1] == pytest.approx(grade, abs=0.01)
    assert right.points[0][1] <= grade  # starts past the walk slab
    assert left.points[0][1] < grade and right.points[-1][1] < grade


@pytest.mark.parametrize("tag", ["SL-S-DRYFIRE", "SL-S-STUDY"])
def test_a_crop_with_no_open_ground_has_no_grade_line(catlin_model_ro, tag):
    """One crop is all basement, the other starts a storey above grade."""
    view = next(s for s in catlin_model_ro.plan.elements_of_kind("Slice") if s.tag == tag)
    scene = build_annotated_section(catlin_model_ro, view)
    assert not [n for n in scene.nodes if getattr(n, "layer", "") == "L-SITE-GRAD"]


def test_a_structure_spot_beside_the_cut_is_not_section_ground(catlin_model, plane):
    """The court floor reads -9'-1" and stands within the cut's own 10' band."""
    from typehaus.emit.draw.elevation_annotate import grade_profile_points
    from typehaus.emit.draw.elevation_project import view_for
    from typehaus.model.site import SpotElevation
    from typehaus.quantities import ft, m, pt

    from test_site_checks import _model_with_site

    args = (view_for("south"), plane.station_m, -6.0, 12.0)
    base = grade_profile_points(catlin_model, *args)
    spots = catlin_model.plan.project.site.spot_elevations
    on_the_cut = SpotElevation(position=pt(ft(20), m(plane.station_m)),
                               elevation=ft(-9), kind="structure")

    with_structure = _model_with_site(catlin_model, spot_elevations=(*spots, on_the_cut))
    assert grade_profile_points(with_structure, *args) == base

    as_ground = on_the_cut.model_copy(update={"kind": "grade"})
    with_ground = _model_with_site(catlin_model, spot_elevations=(*spots, as_ground))
    assert grade_profile_points(with_ground, *args) != base


def test_grade_carries_its_hatch_and_its_caption(section):
    ticks = [n for n in section.nodes
             if isinstance(n, Polyline) and n.layer == "L-SITE-GRAD" and len(n.points) == 2
             and n.points[0][0] != n.points[1][0] and n.points[0][1] != n.points[1][1]]
    assert len(ticks) >= 2
    assert [n for n in section.nodes
            if isinstance(n, Text) and n.content == "GRADE" and n.layer == "L-SITE-GRAD"]


# --- 3. room names -----------------------------------------------------------------------
def test_only_rooms_the_cut_crosses_are_named(catlin_model_ro, section, plane):
    labels = [n for n in section.nodes
              if isinstance(n, Text) and n.layer == "A-AREA-IDEN"]
    assert labels
    crossed = {room_name(catlin_model_ro, room.tag) for room in catlin_model_ro.rooms
               if ring_intervals(room.clear_face, plane)}
    assert {n.content for n in labels} <= crossed
    assert "GREAT ROOM" in {n.content for n in labels}


def test_a_room_name_sits_inside_its_own_crossed_span(catlin_model_ro, section, plane):
    """One name per crossed volume, centred in the span the cut opens in *that* room.

    Keyed by display name and not by room: catlin has a CLOSET on two storeys, and the
    section legitimately names both — the storey letter the plans drop is what made them
    one name (``room_name``).
    """
    by_name: dict[str, list] = {}
    for room in catlin_model_ro.rooms:
        by_name.setdefault(room_name(catlin_model_ro, room.tag), []).append(room)
    for node in section.nodes:
        if not (isinstance(node, Text) and node.layer == "A-AREA-IDEN"):
            continue
        u = node.anchor[0] * M_PER_IN
        assert any(u0 <= u <= u1
                   for room in by_name[node.content]
                   for (u0, u1) in ring_intervals(room.clear_face, plane)), node.content


# --- 4. assembly keys --------------------------------------------------------------------
def test_each_assembly_is_keyed_once_with_its_r_value(catlin_model_ro, cut):
    keys = section_keys(catlin_model_ro, cut, False)
    assert len({(k.name, k.build_up) for k in keys}) == len(keys)
    foundation = {k.name: k for k in keys if "foundation wall" in k.name}
    assert set(foundation) == {'8" concrete foundation wall', '10" concrete foundation wall'}
    assert all(k.provided.startswith("R-") and k.targets for k in foundation.values())


# --- legibility --------------------------------------------------------------------------
def test_every_annotation_label_carries_a_printed_size(section):
    """Paper-space rule: a section's lettering is points, never model-space ``height``."""
    annotation = [n for n in section.nodes
                  if isinstance(n, Text)
                  and getattr(n, "layer", "") in {LEVEL_LAYER, "A-AREA-IDEN",
                                                  "L-SITE-GRAD"}]
    assert annotation
    assert all(n.height_pt is not None for n in annotation)
