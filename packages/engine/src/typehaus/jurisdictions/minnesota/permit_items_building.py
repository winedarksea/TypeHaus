"""Minnesota's permit checklist, first half: the building, its electrical work and its site.

A line's order here is its order on the checklist.
"""

from __future__ import annotations

from typehaus.jurisdictions.plain_words import SURVEY
from typehaus.jurisdictions.profile import PermitItemSpec
from typehaus.model.nec import NEC, cite

BUILDING_ITEMS: tuple[PermitItemSpec, ...] = (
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
                    "code.R310_2_3_2_well_drainage", "code.R310_4_well_cover",
                    # the well's own cast walls: one outside its table stays open here
                    "structural.cast_well_wall"),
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
                   blocking=False,
                   plain="Handrail: bracket spacing from the maker",
                   closed_by="Rail supplier, before ordering"),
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
                   ("IRC R506.2.1",), blocking=False,
                   plain="Slab fill deeper than 24 in: building official's approval",
                   closed_by="Building official, before the pour"),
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
    PermitItemSpec("Panel short-circuit current rating", ("electrical.panel_sccr",),
                   (cite(NEC.SWITCHBOARD_SCCR),)),
    PermitItemSpec("Spa or hot tub", ("code.NEC_680_spa",), (cite(NEC.SPA_GFCI),),
                   when_found=True),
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
                   blocking=False,
                   plain="Grounding electrode: inspector to accept its contact with earth",
                   closed_by="Electrician and inspector, before the pour"),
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
    PermitItemSpec("Service surge protection",
                   ("code.NEC_230_67_service_spd", "electrical.spd_nominal_discharge"),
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
                   blocking=False,
                   plain="Heat pump lines: confirm lengths and ports on the units delivered",
                   closed_by="Mechanical contractor, before rough-in"),
    # ** THE CITATION WAS IRC P2801.6 / P2804.6.1 AND MINNESOTA DELETED BOTH. ** Same
    # reason as the two below: 1309.0010 subp. 3.D strikes IRC ch. 25-33. UPC 608.5 is
    # the relief discharge and 507.5 the pan (Minn. R. 4714.0507 deletes 507.6-507.11
    # and 507.14-507.23, leaving 507.5 standing). The id spells Minn. R. 4714.0608,
    # which rewrites 608.5 (renamed from `code.P2804_...` 2026-09-23).
    PermitItemSpec("Water-heater relief and pan", ("code.MN_4714_0608_water_heater_relief",
                                                   "code.UPC_507_5_water_heater_pan",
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
                   ("local zoning",), blocking=False,
                   plain=SURVEY,
                   closed_by="Land surveyor"),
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
                   ("IRC R403.1.1", "IRC Table R403.1(1)"),
                   plain="Footings under point loads"),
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
                   blocking=False,
                   plain="Concrete mix: supplier's aggregate and chloride records",
                   closed_by="Ready-mix supplier, before the pour"),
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
)
