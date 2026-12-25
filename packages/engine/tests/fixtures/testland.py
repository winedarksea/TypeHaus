"""Testland: a place on the model codes alone, to show that no sheet, finding or calculation
speaks for another place. Every figure here is made up and is no code's.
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
from typehaus.jurisdictions.model_2018 import MODEL_2018

#: Minnesota, its cities, its statutes and its rule chapters, however a sheet spells them.
ELSEWHERE = re.compile(
    r"Minnesota|Minneapolis|\bMinn\b|\bMN\b|\bSt\.? ?Paul|Saint Paul|Gopher|\bch\. 4714\b"
    r"|\b(?:13(?:00|03|05|09|22|46)|1800|4714)\.\d{4}|\b(?:216D|299F)\.", re.IGNORECASE)

TESTLAND = replace(
    MODEL_2018,
    name="testland",
    edition="Testland Residential Code",
    coverage_statement="Testland adopts the model codes with no amendment.",
    frost_depth_in=31.0,
    seismic_design_category="A",
    soil_bearing_psf=1500.0,
    soil_class="GM",
    climate=PrescriptiveEnvelope(
        ceiling_r=43.0, floor_r=29.0, basement_wall_r=14.0, slab_r=9.0, window_u_max=0.31,
        door_u_max=0.31, zone="6", wall_options=((19.0, 0.0),), wall_u_max=0.061,
        ach50_max=2.75, code="the Testland energy code", table="Testland energy table"),
)


@contextmanager
def as_testland() -> Iterator[JurisdictionProfile]:
    """Testland on the list of places, for as long as the test runs."""
    try:
        yield register_profile(TESTLAND)
    finally:
        registry._PROFILES.pop(TESTLAND.name, None)
