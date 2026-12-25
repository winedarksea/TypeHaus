"""Detail cross-references: the callout and the title bubble.

A set with 76 detail sheets and no reference to any of them is a set of unrelated
drawings, which is what this one was. The cross-reference is a matched pair and both
halves have to exist: a callout on the drawing where the condition IS, saying which sheet
draws it, and a number on the detail sheet itself so a reader holding that sheet can say
which one it is.
"""

from __future__ import annotations

import math

import pytest
from typehaus.emit.draw.callouts import (
    CALLOUT_LAYER,
    DERIVED_SERIES,
    FIRST_DETAIL_SHEET,
    detail_sheet_numbers,
    sheet_sort_key,
)
from typehaus.emit.draw.scene import Polyline, Text
from typehaus.emit.draw.section import build_center_section


@pytest.mark.slow
def test_the_two_numberings_agree(catlin_model_ro, catlin_sheet_index):
    """The load-bearing assertion in this module.

    ``callouts.detail_sheet_numbers`` cannot import ``build_sheet_index`` — ``sheets``
    imports every scene builder, so a scene builder importing it back is a cycle — so the
    mapping is DERIVED TWICE from the same input. This is what stops the two drifting: a
    callout naming a sheet the set does not emit is worse than no callout.
    """
    from typehaus.emit.draw.callouts import MOST_CELLS, detail_pages, detail_sheets

    index = [s.number for s in catlin_sheet_index(sets="full")
             if s.number.startswith(f"A-{FIRST_DETAIL_SHEET // 100}")]
    # A derived detail is cell 3 of sheet A-581 ("A-581.3"): its sheet is what the set emits.
    sheets = [number.partition(".")[0] for number, _item in detail_sheets(catlin_model_ro)]
    assert list(dict.fromkeys(sheets)) == index
    assert all(n.partition(".")[0] in index for n in detail_sheet_numbers(catlin_model_ro).values())
    # Six joints a sheet, and a third row for a window's level cut or a typical strap.
    assert all(0 < len(page.cells) <= MOST_CELLS for page in detail_pages(catlin_model_ro))


def test_details_number_by_family_with_headroom(catlin_model_ro):
    """Every condition kind has its own series, so the block cannot fill again (it did at
    A-599 when every detail took a whole number)."""
    from typehaus.model.enums import ConditionKind

    assert set(DERIVED_SERIES) == set(ConditionKind)
    numbers = list(detail_sheet_numbers(catlin_model_ro).values())
    assert all(n.startswith("A-5") for n in numbers)
    assert numbers == sorted(numbers, key=sheet_sort_key)


@pytest.mark.slow
def test_a_detail_keeps_its_number_in_both_sets(catlin_sheet_index):
    """Every detail is numbered before the set filter, so the permit set drops sheets
    without renumbering the ones it keeps. A callout pointing at A-541.4 must not move
    because an unstarred sheet ahead of it was filtered out."""
    full = {s.number: s.title for s in catlin_sheet_index(sets="full")}
    for sheet in catlin_sheet_index(sets="permit"):
        assert full[sheet.number] == sheet.title


def test_the_section_calls_out_the_details_it_passes_through(catlin_model_ro,
                                                            catlin_sheet_index):
    scene = build_center_section(catlin_model_ro)
    texts = [n.content for n in scene.nodes
             if isinstance(n, Text) and n.layer == CALLOUT_LAYER]
    pairs = list(zip(texts[::2], texts[1::2]))  # (number, sheet) per bubble
    assert pairs, "the building section references no detail at all"
    emitted = {s.number for s in catlin_sheet_index()}
    # "1 over A-501" is sheet A-501; "4 over A-540" is series member A-540.4.
    dangling = [p for p in pairs if len({p[1], f"{p[1]}.{p[0]}"} & emitted) != 1]
    assert not dangling, f"callouts point at sheets that do not exist: {dangling}"


def test_a_detail_names_every_drawing_that_calls_it(catlin_model_ro, catlin_sheet_index):
    """The foundation plan's bubbles count, and a second section is not dropped."""
    from typehaus.emit.draw.section_callouts import called_from

    catlin_sheet_index()
    calls = called_from(catlin_model_ro)
    assert any(k.startswith("detail.wall_foundation:") and "S-100" in v for k, v in calls.items())
    assert any(v.count("A-30") > 1 for v in calls.values())
    heads = [v for k, v in calls.items() if k.endswith(".head")]
    assert any("A-602" in v for v in heads)  # a window row cites its head, a door's does not
    assert any("A-601" in v for v in calls.values()) and not any("A-601" in v for v in heads)


def test_a_callout_is_a_polyline_and_never_a_symbol(catlin_model_ro):
    """``plan_marks`` documents why: both writers dispatch Symbol off a closed vocabulary
    and an unlisted name falls through and renders as a window glass bar."""
    scene = build_center_section(catlin_model_ro)
    on_layer = [n for n in scene.nodes if getattr(n, "layer", "") == CALLOUT_LAYER]
    assert on_layer
    assert all(isinstance(n, (Polyline, Text)) for n in on_layer)


def test_callouts_do_not_overprint_each_other(catlin_model_ro):
    from typehaus.emit.draw.callouts import bubble_radius_in

    scene = build_center_section(catlin_model_ro)
    scale = scene.frame.scale if scene.frame is not None else None
    sheets = [n.content for n in scene.nodes
              if isinstance(n, Text) and n.layer == CALLOUT_LAYER and n.content.startswith("A-")]
    apart = 2 * max(bubble_radius_in(scale, sheet) for sheet in sheets)
    centres = [n.anchor for n in scene.nodes
               if isinstance(n, Text) and n.layer == CALLOUT_LAYER
               and n.content.startswith("A-")]
    # A series member reads "4 over A-540" for A-540.4, so the bubble stays five wide.
    assert all(len(n.content) <= 5 for n in scene.nodes
               if isinstance(n, Text) and n.layer == CALLOUT_LAYER)
    for i, a in enumerate(centres):
        for b in centres[i + 1:]:
            assert math.dist(a, b) >= apart - 1e-6


def test_every_detail_sheet_says_which_sheet_it_is(catlin_model_ro):
    """The other half of the pair, read off a real detail scene."""
    from typehaus.emit.draw.details import build_detail, derive_detail_slices

    numbers = detail_sheet_numbers(catlin_model_ro)
    derived = next(d for d in derive_detail_slices(catlin_model_ro)
                   if d.key == "wall_roof:EXT_2X6|ROOF")
    scene, _ = build_detail(catlin_model_ro, derived)
    printed = {n.content for n in scene.nodes if isinstance(n, Text)}
    sheet, _, bubble = numbers[derived.key].partition(".")
    assert f"DETAIL {bubble}/{sheet}" in printed


def test_a_repeated_detail_is_drawn_once_and_still_cited(starter_dir):
    """Two walls whose joint is one drawing share a cell; a callout at either finds it."""
    from typehaus.emit.draw.callouts import detail_pages
    from typehaus.emit.draw.detail_derive import derive_detail_slices
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    model, _findings = resolve(load_plan(starter_dir).plan)
    numbers = detail_sheet_numbers(model)
    twins = {d.key: d.twin_of for d in derive_detail_slices(model) if d.twin_of}
    drawn = [item.key for page in detail_pages(model) for _number, item in page.cells]
    assert twins and not set(twins) & set(drawn)
    assert all(numbers[key] == numbers[other] and other in drawn for key, other in twins.items())

    # A house may list either id of a pair, and which one is drawn is geometry's.
    from typehaus.checks.registry import Preferences
    from typehaus.emit.draw.house_layout import drawn_ids, lay_out
    from typehaus.emit.draw.sheets import _listed_details
    from typehaus.preferences import PrintPreferences
    from typehaus.preferences.print_layout import SheetLayout

    key, other = next(iter(twins.items()))
    pair = tuple(SheetLayout(number, "Joints", ((f"detail.{name}", None),))
                 for number, name in (("A-590", key), ("A-591", other)))
    options = drawn_ids(model, Preferences(print_options=PrintPreferences(
        sheets=pair, permit_add=(f"detail.{key}",)))).print_options
    assert options.permit_add == (f"detail.{other}",)
    listed = frozenset(name for sheet in options.sheets for name, _scale in sheet.views)
    laid = lay_out([], options.sheets, _listed_details(model, listed))
    assert [(s.number, [v.id for v in s.views]) for s in laid] == [
        ("A-590", [f"detail.{other}"])]


def test_an_eave_detail_says_the_roof_plans_overhang_and_only_its_eaves(starter_dir):
    from typehaus.emit.draw.detail_derive import derive_detail_slices
    from typehaus.emit.draw.detail_names import detail_titles
    from typehaus.emit.draw.details import build_detail
    from typehaus.emit.draw.roof_tables import roof_overhangs
    from typehaus.emit.draw.typography import feet_inches_8th
    from typehaus.quantities import M_PER_IN
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    model, _findings = resolve(load_plan(starter_dir).plan)
    details = derive_detail_slices(model)
    titles = detail_titles(model, details)
    said = 0
    for item in (d for d in details if d.condition.kind.value == "wall_roof" and not d.twin_of):
        roof = next(r for r in model.roofs if r.tag in item.condition.element_tags)
        over = roof_overhangs(model, roof)
        if not over:   # a gable dormer: its front wall is a rake
            assert "south" not in titles[(item.key, None)]
            continue
        side = "north" if roof.ridge_direction == "x" else "east"
        scene, _ = build_detail(model, item, cell=(7.0, 9.0))
        text = next(n.text for n in scene.nodes if "overhang" in (getattr(n, "text", "") or ""))
        assert text == f"{feet_inches_8th(over[side] / M_PER_IN)} overhang"
        said += 1
    assert said == 3  # house, garage, and the garage door wall
