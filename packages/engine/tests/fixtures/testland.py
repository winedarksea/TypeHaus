"""Testland: a place that adopts the model codes alone, to show that no sheet, finding or
calculation speaks for another place. Every figure here is made up and is no code's.

Its checklist is Minnesota's lines without Minnesota's citations; the lines whose checks are
read from Minnesota's own rules are kept, and must stay open.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace

from typehaus.jurisdictions import (
    JurisdictionProfile,
    PrescriptiveEnvelope,
    register_profile,
    registry,
)
from typehaus.jurisdictions.books import MODEL_BOOKS
from typehaus.jurisdictions.minnesota import MN_2020
from typehaus.model.nec import NEC

#: Minnesota, its cities, its statutes and its rule chapters, however a sheet spells them.
ELSEWHERE = re.compile(
    r"Minnesota|Minneapolis|\bMinn\b|\bMN\b|\bSt\.? ?Paul|Saint Paul|Gopher|\bch\. 4714\b"
    r"|\b(?:13(?:00|03|05|09|22|46)|1800|4714)\.\d{4}|\b(?:216D|299F)\.", re.IGNORECASE)

TESTLAND = JurisdictionProfile(
    name="testland",
    edition="Testland Residential Code",
    effective_date="2020-01-01",
    irc_base="2018 IRC, unamended",
    irc_year=2018,
    nec_edition=NEC.EDITION,
    asce7_edition="7-16",
    asce_edition="ASCE/SEI 7-16",
    coverage_statement="Testland adopts the model codes with no amendment.",
    books=MODEL_BOOKS,
    frost_depth_in=31.0,
    seismic_design_category="A",
    soil_bearing_psf=1500.0,
    soil_class="GM",
    climate=PrescriptiveEnvelope(
        ceiling_r=43.0, floor_r=29.0, basement_wall_r=14.0, slab_r=9.0, window_u_max=0.31,
        door_u_max=0.31, zone="6", wall_options=((19.0, 0.0),), wall_u_max=0.061,
        ach50_max=2.75, code="the Testland energy code", table="Testland energy table"),
    permit_items=tuple(
        replace(item, code_refs=tuple(r for r in item.code_refs if not ELSEWHERE.search(r)))
        for item in MN_2020.permit_items),
    stageable=MN_2020.stageable,
)


@contextmanager
def as_testland() -> Iterator[JurisdictionProfile]:
    """Testland on the list of places, for as long as the test runs."""
    try:
        yield register_profile(TESTLAND)
    finally:
        registry._PROFILES.pop(TESTLAND.name, None)
