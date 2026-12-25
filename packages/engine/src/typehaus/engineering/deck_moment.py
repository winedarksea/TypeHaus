"""The base moment a fixed-base cast column takes from the DECKS it carries.

``pier_basis._base_moments`` works each deck's wind by band and hands this module one
:class:`DeckShare` per deck; :func:`base_case` adds them. Two decks on one column stand in one
wind, so their shears and moments add; the guard is ONE 200 lb load (IRC R301.5), so the
larger governs; and the column's own shaft is one shaft, counted once.

**Oracle.** ``houses/catlin/notes/balcony_moment_columns.md`` §2b, §2c, §24 (one deck); two
decks, and two axes that disagree, are the hand sums in ``tests/test_pier_calcs.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from typehaus.engineering.roof_moment import BaseCase

#: IRC R301.5 / Table R301.5 note f, lb in any direction at the top of the guard.
GUARD_LOAD_LB = 200.0
#: The band that is the column itself, not something a deck brings.
_SHAFT = "columns"


@dataclass(frozen=True)
class DeckShare:
    """One deck's wind on one column, and its guard."""

    #: ``axis -> band -> (ASD lb on this column, its arm above the column base ft)``.
    bands: dict[str, dict[str, tuple[float, float]]]
    guard_arm_ft: float
    #: ``axis -> how it was arrived at``, for the record to print.
    basis: dict[str, str]


def base_case(shares: list[DeckShare], shaft_ft: float) -> BaseCase:
    """Every deck on one column, on the worse axis (x on a tie). Where one axis has the larger
    shear and the other the larger moment (a guard on one side only), each band is taken on its
    own worse axis: a bound on both, whose force, arms and moment still agree."""
    bands = {axis: _together(shares, axis) for axis in ("x", "y")}
    shear = {axis: sum(lb for lb, _ in here.values()) for axis, here in bands.items()}
    moment = {axis: sum(lb * arm for lb, arm in here.values()) for axis, here in bands.items()}
    axis = "x" if shear["x"] > 0.0 and shear["x"] >= shear["y"] else "y"
    guard_arm = max(share.guard_arm_ft for share in shares)
    guard = GUARD_LOAD_LB * guard_arm
    other = "y" if axis == "x" else "x"
    split = False
    if moment[other] > moment[axis] * (1.0 + 1e-9):
        axis, split = other, shear[axis] > shear[other]
    here = bands[axis]
    if split:
        here = {band: _worse_band(bands["x"][band], bands["y"][band]) for band in here}
    shear_lb = sum(lb for lb, _ in here.values())
    moment_lb_ft = sum(lb * arm for lb, arm in here.values())
    deck_lb = here["deck"][0] + here["plank edge"][0]
    basis = "; ".join(share.basis[axis] for share in shares)
    if len(shares) > 1:
        basis += (f". {len(shares)} decks stand on this column in one wind: {shear[axis]:,.0f} "
                  f"lb and {moment[axis]:,.0f} lb-ft together, its own shaft counted once")
    if split:
        basis += (f". The other axis has the larger shear, so each band is taken on its own worse "
                  f"axis: {shear_lb:,.0f} lb and {moment_lb_ft:,.0f} lb-ft")
    return BaseCase(
        moment_lb_ft, guard, basis,
        # The force and the arm behind the larger moment, for ``column_base``.
        shear=((GUARD_LOAD_LB, guard_arm) if guard > moment_lb_ft
               else (shear_lb, moment_lb_ft / shear_lb)),
        wind_axis=axis,
        parts={
            "wind_head_shear_lb": deck_lb + here["guard"][0],
            "wind_guard_shear_lb": here["guard"][0],
            "wind_shaft_shear_lb": here[_SHAFT][0],
            "wind_guard_arm_ft": here["guard"][1],
            "wind_x_base": (moment["x"], shear["x"]),
            "wind_y_base": (moment["y"], shear["y"]),
            "wind_deck_shear_lb": deck_lb,
            "wind_deck_arm_ft": sum(here[k][0] * here[k][1]
                                    for k in ("deck", "plank edge")) / deck_lb,
            "wind_shaft_height_ft": shaft_ft,
        })


def _worse_band(x: tuple[float, float], y: tuple[float, float]) -> tuple[float, float]:
    """``(lb, arm)`` with the larger force and the larger moment of the two."""
    lb = max(x[0], y[0])
    return lb, max(x[0] * x[1], y[0] * y[1]) / lb if lb > 0.0 else max(x[1], y[1])


def worse_of(deck: BaseCase, roof: BaseCase) -> BaseCase:
    """The deck's case or the roof's on one column, whichever governs, with each plan axis's
    own worse kept: the element that governs one axis may not govern the other.

    ``shear`` takes the larger force and the larger moment of the two, a bound on both:
    IBC 1807.3.2.1's embedment rises with either, and the larger moment may come on the
    smaller force."""
    case = roof if roof.wind_lb_ft > max(deck.wind_lb_ft, deck.guard_lb_ft) else deck
    both = [c.shear for c in (deck, roof) if c.shear is not None]
    shear = case.shear
    if len(both) == 2:
        lb = max(force for force, _ in both)
        moment = max(force * arm for force, arm in both)
        if lb > 0.0 and (lb, moment) != (shear[0], shear[0] * shear[1]):
            shear = (lb, moment / lb)
    none = (0.0, 0.0)
    return replace(case, shear=shear, parts=case.parts | {
        axis: tuple(map(max, deck.parts.get(axis, none), roof.parts.get(axis, none)))
        for axis in ("wind_x_base", "wind_y_base")})


def _together(shares: list[DeckShare], axis: str) -> dict[str, tuple[float, float]]:
    """``band -> (lb, arm)`` over every deck: forces add, arms weighted by force."""
    out: dict[str, tuple[float, float]] = {}
    for band in shares[0].bands[axis]:
        found = [share.bands[axis][band] for share in shares]
        total = sum(lb for lb, _ in found)
        if band == _SHAFT or len(found) == 1 or total <= 0.0:
            out[band] = max(found)
        else:
            out[band] = (total, sum(lb * arm for lb, arm in found) / total)
    return out
