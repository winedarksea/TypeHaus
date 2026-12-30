"""Catlin appliance catalog — the named products, where the owner has chosen one.

NOT ``# haus: editable``: like ``fixture_types``/``lighting_types`` these are catalog type
definitions rather than placed instances, and ``ApplianceType.needs`` is a ``frozenset``,
which the editable dialect forbids. The movable instances that reference these tags live in
``plan/placeables.py`` and ``plan/fixtures.py`` (both editable, so UI drags round-trip).

``library.placeables.appliances`` stays what it is: a *planning allowance* catalog, whose
own header says "final appliance selection by owner." This file is that selection. The
generic types are still in the library and still right for a house that has not chosen; a
36"x34" box called "Refrigerator" is the correct model of an undecided refrigerator. It is
the wrong model of a bought one, because the two numbers that matter — the width the run is
cut to and the circuit the electrician pulls — are the product's, not the class's.

Every dimension below is off the manufacturer's own spec sheet, and every ``source`` carries
the model number and the electrical requirement so a substitution is a one-line reviewable
change (the idiom ``plan/mep_hvac.py`` already uses for the Rheem HPWH and the EG4 gear).

Each type also names its ``product_ref`` — brand and model number as structured data in
``plan/products.py``, which is what the inspector sidebar and the estimate read.

**Nominal vs actual, and why the footprints look odd.** A "30-inch range" is 29 7/8" wide
and a "24-inch dishwasher" is 23 3/4". The cabinet opening is the nominal number; the
appliance is the actual one. These footprints are the *appliance*, so the run's arithmetic
in ``plan/placeables.py`` keeps landing on cabinet faces rather than drifting by an eighth
per box.

The cold storage is Frigidaire rather than LG (owner) and the reason is the bay, not the
badge: LG's only all-freezer is a 23 7/16" column, which would have left 12 9/16" of hole
in a 72" run built for two 36" boxes. See the pair's own note below.

LG builds no standalone recirculating hood for the US market and no food-waste disposer, so
those two are Broan and InSinkErator (owner 2026-10-22).
"""

from __future__ import annotations

from library.placeables import front_zone
from library.placeables.appliances import (
    BAR_REFRIGERATOR_24,
    BAR_REFRIGERATOR_CUBE_19,
    DISPOSAL,
    HOOD_RECIRC,
)

from typehaus.library.placeables._zones import door_swing_zone
from typehaus.model import (
    ApplianceType,
    DrainTrapSetout,
    ModelRepresentation,
    PortCertainty,
    Service,
    ServicePort,
    ft,
    inch,
    mm,
)

# --- laundry ---------------------------------------------------------------------------
#
# One object, two machines — the reasoning is ``library.placeables.appliances``'s on
# ``APPL-WASHER-DRYER-STACKED``: a factory-stacked tower is one 74 3/8" body with one
# footprint, one clearance band and one set of anchors, not a washer with a dryer set on
# top of it. As a *product* the box shrinks from the allowance's 28"x40"x80" to the real
# 27"x32 3/4"x74 3/8".
#
# The generic box was 7 1/4" deeper than the WashTower actually is. That matters here and
# nowhere else in the house: ``plan/fixtures.py``'s note on FX-M-LAUNDRY says the move
# north was sized by this appliance's depth, leaving 8 3/4" to the door plane for the
# bifold track. The real unit leaves 16", so the move is more comfortable than it was
# authored to be, not less — no geometry moves on account of this retype.
#
# ``ductless=True`` is the whole reason this product was chosen: the dryer half is a heat
# pump that condenses its moisture down a drain instead of blowing it out a wall, so there
# is no duct, no envelope penetration and no makeup air. M1502.1 exempts exactly this, and
# ``code.M1502_dryer_exhaust`` reads the flag rather than the name.
LG_WASHTOWER = ApplianceType(
    tag="APPL-LG-WASHTOWER", name="LG WashTower WKHC252HBA (washer + heat-pump dryer)",
    product_ref="PROD-LG-WKHC252HBA",
    footprint=(inch(27), inch(32.75)), height=inch(74.375),
    plan_symbol="washer-dryer-stacked",
    ductless=True,
    quick_closing=True,  # the washer half's hot and cold fill solenoids — P2903.5
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN,
                     Service.POWER_120, Service.POWER_240}),
    # Two circuits, one appliance: LG's spec sheet rates the washer at 120V/10A and the
    # dryer at 240V/830W (or 208V/820W) on a 15A circuit. The dryer uses a separate 4-wire
    # cord and 14-30R receptacle; its 2-pole breaker is 15A per LG's installation requirement.
    # CKT-LAUNDRY is 20A 1-pole and CKT-DRYER 15A 2-pole in
    # plan/circuits.py, ED-M-LAUNDRY-RC1 and ED-M-LAUNDRY-DR1 in plan/electrical.py, whose
    # note already named an LG heat-pump dryer as the intended machine). Port elevations
    # follow the tower: washer plug low, dryer plug at the stacking bracket.
    ports=(ServicePort(tag="power-washer", service=Service.POWER_120,
                       position=(ft(0), ft(0), ft(0))),
           ServicePort(tag="power-dryer", service=Service.POWER_240,
                       position=(ft(0), ft(0), inch(43))),
           # Inlets on the washer's back panel; LG's manual draws them undimensioned and sells
           # the hoses separately, so the 5' pair is the house's purchase, not a product fact.
           ServicePort(tag="supply-hot", service=Service.WATER_HOT,
                       position=(inch(5), inch(16.375), inch(34)), connection_size=inch(0.75),
                       direction=(0, 1, 0), hose_length=ft(5),
                       notes="Rear inlet, hot left from behind; station scaled, not dimensioned"),
           ServicePort(tag="supply-cold", service=Service.WATER_COLD,
                       position=(inch(-5), inch(16.375), inch(34)), connection_size=inch(0.75),
                       direction=(0, 1, 0), hose_length=ft(5),
                       notes="Rear inlet; station scaled, not dimensioned"),
           # LG's drain-hose connector combines washer discharge and dryer condensate.
           # Its short outlet is secured in the open W-M-CLN standpipe.
           ServicePort(tag="drain", service=Service.DRAIN,
                       position=(inch(10), inch(16.375), inch(30)), connection_size=inch(1),
                       direction=(0, 1, 0),
                       notes="Washer hose end 24-96 in. over the base, best <= 66; dryer hose "
                             "end <= 38 (LG MFL71983225 pp.17-18); hose length unpublished")),
    # LG's door-open depth is 57 1/2" overall, so the leaf itself projects 24 3/4" past the
    # 32 3/4" body. 30" is that leaf plus the few inches a person needs to stand in it, and
    # it stays RECOMMENDED (front_zone's only policy) so a laundry *closet* — where the band
    # is the doorway you stand in — still builds.
    clearances=(front_zone(inch(27), inch(32.75), inch(30),
                           "front-loader door swing and loading"),),
    source=("LG WashTower WKHC252HBA / WKHC252HWA, LG US spec sheet read 2026-10-26: 27\" W x "
            "74 3/8\" H x 32 3/4\" D, 57 1/2\" deep with the door open, alcove cutout 29\" x "
            "75 3/8\" x 36 3/4\". Washer 5.0 cu ft (LG USA; LG Canada's sheet says 5.8 — 5.0 "
            "is the US figure), washer 120V/10A. Dryer 7.8 cu ft ventless heat pump, "
            "240V/830W (or 208V/820W), 15A circuit per LG's US spec sheet; separate "
            "4-wire cord. Condensate drain outlet "
            "behind the stacking bracket, no duct. Supply 20-120 psi both inlets. 1\" side "
            "clearance. 353 lb. Drain heights: LG installation manual MFL71983225 (Canadian "
            "edition, retailer-hosted copy, read 2026-11-07) pp.17-19, https://www."
            "canadianappliance.ca/pdf/lg/washer/WKHC252HBA_user-manual-installation-"
            "instructions---en.pdf"),
)

# --- cooking ---------------------------------------------------------------------------
#
# Induction, and the house is built around that choice: no gas is piped anywhere, the hood
# over it recirculates because there are no combustion products to exhaust, and the ERV
# carries the cooking load. Retyping from the library's ``APPL-ELECTRIC-RANGE`` narrows an
# allowance that covered coil, radiant and induction alike to the one that was meant.
#
# CKT-RANGE (plan/circuits.py slot 1) is a 40A 2-pole breaker at this 40A minimum, with
# load_va at the 11.9 kW nameplate. The 14-50R the cord lands in is permitted on a 40A
# circuit (NEC Table 210.21(B)(3)).
LG_INDUCTION_RANGE = ApplianceType(
    tag="APPL-LG-INDUCTION-RANGE", name="LG LSIL6336FE 30\" induction slide-in range",
    product_ref="PROD-LG-LSIL6336FE",
    # 29 7/8" x 29 5/16" is the appliance; the cabinet cutout is 30" x 25". The body is
    # deeper than the cutout because a slide-in oversails the counter front by design —
    # which is why plan/placeables.py stands the range 3" proud of the 24" bases beside it.
    footprint=(inch(29.875), inch(29.3125)), height=inch(36.5),
    plan_symbol="range", cooking=True,
    needs=frozenset({Service.POWER_240}),
    ports=(ServicePort(tag="power", service=Service.POWER_240,
                       position=(ft(0), ft(0), ft(0))),),
    source=("LG LSIL6336FE InstaView induction slide-in, Pro Builder spec sheet read "
            "2026-08-24: 29 7/8\" W x 36 1/2\" H x 29 5/16\" D (26 7/8\" excluding the door, "
            "48 5/8\" with it open), cooking surface at 36\", cutout 30\" x 36\" x 25\". "
            "6.3 cu ft oven + 0.8 cu ft drawer; 4 induction elements + 1 radiant, 4.3 kW "
            "UltraHeat. 11.9 kW at 240V, minimum 40A circuit, 4-wire NEMA 14-50R, cord not "
            "included. 30\" minimum to unprotected cabinet above — the canopy hood over it "
            "hangs at 5'-6\", 30\" over the 36\" cooking surface. 187.4 lb. The LG STUDIO "
            "LSIS6338F is the same chassis in Studio trim and the same 40A/14-50R, but "
            "several retailers now show it discontinued."),
)

# --- cleaning --------------------------------------------------------------------------
#
# ``quick_closing`` survives the retype and has to: the fill solenoid is the reason
# PA-M-DW-WHA-HW exists on the kitchen hot branch (plan/mep_supply_devices.py), and
# ``mep.water_hammer_arrestor`` reads this flag, not the product name.
#
# Hot water only, like the allowance it replaces — LG's builder spec sheet takes a hot supply at
# 20-80 psi and there is no cold connection to make. So the arrestor count stays one.
LG_DISHWASHER = ApplianceType(
    tag="APPL-LG-DISHWASHER", name="LG LDTS5552S 24\" QuadWash dishwasher",
    product_ref="PROD-LG-LDTS5552S",
    footprint=(inch(23.75), inch(24.625)), height=inch(33.625),
    plan_symbol="dishwasher",
    needs=frozenset({Service.WATER_HOT, Service.DRAIN, Service.POWER_120}),
    quick_closing=True,  # solenoid fill valve — P2903.5
    kitchen_outlet=True,
    ports=(ServicePort(tag="power", service=Service.POWER_120, position=(ft(0), ft(0), ft(0))),
           # The fill valve is at the LEFT FRONT (owner's manual p.19); the house's 3/8" line
           # runs back along the floor 6 1/2-7 3/4" in from the opening's left side (p.17) to
           # the PR-M-DW-HW stub at the rear, so the port grades by that line's reach. y and z
           # are unpublished: behind the kick plate, inside LG's 4 1/2" routing zone. The
           # drain's receptor is the disposer's knockout (APPL-ISE-BADGER5 dw-inlet).
           ServicePort(tag="supply", service=Service.WATER_HOT,
                       position=(inch(-4.875), inch(-9.3125), inch(2.25)),
                       connection_size=inch(0.375), direction=(0, 1, 0), hose_length=inch(48),
                       notes="Factory 90-degree 3/8 in. compression elbow on the left-front inlet "
                             "valve; x is the centre of LG's floor lane, y/z an allowance. The "
                             "48 in. braided 3/8 in. compression line is the house's purchase."),
           ServicePort(tag="drain", service=Service.DRAIN,
                       position=(inch(-3), inch(12), inch(4.5)), connection_size=inch(0.625),
                       direction=(0, 1, 0),
                       notes="Pump outlet, rear low; LG allows up to 12 ft to the sink")),
    # 24" of door plus standing room, unchanged from the allowance: the leaf drops rather
    # than swinging, so the band is the open door's own reach across the aisle.
    clearances=(front_zone(inch(23.75), inch(24.625), ft(2), "dishwasher door swing"),),
    source=("LG LDTS5552S top-control QuadWash with TrueSteam and 3rd rack, LG USA listing "
            "and owner's manual read 2026-08-24: 23 3/4\" W x 24 5/8\" D x 33 5/8\" H "
            "(603 x 625 x 854 mm), 15 place settings, 46 dBA. 120V 60Hz on a dedicated 15A "
            "or 20A circuit (CKT-DISHWASHER is 20A 1-pole, plan/circuits.py slot 34). Hot "
            "supply 20-80 psi (LG Builder Spec Sheet 10/22 p.2, read 2026-11-07, https://"
            "media.us.lg.com/m/456cce9d7becfb82/original/LDTS5552_-LG-Builder-Spec-Sheet.pdf); "
            "inlet valve left front, house line along the floor 6 1/2-7 3/4 in. from the "
            "opening's left (owner's manual pp.17, 19, https://media.us.lg.com/m/"
            "5e9908fbc325246c/original/LDTS5552_-Owners-Manual.pdf); standard drain with "
            "air gap."),
)

# --- cold storage ----------------------------------------------------------------------
#
# **Why this pair is not LG.** Everything else in this file is LG because the owner asked
# for LG. Cold storage is not, because LG does not build the shape this kitchen has. The
# west run's cold bay is 72" — two 36" boxes under two 36" over-cabinets — and LG's only
# all-freezer for the US market is the LROFC1104V, a 23 7/16" column. Dropping it in leaves
# 12 9/16" of hole in a finished run, and the alternative (LG's 24" fridge column + 24"
# freezer column as a 48" pair) throws away two feet of the bay. Frigidaire Professional's
# single-door pair is 32 7/8" each, 65 3/4" together, in Frigidaire's 66 1/4" paired cutout.
#
# **Why not Bosch, which was the other candidate.** Bosch's US column line is exactly two
# models (a 30" refrigerator and an 18" freezer), and they are genuinely better on depth —
# 24 3/4" with the panel, essentially flush with a 24" cabinet, against Frigidaire's 27".
# Two things rule them out here and both are geometry rather than money. Their cutout is
# **84" tall**: the cold boxes in this run stand 72" with CASE-OVER-36 uppers above them at
# a 6'-0" mount, so an 84" column does not sit under an over-cabinet, it deletes it. And
# 30"+18" is a 48" pair, which is the LG problem again in a more expensive form. (They are
# also roughly twice the price, which is the least interesting of the three reasons.)
#
# **NO WATER IS CONNECTED TO EITHER UNIT, and that is a decision, not an omission**
# (owner: the sink already carries filtered water and the household does not use
# the dispenser). Both products ship plumbed-capable — the all-refrigerator has an internal
# dispenser and filter, the all-freezer a dual-bin automatic ice maker on a 1/4" line — and
# Frigidaire's Use & Care manual sanctions running both dry outright: switch the ice maker
# off at its green On/Off switch and disable the dispenser at the control display. So
# ``needs`` is POWER_120 alone on both, which is the truthful description of what this
# house connects, and neither unit appears in any `serves` list.
#
# The provision for changing that mind is already built: PR-M-CW-COLDSTORE-STUB runs a
# capped 1/2" line to PA-M-COLDSTORE-STUB behind this bay (plan/mep_supply.py). Connecting
# it later is a stop and a 1/4" line, not a demolished kitchen — and Frigidaire's
# TTFLTRICEKIT feeds the freezer's ice maker from the refrigerator's valve, so ONE line
# serves the pair. If that day comes, both types gain WATER_COLD and `quick_closing=True`
# (the ice maker's fill valve is exactly what P2903.5 is about) and the stub gains an
# arrestor. None of that is true today, so none of it is authored today.
#
# Dimensions are the cabinet, and the height is the one WITH the hinge cover (71 1/2" bare)
# because the hinge is what has to clear the over-cabinet above. Frigidaire does not publish
# depth-with-handle or depth-without-door — flagged rather than guessed (width at 90 deg:
# 35.82", Tall Twin Resource Guide); the projection past the cabinet faces wants a tape on a floor sample.
_FRIGIDAIRE_SOURCE = (
    'Frigidaire Professional single-door column pair, manufacturer spec sheets rev 10/21 '
    'and the shared Use & Care manual, read 2026-08-24: 32 7/8" W x 27" D (with door) x '
    '71 1/2" H (72 1/2" to the top of the hinge), 58 1/4" deep with the door open 90 '
    'degrees, 18.9 cu ft each. Clearances 3/16" sides, 1" top and rear. Each unit requires '
    'its OWN dedicated 115V 60Hz 15A grounded duplex outlet — the manual is explicit that a '
    'side-by-side pair takes two. Recommended paired cutout 66 1/4" wide. Depth with '
    'handle and depth without door are NOT published; the Tall Twin Resource Guide (rev '
    '2/4/2021) gives 35.82" wide with the door open 90 degrees (130 max) and warns to allow '
    'for it beside a wall. Factory handing: refrigerator hinged right, freezer left; '
    'reversal kits TTDRRVFRKIT (ref to left hinge) / TTDRRVFFKIT (frz to right hinge), '
    'Tall Twin Resource Guide p. 23, Trim Kits and Accessories (rev 1/15/2021).'
)

# The 90 deg swing (Resource Guide p. 12, Installation Next To Wall): the open leaf and
# handle stand 35.82 - 32.63 = 3.19" past the hinge-side cabinet side, 31 1/4" out
# (58 1/4" open depth less 27"). The handing is the type's factory side.
def _column_swing(hinge, purpose):
    return door_swing_zone(inch(32.63), inch(27), inch(35.82), inch(31.25), hinge, purpose,
                           source="Frigidaire Tall Twin Resource Guide rev 2/4/2021 p. 12")


# The `install_parts` is not an accessory, it is a condition of standing the two cabinets
# against each other: TWINSPAIRKIT carries an anti-condensation heater for the shared side
# walls, without which the seam sweats. Billed as a part because it is an order, not
# geometry — the same idiom APPL-M-DISP's control loop uses in plan/placeables.py. The
# 75"/79" flush trim kits Frigidaire also sells are deliberately NOT ordered: they assume a
# built-in cutout, and this run puts 21" over-cabinets at 75" instead.
#
# ** 75" IS THE SPEC, NOT A PREFERENCE. ** 72" would put the over-cabinets 1/2" below the
# 72 1/2" hinge and 1 1/2" below the 1" top clearance this very source records. The mount is
# the manufacturer's minimum, and it lands on the 75" trim kit's own datum by coincidence.
FRIGIDAIRE_ALL_REFRIGERATOR = ApplianceType(
    tag="APPL-FRIG-PRO-ALLFRIDGE",
    name="Frigidaire Professional FPRU19F8WF 19 cu ft all-refrigerator column",
    product_ref="PROD-FRIGIDAIRE-FPRU19F8WF",
    footprint=(inch(32.875), inch(27)), height=inch(72.5),
    plan_symbol="refrigerator",
    needs=frozenset({Service.POWER_120}),
    ports=(ServicePort(tag="power", service=Service.POWER_120,
                       position=(ft(0), ft(0), ft(2))),),
    # 36" holds the 31 1/4" the leaf projects past the cabinet plus somewhere to stand while
    # it is open — the same band the allowance carried, and unchanged by the retype.
    clearances=(front_zone(inch(32.875), inch(27), ft(3), "refrigerator door swing"),
                _column_swing("right", "refrigerator door at 90 deg")),
    door_hinge="right",
    source=_FRIGIDAIRE_SOURCE + " This unit has a water dispenser and filter and NO ice "
                                "maker; it is installed with no water connected.",
)
FRIGIDAIRE_ALL_FREEZER = ApplianceType(
    tag="APPL-FRIG-PRO-ALLFREEZER",
    name="Frigidaire Professional FPFU19F8WF 19 cu ft all-freezer column",
    product_ref="PROD-FRIGIDAIRE-FPFU19F8WF",
    footprint=(inch(32.875), inch(27)), height=inch(72.5),
    plan_symbol="refrigerator",
    needs=frozenset({Service.POWER_120}),
    ports=(ServicePort(tag="power", service=Service.POWER_120,
                       position=(ft(0), ft(0), ft(2))),),
    clearances=(front_zone(inch(32.875), inch(27), ft(3), "freezer door swing"),
                _column_swing("left", "freezer door at 90 deg")),
    door_hinge="left",
    source=_FRIGIDAIRE_SOURCE + ' This unit has a factory dual-bin automatic ice maker '
                                '(1/4" line, 30-100 psi) which is switched OFF and left '
                                'unconnected; there is no manual ice tray option.',
)


# --- the guest studio's wet bar ---------------------------------------------------------
# ** THIS IS THE ONE APPLIANCE IN THE HOUSE THAT IS A CLASS, NOT A PRODUCT, AND IT IS
# DELIBERATE. ** Every other type in this file is a chosen model off its own spec sheet,
# with a `product_ref` a machine can follow. This one is not, because the catalog had no
# undercounter refrigerator at all — `library.placeables.appliances` carries a 36"x34"
# "Refrigerator" and nothing smaller — and the owner has chosen no bar fridge. A generic
# 24" box IS the correct model of an undecided one; inventing a model number would be the
# lie. Give it a `product_ref` when somebody buys something.
#
# It lives here rather than in an editable file for the reason this module's header gives:
# `ApplianceType.needs` is a `frozenset`, which the editable dialect forbids. The placed
# instance is in `plan/placeables.py`, which is editable, so a UI drag round-trips.
#
# 24" x 24" x 34" is the standard undercounter envelope — it fits a 24" cabinet opening under a
# 36" counter with the toe kick and the compressor clearance the class needs. Nothing in the
# shared catalog is under 6' tall, which is why this entry exists at all.
#
# POWER_120 only — no water, no drain, NO ICE MAKER LINE. That is the whole point of the entry:
# a bar fridge plumbed for ice is a second water line and a second drain in an attic, and the
# studio's plumbing budget is one stack. No water also means no `quick_closing`, so
# `mep.water_hammer_arrestor` does not fire on it.
#
# ** AND THERE IS NO COOKING APPLIANCE, WHICH IS THE POINT OF THE WHOLE WET BAR. ** Sink
# plus fridge is a bar; add a range or a cooktop and the studio becomes a second dwelling
# unit, and IRC R302.3's two-family separation lands on the floor and the centre wall.
# Do not add one here.
BAR_REFRIGERATOR = BAR_REFRIGERATOR_24


# ** AND THE 24" ONE DOES NOT FIT THE KITCHENETTE THE OWNER BOUGHT (2026-09-09). ** The
# SUNNERSTA's top is 22" deep and the cavity under it takes a CUBE fridge, not the 24" x 24"
# x 34" envelope above — which is why this second entry exists and why APPL-BAR-FRIDGE-24 is
# kept above, unreferenced and still priced, on the `glazed-green-brick` convention.
#
# ** ITS THREE DIMENSIONS ARE PROVISIONAL AND SAYING SO IS THE POINT. ** 19" x 19" x 20" is
# the ordinary 1.7 cu ft cube envelope and it is what a 22"-deep top is designed around, but
# the SUNNERSTA's own clear opening is one of the three numbers nobody has measured (see
# plan/fixtures.py). Measure the unit, then either confirm this or retype to what is bought —
# every clearance downstream of a `# TODO verify` dimension is provisional, which is the
# EQ-T-GREE-SLIM24 lesson written on the other side of this house.
#
# POWER_120 only, NO ICE MAKER LINE, and NOTHING THAT COOKS — both arguments above carry over
# verbatim and neither is weakened by the appliance getting smaller.
BAR_REFRIGERATOR_CUBE = BAR_REFRIGERATOR_CUBE_19


# --- the hood and the disposer (owner 2026-10-22) ---------------------------------------
# The hood is Broan's BWP1 canopy (spec sheet 99529070D): 29 1/2" W x 19 11/16" D x 9 11/16"
# body; the 8 3/4" x 6 3/4" chimney cover telescopes 25 3/8"-40 3/8" overall. At the 66"
# mount CEIL-RM-M-LIVING's underside is 106" up, so it is drawn at 39 3/4", 1/4" under it.
# The disposer's 11 1/2" body hangs from the same sink flange as the 12 1/2" class did, so
# its placement rises 1" (plan/kitchen_casework.py).
BROAN_HOOD_30 = HOOD_RECIRC.model_copy(update={
    "tag": "APPL-BROAN-BWP1304SS", "name": 'Broan BWP1304SS 30" chimney hood, ductless kit',
    "product_ref": "PROD-BROAN-BWP1304SS",
    "footprint": (inch(29.5), inch(19.6875)), "height": inch(39.75),
    "model_representation": ModelRepresentation(symbol="broan-bwp1304ss-recirculating"),
    "source": ("Broan BWP1304SS with the ARKBWP non-duct kit (plan/products.py). BWP1 series "
               "spec sheet 99529070D: 29 1/2 W x 19 11/16 D, 9 11/16 canopy body; chimney "
               "8 3/4 x 6 3/4, drawn at 39 3/4 overall (to the ceiling) with upper side return "
               "grilles; 25 3/8-40 3/8 telescopic range. Controls and filter mesh representative."),
})
BADGER_5 = DISPOSAL.model_copy(update={
    "tag": "APPL-ISE-BADGER5", "name": "InSinkErator Badger 5 disposer, 1/2 HP",
    "footprint": (inch(6.3125), inch(6.3125)), "height": inch(11.5),
    "model_representation": ModelRepresentation(symbol="badger-5-with-dearborn-p9703wbg"),
    # PR-M-KITCH-TRAP-ARM's start, over RM-M-LIVING's resolved floor buildup.
    "drain_trap": DrainTrapSetout(arm_start_above_storey=inch(17.104166667),
                                  floor_buildup=mm(26.05), body_base_above_floor=inch(13.319)),
    "ports": (ServicePort(tag="power", service=Service.POWER_120, position=(ft(0), ft(0), ft(0))),
              # Side discharge, elbow turned west to the Dearborn trap (notes/
              # kitchen_sink_installation.md s3): 6 1/2 in. under a stainless sink bottom.
              ServicePort(tag="drain", service=Service.DRAIN,
                          position=(inch(-5), inch(0), inch(5)), connection_size=inch(1.5),
                          direction=(-1, 0, 0), certainty=PortCertainty.EXACT,
                          notes="Badger 5 submittal outlet centreline, 18.319 in. AFF here"),
              ServicePort(tag="dw-inlet", service=Service.DRAIN,
                          position=(inch(3.156), inch(0), inch(9)), connection_size=inch(0.875),
                          direction=(1, 0, 0),
                          notes="Dishwasher knockout, upper body; side and height to confirm "
                                "on the delivered unit")),
    "product_ref": "PROD-ISE-BADGER5",
    "source": "InSinkErator Badger 5 spec sheet: 11 1/2 in. overall, 6 5/16 in. body.",
})


SEVERIN_TEA_KETTLE = ApplianceType(
    tag="APPL-SEVERIN-WK3422", name="SEVERIN WK 3422 automatic-lift tea maker (UK plug)",
    product_ref="PROD-SEVERIN-WK3422",
    footprint=(mm(240), mm(220)), height=mm(275), plan_symbol="tea-kettle",
    needs=frozenset({Service.POWER_240}),
    ports=(ServicePort(tag="power", service=Service.POWER_240,
                       position=(mm(0), mm(110), mm(0))),),
    source="SEVERIN WK 3422 product page, read 2026-10-25: 240 W x 220 D x 275 H mm, "
           "3000 W, 1.7 L water / 1.0 L tea. UK Type G plug per owner. Owner confirmed "
           "2026-10-25 that this unit does not require a true neutral; planned supply is "
           "240 V line-to-line plus protective earth from ED-M-LIVING-KET1 / CKT-KETTLE "
           "through a grounded NEMA 6-20P to international/UK adapter. Adapter is a plug "
           "adapter, not a voltage converter; compatibility confirmation is owner supplied.",
)


DELONGHI_RIVELIA = ApplianceType(
    tag="APPL-DELONGHI-EXAM44055W",
    name="De’Longhi Rivelia EXAM44055W espresso machine, Arctic White",
    product_ref="PROD-DELONGHI-EXAM44055W",
    footprint=(inch(9.75), inch(17)), height=inch(14.75),
    plan_symbol="espresso-machine", needs=frozenset({Service.POWER_120}),
    ports=(ServicePort(tag="power", service=Service.POWER_120,
                       position=(inch(0), inch(8.5), inch(0))),),
    source="De’Longhi US EXAM44055W specifications, read 2026-10-25: "
           "9.75 W x 17 D x 14.75 H inches, 120 V, 1450 W. Refillable water tank; "
           "no plumbed supply or drain. Planned power is the 120 V receptacle at "
           "ED-M-LIVING-KET1, not its 240 V CKT-KETTLE supply; circuit schedule unchanged. "
           "Owner accepts the 2.75-inch overhead gap on 2026-10-25, below the manual's "
           "5.90-inch recommendation. Moisture exposure and hopper-removal access need "
           "checking before permanent use; ventilation and moisture resistance are unverified.",
)


# The mudroom's added heat and drying (owner, 2026-12-29). notes/mudroom_heat.md.
WY_INFINITY = ApplianceType(
    tag="APPL-WY-INFINITY-TW10", name="WarmlyYours Infinity towel warmer, 10 bars, 150 W",
    product_ref="PROD-WY-INFINITY-TW10",
    footprint=(mm(613), mm(120)), height=mm(800),
    needs=frozenset({Service.POWER_120}),
    model_representation=ModelRepresentation(symbol="warmlyyours-infinity-tw10"),
    ports=(ServicePort(tag="power", service=Service.POWER_120,
                       position=(mm(284), mm(60), mm(213))),),
    source="WarmlyYours Infinity TW-F10BS-HP, brushed stainless: 150 W, 120 V, 600 x 800 x 120 mm "
           "(flanges 613 wide), dry wire element, lit rocker at the foot of the right upright, no "
           "timer, cETLus (ETL 5008694), GFCI required. Hardwired inside the lower right standoff (the "
           "power leg): the splice goes in the leg, with no wall box (manual pp. 10-11, ETL listed); "
           "anchors 568 x 388 mm. Maker's manual and sell sheet, read 2026-12-29. Restarting with "
           "its rocker left on is inferred from the rocker; try it before the leg is pushed home. The "
           "maker's FAQ asks 4 in. from surrounding fixtures; here it has about 0.9 in. to the "
           "corner shiplap and the door casing (owner's space). Written for towels.",
)

PEET_ORIGINAL = ApplianceType(
    tag="APPL-PEET-ORIGINAL-M97", name="PEET Original boot dryer, 1 pair, 36 W convection",
    product_ref="PROD-PEET-ORIGINAL-M97",
    footprint=(inch(9.5), inch(9.5)), height=inch(22),
    needs=frozenset({Service.POWER_120}),
    model_representation=ModelRepresentation(symbol="peet-original-m97"),
    ports=(ServicePort(tag="power", service=Service.POWER_120,
                       position=(inch(0), inch(4.75), inch(0))),),
    source="PEET Original M97: 36 W, 120 V, no fan, no timer, no switch, warms whenever it has "
           "power. 9.5 x 9.5 x 22 in. and about $60 are a retailer's (farmandhomesupply.com, read "
           "2026-12-29); order M97, not the timer model M07F. PEET's sheet: back vents clear, 6 in. "
           "clear above, away from other heat sources. It neither allows nor forbids a closet.",
)


APPLIANCE_TYPES = (
    WY_INFINITY, PEET_ORIGINAL,
    DELONGHI_RIVELIA, SEVERIN_TEA_KETTLE, LG_WASHTOWER, LG_INDUCTION_RANGE,
    LG_DISHWASHER, BROAN_HOOD_30, BADGER_5,
    FRIGIDAIRE_ALL_REFRIGERATOR, FRIGIDAIRE_ALL_FREEZER,
    BAR_REFRIGERATOR, BAR_REFRIGERATOR_CUBE,
)
