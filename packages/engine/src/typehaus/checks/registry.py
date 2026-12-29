"""Checks registry — one registry, two invokers (pytest plugin + `haus check`).

A check is a pure function ``(CheckContext) -> list[Finding]`` registered via decorator
under a tier. Rule *results* are tri-state (#32): findings carry PASS/FAIL/UNKNOWN and
UNKNOWN is counted in its own column, never folded into passes.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, TypeVar

from typehaus.checks.crash import crash_finding
from typehaus.engineering import memo
from typehaus.engineering.item import EngineeringRecord
from typehaus.engineering.register import EngineeringRegister
from typehaus.engineering.registry import NO_ENGINEERING
from typehaus.findings import Authority, Finding, HouseInputError, Result, Severity
from typehaus.jurisdictions import JurisdictionProfile
from typehaus.jurisdictions.books import ANY, IRC, TITLES
from typehaus.model.plan import PlanModel
from typehaus.preferences import Preferences
from typehaus.resolve.model import ResolvedModel


class Tier(Enum):
    INTEGRITY = "integrity"
    CODE = "code"
    ADVISORY = "advisory"
    STRUCTURAL = "structural"
    BUILDING_SCIENCE = "building_science"


@dataclass
class CheckContext:
    plan: PlanModel
    model: ResolvedModel
    preferences: Preferences
    profile: JurisdictionProfile
    resolve_findings: list[Finding] = field(default_factory=list)
    #: The engineering suite's results, keyed ``<kind>/<element-tag>``. Lazily memoising,
    #: so ``haus check --tier code`` never pays to design a retaining wall; every lookup
    #: succeeds, returning a NO_CALC record where nothing is registered. Built in
    #: ``checks/run.py::build_context`` so ``run``, ``run_from_model`` and the pytest
    #: plugin share one construction point. Defaults to an empty map for the handful of
    #: test fixtures that build a context by hand.
    engineering: Mapping[str, EngineeringRecord] = field(default_factory=lambda: NO_ENGINEERING)
    #: The house's ``engineering.toml``. Absent file -> empty register, never an error.
    engineering_register: EngineeringRegister = field(default_factory=EngineeringRegister)


CheckFn = Callable[[CheckContext], list[Finding]]
_REGISTRY: dict[Tier, list[tuple[str, CheckFn]]] = {t: [] for t in Tier}
_BOOKS: dict[str, str] = {}


def check(tier: Tier, check_id: str, *,
          requires: str | None = None) -> Callable[[CheckFn], CheckFn]:
    """Register a rule. ``requires`` is the code book it is read from
    (``jurisdictions.books``): the IRC for a CODE check that names none, no book for the other
    tiers. It runs only for a place that adopts the book."""
    book = requires if requires is not None else IRC if tier is Tier.CODE else ANY
    if book and book not in TITLES:
        raise ValueError(f"{check_id} requires {book!r}, which is no book in jurisdictions.books")

    def deco(fn: CheckFn) -> CheckFn:
        _REGISTRY[tier].append((check_id, fn))
        _BOOKS[check_id] = book
        return fn

    return deco


def book_of(check_id: str) -> str:
    """The code book a registered check is read from; ``""`` where it needs none."""
    return _BOOKS.get(check_id, ANY)


def registered(tier: Tier | None = None) -> list[tuple[str, CheckFn]]:
    if tier is not None:
        return list(_REGISTRY[tier])
    return [pair for t in Tier for pair in _REGISTRY[t]]


@dataclass(frozen=True)
class ResultTally:
    """One bucket per :class:`Result`, plus how many findings rest on engineered design.

    ``engineered`` cuts across the others rather than partitioning them — it is an
    :class:`Authority`, not a verdict — so it is *not* included in :attr:`total`.
    """

    passed: int = 0
    failed: int = 0
    unknown: int = 0
    not_applicable: int = 0
    advisory: int = 0
    engineered: int = 0

    @property
    def total(self) -> int:
        """Encoded rules that produced a verdict. ``engineered`` is orthogonal, not a bucket."""
        return self.passed + self.failed + self.unknown + self.not_applicable + self.advisory


@dataclass
class CheckReport:
    findings: list[Finding]
    # The check ids that actually ran. A CODE or STRUCTURAL check always returns a finding
    # (tests/test_every_check_answers.py names the few that do not); an INTEGRITY or ADVISORY
    # one may be silent, and only this tells its silence from never having run.
    ran: tuple[str, ...] = ()
    # Carried through from the context so the *final* permit gate can be evaluated from a
    # report alone. A finding says "this rests on engineered design"; only the register can
    # say whether a PE has sealed it and whether that seal still matches the model, and a
    # caller holding a report and no context (the cover sheet is exactly that caller) would
    # otherwise have to rebuild the whole world to ask.
    engineering: Mapping[str, EngineeringRecord] = field(default_factory=lambda: NO_ENGINEERING)
    engineering_register: EngineeringRegister = field(default_factory=EngineeringRegister)
    #: What ``[checks] suppress`` took out of ``findings``. The permit gate and the inspections
    #: read it, so a line with a finding set aside never reads as passed.
    suppressed: list[Finding] = field(default_factory=list)
    #: ``(check id, book)`` for each check left out because the place does not adopt its book.
    not_run: tuple[tuple[str, str], ...] = ()

    def not_run_by_book(self) -> dict[str, tuple[str, ...]]:
        """What the place's books left out, one entry a book."""
        books = dict.fromkeys(book for _check_id, book in self.not_run)
        return {book: tuple(check_id for check_id, needs in self.not_run if needs == book)
                for book in books}

    def not_run_lines(self) -> list[str]:
        """The same as sentences, for a printed report."""
        return [f"not run, because this place does not adopt {TITLES[book]}: {', '.join(ids)}"
                for book, ids in self.not_run_by_book().items()]

    def counts(self) -> ResultTally:
        """Rule-result counts (#32), one bucket per :class:`Result` member.

        Deliberately not a 3-tuple: a form that falls through to ``else: p += 1`` would
        silently count every ``NOT_APPLICABLE`` as a pass — the exact sin #32 exists to
        forbid — without a single test failing. A tally that names its buckets cannot
        acquire that bug when a member is added.
        """
        tally = {result: 0 for result in Result}
        engineered = 0
        for finding in self.findings:
            tally[finding.result] += 1
            if finding.authority is Authority.ENGINEERED:
                engineered += 1
        return ResultTally(
            passed=tally[Result.PASS],
            failed=tally[Result.FAIL],
            unknown=tally[Result.UNKNOWN],
            not_applicable=tally[Result.NOT_APPLICABLE],
            advisory=tally[Result.ADVISORY],
            engineered=engineered,
        )

    @property
    def errors(self) -> list[Finding]:
        return [x for x in self.findings if x.severity is Severity.ERROR]

    @property
    def ok(self) -> bool:
        return not self.errors


def _suppressed(finding: Finding, suppressed: frozenset[str]) -> bool:
    """Whether the house has asked for this finding to be dropped — see ``Preferences``."""
    if finding.check_id in suppressed:
        return True
    return any(f"{finding.check_id}:{tag}" in suppressed for tag in finding.element_tags)


_T = TypeVar("_T")
#: A scratch dict that lives for exactly one :func:`run_scope` — see :func:`shared`.
_RUN_SCOPE: ContextVar[dict[Any, Any] | None] = ContextVar("_RUN_SCOPE", default=None)


@contextmanager
def run_scope() -> Iterator[None]:
    """One pass over a model nothing edits: a ``run_checks`` call, or a sheet asking several
    rules at once. The calculations (``engineering.memo``) share across kinds for it too."""
    token = _RUN_SCOPE.set({})
    try:
        with memo.scope():
            yield
    finally:
        _RUN_SCOPE.reset(token)


def shared(ctx: CheckContext, key: str, fn: Callable[[], _T]) -> _T:
    """``fn()``, computed once per :func:`run_scope` for this ``ctx``; outside one, just ``fn()``.

    Deliberately not cached on the model or the context: tests mutate and ``copy.copy``
    those, and a stale derived value there would silently change a verdict. Within one run
    nothing mutates underneath it. ``fn`` must return something its callers only read.
    """
    scope = _RUN_SCOPE.get()
    if scope is None:
        return fn()
    slot = (id(ctx), key)
    if slot not in scope:
        scope[slot] = (ctx, fn())  # holding ctx keeps its id from being reused
    return scope[slot][1]


def run_checks(ctx: CheckContext, tier: Tier | None = None, *,
               only: str | Iterable[str] | None = None,
               pause: Callable[[], object] | None = None) -> CheckReport:
    """Run every registered check (of the given tier) plus resolve-time findings.

    ``only`` restricts the run to those *registered* ids (``ran`` says which ran). An id not
    registered in the tier raises: a typo would otherwise make an absence assertion pass.

    ``pause`` is called before each check: a server holds a background run there while
    someone waits for a build, since both want the one interpreter.

    A check whose book the place does not adopt is left out and named in ``not_run``. A
    finding's ``code_ref`` is put in the place's own words (``JurisdictionProfile.cite``).
    """
    checks = registered(tier)
    if only is not None:
        wanted = {only} if isinstance(only, str) else set(only)
        unknown = wanted - {check_id for check_id, _fn in checks}
        if unknown:
            raise ValueError(f"only= names unregistered check ids: {sorted(unknown)}")
        checks = [pair for pair in checks if pair[0] in wanted]
    # Resolve findings are outside the registered tiers. When a caller selects registered
    # ids, keep the result scoped to those ids instead of leaking unrelated integrity
    # findings into an otherwise filtered report.
    raised = [] if only is not None else ctx.resolve_findings
    suppressed = ctx.preferences.suppressed
    findings: list[Finding] = []
    set_aside: list[Finding] = []

    def sort(found: Iterable[Finding]) -> None:
        for finding in found:
            local = ctx.profile.cite(finding.code_ref)
            if local != finding.code_ref:
                finding = finding.model_copy(update={"code_ref": local})
            (set_aside if _suppressed(finding, suppressed) else findings).append(finding)

    sort(raised)
    ran: list[str] = []
    not_run: list[tuple[str, str]] = []
    with run_scope():
        for check_id, fn in checks:
            book = _BOOKS.get(check_id, ANY)
            if book and book not in ctx.profile.books:
                not_run.append((check_id, book))
                continue
            ran.append(check_id)
            if pause is not None:
                pause()
            try:
                found = list(fn(ctx))
            except HouseInputError:
                raise   # a refused house file, not a crash: said once, for its author
            except Exception as exc:  # noqa: BLE001 - one crash must not lose the report
                found = [crash_finding(check_id, exc)]
            sort(found)
    return CheckReport(findings=findings, ran=tuple(ran),
                       engineering=ctx.engineering,
                       engineering_register=ctx.engineering_register,
                       suppressed=set_aside, not_run=tuple(not_run))
