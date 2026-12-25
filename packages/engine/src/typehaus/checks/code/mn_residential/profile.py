"""MN Residential code profile (#8/#10/#32) — versioned by edition.

Profile rigor (#32): declares edition, effective date, amendment history vs. IRC base,
and a coverage statement; every rule carries a citation; results are tri-state; output
wording never says "code compliant".

The profile also *owns* its permit checklist and its climate table, so adding a jurisdiction
is a new profile here rather than a code change across several modules.
"""

from __future__ import annotations

from typehaus.checks.code.mn_energy import MN_ZONE_6
from typehaus.checks.code.mn_residential.electrical_scope import (
    ELECTRICAL_COVERAGE,
    SOURCE_SIDE_COVERAGE,
)
from typehaus.checks.code.mn_residential.inspections import MN_INSPECTIONS
from typehaus.checks.engineered_rows import permit_items as engineered_permit_items
from typehaus.checks.jurisdiction import JurisdictionProfile, PermitItemSpec
from typehaus.findings import HouseInputError
from typehaus.model.nec import NEC, cite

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
    coverage_statement=(
        "Encodes a declared subset. "
        "Habitability, egress and circulation: R304.1 habitable floor area, R305 ceiling "
        "height, R310 emergency escape openings (sleeping rooms and basements), "
        "R311.2 egress door width and height, "
        "R311.3 landings at exterior doors, R311.6 hallway width, R311.7 stairways. "
        "Fall protection: R312.1 guards at stair wells, at raised walking surfaces and "
        "at the open sides of a flight, "
        "R312.1.3 guard opening limits, R311.7.8 stair handrails (height, grip, continuity, "
        "1-1/2\" wall clearance, 4-1/2\" projection, returned ends, R301.5 bracket "
        "spacing), and R312.2 window fall protection. "
        "Glazing: R308.4 safety glazing in hazardous locations. "
        "Fire safety: R302.5/R302.6 garage-to-dwelling separation (gypsum thickness, doors "
        "into sleeping rooms, ducts into garages), R302.13 floor-assembly protection and "
        "R316.4 the thermal barrier over foam plastic — the latter graded off authored "
        "assembly stacks, so R316.5's exceptions and any barrier breached on site are "
        "outside it; "
        "R314/R315 smoke and CO alarms per storey and per sleeping area, and a smoke "
        "head's offsets: 3 ft from a tub/shower room's door (R314.3.4), a fan blade and a "
        "supply register (NFPA 72 via R314.1), 6-20 ft from a cooking appliance (R314.3.3). "
        "R302.1 exterior walls, openings and roof projections against fire separation "
        "distance to the lot lines (wall ratings themselves are not modelled). "
        "Light and ventilation: R303.1 glazing and openable area, R303.3 local exhaust, "
        "MN 1322 R403.5 whole-house ventilation rate. "
        "Site: R401.3 lot drainage away from the foundation, local setbacks, and whether "
        "the parcel ring those setbacks are measured on is a certified survey. "
        "Energy: the N1102.1.2 prescriptive envelope and the N1102.4.1.2 air-leakage "
        "target. "
        "Attic: R807.1 access and R806.2 ventilation net free area. "
        "Structural: frost depth, the IRC span tables (wall headers by R602.7(1)/(2) at a "
        "load derived from the plan's bearing references), R703.8.4 anchored-veneer tie reach "
        "and airspace (Table R703.8.4(1) by the adopted edition), and manufacturers' "
        "published span "
        "tables where an element authors the row it was read at — no engineered analysis, "
        "no lateral system, no connection design. "
        "Plumbing: rough-in geometry and MN ch. 4714 sizing tables (sleeving, drain slope, "
        "wall occupancy, under-slab and footing clearance, sewer invert, DFU/WSFU sizing, "
        "trap-arm length) — no gas, no fixture venting beyond trap arms, no testing. "
        "Not covered within plumbing, because a PipeRun carries no support, hanger or "
        "guide field to measure a spacing between: pipe support spacing, UPC Table "
        "313.3 via Minn. R. 4714.0313 — which Minnesota reprints amended, stricter "
        "than the IRC for hubless cast iron (every other joint, every joint over 4 "
        "ft) and adding mid-story guides and 30 ft expansion to Schedule 40 PVC. "
        + ELECTRICAL_COVERAGE +
        "Energy storage: R327.2 UL 9540 listing and R327.3's habitable-space exclusion. "
        "R327.3 installation per the manufacturer's instructions, R327.4 inverter "
        "listing, R327.5 ventilation and R327.6 protection from impact are NOT covered. "
        "The 2021 R328 kWh caps and detection are advisories, not 2018 code. "
        "Rooftop PV access: R324.6 pathways, ridge setback and coverage on gable roofs "
        "(pathway live load, obstructions and escape-opening clearance are NOT covered). "
        + SOURCE_SIDE_COVERAGE +
        "Wall bracing: R602.10 in full for the wind path — line spacing (R602.10.1.3), "
        "the required length per line against Tables R602.10.3(1) and (2), minimum panel "
        "length (Table R602.10.5), panel location (R602.10.2.2/.2.3), the end conditions "
        "of a continuously sheathed line (R602.10.7) and panel support (R602.10.9). The "
        "SEISMIC tables R602.10.3(3)/(4) are not implemented, because Minnesota is SDC A "
        "statewide and R602.10.3 items 1-2 never reach them; R602.10.8's connection and "
        "fastening rules are printed as conditions of the pass and are NOT graded, the "
        "model carrying no nail schedule. "
        "Explicitly NOT covered, and not merely unimplemented: fireblocking (R302.11) "
        "other than at stacked floor chases, draftstopping (R302.12), crawl spaces (R408), "
        "and chimneys and solid-fuel appliances (R1001-R1004). "
        "Added 2026-10-13: R302.11 fireblocking at a floor chase stacked through two or "
        "more decks (code.fireblock_chase) — the sheet in the deck plane, its derived "
        "penetrations, the annular sealant and the mineral-wool fallback. Single-hole "
        "penetrations (item 4 outside a shaft) are not graded. "
        "Added 2026-09-17: notching and boring limits — R502.8.1 joists "
        "(mep.run_member_crossing), R602.6 studs (mep.run_through_stud) and R602.6.1 top "
        "plates (mep.run_through_plate), all graded against the ACTUAL resolved members "
        "rather than against a spacing, so a staggered wall is graded on the studs it has. "
        "An ENGINEERED member is UNKNOWN and not graded: an LVL, an I-joist and an "
        "open-web truss are cut to the fabricator's chart and no IRC table describes them. "
        "Since 2026-11-06 an I-joist IS graded once the house authors its maker's hole "
        "ladder (JoistHoleChart, end supports only), and an open-web truss once its deck "
        "quotes the maker's published web openings; anything else stays UNKNOWN. "
        "Also covered: R310.2.3 window wells, IMC 504 dryer exhaust, and ch. 4714 (UPC) "
        "608.5/507.5 water-heater relief discharge and pan. "
        "Added 2026-08-15: R302.7 under-stair protection, R303.7/R303.8 interior and "
        "exterior stairway illumination (presence and switching only — illuminance is a "
        "photometric result this model cannot compute), R403.1.6 sill-plate anchorage "
        "(the schedule rule, not a bolt count), R405.1 foundation drainage, MN Rules "
        "1309.0406 below-grade waterproofing (subp. 1 deletes IRC R406.1 outright, so "
        "dampproofing is not an option in this state and the rule is graded against subp. "
        "2's eight acceptable materials), and MN Rules 1303.2400-.2402 passive radon "
        "control — the state's "
        "own rule, with no IRC parent, covering the collection point, the sealed sump "
        "cover, the exhaust's separation from openings into conditioned space, and the "
        "power source for a future fan. Not covered within that radon rule, because the "
        "model carries no field to grade them: the soil-gas membrane laps, the 10 ft of "
        "perforated pipe under it, the vent labelling, the 24-inch fan clearance, and the "
        "R-4 insulation on pipe in unconditioned space. Not covered: "
        "assembly fire-resistance ratings beyond gypsum grade and thickness. "
        "Every permit item names the checks that answer it; this profile covers a declared "
        "subset of the code; results are never 'code compliant'."
    ),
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
    inspections=MN_INSPECTIONS,
    permit_items=(
        PermitItemSpec("Ceiling height / habitable attic",
                       ("code.R305_ceiling_height", "code.R304_1_floor_area",
                        "code.R304_2_min_dimension"),
                       ("IRC R305", "IRC R304")),
        # R310.1 is two requirements, and only the room-level one was encoded: a basement
        # with habitable space needs its own escape opening whether or not anyone sleeps in
        # it. The storey-level rule joins this line rather than opening a new one — a plan
        # reviewer asks "can you get out" once. A door into a well deeper than 44" is graded on its
        # route to grade (stair, or a ladder on R310.3.2.1's rung rules): `egress_route.py`.
        PermitItemSpec("Emergency escape and rescue openings",
                       ("code.R310_egress", "code.R310_1_storey_egress",
                        "code.R310_1_attic_egress",
                        "code.R310_2_3_window_well", "code.R310_2_3_1_well_ladder",
                        "code.R310_2_3_2_well_drainage", "code.R310_4_well_cover"),
                       ("IRC R310", "IRC R310.3.2.1"),
                       blocking=False),
        # R311.1: which door is the egress door is a designation (``Door.egress``), and the
        # R311.2 line below grades only that door.
        PermitItemSpec("Egress door", ("code.R311_1_egress_door",), ("IRC R311.1",)),
        # R311.2 fixes both dimensions of the required egress door; one permit line, two
        # checks — a plan reviewer measures the door once.
        PermitItemSpec("Egress door clear width and height",
                       ("code.R311_door_width", "code.R311_2_door_height"),
                       ("IRC R311.2",)),
        PermitItemSpec("Landings at exterior doors", ("code.R311_3_exterior_landing",),
                       ("IRC R311.3", "IRC R311.3.1"), blocking=False),
        # Claimed by the coverage statement since it was written, implemented by nothing:
        # the meta-tests catch a checklist item with no check and a check on no item, but
        # not a prose claim with neither.
        PermitItemSpec("Hallway width", ("code.R311_6_hallway_width",), ("IRC R311.6",),
                       blocking=False),
        PermitItemSpec("Stair geometry and headroom",
                       ("code.R311_7_stair_geometry", "code.R311_7_2_stair_headroom",
                        "code.R311_7_1_stair_width", "code.R311_7_6_landing_depth",
                        # The width rule measures the flight and the landing rule measures a
                        # landing that is an element; a head that lands on a wall TOP is
                        # neither, and had no rule at all — see stair_guards.py.
                        "code.R311_7_1_wall_top_landing",
                        # R311.7.5.1 twice over, because a flight has an inside and two
                        # ends. `structural.stair_riser_uniformity` grades the steps
                        # BETWEEN generated members, which are uniform unless the generator
                        # is wrong; `code.R311_7_5_1_stair_end_risers` grades the first and
                        # last against the floors they actually meet, which is where a
                        # building is. The second is the one a plan reviewer would find by
                        # hand, and until 2026-09-11 nothing here did.
                        "code.R311_7_5_1_stair_end_risers",
                        # ...and the gap between the treads: an open riser (open_risers.py).
                        "code.R311_7_5_1_open_risers",
                        # ...and a third question neither of those asks: the end-riser rule
                        # reads the arrival deck through the WELL, so a flight that stops
                        # short of its own opening edge arrives at the right height over
                        # open air. `code.R311_7_6_stair_arrival_floor` asks in plan.
                        "code.R311_7_6_stair_arrival_floor",
                        # ...and 36" of it past the top nosing, not only a footfall.
                        "code.R311_7_6_stair_head_landing",
                        # ...or, with no opening, the exception: a door at the head that
                        # does not swing over the stairs (stair_arrival.py).
                        "code.R311_7_6_door_at_stair_head",
                        # The going the resolver was asked for is not the depth it built:
                        # a head riser in front of its framing made every last tread 3/4"
                        # short. Measured nosing to nosing, landings and floors included.
                        "code.R311_7_5_2_tread_depth",
                        "code.R311_7_5_2_1_winder_treads",
                        "code.R311_7_10_1_spiral_stair",
                        "structural.stair_riser_uniformity"),
                       ("IRC R311.7", "IRC R311.7.5.1", "IRC R311.7.5.2",
                        "IRC R311.7.5.3", "IRC R311.7.10.1")),
        PermitItemSpec("Guards at stair-well openings", ("code.R312_1_guard",),
                       ("IRC R312.1",)),
        # The well rule above grades the *opening's* four edges against the deck that hosts
        # it. A flight's own side belongs to no deck ring, so it was the one raised walking
        # surface in the model with no rule on it — see stair_guards.py.
        # Blocking, like the well rule it sits beside and unlike the raised-edge rule below:
        # this is the same fall off the same stairway, and a reviewer who would hold a permit
        # for an unguarded well would hold it for an unguarded flight.
        PermitItemSpec("Guards at the open side of a stair",
                       ("code.R312_1_1_stair_open_side",),
                       ("IRC R312.1.1", "IRC R312.1.2")),
        # The stair-well rule above and structural.deck_guard covered two shapes of the same
        # requirement; every other raised edge went unmeasured.
        PermitItemSpec("Guards at raised walking surfaces", ("code.R312_1_guard_height",),
                       ("IRC R312.1.1", "IRC R312.1.2"), blocking=False),
        PermitItemSpec("Window fall protection", ("code.R312_2_window_fall_protection",),
                       ("IRC R312.2",), blocking=False),
        # Railing grew a handrail role, so this leaves permit_exclusions and joins the
        # checklist in the same change — a check may not be both.
        PermitItemSpec("Stair handrails",
                       ("code.R311_7_8_handrail", "code.R311_7_8_2_handrail_wall_clearance",
                        "code.R311_7_1_handrail_projection",
                        "code.R311_7_8_2_handrail_ends",
                        "code.R301_5_handrail_support_spacing"),
                       ("IRC R311.7.8", "IRC R311.7.8.2", "IRC R311.7.1", "IRC R301.5"),
                       blocking=False),
        PermitItemSpec("Guard opening limit", ("code.R312_1_3_guard_opening_limit",),
                       ("IRC R312.1.3",), blocking=False),
        PermitItemSpec("Safety glazing", ("code.R308_4_safety_glazing",),
                       ("IRC R308.4",), blocking=False),
        # Its own line rather than folded into the one above: R308.4 asks whether the unit
        # in a hazardous *location* is safety glass, and R308.4.4 asks whether glass used as
        # the guard itself has the redundancy that section wants. A reviewer asks those two
        # questions of different drawings.
        PermitItemSpec("Structural glass guards", ("code.R308_4_4_glass_guard",),
                       ("IRC R308.4.4",)),
        PermitItemSpec("Garage / dwelling separation",
                       ("code.R302_5_garage_separation",),
                       ("IRC R302.5.1", "IRC R302.5.2", "IRC R302.6"), blocking=False),
        PermitItemSpec("Garage floor surface and slope", ("code.R309_1_garage_floor",),
                       ("IRC R309.1",)),
        # Non-blocking: past 24" the rule IS an approval the building official gives on this set.
        PermitItemSpec("Fill under floor slabs", ("code.R506_2_1_slab_fill",),
                       ("IRC R506.2.1",), blocking=False),
        PermitItemSpec("Floor assembly protection", ("code.R302_13_floor_protection",),
                       ("IRC R302.13",), blocking=False),
        PermitItemSpec("Fireblocking at floor chases", ("code.fireblock_chase",),
                       ("IRC R302.11",)),
        # Non-blocking, like its two neighbours above: the rule is graded off authored
        # assemblies, so it can say the drawn stack puts a barrier over the foam and cannot
        # say the built one does. R316.5's exceptions are not modelled either. That is a
        # useful reviewer's line and not a gate.
        PermitItemSpec("Thermal barrier over foam plastic",
                       ("code.R316_4", "code.R316_5_11_rim_foam"),
                       ("IRC R316.4", "IRC R316.5.11"), blocking=False),
        PermitItemSpec("Under-stair protection", ("code.R302_7_under_stair_protection",),
                       ("IRC R302.7",)),
        # Two rules, one permit line: a reviewer asks "is the stair lit, and can you switch
        # it from both ends" once, and the interior/exterior split is the code's own way of
        # saying where the fixture goes, not a second question.
        PermitItemSpec("Stairway illumination",
                       ("code.R303_7_stairway_illumination",
                        "code.R303_8_exterior_stairway_illumination"),
                       ("IRC R303.7", "IRC R303.8")),
        PermitItemSpec("Habitable light and ventilation",
                       ("code.R303_1_light_and_ventilation",), ("IRC R303.1",),
                       blocking=False),
        PermitItemSpec("Bathroom and kitchen exhaust", ("code.R303_3_local_exhaust",),
                       ("IRC R303.3", "IMC Table 403.3.1.1"), blocking=False),
        PermitItemSpec("Whole-house ventilation rate",
                       # The interlock is how an ERV riding an AH's ducts delivers the rate.
                       ("code.N1103_6_whole_house_ventilation", "mep.erv_blower_interlock"),
                       # Minnesota's own arithmetic, not ASHRAE 62.2's and not the IRC's:
                       # 0.02 cfm/sf + 15 cfm per (bedroom + 1), half of it continuous.
                       ("MN 1322 R403.5",), blocking=False),
        PermitItemSpec("Attic access", ("code.R807_1_attic_access",
                       "code.R402_2_4_attic_access"), ("IRC R807.1", "IECC 2012 R402.2.4"),
                       blocking=False),
        PermitItemSpec("Asphalt shingle roofing", ("code.R905_2_2_shingle_slope",
                       "code.R905_1_2_ice_barrier", "code.R905_2_4_shingle_wind_class",
                       "code.R905_2_5_shingle_fasteners", "code.R905_2_8_2_valley_lining",
                       "code.R903_2_1_wall_roof_flashing"),
                       ("IRC R905.1.2", "IRC R905.2", "IRC R903.2.1")),
        PermitItemSpec("Attic ventilation", ("code.R806_2_attic_ventilation",
                                              "code.R806_3_vent_space"),
                       ("IRC R806.2", "IRC R806.3"), blocking=False),
        # The other half of R806, and the half catlin actually builds to. R806.2's ratio
        # scope-passes on an unvented roof by naming this section, so this item grades what
        # the unvented roof has to satisfy — insulation placement, the Table R806.5
        # condensation-control R-value and the two vapour-retarder rules.
        # BLOCKING: a hot roof that misses this is a rotting deck, not a paperwork gap, and
        # the reference house's own condensation gate defers to it.
        PermitItemSpec("Unvented roof insulation and vapour retarders",
                       ("code.R806_5_unvented_roof",),
                       ("IRC R806.5", "IRC Table R806.5")),
        PermitItemSpec("Receptacle locations and listed floor boxes",
                       ("code.E3902_gfci_locations", "code.E3905_7_floor_boxes",
                        "code.NEC_210_52_G_garage_receptacles",
                        "code.NEC_210_52_E3_balcony_receptacles"),
                       (cite(NEC.GFCI), cite(NEC.FLOOR_BOX), cite(NEC.GARAGE_RECEPTACLE),
                        cite(NEC.BALCONY_RECEPTACLE)),
                       blocking=False),
        # Blocking, unlike the two beside it: the staging lane exists for a rule the
        # reference house cannot answer yet, and this one it can — every basin in the plan
        # resolves, and the receptacle serving it either exists or does not.
        # Lane D's 210 outlets and stair switching (owner, 2026-11-14: promoted to CODE).
        PermitItemSpec("Required outlets, garage branch and stair switching",
                       ("electrical.outdoor_front_back_receptacles",
                        "electrical.laundry_receptacle", "electrical.hallway_receptacle",
                        "electrical.foyer_receptacle",
                        "electrical.garage_branch_circuit",
                        "electrical.stair_lighting_control"),
                       (cite(NEC.OUTDOOR_FRONT_BACK), cite(NEC.LAUNDRY_RECEPTACLE),
                        cite(NEC.HALLWAY_RECEPTACLE), cite(NEC.FOYER_RECEPTACLE),
                        cite(NEC.GARAGE_BRANCH),
                        cite(NEC.STAIR_SWITCHES))),
        PermitItemSpec("Outdoor receptacles weather-resistant",
                       ("electrical.outdoor_receptacle_wr",),
                       (cite(NEC.DAMP_RECEPTACLE, NEC.WET_RECEPTACLE),)),
        PermitItemSpec("Bathroom basin receptacle",
                       ("code.E3901_6_bathroom_receptacle",),
                       (cite(NEC.BATHROOM_RECEPTACLE),)),
        PermitItemSpec("AFCI branch circuits", ("code.E3902_16_afci",),
                       (cite(NEC.AFCI_DWELLING),), blocking=False),
        PermitItemSpec("Surge protection and bathroom circuit",
                       ("code.NEC_215_18_spd", "code.NEC_210_11_C3_bathroom_circuit"),
                       (cite(NEC.FEEDER_SPD, NEC.SERVICE_SPD), cite(NEC.BATHROOM_BRANCH))),
        # Panel tops, not handles: a type with no handle offset grades its body top.
        PermitItemSpec("Panelboard handle height", ("electrical.panel_handle_height",),
                       (cite(NEC.OCPD_HEIGHT), cite(NEC.SWITCH_HEIGHT))),
        PermitItemSpec("Panelboard working and dedicated space",
                       ("electrical.panel_working_space", "electrical.panel_dedicated_space",
                        "electrical.working_space_lighting",
                        "electrical.outdoor_working_space"),
                       (cite(NEC.WORKING_SPACE), cite(NEC.DEDICATED_SPACE),
                        cite(NEC.WORKING_ILLUMINATION), cite(NEC.DEDICATED_SPACE_OUTDOOR))),
        # The energy storage system, as the adopted 2018 IRC R327 has it. The kWh caps and
        # detection are 2021 R328 and grade as advisories (energy_storage_anticipated.py).
        PermitItemSpec("Energy storage system",
                       ("code.R327_ess_listing", "code.R327_ess_location"),
                       ("IRC R327.2", "IRC R327.3")),
        PermitItemSpec("Rooftop PV roof access", ("code.R324_rooftop_pv_access",),
                       ("IRC R324.6.1", "IRC R324.6.2")),
        # The two source-side NEC rules. Separate item from the ESS: an inspector signs off
        # on a backfeed breaker and a roof shutdown at a different moment than on a battery.
        PermitItemSpec("PV interconnection and rapid shutdown",
                       ("code.NEC_705_12_interconnection",
                        "code.NEC_690_12_rapid_shutdown", "code.NEC_705_30_source_ocpd"),
                       (cite(NEC.INTERCONNECTION_120PCT), cite(NEC.RAPID_SHUTDOWN_ARRAY),
                        cite(NEC.SOURCE_OCPD))),
        # Grounding and bonding (decision #123), read off model.grounding.
        PermitItemSpec("Grounding electrode system",
                       ("code.NEC_250_50_electrode_system", "code.NEC_250_53_rods",
                        "code.NEC_250_66_gec_size", "code.NEC_250_24_neutral_bond"),
                       (cite(NEC.ELECTRODE_SYSTEM), cite(NEC.ROD_INSTALLATION),
                        cite(NEC.GEC_SIZE), cite(NEC.SERVICE_GROUNDING))),
        # Staged: whether a footing on a drained, foam-sided bed is "in direct contact with
        # the earth" is the inspector's reading, so it answers UNKNOWN until they make it.
        # A lone rod's 25 ohm reading (250.53(A)(2) Ex.) is staged too: taken once driven.
        PermitItemSpec("Electrode earth contact and rod resistance",
                       ("code.NEC_250_52_ufer", "code.NEC_250_53_lone_rod_resistance"),
                       (cite(NEC.CONCRETE_ENCASED), cite(NEC.ROD_INSTALLATION)),
                       blocking=False),
        PermitItemSpec("Separate building grounding", ("code.NEC_250_32_separate_buildings",),
                       (cite(NEC.SEPARATE_BUILDING),)),
        PermitItemSpec("Intersystem, water pipe and lightning bonding",
                       ("code.NEC_250_94_ibt", "code.NEC_250_104_water_bond",
                        "code.NEC_250_106_lps_bond"),
                       (cite(NEC.INTERSYSTEM_BONDING), cite(NEC.WATER_PIPE_BOND),
                        cite(NEC.LIGHTNING_BOND))),
        PermitItemSpec("PV system grounding", ("code.NEC_690_47_pv_grounding",),
                       (cite(NEC.PV_GROUNDING),)),
        PermitItemSpec("PV installation",
                       ("code.NEC_690_4_pv_bathroom", "code.NEC_690_7_max_voltage",
                        "code.NEC_690_31_dc_wiring", "code.NEC_690_45_pv_egc_size",
                        "code.NEC_690_12_initiation"),
                       (cite(NEC.PV_BATHROOM), cite(NEC.PV_MAX_VOLTAGE_DWELLING),
                        cite(NEC.PV_DC_WIRING_BUILDING), cite(NEC.PV_EGC_SIZE),
                        cite(NEC.RAPID_SHUTDOWN_DWELLING))),
        PermitItemSpec("Service surge protection", ("code.NEC_230_67_service_spd",),
                       (cite(NEC.SERVICE_SPD),)),
        PermitItemSpec("Dryer exhaust", ("code.M1502_dryer_exhaust",), ("IMC 504",),
                       blocking=False),
        # Gates since catlin authored EQ-S-HP1-AH's auxiliary pan and float switch (2026-11-12).
        PermitItemSpec("Condensate overflow protection", ("mep.condensate_overflow",),
                       ("MN Mechanical Code (Minn. R. 1346.0050, IMC 2018) 307.2.3",),
                       blocking=True),
        PermitItemSpec("Attic appliance access", ("mep.attic_appliance_access",),
                       ("MN Mechanical Code (Minn. R. 1346.0050, IMC 2018) 306.3",),
                       blocking=True),
        # Linesets against the outdoor unit's published piping table (decision #139). Not
        # blocking while catlin's tables hold unread rows and its port stations are schematic.
        PermitItemSpec("Refrigerant linesets", ("mep.lineset_limits", "mep.lineset_reach"),
                       ("MN Mechanical Code (Minn. R. 1346.0050, IMC 2018) 304.1",),
                       blocking=False),
        # ** THE CITATION WAS IRC P2801.6 / P2804.6.1 AND MINNESOTA DELETED BOTH. ** Same
        # reason as the two below: 1309.0010 subp. 3.D strikes IRC ch. 25-33. UPC 608.5 is
        # the relief discharge and 507.5 the pan (Minn. R. 4714.0507 deletes 507.6-507.11
        # and 507.14-507.23, leaving 507.5 standing). The id spells Minn. R. 4714.0608,
        # which rewrites 608.5 (renamed from `code.P2804_...` 2026-09-23).
        PermitItemSpec("Water-heater relief and pan", ("code.MN_4714_0608_water_heater_relief",
                                                       "mep.pex_water_heater_clearance"),
                       ("MN Plumbing Code (ch. 4714) 608.5",
                        "MN Plumbing Code (ch. 4714) 507.5",
                        "MN Plumbing Code (ch. 4714) 604.13"), blocking=False),
        # UPC 408.5 via Minn. R. 4714.0050 (4714.0408 amends only 408.7): the shower door
        # opens to 22" clear. IRC P2708.1 is struck with ch. 25-33 (#152).
        PermitItemSpec("Shower door opening", ("code.MN_4714_0408_shower_door",),
                       ("MN Plumbing Code (ch. 4714) 408.5",)),
        PermitItemSpec("Smoke / CO alarm placement",
                       ("code.R314_R315_alarms", "code.R315_garage_alarms"),
                       ("IRC R314", "IRC R315")),
        # R314.3's actual requirement — an alarm on *each* storey, basements included — had
        # no rule: the existing check only visits storeys that have a bedroom on them, so a
        # basement with zero alarms passed the gate. Non-blocking until the house carries the
        # alarms the rule asks for.
        PermitItemSpec("Smoke alarm offsets", ("code.R314_alarm_offsets",),
                       ("IRC R314.3.3", "IRC R314.3.4", "NFPA 72 29.11.3.4")),
        PermitItemSpec("Alarms on every storey",
                       ("code.R314_alarm_every_storey", "code.R315_co_every_sleeping_area"),
                       ("IRC R314.3", "IRC R314.4", "IRC R315.3"), blocking=False),
        # R401.3 was two registered checks no checklist item referenced — precisely the
        # drift the coverage test now prevents. Lot drainage is a permit-plan requirement,
        # and the coverage statement above has always claimed it.
        PermitItemSpec("Lot drainage away from the foundation",
                       ("code.R401_3_grading", "code.R401_3_impervious"), ("IRC R401.3",)),
        PermitItemSpec("Site setbacks", ("code.site_setback",), ("local zoning",)),
        PermitItemSpec("Exterior walls and fire separation distance",
                       ("code.R302_1_exterior_walls",), ("IRC R302.1",)),
        # NON-BLOCKING, deliberately. Every setback, lot-area and coverage figure on the
        # set is measured off the parcel ring, so an uncertified ring is a real gap — but
        # it is a gap the *reviewer* closes, not one the engine can. The survey is a
        # separate submittal by a licensed land surveyor and arrives on its own schedule;
        # a house drawn against a placeholder lot still has a foundation plan, a framing
        # plan and an energy certificate worth printing and reading. Blocking here would
        # only teach a house to suppress the line, and a suppressed check says nothing on
        # the sheet, while this one prints "PLACEHOLDER — NOT A SURVEY" in stamp red on
        # the cover. An honest red line beats a silent one.
        PermitItemSpec("Certified parcel survey", ("code.site_parcel_is_surveyed",),
                       ("local zoning",), blocking=False),
        PermitItemSpec("Energy prescriptive envelope", ("code.energy_prescriptive",),
                       ("IRC N1102.1.2",)),
        PermitItemSpec("Frame-wall interior vapour retarder",
                       ("code.MN_1309_0702_vapor_retarder",), ("Minn. R. 1309.0702",)),
        PermitItemSpec("Envelope air-leakage target", ("code.N1102_4_air_leakage",),
                       ("IRC N1102.4.1.2", "MN Rules 1322")),
        PermitItemSpec("Foundation frost depth", ("structural.frost_depth",), ("IRC R403.1.4",)),
        # Added 2026-11-04. Non-blocking: catlin's W-B-BRICK reaches 6 1/2" to the studs,
        # inside only the 2024 IRC's W2.8 row, so under this 2018 base the line reads its
        # `veneer_anchor` item (an R104.11 alternate). It flips when that item closes.
        PermitItemSpec("Anchored masonry veneer tie reach and airspace",
                       ("structural.veneer_cavity_width",),
                       ("IRC R703.8.4", "IRC R703.8.4.1", "IRC Table R703.8.4(1)"),
                       blocking=False),
        PermitItemSpec("Footings under framed bearing walls",
                       ("structural.bearing_wall_footing",), ("IRC R403.1", "IRC R403.1.1")),
        PermitItemSpec("Footings beside a deeper dig bear on undisturbed soil",
                       ("structural.footing_bearing",), ("IRC R403.1", "IRC R401.4")),
        PermitItemSpec("Strip footing width and thickness", ("structural.footing_size",),
                       ("IRC R403.1.1", "IRC Table R403.1(1)")),
        PermitItemSpec("Sill-plate anchorage", ("code.R403_1_6_foundation_anchorage",),
                       ("IRC R403.1.6",)),
        # Added 2026-11-02. Non-blocking while catlin's W-B-N2 restraint (the stair well fills
        # its footnote f joist spaces) waits on an EOR detail; the line still prints its UNKNOWN.
        PermitItemSpec("Foundation wall top restraint", ("code.MN_1309_0404_wall_top",),
                       ("Minn. R. 1309.0404",), blocking=False),
        # Added 2026-09-23. What the mix must state for its exposure class — a spec line the
        # reviewer reads off the concrete schedule, not an inspection (the footing
        # inspection already carries mix_matches_exposure). Non-blocking: catlin's mixes do
        # not yet state chloride, cement type or aggregate reactivity.
        PermitItemSpec("Concrete materials for the exposure class",
                       ("structural.concrete_chloride_limit", "structural.concrete_scm_caps",
                        "structural.concrete_sulfate_cement", "structural.concrete_asr",
                        "structural.concrete_mix_matches_exposure"),
                       ("ACI 318-19 Table 19.3.2.1", "ACI 318-19 §26.4.2.2"),
                       blocking=False),
        # An isolated pad or pier footing poured into another pour's volume is a combined
        # footing nobody designed. Geometry only, and catlin answers it, so it gates.
        PermitItemSpec("Isolated pours clear of other concrete",
                       ("structural.concrete_interference",),
                       ("IRC R403.1.1", "ACI 318-19 §13.3.4")),
        # Drainage and waterproofing are one sheet's worth of review — "how does water get
        # away from this concrete" — but two independent findings, because a wall can have
        # tile and no membrane or the reverse. The second cites the Minnesota rule and not
        # the IRC section it replaces, the convention 1309.0305 already set: subp. 1 deletes
        # R406.1 in its entirety, so citing R406.1 on a Minnesota permit set cites nothing.
        PermitItemSpec("Foundation drainage and waterproofing",
                       ("code.R405_1_foundation_drainage",
                        "code.MN_1309_0406_waterproofing"),
                       ("IRC R405.1", "Minn. R. 1309.0406")),
        # Minnesota's own rule, with no IRC parent: every new residential structure in the
        # state gets a passive soil-gas system, and it is drawn on the foundation and
        # plumbing sheets rather than described in a note.
        PermitItemSpec("Passive radon control system", ("code.MN_1303_2402_radon",),
                       ("MN Rules 1303.2400-.2402",)),
        PermitItemSpec("Floor joist span table", ("structural.ijoist_span",),
                       ("manufacturer span table",)),
        PermitItemSpec("Plumbing sleeve alignment", ("mep.sleeve_alignment",), ()),
        # Grouped, because they are two halves of one line on the reviewer's list and two
        # complements in the engine: `drain_slope` grades a run by its FLATTEST segment
        # (where the water stops) and `drain_offset_geometry` by its steepest (where the
        # geometry stops being a fitting).
        #
        # ** THE CITATION WAS IRC P3005.3 AND MINNESOTA DELETED IT. ** Minn. R. 1309.0010
        # subp. 3.D strikes IRC chapters 25-33; P3005 is in chapter 30. The sizing and
        # trap-arm items below already cite ch. 4714 correctly, so this line was the one
        # place the profile disagreed with itself about which plumbing code applies.
        # UPC 708.0 is 1/4"/ft at every size and 706.3 governs a change in direction.
        # `drain_tie_in` joins this line rather than earning its own: a reviewer asks
        # "does this drainage system fall correctly and are its fittings right" as ONE
        # question, and a new label would need a staging entry and a MAX_NON_BLOCKING_ITEMS
        # bump — a ratchet moving the wrong way for no gain. This item is already
        # blocking=True, so neither ratchet moves.
        PermitItemSpec("Plumbing drain slope and offsets",
                       ("mep.drain_slope", "mep.drain_offset_geometry",
                        "mep.drain_tie_in", "mep.vent_grade", "mep.drain_cleanouts"),
                       ("MN Plumbing Code (ch. 4714) 708.0",
                        "MN Plumbing Code (ch. 4714) 706.3",
                        "MN Plumbing Code (ch. 4714) 905.1",
                        "MN Plumbing Code (ch. 4714) 707.4")),
        # Every one of these plumbing checks answers a line a plan reviewer actually asks
        # about, so they go on the checklist rather than into the exclusion list — the
        # pour-day sleeve schedule most of all, since it is the one item that cannot be
        # corrected after the fact.
        PermitItemSpec("Cast-in sleeve coverage", ("mep.sleeve_coverage",), ()),
        # Grouped: both answer "is the pipe in this wall, and can the wall still do its job".
        PermitItemSpec("Plumbing in framed walls",
                       ("mep.wet_wall_occupancy", "structural.wet_wall_bearing"), ()),
        # Grouped as one line for the same reason: pipe against concrete below grade.
        # `under_slab_burial` contributes nothing on a house with no under-slab drainage,
        # which is why it is not a line of its own — an item with no findings at all grades
        # UNKNOWN, and "this house routes its basement main at the ceiling" is not an
        # unevaluated permit question.
        #
        # ** THE CITATION WAS IRC P2604 AND MINNESOTA DELETED IT TOO. ** The comment above
        # called P3005.3 "the one place the profile disagreed with itself". It was not:
        # 1309.0010 subp. 3.D strikes IRC ch. 25-33 and P2604 is in ch. 26. The governing
        # text is UPC ch. 3, incorporated at Minn. R. 4714.0050 — 314.1 is the 45 degree
        # influence line off "the bottom exterior edge of the footing" that
        # `footing_clearance` measures, 314.4 the bedding `under_slab_burial` grades.
        # Minn. R. 4714.0314 once deleted UPC 314.0-314.4 outright; 45 SR 1007 (2021-09-27)
        # REPEALED that deletion, so ch. 3 applies unamended. The rule is here because a
        # repeal put it back — the kind of thing a stale citation hides.
        # The finding prose in `checks/mep/plumbing_concrete.py`, `resolve/mep_sleeves.py`
        # and the catlin plan files was swept to match on 2026-09-19; nothing in the
        # plumbing band says "IRC P2604" any more.
        # A sump pit is not a trench, so 314.1 does not reach it: `mep.pit_footing_clearance`
        # is an integrity clash (pit vs footing concrete) and is not on this item.
        PermitItemSpec("Pipe below and beside concrete",
                       ("mep.under_slab_burial", "mep.footing_clearance"),
                       ("MN Plumbing Code (ch. 4714) 314.1",
                        "MN Plumbing Code (ch. 4714) 314.4")),
        PermitItemSpec("Building sewer invert at the exit sleeve",
                       ("mep.sewer_exit_invert",), ()),
        PermitItemSpec("Drain and supply pipe sizing", ("mep.pipe_sizing",),
                       ("MN Plumbing Code (ch. 4714) Tables 702.1, 703.2, 610.3, 610.4",)),
        PermitItemSpec("Trap-arm length", ("mep.trap_arm_length",),
                       ("MN Plumbing Code (ch. 4714) Table 1002.2",)),
        PermitItemSpec("Aggregate vent area", ("mep.vent_aggregate_area",),
                       ("MN Plumbing Code (ch. 4714) 904.1 (4714.0050, unamended)",)),
        # Grouped as one line because a reviewer asks them as one question — "how is the
        # potable supply controlled and protected" — and because two of the three are
        # contingent on what the house contains: a plan with no hose connection produces no
        # backflow findings and one with no washer no arrestor findings, and either alone
        # would grade an item UNKNOWN for the honest reason that the house has nothing to
        # evaluate.
        #
        # ** THE CITATIONS WERE IRC P2902 / P2903.5 / P2903.9.1 AND MINNESOTA DELETED
        # THEM. ** Same strike, 1309.0010 subp. 3.D. What a Minnesota reviewer opens is
        # UPC 606.2 (the fullway valve on the building supply) with 606.6 (access to it),
        # 603.5.7 (a backflow preventer or vacuum breaker at every hose thread), and
        # 609.10 (a water-hammer arrester where a quick-acting valve is installed).
        PermitItemSpec("Water supply protection and shutoff",
                       ("mep.main_shutoff", "mep.backflow_prevention",
                        "mep.water_hammer_arrestor"),
                       ("MN Plumbing Code (ch. 4714) 606.2",
                        "MN Plumbing Code (ch. 4714) 606.6",
                        "MN Plumbing Code (ch. 4714) 603.5.7",
                        "MN Plumbing Code (ch. 4714) 609.10")),
        # A control valve immediately ahead of each appliance and slip-joint supply, or a
        # valved port on a readily accessible home-run manifold (notes/supply_isolation_basis.md).
        PermitItemSpec("Fixture and appliance control valves", ("mep.fixture_control_valve",),
                       ("MN Plumbing Code (ch. 4714) 606.5",
                        "MN Plumbing Code (ch. 4714) 606.6")),
        PermitItemSpec("Hot-water pipe insulation", ("mep.pipe_insulation",),
                       ("MN Rules 1322.0010 (2012 IECC) R403.4.2",)),
        PermitItemSpec("Duct and plenum insulation", ("mep.duct_insulation",),
                       ("MN Rules 1322.0403 Table R403.2.1",)),
        # A balanced ventilator's outdoor-side terminations. A plan reviewer
        # does look at these — an intake within ten feet of a discharge short-circuits the
        # machine, and one within three feet of a plumbing vent draws sewer gas into every
        # room the supply side feeds — and both are distances measured off the elevation
        # rather than judgment. Non-blocking: the third thing the check grades, hood height
        # above drifted snow, is a cold-climate rule of thumb with no section behind it.
        # These four items gate only because Result.NOT_APPLICABLE exists: a house with no
        # battery / PV / ventilator / glass guard has its checks resolve N/A rather than
        # UNKNOWN, so the line can gate without failing a house that owns none of the
        # equipment.
        PermitItemSpec("ERV outdoor-air intake and exhaust terminations",
                       ("mep.erv_outdoor_terminals", "mep.erv_terminal_lot_lines"),
                       ("IMC 401.4", "IMC 501.3.1")),
        # Decisions #165-#166 (starter Cape P6).
        PermitItemSpec("Vent terminal clearances", ("mep.vent_termination_clearance",),
                       ("IFGC 503.8", "Minn. R. 1322.0403 R403.5.11")),
        # Decision #179: a burner's own pipes, read against its installation manual.
        PermitItemSpec("Appliance vent and combustion-air piping",
                       ("mep.appliance_vent_reach", "mep.appliance_vent_length",
                        "mep.appliance_vent_slope", "mep.appliance_vent_material"),
                       ("IFGC 2018 503.2.3", "IFGC 2018 503.4.1", "IFGC 2018 503.9")),
        PermitItemSpec("Kitchen makeup air", ("code.MN_1346_0501_makeup_air",),
                       ("Minn. R. 1346.0501 Table 501.4.1",)),

        # --- Engineered design ----------------------------------------------------------
        #
        # Five requirements this house's geometry puts *outside* the prescriptive tables: a
        # 10' cantilever retaining wall, two round columns on belled piers, an I-joist rafter
        # and a trussed garage roof are all STRUCTURAL, so coverage scoped to Tier.CODE alone
        # would miss them. `test_permit_coverage.py` enforces that any finding carrying
        # `Authority.ENGINEERED` is on one of these lines or explicitly excluded.
        #
        # Whether a given house's version of one of these is engineered at all is decided
        # by the house, not by the profile — 10 feet of unbalanced fill here, 3 feet next
        # door — which is why PermitItemSpec carries no `engineered` flag and
        # PermitChecklistItem.authority is derived from the matched findings instead.
        #
        # With no calculation registered for a kind, every one of its findings is UNKNOWN —
        # `engineered()`'s NO_CALC branch — so an item stays non-blocking until the commit
        # that registers its calculation flips it to blocking; `haus engineering` is the
        # worklist. Retaining walls are BLOCKING: `engineering/retaining_wall` and
        # `engineering/retaining_system` are registered, so a regression on
        # `structural.foundation_unbalanced_fill` now stops the permit set instead of passing
        # quietly in a non-gating lane.
        #
        # This moves the DRAFT gate only. `--sealed` is untouched: these items carry no
        # professional signoff and `PermitChecklistItem.sealed` still says so, which is the
        # honest reading of a screening on presumptive values with no geotechnical report.
        PermitItemSpec("Retaining walls outside the prescriptive path",
                       ("structural.foundation_unbalanced_fill",),
                       ("IRC R404.1.1", "IRC R404.4")),
        # BLOCKING since 2026-09-11. The item was non-blocking on the standing rule that a
        # kind with no registered calculation reports UNKNOWN and cannot gate. It no longer
        # has that excuse: a wide opening's header is answered by the beam supplier's own
        # published table, and `structural.header_prescriptive` grades an authored
        # `Door.published_span` against the model. A house that authors neither the beam nor
        # the row still gets UNKNOWN — which now correctly stops the permit set, because the
        # missing thing is authoring, not somebody else's seal.
        PermitItemSpec("Headers over wide openings (published table)",
                       ("structural.header_prescriptive",),
                       ("IRC R602.7", "manufacturer's published header table")),
        # NON-BLOCKING until the house triages its UNKNOWNs: every header up to 8' read off
        # 2018 R602.7(1)/(2) at its derived load (decision #116). An interior wall carrying
        # roof, a point load in a span or a bearing wall with nothing derivable on it has no
        # row and stays UNKNOWN until a header-guide row, a move or an engineered item.
        PermitItemSpec("Headers up to 8' (IRC R602.7 tables) and wall roles",
                       ("structural.header_span", "structural.wall_role_load",
                        "structural.flat_2x4_nonbearing_header",
                        "structural.stacked_line_ladder", "structural.point_load_on_plate",
                        "structural.floor_beam_span"),
                       ("IRC R602.7", "IRC R602.7.4", "IRC Table R602.7(1)",
                        "IRC Table R602.7(2)", "IRC R602.3.2", "IRC R602.3.3"),
                       blocking=False),
        # A deck hung off a wall: the ledger, its anchors and the wall face. On concrete the
        # anchor spacing is the anchor maker's, so the verdict there is UNKNOWN until read.
        PermitItemSpec("Deck ledgers and their attachment",
                       ("structural.deck_ledger",),
                       ("IRC R507.9", "AWC DCA6 ledger attachment")),
        PermitItemSpec("Deck and porch posts and their footings",
                       ("structural.deck_post_size", "structural.deck_footing_size"),
                       ("IRC R507.3", "IRC R507.4"), blocking=False),
        # A post standing on FRAMING rather than on the ground. R507 sizes the section and
        # the footing under it; what neither table publishes is the cross-grain bearing where
        # a 6x6 lands on the flat of a joist, which is the limit state that actually governs
        # there and is an NDS §3.10 calculation. Its own item, not folded into the one above:
        # it cites a different document and it is a different joint.
        PermitItemSpec("Posts bearing on framing (cross-grain bearing)",
                       ("structural.deck_post_bearing",),
                       ("AWC NDS 2018 §3.10", "IRC R507.1"), blocking=False),
        # Two lines added 2026-09-03 with the catlin balcony redesign, and both are here for
        # the same reason the item above is: R507's tables publish sawn lumber, and a member
        # the table has no row for is engineered work a plan reviewer has to be able to see
        # on the checklist.
        #
        # `structural.deck_beam_span` reaches this when a deck beam is a glulam, an LVL or
        # any section outside Table R507.5(1)'s 2x8-2x12 plies.
        # BLOCKING since 2026-09-11, for the same reason and in the same commit as the
        # header line above: the supplier publishes a deck-guide row for the glulam IRC
        # Table R507.5(1) has none for, so this is a table read and not a deferral.
        #
        # ** IT IS BOTH A TABLE READ AND A DESIGN AGAIN, SINCE 2026-09-18. ** The supplier's
        # row is published DRY-USE and these beams stand in weather, so the row is refused
        # on `PublishedSpan.service_condition` and `engineering/glulam_beam` carries the
        # verdict as a registered kind. A reviewer following this line reaches a record with
        # a fingerprint and an oracle, which is what it should have reached all along.
        PermitItemSpec("Deck beams outside the beam span table",
                       ("structural.deck_beam_span",),
                       ("IRC R507.5", "supplier's published deck beam span table",
                        "AWC NDS 2018 Ch. 3 and 5 (wet service)")),
        # ** WALL BRACING IS A PERMIT LINE, AND IT IS ENGINEERED WHERE THE HOUSE SAYS SO. **
        # R602.10 is prescriptive and Minnesota adopts it unamended (decision #79), so the
        # three checks below are ordinary table reads — except on a line whose walls carry a
        # `ShearPanelSpec`, where the verdict is N/A with `Authority.ENGINEERED` and the item
        # is the lateral system's. A reviewer has to be able to see that hand-off on the
        # checklist, which is what puts this line here rather than only on the braced-wall
        # inspection.
        PermitItemSpec("Wall bracing — braced wall lines, panels and end conditions",
                       ("structural.braced_wall_line_spacing",
                        "structural.braced_wall_panels",
                        "structural.braced_wall_panel_rules"),
                       ("IRC R602.10", "IRC Table R602.10.3(1)", "IRC Table R602.10.5")),
        # NON-BLOCKING until the house triages its UNKNOWNs (decision #146): every vertical
        # sheathing joint read off the sheet layout. Two floor bands with no rim modelled
        # behind the joint and the walls that state no `sheet_length` stay UNKNOWN.
        PermitItemSpec("Wall sheathing joints on framing",
                       ("structural.sheathing_edge_support",),
                       ("IRC R602.10.4.4", "IRC R602.3"), blocking=False),
        # Every cast-in STHD against the ESR-2920 Table 1 row it is installed at: stem,
        # embedment, end distance, clear span, the No. 4 bar, spacing (added 2026-11-20).
        PermitItemSpec("Cast-in strap hold-downs (ESR-2920)",
                       ("structural.strap_hold_down_embedment",),
                       ("IRC R104.11", "ICC-ES ESR-2920 Table 1")),
        # A scheduled connector's nails and screws against the substrate its solid lands in
        # (wood fasteners never into concrete or masonry; added 2026-11-28).
        PermitItemSpec("Connector fasteners land in a rated substrate (Simpson C-C-2026)",
                       ("structural.connector_substrate",),
                       ("IRC R104.11", "Simpson Strong-Tie C-C-2026")),
        # A bolted hold-down (HTT) on its cast-in SSTB: the tie's row and the anchor's
        # stem-wall row, the lesser governing (added 2026-11-20).
        PermitItemSpec("Bolted hold-downs on cast-in anchors (Simpson C-C-2026)",
                       ("structural.anchor_rod_hold_down",),
                       ("IRC R104.11", "Simpson C-C-2026 pp. 43, 63")),
        # `structural.lateral_racking` reaches it when a freestanding deck's lateral system
        # is a cast column FIXED at its base rather than knee braces — R507 grades neither,
        # and a braceless deck at storey height is exactly the thing a reviewer should be
        # told is an engineer's.
        PermitItemSpec("Freestanding deck lateral resistance",
                       ("structural.lateral_racking",),
                       ("IRC R301.1.3", "IRC R507.9"), blocking=False),
        # ** AND WHAT MAKES A FIXED BASE FIXED IS THE GROUND, WHICH IS A SECOND QUESTION AND
        # A BLOCKING ONE. ** The line above is about the column's SECTION carrying the base
        # moment — `deck_post`'s arithmetic, advisory because a leaning column in a braced
        # structure is an ordinary thing a reviewer can wave through. This one is about the
        # EMBEDMENT that lets the base deliver a moment at all (IBC 1807.3.2.1,
        # `engineering/column_base.py`, added 2026-09-18). It blocks because a column whose
        # base cannot turn its own shear around is not a detailing question: the frame has
        # no lateral system, and the drawing says it does.
        #
        # ** IT TOOK ITS OWN CHECK ID ON 2026-09-20, AND THAT IS WHAT MADE THE ADVISORY
        # LINE ABOVE TRUE. ** `_item_from_findings` matches by `check_id` alone, so while
        # both lines declared `structural.lateral_racking` every UNKNOWN on the advisory
        # question — `deck_post`'s axial arithmetic — went red on the BLOCKING line here
        # too, and `blocking=False` above bought nothing. `structural.column_base` now
        # carries only the embedment findings (`lateral_racking.column_base_fixity`,
        # walking the same `_moment_column_carriers` so the two cannot name different
        # members). The diaphragm question hit this first and solved it the same way.
        PermitItemSpec("Fixed column base embedment",
                       ("structural.column_base",),
                       ("IBC 2018 §1807.3.2.1", "IBC 2018 §1806.2")),
        # ** AND THE HORIZONTAL HALF OF THE SAME SYSTEM, ADDED 2026-09-19. ** The two lines
        # above are both about a COLUMN. This one is about the member that decides how much
        # of the frame's shear reaches it: a deck declared as a diaphragm (`Roof.diaphragm`)
        # sharing the load out to the lines that resist it, per IBC 2018 §1604.4. Declaring
        # one halves a cast column's base moment, so it has to be graded or the reduction is
        # a claim — aspect ratio against SDPWS Table 4.2.4, unit shear against the row it was
        # read at, and each panel's own shear, aspect ratio and hold-down. Blocking, because
        # a deck that cannot carry the shear it was credited with leaves the frame with no
        # lateral system at all while every drawing says it has one.
        PermitItemSpec("Roof diaphragm and shear panel load path",
                       ("structural.roof_diaphragm",),
                       ("IBC 2018 §1604.4", "AWC SDPWS-2015 §4.2", "AWC SDPWS-2015 §4.3")),
        # Added 2026-09-11 with the column reactions. A cast column fixed at its base
        # delivers an axial load AND a base moment into whatever it stands on, and where
        # that is a foundation WALL TOP the receiving concrete is graded by nobody here:
        # Table R404.1.2(8) publishes no surcharge column and `spread_footing` scopes off
        # a shared wall footing. Blocking since 2026-09-20, when `column_support` became a
        # computed kind (engineering/column_support.py), as this comment always promised.
        PermitItemSpec("Column reactions on a foundation wall top",
                       ("structural.column_on_wall_support",),
                       ("IRC R404.1.2", "ACI 318-19 §22.8.3", "ACI 318-19 §22.9",
                        "ACI 318-19 §25.4.2")),
        # One line per `checks/engineered_rows.ROWS` entry: blocking iff the kind has a
        # registered, non-deferred calculation, so no edit here when one lands.
        *engineered_permit_items(),
        # Added 2026-09-22, when `wall_panel` left the register as a manufacturer read:
        # without a line the question would vanish from every register.
        PermitItemSpec("Exterior wall covering — wind pressure",
                       ("structural.cladding_wind", "structural.cladding_fastener",
                        "structural.girt_fastening"),
                       ("IRC R703.1.2", "ASCE 7-16 §30.3", "ICC-ES ESR-1078")),
        # Added 2026-11-22, when the `tiered_retaining` walls Table 1.3 describes left the
        # register as a manufacturer read (the same shape as the cladding line above).
        PermitItemSpec("Segmental gravity retaining walls — published chart row",
                       ("structural.srw_gravity_chart",),
                       ("IRC R404.4", "Allan Block Commercial Installation Manual Table 1.3")),
        PermitItemSpec("Roof framing outside the rafter span table",
                       ("structural.rafter_span",),
                       ("IRC R802.4",), blocking=False),
        # The uplift and anchorage CAPACITY questions, hoisted out of coverage-only UNKNOWNs
        # (decision #64's refinement). The coverage rules — `structural.uplift_path_coverage`,
        # `mep.deck_equipment_support_coverage` — now PASS honestly under names that say what
        # they grade, and what an engineer still owes is these two lines instead of a
        # disclaimer at the end of every passing row.
        # `truss_reactions` rides this line under its own id: the chain below a trussed
        # roof's heel, graded against the fabricator's published reactions.
        PermitItemSpec("Uplift connection capacity",
                       ("structural.uplift_capacity", "structural.truss_reactions"),
                       ("IRC R802.11", "ASCE 7-16 §26-30"), blocking=False),
        PermitItemSpec("Deck equipment anchorage capacity",
                       ("mep.deck_equipment_anchorage_capacity",),
                       ("IMC 301.15", "IMC 304.1", "ASCE 7-16 §29"), blocking=False),
    ),
    permit_exclusions=(
        # ** AHEAD OF THIS PROFILE'S OWN EDITION, AND THAT IS THE WHOLE REASON. ** R403.5 —
        # crushed stone footings under a nonretaining cast-in-place foundation — is a 2024
        # IRC section. This profile's `irc_base` is "2018 IRC + MN amendments", which does
        # not contain it, so it cannot be a line on THIS checklist without claiming the
        # reviewer will look it up in a book that does not have it.
        #
        # It still runs, and it must. catlin's nine garage footings are authored as crushed
        # stone against the edition Minnesota adopts in 2027, which is before this house is
        # built; a retype that no rule anywhere can see is precisely the silent-at-0-FAIL
        # failure this repo exists to catch. When the 2024 profile is written for real —
        # `PROFILES["mn-2024"]` is still an alias to MN_2020 — this moves out of here and
        # onto a PermitItemSpec under the foundation item.
        ("code.R403_5_crushed_stone_footings",
         "2024 IRC R403.5, a section this profile's 2018 IRC base does not contain; it runs "
         "because the footings are authored against the edition MN adopts in 2027 and the "
         "build starts after it, but it is not a 2020-cycle permit line"),
        ("mep.hydrant_freeze_depth",
         "a fixture-durability rule (a yard hydrant's own freeze protection), not a "
         "permit-plan review item; it stays in the full check report"),
        # Not a CODE-tier check, and listed here for exactly that reason: it is registered,
        # it runs, and it is deliberately not a permit line. No IRC article states how far a
        # threshold must stand ABOVE a surface that holds water — R311.3.1 bounds the same
        # subtraction only from above — so the premise is authored on the wall
        # (``Wall.min_threshold_step``) and the finding is the builder's, not the reviewer's.
        ("building_science.flood_step_threshold",
         "a durability rule on an authored premise (this court ponds), not a code article: "
         "no IRC section sets a minimum threshold height over standing water, so it stays "
         "in the full check report rather than on the permit checklist"),
        ("mep.pocket_occupancy",
         "a coordination rule between trades, not a code article: a pocket-door cavity has "
         "no stud to fasten to and no depth to recess into, so nothing may be hosted in it. "
         "No IRC section states that and no plan reviewer checks it; it stays in the full "
         "check report, where the framer and the electrician both read it"),
        ("electrical.panel_sccr",
         "staged: 408.6 needs the utility's available fault current, and the backup panel "
         "and enclosure have no published SCCR yet; joins the panelboard item when they do"),
        ("electrical.spd_nominal_discharge",
         "staged: ED-M-SPD's In is not published and CKT-SPD-BACKUP names no product; joins "
         "the surge item when both are read off a label"),
        ("code.NEC_680_spa",
         "staged: 680.13/.22/.26 need the tub modelled; joins a permit item when it is"),
    ),
)

PROFILES: dict[str, JurisdictionProfile] = {
    "mn-2020": MN_2020,
    # DEPRECATED ALIAS. This profile was called "mn-2024" until 2026-09-10, which named a
    # code edition that does not exist: there is no 2024 Minnesota residential code, the
    # edition in force is the 2020 one this profile's own ``edition`` field always stated,
    # and the name was printed on the cover sheet and S-100 beside that contradiction. The
    # alias keeps a house whose preferences.toml still says "mn-2024" loading rather than
    # raising UnknownProfile; it resolves to the same object, so what prints is "mn-2020".
    "mn-2024": MN_2020,
}

# The jurisdiction used when neither a flag nor preferences.toml names one.
DEFAULT_PROFILE_NAME = "mn-2020"


class UnknownProfile(HouseInputError):
    """A profile name no jurisdiction in this build defines."""


def get_profile(name: str) -> JurisdictionProfile:
    """Look up a profile by name, refusing names this build does not define.

    A silent fallback would let ``--profile wi-2024`` evaluate a Wisconsin house against
    Minnesota's code with nothing in the output saying so.
    """
    try:
        return PROFILES[name].refuse_other_editions()
    except KeyError:
        known = ", ".join(sorted(PROFILES))
        raise UnknownProfile(
            f"unknown jurisdiction profile {name!r}; this build defines: {known}"
        ) from None
