"""The rebar back-out's oracle — ``houses/catlin/notes/rebar_backout.md``, pinned.

Reinforcing steel used to ride invisibly inside the ``[concrete]`` and ``[wall_structure]``
$/cy rates. Since 2026-10-11 (decision #86) it is priced by the pound, black and HDG apart,
and those rates were re-anchored without it. This module pins:

* :func:`test_every_row_is_the_laid_bars_at_their_unit_weight` — the rows against the model.
* :func:`test_the_rate_cut_is_taken` — ``[reinforcement]`` priced, both ``[rebar_inclusive]``
  flags false, and every billed (bar, coating) resolving to ITS OWN key, so black and
  galvanized never quietly share a rate.

Uses catlin's real ``prices.toml``; there is precedent for house-specific price tests.
"""

from __future__ import annotations

import pytest
from _helpers import CATLIN

from typehaus.takeoff.reinforcement import reinforcement_takeoff


#: ASTM A615 nominal unit weights, lb/ft.
_PLF = {"#3": 0.376, "#4": 0.668, "#5": 1.043, "#6": 1.502}


@pytest.fixture(scope="module")
def rows(catlin_model):
    return reinforcement_takeoff(catlin_model)


def test_every_row_is_the_laid_bars_at_their_unit_weight(rows, catlin_model) -> None:
    """Rows reconcile against ``model.rebar``: no bar dropped, none billed twice, and each
    weight is its own length times the ASTM unit mass. The bar-for-bar layout oracle is
    ``test_rebar_layout_oracle.py``."""
    laid: dict[tuple, list] = {}
    for rebar_set in catlin_model.rebar:
        for bar in rebar_set.bars:
            key = (rebar_set.scope, f"#{bar.bar}", bar.coating)
            laid.setdefault(key, []).append(bar.cut_length_m / 0.3048)
    billed = {(r["scope"], r["bar"], r["coating"]): r for r in rows}
    assert laid and set(billed) == set(laid)
    for key, lengths in laid.items():
        row = billed[key]
        assert row["pieces"] == len(lengths), key
        assert row["length_ft"] == pytest.approx(sum(lengths), abs=0.06), key
        assert row["weight_lb"] == pytest.approx(row["length_ft"] * _PLF[key[1]],
                                                 abs=0.06), key


def test_the_rate_cut_is_taken(rows) -> None:
    """§3, decision #86: the rate cut is taken, in one commit, and stays whole.

    ``[reinforcement]`` is priced, neither $/cy section still claims its rebar (the loader
    would refuse the double-bill anyway), and every billed bar resolves to the key for its
    OWN coating. ``candidate_keys`` falls ``#5:hdg-a767`` back to ``#5``, so a missing HDG
    row would price galvanized bar at the black rate without a word. That is the miss this
    guards.
    """
    import tomllib

    from typehaus.pricing.price_file import load_prices, rebar_is_inclusive
    from typehaus.pricing.prices import rate_for

    note = (CATLIN / "notes" / "rebar_backout.md").read_text()
    assert "## 3. The rate cut — OPEN since 2026-10-11" in note
    data = tomllib.loads((CATLIN / "prices.toml").read_text())
    assert not rebar_is_inclusive(data, "concrete")
    assert not rebar_is_inclusive(data, "wall_structure")
    prices = load_prices(CATLIN)
    assert prices is not None and prices.reinforcement
    billed = {(r["bar"], r["coating"]) for r in rows}
    assert any(coating != "black" for _b, coating in billed)
    for bar, coating in sorted(billed):
        want = bar if coating == "black" else f"{bar}:{coating}"
        key, price = rate_for(prices, "reinforcement", bar, coating)
        assert (key, price is not None) == (want, True), (bar, coating)
        if coating != "black":
            black = prices.reinforcement[bar]
            assert price.low > black.low and price.high > black.high, bar
