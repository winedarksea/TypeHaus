"""The title block: one design down the right edge of every page, drawing or table.

Whose house, at the top: the project name runs up whatever height the cells below leave,
so no cell stands empty. Which sheet, at the bottom corner. Every cell is as tall as its text.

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
from typehaus.emit.draw.pdf_navigation import add_link
from typehaus.emit.draw.sheet_geometry import TITLE_W_IN, border_box, title_box, title_width
from typehaus.emit.draw.sheet_style import (
    BODY,
    BODY_HEAD,
    CAPTION,
    CUT_PEN,
    DIMENSION_PEN,
    HEADING,
    INK,
    OBJECT_PEN,
    PROFILE_PEN,
    PROJECT_NAME,
    SCREEN,
    SEAL,
    SHEET_NUMBER,
    SHEET_TITLE,
    WARNING,
    TextRole,
    text_kw,
    text_width,
    wrap_text,
)

_PAD_IN = 0.12       #: lettering off a cell's rules
_REV_ROW_IN = 0.28   #: a revision row somebody can write in
_REV_ROWS = 4
_SEAL_BOX_IN = 2.0   #: height of the stamp area; a Minnesota seal is under 2" across
_NAME_MAX_PT = 96.0   #: the project name, up the block
_NAME_MIN_PT = 26.0
_NAME_LONGEST_IN = 11.0   #: what the fullest sheet's cells leave it at 24x36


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


#: The short id of the set being written (``sheet_manifest.issue_id``), "" for none.
_ISSUE_ID: ContextVar[str] = ContextVar("_ISSUE_ID", default="")


@contextmanager
def set_issue_id(issue_id: str) -> Iterator[None]:
    """Name the set every sheet composed in this block belongs to."""
    token = _ISSUE_ID.set(issue_id)
    try:
        yield
    finally:
        _ISSUE_ID.reset(token)


def issue_lines() -> tuple[str, tuple[str, ...]]:
    """The purpose, and the lines under it. ``SEALED`` is the engineering line's to say."""
    purpose, *rest = _ISSUE.get().split(" · ")
    line = _ENGINEERING.get()
    notes = ", ".join(part for part in rest if part != "SEALED" or not line)
    return purpose, tuple(part for part in (line, notes) if part)


def engineering_status() -> str:
    """The engineering line of the set being written, or ``""``."""
    return _ENGINEERING.get()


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


class Stack:
    """Lettering down a column from ``y``: ``put`` wraps to the measure and moves on.

    With ``ax`` None it only moves, which measures the column.
    """

    def __init__(self, ax, x: float, y: float, measure: float, scale: float = 1.0) -> None:
        self.ax, self.x, self.y, self.measure, self.scale = ax, x, y, measure, scale

    def put(self, role: TextRole, text: str, *, ink: str | None = None,
            gap: float = 0.35, hanging: float = 0.0) -> None:
        """``hanging`` sets the text that far in; the caller letters the mark beside it."""
        pt = role.pt * self.scale
        for line in wrap_text(text, self.measure - hanging, role, pt):
            if self.ax is not None:
                self.ax.text(self.x + hanging, self.y, line, va="top",
                             **text_kw(role, fontsize=pt, color=ink or role.ink))
            self.y -= pt * 1.3 / 72.0
        self.y -= pt * gap / 72.0

    def height(self, role: TextRole, text: str, gap: float = 0.35) -> float:
        pt = role.pt * self.scale
        return pt * (1.3 * len(wrap_text(text, self.measure, role, pt)) + gap) / 72.0


def _draw_chrome(fig, model, number: str, title: str,
                 scale_label: str, size: tuple[float, float]) -> None:
    """Border rectangle + right-edge title block, drawn in paper-inch coordinates."""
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
    pad = _PAD_IN * small
    project = getattr(getattr(model, "plan", None), "project", None)
    site = getattr(project, "site", None)
    column = Stack(ax, left + pad, top - pad * 1.5, right - left - 2 * pad, small)

    # From the bottom corner up.
    pt = SHEET_NUMBER.pt * small
    ax.text(column.x, bottom + pad, number, va="bottom",
            **text_kw(SHEET_NUMBER, fontsize=pt))
    if number != COVER:
        add_link(number, (column.x, bottom + pad,
                          column.x + text_width(number, SHEET_NUMBER, pt),
                          bottom + pad + pt / 72.0), COVER)
    column.y = y = (bottom + pad * 2.5 + pt / 72.0
                    + column.height(SHEET_TITLE, title, gap=0.0))
    column.put(SHEET_TITLE, title, gap=0.0)
    y = rule(y + pad)
    y = rule(_draw_facts(ax, (left, right, y), pad, small, (
        ("Project no.", _project_number(project)), ("Date", print_date()),
        ("Scale", scale_label))))
    if _carries_seal(number):
        y = rule(_draw_seal_cell(ax, (left, right, y), _SEAL.get(), small))

    purpose, notes = issue_lines()
    notes = tuple(line.replace(" - ", "\n", 1) for line in notes)
    if number == COVER:
        notes = tuple(line.removesuffix(f"SEE {COVER}").rstrip(" ,-") for line in notes)
    column.y = y + pad * 0.7 + column.height(SHEET_TITLE, purpose) + sum(
        column.height(HEADING, line) for line in notes)
    y = column.y + pad
    column.put(SHEET_TITLE, purpose, ink=_issue_color(_ISSUE.get()))
    for line in notes:
        column.put(HEADING, line)
    y = rule(y, PROFILE_PEN)
    y = rule(_draw_revisions(ax, (left, right, y), pad, small))

    identity = [(BODY, _project_address(project, site), 0.8)]
    if preparer := _preparer(project):
        identity += [(CAPTION, "Drawn by", 0.0), (BODY, preparer, 0.0)]
    identity = [row for row in identity if row[1]]
    if identity:
        column.y = y + pad + sum(column.height(role, text, gap) for role, text, gap in identity)
        y = rule(column.y + pad)
        for role, text, gap in identity:
            column.put(role, text, gap=gap)
    _draw_name(ax, str(getattr(project, "name", "") or ""), (left, y, right, top), small)


def _draw_facts(ax, cell, pad: float, small: float, facts) -> float:
    """One row of captioned facts, each as wide as it needs; the row's top."""
    left, right, y = cell
    pt = BODY.pt * small
    widths = [max(text_width(value, BODY, pt), text_width(name, CAPTION, CAPTION.pt * small))
              for name, value in facts]
    gap = max(0.05, (right - left - 2 * pad - sum(widths)) / (len(facts) - 1))
    x = left + pad
    for (name, value), width in zip(facts, widths, strict=True):
        ax.text(x, y + pad + pt * 1.4 / 72.0, name, va="bottom",
                **text_kw(CAPTION, fontsize=CAPTION.pt * small))
        ax.text(x, y + pad, value, va="bottom", **text_kw(BODY, fontsize=pt))
        x += width + gap
    return y + pad * 2.0 + pt * 2.6 / 72.0


def _draw_revisions(ax, cell, pad: float, small: float) -> float:
    """Ruled rows, first revision at the bottom; empty, because a revision is an issue to
    somebody, which the engine cannot know. Returns the cell's top."""
    left, right, y = cell
    row, x, measure = _REV_ROW_IN * small, left + pad, right - left - 2 * pad
    for index in range(1, _REV_ROWS + 1):
        ax.plot([x, x + measure], [y + index * row] * 2, color=SCREEN,
                linewidth=DIMENSION_PEN)
    head = y + (_REV_ROWS + 0.35) * row
    for share, name in ((0.0, "Rev."), (0.14, "Date"), (0.40, "Description")):
        ax.text(x + share * measure, head, name, va="bottom",
                **text_kw(BODY_HEAD, fontsize=BODY_HEAD.pt * small))
    return y + (_REV_ROWS + 1.25) * row


def _draw_name(ax, name: str, field, small: float) -> None:
    """The project name, up the block from its top edge: one size and place on every sheet.

    Across the block instead where the height left would make it small.
    """
    left, y0, right, y1 = field
    if not name:
        return
    at = (left + right) / 2.0
    per_pt = text_width(name, PROJECT_NAME, 1.0)
    pt = min(_NAME_MAX_PT, _NAME_LONGEST_IN / per_pt) * small
    if pt >= _NAME_MIN_PT * small and pt * per_pt <= (y1 - y0) * 0.92:
        ax.text(at, y1 - _PAD_IN * 3.0 * small, name, rotation=90, va="top", ha="center",
                **text_kw(PROJECT_NAME, fontsize=pt))
    else:
        pt = min(PROJECT_NAME.pt * small, (right - left) * 0.9 / per_pt)
        ax.text(at, (y0 + y1) / 2.0, name, va="center", ha="center",
                **text_kw(PROJECT_NAME, fontsize=pt))


def _draw_seal_cell(ax, cell, seal: SealBlock | None, small: float) -> float:
    """The reserved stamp area over the ruled instrument a licensee signs; the cell's top.

    SIGNATURE stays ruled even under ``--sealed``: a recorded seal is a fact about a
    document somebody else signed.
    """
    from matplotlib.patches import Rectangle

    left, right, bottom = cell
    pad = _PAD_IN * small
    x, measure = left + pad, right - left - 2 * pad
    kw = text_kw(SEAL, fontsize=SEAL.pt * small)
    step = kw["fontsize"] * 1.3 / 72.0
    y = bottom + pad
    if seal is not None:
        for line in reversed(wrap_text(seal.certification or "", measure, SEAL,
                                       kw["fontsize"]) if seal.certification else []):
            ax.text(x, y, line, va="bottom", **kw)
            y += step
        y += step * 0.5
        filled = {"NAME": seal.engineer, "LICENSE NO.": seal.license, "DATE": seal.sealed_on}
        for line in ("SIGNATURE", "DATE", "LICENSE NO.", "NAME"):
            ax.text(x, y, f"{line} {filled.get(line) or ''}".rstrip(), va="bottom", **kw)
            if not filled.get(line):
                ax.plot([x + text_width(line + " ", SEAL, kw["fontsize"]), x + measure],
                        [y, y], color=INK, linewidth=DIMENSION_PEN)
            y += step * 1.7
    box = _SEAL_BOX_IN * small
    ax.add_patch(Rectangle((x, y), measure, box, fill=False, edgecolor=SCREEN,
                           linewidth=DIMENSION_PEN, linestyle=(0, (3, 2))))
    ax.text(x + measure / 2.0, y + box / 2.0, "SEAL", va="center", ha="center",
            **{**kw, "color": SCREEN})
    return y + box + pad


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
