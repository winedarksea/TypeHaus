"""Which plan symbols are a laundry machine, a dryer, a range, a dishwasher or a microwave.

``ApplianceType`` has no role field; its symbol is the type's own statement of what it is, and
the rules read it here rather than from words in a tag or a product name.
"""

from __future__ import annotations

DRYER_SYMBOLS = frozenset({"dryer", "washer-dryer-stacked"})
LAUNDRY_SYMBOLS = DRYER_SYMBOLS | {"washer"}
RANGE_SYMBOLS = frozenset({"range", "front-control-range"})
DISHWASHER_SYMBOLS = frozenset({"dishwasher", "dishwasher-bar-handle"})
MICROWAVE_SYMBOLS = frozenset({"microwave", "countertop-microwave"})
