"""Drywall accessories off catlin's DrywallStandard (decision #103)."""

import copy
import dataclasses

import numpy as np
import pytest
from shapely.geometry import LineString, Polygon

from typehaus.resolve.drywall_led import drywall_standard, host_shadow_gap_runs

_IN = 0.0254
_COVES = {"LR-M-LIVING-W", "LR-M-LIVING-E", "LR-M-DINING-W", "LR-M-DINING-E",
          "LR-M-BATH2-TUB-CLG", "LR-S-HALL-GAP", "LR-S-HALL-GAP2"}


def test_the_coves_are_shadow_gaps_cut_from_their_host(catlin_model_ro):
    model = catlin_model_ro
    gaps = {run.tag: run for run in model.light_runs if run.profile == "shadow_gap"}
    assert set(gaps) == _COVES
    soffits = {soffit.tag: soffit for soffit in model.soffits}
    for run in gaps.values():
        # The 5/8" Z bead rises no further than the 5/8" board it sits in.
        assert run.aperture_m / _IN == pytest.approx(0.625)
        assert -min(d for _key, quad in run.section for _a, d in quad) / _IN == pytest.approx(
            0.625)
        slot = LineString(run.path).buffer(run.aperture_m / 2.0 - 1e-4, cap_style=2,
                                           join_style=2)
        if run.host_ref in soffits:
            boards = [Polygon(p.prism.ring, p.prism.voids)
                      for p in soffits[run.host_ref].finish_panels
                      if p.key.startswith("underside")]
            assert abs(run.z_m - soffits[run.host_ref].z0_m) < 1e-9
        else:
            boards = [Polygon(s.outline) for s in model.solids
                      if s.category == "ceiling" and s.uid.startswith(run.host_ref)]
        assert boards and sum(board.intersection(slot).area for board in boards) < 1e-9
        # The profile's record bills the run's own length.
        assert sum(t.length_m for t in model.drywall_trims
                   if t.kind == "led_profile" and run.tag in t.tags) == pytest.approx(
            run.length_m)


def test_trimless_door_bead_and_living_corner_by_hand(catlin_model_ro):
    model = catlin_model_ro
    # D-M-BED2's RO is 34.236" x 82.512" off the seat: 2 x 82.512 + 34.236 = 199.26" a face.
    bead = [t for t in model.drywall_trims if t.kind == "door_l_bead" and "D-M-BED2" in t.tags]
    assert len(bead) == 2
    assert sum(t.length_m for t in bead) / _IN == pytest.approx(2 * 199.26, abs=0.02)
    # RM-M-LIVING's outside corners run its plank top (+3/4" + 7 mm, decision #112) to the 5/8"
    # ceiling face at 9'-1/8" less 1/2" RC less 5/8" = 107": 105.9744".
    corners = [t for t in model.drywall_trims
               if t.kind == "outside_corner" and "RM-M-LIVING" in t.tags]  # not wall ends
    assert corners and all(t.length_m / _IN == pytest.approx(107.0 - (0.75 + 7 / 25.4), abs=1e-3)
                           for t in corners)


def test_a_cove_moves_onto_its_reveal_and_one_out_of_reach_is_an_error(catlin_model_ro):
    standard, findings = drywall_standard(catlin_model_ro.plan)
    assert standard is not None and not findings
    resolved = next(r for r in catlin_model_ro.light_runs if r.tag == "LR-M-LIVING-W")

    def host(shift_in):
        model = copy.copy(catlin_model_ro)
        model.solids = list(catlin_model_ro.solids)
        model.light_runs = [
            dataclasses.replace(run, profile="surface", section=(),
                                path=[(x + shift_in * _IN, y) for x, y in run.path])
            if run.tag == "LR-M-LIVING-W" else run
            for run in catlin_model_ro.light_runs]
        return model, host_shadow_gap_runs(model, standard)

    # 2" off the reveal, within the 4" reach: back onto its centre, 5/16" off the wall.
    model, found = host(2)
    moved = next(r for r in model.light_runs if r.tag == "LR-M-LIVING-W")
    assert not found and np.asarray(moved.path) == pytest.approx(np.asarray(resolved.path))
    model, found = host(6)
    assert [(f.check_id, f.element_tags) for f in found] == [
        ("integrity.light_run_host", ("LR-M-LIVING-W",))]
    assert "6.31\"" in found[0].message


def test_jbead_stops_with_the_bare_face_and_slivers_are_not_corners(catlin_solar_model_ro):
    trims = catlin_solar_model_ro.drywall_trims
    # W-M-STRW's mudroom face is open bays to 7'-0" over a +1.02559" floor: the two vertical
    # J-beads stop there; the board above is a horizontal one.
    vertical = sorted(t.length_m / _IN for t in trims
                      if t.kind == "termination" and t.room == "RM-M-MUDROOM")[:2]
    assert vertical == pytest.approx([84 - 1.0255906] * 2, abs=1e-3)
    # A clear face's ~1" mitre sliver (the closet's SW corner, the attic's building corners)
    # is an inside corner.
    rooms = {t.room for t in trims if t.kind == "outside_corner" and len(t.tags) == 1}
    assert not rooms & {"RM-S-NCLOSET", "RM-B-ESS", "RM-A-POCKET"}
    # RM-S-SUITEBATH's two are real since 2026-11-28: W-S-STE's free end (the tub's west
    # stub), one bead each side, over its full 106.63" (`ResolvedModel.wall_ends`).
    suite = [t for t in trims if t.kind == "outside_corner" and t.room == "RM-S-SUITEBATH"]
    assert [t.tags for t in suite] == [("W-S-STE",)] * 2
    assert [t.length_m / _IN for t in suite] == pytest.approx([106.63] * 2, abs=0.01)


def test_a_tile_end_reveal_stops_at_what_covers_the_board(catlin_model_ro):
    # WP-M-BATH2-SURR's north end meets W-M-TUBDK-S, the deck and the 6" splash: its reveal
    # runs from the splash top (28 3/4") to the panel top (102 1/4"). The free west end
    # starts on the pan (+6 1/4"). The TK-105 cap over the top edge takes no reveal under
    # it; the reveal runs along the cap's top and down its two free 3 7/8" ends.
    trims = catlin_model_ro.drywall_trims
    ends = sorted(t.length_m / _IN for t in trims
                  if t.kind == "tile_reveal" and "WP-M-BATH2-SURR" in t.tags)
    assert ends == pytest.approx([102.25 - 28.75, 102.25 - 6.25], abs=1e-3)
    cap = sorted(t.length_m / _IN for t in trims
                 if t.kind == "tile_reveal" and "WP-M-BATH2-SURR-CAP" in t.tags)
    assert cap == pytest.approx([3.875, 3.875, 36.0, 36.0], abs=1e-3)


def test_a_j_bead_is_picked_by_the_board_it_stops(catlin_solar_model_ro):
    # A 1/2" J does not seat on 5/8" board (review I4-003): the ESS closet's Type X keeps the
    # 5/8" bead, the 1/2" walls take M401-10.
    beads = {}
    for trim in catlin_solar_model_ro.drywall_trims:
        if trim.kind == "termination":
            beads.setdefault(trim.material_ref, set()).add(trim.room)
    assert set(beads) == {"dw-j-bead-metal", "dw-j-bead-metal-half"}
    assert "RM-B-ESS" in beads["dw-j-bead-metal"] - beads["dw-j-bead-metal-half"]
    assert "RM-M-MUDROOM" in beads["dw-j-bead-metal-half"] - beads["dw-j-bead-metal"]


def test_a_dropped_ceiling_lowers_the_clear_head(catlin_model_ro):
    # The sauna's furred T&G hangs below the joists (review I4-007): R305 reads its face.
    from typehaus.resolve.room_floor import room_finished_floor_elevation

    room = next(r for r in catlin_model_ro.rooms if r.tag == "RM-B-SAUNA")
    ceiling = min(c.z0_m for c in catlin_model_ro.ceilings if c.room_ref == room.tag)
    floor = room_finished_floor_elevation(catlin_model_ro, room)
    assert room.clear_height_m == pytest.approx(ceiling - floor, abs=1e-9)
    assert room.clear_height_m / _IN == pytest.approx(84.0625, abs=0.01)  # off the dish's rim


def test_a_brick_reveal_has_no_gypsum_face_and_takes_no_bead(catlin_brick_model_ro):
    # Variant court-face-brick: the reveal AO-B-BRICK-DOOR is masonry, with no gypsum face.
    assert not any("AO-B-BRICK-DOOR" in t.tags for t in catlin_brick_model_ro.drywall_trims)


def test_a_leafless_passage_is_wrapped_with_corner_bead_on_both_faces(catlin_model_ro):
    # D-S-STUDY2 is a 30" x 80" RO with oak (+1 1/2") both sides: 2 x 78.5 + 30 = 187" of bead
    # a face, no floor run. Each face bills half the 3 1/2" stud's return.
    from typehaus.takeoff.passage_wraps import passage_return_finish_rows

    trims = catlin_model_ro.drywall_trims
    study = [t for t in trims if "D-S-STUDY2" in t.tags]
    assert {t.room for t in study} == {"RM-S-HALL", "RM-S-STUDY2"}
    assert all(t.kind == "outside_corner" and t.length_m / _IN == pytest.approx(187.0, abs=1e-3)
               for t in study)
    for tag in ("D-B-GYM", "O-S-VANITY"):
        assert sum(tag in t.tags for t in trims) == 2
    rows = {r["material"]: r["net_area_sqft"] for r in passage_return_finish_rows(catlin_model_ro)}
    assert rows["gwb-mr"] == pytest.approx(round((2 * 78.5 + 32.0) * 1.75 / 144, 1))
    # The wrap is a record now, with its board and paint drawn on the opening.
    assert {w.room for w in catlin_model_ro.passage_wraps if w.opening == "D-S-STUDY2"} \
        == {"RM-S-HALL", "RM-S-STUDY2"}
    drawn = {s.tag for s in catlin_model_ro.solids if s.host_ref == "D-S-STUDY2"
             and s.category == "passage_return"}
    assert {"D-S-STUDY2-wrap-a-head", "D-S-STUDY2-wrap-a-paint-jamb-left"} <= drawn


def test_a_pass_through_off_the_floor_returns_across_its_sill(_catlin_resolved):
    """D-S-STUDY2 lifted to a 30" x 23.62" pass-through at 0.9 m: jambs, head and a sill
    return on each face, 2 x 23.62 + 2 x 30 = 107.24" of bead a face."""
    from typehaus.resolve.drywall_trims import resolve_drywall_trims

    model = _catlin_resolved.copy()  # its own: the pass edits the walls too
    model.passage_wraps = []
    model.openings = [dataclasses.replace(o, sill_m=0.9, height_m=0.6)
                      if o.tag == "D-S-STUDY2" else o for o in model.openings]
    resolve_drywall_trims(model.plan, model)
    wraps = [w for w in model.passage_wraps if w.opening == "D-S-STUDY2"]
    assert len(wraps) == 2 and all(w.sill and w.head and w.jambs == 2 for w in wraps)
    assert all(w.bead_length_m / _IN == pytest.approx(107.24, abs=0.01) for w in wraps)
    sills = [s for s in model.solids if s.tag.endswith("-sill") and s.host_ref == "D-S-STUDY2"]
    assert len(sills) == 4  # board and paint, each face


def test_a_house_with_no_standard_still_wraps_its_passages_and_wall_ends(starter_dir):
    from typehaus.model.drywall import DEFAULT_DRYWALL_STANDARD, DrywallStandard
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    plan = load_plan(starter_dir).plan
    assert not [el for el in plan.all_elements() if isinstance(el, DrywallStandard)]
    # The default's beads are all catalog rows.
    assert set(DEFAULT_DRYWALL_STANDARD.material_refs()) <= {m.tag for m in plan.library.materials}
    model, _findings = resolve(plan)
    passages = {o.tag for o in model.openings if o.is_leafless_through}
    faces = [(w.opening, w.jambs, w.head) for w in model.passage_wraps]
    assert passages and sorted(faces) == sorted((tag, 2, True) for tag in passages for _ in "ab")
    # The free ends either side of the main stair's foot.
    assert {"N-C4", "N-ST2"} <= {end.node for end in model.wall_ends}
