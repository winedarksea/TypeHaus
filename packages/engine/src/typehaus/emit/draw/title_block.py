"""The NCS title block, the issue stamp and the seal block — the chrome, not the paper.

Split out of ``sheet_writer`` when the seal block landed: the composer's job is *where the
drawing goes*, and this module's is *what the block says*. Where the block stands is
``sheet_geometry``'s, the same right edge on every page.

Two invariants this module exists to hold:

* **The engine never draws a stamp.** Cell 5 reserves a dashed box and rules four lines —
  NAME / LICENSE NO. / DATE / SIGNATURE — because Minn. R. 1800.4200 subp. 3 requires the
  certification on *each* sheet a licensee is responsible for, and subp. 4's wording is the
  instrument. The graphic stamp is permissive (1800.4300) and drawing one would forge it.
* **Nothing is invented.** An address the model does not carry prints as nothing at all.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager, suppress
from contextvars import ContextVar
from dataclasses import dataclass, replace
from datetime import date

from typehaus.emit.draw.sheet_geometry import TITLE_W_IN, border_box, title_box, title_width
from typehaus.emit.draw.sheet_style import (
    BODY,
    BODY_HEAD,
    CAPTION,
    CUT_PEN,
    DIMENSION_PEN,
    HEADING,
    INK,
    MUTED,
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
    wrap_text,
)

_PAD_IN = 0.12       #: lettering off a cell's rules
_REV_ROW_IN = 0.28   #: a revision row somebody can write in


#: What the set currently being written may be used for. Every sheet carries it, and the
#: default is the honest one: this engine computes, it does not seal. ``haus print``
#: overrides it only when its own gate passes — the same gate that decides whether the set
#: may be printed at all, so the stamp and the gate cannot disagree.
NOT_FOR_CONSTRUCTION = "NOT FOR CONSTRUCTION"
FOR_PLAN_CHECK = "FOR PLAN CHECK ONLY"
_ISSUE: ContextVar[str] = ContextVar("_ISSUE", default=NOT_FOR_CONSTRUCTION)


@contextmanager
def set_issue_status(status: str) -> Iterator[None]:
    """Stamp ``status`` on every sheet composed in this block."""
    token = _ISSUE.set(status)
    try:
        yield
    finally:
        _ISSUE.reset(token)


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
    """What cell 5 may say about a professional seal on this set.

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
    # items and is named on S-603, where there is room to say what each one covers.
    first = signoffs[0]
    return replace(block, credit=first.credit(), engineer=first.engineer,
                   license=first.license, sealed_on=first.sealed_on.isoformat())


def _carries_seal(number: str) -> bool:
    """S-sheets and the cover, and nothing else.

    Subp. 3 puts the certification on each sheet the licensee is *responsible for*. That is
    the structural set; lettering it on a lighting plan would claim a scope no engineer
    took. The cover carries it because the set's gate statement is there.
    """
    return number.startswith("S-") or number == "G-001"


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
    # Six cells: identity, site, preparer + issue, revisions, seal, sheet. The number is last
    # so it lands on the bottom corner, where a thumb finds it in a stack. A certified sheet
    # widens the seal cell at the empty revision block's expense.
    seal = _SEAL.get() if _carries_seal(number) else None
    fractions = (0.18, 0.32, 0.52, 0.72 if seal is not None else 0.76, 0.87)
    left, bottom, right, top = title_box(size)
    cuts = [top - (top - bottom) * f for f in fractions]
    ax.plot([left, left], [bottom, top], color=INK, linewidth=PROFILE_PEN)
    for y in cuts:
        ax.plot([left, right], [y, y], color=INK, linewidth=OBJECT_PEN)

    small = title_width(size) / TITLE_W_IN  # lettering follows the block onto smaller paper
    x, measure = left + _PAD_IN, right - left - 2 * _PAD_IN

    def column(cell: int):
        """Letter lines down one cell from its top: ``put(role, text)``."""
        y = [top, *cuts][cell] - _PAD_IN * 1.5

        def put(role: TextRole, text: str, ink: str = INK, gap: float = 0.35) -> float:
            nonlocal y
            pt = role.pt * small
            for line in wrap_text(text, measure, role, pt):
                ax.text(x, y, line, va="top", **text_kw(role, fontsize=pt, color=ink))
                y -= pt * 1.3 / 72.0
            y -= pt * gap / 72.0
            return y

        return put

    project = getattr(getattr(model, "plan", None), "project", None)
    site = getattr(project, "site", None)

    put = column(0)
    if name := getattr(project, "name", "") or "":
        put(PROJECT_NAME, name)
    for line in _project_address(project, site):
        put(BODY, line)
    put(CAPTION, "TYPE:HAUS — generated construction set", MUTED)

    # Any row may be absent (no lat/lon, no CRS, no elevation): the rest close up.
    put = column(1)
    for line in _site_rows(site):
        put(BODY, line)

    put = column(2)
    put(BODY, f"PROJECT NO {_project_number(project)}")
    put(BODY, f"DRAWN BY {_preparer(project)}")
    # Ruled, never filled: a name here records a human act nobody has told the engine about.
    put(BODY, "CHECKED BY ______________")
    put(BODY, f"SCALE {scale_label}")
    put(BODY, f"DATE {date.today().isoformat()}", gap=1.0)
    put(HEADING, _ISSUE.get(), _issue_color(_ISSUE.get()))

    # Empty: a revision is an issue to somebody, which the engine cannot know.
    rule = cuts[2] - _PAD_IN * 1.5
    for share, head in ((0.0, "REV"), (0.14, "DATE"), (0.36, "DESCRIPTION")):
        ax.text(x + share * measure, rule, head, va="top",
                **text_kw(BODY_HEAD, fontsize=BODY_HEAD.pt * small))
    floor = [*cuts, bottom][3] + _PAD_IN
    while rule - _REV_ROW_IN > floor:
        rule -= _REV_ROW_IN
        ax.plot([x, right - _PAD_IN], [rule, rule], color=SCREEN, linewidth=DIMENSION_PEN)

    _draw_seal_cell(ax, (left, right, cuts[3], cuts[4]), seal, small)

    put = column(5)
    put(SHEET_TITLE, title)
    pt = SHEET_NUMBER.pt * small
    ax.text(x, bottom + _PAD_IN, number, va="bottom", **text_kw(SHEET_NUMBER, fontsize=pt))


def _draw_seal_cell(ax, cell, seal: SealBlock | None, small: float) -> None:
    """The reserved seal area, and — on a sheet that carries it — the ruled instrument.

    The engine never DRAWS a stamp: that would be forging one. It draws the four lines
    Minn. R. 1800.4200 subp. 4 names, which a licensee signs. SIGNATURE stays ruled even
    under ``--sealed``: a recorded seal is a fact about a document somebody else signed.
    """
    from matplotlib.patches import Rectangle

    left, right, top, bottom = cell
    x0, x1 = left + _PAD_IN, right - _PAD_IN
    kw = text_kw(SEAL, fontsize=SEAL.pt * small)
    lines: list[str] = []
    if seal is not None:
        filled = {"NAME": seal.engineer, "LICENSE NO.": seal.license, "DATE": seal.sealed_on}
        lines = [f"{line} {filled.get(line) or '____________'}"
                 for line in ("NAME", "LICENSE NO.", "DATE", "SIGNATURE")]
        if seal.certification:  # S-001 prints the sentence only when the profile states one
            lines.append("SEE S-001 FOR CERTIFICATION")
    step = kw["fontsize"] * 1.6 / 72.0
    y = bottom + _PAD_IN + step * len(lines)
    ax.add_patch(Rectangle((x0, y), x1 - x0, top - _PAD_IN - y, fill=False, edgecolor=SCREEN,
                           linewidth=DIMENSION_PEN, linestyle=(0, (3, 2))))
    ax.text((x0 + x1) / 2.0, (y + top - _PAD_IN) / 2.0, "SEAL", va="center", ha="center",
            **{**kw, "color": SCREEN})
    for index, line in enumerate(lines):
        ax.text(x0, y - step * (index + 0.6), line, va="center", **kw)


def _site_rows(site) -> list[str]:
    rows: list[str] = []
    lat, lon = getattr(site, "lat", None), getattr(site, "lon", None)
    if lat is not None and lon is not None:
        rows.append(f"SITE {lat:.5f}, {lon:.5f}")
    crs = getattr(site, "crs", None)
    if crs:
        rows.append(f"CRS {crs}")
    elevation = getattr(site, "elevation", None)
    if elevation is not None:
        with suppress(AttributeError):
            rows.append(f"ELEV {elevation.meters:,.1f} m")
    return rows


def _project_address(project, site) -> list[str]:
    """Up to two lines of street address, or ``[]``.

    A permit set names the property it is for. Nothing here is invented: an address the
    model does not carry prints as nothing at all, because a plausible-looking address on a
    permit drawing is worse than a missing one.
    """
    for holder in (project, site):
        text = getattr(holder, "address", None)
        if text:
            return [line.strip() for line in str(text).splitlines() if line.strip()][:2]
    return []


def _project_number(project) -> str:
    """The project number a reviewer files the set under.

    Falls back to the first eight characters of ``project_uuid``, which is stable, unique
    and already in the model — a set with no number at all cannot be filed.
    """
    number = getattr(project, "number", None)
    if number:
        return str(number)
    uuid = str(getattr(project, "project_uuid", "") or "")
    return uuid[:8].upper() if uuid else "—"


def _preparer(project) -> str:
    """Who prepared the set. The engine did, unless the project names somebody."""
    for field in ("preparer", "firm", "architect"):
        value = getattr(project, field, None)
        if value:
            return str(value)
    return "TYPE:HAUS"
