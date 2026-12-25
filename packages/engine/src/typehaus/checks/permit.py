"""Declared permit-submittal gate (M3 WP3.8).

The checklist itself is *not* here: it is declared by the jurisdiction profile
(:mod:`typehaus.jurisdictions`), and this module only turns registry results into it.
While the list lived here it drifted from the registry — two registered R401.3 checks were
on no line of it — and a second jurisdiction would have meant an `if profile == ...` here.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from typehaus.checks.registry import CheckReport
from typehaus.engineering.fingerprint import SETTLED, Freshness
from typehaus.engineering.register import EngineeringRegister, Signoff
from typehaus.findings import (
    GATE_OK,
    Authority,
    Finding,
    Result,
    Severity,
    fold_set_aside,
)
from typehaus.jurisdictions import JurisdictionProfile, PermitItemSpec
from typehaus.jurisdictions.books import TITLES


@dataclass(frozen=True)
class PermitChecklistItem:
    """One transparent, narrowly-scoped permit-submittal requirement."""

    label: str
    result: Result
    detail: str
    check_ids: tuple[str, ...]
    # Mirrors PermitItemSpec.blocking — see the reasoning there. A non-blocking item is
    # evaluated and printed exactly like any other; it just does not hold the gate shut.
    blocking: bool = True
    # Derived from the matched findings, never declared by the profile: whether *this*
    # house's geometry puts the requirement outside the prescriptive path is a fact about
    # 7 feet of unbalanced fill here and 3 feet next door, so a jurisdiction profile cannot
    # know it in advance and PermitItemSpec deliberately gains nothing.
    authority: Authority = Authority.PRESCRIPTIVE
    # The engineering item ids behind this line, when it is ENGINEERED — what a seal in
    # engineering.toml has to cover for the final gate to open.
    engineering_items: tuple[str, ...] = ()
    # How the seals on those items stand *right now*. The worst of them, since one stale
    # item on a line of four is a stale line. None on a prescriptive item, which has no
    # seal to be fresh or otherwise.
    seal: Freshness | None = None
    # Who sealed it, for the sheet's credit line. Only set when every item on this line is
    # covered by one and the same signoff — the common case, and the only one a single
    # credit line can honestly letter.
    signoff: Signoff | None = None
    # Every distinct state behind ``seal``, for printed words only: the worst one hides a
    # stale seal beside an unsealed item. The gate reads ``seal``.
    seal_states: frozenset[Freshness] = frozenset()
    # Failing or unknown findings the house suppresses on this line. Where nothing else is open
    # the line reads UNKNOWN and is not ``blocking``: it prints open, and never as passed.
    set_aside: int = 0
    # The books, in words, that leave part of this line ungraded because the place does not
    # adopt them, where nothing else is open. Reads UNKNOWN, prints open, and does not gate.
    left_out: tuple[str, ...] = ()
    # Mirror PermitItemSpec.plain and .closed_by.
    plain: str = ""
    closed_by: str = ""

    @property
    def name(self) -> str:
        """The line as a sheet prints it."""
        return self.plain or self.label

    @property
    def stale(self) -> bool:
        """Whether any seal on this line is out of date."""
        return self.seal is Freshness.STALE or Freshness.STALE in self.seal_states

    @property
    def sealed(self) -> bool:
        """Whether this line satisfies the *final* gate.

        A prescriptive item needs no seal and so always does. An engineered one needs a
        signoff that is FRESH: not merely present. UNPINNED is deliberately not enough — a
        stamp with no fingerprint behind it cannot go stale, so it says nothing at all
        about the model in front of the reader, and treating it as final would make the
        seal a decoration.

        **And a FAILing line is never sealed, however fresh the stamp.** ``freshness()``
        answers "does this signoff still describe this model", which is a question about
        the *fingerprint* and not about the answer — so a signoff pinned to a wall the
        engine computes at FS 0.80 is perfectly fresh and perfectly wrong. Without this
        clause a ``[[signoff]]`` over a red item opens ``haus print --sealed``, which is
        the one thing the final gate exists to prevent. It mirrors what
        ``_authoring.engineered()`` already does by making its ``authored`` branch
        unreachable under ``Status.OVER``: an engineer's stamp can cover a calculation
        this engine cannot do, and it cannot cover one this engine did and failed.

        Suppressing that failure does not make it sealable: an engineered line with a finding
        set aside is not sealed either, though it does not hold the draft gate.
        """
        if self.result is Result.FAIL:
            return False
        if self.authority is not Authority.ENGINEERED:
            return True
        if self.set_aside:
            return False
        # ACCEPTED counts, and it is the only state besides FRESH that does: an outside
        # designer's sealed document, pinned to its own revision and digest, is what a
        # deferred item can ever have. Before it existed the documented deferral workflow
        # could not finish — the seal read UNPINNED and UNPINNED opens nothing.
        return self.seal in SETTLED


@dataclass(frozen=True)
class PermitChecklist:
    """The gate intentionally covers only checks this engine actually evaluates."""

    profile_name: str
    items: tuple[PermitChecklistItem, ...]

    @property
    def ok(self) -> bool:
        """The **draft** gate — semantics unchanged, plus N/A.

        An engineered item satisfies this on its own local calculation alone: that is
        exactly the requirement that draft approval permits a permit-ready printoff. The
        seal is the *separate*, final gate — see :attr:`sealed`.

        N/A satisfies it because a requirement whose governed condition does not exist in
        this building has nothing left to answer.
        """
        return all(item.result in GATE_OK for item in self.items if item.blocking)

    @property
    def sealed(self) -> bool:
        """The **final** gate: :attr:`ok`, *and* every engineered item FRESH-sealed, with
        nothing on it set aside.

        Strictly stronger than :attr:`ok`, and separate from it on purpose. ``haus print``
        goes on gating at :attr:`ok` — a draft approval is exactly what permits a
        permit-ready printoff, and holding the printer hostage until a PE has signed would
        make the engine useless for the months before one does. ``haus print --sealed`` is
        the submittal gate.
        """
        # Every engineered item, blocking or not. A requirement in the staging lane is
        # still a requirement a professional has to sign; "not yet gating" is a statement
        # about this engine's confidence in its own rule, not about whether a 10-foot
        # cantilever retaining wall needs a stamp before anyone pours it.
        return self.ok and not self.unsealed

    @property
    def unsealed(self) -> tuple[PermitChecklistItem, ...]:
        """Engineered items still waiting on a fresh professional seal, or on a finding the
        house set aside."""
        return tuple(item for item in self.engineered if not item.sealed)

    @property
    def stale_seals(self) -> tuple[PermitChecklistItem, ...]:
        """Items sealed once, whose model or calculation has moved since."""
        return tuple(item for item in self.items if item.stale)

    @property
    def engineered(self) -> tuple[PermitChecklistItem, ...]:
        """Items whose verdict rests on an engineered design rather than a prescriptive table."""
        return tuple(item for item in self.items if item.authority is Authority.ENGINEERED)

    @property
    def under_review(self) -> tuple[PermitChecklistItem, ...]:
        """Items that are encoded and running but not yet gating."""
        return tuple(item for item in self.items if not item.blocking)


def evaluate_permit_checklist(report: CheckReport,
                              profile: JurisdictionProfile | str) -> PermitChecklist:
    """Turn the registry results into the profile's gate without hiding unknowns.

    A suppressed finding keeps its line open without gating it (``findings.fold_set_aside``),
    and so does a book the place does not adopt (``_only_left_out``).
    Advisory, building-science, and engineered-header results stay in the full report but
    do not make a false claim that a prescriptive permit review evaluated them.

    ``profile`` accepts a name for callers that still pass one; the profile object is the
    real input, since it carries the checklist.

    Note that :attr:`PermitChecklist.ok` is strict — an UNKNOWN blocks, because "we could not
    evaluate this" is not a permit-ready answer. The checks-as-tests plugin deliberately
    takes the looser view (UNKNOWN passes) for the day-to-day inner loop; see its docstring.
    """
    if isinstance(profile, str):
        from typehaus.jurisdictions import get_profile

        profile = get_profile(profile)
    items = [replace(_item_from_findings(spec.label, spec.check_ids, report,
                                         blocking=spec.blocking, place=profile.name),
                     plain=spec.plain, closed_by=spec.closed_by)
             for spec in profile.permit_items if not _nothing_to_grade(spec, report)]
    skipped = {check_id for check_id, _book in report.not_run}
    if not any(spec.blocking and not (spec.check_ids and set(spec.check_ids) <= skipped)
               for spec in profile.permit_items):
        # With no requirement of its own to meet, the gate would open on a house nobody reviewed.
        items.append(PermitChecklistItem(
            "Permit checklist", Result.UNKNOWN,
            f"profile {profile.name} lists no permit requirement that must pass"
            + (" and that its books let this engine grade" if skipped else ""), ()))
    items.append(replace(_other_errors_item(report, profile.permit_check_ids()),
                         plain="Design check: a part that does not fit, or a joint with no "
                               "detail"))
    return PermitChecklist(profile_name=profile.name, items=tuple(items))


def _nothing_to_grade(spec: PermitItemSpec, report: CheckReport) -> bool:
    """A ``when_found`` line whose checks all ran and found nothing to say."""
    return (spec.when_found and set(spec.check_ids) <= set(report.ran)
            and not any(finding.check_id in spec.check_ids
                        for finding in (*report.findings, *report.suppressed)))


def _only_left_out(check_ids: tuple[str, ...], every: list[Finding],
                   report: CheckReport) -> bool:
    """Is a book the place does not adopt the one reason this line is unanswered?

    ``CheckReport.not_run`` is filled from the place's books alone, before a check is called; a
    check that crashed, was not selected or is not registered is never in it. So every other
    check on the line must have run, and what they found must pass with nothing set aside.
    """
    others = set(check_ids) - {check_id for check_id, _book in report.not_run}
    if not others:
        return not every
    answered = set(report.ran) | {finding.check_id for finding in every}
    return (others <= answered and bool(every)
            and all(finding.result in GATE_OK for finding in every))


def _item_from_findings(label: str, check_ids: tuple[str, ...], report: CheckReport,
                        *, blocking: bool = True, place: str = "this place",
                        ) -> PermitChecklistItem:
    matched = [finding for finding in report.findings if finding.check_id in check_ids]
    suppressed = [finding for finding in report.suppressed if finding.check_id in check_ids]
    # A suppressed engineered item still wants its seal.
    every = matched + suppressed
    authority = (Authority.ENGINEERED
                 if any(x.authority is Authority.ENGINEERED for x in every)
                 else Authority.PRESCRIPTIVE)
    items = tuple(sorted({x.engineering_item for x in every if x.engineering_item}))
    seal, signoff, states = _seal_state(items, report)
    # Precedence lives in ``findings.fold_results`` — the inspection board asks the same
    # question of the same registry, and two copies of it would be two definitions of what
    # a passing line is.
    fold = fold_set_aside(matched, suppressed)
    result, detail = fold.result, fold.detail
    held = blocking and not fold.only_set_aside
    left_out = [book for check_id, book in report.not_run if check_id in check_ids]
    books = tuple(TITLES[book] for book in dict.fromkeys(left_out))
    open_only = bool(books) and _only_left_out(check_ids, every, report)
    if books and result is not Result.FAIL:
        # Part of the line was never looked at, whatever the rest of it found.
        why = f"not graded here: {place} does not adopt {' or '.join(books)}"
        if not open_only:
            also = detail if result is Result.UNKNOWN else "another check on it did not run"
            why = f"{also}; {why}"
        detail = why
        result, held = Result.UNKNOWN, blocking and not open_only
    return PermitChecklistItem(label, result, detail, check_ids,
                               held, authority, items, seal,
                               signoff, states, fold.set_aside,
                               books if open_only else ())


#: Worst-first. One stale item on a line of four makes the whole line stale, and an
#: unsealed one outranks an unpinned one because it is the further from done.
#: ``UNPINNABLE`` sits with ``STALE``: both are a seal in the file that the gate must not
#: honour, and both are worse than a plain absence because they read as done.
_SEAL_ORDER = (Freshness.UNSEALED, Freshness.UNPINNABLE, Freshness.STALE,
               Freshness.UNPINNED, Freshness.ACCEPTED, Freshness.FRESH)


def _seal_state(items: tuple[str, ...], report: CheckReport,
                ) -> tuple[Freshness | None, Signoff | None, frozenset[Freshness]]:
    """How the seals on one permit line's engineering items stand right now."""
    if not items:
        return None, None, frozenset()
    register: EngineeringRegister = report.engineering_register
    states: list[Freshness] = []
    signoffs: set[str] = set()
    found: Signoff | None = None
    for item in items:
        record = report.engineering[item]
        state, signoff = register.freshness(record)
        states.append(state)
        if signoff is not None:
            signoffs.add(signoff.id)
            found = signoff
    worst = min(states, key=_SEAL_ORDER.index)
    # One credit line can only name one engineer. Two signoffs on a line is a real and
    # legitimate arrangement; it just is not something a single "sealed by" can letter.
    return worst, (found if len(signoffs) == 1 else None), frozenset(states)


OTHER_ERRORS = "Other model errors"


def _other_errors_item(report: CheckReport, covered: frozenset[str]) -> PermitChecklistItem:
    """The catch-all line: model errors, from any tier, that no other checklist item answers.

    ``covered`` matters more than it looks: sweeping up *every* ERROR-severity finding would
    double-count a check on a deliberately non-gating item — its ERROR-severity FAIL would
    land here too, and this item is always blocking, so the staging lane would silently
    block the gate anyway. A finding that already has a line of its own is reported there,
    once.
    """
    def uncovered(findings: list[Finding]) -> list[Finding]:
        return [finding for finding in findings
                if finding.check_id not in covered
                and (finding.severity is Severity.ERROR
                     or finding.check_id == "integrity.condition_coverage")]

    ids = ("integrity.*",)
    if relevant := uncovered(report.findings):
        named = ", ".join(sorted({finding.check_id for finding in relevant}))
        return PermitChecklistItem(OTHER_ERRORS, Result.FAIL, f"{named}: {relevant[0].message}"
                                   + (f" (and {len(relevant) - 1} more)" if relevant[1:] else ""),
                                   ids)
    fold = fold_set_aside([], uncovered(report.suppressed))
    if fold.set_aside:
        return PermitChecklistItem(OTHER_ERRORS, fold.result, fold.detail, ids, blocking=False,
                                   set_aside=fold.set_aside)
    return PermitChecklistItem(
        OTHER_ERRORS, Result.PASS,
        "no blocking model errors or uncovered boundary conditions", ids)
