"""The length formatters the checks share.

A station a builder can find with a tape, not a float in metres. It was private to
``routing_members.py`` until ``run_interference`` started reporting stations too, and two
copies of a dimension formatter is how two findings about the same crossing come to spell
it differently.

**Metres in.** ``routing_ceiling.py`` keeps its own one-liner because it takes FEET and
rounds to the whole inch — a headroom line, not a station — and folding the two would make
the unit a footgun rather than removing one.
"""

from __future__ import annotations

from typehaus.quantities import M_PER_IN


def inches(meters: float) -> str:
    """``0.5`` m -> ``19.7"``."""
    return f'{meters / M_PER_IN:.1f}"'


def plan_inches(meters: float) -> str:
    """Inches as a plan file spells them, so a reader can type them back into ``inch()``:
    exact on the 1/16" grid plans are authored on, else two decimals. ``246"``, ``22.0625"``."""
    value = meters / M_PER_IN
    grid = round(value * 16) / 16
    text = f"{grid:.4f}" if abs(value - grid) < 1e-3 else f"{value:.2f}"
    text = text.rstrip("0").rstrip(".")
    return ("0" if text in ("-0", "") else text) + '"'


def plan_point(xy: tuple[float, float]) -> str:
    """A plan point as ``pt(inch(x), inch(y))`` takes it: ``(246", 218")``."""
    return f"({plan_inches(xy[0])}, {plan_inches(xy[1])})"


def feet_inches(meters: float) -> str:
    """``5.2`` m -> ``17'-0.7"``. Signed, one decimal inch, rounded before it is split."""
    total_in = round(meters / M_PER_IN, 1)
    sign = "-" if total_in < 0 else ""
    total_in = abs(total_in)
    feet, rest = divmod(total_in, 12.0)
    return f"{sign}{int(feet)}'-{rest:.1f}\""
