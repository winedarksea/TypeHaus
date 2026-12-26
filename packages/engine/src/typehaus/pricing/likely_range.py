"""Where the total probably lands, given that every row's low is a p25 and its high a p90.

Adding the lows supposes every bid comes in well at once, and adding the highs that none does.
Here each row gives a middle and a spread, read as a normal curve. Rows of one trade move
together, because one crew prices them all; two trades move together only as far as
:data:`TRADE_CORRELATION` says.
"""

from __future__ import annotations

from collections.abc import Mapping
from math import sqrt
from typing import Any

#: How far two trades' prices move together: one local market, different crews and suppliers.
TRADE_CORRELATION = 0.3
#: Standard deviations from the middle of a normal curve to its 25th and 90th percentiles.
_Z25, _Z90 = -0.6745, 1.2816


def likely_net(sections: Mapping[str, Mapping[str, Any]]) -> dict[str, float]:
    """``{low, mid, high}`` (p25, middle, p90) of the rows inside the construction total."""
    middle = 0.0
    spread: dict[str, float] = {}
    for body in sections.values():
        if not body["in_total"]:
            continue
        for row in body["rows"]:
            low, high = row["cost"]["low"], row["cost"]["high"]
            sigma = (high - low) / (_Z90 - _Z25)
            middle += low - _Z25 * sigma
            trade = str(row.get("trade") or "")
            spread[trade] = spread.get(trade, 0.0) + sigma
    alone = sum(s * s for s in spread.values())
    together = sum(spread.values()) ** 2
    total = sqrt(alone + TRADE_CORRELATION * (together - alone))
    return {"low": middle + _Z25 * total, "mid": middle, "high": middle + _Z90 * total}


def likely_range(sections: Mapping[str, Mapping[str, Any]], net: Mapping[str, float],
                 bid: Mapping[str, float]) -> dict[str, dict[str, float]]:
    """The likely net total and the likely bid total. The bid ladder is rates on the net, so a
    point keeps its place between low and high from one to the other."""
    likely = likely_net(sections)
    width = net["high"] - net["low"]

    def on_bid(value: float) -> float:
        share = (value - net["low"]) / width if width else 0.0
        return bid["low"] + share * (bid["high"] - bid["low"])

    return {"net": {name: round(value, 2) for name, value in likely.items()},
            "bid": {name: round(on_bid(value), 2) for name, value in likely.items()}}


__all__ = ["TRADE_CORRELATION", "likely_net", "likely_range"]
