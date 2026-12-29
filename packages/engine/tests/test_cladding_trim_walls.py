"""Wall base, door, screen-end and small-opening trim: the inventory the note works by hand."""

from collections import Counter
from copy import copy
from dataclasses import replace

import pytest

from typehaus.quantities import M_PER_IN, inch
from typehaus.resolve.cladding_trim.members import split_stock_run
from typehaus.takeoff.cladding_trim import cladding_trim_takeoff


def _pieces(model):
    return [s for s in model.solids if s.category == "cladding_trim"]


def test_trim_inventory_by_profile(catlin_model_ro):
    counts = Counter(s.product for s in _pieces(catlin_model_ro))
    assert counts == {
        # AO-M-ERV-OA's two jambs moved from the BBD75 north wall to the PBR west wall
        # (2026-11-27): 36/46 before.
        "PBR_WINDOW_JAMB": 38, "WINDOW_JAMB_CUSTOM": 44, "WINDOW_SILL_CUSTOM": 41,
        "OPENING_HEAD": 41,  # the south gable flankers are variant-only (2026-12-28)
        "PBR_BASE": 11, "BBD_BASE": 10, "CORRUGATED_BASE": 12,
        "BBD_TRANSITION": 8,  # 10 until TR-SG-BAND took the balcony (2026-11-19)
        "BBD_PANEL_STARTER": 6, "CORRUGATED_JAMB": 8,
        "DOOR_HEAD_CUSTOM": 7,  # D-B-SUNKEN's head-only kit since 2026-11-24 (no jambs)
        "WIDE_OUTSIDE_CORNER": 8, "CORRUGATED_OUTSIDE_CORNER": 4,
        "BBD_C_CLOSURE": 12,  # three sticks under each mixed corner's BBD75 leg
        # Main's 21/14 plus the court's LP walls: W-B-S2-FR one, W-B-S3-FR split at D-B-SUNKEN.
        "RAINSCREEN_BASE_Z": 24, "EPDM_BASE_ISOLATION": 17,
        "OPENING_HEAD_DRIP_FLASHING": 1,  # WIN-B-SAUNA
        "OPENING_HEAD_CAP": 37,
        # 6411499: the four gable corner stubs inside the eave skins are gone.
        # Sill to Soffit: 6 until the garage rakes took it too (decision #143).
        "6460800": 9, "6411499": 6, "CORRUGATED_SILL_TO_SOFFIT": 10,
        "corrugated-outside-closure": 6,
        # The court face's vertical panel joints (decision #146): the battens stop at the
        # hosted head/sill trims, so none over the door head at s 144.
        "LP_440_BATTEN_3_5": 2,  # centred: s 26 and 74 (court_face_lp_panel.md §2)
    }


def test_base_run_splits_at_stock_with_a_lap():
    # W-M-W4: a 164.8 in run takes one 122 in stick and a second to cover the 2 in lap.
    assert len(split_stock_run(164.8, (122.0,), 2.0)) == 2


def test_screen_ends_close_both_edges_of_the_screen_and_its_skirt(catlin_model_ro):
    ends = {s.tag: s for s in _pieces(catlin_model_ro) if "-END-" in s.tag}
    assert sorted(ends) == [
        "TRIM-W-BW-SCREEN-END-HI-1", "TRIM-W-BW-SCREEN-END-LO-1",
        "TRIM-W-BW-SCREEN-SKIRT-END-HI-1", "TRIM-W-BW-SCREEN-SKIRT-END-LO-1"]
    assert ends["TRIM-W-BW-SCREEN-END-HI-1"].trim_length_m / M_PER_IN == pytest.approx(48.9, 0.01)


def test_catalog_door_takes_the_kit_jambs_and_head(catlin_model_ro):
    pieces = _pieces(catlin_model_ro)
    deck = [s for s in pieces if s.host_ref == "D-S-BALCONY"]
    assert sorted(s.product for s in deck) == [
        "BBD_PANEL_STARTER", "BBD_PANEL_STARTER", "DOOR_HEAD_CUSTOM"]
    bands = [s for s in pieces if s.product == "BBD_TRANSITION"]
    assert bands and all(s.z0_m / M_PER_IN < 125.5 < s.z1_m / M_PER_IN for s in bands)


def test_a_head_only_kit_trims_the_court_door_head_alone(catlin_model_ro):
    # The LP court face butts the casing with a sealed gap: its kit names a door head and no
    # door jamb, so D-B-SUNKEN takes the custom head and nothing on its jambs.
    court = [s for s in _pieces(catlin_model_ro) if s.host_ref == "D-B-SUNKEN"]
    assert [s.product for s in court] == ["DOOR_HEAD_CUSTOM"]
    assert not any("-TRIM-JAMB-" in s.tag for s in court)


def test_penetrations_under_six_inches_take_no_trim(catlin_model_ro):
    hosts = {s.host_ref for s in _pieces(catlin_model_ro)}
    assert {"AO-M-ERV-OA", "AO-S-ERV-EA"} <= hosts
    assert not hosts & {"AO-M-FIRE-NICHE", "AO-M-PORCH-HYD", "AO-S-BALCONY-HYD"}


def test_interior_fireplace_niche_has_no_exterior_trim_or_trim_findings(catlin_model_ro):
    from typehaus.checks.integrity.cladding_trim_coverage import _window_like
    from typehaus.checks.integrity.cladding_trim_fit import _opening_runs, _site_brake
    from typehaus.checks.registry import CheckContext

    model = catlin_model_ro
    niche = "AO-M-FIRE-NICHE"
    assert not any(s.host_ref == niche and s.category in {"cladding_trim", "opening_flashing"}
                   for s in model.solids)
    assert not any(niche in tag for row in cladding_trim_takeoff(model) for tag in row["tags"])
    ctx = CheckContext(plan=model.plan, model=model, preferences=None, profile=None)
    pieces = _pieces(model)
    findings = [*_window_like(ctx, pieces), *_opening_runs(ctx, pieces), *_site_brake(ctx, pieces)]
    assert not any(niche in f.element_tags for f in findings)

    missing_erv_trim = [piece for piece in pieces if piece.host_ref != "AO-M-ERV-OA"]
    assert any(f.result.name == "FAIL" and "AO-M-ERV-OA" in f.element_tags
               for f in _window_like(ctx, missing_erv_trim))


def test_roof_edges_bill_as_image_ii_pieces(catlin_model_ro):
    rows = {r["part"]: r for r in cladding_trim_takeoff(catlin_model_ro) if r["kind"] == "roof"}
    assert rows["52124XX"]["count"] == 16        # extended eave: six eave runs, three roofs
    assert rows["52131XX"]["count"] == 8         # the 7 in cover: house, canopy and garage
    # Every exposed rake: the house's four runs, the garage's north gable and the canopy's
    # south gable. The garage south and canopy north are one plane (abutted_run_keys), no piece.
    # Billed along the slope: a 6:12 house rake is 246" + its foot, three 10'-2" sticks.
    assert rows["52126XX"]["count"] == 20
    assert rows["52132XX"]["count"] == 20        # one rake cleat per rake stick
    assert rows["5806199"]["count"] == 44        # flat cleats on barge boards only (the fascias)
    assert "IMAGE_II_RAKE_4IN_CUSTOM" not in rows  # the house rake is the stock 2-5/8 in leg


def test_garage_vented_peak_bills_the_cover_vent_and_clips(catlin_model_ro):
    garage = [r for r in cladding_trim_takeoff(catlin_model_ro)
              if "RF-GARAGE:ridge-vent-cap" in r["tags"]]
    by_part = {r["part"]: r for r in garage}
    assert "52131XX" in by_part                  # the canopy's 7 in cover, run on across
    # Profile Vent on both slopes; 2 clips per 16 in panel per slope, 2 screws each.
    assert by_part["6441899"]["length_ft"] == pytest.approx(2 * 25.41, abs=0.02)
    clips = by_part["6540000"]["count"]
    assert clips == 2 * 2 * 20 and by_part["8215100"]["count"] == 2 * clips
    assert "RF-GARAGE:ridge-vent-cap" in by_part["trim-pop-rivet"]["tags"]
    assert "58603XX" not in by_part, "the vented peak takes no Z-closure"


def test_wall_top_edges_use_developed_length_without_stacked_duplicates(catlin_model_ro):
    from typehaus.resolve.cladding_trim.wall_tops import exposed_wall_top_edges

    totals = Counter()
    for edge in exposed_wall_top_edges(catlin_model_ro):
        totals[edge.product] += edge.length_m / 0.3048
    assert totals["6460800"] == pytest.approx(74.25, abs=0.02)
    assert totals["6411499"] == pytest.approx(82.7345, abs=0.02)
    # 48.29 eaves + W-G-N's two raked runs (decision #143).
    assert totals["CORRUGATED_SILL_TO_SOFFIT"] == pytest.approx(73.7436, abs=0.02)
    # The four gable rakes start at the plate now (#108), not a 3 1/2" heel band above it.
    assert totals["corrugated-outside-closure"] == pytest.approx(99.189, abs=0.02)


def test_garage_soffit_trim_meets_the_soffit_not_the_higher_panel_top(catlin_model_ro):
    from typehaus.checks.integrity.cladding_trim_fit import _soffit_panel_joint
    from typehaus.checks.registry import CheckContext
    from typehaus.resolve.cladding_trim.wall_tops import exposed_wall_top_edges

    edges = exposed_wall_top_edges(catlin_model_ro)
    sill = next(e for e in edges if e.wall.tag == "W-G-W"
                and e.product == "CORRUGATED_SILL_TO_SOFFIT")
    top = next(e for e in edges if e.wall.tag == "W-G-W"
               and e.product == "corrugated-outside-closure")
    # The soffit is 3.27" lower since the heel is read at the outside face of bearing (#108);
    # with a standard heel there is no heel band, so the panel tops out at the plate and its
    # 3/4" closure sits on it (edge at its top, 88.75).
    # 1/16" higher since the plate moved 3/16" out behind the 7/16" ZIP (2026-11-18): 4:12.
    assert sill.z_start / M_PER_IN == pytest.approx(80.960, abs=0.01)
    assert top.z_start / M_PER_IN == pytest.approx(88.75, abs=0.01)
    # The rake soffit's wall edge takes the receiver too, raked with it.
    rakes = [e for e in edges if e.wall.tag == "W-G-N"
             and e.product == "CORRUGATED_SILL_TO_SOFFIT"]
    assert len(rakes) == 2 and all(abs(e.z_end - e.z_start) > 0.5 for e in rakes)
    ctx = CheckContext(plan=catlin_model_ro.plan, model=catlin_model_ro,
                       preferences=None, profile=None)
    assert any(f.result.name == "UNKNOWN" for f in _soffit_panel_joint(ctx))


@pytest.mark.parametrize("product", ["6460800", "6411499", "CORRUGATED_SILL_TO_SOFFIT"])
def test_wall_top_check_detects_missing_or_displaced_termination(catlin_model_ro, product):
    from typehaus.checks.integrity.cladding_trim_coverage import _wall_tops
    from typehaus.checks.registry import CheckContext

    model = copy(catlin_model_ro)
    piece = next(s for s in model.solids if s.product == product)
    # Remove a whole run, including every stock piece at that wall.
    model.solids = [s for s in model.solids if not (s.host_ref == piece.host_ref
                                                     and s.product == product)]
    ctx = CheckContext(plan=model.plan, model=model, preferences=None, profile=None)
    assert any(f.result.name == "FAIL" for f in _wall_tops(ctx, model.solids))

    shifted = replace(piece, body_mesh=replace(
        piece.body_mesh, positions=tuple((x, y, z + inch(6).meters)
                                         for x, y, z in piece.body_mesh.positions)))
    model.solids = [s for s in catlin_model_ro.solids if s is not piece] + [shifted]
    assert any(f.result.name == "FAIL" and piece.host_ref in f.message
               for f in _wall_tops(ctx, model.solids))


def test_wall_top_check_does_not_hide_a_missing_kit_mapping(catlin_model_ro):
    from typehaus.checks.integrity.cladding_trim_coverage import _wall_tops
    from typehaus.checks.registry import CheckContext
    from typehaus.model.cladding_trim import TrimCondition

    model = copy(catlin_model_ro)
    materials = tuple(
        material.model_copy(update={"trim_kit": {
            key: value for key, value in material.trim_kit.items()
            if key != TrimCondition.EAVE_TOP}})
        if material.tag == "pbr-panel-24" else material
        for material in model.plan.library.materials)
    library = model.plan.library.model_copy(update={"materials": materials})
    model.plan = model.plan.model_copy(update={"library": library})
    ctx = CheckContext(plan=model.plan, model=model, preferences=None, profile=None)
    assert any(f.result.name == "FAIL" and "W-S-E" in f.message
               for f in _wall_tops(ctx, model.solids))


def test_the_coverage_check_holds_no_supplier_question(catlin_check_report):
    from typehaus.findings import Result

    report = catlin_check_report()
    assert not [f for f in report.findings if f.check_id == "integrity.cladding_trim_coverage"
                and f.result is Result.UNKNOWN]
