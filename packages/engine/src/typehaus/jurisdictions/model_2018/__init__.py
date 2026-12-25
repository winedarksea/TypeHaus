"""The model codes alone: the base for a house in a place the engine does not ship.

It holds the books the rules are read from, their citations and the checklist. What a place
must state for itself is left out, prints nothing and grades UNKNOWN: frost depth, seismic
category, soil, climate table, wind rule, seal wording, one-call law, forms, inspections. A
house states its own in ``jurisdiction.toml`` (docs/jurisdiction-toml-format.md).
"""

from __future__ import annotations

from typehaus.jurisdictions.books import MODEL_BOOKS
from typehaus.jurisdictions.model_2018.checklist_building import BUILDING_ITEMS
from typehaus.jurisdictions.model_2018.checklist_systems import SYSTEMS_ITEMS
from typehaus.jurisdictions.profile import JurisdictionProfile
from typehaus.jurisdictions.registry import register_profile
from typehaus.model.nec import NEC

#: Registered checks that are no permit line anywhere, and why.
EXCLUSIONS: tuple[tuple[str, str], ...] = (
    # Crushed stone footings under a nonretaining cast-in-place foundation. The check still
    # runs: a house may author them ahead of the edition that has the section.
    ("code.R403_5_crushed_stone_footings",
     "2024 IRC R403.5, a section the 2018 IRC does not contain; it runs for a house that "
     "authors crushed stone footings ahead of the adoption, but it is not a permit line"),
    ("mep.hydrant_freeze_depth",
     "a fixture-durability rule (a yard hydrant's own freeze protection), not a "
     "permit-plan review item; it stays in the full check report"),
    # Not a CODE-tier check, and listed for that reason. R311.3.1 bounds a threshold only from
    # above; the premise here is authored on the wall (``Wall.min_threshold_step``).
    ("building_science.flood_step_threshold",
     "a durability rule on an authored premise (the surface at a wall's foot ponds), not a "
     "code article: no IRC section sets a minimum threshold height over standing water, so "
     "it stays in the full check report rather than on the permit checklist"),
)

MODEL_2018 = register_profile(JurisdictionProfile(
    name="model-2018",
    edition="2018 International Residential Code",
    effective_date="",
    irc_base="2018 IRC, unamended",
    irc_year=2018,
    nec_edition=NEC.EDITION,
    nec_base=NEC.EDITION,
    asce7_edition="7-16",
    asce_edition="ASCE/SEI 7-16",
    coverage_statement="A declared subset of the 2018 model codes; what each rule reads is "
                       "named in its finding.",
    books=MODEL_BOOKS,
    permit_items=BUILDING_ITEMS + SYSTEMS_ITEMS,
    permit_exclusions=EXCLUSIONS,
    # 408.6 wants the utility's available fault current, 230.67(E) a figure off the arrester's
    # label, and Article 680 a tub somebody has chosen.
    stageable=("electrical.panel_sccr", "electrical.spd_nominal_discharge", "code.NEC_680_spa"),
))

__all__ = ["MODEL_2018"]
