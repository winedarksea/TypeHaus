"""The title block: one design down the right edge of every page, drawing or table.

Which sheet leads, big in the bottom corner, with its title. Whose house is said once at the
head, over the sheets to go to next (``related_sheets``) and the revisions.

* **The engine never draws a stamp.** Sheets a licensee is responsible for (the S-sheets and
  the cover) reserve a dashed box and rule NAME / LICENSE NO. / DATE / SIGNATURE under it,
  with the jurisdiction's certification sentence: Minn. R. 1800.4200 subp. 3 wants it on EACH
  such sheet. The graphic stamp is permissive (1800.4300) and drawing one would forge it.
* **Nothing is invented.** An address or preparer the model does not carry prints as nothing.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, replace
from datetime import date

from typehaus.emit.draw.issue_status import COVER
from typehaus.emit.draw.related_sheets import related_rows
from typehaus.emit.draw.sheet_geometry import TITLE_W_IN, border_box, title_box, title_width
from typehaus.emit.draw.sheet_style import (
    CUT_PEN,
    HEADING,
    INK,
    OBJECT_PEN,
    PROFILE_PEN,
    PROJECT_NAME,
    SHEET_TITLE,
    STRIP_CAPTION,
    STRIP_TEXT,
    WARNING,
)
from typehaus.emit.draw.title_cells import (  # noqa: F401 — Stack re-exported
    PAD_IN,
    REV_ROW_IN,
    Stack,
    draw_facts,
    draw_identity,
    draw_related,
    draw_revisions,
    draw_seal_cell,
    related_height,
    revisions_height,
    seal_height,
)

REV_ROWS = 8
REV_ROWS_LEAST = 4

#: What the set currently being written may be used for. Every sheet carries it, and the
#: default is the honest one: this engine computes, it does not seal. ``haus print``
#: overrides it only when its own gate passes — the same gate that decides whether the set
#: may be printed at all, so the stamp and the gate cannot disagree.
NOT_FOR_CONSTRUCTION = "NOT FOR CONSTRUCTION"
FOR_PLAN_CHECK = "FOR PLAN CHECK ONLY"
_ISSUE: ContextVar[str] = ContextVar("_ISSUE", default=NOT_FOR_CONSTRUCTION)
#: ``issue_status.engineering_line``: the engineering behind that purpose, and what is open.
_ENGINEERING: ContextVar[str] = ContextVar("_ENGINEERING", default="")


@contextmanager
def set_issue_status(status: str, engineering: str = "") -> Iterator[None]:
    """Stamp ``status``, with the derived ``engineering`` line under it, on every sheet
    composed in this block."""
    tokens = _ISSUE.set(status), _ENGINEERING.set(engineering)
    try:
        yield
    finally:
        _ISSUE.reset(tokens[0])
        _ENGINEERING.reset(tokens[1])


def issue_lines(number: str = "") -> tuple[str, tuple[str, ...]]:
    """The purpose, and the lines under it, on sheet ``number``: the cover does not send its
    reader to itself. ``SEALED`` is the engineering line's to say."""
    purpose, *rest = _ISSUE.get().split(" · ")
    line = _ENGINEERING.get()
    notes = ", ".join(part for part in rest if part != "SEALED" or not line)
    if number == COVER:
        line = line.removesuffix(f"SEE {COVER}").rstrip(" ,-")
    return purpose, tuple(part for part in (line, notes) if part)


def engineering_status() -> str:
    """The engineering line of the set being written, or ``""``."""
    return _ENGINEERING.get()


#: What tells this print from any other of the same house, as the caller words it.
_ISSUE_ID: ContextVar[str] = ContextVar("_ISSUE_ID", default="")


@contextmanager
def set_issue_id(value: str) -> Iterator[None]:
    """Letter ``Issue ID value`` in every title strip of this block; ``""`` letters nothing."""
    token = _ISSUE_ID.set(value)
    try:
        yield
    finally:
        _ISSUE_ID.reset(token)


def issue_id() -> str:
    return _ISSUE_ID.get()


def print_date() -> str:
    """Today, unambiguous: ``December 22, 2026``."""
    today = date.today()
    return f"{today:%B} {today.day}, {today.year}"


#: Stamp ink. Red is a warning, and it belongs only on the engine's own two defaults —
#: they say the set may not be built from. A house that authored ``[print] issue`` has
#: made an affirmative statement about its own set, and printing that in alarm ink would
#: contradict it.
_ISSUE_WARNING_INK = WARNING
_ISSUE_INK = INK


def _issue_color(status: str) -> str:
    return (_ISSUE_WARNING_INK if status.split(" · ")[0]
            in (NOT_FOR_CONSTRUCTION, FOR_PLAN_CHECK) else _ISSUE_INK)


@dataclass(frozen=True)
class SealBlock:
    """What the seal cell may say about a professional seal on this set.

    ``certification`` is the jurisdiction's own sentence, verbatim, or ``None`` where the
    profile states none — a Minnesota sentence must never print over another state's set.

    ``credit`` is populated **only** past ``haus print --sealed``: a name, a licence number
    and a date read off ``engineering.toml``, which is a human act this engine records and
    never performs. Without it the four lines print ruled and blank, which is the
    instrument a licensee signs.
    """

    certification: str | None = None
    #: "Jane Doe, PE (MN 12345), 2026-09-14" — ``Signoff.credit()``, unparsed.
    credit: str | None = None
    engineer: str | None = None
    license: str | None = None
    sealed_on: str | None = None


_SEAL: ContextVar[SealBlock | None] = ContextVar("_SEAL", default=None)


@contextmanager
def set_seal_block(block: SealBlock | None) -> Iterator[None]:
    """Make ``block`` the seal cell of every sheet composed in this block."""
    token = _SEAL.set(block)
    try:
        yield
    finally:
        _SEAL.reset(token)


def seal_block() -> SealBlock | None:
    return _SEAL.get()


def seal_block_for(profile, house_dir) -> SealBlock:
    """The seal cell every S-sheet and the cover carry, for one set being written.

    The four lines print RULED AND BLANK unless the set went out past ``--sealed``, which
    is read off the issue stamp rather than passed down a second time: ``cmd_sheets`` only
    appends ``· SEALED`` after its own final gate opened, so the stamp and the seal cell
    read one decision and cannot disagree — the invariant the stamp already holds.

    A name comes from ``engineering.toml``, which this engine reads and never writes. With
    no register, or none this house declares, the lines stay blank: a filled NAME line is a
    claim about a human act, and only a human may make it.
    """
    block = SealBlock(certification=getattr(profile, "seal_certification", None))
    if " · SEALED" not in _ISSUE.get() or house_dir is None:
        return block
    from typehaus.engineering.register import load_register

    signoffs = load_register(house_dir).signoffs
    if not signoffs:
        return block
    # The first signoff is the one the structural set rests on. A second sealer covers other
    # items and is named in the engineering register, which says what each one covers.
    first = signoffs[0]
    return replace(block, credit=first.credit(), engineer=first.engineer,
                   license=first.license, sealed_on=first.sealed_on.isoformat())


def _carries_seal(number: str) -> bool:
    """S-sheets and the cover, and nothing else.

    Subp. 3 puts the certification on each sheet the licensee is *responsible for*. That is
    the structural set; lettering it on a lighting plan would claim a scope no engineer
    took. The cover carries it because the set's gate statement is there.
    """
    return number.startswith("S-") or number == COVER


def _draw_chrome(fig, model, number: str, title: str,
                 scale_label: str, size: tuple[float, float]) -> None:
    """Border and title strip, in paper inches.

    Whose house and the related sheets hang from the head; which sheet, its facts, the issue,
    the revisions and the seal stand on the foot. What is spare lies between them.
    """
    from matplotlib.patches import Rectangle

    width, height = size
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=5)
    ax.set_xlim(0.0, width)
    ax.set_ylim(0.0, height)
    ax.axis("off")
    ax.patch.set_visible(False)

    x0, y0, x1, y1 = border_box(size)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=INK,
                           linewidth=CUT_PEN))
    left, bottom, right, top = title_box(size)
    ax.plot([left, left], [bottom, top], color=INK, linewidth=PROFILE_PEN)

    def rule(y: float, pen: float = OBJECT_PEN) -> float:
        ax.plot([left, right], [y, y], color=INK, linewidth=pen)
        return y

    small = title_width(size) / TITLE_W_IN  # lettering follows the block onto smaller paper
    pad = PAD_IN * small
    project = getattr(getattr(model, "plan", None), "project", None)
    column = Stack(ax, left + pad, 0.0, right - left - 2 * pad, small)

    y = rule(draw_identity(ax, (left, right, bottom), number, title, small,
                           "" if number == COVER else COVER), PROFILE_PEN)
    y = rule(draw_facts(ax, (left, right, y), (
        ("Scale", scale_label), ("Date", print_date()),
        ("Project no.", _project_number(project)), ("Issue ID", _ISSUE_ID.get())), small))
    purpose, notes = issue_lines(number)
    notes = tuple(line.replace(" - ", "\n", 1) for line in notes)
    column.y = y + pad * 0.5 + column.height(SHEET_TITLE, purpose) + sum(
        column.height(HEADING, line) for line in notes)
    y = column.y + pad
    column.put(SHEET_TITLE, purpose, ink=_issue_color(_ISSUE.get()))
    for line in notes:
        column.put(HEADING, line)
    foot = rule(y)

    column.y = top - pad
    column.put(PROJECT_NAME, str(getattr(project, "name", "") or ""), gap=0.15)
    if address := _project_address(project, getattr(project, "site", None)):
        column.put(STRIP_TEXT, address, gap=0.8)
    if preparer := _preparer(project):
        column.put(STRIP_CAPTION, "Drawn by", gap=0.0)
        column.put(STRIP_TEXT, preparer, gap=0.0)
    head = rule(column.y - pad * 0.7)

    # The revisions stand on the issue, at one height on every sheet, a seal over them.
    seal = (seal_height((left, right), _SEAL.get(), small) if _carries_seal(number) else 0.0)
    rows, measure = related_rows(model, number), right - left - 2 * pad
    room = head - foot - seal - revisions_height(REV_ROWS_LEAST, small)
    while rows and related_height(rows, measure, small) > room:
        rows = rows[:-1]
    if rows:
        head = rule(draw_related(ax, (left, right, head), number, rows, small))
    spare = head - foot - seal - revisions_height(0, small)
    ruled = max(0, min(REV_ROWS, int(spare / (REV_ROW_IN * small))))
    foot = rule(foot + revisions_height(ruled, small))
    draw_revisions(ax, (left, right, foot), ruled, small)
    if seal:
        rule(draw_seal_cell(ax, (left, right, foot), _SEAL.get(), small))


def _project_address(project, site) -> str:
    """The property on one line, or ``""``: a plausible-looking address on a permit drawing
    is worse than a missing one."""
    for holder in (project, site):
        if text := getattr(holder, "address", None):
            return ", ".join(line.strip() for line in str(text).splitlines() if line.strip())
    return ""


def _project_number(project) -> str:
    """The number a reviewer files the set under; failing one, eight stable characters of
    the project's own id."""
    if number := getattr(project, "number", None):
        return str(number)
    uuid = str(getattr(project, "project_uuid", "") or "")
    return uuid[:8].upper() if uuid else "—"


def _preparer(project) -> str:
    """Whoever the project says drew the set, or ``""``."""
    for field in ("preparer", "firm", "architect"):
        if value := getattr(project, field, None):
            return str(value)
    return ""
