"""``WindowOperation`` is a closed vocabulary, and the catlin catalog respects it.

Windows carried a bare ``str`` operation with the vocabulary written out in a comment, so a
typo ("cassement") or a plausible-but-unmodeled value ("jalousie") authored in a house's
plan reached the plan symbol and the schedule unchallenged and simply drew nothing. Typing
the field turns that into a load error at authoring time — this test pins the guarantee, and
pins the split between a picture unit and an operable one of identical size, which is the
distinction that has no other representation in the model.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from typehaus import Window
from typehaus.model.enums import WindowOperation
from typehaus.model.types import WindowType
from typehaus.quantities import ft


# ``catlin_plan`` is conftest's session fixture; this module shadowed it with an
# identical module-scoped load.
@pytest.mark.catlin
def test_every_catlin_window_type_declares_a_modeled_operation(catlin_plan):
    window_types = catlin_plan.library.window_types
    assert window_types, "the catlin catalog must declare window types"
    for window_type in window_types:
        assert isinstance(window_type.operation, WindowOperation), (
            f"{window_type.tag} operation {window_type.operation!r} is not a modeled "
            "WindowOperation member"
        )


@pytest.mark.catlin
@pytest.mark.parametrize("fixed_tag, operable_tag", [
    ("WT-3660-FIX", "WT-3660"),
    ("WT-1424-FIX", "WT-1424"),
    ("WT-1424-FIX-T", "WT-1424-T"),
    # The operable 14x24s are the house's Max Light tilt-turns (2026-10-31).
    ("WT-1424-FIX", "WT-1424-TT"),
    ("WT-1424-FIX-T", "WT-1424-TT-T"),
    # The house's 27" family is 27 1/2" (jack to jack); the library's 27" casement presets
    # are catalog-only, so these pair with the house's own operable twins.
    ("WT-2736-FIX", "WT-2736-TT"),
    ("WT-2748-FIX-T", "WT-2748-TT-T"),
    ("WT-2748-FIX-T", "WT-2748-T"),
])
def test_catlin_carries_a_fixed_picture_unit_alongside_its_operable_twin(
    catlin_plan, fixed_tag, operable_tag,
):
    by_tag = {wt.tag: wt for wt in catlin_plan.library.window_types}
    fixed = by_tag[fixed_tag]
    operable = by_tag[operable_tag]
    assert fixed.operation is WindowOperation.FIXED
    assert operable.operation in (WindowOperation.CASEMENT, WindowOperation.AWNING,
                                  WindowOperation.TILT_TURN)
    # Same hole, same safety glass: the operation differs, which is exactly why the fixed unit
    # has to be its own type rather than a note on the casement. Performance and depth follow
    # the chosen product line (2026-10-21), which differs between the two.
    assert (fixed.width, fixed.height) == (operable.width, operable.height)
    assert fixed.tempered == operable.tempered


@pytest.mark.catlin
def test_every_catlin_window_in_use_names_a_product_and_its_nfrc_row(catlin_plan):
    window_types = {wt.tag: wt for wt in catlin_plan.library.window_types}
    products = {p.tag for p in catlin_plan.library.products}
    for window in (e for e in catlin_plan.all_elements() if isinstance(e, Window)):
        window_type = window_types[window.type_ref]
        assert window_type.product_ref in products, window.tag
        assert "NFRC " in (window_type.source or ""), window.tag


@pytest.mark.catlin
def test_catlin_picture_window_selection_preserves_the_operable_exceptions(catlin_plan):
    window_types = {
        window_type.tag: window_type for window_type in catlin_plan.library.window_types
    }
    windows = {
        element.tag: element for element in catlin_plan.all_elements()
        if isinstance(element, Window)
    }
    selected_picture_windows = {
        "WIN-S-STAIR-N": "WT-2748-FIX-T",
        "WIN-A-N1": "WT-2736-FIX",
        "WIN-A-S2": "WT-1424-FIX",
        "WIN-A-S3": "WT-1424-FIX",
        "WIN-M-BATH2": "WT-2736-FIX-T",
    }
    for tag, type_ref in selected_picture_windows.items():
        assert windows[tag].type_ref == type_ref, tag
        assert window_types[type_ref].operation is WindowOperation.FIXED, tag

    for window in windows.values():
        window_type = window_types[window.type_ref]
        if window_type.width.inches == 14 and window_type.height.inches == 24:
            expected_operation = (
                WindowOperation.TILT_TURN
                if window.tag in {"WIN-M-KITCH-N", "WIN-M-KIT-E", "WIN-M-BATH1-W"}
                else WindowOperation.FIXED
            )
            assert window_type.operation is expected_operation, window.tag

    # The mudroom was already fixed; the bedroom's larger north unit still opens.
    assert windows["WIN-M-MUD"].type_ref == "WT-1424-FIX"
    for tag in ("WIN-M-KITCH", "WIN-A-N2"):
        assert window_types[windows[tag].type_ref].operation is WindowOperation.TILT_TURN, tag
    for tag in ("WIN-S-HALL-N", "WIN-S-BED1", "WIN-S-BED2"):
        assert window_types[windows[tag].type_ref].operation is WindowOperation.TILT_TURN, tag


def test_window_operation_coerces_authored_strings_and_rejects_unmodeled_ones():
    # Plan source authors bare strings (and the value crosses model.json as one), so the
    # str mixin has to survive the round trip in both directions.
    coerced = WindowType(tag="WT-TEST", width=ft(3), height=ft(5), operation="awning")
    assert coerced.operation is WindowOperation.AWNING
    assert coerced.operation == "awning"
    # A window with no stated operation is a picture unit — the conservative default, since
    # it claims neither ventilation nor egress.
    assert WindowType(tag="WT-TEST", width=ft(3), height=ft(5)).operation is WindowOperation.FIXED
    with pytest.raises(ValidationError):
        WindowType(tag="WT-TEST", width=ft(3), height=ft(5), operation="jalousie")


# Every window a sleeping room relies on for R310 escape (notes/egress_window_review.md).
EGRESS_WINDOWS = (
    "WIN-M-BED-S1", "WIN-M-BED-S2", "WIN-S-BED1", "WIN-S-BED2", "WIN-S-BED3", "WIN-S-HALL-N",
    "WIN-S-SUITE1", "WIN-S-SUITE2", "WIN-A-S-JUL-W", "WIN-A-S-JUL-E",
)


@pytest.mark.catlin
def test_catlin_has_no_casements_and_the_escape_units_are_max_light(catlin_plan):
    # 2026-11-13: Andersen retired. A Drutex 27" tilt-turn nets ~18" clear; Max Light's 35 mm
    # faces net ~20.1" at 27 1/2" (estimated, fabricator's written figure pending).
    window_types = {wt.tag: wt for wt in catlin_plan.library.window_types}
    operations = {
        element.tag: window_types[element.type_ref].operation
        for element in catlin_plan.all_elements() if isinstance(element, Window)
    }
    assert not any(op is WindowOperation.CASEMENT for op in operations.values())
    assert sum(op is WindowOperation.TILT_TURN for op in operations.values()) == 24
    products = {e.tag: window_types[e.type_ref].product_ref
                for e in catlin_plan.all_elements() if isinstance(e, Window)}
    assert {products[tag] for tag in EGRESS_WINDOWS} == {"PROD-ALIPLAST-MAXLIGHT-TT"}
    assert not any(op is WindowOperation.AWNING for op in operations.values())


@pytest.mark.catlin
def test_every_catlin_product_window_authors_its_frame_face(catlin_plan):
    window_types = {wt.tag: wt for wt in catlin_plan.library.window_types}
    in_use = {e.type_ref for e in catlin_plan.all_elements() if isinstance(e, Window)}
    for tag in sorted(in_use):
        window_type = window_types[tag]
        if window_type.product_ref is None:
            continue
        assert window_type.frame_face_width is not None, tag
        # Andersen's exposed jamb allowance is 9/16"; the full extrusion is wider.
        assert 10 <= window_type.frame_face_width.meters * 1000 <= 150, tag
        sash = window_type.sash_face_width
        assert sash is not None and 0 <= sash.meters * 1000 <= 150, tag
        if window_type.operation is WindowOperation.FIXED:
            assert sash.meters == 0, f"{tag}: a fixed-in-frame unit has no sash"


def test_r310_grades_the_authored_net_clear_opening_not_the_rough_opening():
    from types import SimpleNamespace

    from typehaus.checks.code.mn_residential.egress import _meets_r310_2_1
    from typehaus.quantities import inch

    # A 27x48 rough opening clears R310 on its nominal size; its sash may not.
    opening = SimpleNamespace(width_m=inch(27).meters, height_m=inch(48).meters,
                              sill_m=inch(30).meters)
    assert _meets_r310_2_1(opening, grade_floor=False)
    euro = WindowType(tag="WT-TEST", width=inch(27), height=inch(48), operation="tilt_turn",
                      net_clear_width=inch(17.875), net_clear_height=inch(38.875))
    assert not _meets_r310_2_1(opening, grade_floor=False, window_type=euro)
    # Andersen 400's published opening at the same hole (notes §7): 20.69 x 42.65, 6.13 sf.
    us = euro.model_copy(update={"operation": "casement", "net_clear_width": inch(20.69),
                                 "net_clear_height": inch(42.65)})
    assert _meets_r310_2_1(opening, grade_floor=False, window_type=us)
    # Unauthored falls back to nominal.
    assert _meets_r310_2_1(opening, grade_floor=False,
                           window_type=euro.model_copy(update={"net_clear_width": None,
                                                               "net_clear_height": None}))


@pytest.mark.catlin
def test_catlin_escape_windows_are_graded_on_the_flashed_frame(catlin_model_ro):
    from typehaus.checks.code.mn_residential.egress import (
        _meets_r310_2_1,
        _net_clear_dimensions_m,
    )
    from typehaus.resolve.model_window_seat import window_frame_dimensions

    window_types = {wt.tag: wt for wt in catlin_model_ro.plan.library.window_types}
    windows = {e.tag: e for e in catlin_model_ro.openings}
    # Max Light units follow the flashed opening; clear = unit - 154 mm W, - 100 mm H (ESTIMATED,
    # notes/egress_window_review.md). Replace with the fabricator's written figures.
    expected = {"WT-2748": (26.21, 46.805, 20.147, 42.868),
                "WT-2748-T": (26.21, 46.805, 20.147, 42.868),
                "WT-2754": (26.21, 52.805, 20.147, 48.868),
                "WT-3048": (28.71, 46.805, 22.647, 42.868)}
    for tag in EGRESS_WINDOWS:
        opening = windows[tag]
        window_type = window_types[opening.type_ref]
        unit_w, unit_h, clear_w, clear_h = expected[opening.type_ref]
        frame = window_frame_dimensions(opening)
        assert (frame[0] / .0254, frame[1] / .0254) == pytest.approx((unit_w, unit_h),
                                                                      abs=1e-3), tag
        width, height = _net_clear_dimensions_m(opening, window_type)
        assert (width / .0254, height / .0254) == pytest.approx((clear_w, clear_h),
                                                                abs=1e-3), tag
        assert _meets_r310_2_1(opening, grade_floor=False, window_type=window_type), tag


def test_selected_product_cannot_claim_rough_opening_as_net_clear():
    from types import SimpleNamespace

    from typehaus.checks.code.mn_residential.egress import _meets_r310_2_1

    opening = SimpleNamespace(width_m=ft(3).meters, height_m=ft(5).meters, sill_m=ft(2).meters)
    product = WindowType(tag="WT", width=ft(3), height=ft(5), product_ref="P")
    assert not _meets_r310_2_1(opening, grade_floor=False, window_type=product)


@pytest.mark.parametrize("update", [
    {"net_clear_width": ft(2), "net_clear_width_deduction": ft(1)},
    {"net_clear_height_deduction": ft(-1)},
])
def test_clear_opening_formula_rejects_ambiguous_or_negative_dimensions(update):
    with pytest.raises(ValidationError):
        WindowType(tag="WT", width=ft(3), height=ft(5), **update)


def test_tilt_turn_coerces_from_authored_source():
    # The vocabulary's only dual-axis entry: an authored "tilt_turn" must coerce to it.
    unit = WindowType(tag="WT-TEST", width=ft(2, 8), height=ft(6, 4), operation="tilt_turn")
    assert unit.operation is WindowOperation.TILT_TURN
    assert unit.operation == "tilt_turn"


def test_an_estimated_clear_opening_can_fail_an_escape_window_and_never_passes_one():
    from typehaus.checks.code.mn_residential.egress_openings import (
        ESTIMATED,
        EscapeOpening,
        shortfalls,
    )

    inch = 0.0254
    assert shortfalls(20 * inch, 41.1 * inch, 5.7) == ()
    assert shortfalls(19.5 * inch, 41 * inch, 5.7) == ('20" wide', "5.7 SF")
    assert not EscapeOpening("W1", "BED", (1.0, 1.0), ESTIMATED).good
    assert EscapeOpening("W1", "BED", (1.0, 1.0)).good
