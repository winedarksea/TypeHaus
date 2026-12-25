"""MN Residential code profile (#8/#10/#32) — versioned by edition.

Profile rigor (#32): declares edition, effective date, amendment history vs. IRC base,
and a coverage statement; every rule carries a citation; results are tri-state; output
wording never says "code compliant".

The checklist is the model codes' own, in Minnesota's words (``permit_items``). The climate
table and everything the state adds are here, so a second state is a module beside this one.
"""

from __future__ import annotations

from typehaus.jurisdictions.books import MINNESOTA, MODEL_BOOKS
from typehaus.jurisdictions.minnesota.citations import CITATIONS, LOCAL_RULES, LOCATE
from typehaus.jurisdictions.minnesota.coverage import COVERAGE
from typehaus.jurisdictions.minnesota.inspections import MN_INSPECTIONS
from typehaus.jurisdictions.minnesota.permit_items import PERMIT_ITEMS
from typehaus.jurisdictions.model_2018 import MODEL_2018
from typehaus.jurisdictions.profile import JurisdictionProfile, PrescriptiveEnvelope
from typehaus.model.nec import NEC

#: Minn. R. 1322 (2012 IECC) Table R402.1.1, climate zone 6.
MN_ZONE_6 = PrescriptiveEnvelope(ceiling_r=49.0, floor_r=30.0, basement_wall_r=15.0,
                                 slab_r=10.0, window_u_max=0.32, door_u_max=0.32,
                                 zone="6", neighbour_zone="7",
                                 wall_options=((20.0, 0.0), (13.0, 5.0)),
                                 wall_u_max=0.057,  # Table R402.1.3, frame wall
                                 # MN Rules 1322 amends N1102.4.1.2 to one figure statewide.
                                 ach50_max=3.0, code="MN 1322",
                                 table="Minnesota energy code table (MN 1322, IRC N1102.1.2)")

MN_2020 = JurisdictionProfile(
    name="mn-2020",
    edition="Minnesota Residential Code 2020 (MN Rules 1309)",
    effective_date="2020-03-31",
    irc_base="2018 IRC + MN amendments",
    irc_year=2018,
    nec_edition=NEC.EDITION,
    asce7_edition="7-16",
    # The electrical side is a SEPARATE cycle from the residential one and is now ahead of
    # it: Minnesota adopted the 2026 NEC effective 2026-08-17, so a permit filed on or after
    # that date is graded against 2026 while everything else here stays 2020/2018. One
    # profile name cannot carry both editions, which is why this is its own field rather
    # than being folded into the name — and why the name states the RESIDENTIAL edition,
    # the one the great majority of these rules come from.
    nec_base=f"{NEC.EDITION} (MN adoption effective 2026-08-17)",
    # MN Rules 1309.0010 adopts the 2018 IRC and 1305.0011 the 2018 IBC; the 2018 IRC's
    # Chapter 44 lists ASCE/SEI 7-16 (read on UpCodes, 2026-11-23). Neither rule names ASCE 7.
    asce_edition="ASCE/SEI 7-16 (referenced by the 2018 IRC and IBC adopted in "
                 "MN Rules 1309.0010 and 1305.0011)",
    coverage_statement=COVERAGE,
    books=(*MODEL_BOOKS, MINNESOTA),
    citations=CITATIONS,
    frost_depth_in=42.0,
    # Minnesota is Seismic Design Category A statewide: the mapped short-period spectral
    # response is low enough across the whole state that IRC Table R301.2.2.1's first row
    # applies, and MN Rules 1309.0301 carries no amendment raising it. Stated here because
    # it is the jurisdiction's fact, not the house's — see JurisdictionProfile for why.
    #
    # It is also what takes the seismic half of R602.10 out of scope: Minn. R. 1309 adopts
    # R602.10 with NO amendment, and R602.10.3 items 1-2 send an SDC A or B building to
    # Table R602.10.3(1) and its wind adjustments alone (decision #79).
    seismic_design_category="A",
    seismic_basis="Minnesota is category A statewide",
    statewide_wind_mph=115.0,
    wind_speed_rule="MN Rules 1309.0301",
    deck_load_rule="MN Rules 1309.0507",
    weathering="Severe (Minn. R. 1309.0301, subp. 2)",
    ice_barrier="Required (Minn. R. 1309.0301; IRC R905.1.2)",
    # IRC Table R401.4.1's clay/silt row, read ONLY where no soil class is known at all:
    # a declared class (the site's, else soil_class below) takes its own R401.4.1 row first
    # (checks/soil.site_soil_bearing_psf). A real geotechnical report supersedes both.
    soil_bearing_psf=1500.0,
    # Twin Cities metro glacial till backfill reads as GM/ML (silty gravel to inorganic
    # silt) — IRC Table R405.1's 45 psf/ft equivalent-fluid group, the middle of the three
    # columns. Like soil_bearing_psf above this is the PRESUMPTIVE value where no soils
    # report exists, and a real geotechnical report supersedes it.
    #
    # A parcel states its own soil on ``Site.soil_class``, which wins; this stays as the
    # regional presumption for a house with no soils report (→ ``checks/soil.py``).
    soil_class="GM",
    climate=MN_ZONE_6,
    # Minn. R. 1800.4200 subp. 4, verbatim. Subp. 3 requires it on EACH sheet the
    # licensee is responsible for, not once on the cover.
    seal_certification=(
        "I hereby certify that this plan, specification, or report was prepared by me "
        "or under my direct supervision and that I am a duly Licensed Professional "
        "Engineer under the laws of the state of Minnesota."
    ),
    deferral_rule="Minn. R. 1300.0130, subp. 9.B",
    rules=LOCAL_RULES,
    locate=LOCATE,
    # The energy certificate posted at the panel (Minn. R. 1322.0401).
    forms=("general.ventilation",),
    inspections=MN_INSPECTIONS,
    permit_items=PERMIT_ITEMS,
    permit_exclusions=MODEL_2018.permit_exclusions,
    stageable=MODEL_2018.stageable,
)
