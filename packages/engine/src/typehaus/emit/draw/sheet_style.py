"""The printed set's look, in one place: faces, text roles, pens and inks.

Name a role at the call site (``text_kw(NOTE)``), never a face or a point size.

Print and viewer diverge here. A ``Scene`` is built once and drawn twice: the browser letters
it in its own monospace, matplotlib in IBM Plex. So a scene BUILDER keeps reserving room with
``typography.CHAR_ASPECT`` (0.62 em a character, shared with the UI through the vocabulary
manifest); Plex Condensed runs narrower, so the reservation holds in print. Code that only
prints (sheet frame, title block, tables, notes) measures the real face: :func:`text_width`,
:func:`wrap_text`. Nothing here imports matplotlib until it letters or measures, because the
browser build imports this package without it.

Lettering is by paper size at 24x36. IBM Plex capitals are ~0.70 em, so the 3/32" minimum
letter height is 9.7 pt: dimensions and marks are 10. ``BODY_FLOOR`` is the smallest size any
sheet may use, the seal cell excepted.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from typehaus.emit.draw import lineweights
from typehaus.emit.draw.typography import DIM_STRING_PT, ROOM_NAME_PT

FONT_DIR = Path(__file__).parent / "fonts"

#: Family name -> file. Each weight is its own family: matplotlib reads Plex Medium and
#: SemiBold as weight 400, so ``weight=`` cannot select them.
FACES = {
    "Plex Sans": "IBMPlexSans-Regular.ttf",
    "Plex Sans SemiBold": "IBMPlexSans-SemiBold.ttf",
    "Plex Condensed": "IBMPlexSansCondensed-Regular.ttf",
    "Plex Condensed Medium": "IBMPlexSansCondensed-Medium.ttf",
    "Plex Condensed SemiBold": "IBMPlexSansCondensed-SemiBold.ttf",
}
#: Plex lacks a few drawing glyphs (▲ ● ∠ ⊥ ☐); DejaVu Sans ships with matplotlib.
FALLBACK = "DejaVu Sans"
#: The face of text aligned by space-padded columns, until its table is redrawn.
MONO = "monospace"

# --- inks. Colour never carries meaning alone; nothing prints lighter than SCREEN. ---
INK = "#111111"
MUTED = "#555555"     #: secondary lettering
SCREEN = "#808080"    #: 50% gray: furniture, context, hatch
WARNING = "#8a1c1c"


@dataclass(frozen=True)
class TextRole:
    name: str
    family: str
    pt: float
    ink: str = INK


SHEET_NUMBER = TextRole("sheet_number", "Plex Sans SemiBold", 64.0)
PROJECT_NAME = TextRole("project_name", "Plex Sans SemiBold", 18.0)
VIEW_TITLE = TextRole("view_title", "Plex Sans SemiBold", 14.0)
STRIP_TITLE = TextRole("strip_title", "Plex Sans SemiBold", 20.0)   #: over the sheet number
STRIP_TEXT = TextRole("strip_text", "Plex Condensed", 11.0)        #: reads at half size
STRIP_CAPTION = TextRole("strip_caption", "Plex Sans", 10.0, MUTED)
SHEET_TITLE = TextRole("sheet_title", "Plex Sans SemiBold", 14.0)
ROOM_NAME = TextRole("room_name", "Plex Condensed SemiBold", 12.0)
HEADING = TextRole("heading", "Plex Sans SemiBold", 11.0)           #: over a table or note block
DIMENSION = TextRole("dimension", "Plex Condensed", 10.0)
MARK = TextRole("mark", "Plex Condensed Medium", 10.0)
LABEL = TextRole("label", "Plex Condensed", 9.5)                    #: leaders, callout text
BODY = TextRole("body", "Plex Condensed", 9.5)                      #: table cells and notes
BODY_HEAD = TextRole("body_head", "Plex Condensed SemiBold", 9.5)   #: column heads
BODY_FLOOR = TextRole("body_floor", "Plex Condensed", 9.0)
CAPTION = TextRole("caption", "Plex Sans", 9.0, MUTED)              #: field names, scale text
SEAL = TextRole("seal", "Plex Condensed", 7.5)                      #: the seal cell only

# --- pens, points: ``lineweights``' ladder at the weight each prints on paper ---
CUT_PEN = lineweights.pt(0.70)         #: cut walls, sheet border, match line, table outline
PROFILE_PEN = lineweights.pt(0.50)     #: outer edge in elevation, section cutting line
OBJECT_PEN = lineweights.pt(0.35)      #: object lines, table grid
CONTEXT_PEN = lineweights.pt(0.25)     #: screened furniture and background, in ``SCREEN``
DIMENSION_PEN = lineweights.pt(0.25)   #: dimensions, extensions, leaders, hidden lines
HATCH_PEN = lineweights.pt(0.18)       #: hatch and poché; nothing prints finer


@lru_cache(maxsize=1)
def register_faces() -> None:
    """Teach matplotlib the shipped faces and embed TrueType, so PDF text is searchable."""
    import matplotlib
    from matplotlib.font_manager import FontEntry, fontManager

    for family, filename in FACES.items():
        fontManager.ttflist.append(FontEntry(
            fname=str(FONT_DIR / filename), name=family, style="normal", variant="normal",
            weight=400, stretch="normal", size="scalable"))
    matplotlib.rcParams["pdf.fonttype"] = 42


def text_kw(role: TextRole, **overrides: Any) -> dict[str, Any]:
    """matplotlib text keywords for ``role``; ``overrides`` win."""
    register_faces()
    return {"family": [role.family, FALLBACK], "fontsize": role.pt, "color": role.ink,
            **overrides}


def mono_kw(role: TextRole, **overrides: Any) -> dict[str, Any]:
    """``role``'s size and ink in the fixed-pitch face, for space-padded columns."""
    register_faces()
    return {"family": MONO, "fontsize": role.pt, "color": role.ink, **overrides}


def is_tabular(text: str) -> bool:
    """Whether ``text`` aligns its columns with runs of spaces and needs a fixed pitch."""
    return any("  " in line.strip() for line in text.split("\n"))


def scene_text_kw(content: str, height_pt: float | None) -> dict[str, Any]:
    """Face and ink of a scene's own lettering, its role read off the size it was given."""
    role = {ROOM_NAME_PT: ROOM_NAME, DIM_STRING_PT: MARK}.get(height_pt, LABEL)
    kw = mono_kw(role) if is_tabular(content) else text_kw(role)
    del kw["fontsize"]  # set once the axes' scale is known
    return kw


def print_size_pt(height_pt: float) -> float:
    """The printed size of a scene's ``height_pt``: the 3/32" step is 10 pt in Plex."""
    return DIMENSION.pt if height_pt == DIM_STRING_PT else height_pt


@lru_cache(maxsize=65536)
def _width_em(text: str, family: str) -> float:
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextToPath

    register_faces()
    prop = FontProperties(family=[family, FALLBACK], size=100.0)
    return TextToPath().get_text_width_height_descent(text, prop, ismath=False)[0] / 100.0


def text_width(text: str, role: TextRole, pt: float | None = None) -> float:
    """Printed width of ``text``'s widest line, paper inches; ``pt`` overrides the size."""
    size = role.pt if pt is None else pt
    return max(_width_em(line, role.family) for line in text.split("\n")) * size / 72.0


_SPELLING = tuple(
    (cased(ours), cased(theirs)) for ours, theirs in (
        ("aluminium", "aluminum"), ("vapour", "vapor"), ("grey", "gray"), ("centred", "centered"),
        ("centring", "centering"), ("centre", "center"), ("colour", "color"))
    for cased in (str.lower, str.capitalize, str.upper))


def us_spelling(text: str) -> str:
    """Catalog and note text as every sheet spells it."""
    for ours, theirs in _SPELLING:
        text = text.replace(ours, theirs)
    return text


def wrap_text(text: str, width_in: float, role: TextRole, pt: float | None = None,
              hanging: str = "") -> list[str]:
    """``text`` broken at spaces to ``width_in``; later lines start with ``hanging``.

    A single word wider than the measure stands on its own line rather than being cut.
    """
    lines: list[str] = []
    for paragraph in us_spelling(text).split("\n"):
        line = ""
        for word in paragraph.replace("\t", " ").split(" "):
            if not word:   # a no-break space stays inside its word
                continue
            trial = f"{line} {word}" if line.strip() else line + word
            if line.strip() and text_width(trial, role, pt) > width_in:
                lines.append(line)
                line = hanging + word
            else:
                line = trial
        lines.append(line)
    return lines


def clip_text(text: str, width_in: float, role: TextRole, pt: float | None = None) -> str:
    """``text``, or as much as fits ``width_in`` with a visible ellipsis."""
    if text_width(text, role, pt) <= width_in:
        return text
    while text and text_width(text + "…", role, pt) > width_in:
        text = text[:-1]
    return text.rstrip() + "…"
