"""The code's published design loads, as data — read by ``checks`` and ``engineering`` alike.

A top-level leaf for the same reason ``typehaus/wind.py`` is one: both packages need these
numbers and neither may import the other. ``engineering`` may not import ``checks`` at all,
and ``checks`` importing a calc module for a constant would couple a prescriptive table to
a ``BASIS_VERSION``.

** THIS EXISTS BECAUSE THE DECK LOAD HAD THREE COPIES. ** ``checks/structural/deck_tables``,
``engineering/pier_basis`` and ``engineering/glulam_beam`` each declared its own 40 and 10,
each with a comment saying the others existed and to keep them in step by hand. Three copies
of one number with three "if one moves, move the other" notes is not a single source; it is
three chances to move one. They are re-exported at their old names, so every existing import
still reads, and each module's comment now points here instead of at its siblings.
"""

from __future__ import annotations

#: IRC Table R301.5 via R507.1 — the uniform live load a deck is designed for.
DECK_LIVE_LOAD_PSF = 40.0
#: IRC R507.1 — the dead-load allowance that goes with it: decking, framing, its own weight.
DECK_DEAD_LOAD_PSF = 10.0
#: The one currency IRC Table R507.3.1 sizes a bearing area in.
DECK_TOTAL_LOAD_PSF = DECK_LIVE_LOAD_PSF + DECK_DEAD_LOAD_PSF


# --- the roof and floor design loads a published header/span table is indexed at ---------
#
# Snow is the site's, so no roof total is stated here: ``resolve/roof_snow.roof_load``.

#: Roof dead load — the figure every published residential roof table is indexed at.
ROOF_DEAD_PSF = 15.0
#: IRC R301.6's roof live load, which a roof carries where its snow is less.
ROOF_LIVE_LOAD_PSF = 20.0

#: IRC Table R301.5 — the uniform live load on a residential floor, and the dead allowance
#: that goes with it. Distinct from the DECK pair above only in dead load history; kept
#: separate because a floor and a deck are different occupancies and a future amendment to
#: one must not silently move the other.
FLOOR_LIVE_LOAD_PSF = 40.0
FLOOR_DEAD_LOAD_PSF = 10.0
FLOOR_TOTAL_LOAD_PSF = FLOOR_LIVE_LOAD_PSF + FLOOR_DEAD_LOAD_PSF

#: IRC Table R301.5 stairs; dead = 1 1/2" oak treads, the carriage and a gypsum soffit.
STAIR_LIVE_LOAD_PSF = 40.0
STAIR_DEAD_LOAD_PSF = 12.0
#: The same table's 300 lb concentrated load on one tread.
STAIR_FOOT_LB = 300.0
