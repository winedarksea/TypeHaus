"""Shared Finding model — the one structured failure surface.

Used by the dialect linter, the resolver, and every checks tier so that build errors,
`haus check`, and pytest all speak the same language and point at source.
"""

from __future__ import annotations

import traceback
from enum import Enum
from pathlib import Path
from typing import NamedTuple

from pydantic import BaseModel, ConfigDict


class HouseInputError(ValueError):
    """A house file or a flag says something the engine refuses; the message is for its author.

    The CLI prints it as one line (``cli/_shared.HausGroup``) instead of a traceback.
    """


class Severity(Enum):
    ERROR = "error"
    WARN = "warn"


class Result(Enum):
    """Rule verdict (#32): a rule that cannot evaluate is UNKNOWN, never a pass.

    ``NOT_APPLICABLE`` is the fourth *verdict* — "the condition this rule governs does not
    exist in this building" — and is deliberately not an UNKNOWN. #32's contract is intact:
    a rule that could not evaluate still reports UNKNOWN and is still never counted as a
    pass; N/A is a different sentence, and one that must be **earned**. A check may only
    return it where the model positively establishes absence ("no masonry guard anywhere in
    the plan"). "No dryer is modeled" in a house that has a laundry is a real gap — UNKNOWN.

    ``FAIL`` means something is wrong: a code or listing breach, a structural or safety
    shortfall, a part that will not fit, reach, open or work, a physical clash, or a
    contradiction or missing piece in the model that would make a drawing or a bill wrong.

    ``ADVISORY`` is an unmet recommendation: the house is legal and works as drawn, and an
    owner may reasonably say no (consistency, comfort, tidiness, cost, taste, resale). It has
    its own tally and blocks nothing. In doubt it is a FAIL, and a CODE or STRUCTURAL rule, a
    maker's requirement and anything on a permit line or an inspection always is. A check
    with both kinds splits them finding by finding (:func:`defect`, :func:`recommendation`).
    """

    ADVISORY = "advisory"
    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"
    NOT_APPLICABLE = "not_applicable"


#: Worst first, for a reader folding several findings on one key.
RESULT_RANK = {Result.FAIL: 0, Result.UNKNOWN: 1, Result.ADVISORY: 2, Result.PASS: 3,
               Result.NOT_APPLICABLE: 4}


class Authority(Enum):
    """*Where the verdict's authority comes from* — orthogonal to the verdict itself.

    "An engineer owns this" is not a fourth answer alongside pass/fail/can't-tell: once a
    retaining wall is computed the verdict is PASS or FAIL like any other, and what differs
    is that the governing authority is ACI 318 via this engine's own calculation rather than
    IRC Table R404.1.2(8). Folding it into :class:`Result` would leave nowhere to say "the
    column check on PT-SG-FCOL came out at 1.34 — this post is undersized", so it rides
    beside the result, mirroring the severity-vs-result split argued for below.
    """

    PRESCRIPTIVE = "prescriptive"
    ENGINEERED = "engineered"


class SourceLoc(BaseModel):
    model_config = ConfigDict(frozen=True)

    file: str
    line: int
    column: int = 0

    def __str__(self) -> str:
        return f"{self.file}:{self.line}"


class Finding(BaseModel):
    """A single structured finding that points at source."""

    model_config = ConfigDict(frozen=True)

    severity: Severity
    check_id: str
    message: str
    element_tags: tuple[str, ...] = ()
    code_ref: str | None = None
    source_loc: SourceLoc | None = None
    fix_hint: str | None = None
    result: Result = Result.FAIL
    authority: Authority = Authority.PRESCRIPTIVE
    #: When ``authority`` is ENGINEERED, the engineering-register item id this verdict came
    #: from — ``"<kind>/<element-tag>"``, e.g. ``"retaining_wall/W-SG-E2"``. It is what a
    #: seal in ``engineering.toml`` has to cover, and it is deliberately *not* ``code_ref``:
    #: an engineered finding still cites the standard it was computed against (ACI 318-19
    #: §13.3), and one field cannot hold both without one of them lying.
    engineering_item: str | None = None

    def render(self) -> str:
        """One line, leading with the *result* — the thing a reader is scanning for.

        Severity is a routing decision (does this stop the build?), not the verdict, and
        leading with it rendered all 716 of catlin's passing checks as ``WARN``. The
        severity is appended only when it is ERROR, which is the only case that changes
        what the reader has to do about the finding.
        """
        loc = f" ({self.source_loc})" if self.source_loc else ""
        tags = f" [{', '.join(self.element_tags)}]" if self.element_tags else ""
        sev = " (error)" if self.severity is Severity.ERROR else ""
        auth = " [engineered]" if self.authority is Authority.ENGINEERED else ""
        hint = f"\n    hint: {self.fix_hint}" if self.fix_hint else ""
        return (f"{self.result.value.upper()}{sev} {self.check_id}{auth}: "
                f"{self.message}{tags}{loc}{hint}")


def engine_location(exc: BaseException) -> str | None:
    """``typehaus/<module>.py:<line>`` of the innermost engine frame that raised ``exc``."""
    root = Path(__file__).resolve().parent
    for frame in reversed(traceback.extract_tb(exc.__traceback__)):
        path = Path(frame.filename)
        if path.is_relative_to(root):
            return f"typehaus/{path.relative_to(root).as_posix()}:{frame.lineno}"
    return None


def element_error(check_id: str, message: str, tag: str) -> Finding:
    """The resolver's single-element hard failure: ERROR severity, FAIL result.

    Lives here rather than in one resolver module so sibling modules (envelope, stairs)
    share it without importing each other.
    """
    return Finding(severity=Severity.ERROR, check_id=check_id, message=message,
                   element_tags=(tag,), result=Result.FAIL)


# The general-purpose four below are ``checks/_authoring.py``'s actual implementation —
# re-exported from there for every checks-tier module. They live in this module, rather
# than in ``checks/``, for the same reason ``element_error`` does: ``typehaus.checks``'s
# package __init__ eagerly imports the whole checks tree (registering every check), which
# reaches back into ``typehaus.resolve`` (e.g. ``checks.mep.hvac`` -> ``resolve.mep`` ->
# ``resolve.placeables``). A resolver or source-loader module that needs one of these and
# imported it from ``typehaus.checks`` would import the checks package mid-init and cycle;
# importing from here, a leaf module with no checks/resolve dependency of its own, does not.


def passed(cid: str, msg: str, tags: tuple[str, ...] = (), code: str | None = None) -> Finding:
    return Finding(severity=Severity.WARN, check_id=cid, message=msg, element_tags=tags,
                   code_ref=code, result=Result.PASS)


def failed(cid: str, msg: str, tags: tuple[str, ...] = (), code: str | None = None,
           fix: str | None = None) -> Finding:
    return Finding(severity=Severity.ERROR, check_id=cid, message=msg, element_tags=tags,
                   code_ref=code, fix_hint=fix, result=Result.FAIL)


def unknown(cid: str, reason: str, tags: tuple[str, ...] = (), code: str | None = None,
            fix: str | None = None) -> Finding:
    return Finding(severity=Severity.WARN, check_id=cid, message=f"UNKNOWN — {reason}",
                   element_tags=tags, code_ref=code, fix_hint=fix, result=Result.UNKNOWN)


def not_applicable(cid: str, reason: str, tags: tuple[str, ...] = (),
                   code: str | None = None) -> Finding:
    """The governed condition is absent from this building — a verdict, not a gap.

    Earned, never assumed: see :class:`Result`. There is no ``fix`` parameter on purpose —
    if there is something to fix, the finding is not N/A.
    """
    return Finding(severity=Severity.WARN, check_id=cid, message=f"N/A — {reason}",
                   element_tags=tags, code_ref=code, result=Result.NOT_APPLICABLE)


def none_found(cid: str, drawn: object, missing: str, reason: str, *,
               code: str | None = None) -> Finding:
    """N/A for ``reason``, where the plan drew the things the rule reads; else UNKNOWN.

    An empty ``drawn`` shows nothing about the house: ``missing`` says what is not there yet."""
    return (not_applicable(cid, reason, code=code) if drawn
            else unknown(cid, missing, code=code))


def advisory(cid: str, msg: str, tags: tuple[str, ...], result: Result, code: str | None = None,
             fix: str | None = None, severity: Severity = Severity.WARN,
             authority: Authority = Authority.PRESCRIPTIVE) -> Finding:
    return Finding(severity=severity, check_id=cid, message=msg, element_tags=tags,
                   code_ref=code, fix_hint=fix, result=result, authority=authority)


def defect(cid: str, msg: str, tags: tuple[str, ...] = (), code: str | None = None,
           fix: str | None = None) -> Finding:
    """Something is wrong, on a rule that does not stop the permit by itself: WARN + FAIL.

    ``haus check`` exits 1 on it. ``failed`` is the same verdict at ERROR severity, which the
    permit gate counts whatever the check. See :class:`Result` for which to use."""
    return advisory(cid, msg, tags, Result.FAIL, code=code, fix=fix)


def recommendation(cid: str, msg: str, tags: tuple[str, ...] = (), code: str | None = None,
                   fix: str | None = None) -> Finding:
    """Advice this house does not take: listed, and never a failure. See :class:`Result`."""
    return advisory(cid, msg, tags, Result.ADVISORY, code=code, fix=fix)


def by_result(cid: str, result: Result, msg: str, tags: tuple[str, ...] = (),
              code: str | None = None, fix: str | None = None) -> Finding:
    """Dispatch to the named constructor for ``result`` (FAIL is ``failed``, ERROR)."""
    if result is Result.NOT_APPLICABLE:
        return not_applicable(cid, msg, tags, code=code)
    if result is Result.PASS:
        return passed(cid, msg, tags, code=code)
    if result is Result.UNKNOWN:
        return unknown(cid, msg, tags, code=code, fix=fix)
    if result is Result.ADVISORY:
        return recommendation(cid, msg, tags, code=code, fix=fix)
    return failed(cid, msg, tags, code=code, fix=fix)


#: Recommendations remain visible without holding a mandatory checklist gate shut.
GATE_OK = frozenset({Result.PASS, Result.NOT_APPLICABLE, Result.ADVISORY})


#: The sentence for a line no finding answered.
NO_FINDINGS = "no evaluable model input"


def fold_results(matched: list[Finding]) -> tuple[Result, str]:
    """Roll a set of matched findings into one verdict, and the sentence for it.

    Precedence: **FAIL beats UNKNOWN beats ADVISORY beats all-N/A beats PASS.**
    N/A only wins when *every*
    matched finding is N/A — one real result on the line means the requirement did apply.
    No findings at all is UNKNOWN and deliberately distinct from all-N/A: nobody looked is
    not the same claim as this does not apply here.

    Lives in this leaf module rather than in ``checks/permit.py`` because the permit gate
    and the inspection board ask the same question of the same registry, and two copies of
    this precedence would be two definitions of what a passing line is.
    """
    failed = [f for f in matched if f.result is Result.FAIL]
    if failed:
        return Result.FAIL, failed[0].message
    unknown = [f for f in matched if f.result is Result.UNKNOWN]
    if unknown:
        return Result.UNKNOWN, unknown[0].message
    recommended = [f for f in matched if f.result is Result.ADVISORY]
    if recommended:
        return Result.ADVISORY, recommended[0].message
    if not matched:
        return Result.UNKNOWN, NO_FINDINGS
    na = [f for f in matched if f.result is Result.NOT_APPLICABLE]
    if len(na) == len(matched):
        return Result.NOT_APPLICABLE, na[0].message
    return Result.PASS, f"{len(matched)} evaluated result(s) pass"


class SetAsideFold(NamedTuple):
    result: Result
    detail: str
    #: How many failing or unknown findings the house suppresses.
    set_aside: int
    #: Nothing else holds the line open: it reads UNKNOWN and does not gate.
    only_set_aside: bool


def fold_set_aside(matched: list[Finding], suppressed: list[Finding]) -> SetAsideFold:
    """:func:`fold_results`, never answered while the house suppresses a FAIL or UNKNOWN."""
    result, detail = fold_results(matched)
    held = [f for f in suppressed if f.result not in GATE_OK]
    if not held:
        return SetAsideFold(result, detail, 0, False)
    count = f"{len(held)} finding{'' if len(held) == 1 else 's'} set aside by the house"
    if matched and result not in GATE_OK:
        return SetAsideFold(result, f"{detail} (and {count})", len(held), False)
    return SetAsideFold(Result.UNKNOWN, f"{count} ([checks] suppress): {held[0].message}",
                        len(held), True)
