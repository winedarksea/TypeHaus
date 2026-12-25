"""``mep.riser_through_deck`` — a vertical through a floor needs a hole somebody drew.

``plans/TODO.md``'s "``FS-M-MECH`` still carries the vents, the radon riser and nine
conduits through its joist field **undrawn**", made into a verdict. A horizontal run has
``mep.run_member_crossing`` to answer to; a riser had nothing.
"""

from __future__ import annotations

import pytest
from _helpers import CATLIN

from typehaus.checks.mep.riser_through_deck import MIN_SPAN_FRACTION, riser_through_deck
from typehaus.findings import Result, Severity

pytestmark = pytest.mark.slow


def _by_result(ctx, result):
    return [f for f in riser_through_deck(ctx) if f.result is result]


def test_a_riser_in_a_CHASE_is_silent_ON_THAT_DECK(catlin_ctx) -> None:
    """``FO-M-ERV-OA`` and ``FO-M-ERV-EA`` are ``FloorOpeningPurpose.CHASE`` on FS-M-MECH,
    added on 2026-09-15 for exactly the two ERV risers. A chase is recognised by WHAT IT IS
    rather than by what it names, and ``DU-ERV-OA`` is silent because of it.

    Since 2026-09-24 both ERV risers carry on up through FO-S-ERV-CHASE and FO-A-ERV-CHASE,
    so they are silent on every deck. **Per deck is still the rule**: ``PR-M-S-BATH1-DRAIN``
    stands beside them outside the chase and is reported on both decks it crosses."""
    reported = {(tag, deck) for f in riser_through_deck(catlin_ctx)
                for tag in f.element_tags for deck in f.element_tags if deck.startswith("FS-")}
    assert not any(tag in ("DU-ERV-OA", "DU-ERV-EA") for tag, _deck in reported)
    assert {("PR-M-S-BATH1-DRAIN", "FS-M-MECH"),
            ("PR-M-S-BATH1-DRAIN", "FS-S-WEST")} <= reported


def test_a_riser_the_deck_was_opened_FOR_is_silent() -> None:
    """``FloorOpening.penetration_for`` — the hole that exists only because THIS run goes
    through it, and the strongest statement the model has. Catlin's chase openings are
    CHASE and so are exempt geometrically; this pins the named form, which is what a
    campaign will author when it frames a hole for one duct."""
    from types import SimpleNamespace

    from shapely.geometry import Point, Polygon

    from typehaus.checks.mep.riser_through_deck import _is_authorised

    ring = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    deck = SimpleNamespace(deck_voids=(), chases=(),
                           penetrations=(("FO-X", ring, ("DU-MINE",)),))
    assert _is_authorised(deck, "DU-MINE", Point(0.5, 0.5), Polygon) is True
    # The hole was framed for one run. A different run standing in it is still a defect.
    assert _is_authorised(deck, "DU-YOURS", Point(0.5, 0.5), Polygon) is False
    # And it only covers its own footprint.
    assert _is_authorised(deck, "DU-MINE", Point(5.0, 5.0), Polygon) is False


def test_a_riser_ON_A_JOIST_fails_naming_the_member_and_the_station(catlin_plan) -> None:
    """The unambiguous half. That member is cut and nothing headed it.

    Catlin has no example left since 2026-09-23. Move FS-S-WEST's 17'-4" truss to 18'-0"
    (``JoistSpec.line_overrides``) and PR-M-S-SUITE-DRAIN, clear in its bay, lands on it."""
    from typehaus.checks.run import build_context
    from typehaus.model import inch
    from typehaus.model.floors import FloorSystem

    storey, items = next((s, items) for s, items in catlin_plan.elements.items()
                         if any(getattr(e, "tag", None) == "FS-S-WEST" for e in items))

    def moved(e):
        if not (isinstance(e, FloorSystem) and e.tag == "FS-S-WEST"):
            return e
        moves = (*e.joists.line_overrides, (inch(208), inch(216)))
        return e.model_copy(update={"joists": e.joists.model_copy(
            update={"line_overrides": moves})})

    ctx, _ = build_context(catlin_plan.with_elements(storey, map(moved, items)), CATLIN)
    finding = next(f for f in _by_result(ctx, Result.FAIL)
                   if "PR-M-S-SUITE-DRAIN" in f.element_tags and "FS-S-WEST" in f.element_tags)
    assert "on joist joist-" in finding.message
    assert "at (12'-6.0\", 18'-0.0\")" in finding.message
    assert "nothing headed it" in finding.message


def test_a_riser_under_the_drill_allowance_PASSES_and_prints_its_clearance(catlin_ctx) -> None:
    """Clear of every member and under ``max_undrawn_deck_hole_in``, the hole cuts the
    subfloor sheet only — the allowance is the house's own trade argument for that sheet."""
    finding = next(f for f in _by_result(catlin_ctx, Result.PASS)
                   if "PR-B-CW-BATH1" in f.element_tags)
    assert "clear of the nearest member" in finding.message
    assert "0.88\" across" in finding.message


def test_every_finding_is_WARN_and_none_shuts_the_permit_gate(catlin_ctx) -> None:
    """This reads something NOT DRAWN YET, not something drawn wrong, and a missing floor
    opening should not carry a pipe-through-a-beam's weight. ``permit.py`` keys off ERROR
    severity alone; ``CheckReport.counts()`` still counts the FAIL."""
    assert all(f.severity is Severity.WARN for f in riser_through_deck(catlin_ctx))


def test_a_stub_through_the_whole_sheet_is_graded(catlin_ctx) -> None:
    """Under half the band is a stub and is skipped — unless it runs from below the sheet's
    underside to above its top, which cuts the sheet like any riser. STUBATH's shower drop
    is one."""
    assert MIN_SPAN_FRACTION == 0.5
    assert any("PR-A-STUBATH-SH-DRAIN" in f.element_tags and "FS-ATTIC" in f.element_tags
               for f in riser_through_deck(catlin_ctx))


@pytest.mark.catlin
def test_catlin_is_pinned_so_a_campaign_can_see_itself(catlin_ctx) -> None:
    """47: 29 risers landing on a member, 18 clear of every member but over the 2" this
    house says a trade may drill. Pinned as two counts rather than a list so a campaign that
    fixes ten is visible without re-blessing a page of tags.

    It was 29/18 when the check landed. D1 took level 2 trunk-and-branch on the same day and
    DU-M-ERV-R-LAUNDRY's turn south to the standpipe boot made it 29/19 — a 4" hole in a
    clear bay, which is the DOCUMENTATION half of this check and not the structural one.

    Back to 29/18 with D2 (2026-09-19): DU-A-ERV-R-STUBATH's riser used to stand up through
    FS-ATTIC's deck in the open and now stands inside W-A-STU-W, between the 21'-4" and
    22'-0" studs, where the wall's own plate is the hole's frame. The on-member count is
    untouched, which is the point of pinning the two separately — D2 moved ducts, and not
    one of them was landing on a joist.

    6/29 on 2026-09-23: streams G and J stepped risers off their joists and flanges (the chase
    risers, drains, and PR-B-CW-SBATH / PR-B-HW-WASH). Every one that moved into a clear bay
    changed column rather than vanishing, which is the DOCUMENTATION half again — a hole over
    2" still wants drawing.

    0/34 later that day: two FS-S-WEST trusses moved off five risers (each now undrawn in a
    clear bay), and the radon riser's FS-M-MECH hole became FO-M-ERV-EA, a CHASE.

    0/20 on 2026-09-24: every ERV duct, vent and the radon riser now stands in a drawn hole
    (``test_catlin_erv_clearance.py``); what is left is supply and drain, all undrawn.

    0/17 on 2026-10-08: PR-A-HW-STUBATH and PR-B-HW-SUITE went to a 1/2" sleeve, 1.88"
    across, under the 2" a trade drills, so their three holes left this column for UNKNOWNs.

    0/0 on 2026-10-26: all 17 stood clear of every member, and the owner raised
    ``max_undrawn_deck_hole_in`` to 4" — a hole saw through the sheet, not a framed hole.

    Still 0/0 on 2026-11-07, when stubs through the whole sheet joined: STUBATH's ERV riser
    and shower-vent tee (on W-A-C2M's bearing block) took drawn holes."""
    fails = _by_result(catlin_ctx, Result.FAIL)
    on_member = [f for f in fails if "lands on the member" in f.message]
    undrawn = [f for f in fails if "FRAMED, NOT DRILLED" in f.message]
    assert len(on_member) == 0
    assert len(undrawn) == 0
    assert len(fails) == len(on_member) + len(undrawn)


def test_a_sloped_leg_cuts_a_long_hole_and_a_drawn_opening_clears_it(catlin_ctx) -> None:
    """A 45 degree 4" leg through a 3/4" sheet cuts D/sin + t/tan = 6.5" along the leg by 4".
    DU-A-ERV-R-ATTIC's ramp off FS-ATTIC's deck FAILed as undrawn until FO-A-ERV-ATTIC."""
    import math
    from types import SimpleNamespace

    from typehaus.checks.mep.riser_through_deck import _sloped_footprint

    inch = 0.0254
    deck = SimpleNamespace(deck_bottom_at=lambda x, y: 0.0, deck_top_at=lambda x, y: 0.75 * inch)
    d = 4 * inch
    hole = _sloped_footprint(deck, (-1.0, 0.0), (1.0, 0.0), -1.0, 1.0, d)  # 45 degrees
    assert hole.area == pytest.approx(d * (d * math.sqrt(2) + 0.75 * inch))
    assert _sloped_footprint(deck, (0.0, 0.0), (1.0, 0.0), inch, 2 * inch, d) is None
    assert not [f for f in riser_through_deck(catlin_ctx) if f.result is Result.FAIL
                and "DU-A-ERV-R-ATTIC" in f.element_tags]
