"""Lettering constants and the two unit conversions every writer needs.

A drawing has two coordinate systems and the difference between them is the whole subject of
this module. **Model space** is the building, in inches, at whatever scale the sheet chose.
**Paper space** is the printed page, in inches, at 1:1 — where a title block, a legend and a
notes column live, and where lettering has to end up whatever the drawing's scale is.

Text is the one thing that crosses. A note is not 1.6" *of building*; it is 7 points *of
paper*, and the only reason it was ever written in model inches is that the writers had no
way to say otherwise. That is what ``height_pt`` on the IR text nodes fixes, and this module
is where the sizes it takes come from.

A constant that three modules have to agree on is not three constants — that is why
``CHAR_ASPECT`` lives here rather than duplicated in ``pdf_writer``, ``annotate``, and the
wrap-column code that must match it.

Conversions
-----------
``scale`` throughout is the number ``sheet_writer.ARCH_SCALES`` carries: **paper inches per
model foot**. 1-1/2" = 1'-0" is ``1.5``; 1/4" = 1'-0" is ``0.25``. Not the ratio-denominator
form (8, 48) — one convention, and it is the one the scale ladder and ``select_scale``
already speak.
"""

from __future__ import annotations

from collections.abc import Sequence
from math import floor, gcd

from typehaus.quantities import M_PER_IN

#: Monospace advance width as a fraction of cap height. Only ever used to *reserve* room —
#: matplotlib measures the real thing at draw time, and DXF has its own font metrics.
CHAR_ASPECT = 0.62

#: Vertical advance per text line, in multiples of the text height. matplotlib's default is
#: 1.2; the extra air covers descenders and the leader shoulder.
LINE_SPACING = 1.4

#: The legibility floor at 300 dpi. A label that would print smaller than this is drawn at
#: this size instead — a note nobody can read is not a smaller note, it is a missing one.
MIN_PT = 4.0

#: Default printed sizes, points.
TEXT_PT = 7.0          #: general annotation (layer ladders, seed callouts, eave labels)
LEADER_TEXT_PT = 7.0   #: leader notes
DIM_TEXT_PT = 6.5      #: tags, bubbles and callout sizing (once the dimension literal)
#: Dimension strings. NCS / the A/E/C CAD Standard set 3/32" as the minimum plotted text
#: height; the monospace face's caps are ~0.71 em, so 3/32" caps need ~9.5 pt.
DIM_STRING_PT = 9.5
#: Opening marks, callout / keyed-note / title bubbles and a room block's secondary lines:
#: the same NCS 3/32" floor. ``DIM_TEXT_PT`` stays for the lettering not yet brought up.
TAG_PT = DIM_STRING_PT
#: A room's name, over its area and ceiling: ~1/8" caps, one clear step above ``TAG_PT``.
ROOM_NAME_PT = 12.0
NOTES_PT = 9.0        #: the paper-space notes column
#: Subordinate lines under a primary label — a room block's area and ceiling under its
#: name, and the placeable caption on a trade plan. The ladder above has no genuine
#: *secondary* step: 9 / 7 / 6.5 / 4-floor puts a room's area at 6.5 pt against a 7.0 pt
#: name, which is a rounding difference rather than a hierarchy, so a plan label block read
#: as one undifferentiated paragraph. Deliberately NOT in the vocabulary manifest — the
#: viewer's DetailCanvas draws details, and a detail has no label block to subordinate.
SUB_TEXT_PT = 5.5

#: Columns a long leader note wraps at.
LEADER_WRAP_COLUMNS = 40


def model_in_per_pt(scale: float) -> float:
    """How many *model* inches one printed point covers at ``scale``.

    The conversion the ladder and ``dodge`` need: they reserve space in model inches, and
    what they are really reserving is room for lettering of a fixed printed size. At
    1-1/2" = 1'-0" a 7 pt label is 0.778 model inches — against the 1.6" the ladder
    hardcoded, which is the 2x oversize the details showed.
    """
    return 12.0 / scale / 72.0


def paper_in_per_model_in(scale: float) -> float:
    """The reciprocal — how much paper one model inch takes up."""
    return scale / 12.0


def wrap_columns_for(band_in: float, size_pt: float) -> int:
    """How many monospace characters fit across a ``band_in``-wide paper band at ``size_pt``.

    Wrapping belongs to the writer, at the width it is actually printing into — wrapping
    earlier (in the note loader, at a guessed column count) is what makes the same note
    ragged on a card and square on a sheet.
    """
    if size_pt <= 0.0:
        return 1
    return max(1, int(band_in * 72.0 / (size_pt * CHAR_ASPECT)))


#: Dimension strings, levels and ceiling heights round to this fraction of an inch (C7-E2):
#: fine enough that a chain on a 1 1/2" stud module sums to its overall, coarse enough to pull
#: with a tape. G-002 states it; a detail's own strings are to 1/16" (``dim_text``).
DIMENSION_DENOMINATOR = 8
_HAIR_TICKS = 0.08   #: a clear height this near the next eighth (0.01") is that eighth


def round_to_fraction(value_in: float, denominator: int = DIMENSION_DENOMINATOR) -> int:
    """``value_in`` in whole ``1/denominator`` ticks, half away from zero (never banker's)."""
    ticks = floor(abs(value_in) * denominator + 0.5 + 1e-9)
    return -ticks if value_in < 0 else ticks


def feet_inches_8th(total_in: float, denominator: int = DIMENSION_DENOMINATOR) -> str:
    """``106.56`` -> ``8'-10 1/2"``: THE feet-inches formatter for every drawn length.

    Reduced fraction, no bare zero inches, sign kept, and no zero feet: ``3 1/4"``, ``-7 5/8"``.
    Nothing at all is ``0'-0"``. ``denominator`` 1 is whole inches, 2 halves. A level is
    :func:`level_feet_inches`. Dependency-free so ``_shared``, the writers and ``plan_labels``
    can all import it.
    """
    return _feet_inches(total_in, denominator, zero_feet=False)


def feet_inches_m(metres: float, denominator: int = DIMENSION_DENOMINATOR) -> str:
    """:func:`feet_inches_8th` of a model length."""
    return feet_inches_8th(metres / M_PER_IN, denominator)


def made_ft_in_m(metres: float) -> str:
    """``12'-6 1/4"``: to the eighth, or to the sixteenth a length was made to."""
    total = metres / M_PER_IN
    made_to_16ths = abs(total * 16.0 - round(total * 16.0)) < 0.02
    return feet_inches_8th(total, 16) if made_to_16ths else feet_inches_8th(total)


def inches_16th(total_in: float) -> str:
    """Thickness notation to the sixteenth: ``8"`` / ``3 1/2"`` / ``5/16"``."""
    ticks = round(total_in * 16)
    whole, remainder = divmod(abs(ticks), 16)
    sign = "-" if ticks < 0 else ""
    if remainder == 0:
        return f'{sign}{whole}"'
    common = gcd(remainder, 16)
    frac = f"{remainder // common}/{16 // common}"
    return f'{sign}{whole} {frac}"' if whole else f'{sign}{frac}"'


def inches_16th_m(metres: float) -> str:
    """:func:`inches_16th` of a model length."""
    return inches_16th(metres / M_PER_IN)


def inches_fraction(value_in: float) -> str:
    """``3.625`` → ``3 5/8"``; ``0.594`` → ``19/32"``. A thickness callout in drafting form.

    Mil-scale layers (under 1/4") and values off the 1/32" grid keep their decimal: a 60 mil
    membrane printed as 1/16" would state a product that does not exist (E2-005)."""
    ticks = round(value_in * 32)
    if value_in < 0.25 or abs(ticks / 32 - value_in) > 0.004:
        return f'{value_in:.3g}"'
    whole, fraction = divmod(ticks, 32)
    if not fraction:
        return f'{whole}"'
    common = gcd(fraction, 32)
    frac = f"{fraction // common}/{32 // common}"
    return f'{whole} {frac}"' if whole else f'{frac}"'


def level_difference(low_in: float, high_in: float) -> str:
    """The height between two levels as their printed figures give it, so a reader who takes one
    from the other gets the string beside them."""
    ticks = round_to_fraction(high_in) - round_to_fraction(low_in)
    return feet_inches_8th(ticks / DIMENSION_DENOMINATOR)


def clear_height(total_in: float) -> str:
    """A ceiling's height or a stair's headroom, on every sheet: to the eighth and never up, so
    ``7'-0 1/16"`` over a floor is not printed as more room than there is."""
    ticks = floor(total_in * DIMENSION_DENOMINATOR + _HAIR_TICKS)
    return feet_inches_8th(ticks / DIMENSION_DENOMINATOR)


def level_feet_inches(total_in: float, denominator: int = DIMENSION_DENOMINATOR) -> str:
    """A height above or below the datum, its feet always said: ``-0'-7 5/8"``."""
    return _feet_inches(total_in, denominator, zero_feet=True)


def _feet_inches(total_in: float, denominator: int, *, zero_feet: bool) -> str:
    ticks = round_to_fraction(total_in, denominator)
    sign = "-" if ticks < 0 else ""
    whole, fraction = divmod(abs(ticks), denominator)
    feet, inches = divmod(whole, 12)
    common = gcd(fraction, denominator) or 1
    part = f"{fraction // common}/{denominator // common}" if fraction else ""
    if feet or zero_feet or not ticks:
        return f"{sign}{feet}'-{inches}{f' {part}' if part else ''}\""
    return f"{sign}{' '.join(p for p in (str(inches) if inches else '', part) if p)}\""


def and_list(words: Sequence[str], conjunction: str = "and") -> str:
    """``a``, ``a and b``, ``a, b and c``; empty for none."""
    words = list(words)
    if len(words) < 2:
        return "".join(words)
    return f"{', '.join(words[:-1])} {conjunction} {words[-1]}"


def feet_inches_whole(metres: float) -> str:
    """Feet and whole inches: ``8'-0"``."""
    inches = round(metres / M_PER_IN)
    return f"{inches // 12}'-{inches % 12}\""
