"""Construction rules any house takes (a house adds the tuple to ``Library.construction_rules``)."""

from __future__ import annotations

from typehaus.model import ConstructionRule, inch

#: A treated sill, with its gasket and anchors, where framed walls and joists land on concrete or
#: block (IRC R317.1, R403.1.6).
SILL_ON_FOUNDATION = ConstructionRule(
    tag="CR-CONC-TO-FRAMED-SILL", applies_to="wall:framed_on_concrete",
    kind="bearing_plate", dimension=inch(1.5), takeoff_category="pt-sill-plate")

GENERIC_CONSTRUCTION_RULES = (SILL_ON_FOUNDATION,)
