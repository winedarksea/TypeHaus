"""Authored detail sheets — A-501+ (→ Permit-ready plan set Phase 6).

They were A-401+ until the set took NCS numbering. NCS sheet-type 4 is LARGE-SCALE
VIEWS — an enlarged plan at 1/2" = 1'-0" — and a junction cut at 1-1/2" is a DETAIL,
type 5. See ``emit/draw/sheets.build_sheet_index``.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from _helpers import CATLIN as CATLIN_DIR

from typehaus.emit.draw import build_sheet_index
from typehaus.emit.draw.callouts import DERIVED_SERIES
from typehaus.emit.draw.scene import Hatch, Polyline
from typehaus.preferences import load_preferences
from typehaus.resolve import resolve
from typehaus.source import load_plan


@pytest.mark.slow
def test_catlin_emits_authored_then_derived_detail_sheets(catlin_sheet_index):
    sheets = catlin_sheet_index()
    first_derived = min(DERIVED_SERIES.values())
    authored = [s.number for s in sheets if s.number.startswith("A-5")
                and int(s.number[2:5]) < first_derived]
    # The authored details keep whole numbers from A-501, contiguous, in authoring order.
    assert authored[:4] == ["A-501", "A-502", "A-503", "A-504"]
    assert authored == [f"A-{n}" for n in range(501, 501 + len(authored))]
    titles = {s.number: s.title for s in sheets}
    assert titles["A-501"] == "Basement wall on its footing"
    assert titles["A-502"] == "Floor truss bearing detail"
    # Derived details follow, six to a shared sheet, each kind on its own base.
    assert titles["A-540"].startswith("Floor line details: ")
    # Every page says what is on it, so none is a "(cont.)" of another.
    assert len(set(titles.values())) == len(titles) and "(cont.)" not in " ".join(titles.values())
    assert titles["A-580"] == "Wall to roof details"


def test_deckbrg_sheet_seats_the_truss_on_the_pour(catlin_model_ro, catlin_sheet_index):
    """FS-M-NE's trusses on W-B-E1 (decision #112), as the full set prints them: pour to the
    -13 7/16" seat, the 1/16" gasket and 1 1/2" PT mudsill, then the 11 7/8" truss to the datum."""
    sheet = {s.number: s for s in catlin_sheet_index()}["A-502"]
    assert sheet.title == "Floor truss bearing detail"
    bands = {}
    for node in sheet.scene(catlin_model_ro).nodes:
        if isinstance(node, Hatch):
            bands.setdefault(node.material, []).append(node.boundary)
        elif isinstance(node, Polyline) and node.closed and node.tag:
            bands.setdefault(node.tag, []).append(node.points)
    bands = {name: [(min(z for _u, z in ring), max(z for _u, z in ring)) for ring in rings]
             for name, rings in bands.items()}
    assert any(top == pytest.approx(-13.4375, abs=1e-3) for _lo, top in bands["concrete"])
    assert (-13.4375, -13.375) in [pytest.approx(b, abs=1e-3) for b in bands["sill-seal"]]
    assert (-13.375, -11.875) in [pytest.approx(b, abs=1e-3) for b in bands["pt-syp"]]
    assert (-11.875, 0.0) in [pytest.approx(b, abs=1e-3) for b in bands["rim-1"]]


def test_detail_sheets_snapshot_deterministic(catlin_model_ro, catlin_sheet_index):
    sheets = {s.number: s for s in catlin_sheet_index()}
    a = sheets["A-501"].scene(catlin_model_ro)
    b = sheets["A-501"].scene(catlin_model_ro)
    assert a.to_json() == b.to_json()


def test_starter_emits_one_detail_sheet(starter_dir: Path):
    result = load_plan(starter_dir)
    model, findings = resolve(result.plan)
    errors = [f for f in findings if f.severity.value == "error"]
    assert not errors, errors
    sheets = build_sheet_index(model)
    detail_numbers = [s.number for s in sheets if s.number.startswith("A-50")]
    assert detail_numbers == ["A-501"]


def test_ridge_detail_scene_is_nonempty(catlin_model_ro, catlin_sheet_index):
    sheets = {s.number: s for s in catlin_sheet_index()}
    scene = sheets["A-504"].scene(catlin_model_ro)
    assert scene.nodes


@pytest.mark.slow
def test_catlin_omits_low_value_details_only_from_its_permit_set(catlin_model_ro,
                                                                 catlin_model_report):
    preferences = load_preferences(CATLIN_DIR)
    full = build_sheet_index(catlin_model_ro, preferences, sets="full",
                             report=catlin_model_report)
    permit = build_sheet_index(catlin_model_ro, preferences, sets="permit",
                               report=catlin_model_report)
    full_by_number = {sheet.number: sheet.title for sheet in full}
    permit_by_number = {sheet.number: sheet.title for sheet in permit}

    assert full_by_number["A-502"] == "Floor truss bearing detail"
    assert full_by_number["A-507"] == "Hall bath shower section"
    assert full_by_number["A-506"] == "Sauna window-side reading recliner"
    assert {"A-502", "A-506", "A-507", "A-403"}.isdisjoint(permit_by_number)

    # Filtering never renumbers or retitles the retained sheets.
    assert all(full_by_number[number] == title
               for number, title in permit_by_number.items())
