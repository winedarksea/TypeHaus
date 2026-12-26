"""Catlin equipment catalog — the named HVAC/appliance products the owner has chosen.

NOT ``# haus: editable``, in the ``plan/fixture_types.py`` idiom: these are catalog type
definitions, not placed instances, so no UI drag ever writes back here. Splitting them out
of ``plan/electrical.py`` (2,412 lines, and editable) buys two things the heat-pump ratings
tables need and the editable dialect forbids: nesting beyond one level, and a ``source=``
string that may wrap across physical lines. The placed ``Equipment`` instances that
reference these tags stay in ``plan/electrical.py``, which is editable.
"""

from __future__ import annotations

from library.hvac_equipment import (
    GREE_FLEXX_ULTRA_24_AH,
    GREE_FLEXX_ULTRA_24_OD,
    GREE_HEAD_12,
    GREE_HEAD_9,
    GREE_MULTI_U30,
    GREE_SAPPHIRE_9,
    GREE_SAPPHIRE_9_OD,
)
from typehaus import (
    EquipmentType,
    HeatPumpRating,
    ModelRepresentation,
    RegisterType,
    RatingBasis,
    Service,
    ServicePort,
    ft,
    inch,
)

EQUIPMENT_TYPES = (
    # ** 347 cf SINCE THE 2026-11-25 REPLAN ** (87 1/2" x 81 1/2" x 84 1/16" between liner
    # faces), inside both this heater's 141-636 cf and a 9 kW's 283-494 cf. Keeping 10.5 kW
    # and the 60 A circuit is open with the owner. The history below is the 555 cf room.
    #
    # ** THE 9 kW WAS UNDERSIZED, AND IT WAS THE "600 cf" CLAIM THAT WAS WRONG (2026-09-06).
    # ** The comment this replaces held 9 kW on the argument that the trade rule
    # (~1 kW / 45-50 cf, wanting 11.1-12.3 kW here) could be taken at its low end because the
    # room is basswood over foil-polyiso on all six surfaces, and that "the notes' heater is
    # rated 9 kW to 600 cf". No manufacturer researched publishes a 9 kW to 600 cf: every
    # one of their own tables puts 9 kW at 283-494 cf, and HUUM voids its warranty outright
    # if the room is dimensioned wrong. The glass partition in
    # notes/sauna_shower_basement_detail.md adds notional volume on top of the 555. The
    # comment even names the wall it is standing on — "600 cf is the wall this room is now
    # 45 cf from" — and the wall was in the wrong place.
    #
    # 10.5 kW, and it is a cascade rather than a swap. CKT-SAUNA moves 50 A -> 60 A and
    # 9000 -> 10500 VA (circuits.py), and the two sauna detail notes' sheet lines move with
    # it, because "240 V, 50 A, 10.5 kW max" was never arithmetic that closed: NEC 424.3(B)
    # makes this a continuous load at 125%, so 10500/240 = 43.75 A x 1.25 = 54.7 A and 50 A
    # will not carry it. (The 50 A WAS right for 9 kW — 37.5 x 1.25 = 46.9 A. It is the kW
    # that was wrong, not the sizing.)
    #
    # ** THE BODY IS 45" TALL AND FLOOR-STANDING, WHICH IS THE OTHER HALF OF THE CORRECTION.
    # ** The authored 18" x 16" x 30" was a placeholder box, and 30" is a height no heater in
    # this class has: they want 22-28" of width including listed clearance to combustibles
    # and 35-47" of CLEAR SPACE ABOVE. There is no heater niche in this model and none is
    # wanted — the placeholder was the heater itself — so this is a straight body-size
    # correction. The US HPCS11U1H manual requires 1.2" side/back, 4" front, 32.5" above,
    # and 78" minimum room height. Finished sauna ceiling is 84 1/16" AFF, leaving
    # 39 1/16" above the body. Fence and installation checks: notes/sauna_seating.md.
    EquipmentType(tag="EQ-T-SAUNA-HEATER", name="Electric sauna heater, 10.5 kW",
                  footprint=(inch(16), inch(15)), height=inch(45),
                  plan_symbol="sauna-heater",
                  model_representation=ModelRepresentation(symbol="harvia-cilindro-pc110e"),
                  product_ref="PROD-HARVIA-PC110E",
                  source="Harvia Cilindro PC110E, 10.5 kW at 240 V 1-phase, 43.75 A nominal, rated 141-636 cf, ETL listed, 16 x 15 x 45 in., 264 lb of stone. The Xenio CX170-U1-15 control (PROD-HARVIA-CX170) is MANDATORY; ED-B-SAUNA-CONTROL and ED-B-SAUNA-POWER mount on W-B-CS's dry gym face outside the hot room. There is no built-in-control variant of this heater.",
                  ports=(ServicePort(tag="power", service=Service.POWER_240,
                                     position=(ft(0), ft(0), ft(0))),)),
    # The ERV is EQ-T-BROAN-B210E75RT in plan/mep_erv_types.py — an ERV with a modeled intake and
    # discharge, on `Service.OUTDOOR_AIR`/`EXHAUST_AIR`.
    # --- The three Gree heat-pump systems (plans/TODO.md §HVAC) ----------------------
    # Every unit below carries a real Gree model number and real submittal geometry; no
    # `TODO verify datasheet` remains in this file.
    #
    # ** THE SENTENCE THIS PARAGRAPH USED TO MAKE HAS BEEN OVERTURNED, AND IT IS KEPT HERE
    # ** BECAUSE IT WAS THE LOAD-BEARING CLAIM (CORRECTED 2026-09-18).
    #
    # It read: "`heating_capacity_at_design_btuh` is the number `mep.heating_capacity` sizes
    # each zone against, and it is a READ VALUE on all three systems, not an interpolation —
    # **the engine does no curve interpolation itself, so whatever is authored here IS the
    # machine as far as every check is concerned.**"
    #
    # That was an accurate description of the engine and a bad property for a model to have,
    # and it hid two defects that no amount of care in this file could have caught:
    #
    #  * A SCALAR CANNOT EXPRESS TURN-DOWN. An inverter's MINIMUM output RISES as it gets
    #    colder while the zone load falls, and where those cross is where the machine stops
    #    modulating and starts short-cycling. System 1's minimum is 10,800 Btu/h at 47 F
    #    against a 4,170 Btu/h zone load there: it cycles through most of the season, and
    #    `mep.heating_capacity` PASSED it with a +6,743 Btu/h margin because a single
    #    at-design number has nothing to say about a floor. `mep.heat_pump_turndown` is the
    #    check that can see it, and the ratings table is what it reads.
    #  * "AT DESIGN" IS A FACT ABOUT THE SITE, NOT THE TYPE. It depends on
    #    `Site.design_temp_heating`, which an `EquipmentType` has never known — so the
    #    authored number was right only for as long as nobody moved the house, and would
    #    have gone stale in silence. `takeoff/hvac.capacity_at` now reads the table at the
    #    site's own design temperature and REFUSES TO EXTRAPOLATE past either end of it
    #    (decision #76).
    #
    # So each type now carries `heating_ratings`, the published table, one row per outdoor
    # temperature with a `basis` and a REQUIRED `citation`. Every row is NEEP's ccASHP
    # listing except the two at -15 F: NEEP publishes -22, 5, 17 and 47 and nothing between,
    # and this site designs at -15, so Systems 1 and 2 carry a manufacturer row there rather
    # than an interpolation of two NEEP rows. **NEEP is the only public source that
    # publishes a MINIMUM column**, which is why it is the primary basis here even though
    # its maxima sometimes disagree with Gree's own: where they do, each row's citation
    # records the other figure in prose. THE RULE IS ONE ROW, ONE BASIS — never a blend, and
    # the validator refuses a repeated temperature so there is nowhere to hide one.
    #
    # Indoor heads still carry NO heating rating, by design: a multi's heads share one
    # compressor, and three head ratings summed would size a zone against capacity that
    # compressor cannot deliver simultaneously.
    #
    # System 1 — the ducted air handler on RM-A-EAST-UNFIN's attic deck (since 2026-11-11;
    # SF-S-HP1 before) feeding the hallway trunk to the bedrooms plus the south branch and
    # two attic boots; FLEXX Ultra R32 outdoor unit. One 24k system covers the whole upstairs.
    #
    # ** IT REPLACED EQ-T-GREE-DUC24 / EQ-T-GREE-VIREO-GEN3, AND THAT PAIRING WAS SHORT. **
    # The DUC24/VIR24 record was wrong in three ways at once, all of them found by checking
    # it back against Gree's own submittals and Extended Ratings rather than against itself:
    #
    #  * AIRFLOW. `source=` claimed 577-1030 cfm. The real ceiling for the DUC24/VIR24 pair
    #    is 736 cfm at 0.8 in. w.c. — under the 750 cfm this duct system is sized to.
    #  * CAPACITY AT DESIGN. 13,500 Btu/h was a linear interpolation between two chart
    #    points; the read value at -15 F is 14,606. Either way the zone's 15,164 Btu/h block
    #    load was ABOVE it: 89% of load, and `mep.heating_capacity` only passed because
    #    EQ-S-HP1-STRIP's 6,800 Btu/h was being credited to the zone.
    #  * AUX HEAT. The DUC24 HAS NO AUX-HEAT TERMINAL. The strip heater the shortfall was
    #    covered with could not be interlocked with the heat pump at all, so the credit the
    #    check was granting described a machine that cannot be built.
    #
    # The FLEXX Ultra answers all three — 760 cfm, 21,000 Btu/h read at -15 F (138% of the
    # load, unaided), 24 VAC control with an aux-heat terminal — and is ENERGY STAR Cold
    # Climate certified where the Vireo is not. HSPF2 goes 9.0 -> 10.0.
    #
    # ** TWO MISREADS IN THAT SENTENCE, BOTH CORRECTED 2026-09-12 (BLD-08). ** Neither
    # changes the decision; both were the same kind of error as the DUC24 record above, which
    # is why they are written down rather than quietly fixed.
    #
    #  * "760 cfm AT 1.0 in. w.c." WAS THE WRONG COLUMN. The fan table gives 760 cfm at
    #    **speed 3, 0.5 in. ESP**. At 1.0 in. the only speed that reaches the duct system at
    #    all is speed 5, at 850 cfm. The 750 cfm this duct system is sized to is comfortably
    #    inside either reading, so the machine is still right; what was wrong was the claim
    #    about WHERE on the curve it sits, and a static budget built on 1.0 in. would have
    #    been built on nothing.
    #  * "A FACTORY HEAT KIT" IS A FIELD ACCESSORY. The cabinet ACCEPTS an electric heat kit
    #    (5 / 6 / 10 kW) and it is ordered and installed separately, not fitted at the works.
    #    ** The interlock argument is untouched by this ** and it is the argument that
    #    mattered: the cabinet has the aux-heat terminal the DUC24 lacked, so a strip heater
    #    here CAN be interlocked with the compressor, which is the whole reason the pairing
    #    changed. A field kit on a listed terminal interlocks exactly as a factory one would.
    #
    # WHY THIS UNIT AND NOT A SHALLOWER ONE. Connection geometry decides where a machine can
    # live: every concealed slim duct — Gree, LG, Samsung — puts supply on one long face and
    # return on the opposite long face, so air crosses the short depth and the long dimension
    # sits ACROSS the duct axis. The FLEXX Ultra keeps that geometry; what it costs is depth,
    # 18 1/8 in against the DUC24's 11 13/16, which is what drives SF-S-HP1 from a 17 in drop
    # to 23 in (storeys/second.py — 21 in until the drain pan below was priced into the
    # cavity, and 18 1/8 of cabinet never fitted a 21 in drop with a pan under it). It buys
    # back nearly an inch of the box's GRADED axis in
    # exchange — 43 1/2 in wide against 44 1/2 — because `soffit_clear_section` measures every
    # occupant across the box's shorter plan dimension, and depth is not that dimension.
    #
    # A 36k FLEXX Ultra was REJECTED: its cabinet's smallest dimension is 21 1/4 in, which
    # with the pan and the box's own 2 3/4 in of lining and rung wants a 26 in drop — and
    # even the 24 in read of it, made before the pan was counted, already landed the
    # soffit's underside on IRC R305.1's 7'-0" floor. It also carries 3.5x cooling
    # oversizing against a 10,145 Btu/h load and 1,000 cfm into 750-cfm ducts. There is no
    # 30k in the line (24 / 36 / 48 / 60 only).
    #
    # LG's KNUJB241A/LHN248HV1 remains the one real loss on FIT — 9 21/32 in tall would have
    # sat in the original 14 in drop — but its published heating range FLOOR is -13 F, two
    # degrees short of this site's design temperature. Worth revisiting only if LG publishes
    # a lower floor.
    # ** IS THIS CABINET EVEN A CEILING UNIT? CHECKED 2026-09-18, AND YES — BUT IT IS A
    # ** MULTI-POSITION AIR HANDLER, NOT A SLIM DUCTED CASSETTE, AND TWO THINGS FOLLOW.
    #
    # The question was raised because Gree's marketing shows the FLEXX Ultra paired with a
    # floor-standing upflow air handler, and 18 1/8 x 43 1/2 x 21 1/4 in IS an upflow
    # cabinet's shape. It is not a Mitsubishi-style 8-inch-tall concealed duct unit and
    # nothing here should imply it is. The submittal GREE_FXU24_230V_R32_SUB_01272026
    # settles it on its own CLEARANCES page:
    #
    #   "Horizontal Left Configuration - No Modification Needed"
    #   "Horizontal Right Configuration - Must Relocate Drain Pan"
    #   "When installing in an area directly over a finished ceiling (such as an attic),
    #    an emergency drain pan is required directly under the unit."
    #
    # So horizontal ceiling mounting is a factory configuration and the geometry authored
    # below is the horizontal one (the cabinet rests on a 43 1/2 x 21 1/4 side, so 18 1/8 in
    # is its height). What was NOT right was the soffit it first lived in (SF-S-HP1).
    #
    #  1. ** A SECONDARY DRAIN PAN IS REQUIRED. ** The unit sits over finished ceilings, so
    #     the manufacturer and the code (IRC M1411.3 / IMC 307.2.3) both require one; IRC
    #     M1411.3.1 sizes it at 1 1/2 in deep minimum, 3 in larger than the unit each way,
    #     on its own drain. In SF-S-HP1 it forced the drop from 21 to 23 in. On the attic
    #     deck it costs only height. It is still unmodelled and reaches the installer
    #     through `tasks.toml`.
    #  2. ** WHICH HAND. ** `EQ-S-HP1-AH` is authored at rotation 0 (discharge west). Horizontal LEFT
    #     needs no modification and horizontal RIGHT needs the factory drain pan relocated
    #     in the field. Which hand that rotation lands on is a fabrication question this
    #     model does not answer; it is on the purchase order (`tasks.toml`,
    #     `site/long-lead-orders`), because it is settled by what is ordered, not on site.
    GREE_FLEXX_ULTRA_24_AH,
    GREE_FLEXX_ULTRA_24_OD,
    # System 2 — Gree Multi Ultra, one 4-port outdoor unit driving three wall-mount heads
    # (basement gym, main-floor suite bedroom, living room). Rated to -22 F, which is what
    # makes it the unit carrying the three coldest-exposure rooms.
    GREE_MULTI_U30,
    # No heating rating by design: three head ratings summed would size a zone against
    # capacity the shared compressor can't deliver simultaneously. Cooling capacity is kept
    # since it's what distinguishes the 9k from the 12k on a schedule.
    GREE_HEAD_9,
    GREE_HEAD_12,
    # System 3 — Gree Sapphire R32, the high-efficiency unit over the stairs. True VFD
    # inverter: the soft start is why this is the one system on the backup battery circuit
    # (a hard-starting compressor is what a battery inverter cannot carry).
    GREE_SAPPHIRE_9,
    GREE_SAPPHIRE_9_OD,
    # 1,500W/120V = 12.5A; x1.25 continuous = 15.6A needs a 20A breaker (not 15A). Hard-wired
    # Equipment, not a receptacle. Rated 5,118 Btu/h (1,500W x 3.412, no cold-weather derate).
    # `supplemental_heat` so it never opens its own HVAC zone — counts toward RM-M-LIVING's
    # zone (takeoff/hvac.py supplemental_heat_by_room).
    #
    # ** THE FIELD IS INFRARED ONLY, AND THE POCKET IS 9 5/8" (2026-11-05). ** Owner: the insert
    # MUST heat by infrared, which drops every fan-forced resistance unit the 2026-09-20 sweep
    # counted (Napoleon NEFB, Modern Flames Redstone, Dimplex DFI, Real Flame 4199, SimpliFire,
    # Amantii, R.W. Flame). The east pour went 12" -> 10" the same day and the wythe moved onto
    # the gwb, so the pocket is brick face to sheathing = 9 5/8" (was 11 1/2"). Depth cost no
    # infrared unit found: every one deeper than 9 5/8" (ClassicFlame 33II, 26II310 at ~9.9") is
    # also over the 29 1/2" x 24" aperture or unconfirmed. What fits the 29 1/2" x 24" x 9 5/8"
    # opening, which admits the most:
    #   ClassicFlame 28II042FGL  29.1 x 23.1 x 9.5   (basis; 1/8" behind, 0.4" a side)
    #   ClassicFlame 26II042FGL  ~27 x 17.7 x 8.9    (named alternate, same family/listing)
    #   ClassicFlame 23II042FGL / ChimneyFree Aviston 23  23.6 x 20 x 8.5-8.7
    #   ClassicFlame 18II332FGL  ~18.8 x 16.4 x 7.5  (unverified)
    #   TURBRO In Flames INF23/INF26  INF26 ~26 x 8.7; manual asks 9.25" min, 9.65" suggested;
    #     no UL/CSA file found in the manual
    # A 27 1/2" x 20 1/4" opening admits all but the 28"; the 28" is what holds it at 24".
    # ** NONE IS FANLESS. ** Twin-Star's spec sheet calls the 26" "fan-forced" over the IR
    # element, and its siblings' manuals run the blower on after shutoff; no radiant-only insert
    # turned up at this size. ClassicFlame's 042 framing table is in its manual and was not
    # read: confirm it (Twin-Star 866-661-1218) before the mason lays the jamb piers.
    #
    # ** WHY THE ClassicFlame AND NOT THE CHEAP OEM ONE (owner, 2026-09-20). ** The first
    # pass through this field landed on an Innoflame 28" on one argument — it is the only unit
    # in the class with a manual-grade hardwire procedure. The owner looked at it and it is an
    # ugly appliance: a bare log tray behind flat glass, which is what ~$286 buys from a
    # contract factory. ** THE HARDWIRE ARGUMENT DIED THE MOMENT THE CAVITY GAINED A
    # RECEPTACLE, ** which is the whole reason ED-M-FIRE-RC is in there: with both connections
    # present, "can it be hardwired" stops being a selection criterion and looks become one.
    #
    # The ClassicFlame 28II042FGL is the better-made unit in this field and it is the one with
    # a GENUINE CSA CERTIFICATION rather than the word "CSA" in a listing — which also closes
    # the single biggest plan-review risk in the whole change. It is infrared quartz, its
    # flame effect and ember bed are Twin-Star's own rather than a generic OEM tray, and it is
    # ~$390 against ~$286. ** IT IS CORD-ONLY AND MUST STAY CORD-ONLY: ** its safety story IS
    # the Safer Plug thermal-sensing plug, so converting it to a hardwire connection removes
    # the listed device that makes it safe. It plugs into ED-M-FIRE-RC and is never touched.
    # The Innoflame is kept here as the named alternate — it is the route back if a hardwire
    # connection is ever required — on the same convention as every other retained revert in
    # this house.
    #
    # ** WHY INFRARED, AND WHAT IT IS AND IS NOT WORTH. ** The owner wants radiant warmth; the
    # Amantii is fan-forced (its manual names a "MOTOR HEATER 19W" and warns against covering
    # the FAN OUTLET, and the words "infrared" and "quartz" appear nowhere in it). A quartz
    # tube is 60-75% radiant against 40-60% for a sheathed element, so the difference is real —
    # but it is smaller than the marketing, and the premise is stated once here and then
    # dropped: BOTH kinds are capped at 1,500 W / ~5,118 Btu/h, every "infrared" unit in this
    # class still has a blower, and ordinary glass is opaque above ~3 um so the radiant
    # fraction leaves through a louver BELOW the glass at shin height. ** The deeper pocket is
    # worth building on supplier redundancy alone; infrared is a bonus it happens to unlock. **
    #
    # ** BOTH A RECEPTACLE AND A J-BOX ARE IN THE CAVITY (owner's call), ** on the one
    # dedicated 20 A circuit — ED-M-FIRE-RC beside the hardwire box, so hardwire and
    # cord-and-plug units are both live options for the life of the house and the
    # hardwire-versus-infrared tension goes away entirely. ** FIELD-CONVERTING A CORD-CONNECTED
    # APPLIANCE STILL VOIDS ITS LISTING ** — that rule has not changed, the house just stopped
    # depending on it. The unit chosen IS the worked case: the ClassicFlame's safety story is
    # its Safer Plug thermal-sensing plug, so it uses the receptacle and is never converted.
    #
    # ** TWO NAMED CANDIDATES DID NOT SURVIVE THE READ. ** MagikFlame HoloFlame 28" is
    # fan-forced by its own spec table, 12" deep and $3,995, and its install guide transposes
    # width and height against its own body dimensions. "Dimakai" has no 30" in-wall unit at
    # all — it is one of ~14 rebadges (Latitude Run, Wade Logan, LUXEYARD, Boyel Living,
    # EdenDirect, Flynama, Mondawe, ToolCat, Tatayosi, LOVMOR...) of ONE Clihome-OEM firebox,
    # so that tier is one supplier wearing many names, not a second source.
    #
    # ** THREE NUMBERS TO GET IN WRITING BEFORE ORDERING, AND THE FIRST IS THE ONE THAT COULD
    # FAIL AT PLAN REVIEW: ** (1) the listing standard AND ITS FILE NUMBER — UL 2021 "fixed and
    # location-dedicated" versus UL 1278 "movable" materially changes what an inspector will
    # accept, and Innoflame and the Clihome OEM both say "CSA"/"CSA-UL certified" with no file
    # number, which is copy rather than a listing until someone produces the number. (2)
    # Clearance to combustibles on all six faces. (3) The cutout-versus-body asymmetry:
    # Innoflame publishes a 27 1/2" cutout that is 2" NARROWER than its own 29 1/2" body, which
    # cannot both be true of one installation and decides whether the pocket frames to 27 1/2"
    # or to 30".
    #
    # ** THE MASONRY APERTURE NO LONGER HAS TO MATCH THE APPLIANCE FACE, AND THAT IS WHAT THE
    # CUT COURSE BOUGHT. ** The old head at 44 5/8" AFF was a deliberate cut course sized to a
    # TRIMLESS unit set FLUSH in a 4 1/2" recess: at that depth the brick opening WAS the
    # appliance's frame, so ~1" of daylight over it had nothing to hide behind. In an 11 1/2"
    # pocket the unit is set BACK behind the aperture, and every candidate here is ~23 1/8"-
    # 23 3/8" tall against the 24" opening, so the difference reads as a shadow inside a
    # four-sided brick reveal rather than as a gap over a flange. That is the trade the
    # coursing was bought with, and it is a real one: an aperture that reveals is more
    # forgiving than an aperture that frames.
    #
    # ** 240 V WAS CONSIDERED AND BUYS NOTHING ** (kept from the Amantii read, and it survives
    # the wider field): 240 V is WATTAGE ONLY. Dimplex's XLF50 is the same SKU at 1500 W /
    # 5,118 Btu (120 V) and 2500 W / 8,530 Btu (240 V), SimpliFire ships one firebox with an
    # internal voltage selector, and Modern Flames' USA and 230 V manuals list identical
    # `LED 12V` and `12 VDC stepper motor` rows. The extra ~1,000-1,300 W would be resistance
    # heat at roughly 3x the heat pump's cost per Btu in a room the heat pump already serves.
    # Staying at 120 V leaves the ServicePort POWER_120, CKT-FIREPLACE at poles=1 and
    # plan/circuits.py's whole 1,500 W / 12.5 A / 20 A justification untouched.
    #
    # ** NO ClearanceZone, AND THAT IS STILL EARNED, NOT SKIPPED. ** A ClearanceZone is a PLAN
    # rectangle, and the clearances in this class are VERTICAL. The mantel clearance is held by
    # the elevation instead: SB-M-FIRE-MANTEL's underside at 64" against the opening top at
    # 48" is 16", about 4x the 4" the class publishes. (It was 19 5/8" against a 44 3/8"
    # opening top until the head rose on 2026-09-20; the margin shrank and still clears wide.)
    #
    # ** ON LOOKS, HONESTLY: no reliable evidence distinguishes any of these at 9-10 ft. **
    # Every "most realistic flame" page in this category is a retailer or an affiliate and none
    # addresses viewing distance. What IS verifiable is that neither Amantii publishes
    # anti-glare or low-iron glass — both are plain clear tempered and BOTH WILL MIRROR THE TWO
    # WINDOWS FLANKING THEM. Here glare is solved by the brick reveal and the mantel's shadow,
    # not by model choice. (The one glossy-LCD shallow unit with a verified owner glare
    # complaint, Modern Flames' HelioVision, starts at 52" and never reaches this decision.)
    EquipmentType(tag="EQ-T-FIREPLACE-EL",
                  model_representation=ModelRepresentation(symbol="fireplace-insert"),
                  name="ClassicFlame 28II042FGL infrared electric fireplace, 1.5 kW built-in",
                  footprint=(inch(29.25), inch(9.5)), height=inch(23.25),
                  # Resistance heat, so a SCALAR and not a table: an element's output is
                  # flat with outdoor temperature, and no lockout is wired on this circuit
                  # (it is a fireplace somebody switches on), so its at-design contribution
                  # is its nameplate. 1,500 W x 3.412.
                  resistance_heating_btuh=5118,
                  supplemental_heat=True,
                  utilization_connection="cord_and_plug",  # Safer Plug, never hardwired
                  source="ClassicFlame 28II042FGL 28 in infrared-quartz built-in electric fireplace (Twin-Star International), basis of design 2026-09-20: body 29.1 x 23.1 x 9.5 in (W x H x D), 120 V / 1500 W / 12.5 A, infrared quartz element, ~$390. footprint/height authored here are the ROUGH OPENING (29 1/4 x 23 1/4 x 9 3/4 in) per this file's convention — the hole in the framing is the thing that can interfere with something — struck at the published body plus a nominal tolerance; ** CONFIRM THE PUBLISHED CUTOUT AGAINST THE DELIVERED UNIT BEFORE THE MASON LAYS THE JAMB PIERS. ** Chosen over the Innoflame on LOOKS and on PROVENANCE, in that order: it is the better-made appliance (Twin-Star's own flame effect and ember bed, not a contract-factory log tray) and it carries a GENUINE CSA certification rather than the word CSA in a listing, which is the one thing in this selection that could have failed at plan review. ** CORD-ONLY, AND DELIBERATELY SO: ** its safety story is the Safer Plug thermal-sensing plug, so it plugs into ED-M-FIRE-RC and must NEVER be hardwired — converting it removes the listed device. That is affordable only because the cavity carries both a receptacle and a J-box (owner, 2026-09-20). Named alternate, and the route back if a hardwire connection is ever required: Innoflame 28 in (Dongguan Cambridge Electrical Mfg.), 29 1/2 x 23 3/8 x 8 3/16 in, ~$286, THE ONLY unit in this field with a manual-grade hardwire procedure (an L/N/earth junction block citing ANSI/NFPA 70) — but its listing says \"CSA\" with no file number, and it publishes a cutout 2 in NARROWER than its own body, which cannot both be true. Others that fit the same 29 1/2 x 24 x 11 1/2 in pocket: Napoleon NEFB26H/30H (UL 2021, hardwire kit in the box), Modern Flames RS-2621/3021, Dimplex DFI2310, Real Flame 4199, PuraFlame Western 23/26, SimpliFire SF-INS25 (lost if a 1/2 in back liner is required), and the Amantii BI-30-XTRASLIM it replaced. NOT a second supplier: the Clihome/Latitude Run/Dimakai 28 in tier is ~14 rebadges of one OEM firebox. Replaced the Amantii BI-30-XTRASLIM (fan-forced, sole-source at the old 4 1/2 in recess) on 2026-09-20; replaced a generic 48 x 7 in 1.5 kW big-box insert on 2026-09-06",
                  ports=(ServicePort(tag="power", service=Service.POWER_120,
                                     position=(ft(0), ft(0), ft(0))),)),
    # System 1's electric heat kit (retyped from EQ-T-DUCT-HEATER-2KW, and it is a different
    # part doing a different job). The 2 kW inline element existed because the VIR24 made
    # 13,500 Btu/h at design against a 16,309 Btu/h block load — a shortfall
    # `mep.heating_capacity` was failing on. Two things were wrong with that answer: the
    # DUC24 has no aux-heat terminal, so nothing could stage the element with the compressor;
    # and covering a design-day deficit with resistance heat is a workaround, not a system.
    # The FLEXX Ultra covers its own load, and this kit is the factory part that stages off
    # its 24 VAC board for defrost recovery and for hours below the -22 F lockout.
    EquipmentType(tag="EQ-T-GREE-FLEXX-HEATKIT-46KW",
                  name="Gree FLEXX Ultra electric heat kit, 4.6 kW, 240V",
                  footprint=(inch(16), inch(10)), height=inch(10),
                  # ** AT-DESIGN IS ZERO, AND IT IS NOW DERIVED RATHER THAN ASSERTED. **
                  # 15,695 Btu/h is the nameplate (4.6 kW x 3,412, flat with outdoor
                  # temperature because resistance heat is). At this site's -15 F design
                  # temperature the kit delivers NONE of it: an outdoor thermostat (see
                  # CKT-HP1-AH in plan/circuits.py) enables the elements only below the
                  # compressor's -22 F cut-out, so the elements and the compressor are
                  # non-coincident loads and `mep.heating_capacity` must not credit the kit
                  # against the design-day block load — the margin it reports for System 1
                  # is the machine's own, unaided, which is the whole case for the retype.
                  #
                  # THIS FILE USED TO SAY THAT BY AUTHORING A ZERO, and a zero is a
                  # conclusion, not an input: move the site to a -30 F design temperature
                  # and the kit really would contribute, and the authored zero would have
                  # been silently wrong. `aux_lockout_above_f` states the CONTROL SETTING
                  # and `takeoff/hvac._resistance_at_design` does the comparison against
                  # `Site.design_temp_heating` (decision #76).
                  resistance_heating_btuh=15695,
                  aux_lockout_above_f=-22.0,
                  # The FXU24 + kit row at 230 V (submittal 01272026, Accessory Heater table).
                  min_circuit_ampacity_a=29.9, max_overcurrent_a=35,
                  supplemental_heat=True,
                  source="Gree FLEXA2LHTR05KWD factory electric heat kit for the FLEXX Ultra air handler: 4.6 kW at 240 V (4.6 x 3,412 = 15,695 Btu/h, no cold-weather derate), MCA 29.9 A, maximum overcurrent device 35 A. It mounts INSIDE the EQ-T-GREE-FLEXX-ULTRA-24-AH cabinet on the discharge side of the coil and is staged by the air handler's own 24 VAC control, which is the whole point of the retype: the EQ-T-DUCT-HEATER-2KW it replaces was a generic inline element in the supply plenum, and the DUC24 it was drawn against had no aux-heat terminal to interlock it with. Its job also changed. It is no longer covering a design-temperature shortfall — the outdoor unit makes 21,000 Btu/h at -15 F against a 15,164 Btu/h zone load unaided — but is true backup for defrost recovery and for the hours below the -22 F compressor lockout. `supplemental_heat` like the fireplace: it counts toward its room's zone and opens none of its own.",
                  # Internal to the cabinet (2026-11-11): the air handler's own ports are the
                  # air connections, so the kit declares only its power.
                  ports=(ServicePort(tag="power", service=Service.POWER_240,
                                     position=(ft(0), ft(0), ft(0))),)),
    # DR-238 v250108 manual pp3-6: body and the four wall-bracket mounting holes.
    # The envelope includes an allowance of 6in behind the tilted body.
    EquipmentType(tag="EQ-T-GARAGE-HEATER", name="Dr Infrared Heater DR-238 carbon radiant heater, 1500 W, 120 V",
                  footprint=(inch(34.6), inch(14)), height=inch(8),
                  plan_symbol="infrared-heater",
                  wall_fixing_points=((inch(-6.5), inch(4)), (inch(-5.4), inch(4)),
                                      (inch(5.4), inch(4)), (inch(6.5), inch(4))),
                  resistance_heating_btuh=5118,
                  supplemental_heat=True,
                  utilization_connection="cord_and_plug",  # factory cord, manual v250108
                  source="Dr Infrared Heater DR-238, owner-selected 2026-11-06 at $110. "
                         "1500 W / 120 V / 12.5 A, carbon element, black aluminium housing, "
                         "remote, 900/1200/1500 W settings. Current manufacturer manual "
                         "v250108: body 34.6 x 7.69 x 3.33in, modelled 45 degrees down "
                         "in a 34.6 x 14 x 8in installed envelope with 6in rear allowance. "
                         "Bracket inner hole spacing 10.8in plus 1.1in outward on each side; "
                         "four holes at +/-5.4/6.5in, 4in above the envelope bottom. Use supplied brackets, "
                         "confirm delivered template. Cord-and-plug ONLY into ED-G-HEATER-RC "
                         "on dedicated GFCI CKT-GAR-HEAT; no extension cord. "
                         "Manual minimums: bottom 94.5in AFF, ceiling 15.8in, adjacent "
                         "walls 19.7in, people/combustibles 39.4in in front. "
                         "Local bench comfort only: insulated garage, occasional spot heat, not a heated room. "
                         "https://drheaterusa.com/products/dr-238 ; "
                         "https://cdn.shopify.com/s/files/1/0496/6601/files/"
                         "DR-238_User_Manual_v250108.pdf",
                  ports=(ServicePort(tag="power", service=Service.POWER_120,
                                     position=(ft(0), ft(0), ft(0))),)),
    # RM-S-PLANT's only heat besides its grow lights (2026-11-12): a plug-in fan heater on a
    # shelf, its own thermostat, overheat and tip-over cutoffs the safety loop; Home Assistant
    # switches it off the room sensor through a plug-in Eve Energy (Matter over Thread, local;
    # Eve spec sheet: 120 V 60 Hz, max 15 A / 1800 W), not a relay in the wall
    # (notes/smart_home.md rule 3). Sized against the
    # room's ~510 W design loss in notes/plant_room_moisture_budget.md §5.
    EquipmentType(tag="EQ-T-PLANT-HEATER", name="Lasko CD08210-class ceramic heater, 1500 W, 120 V, bathroom-rated",
                  footprint=(inch(7), inch(7)), height=inch(9),
                  plan_symbol="heater",
                  model_representation=ModelRepresentation(symbol="ceramic-fan-heater"),
                  resistance_heating_btuh=5118,
                  supplemental_heat=True,
                  utilization_connection="cord_and_plug",  # ALCI plug
                  source="Lasko CD08210 class (or equal): 1500 W / 12.5 A, bathroom-rated "
                         "with an ALCI plug, adjustable thermostat, overheat and tip-over "
                         "cutoffs. Envelope is a planning figure; confirm. GATE BEFORE "
                         "PURCHASE: the manual must allow thermostat operation unattended and "
                         "the unit must resume heating after a power loss; else a fixed "
                         "damp-listed fan-forced heater with its own thermostat on the same "
                         "circuit. Control: plugs into an Eve Energy (US, Matter over Thread; "
                         "max 15 A / 1800 W) in the always-on WR GFCI ED-S-PLANT-HEAT-RC; "
                         "HA's thermostat helper on the room T/RH sensor drives it. "
                         "notes/plant_room.md.",
                  ports=(ServicePort(tag="power", service=Service.POWER_120,
                                     position=(ft(0), ft(0), ft(0))),)),
    # Retained library option; the BATH2 installation was removed 2026-11-02.
    # BATH2's stall-drying fan (2026-10-12, notes/bath2_shower.md §7). A remote inline fan
    # in RM-M-BED's ceiling, not a ventilator: it moves bedroom air through the stall and
    # back, so its run is DuctSystem.TRANSFER and earns no ventilation credit. No air ports:
    # TRANSFER has no Service, and the duct lands on the case face.
    EquipmentType(tag="EQ-T-INLINE-FAN-4",
                  name="Stall drying fan, 4in insulated inline, ~120 cfm free air",
                  footprint=(inch(12), inch(9)), height=inch(8),
                  product_ref="PROD-INLINE-FAN-4",
                  source="WhisperLine FV-10NLF1E class (discontinued 2024-04-02; confirm a "
                         "4in equal): ~120 cfm at 0.2 in. w.g., 108 at 0.3, ~1 sone, "
                         "~25-30 W, insulated housing. Serviced through its intake grille.",
                  ports=(ServicePort(tag="power", service=Service.POWER_120,
                                     position=(ft(0), ft(0), ft(0))),)),
)

# The stall fan's two terminals, catalogued with the fan rather than in plan/mep_hvac.py,
# which is at its 500-line limit. `footprint` is a PLAN rectangle: both are ceiling
# terminals, (face, face) with `height` as the body.
STALL_FAN_REGISTER_TYPES = (
    RegisterType(tag="REG-T-FILTER-GRILLE-10",
                 name="12x12 filter grille, 10x10x1 MERV 8 filter",
                 footprint=(inch(12), inch(12)), height=inch(1), plan_symbol="register",
                 product_ref="PROD-AAF-PERFECTPLEAT-HC-M8-10X10",
                 filter_nominal_size="10x10x1", filter_merv=8, service_face="bottom",
                 source="Retained stall fan intake option; the filter keeps lint and "
                        "dust out of the fan and the stall. Specify a nominal 10x10x1 "
                        "MERV 8 pleated filter. AAF PerfectPleat HC M8 publishes a 10x10x1 "
                        "size (9.5x9.5x0.75 actual) rated 200 cfm at 300 fpm, against this "
                        "fan's 95 cfm. At 95 cfm the actual-media face velocity is about "
                        "152 fpm; its initial filter drop is approximately 0.06 in. w.g. "
                        "by square-law interpolation from the 0.23 in. w.g. published at "
                        "300 fpm. Drop the grille to change the filter and reach the fan. "
                        "Verify the final grille holder accepts the filter's actual size."),
    RegisterType(tag="REG-T-NOZZLE-DAMPER-4",
                 name="4in round adjustable nozzle diffuser with gravity backdraft damper",
                 footprint=(inch(4.2), inch(4.2)), height=inch(2), plan_symbol="register",
                 product_ref="PROD-AIR-SPOT-NOZZLE-4",
                 source="Retained stall fan discharge option: an aimable aluminium "
                        "spot nozzle (Shoemaker 1202-4 or equal), and a 4in gravity backdraft "
                        "damper in the duct above it so stall steam does not back into the "
                        "duct when the fan is off. Passive: no electrics in the shower zone. "
                        "No maker publishes a wet rating; aluminium is the corrosion answer "
                        "(notes/air_distribution_products.md §10)."),
)
