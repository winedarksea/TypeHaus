"""Declarative sheet composer — build_sheet_index is the one source of sheet order."""

from __future__ import annotations

from pathlib import Path

import pytest
from _helpers import CATLIN as CATLIN_DIR

from typehaus.emit.draw.paper import ARCH_D
from typehaus.emit.draw.sheets import build_sheet_index
from typehaus.preferences import load_preferences
from typehaus.resolve import resolve
from typehaus.source import load_plan

# ``slow`` (→ pyproject.toml, AGENTS.md §3): the permit-set PDF: 37 s to render and diff
# the whole sheet index. `scripts/verify.sh --fast` deselects it; the full gate still
# runs it.
pytestmark = pytest.mark.slow


@pytest.fixture(scope="module")
def starter_model(starter_dir: Path):
    result = load_plan(starter_dir)
    model, findings = resolve(result.plan)
    errors = [f for f in findings if f.severity.value == "error"]
    assert not errors, errors
    return model


def test_sheet_numbers_are_unique(catlin_sheet_index):
    sheets = catlin_sheet_index()
    numbers = [s.number for s in sheets]
    assert len(numbers) == len(set(numbers))


def test_catlin_has_one_framing_sheet_per_framed_storey(catlin_sheet_index):
    """Three, not ten: the S-101 series is per STOREY, and catlin's main floor is six
    framed bays that used to be six sheets of one floor."""
    sheets = catlin_sheet_index()
    numbers = [s.number for s in sheets]
    assert "S-100" in numbers
    assert [n for n in numbers if n.startswith("S-101")] == ["S-101.1", "S-101.2",
                                                            "S-101.3"]
    assert "S-101.4" not in numbers
    assert "S-101" not in numbers  # only used when there's exactly one framed storey
    by_number = {s.number: s for s in sheets}
    assert by_number["S-101.1"].keywords == {"storey": "main"}
    assert by_number["S-101.2"].keywords == {"storey": "second"}
    assert by_number["S-101.3"].keywords == {"storey": "attic"}


def test_starter_has_s100_and_one_s101_per_framed_storey(starter_model):
    """The Cape template has a foundation (W4-A) and two framed floors since the Cape waves."""
    sheets = build_sheet_index(starter_model)
    numbers = [s.number for s in sheets]
    assert "S-100" in numbers
    framed = sorted({floor.storey for floor in starter_model.floors})
    expected = (["S-101"] if len(framed) == 1
                else [f"S-101.{i}" for i in range(1, len(framed) + 1)])
    # A plan with no room for its schedules sends them to a companion table sheet.
    assert [s.number for s in sheets if s.number.startswith("S-101") and s.scene] == expected


def test_s100_and_s101_no_longer_alias_floorplan_builder(catlin_sheet_index):
    from typehaus.emit.draw.floorplan import build_floorplan
    from typehaus.emit.draw.foundationplan import build_foundation_plan
    from typehaus.emit.draw.framingplan import build_framing_plan

    sheets = {s.number: s for s in catlin_sheet_index()}
    # S-100 is a partial now: the jurisdiction profile that states the frost depth in
    # its notes is bound at index time, not re-looked-up inside the builder.
    assert sheets["S-100"].scene.func is build_foundation_plan
    assert sheets["S-101.1"].scene.func is build_framing_plan
    assert sheets["S-101.1"].scene is not build_floorplan


def test_cover_index_matches_emitted_pages(catlin_permit_set, catlin_sheet_index):
    _, meta = catlin_permit_set
    index = meta["index"]
    assert index == [(s.number, s.title) for s in catlin_sheet_index()]


def test_write_permit_set_produces_a_nonempty_pdf(catlin_permit_set):
    path, _ = catlin_permit_set
    assert path.stat().st_size > 0


# --- permit vs full -----------------------------------------------------------


def test_the_permit_set_is_an_ordered_subset_of_the_full_one(catlin_sheet_index):
    """Two sets, one composer. The permit set may drop sheets; it may never REORDER them,
    invent one, or renumber one — a callout that moved between sets would be a lie."""
    full = catlin_sheet_index(sets="full")
    permit = catlin_sheet_index(sets="permit")
    full_numbers = [s.number for s in full]
    permit_numbers = [s.number for s in permit]
    assert set(permit_numbers) <= set(full_numbers)
    assert permit_numbers == [n for n in full_numbers if n in set(permit_numbers)]
    titles = {s.number: s.title for s in full}
    assert all(s.title == titles[s.number] for s in permit)


def test_the_permit_set_fits_what_a_plan_checker_will_read(catlin_model_ro,
                                                           catlin_model_report):
    """The ask that started this: 109 sheets is not a set anybody reviews.

    The cap is a judgement about a reviewer's patience, not a code limit, and it moved 55 ->
    60 on 2026-09-11 for one stated reason: the extruded garage is a second structure, and it
    brought A-507 (north entry: gable, bridge landing and east tiers) and A-508 (its
    longitudinal foundation and threshold section) as AUTHORED details. Those are exactly
    what a plan checker needs to review the thing that is new, so the alternative — dropping
    two sheets to hold a round number — would have removed drawings somebody deliberately
    starred. **Raise this only with a reason written here.**

    60 -> 64 on 2026-10-26: the N/S walls went board-and-batten (EXT_2X6_BOARD_BATTEN and
    its plant-room twin), a second cladding with its own trim and flashing at every edge.
    Its opening perimeters (A-512, A-524), BASEMENT_8 foundation (A-585) and eave (A-590)
    are a different condition from the PBR ones beside them, not duplicates.

    64 -> 65 on 2026-10-28: SL-D-EAVE, the house eave enlarged to 3" = 1'-0" (Image II eave,
    pan hem, strip-in, box gutter). At 3/4" its 24 ga laps are one line; the enlargement is
    where a reviewer reads the water paths.

    65 -> 76 on 2026-10-31, eleven sheets: TR-CATLIN-PLANT-RIM was always starred but
    shadowed by RIM-BAND, so its five details never printed (A-560, A-563, A-577, A-581,
    A-584); A-512 and A-513 each gained head and sill enlargements (.1/.2), where the
    flashing laps are legible; and on ledger S-001 and S-602 continue on S-001.1 and S-602.1
    rather than overprint. What ``haus print`` hands in is smaller: catlin's own
    ``permit_drop`` takes A-502/A-507 out (74), and ARCH D needs no continuations (72).

    76 -> 83 on 2026-11-01, seven sheets: the enlarged plans (C7-E8, owner decision), the
    baths at 1/2" as A-401.1..6 and the mechanical rooms as A-402. A level's bath group that
    fits the viewport is one sheet; on ARCH D the baths are four.

    83 -> 85 the same day, two ledger continuations: A-601 continues on A-601.1 (C7-E3's
    hand, jamb, sill and net-clear columns, hardware sets no longer overprint) and S-602 on
    S-602.2 (the pass's new connector and transition rows). ARCH D needs neither.

    85 -> 89 on 2026-11-05, owner decision: M-601, the duct and air terminal schedules of the
    DuctStandard (#114), 216 rows paged to M-601..M-601.3 on ledger. ARCH D needs one sheet.

    89 -> 93 on 2026-11-06, four sheets (REPORT item 14, O4-103/O5-103): an opening key that
    holds windows and doors derives a detail per kind. The B&B entry door gets its own
    detail with its enlarged head and sill (A-514, .1, .2) and the garage windows one
    (A-516); before, the doors were drawn under window notes or not at all.

    94 -> 97 on 2026-11-06 (REPORT item 18, S1-103/S3-107): A-605, the stair and guard
    schedule (rise, going, nosing, width, landings, headroom, guard heights), and A-606, a
    typical bay per guard type with its mount; R311.7 and R312 had no number on the set. The
    two push the cover's sheet index onto G-001.1.

    97 -> 98 on 2026-11-08: SL-D-EAVE-RIB, the eave cut along a seam. Image II's guide
    requires every exposed rib end filled, and a mid-pan cut cannot show one.

    2026-12-05: derived details pack six to a shared sheet (``callouts.detail_pages``), so
    the permit set's 28 derived sheets became 6 (88 -> 16 in the full set; 66 sheets on
    ARCH D).

    2026-12-22: catlin's own ``[[print.sheets]]`` puts related views on one sheet: 57.
    """

    permit = build_sheet_index(catlin_model_ro, load_preferences(CATLIN_DIR), sets="permit",
                               paper=ARCH_D, report=catlin_model_report)
    assert len(permit) <= 60, [s.number for s in permit]
    numbers = {s.number for s in permit}
    # What DSI's new-construction checklist asks for.
    assert {"G-001", "C-101", "S-001", "S-100", "S-101.1", "A-101", "A-201",
            "A-301", "A-601", "A-602", "E-601"} <= numbers
    # ...and what it does not: no separate E or P drawings, no BOM, no finish schedule.
    assert not [n for n in numbers if n.startswith(("E-1", "E-2", "P-1", "P-2"))]
    assert "S-601" not in numbers and "A-603" not in numbers and "E-603" not in numbers


def test_a_house_can_put_a_dropped_series_back_in_one_line(catlin_model_ro,
                                                          catlin_model_report):
    """``[print] permit_add`` is the escape hatch for a reviewer who asks for E-1xx.

    Called directly rather than through ``catlin_sheet_index`` because a ``Preferences``
    memo key would be a fragile one, but handed the shared report: ``permit_add`` and
    ``permit_drop`` are print options, and no print option can change a check's verdict, so
    the one sheet that reads the report (S-603) has the same answer either way.
    """
    from typehaus.checks.registry import Preferences
    from typehaus.preferences import PrintPreferences

    prefs = Preferences(print_options=PrintPreferences(permit_add=("E-1", "P-1")))
    numbers = {s.number for s in build_sheet_index(catlin_model_ro, prefs, sets="permit",
                                                   report=catlin_model_report)}
    assert "E-101" in numbers and "P-101" in numbers

    # ...and drop beats add, so a house cannot author a contradiction that silently
    # resolves one way.
    both = Preferences(print_options=PrintPreferences(permit_add=("E-1",),
                                                      permit_drop=("E-1",)))
    assert "E-101" not in {s.number
                           for s in build_sheet_index(catlin_model_ro, both, sets="permit",
                                                      report=catlin_model_report)}


def test_a_decimal_series_prefix_names_one_member():
    """``permit_drop = ["A-401.1"]``-style decimal prefixes name one member and what nests
    under it (A-560.1.2), never A-560.10."""
    from types import SimpleNamespace

    from typehaus.checks.registry import Preferences
    from typehaus.emit.draw.sheet_sets import BOTH_SETS, in_set
    from typehaus.preferences import PrintPreferences

    prefs = Preferences(print_options=PrintPreferences(permit_drop=("A-560.1", "E-1")))
    kept = {n for n in ("A-560.1", "A-560.1.2", "A-560.10", "A-560.2", "E-101", "A-501")
            if in_set(SimpleNamespace(number=n, sets=BOTH_SETS), "permit", prefs)}
    assert kept == {"A-560.10", "A-560.2", "A-501"}
