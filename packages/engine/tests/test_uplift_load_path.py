"""The uplift load-path check (checks/structural/uplift_path.py).

The check's job is to be loud about a joint with no hardware, and its risk is being loud
about a joint that HAS hardware in a form it did not think to look for. Every false positive
it shipped with was of that kind, and each has a test here:

* a joist framed flush into its beam is connected by a **hanger**, not a tie;
* a cast column on a cast footing is connected by **reinforcement**, which this model does
  not carry, so the joint is not gradeable rather than broken;
* a beam bearing on a concrete column is connected by an authored **hurricane tie**, not
  only by the strap the derived rule would use;
* a post that never declares what it stands on is a **modelling gap**, not a break.

Those are why catlin reports 0 FAIL under this check, and why that number is worth pinning:
the reference house is held to a clean report by ``scripts/verify.sh``, so a regression in
any of the four takes the whole gate down with it.
"""

from __future__ import annotations

import re

import pytest
from _helpers import check_context

from typehaus.checks.registry import Tier, registered
from typehaus.checks.structural.uplift_path import uplift_path_coverage
from typehaus.findings import Result


@pytest.fixture(scope="module")
def ctx(catlin_model, catlin_resolve_findings):
    return check_context(model=catlin_model, profile=None,
                         resolve_findings=catlin_resolve_findings)


@pytest.fixture(scope="module")
def findings(ctx):
    return uplift_path_coverage(ctx)


def test_the_check_is_registered_in_the_structural_tier() -> None:
    assert "structural.uplift_path_coverage" in {cid for cid, _ in registered(Tier.STRUCTURAL)}


@pytest.mark.catlin
def test_catlin_reports_no_break_in_the_load_path(findings) -> None:
    """The gate. ``scripts/verify.sh`` holds catlin to 0 FAIL across every check."""
    broken = [f.message for f in findings if f.result is Result.FAIL]
    assert not broken, broken


def test_a_covered_link_passes_and_says_where_the_capacity_question_went(findings) -> None:
    """Inverted on 2026-08-30, and the inversion is the point of the rename.

    This asserted that no link is EVER a PASS, on the reasoning that hardware being present
    is a different claim from the joint being adequate, and that a PASS would retire a
    question an engineer still has to answer (#64). The reasoning was right and the
    mechanism was wrong: it put that question at the end of 59 identical rows — the shape a
    reader scans past — and it spent the UNKNOWN column, which is supposed to mean "a real
    input is missing", on a scope disclaimer.

    The rule is now named ``structural.uplift_path_coverage``, so a covered joint is an
    honest PASS of the rule that actually ran, and every one of those PASSes still names
    where the capacity question lives. The test below is what keeps it from being retired.
    """
    assert findings
    covered = [f for f in findings if f.result is Result.PASS]
    assert covered
    assert all("[advisory, not engineering]" in f.message for f in findings)
    # A gable whose plates carry the deck prints its own demand beside the 355 lb a stud.
    compared = [f for f in covered if "the demand is" in f.message]
    assert compared and all(re.search(r"studs \([\d,]+ lb,", f.message) for f in compared)
    for finding in (f for f in covered if f not in compared):
        assert "CAPACITY is not graded here" in finding.message
        # It must still say WHERE, and since 2026-09-14 that is a rule rather than an item:
        # `lateral_uplift/<roof>` was the answer until the kind was retired.
        assert "structural.uplift_capacity" in finding.message
        assert "lateral_uplift" not in finding.message


@pytest.mark.catlin
def test_catlin_compares_six_gables_against_the_published_strap(findings) -> None:
    compared = [f for f in findings if "the demand is" in f.message]
    assert len(compared) == 6 and all("(355 lb" in f.message for f in compared)


def test_the_capacity_question_moved_rather_than_vanished(ctx) -> None:
    """#64's concern, kept: folding coverage into a PASS must not retire the QUESTION.

    ** THIS TEST WAS WRITTEN TO PREVENT EXACTLY THE CHANGE IT NOW ASSERTS, AND IT IS KEPT
    RATHER THAN DELETED FOR THAT REASON. ** Its original form pinned three ENGINEERED items,
    ``lateral_uplift/RF-{HOUSE,GARAGE,BW-CANOPY}``, on the reasoning below — which was right
    about the danger and wrong about the remedy:

        "It is not retired; it is hoisted. One ENGINEERED item per roof, which a signoff in
        engineering.toml has to cover and which `haus engineering` lists until somebody does
        — two rows a reviewer must act on, rather than 59 they scroll past."

    **Why this changed, 2026-09-14.** Hoisting was the right move when the alternative was 59
    disclaimers. It was never right that the question needed a SEAL. Both halves of it turned
    out to be documents a reviewer opens:

    * the DEMAND is IRC Table R802.11, adopted law, indexed by exposure, spacing, span, speed
      and pitch — the five things a rafter-framed roof has;
    * the CAPACITY is the connector manufacturer's own published allowable.

    A comparison between two published tables is a prescriptive read (the same argument that
    took PBR cladding and the garage-door header out of the register), so RF-HOUSE is graded
    and names no item. A TRUSSED roof has no R802.11 row — the table is indexed by a span and
    spacing this engine cannot read off a roof it did not frame — and folds into
    ``rafter/<tag>``, whose fabricator publishes the uplift reactions anyway.

    So the question did not vanish and it did not lose its teeth: what changed is that two of
    the three roofs point at an item somebody was always going to seal, and the third is
    answered on the page. The assertions below are the same ones in spirit — every roof still
    accounts for its uplift capacity, out loud.
    """
    from typehaus.checks.structural.uplift_path import uplift_capacity_items
    from typehaus.findings import Authority

    items = uplift_capacity_items(ctx)
    assert items, "no roof accounts for its uplift capacity at all"

    # ** THE RETIRED KIND MAY NOT COME BACK. ** Nothing registers `lateral_uplift` any more,
    # so an item of that kind would synthesise a bare "no calculation is registered for this
    # kind" record — which `engineering/deferred.py` calls true and useless.
    named = {f.engineering_item for f in items if f.engineering_item}
    assert not [item for item in named if item.startswith("lateral_uplift/")]

    # The open canopy, on the item its fabricator seals. RF-GARAGE authors an R802.11 read
    # (decision 24, 2026-11-23) and names no item here; its supplier's design stays
    # `rafter/RF-GARAGE` on the register through the deferral.
    assert named == {"rafter/RF-BW-CANOPY"}
    garage = [f for f in items if "RF-GARAGE" in f.element_tags]
    assert garage and all(f.engineering_item is None for f in garage)
    assert any(f.result is Result.PASS and "178 lb" in f.message for f in garage)
    deferred = [f for f in items if f.engineering_item]
    assert all(f.authority is Authority.ENGINEERED for f in deferred)
    # Still blocking, exactly as before. The fold moved no gate.
    assert all(f.result is Result.UNKNOWN for f in deferred)

    # RF-HOUSE, graded against its published rows — PASS, prescriptive, and no item.
    house = [f for f in items if "RF-HOUSE" in f.element_tags]
    assert house, "RF-HOUSE reports nothing about its uplift capacity"
    assert all(f.engineering_item is None for f in house)
    assert all(f.authority is Authority.PRESCRIPTIVE for f in house)
    assert all(f.result is Result.PASS for f in house)
    # Both halves of the read have to be visible on the findings, or a reviewer cannot
    # reproduce it: the code table that sets the demand, and the parts that carry it.
    text = " ".join(f.message for f in house)
    assert "R802.11" in text
    assert "212 lb" in text
    assert "H8" in text


def test_every_roof_is_covered_at_its_bearings(findings) -> None:
    covered = {f.element_tags[0]: f for f in findings if f.result is Result.PASS}
    for roof in ("RF-HOUSE", "RF-GARAGE"):
        assert "derived uplift ties" in covered[roof].message, roof
    # RF-BW-CANOPY is covered the other way: its eight truss bearings are AUTHORED stainless
    # ties (`CN-BW-TRTIE-*`), so the derived rule stands down for it and the message says so.
    # Covered is covered — what this test guards is that no roof is covered by NOTHING.
    assert "authored Connector" in covered["RF-BW-CANOPY"].message


def test_a_deck_bearing_on_top_of_its_beams_is_covered_by_derived_ties(findings) -> None:
    """FS-BW-FLOOR's joists SIT ON their two seat beams, so an ordinary tie covers them.

    They used to hang flush IN three north-south floor beams, and this was the check's
    loudest false positive until hangers counted: every joist end carried a LUS and the
    report called it a break in the load path. The middle tier of beams went on 2026-09-10
    and the joists turned to run north-south straight on the two seat beams instead, which
    is the ordinary joist-on-beam joint the derived rule was always written for. The hanger
    branch is still live and still exercised by the two garage-landing carriers.
    """
    deck = next(f for f in findings if f.element_tags[:1] == ("FS-BW-FLOOR",))
    assert deck.result is Result.PASS
    assert "BM-BW-HOUSE-SEAT" in deck.message and "BM-BW-GARAGE-SEAT" in deck.message


def test_a_cast_column_is_not_evaluable_rather_than_broken(findings) -> None:
    """A concrete column on a concrete footing is doweled; there is no connector to miss.

    Grading it against a wood post base reported a break at a joint that has none — and
    handed the reader an ABU that does not fit a 12" round pour.

    The sunken garden's four balcony corner columns (on the court walls since the centre
    line was retired, 2026-09) and the breezeway sonotube piers are all the same joint. The
    message has to say two things and the assertions pin both — that the connection is a
    doweled lap, and that the steel making it is inside the column's own $/cy rate rather
    than missing from the order. A reader who takes "carries no rebar" as "unpriced scope"
    goes looking for money that is already there.
    """
    for column in ("PT-SG-BF1", "PT-SG-BR3", "PT-BW-W"):
        finding = next(f for f in findings
                       if f.element_tags[:1] == (column,)
                       and "outside what a connector-coverage rule governs" in f.message)
        # N/A since 2026-08-30, not UNKNOWN, and it is earned: the joint is a doweled lap
        # into the column's own cage, so it has no connector by design and never will. A
        # connector-coverage rule does not govern it — a verdict about the building rather
        # than a confession that an input is missing. `Link.not_governed` is the field that
        # keeps this apart from `not_evaluable`, which is still UNKNOWN (see the undeclared
        # -bearing test below).
        assert finding.result is Result.NOT_APPLICABLE
        assert "doweled lap" in finding.message, column
        assert "$/cy rate" in finding.message, column


def test_the_stairwell_posts_are_graded_now_that_they_declare_a_bearing(findings) -> None:
    """These were the check's three un-gradeable posts until 2026-08-28.

    Both always stood on the slab, and their own comment said so in prose while
    ``supported_by`` sat empty. Filling it in is what closed the item.
    """
    graded = {f.element_tags[0]: f for f in findings}
    for column in ("P-M-STRWELL-S", "P-M-STRWELL-SS"):  # -N retired 2026-09-24
        assert "derived standoff post base" in graded[column].message, column
        assert graded[column].result is Result.PASS
    assert not [f for f in findings if "declares no `supported_by`" in f.message], \
        "nothing in catlin is un-gradeable for want of a bearing any more"


def _with_stairwell_post(ctx, **changes):
    """``ctx`` with P-M-STRWELL-S's authored fields swapped for ``changes``."""
    by_tag = {e.tag: e for e in ctx.plan.all_elements()}
    by_tag["P-M-STRWELL-S"] = by_tag["P-M-STRWELL-S"].model_copy(update=changes)

    class _Plan:
        def __init__(self, real):
            self._real = real

        def all_elements(self):
            return list(by_tag.values())

        def __getattr__(self, name):
            return getattr(self._real, name)

    return type(ctx)(plan=_Plan(ctx.plan), model=ctx.model, preferences=ctx.preferences,
                     profile=ctx.profile, resolve_findings=ctx.resolve_findings)


def test_a_squash_block_bears_and_is_not_asked_for_a_base(ctx) -> None:
    from typehaus.quantities import inch

    blocked = _with_stairwell_post(ctx, height=inch(13.4375))
    finding = next(f for f in uplift_path_coverage(blocked)
                   if f.element_tags[:1] == ("P-M-STRWELL-S",))
    assert finding.result is Result.PASS
    assert "squash block" in finding.message
    assert "post base" not in finding.message


def test_an_undeclared_bearing_is_still_reported_as_un_gradeable(ctx) -> None:
    """The tri-state branch must stay alive now that no real post exercises it.

    Closing the last un-gradeable post in the house left this code path with no witness, and
    an untested branch is one refactor from reporting a modelling gap as a FAIL — which
    would exit ``haus check`` 1 over an omission, the exact thing the tri-state is for (#32).
    So strip the bearing back off one post and confirm the branch still answers.
    """
    gapped = _with_stairwell_post(ctx, supported_by=None)
    finding = next(f for f in uplift_path_coverage(gapped)
                   if f.element_tags[:1] == ("P-M-STRWELL-S",))
    # Still UNKNOWN, and this is the line that shows the N/A above was earned rather than
    # applied to everything the rule cannot grade: a post that never says what it stands on
    # is a hole in the model somebody can fill, not a joint outside the rule's scope.
    assert finding.result is Result.UNKNOWN, "a modelling gap is never a FAIL"
    assert "declares no `supported_by`" in finding.message


def test_a_beam_hung_off_the_post_on_its_seat_is_connected(findings) -> None:
    """A beam names the cast column as its seat but hangs off the post standing on top.

    The north entry's two seat beams do: each names its sonotube pier and is carried by an
    authored hanger off the timber column above it, which that column's base carries on down.
    Without the rule both read as breaks. (The porch beams that were this test's first
    witnesses left with the sunken garden's centre support line, 2026-09.)
    """
    for beam, column, post in (("BM-BW-HOUSE-SEAT", "PT-BW-W", "PT-BW-CW"),
                               ("BM-BW-GARAGE-SEAT", "PT-BW-GW", "PT-BW-CNW")):
        finding = next(f for f in findings if f.element_tags == (beam, column))
        assert finding.result is Result.PASS
        assert f"an authored hanger off {post}" in finding.message


def test_the_canopy_headers_are_covered_at_both_of_their_joints(findings):
    """``BM-BW-RW`` / ``BM-BW-RE`` name real members again as of 2026-09-10.

    They were the retired breezeway roof beams, and this test used to assert that nothing in
    the load path still mentioned them — a dead tag haunting a report is the failure it was
    written for. RF-BW-CANOPY reuses the two tags for its 3-2x12 KDAT headers, so the
    assertion inverts rather than disappearing: each header is a link in the path twice over
    — the trusses landing on it above, and the column it lands on below — and both must be
    covered, or the canopy is a roof the check has nothing to say about.
    """
    # Only the WEST header still lands on wood. PT-BW-RE and PT-BW-RNE became full-height
    # cast concrete columns on 2026-09-10 — the canopy's east lateral system — so BM-BW-RE
    # lands on a pour and its joint is a shim pack plus an HGAM10 gusset, which is the
    # concrete-to-wood detail the balcony corner seats already use. A
    # beam-on-WOOD-post strap rule has nothing to say about it, and should not.
    for header, column in (("BM-BW-RW", "PT-BW-CW"), ("BM-BW-RW", "PT-BW-CNW")):
        below = next(f for f in findings if f.element_tags == (header, column))
        assert below.result is Result.PASS
        assert "an authored strap or cap" in below.message  # CN-BW-CAP-W / -NW
    assert not [f for f in findings if f.element_tags[:1] == ("BM-BW-RE",)
                and f.result is not Result.PASS]
    above = next(f for f in findings if f.element_tags[0] == "RF-BW-CANOPY")
    assert above.result is Result.PASS
    assert set(above.element_tags[1:]) == {"BM-BW-RW", "BM-BW-RE"}
    # Authored since 2026-09-10, not derived: a freestanding canopy landing on treated
    # headers buys stainless (CN-BW-TRTIE-W1..4 / -E1..4, one per truss per header), and
    # `authored_joints` stands the derived rule down pairwise when it sees them.
    assert "authored Connector" in above.message


def test_the_sill_and_the_stacked_walls_are_both_reported(findings) -> None:
    """Links 3 and 4 — the two joints between a wall and whatever is under it."""
    messages = [f.message for f in findings]
    assert any("sill anchors (MASA / cast-in bolts)" in m for m in messages)
    assert any("CS16 strapping" in m for m in messages)


def test_a_broken_joint_really_does_fail(ctx) -> None:
    """The check must still bite. Strip catlin's roof of its bearing declaration and it does.

    Without this, every assertion above is satisfied by a check that returns UNKNOWN for
    everything, and the file would pass while grading nothing.
    """
    roof = next(e for e in ctx.plan.all_elements() if e.tag == "RF-HOUSE")
    stripped = roof.model_copy(update={"bearing_refs": ()})
    by_tag = {e.tag: e for e in ctx.plan.all_elements()}
    by_tag["RF-HOUSE"] = stripped

    class _Plan:
        """The real plan, with ``all_elements`` swapped. Everything else delegates.

        A hand-rolled stand-in is not enough here: ``_is_concrete`` reaches through the plan
        to the assembly library to tell a cast column from a wood post, and a stub without
        one made the check raise instead of grading.
        """

        def __init__(self, real):
            self._real = real

        def all_elements(self):
            return list(by_tag.values())

        def __getattr__(self, name):
            return getattr(self._real, name)

    broken_ctx = type(ctx)(plan=_Plan(ctx.plan), model=ctx.model,
                           preferences=ctx.preferences, profile=ctx.profile,
                           resolve_findings=ctx.resolve_findings)
    failed = [f for f in uplift_path_coverage(broken_ctx) if f.result is Result.FAIL]
    assert [f for f in failed if "RF-HOUSE" in f.element_tags], \
        "a roof that declares no bearing has no derivable tie and must FAIL"


# --- authored ties are checked crossing by crossing --------------------------------------


def _without_connector(plan, tag: str):
    from typehaus.model.structure import Connector

    for storey in plan.storeys:
        elements = plan.storey_elements(storey.tag)
        kept = [e for e in elements if not (isinstance(e, Connector) and e.tag == tag)]
        if len(kept) != len(elements):
            return plan.with_elements(storey.tag, kept)
    raise AssertionError(f"fixture regression: catlin has no connector {tag}")


def test_the_balcony_ties_cover_every_crossing(findings) -> None:
    """24 authored ties (H10ASS x 20, H2.5ASS x 4), one per joist line per beam."""
    deck = [f for f in findings if f.element_tags and f.element_tags[0] == "FS-SG-BALCONY"]
    assert deck and all(f.result is Result.PASS for f in deck), [f.message for f in deck]
    assert any("at every derived bearing" in f.message for f in deck)


@pytest.mark.slow
def test_a_missing_authored_tie_is_named_at_its_crossing(catlin_plan) -> None:
    """One tie naming the deck no longer vouches for all 24 crossings."""
    plan = _without_connector(catlin_plan, "CN-SG-TIE-W05")
    fails = [f for f in uplift_path_coverage(check_context(plan, profile=None))
             if f.result is Result.FAIL]
    assert len(fails) == 1, [f.message for f in fails]
    assert fails[0].element_tags == ("FS-SG-BALCONY", "BM-SG-BLW")
    assert "no authored tie within 3\"" in fails[0].message
    assert "(9.00'," in fails[0].message


def test_a_trussed_roof_with_no_published_row_is_told_which_field_is_missing() -> None:
    from _helpers import BUNGALOW

    from typehaus.checks.structural.uplift_path import uplift_capacity_items
    from typehaus.source import load_plan

    [finding] = uplift_capacity_items(check_context(load_plan(BUNGALOW).plan))
    assert finding.engineering_item == "rafter/RF-MAIN" and finding.result is Result.UNKNOWN
    assert "no Roof.published_uplift" in finding.message
    assert "no rafter or truss member" not in finding.message
