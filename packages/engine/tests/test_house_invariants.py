"""Truths every house keeps, whatever it designs.

Graded on ``_invariant_house`` (built for them), then on the bungalow, the starter and, in
the ``catlin`` tier, Catlin. A rule added here must name no tag of any house.
"""

from __future__ import annotations

import math
from functools import cache
from pathlib import Path

import pytest
from _helpers import STARTER
from _invariant_house import invariant_model
from shapely.geometry import Polygon
from shapely.ops import unary_union

from typehaus.quantities import inch
from typehaus.resolve import resolve
from typehaus.resolve.framing.openings import framed_around
from typehaus.resolve.rainscreen_closures import (
    BUG_SCREEN_HEIGHT_IN,
    cavity_base_run,
    rainscreen_cavity_m,
    screens_rainscreen_base,
)
from typehaus.source import load_plan

_BUNGALOW = Path(__file__).parent / "fixtures" / "houses" / "bungalow"


@cache
def _loaded(house: Path):
    model, findings = resolve(load_plan(house).plan)
    assert not [f for f in findings if f.severity.value == "error"]
    return model


@pytest.fixture(params=[
    "small", "bungalow",
    pytest.param("starter", marks=pytest.mark.starter),
    pytest.param("catlin", marks=pytest.mark.catlin),
])
def model(request):
    name = request.param
    if name == "small":
        return invariant_model()
    if name == "catlin":
        return request.getfixturevalue("catlin_model_ro")
    return _loaded(_BUNGALOW if name == "bungalow" else STARTER)


def _wall_bodies_by_storey(model):
    """Per storey, ``(tag, unioned layer footprint)`` of every wall."""
    walls: dict[str, list] = {}
    for wall in model.walls:
        parts = [Polygon(layer.polygon) for layer in wall.layers if len(layer.polygon) >= 3]
        parts = [p for p in parts if p.is_valid and p.area > 1e-9]
        if parts:
            walls.setdefault(wall.storey, []).append((wall.tag, unary_union(parts)))
    return walls


def test_a_fixture_that_names_a_wall_stands_on_its_finish_face(model) -> None:
    """On the wall's finish face and inside its room's clear face, which IS that face
    (``resolve/wall_faces.py``). Keyed on ``attachment_wall``, not ``mount.kind``: a vanity
    stands on the floor and backs onto a wall.
    """
    walls = _wall_bodies_by_storey(model)
    rooms = {r.tag: Polygon(r.clear_face).buffer(inch(0.5).meters) for r in model.rooms}
    offenders = []
    for item in model.canvas_objects:
        if item.kind != "Fixture" or item.attachment_wall is None:
            continue
        element = model.plan.by_tag(item.tag)
        # A recessed body (a hydrant's barrel) is set INTO its wall on purpose.
        if item.mount is not None and item.mount.recessed_into_host_surface:
            continue
        attachment = getattr(element.location, "attachment", None)
        gap = attachment.normal_gap.meters if attachment is not None else 0.0
        body = Polygon(item.footprint)
        named = [s for tag, s in walls.get(item.storey, []) if tag == item.attachment_wall]
        if not named:
            offenders.append((item.tag, f"names {item.attachment_wall}, which has no body"))
            continue
        overlap = named[0].intersection(body).area
        # How far the body reaches PAST the face, normalised by its own size.
        if overlap / math.sqrt(body.area) > inch(0.5).meters:
            offenders.append((item.tag, f"buried in {item.attachment_wall}"))
        elif overlap <= 1e-9 and named[0].distance(body) > gap + inch(0.5).meters:
            offenders.append((item.tag, f"floating off {item.attachment_wall}"))
        if item.room in rooms:
            assert rooms[item.room].covers(body), item.tag
    assert not offenders, offenders


def test_floor_heat_zones_do_not_run_under_the_walls_that_bound_them(model) -> None:
    """A zone lies inside its room's clear face and under no wall. With no authored zone,
    ``resolve/floor_heat.py`` takes ``room.clear_face``. A lap under half an inch of the
    mat's own size is tolerated (authored rings are rounded to 1/8").
    """
    walls = _wall_bodies_by_storey(model)
    faces: dict[str, list] = {}
    for room in model.rooms:
        faces.setdefault(room.storey, []).append(
            Polygon(room.clear_face).buffer(inch(0.5).meters))
    offenders = []
    for zone in model.floor_heat:
        if len(zone.zone) < 3:
            continue
        mat = Polygon(zone.zone)
        if not mat.is_valid or mat.area <= 1e-9:
            continue
        assert any(face.covers(mat) for face in faces.get(zone.storey, ())), \
            f"{zone.tag} leaves every room"
        for tag, solid in walls.get(zone.storey, []):
            lap = solid.intersection(mat).area / math.sqrt(mat.area)
            if lap > inch(0.5).meters:
                offenders.append((zone.tag, tag))
    assert not offenders, offenders


def test_opening_framing_registers_with_the_opening_it_frames(model) -> None:
    """Every rough sill's top face and every header's underside land ON the hole.

    The solver hands ``frame_opening`` the top of the bottom plate, where a jack bears;
    ``base_ref_z_m`` is the datum a ``sill_m`` is measured from, which every other reader of
    the hole uses. This checks the two against each other.
    """
    plate_h = inch(1.5).meters
    members = model.all_members()
    for wall in model.walls:
        own = [m for m in members if m.parent_uid == wall.uid]
        if not any(m.category in ("plate", "stud") for m in own):
            continue  # concrete, brick, strapping only: no stud pack to register
        # A bore is drilled through, not framed (`framed_around`).
        openings = [o for o in model.openings if o.host_wall == wall.tag and framed_around(o)]
        heads = sorted(wall.base_ref_z_m + o.sill_m + o.height_m for o in openings)
        # No rough sill where none fits under the opening; a door's only where its threshold
        # stands above the framing base.
        sills = sorted(wall.base_ref_z_m + o.sill_m for o in openings
                       if (not o.is_door or o.sill_m > 1e-9)
                       and wall.base_ref_z_m + o.sill_m - plate_h
                       > wall.base_ref_z_m + plate_h + 1e-9)
        # A stool's flat 2x packer is cloned from the rough sill; it is not one.
        got_sills = sorted(m.z1_m for m in own if m.category == "sill"
                           and not m.child_key.startswith("buck-fur-"))
        got_heads = [m.z0_m for m in own
                     if m.category == "header" or m.child_key.startswith("roughhead-")]
        assert got_sills == pytest.approx(sills, abs=1e-9), \
            f"{wall.tag}: rough sill tops do not land on their openings' sill lines"
        for head in got_heads:
            assert any(head == pytest.approx(h, abs=1e-9) for h in heads), \
                f"{wall.tag}: a header's underside is on no opening's head line"


def test_a_screen_closes_every_rainscreen_base_and_nothing_else(model) -> None:
    """Derived from the wall stack, so no house authors one and no new wall misses one."""
    screens = {s.host_ref for s in model.solids if s.product == "BASE_SCREEN"}
    expected = {w.tag for w in model.walls if screens_rainscreen_base(model, w)}
    assert screens == expected
    for wall in model.walls:
        if not any(ly.function == "cladding" for ly in wall.depth_layers()):
            assert rainscreen_cavity_m(wall.depth_layers()) is None, wall.tag


def test_the_small_house_gives_the_zone_and_framing_rules_something_to_grade() -> None:
    """Both loops above pass on an empty list, so the house built for them must fill it."""
    model = invariant_model()
    assert {z.tag for z in model.floor_heat if len(z.zone) >= 3} == {"FH-W", "FH-E"}
    framed = [o for o in model.openings if framed_around(o)]
    assert len(framed) == 3
    for o in framed:
        wall = next(w for w in model.walls if w.tag == o.host_wall)
        head = wall.base_ref_z_m + o.sill_m + o.height_m
        assert any(m.z0_m == pytest.approx(head, abs=1e-9) for m in wall.members
                   if m.category == "header" or m.child_key.startswith("roughhead-")), o.tag
        if not o.is_door and o.sill_m > 0.0:
            assert any(m.category == "sill" for m in wall.members), o.tag


def test_the_small_house_is_screened_where_its_cavities_begin() -> None:
    """Which walls, stated by hand: the five furred ground walls, not the face-fastened east
    wall, not the partition, and no stacked wall except the one over the unfurred east."""
    model = invariant_model()
    assert {s.host_ref for s in model.solids if s.product == "BASE_SCREEN"} == {
        "W-S1-main", "W-S2-main", "W-N1-main", "W-N2-main", "W-W-main", "W-E-upper"}


@pytest.mark.parametrize(("tag", "cavity_in"), [("W-S1-main", 0.5), ("W-N1-main", 1.0)])
def test_a_screen_sits_in_the_cavity_it_closes_at_the_cladding_start(tag, cavity_in) -> None:
    """Depth is the wall's own vented depth (furring, plus any air gap behind it) and the
    seat is the wall base."""
    model = invariant_model()
    wall = model.wall(tag)
    screen, = [s for s in model.solids
               if s.host_ref == wall.tag and s.product == "BASE_SCREEN"]
    assert screen.z0_m == pytest.approx(wall.z0_m, abs=inch(0.01).meters)
    assert screen.z1_m - screen.z0_m == pytest.approx(inch(BUG_SCREEN_HEIGHT_IN).meters)
    run = cavity_base_run(model, wall)
    offsets = [x * run.outward[0] + y * run.outward[1] for x, y in screen.outline]
    assert max(offsets) - min(offsets) == pytest.approx(inch(cavity_in).meters, abs=1e-6)


def test_every_framed_member_reaches_ifc_with_geometry(model, tmp_path):
    """A member whose profile has a constant cross-section is a solid, never a bare identity.
    Only a plan-tapered winder tread has no swept section."""
    pytest.importorskip("ifcopenshell")
    import ifcopenshell.util.element

    from typehaus._meta import PSET_SOURCE
    from typehaus.emit.ifc import emit_ifc

    members = ifcopenshell.open(str(emit_ifc(model, tmp_path / "house.ifc"))).by_type("IfcMember")
    assert members
    bare = [m for m in members if m.Representation is None]
    psets = (ifcopenshell.util.element.get_psets(m, psets_only=True) for m in bare)
    unexplained = [p for p in (str(s.get(PSET_SOURCE, {}).get("profile", "")) for s in psets)
                   if p != "tapered tread"]
    assert not unexplained, unexplained[:10]
    assert len(bare) <= 0.01 * len(members)
