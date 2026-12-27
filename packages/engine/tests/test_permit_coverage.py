"""The profile's checklist and the check registry must not drift apart.

Two directions, both of which had already broken:

* a checklist item naming a check id that does not exist evaluates to UNKNOWN forever and
  looks like a modelling gap rather than a typo;
* a registered CODE-tier check that no item references is silently uncovered — which is
  exactly what happened to ``code.R401_3_grading`` and ``code.R401_3_impervious``, both
  registered, both claimed by the coverage statement, neither on the checklist.

Coverage is scraped by *importing* the check package, not by grepping: ``condensation.py``
registers its check through a module constant, so a text search misses it.
"""

from __future__ import annotations

import functools
from pathlib import Path

import pytest
from _helpers import CATLIN

import typehaus.checks  # noqa: F401  - importing the package registers every check
from typehaus.checks.registry import Tier, registered
from typehaus.jurisdictions import DEFAULT_PROFILE_NAME, UnknownProfile, get_profile, profiles

REPO = Path(__file__).resolve().parents[3]
STARTER = REPO / "houses" / "starter"

ALL_PROFILES = profiles()
#: Every place takes one list of lines, so the reference houses are graded under one place.
REFERENCE = [get_profile(DEFAULT_PROFILE_NAME)]


@functools.cache
def _report(directory: Path, profile_name: str):
    """``run(load_plan(directory).plan, directory, profile=...)``, once per module.

    Read-only: several tests grade the same house and profile, and a catlin run is ~10 s.
    """
    from typehaus.checks import run
    from typehaus.source import load_plan

    result = load_plan(directory)
    assert result.plan is not None
    return run(result.plan, directory, profile=profile_name)


def _registered_ids(tier: Tier | None = None) -> set[str]:
    return {check_id for check_id, _fn in registered(tier)}


@pytest.mark.parametrize("profile", ALL_PROFILES, ids=lambda p: p.name)
def test_every_referenced_check_exists(profile) -> None:
    known = _registered_ids()
    missing = sorted(profile.permit_check_ids() - known)
    assert not missing, f"{profile.name} references check ids nothing registers: {missing}"


@pytest.mark.parametrize("profile", ALL_PROFILES, ids=lambda p: p.name)
def test_every_code_check_is_covered_or_excluded_with_a_reason(profile) -> None:
    covered = profile.permit_check_ids()
    excluded = {check_id for check_id, _reason in profile.permit_exclusions}
    uncovered = sorted(_registered_ids(Tier.CODE) - covered - excluded)
    assert not uncovered, (
        f"{profile.name}: CODE-tier checks on no permit item and in no exclusion list "
        f"(add a PermitItemSpec, or a permit_exclusions entry saying why): {uncovered}"
    )


@pytest.mark.parametrize("profile", ALL_PROFILES, ids=lambda p: p.name)
def test_exclusions_are_real_checks_with_real_reasons(profile) -> None:
    known = _registered_ids()
    for check_id, reason in profile.permit_exclusions:
        assert check_id in known, f"{profile.name} excludes an unregistered check: {check_id}"
        assert len(reason.split()) >= 4, f"{profile.name}: {check_id} needs a real reason"
        assert check_id not in profile.permit_check_ids(), (
            f"{profile.name}: {check_id} is both excluded and on the checklist"
        )


@pytest.mark.parametrize("profile", ALL_PROFILES, ids=lambda p: p.name)
def test_checklist_labels_are_unique(profile) -> None:
    labels = [item.label for item in profile.permit_items]
    assert len(labels) == len(set(labels)), labels


@pytest.mark.parametrize("profile", ALL_PROFILES, ids=lambda p: p.name)
def test_every_code_finding_carries_a_citation(profile, starter_dir) -> None:
    """The profile's stated rigor is that "every rule carries a citation" — until now
    nothing enforced it, and an uncited CODE finding is unreviewable: a plan reviewer cannot
    check an assertion that names no section."""
    report = _report(starter_dir, profile.name)
    code_ids = _registered_ids(Tier.CODE)
    uncited = sorted({finding.check_id for finding in report.findings
                      if finding.check_id in code_ids and not finding.code_ref})
    assert not uncited, f"{profile.name}: CODE findings with no code_ref: {uncited}"


# How many checklist items may sit in the non-gating staging lane (PermitItemSpec.blocking).
# Pinned so the lane can only shrink: an item goes non-blocking when its rule is newly
# encoded and the reference house cannot answer it yet, and flips to blocking in the commit
# that makes the house pass. Without a pin, "not yet gating" quietly becomes "never gating".
#
# Lower this number when you flip an item. Raising it needs a reason in the commit message.
#
# The thermal barrier (R316.4) is the one item still staged: it answers UNKNOWN for a PVC
# liner and a wood structural panel because the catalog has no field to classify them. That
# is a missing datum, not a missing barrier — a real gap, and exactly the thing N/A must
# never be used to paper over. Flipping it needs the wood-structural-panel field first.
# RAISED 21 -> 22 on 2026-09-02, and the reason is that an item LEFT the engineered lane
# rather than that anything regressed. "Deck equipment anchorage capacity" was counted as
# engineered because catlin had two condensers bolted to its balcony; both moved to a ground
# pad (houses/catlin/notes/heat_pump_ground_pad.md), so the reference house has no deck
# anchorage to design and the item now grades NOT_APPLICABLE here instead of ENGINEERED.
# `MAX_UNSEALED_ITEMS` fell 6 -> 5 in the same move — the pair of numbers only makes sense
# read together. The item is a real staging line for any house that DOES put equipment on a
# deck, which is why it is staged rather than deleted.
#
# RAISED 22 -> 24 on 2026-09-03 with the catlin balcony redesign, and both new lines are
# staged for the ordinary reason: the rules are newly encoded. "Deck beams outside the beam
# span table" and "Freestanding deck lateral resistance" are the two engineered items that
# arrived when the balcony's three beams became glulam and its eight knee braces became four
# fixed cast columns. `MAX_UNSEALED_ITEMS` rose 5 -> 7 in the same move — the pair of numbers
# only makes sense read together.
#
# RAISED 24 -> 25 on 2026-09-11: "Column reactions on a foundation wall top". A cast column
# fixed at its base hands the wall it stands on an axial load AND a base moment, and
# nothing graded the receiving concrete — IRC Table R404.1.2(8) publishes no surcharge
# column and `engineering/spread_footing.py` scopes off a shared wall footing on the
# argument that a `retaining_wall/<tag>` record answers for it, which for a
# top-and-bottom-supported wall does not exist. `MAX_UNSEALED_ITEMS` rose 8 -> 9 in the
# same move; the pair only makes sense read together.
#
# UNCHANGED at 25 on 2026-09-11, and that is the point worth recording. Two items —
# "Headers over wide openings" and "Deck beams outside the beam span table" — became
# BLOCKING in the same commit that took them out of the engineered lane, so they left the
# staged count and the engineered count at once and this number did not move. A reader
# diffing only `MAX_UNSEALED_ITEMS` would think two items had been quietly downgraded.
#
# LOWERED 25 -> 24 on 2026-09-20: it measured 24 once the engineered lines were counted in
# their own lane, and a ratchet with slack in it is a ratchet that can slide.
#
# RAISED 24 -> 25 on 2026-09-23: "Concrete materials for the exposure class". The ACI 318
# Table 19.3.2.1 / §26.4.2.2 material checks were on no line at all; catlin's mixes do not
# yet state chloride, cement type or aggregate reactivity, so the line is staged.
#
# RAISED 25 -> 26 on 2026-11-02: "Foundation wall top restraint" (Minn. R. 1309.0404) was
# on no line; staged while W-B-N2's restraint at the stair well waits on an EOR detail.
#
# RAISED 26 -> 27 on 2026-11-06: "Headers up to 8' (IRC R602.7 tables) and wall roles"
# (decision #116); staged while catlin triages 13 header UNKNOWNs (plans/TODO.md).
#
# RAISED 27 -> 28 on 2026-11-10: "Concrete-encased electrode" (NEC 250.52(A)(3), decision
# #123); earth contact through a drained stone bed is the inspector's reading, and the rods
# complete the electrode system whatever it is, so it stages rather than gates.
#
# RAISED 28 -> 29 on 2026-11-12: "Condensate overflow protection" (IMC 307.2.3), staged until
# catlin authored EQ-S-HP1-AH's pan and float switch; LOWERED 29 -> 28 the same day when it
# flipped to blocking.
#
# RAISED 28 -> 29 on 2026-11-20: "Refrigerant linesets" (IMC 304.1, decision #139), staged
# while catlin's HP3 piping table is unread, the minimum lengths unpublished in what is read,
# and every port station schematic. Flip it when those read.
#
# RAISED 29 -> 30 on 2026-11-21: "Wall sheathing joints on framing" (IRC R602.10.4.4,
# decision #146), staged while W-M-S1/S2's and W-M-N2/N3's floor-band joints have no rim
# modelled behind them and seven sheathed walls state no `sheet_length`. Keeping the check
# off the checklist instead would be gaming the ratchet.
#
# RAISED 30 -> 32 on 2026-11-24, and no line was added: the two masonry veneer lines (tie reach
# and airspace; ties beyond the IRC tie table) read N/A on the LP court face, so catlin no longer
# answers them by engineering (`veneer_anchor/W-B-BRICK` is in variant `court-face-brick` only)
# and they fall back into this lane as the profile's own non-blocking items.
#
# RAISED 32 -> 33 on 2026-12-20 (decision 174): "Fill under floor slabs". R506.2.1 past 24" is
# itself an approval the building official gives on the submitted set, so it cannot gate it.
# RAISED 33 -> 34 on 2026-12-27 for "Girt screw placement outside its report": the screw's report
# rates its capacity (that line still blocks) and answers neither an edge distance in a 2x stud nor
# a rim board. Only its maker or an engineer can, so it stays open without stopping a permit set.
MAX_NON_BLOCKING_ITEMS = {"mn-2020": 34}

# The engineered lines are counted separately, and the split is not bookkeeping — the two
# lanes have different exit conditions. A staging item leaves its lane when *this engine*
# learns to answer the rule, which is work in this repo. An engineered item leaves its lane
# when a licensed professional signs a drawing, which is work no amount of code can do.
# Pooling them would let either one hide behind the other's excuse.
#
# Both pins are ratchets. Lower one when an item flips; raising either needs a reason.
#
# RAISED 5 -> 7 on 2026-09-03: `structural.deck_beam_span` and `structural.lateral_racking`
# both now report ENGINEERED findings on catlin (a glulam has no row in IRC Table R507.5(1),
# and a deck braced only by its columns' base fixity has no row anywhere). Both have a
# calculation in `typehaus/engineering/` and both are `draft`; they leave this lane when a
# licensed engineer stamps `deck_beam/*` and `deck_post/*` in engineering.toml.
#
# 7 -> 8 later the same day: "Posts bearing on framing (cross-grain bearing)". A 6x6 landing
# on the flat of a joist is an NDS §3.10 calculation with no prescriptive table behind it,
# and until `engineering/post_bearing.py` existed nothing in this engine graded it at all —
# catlin's two centre balcony pillars were over on that limit state at 0 FAIL. It is `draft`
# from the day it arrives and leaves this lane when `post_bearing/*` is stamped.
#
# 8 -> 9 on 2026-09-11: "Column reactions on a foundation wall top". `column_support` is a
# DEFERRED kind — this engine computes nothing for it by decision, because the wall-top
# joint's capacity, the dowels' development into the stem and the foundation's rotational
# restraint are three things a screening tool has no standing to grade. It leaves this lane
# when the structural engineer of record stamps `column_support/*`, not when this repo
# learns anything, which is exactly the split the two pins exist to keep visible.
#
# LOWERED 9 -> 7 on 2026-09-11, and this is a ratchet moving the right way for the right
# reason. "Headers over wide openings" and "Deck beams outside the beam span table" both
# left the engineered lane, not because anyone stamped anything, but because both are
# answered by a MANUFACTURER'S PUBLISHED TABLE — Weyerhaeuser's header schedule and
# Anthony/Canfor's deck guide. Reading a published row is a prescriptive act and no seal
# adds to it, which is the precedent PBR cladding already set: it stays out of the
# engineering register on the strength of three published wall span tables. The rows are
# now authored on the elements as `PublishedSpan` and graded by
# `checks/structural/published.py`, with drift guards so a retype or a spacing change
# turns the PASS back into an UNKNOWN. Both items flipped to BLOCKING in the same commit.
#
# RAISED 7 -> 8 on 2026-09-18: "Fixed column base embedment". The reason is the ordinary
# one — a rule that was not encoded now is — but the item is unusual in this lane, because
# the engine DOES compute it. `engineering/column_base.py` grades IBC 1807.3.2.1 and the
# north entry's two canopy columns come out OVER, so the item sits here awaiting a SEAL in
# the sense that it awaits a redesign: `notes/entry_column_base_fixity.md` §6 lists the
# three closures. It leaves this lane when the shafts go deeper, the base is constrained at
# grade, the frame is braced, or — the fourth route, added 2026-09-20 — the house AUTHORS
# the §1806.3.4 judgement the verdict turns on where the two ends of the band straddle
# (`Post.isolated_pole_basis`, §6e). That fourth one is not a loophole and the difference is
# worth stating: it does not stamp anything, it supplies an INPUT the engine refuses to
# invent, it is graded (an empty basis and a non-short-term governing case are both refused),
# and it is printed into the limit state's own citation so no reader sees a passing embedment
# without learning it was claimed. Not when anybody stamps the current drawing, though,
# because `_authoring.engineered()` makes an authored spec unreachable under `Status.OVER` on
# purpose. The item's CHECK ID changed the same day — `structural.lateral_racking` ->
# `structural.column_base` — because a permit item matches by check id alone and this
# BLOCKING line was going red on the advisory `deck_post` findings that shared the old id.
# Note that "Deck beams outside the beam span table" STAYED at 7's roster and did not
# leave it when `glulam_beam` was re-registered the same day: it was already counted.
#
# RAISED 8 -> 9 on 2026-09-19: "Roof diaphragm and shear panel load path". The north entry
# canopy's frame shear stopped being loaded wholly onto its two cast columns and is shared
# with `W-BW-SCREEN` by relative rigidity (IBC 2018 §1604.4), which is what took
# `column_base/PT-BW-RE` from a FAIL at d/c 1.32 to a §1806.3.4 judgement at 1.02. That
# reduction is bought entirely from a deck that now has to BE a diaphragm — blocked, inside
# SDPWS Table 4.2.4's 4:1 (it is at exactly 4.00), with a chord at each end and a collector
# at each header — and `engineering/lateral_system.py` grades all of it. It leaves this lane
# when a licensed engineer stamps the load path, which is the ordinary exit and not a code
# change: there is no prescriptive table anywhere in the IRC for a diaphragm.
#
# RAISED 9 -> 14 on 2026-09-20, and nothing became less designed. Five kinds — base
# rotation, column heads, the veneer beam, the thermal breaks and the tiered apron — were
# already deferred on the register with no check naming them, so 26 items were invisible to
# the checklist. Each now has its own line. Holding this at 9 by keeping them off the
# checklist would be gaming the ratchet. `MAX_NON_BLOCKING_ITEMS` holds at 25: the new
# lines are engineered, so they land in this lane and not in staging.
#
# HELD at 14 on 2026-09-20 by two moves that cancel. +1: `veneer_anchor` became its own
# deferred line (the anchors were hiding inside `veneer_beam`'s deliverable, unnamed). -1:
# the SRW apron's five OVER findings are suppressed in catlin's preferences, so its line
# carries no engineered finding and reads UNKNOWN — and it BLOCKS, so both gates stay shut.
#
# RAISED 14 -> 15 on 2026-09-21, the reverse of the move above. The SRW apron (AB Stones)
# and the landing tie (HL35HDG, shifted) now PASS at draft, so their suppressions came off
# and both lines carry engineered findings again: nothing became less designed, two items
# now await only a seal. The thermal break's line stays suppressed, UNKNOWN and blocking.
#
# RAISED 15 -> 16 on 2026-09-22, the same shape of move again: the thermal-break line's five
# suppressions came off because basis 7 grades OK (formed-and-stripped boards, a stated
# slab-edge grade — free body §11j), so its line carries engineered findings instead of
# reading UNKNOWN. Nothing became less designed; one more item awaits only a seal — and this
# was the last BLOCKING line that was not PASS, so the draft permit print opens here.
# RAISED 16 -> 17 on 2026-09-22 for "Wall bracing — braced wall lines, panels and end
# conditions", and this one is NOT a house awaiting a seal. R602.10 is prescriptive and
# twelve of catlin's thirteen graded lines are ordinary table reads that PASS; the line that
# lands in this lane is `BWL-W-BW-SCREEN`, whose walls carry a `ShearPanelSpec`, so the
# braced-wall rule answers N/A with `Authority.ENGINEERED` and hands the verdict to
# `lateral_system/RF-BW-CANOPY` — an item that is already on the checklist under its own
# line. The permit item BLOCKS and is green, so no gate moved; what rose is the count of
# lines a reviewer can follow to an engineer's work.
# The KDAT roof-post calculation adds one separately traceable engineered item.
# RAISED 18 -> 19 on 2026-10-31 for "Flush band headers over wall openings", then FELL 19 -> 18 on
# 2026-11-23: D-B-SUNKEN's header is a 2-ply LSL rim header read off TJ-8000 p.7 (a published row,
# `structural.rim_header`), so `band_header/D-B-SUNKEN` left the register and nothing replaced it.
# The merged engineering lanes then measure 16 (reset to the measured count, 2026-11-23).
MAX_UNSEALED_ITEMS = {"mn-2020": 16}


def _engineered_labels(profile) -> set[str]:
    """Which of this profile's items the *reference house* answers by engineered design.

    Derived from catlin rather than declared on PermitItemSpec, deliberately: whether a
    requirement is engineered is a property of a house's geometry — 10 feet of unbalanced
    fill here, 3 feet next door — so a jurisdiction profile cannot know it in advance.
    """
    from typehaus.checks import evaluate_permit_checklist

    checklist = evaluate_permit_checklist(_report(CATLIN, profile.name), profile)
    return {item.label for item in checklist.engineered}


@pytest.mark.parametrize("profile", REFERENCE, ids=lambda p: p.name)
def test_the_non_gating_lane_only_shrinks(profile) -> None:
    engineered = _engineered_labels(profile)
    staged = [item.label for item in profile.permit_items
              if not item.blocking and item.label not in engineered]
    limit = MAX_NON_BLOCKING_ITEMS[profile.name]
    assert len(staged) <= limit, (
        f"{profile.name} has {len(staged)} non-gating permit items (limit {limit}): "
        f"{staged}. Flip one to blocking, or state why the limit rises."
    )


@pytest.mark.parametrize("profile", REFERENCE, ids=lambda p: p.name)
def test_the_unsealed_lane_only_shrinks(profile) -> None:
    """Engineered items awaiting a calculation or a seal — a ratchet, like the lane above.

    Each of the four leaves this lane in the commit that registers its calculation in
    `typehaus/engineering/`, at which point it can gate at draft. `haus engineering` is
    the worklist.
    """
    unsealed = sorted(_engineered_labels(profile))
    limit = MAX_UNSEALED_ITEMS[profile.name]
    assert len(unsealed) <= limit, (
        f"{profile.name} has {len(unsealed)} engineered permit items awaiting a "
        f"calculation or a seal (limit {limit}): {unsealed}."
    )


def test_r401_3_is_actually_on_the_checklist() -> None:
    """The specific drift this test was written for: both R401.3 checks are registered and
    the coverage statement names lot drainage, but no permit item referenced them."""
    covered = get_profile(DEFAULT_PROFILE_NAME).permit_check_ids()
    assert {"code.R401_3_grading", "code.R401_3_impervious"} <= covered


def test_an_unknown_profile_name_is_refused() -> None:
    """`--profile wi-2024` used to silently evaluate the house against Minnesota."""
    with pytest.raises(UnknownProfile) as exc:
        get_profile("wi-2024")
    assert "mn-2020" in str(exc.value)  # the error lists what this build does define


def test_the_report_records_which_checks_ran(starter_dir) -> None:
    """A check emitting no findings is indistinguishable from one that never ran, so
    `ran` is what any honest coverage claim has to rest on."""
    from typehaus.checks import run
    from typehaus.source import load_plan

    result = load_plan(starter_dir)
    assert result.plan is not None
    report = run(result.plan, starter_dir)
    assert set(report.ran) == _registered_ids()
    assert len(report.ran) == len(set(report.ran))


def test_the_default_profile_states_a_climate_table() -> None:
    """The energy check reads ``profile.climate``; a profile without one must report
    UNKNOWN rather than silently applying Minnesota's numbers."""
    assert get_profile(DEFAULT_PROFILE_NAME).climate is not None


# --- engineered coverage ---------------------------------------------------------------
#
# The static coverage test above is scoped to Tier.CODE, so an engineered requirement —
# a 10' cantilever retaining wall, a round column on a belled pier, an I-joist rafter, a
# trussed garage roof — can carry the submittal on no permit line at all, invisible to a
# reviewer reading the checklist.
#
# This test closes that hole *dynamically*, because it has to be: whether a requirement is
# engineered is a property of a particular house's geometry (10 feet of unbalanced fill
# here, 3 feet next door), so no static scrape of the registry can answer it. It runs both
# reference houses and demands that every finding claiming Authority.ENGINEERED is on a
# permit item or explicitly excluded with a reason.

@pytest.mark.parametrize("profile", REFERENCE, ids=lambda p: p.name)
@pytest.mark.parametrize("house", ["catlin", "starter"])
def test_every_engineered_finding_is_on_a_permit_item(profile, house) -> None:
    from typehaus.findings import Authority

    report = _report(CATLIN if house == "catlin" else STARTER, profile.name)

    covered = profile.permit_check_ids()
    excluded = {check_id for check_id, _reason in profile.permit_exclusions}
    orphans = sorted({finding.check_id for finding in report.findings
                      if finding.authority is Authority.ENGINEERED
                      and finding.check_id not in covered
                      and finding.check_id not in excluded})
    assert not orphans, (
        f"{profile.name}/{house}: these checks report findings that rest on engineered "
        f"design, and they are on no permit item and in no exclusion list. Engineered work "
        f"a reviewer cannot see on the checklist is the exact drift this file exists to "
        f"stop: {orphans}"
    )


@pytest.mark.parametrize("profile", REFERENCE, ids=lambda p: p.name)
@pytest.mark.parametrize("house", ["catlin", "starter"])
def test_every_engineered_finding_names_an_item_a_signoff_could_cover(profile, house) -> None:
    """An ENGINEERED verdict with no item id is the old prose handoff wearing a new label.

    The whole gain of the register is that the outstanding work has a *name* — an id in
    ``<kind>/<element-tag>`` form that ``engineering.toml`` can put a seal over. A finding
    that claims the authority and names nothing gives a reader no more than the paragraph
    it replaced.
    """
    from typehaus.findings import Authority

    report = _report(CATLIN if house == "catlin" else STARTER, profile.name)

    nameless = [finding.check_id for finding in report.findings
                if finding.authority is Authority.ENGINEERED and not finding.engineering_item]
    assert not nameless, nameless

    malformed = [finding.engineering_item for finding in report.findings
                 if finding.engineering_item
                 and finding.engineering_item.count("/") != 1]
    assert not malformed, malformed


def test_a_fresh_seal_over_a_failing_item_does_not_open_the_final_gate() -> None:
    """``freshness()`` answers a question about the fingerprint, not about the answer.

    A signoff pinned to the model as it stands is FRESH whatever the calculation found —
    ``register.freshness()`` never reads ``record.status``. So without the ``Result.FAIL``
    clause in :attr:`PermitChecklistItem.sealed`, an owner who stamps a wall this engine
    computes at FS 0.80 against the 1.5 IRC R404.4 requires opens ``haus print --sealed``
    over it. That is the same lie the screening note's §6 refuses to author into
    ``FoundationWall.engineering_spec``, relocated into ``engineering.toml``.

    A FAIL is not sealable by anyone. An engineer's stamp covers a calculation this engine
    *cannot* do; it does not overrule one this engine did and failed.
    """
    from typehaus.checks.permit import PermitChecklist, PermitChecklistItem
    from typehaus.engineering.fingerprint import Freshness
    from typehaus.findings import Authority, Result

    def line(result: Result, **fields) -> PermitChecklistItem:
        return PermitChecklistItem(
            label="Foundation walls", result=result, detail="", **fields,
            check_ids=("structural.foundation_unbalanced_fill",),
            authority=Authority.ENGINEERED,
            engineering_items=("retaining_wall/W-SG-E2",),
            seal=Freshness.FRESH,
        )

    assert line(Result.PASS).sealed
    assert not line(Result.FAIL).sealed
    # And the whole gate follows the line, so the FAIL cannot be stamped past.
    assert not PermitChecklist(profile_name="mn-2020", items=(line(Result.FAIL),)).sealed
    assert PermitChecklist(profile_name="mn-2020", items=(line(Result.PASS),)).sealed
    # Suppressing it opens the draft gate and not this one.
    aside = PermitChecklist(profile_name="mn-2020", items=(
        line(Result.UNKNOWN, blocking=False, set_aside=1),))
    assert aside.ok and not aside.sealed and aside.unsealed == aside.items


def test_a_prescriptive_failure_is_not_sealed_either() -> None:
    """The clause is on ``result``, not on ``authority`` — a red line is a red line."""
    from typehaus.checks.permit import PermitChecklistItem
    from typehaus.findings import Authority, Result

    item = PermitChecklistItem(
        label="Header spans", result=Result.FAIL, detail="", check_ids=("x",),
        authority=Authority.PRESCRIPTIVE)
    assert not item.sealed


# --- every kind on a line ---------------------------------------------------------------
#
# Register-only kinds, each with the reason it has no permit line of its own. Anything else
# `haus engineering` lists must reach the checklist through some check's findings, or its
# item is invisible to the permit gate — which is how 26 deferred items sat outside it.
_REGISTER_ONLY = {
    "roof_beam": "graded against the authored snow; its roof's lines carry the frame",
    "retaining_system": "the court's closed loop; its walls' own line carries each member",
}


def test_every_register_only_kind_is_registered() -> None:
    """A retired kind left here would excuse nothing and hide the retirement."""
    from typehaus.engineering import registered_kinds

    assert set(_REGISTER_ONLY) <= set(registered_kinds()), (
        sorted(set(_REGISTER_ONLY) - set(registered_kinds())))


def test_every_engineering_kind_reaches_a_permit_item(catlin_plan) -> None:
    from typehaus.checks.registry import run_checks
    from typehaus.checks.run import build_context
    from typehaus.engineering import registered_kinds

    profile = get_profile(DEFAULT_PROFILE_NAME)
    # Its own context, not `catlin_ctx`: the suppression is lifted on it below.
    ctx, _ = build_context(catlin_plan, CATLIN)
    # Asked with `[checks] suppress` LIFTED: this is a question about the profile's wiring,
    # and catlin suppresses real findings (preferences.toml `[checks] suppress`).
    # A suppressed item does drop off its line — that is the suppression's cost, not a
    # wiring gap.
    from dataclasses import replace

    ctx.preferences = replace(ctx.preferences, suppressed=frozenset())
    report = run_checks(ctx, None)
    covered = profile.permit_check_ids()
    on_a_line = {f.engineering_item for f in report.findings
                 if f.engineering_item and f.check_id in covered}
    invisible = sorted(item for item in ctx.engineering
                       if item.split("/", 1)[0] in registered_kinds()
                       and item.split("/", 1)[0] not in _REGISTER_ONLY
                       and item not in on_a_line)
    assert not invisible, (
        f"these engineering items reach no permit line — a deferral nobody can see on the "
        f"checklist reads as a design with nothing outstanding: {invisible}")
pytestmark = pytest.mark.slow
