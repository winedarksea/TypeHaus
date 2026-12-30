"""Selected vanity assemblies and their separately purchased components."""

from library.placeables import HAVBACK_36 as LIBRARY_HAVBACK_36
from library.placeables import front_zone

from plan.bath_finish import (
    THEME_FAUCET_PART,
    THEME_MATERIAL_REFS,
    UTILITY_FAUCET_PART,
    UTILITY_MATERIAL_REFS,
)
from plan.lav_ports import lav_ports
from typehaus.model import (
    FixtureClass,
    FixtureType,
    Footprint2D,
    ModelRepresentation,
    Mount,
    PortCertainty,
    ProductPart,
    Service,
    ServicePort,
    inch,
    pt,
)

NEEDS = frozenset({Service.DRAIN, Service.WATER_HOT, Service.WATER_COLD, Service.VENT})
TUBULAR_TRAP = ProductPart(role="trap", product_ref="PROD-DEARBORN-707BN-1")
BONDED_BOWL = ProductPart(role="basin", product_ref="PROD-SS-LAV-16X13")
CORIAN_TOP = ProductPart(role="top", product_ref="PROD-CORIAN-GLACIER-WHITE")

# The library's row (decision #180) with this house's pulls, faucet theme and wall stubs.
_HAVBACK_PARTS = (
    *LIBRARY_HAVBACK_36.parts,
    ProductPart(role="pull", product_ref="PROD-IKEA-BAGGANAS-PULL-BLACK", quantity=2),
)
HAVBACK_36 = LIBRARY_HAVBACK_36.model_copy(update={
    "parts": (*_HAVBACK_PARTS, THEME_FAUCET_PART),
    "ports": lav_ports(21.75, base_in=8.375),
    "model_representation": ModelRepresentation(
        symbol="havback-vanity", material_refs=THEME_MATERIAL_REFS,
    ),
    "source": "Owner 2026-11-21; IKEA US combination 396.344.35 and cabinet assembly AA-2400661-2. "
              "One horizontal black BAGGANÄS pull centered on each drawer. 36 in. rim AFF and "
              "house waste/supply setout at 20/24 in. for the adjustable RÄNNILEN.",
})
HAVBACK_36_SS = HAVBACK_36.model_copy(update={
    "tag": "FX-HAVBACK-36-SS", "height": inch(27.625 + 6.25),
    "name": "HAVBÄCK 36 matte beige / ORRSJÖN 37, Indy stainless",
    "parts": (*_HAVBACK_PARTS, UTILITY_FAUCET_PART),
    "model_representation": ModelRepresentation(
        symbol="havback-vanity-indy", material_refs=UTILITY_MATERIAL_REFS,
    ),
})


def sektion_vanity(width_in, product_ref, *, utility=False):
    return FixtureType(
        tag=f"FX-VANITY-{width_in}-SEKTION" + ("-SS" if utility else ""),
        name=f'{width_in} in. floating SEKTION / AXSTAD, bonded Corian bowl',
        footprint=(inch(width_in), inch(18)), height=inch(36 + (6.25 if utility else 8.4375)),
        flood_rim_height=inch(36),
        plan_symbol="vanity", model_representation=ModelRepresentation(
            symbol="sektion-vanity-indy" if utility else "sektion-vanity",
            material_refs=UTILITY_MATERIAL_REFS if utility else THEME_MATERIAL_REFS),
        product_ref=product_ref, basin=True, needs=NEEDS,
        parts=(UTILITY_FAUCET_PART if utility else THEME_FAUCET_PART,
               TUBULAR_TRAP, BONDED_BOWL, CORIAN_TOP,
               ProductPart(role="rail", product_ref="PROD-IKEA-SEKTION-RAIL-84",
                           length=inch(width_in))),
        ports=lav_ports(18),
        countertop_cutout=Footprint2D(points=(
            pt(inch(-8.1875), inch(-7.625)), pt(inch(8.1875), inch(-7.625)),
            pt(inch(8.1875), inch(5.375)), pt(inch(-8.1875), inch(5.375)),
        )),
        clearances=(front_zone(inch(width_in), inch(18), inch(21), "lavatory front clearance"),),
        source="Owner fabrication setout 2026-10-24; IKEA US SEKTION AXSTAD wall cabinet, "
               "30 in. body on 2 1/4 in. rear ledger chase, bottom 5 1/2 in. AFF, "
               "36 in. Corian rim. Corian 810P bowl envelope; exact wall stubs 20/24 in. "
               "Single-hole fabricated top; cabinet/chase follow Bath2 construction.",
    )

SEKTION_30 = sektion_vanity(30, "PROD-IKEA-SEKTION-WALL-30-AXSTAD")
# RM-S-SUITEBATH (owner, 2026-12-26): 15 + 30 + 15 in. cabinets, the bowl centred in the 30.
# On legs like the kitchen since 2026-12-29 (owner): 4 1/2 + 30 + 1 1/2 in. = the same 36 in. rim.
SEKTION_60 = sektion_vanity(60, "PROD-IKEA-SEKTION-BASE-30-15-AXSTAD")
SEKTION_60 = SEKTION_60.model_copy(update={
    "name": "60 in. floor-standing SEKTION / AXSTAD, 15 + 30 + 15 in. cabinets, one bonded Corian bowl",
    "model_representation": ModelRepresentation(
        symbol="sektion-vanity-15-30-15-legs", material_refs=THEME_MATERIAL_REFS),
    "parts": (*SEKTION_60.parts, ProductPart(
        role="frame", product_ref="PROD-IKEA-SEKTION-BASE-15-15-AXSTAD", quantity=2),
        # Six under the 30 (sektion_parts.legs_per_frame), four under each 15.
        ProductPart(role="leg", product_ref="PROD-IKEA-SEKTION-LEG", quantity=14),
        ProductPart(role="toe_kick", product_ref="PROD-IKEA-FORBATTRA-TOEKICK-84",
                    length=inch(60))),
    "toe_kick_depth": inch(3),
    "source": "Owner 2026-12-29: IKEA US SEKTION AXSTAD base cabinets, 15 in. deep, on 4 1/2 in. "
              "legs (3 1/2-5 1/8 adjustable) with a FÖRBÄTTRA toe kick; 30 in. box, 1 in. "
              "build-up and the 12 mm top make the 36 in. Corian rim. The rail on a 2 1/4 in. "
              "ledger holds the box off the wall for the plumbing and against tipping; the legs "
              "carry it. Corian 810P bowl envelope; exact wall stubs 20/24 in.",
})
SEKTION_24_SS = sektion_vanity(24, "PROD-IKEA-SEKTION-WALL-24-AXSTAD", utility=True)
CHULTON_30 = FixtureType(
    tag="FX-CHULTON-30", name='Kohler Chulton 30, white quartz and undermount basin',
    footprint=(inch(30.9375), inch(22.4375)), height=inch(35.3125 + 8.4375),
    flood_rim_height=inch(35.3125),  # top surface: 39 5/16 overall less the 4 in. backsplash
    plan_symbol="drawer-vanity", basin=True, needs=NEEDS,
    product_ref="PROD-KOHLER-REC39579",
    model_representation=ModelRepresentation(symbol="door-drawer-vanity", material_refs=THEME_MATERIAL_REFS),
    parts=(THEME_FAUCET_PART, TUBULAR_TRAP),
    cabinet_body_footprint=Footprint2D(points=(
        pt(inch(-15), inch(-10.78125)), pt(inch(15), inch(-10.78125)),
        pt(inch(15), inch(11.21875)), pt(inch(-15), inch(11.21875)),
    )),
    ports=lav_ports(22.4375),
    clearances=(front_zone(inch(30.9375), inch(22.4375), inch(21), "lavatory front clearance"),),
    source="Kohler spec sheet K-REC39579-ASB US-CA (10-09-2026) p.3, read 2026-11-07: "
           "top 31 x 22 7/16, 39 5/16 in. overall with the 4 in. backsplash (top 35 5/16 "
           "AFF); General Rough-In Area 27 in. wide, 7 3/16 to 32 1/4 in. AFF, so the house "
           "20/24 in. stubs are exact setout inside it. p.1 and p.3 show one faucet hole, but "
           "p.2 lists 3 holes on 8 in.: confirm one-hole top on delivery (6702 fits one). "
           "https://techcomm.kohler.com/techcomm/pdf/K-REC39579-ASB_spec_US-CA_Kohler_en.pdf",
)
SUNNERSTA_BAR_SINK = FixtureType(
    tag="FX-SUNNERSTA-BAR-SINK", name="SUNNERSTA integral bar sink, Indy stainless",
    footprint=(inch(18), inch(14)), height=inch(20 + 6.25), basin=True,
    flood_rim_height=inch(20),
    mount=Mount(elevation=inch(16)), plan_symbol="lavatory-wall-hung", needs=NEEDS,
    fixture_class=FixtureClass.BAR_SINK,  # drawn as a lavatory, used as the studio's bar sink
    product_ref="PROD-IKEA-SUNNERSTA-SINK",
    parts=(UTILITY_FAUCET_PART, TUBULAR_TRAP),
    model_representation=ModelRepresentation(symbol="sunnersta-sink", material_refs=UTILITY_MATERIAL_REFS),
    ports=lav_ports(14, base_in=16, certainty=PortCertainty.APPROXIMATE),
    source="Existing SUNNERSTA sink, owner 2026-10-24; exact bowl station unpublished "
           "(IKEA AA-1851897-11, read 2026-11-07). Plumbing stations approximate: measure the "
           "owner's existing unit, then mark EXACT. Included sink bills with the kitchenette.",
)
# Same tag as the library's LAUNDRY_SINK, which the manifest drops. Not a lavatory: basin=False,
# so 210.52(D) stays off it and 210.52(F) governs. Footprint and declared height are the
# library's; the 34 in. rim is the cabinet top the listing sells it as.
LAUNDRY_TUB = FixtureType(
    tag="FX-LAUNDRY-SINK-24", name="Glacier Bay QL033Y utility tub, white cabinet, bundled faucet",
    footprint=(inch(24), inch(21)), height=inch(43), flood_rim_height=inch(34),
    plan_symbol="laundry-sink",
    basin=False, needs=NEEDS,
    product_ref="PROD-GLACIER-BAY-QL033Y",
    parts=(ProductPart(role="faucet", product_ref="PROD-GLACIER-BAY-QL033Y-FAUCET"),),
    source="Owner selection 2026-10-24: Glacier Bay QL033Y, Home Depot #206057007 (spec sheet "
           "not retrieved). Bundled flex-neck faucet with sprayer and garden-hose adapter. "
           "No rough-in published (QL033Y Use & Care pp.5, 9, manualslib copy, read "
           "2026-11-07: supply lines not included, no dimensions): the ports are the house's "
           "stations (floor sleeve, W-M-CLN stubs at 20 in.) and stay approximate. Measure on "
           "delivery, then mark EXACT.",
    ports=tuple(ServicePort(tag=tag, service=service, position=(inch(x), inch(y), inch(z)),
                            connection_size=inch(size), direction=direction,
                            notes="House station; the QL033Y spec sheet is not retrieved")
                for tag, service, x, y, z, size, direction in (
                    ("drain", Service.DRAIN, 1.5524, 4.4459, -1.0255906, 2, (0, 0, -1)),
                    ("supply-hot", Service.WATER_HOT, -0.4476, 14.0709, 19.0532, 0.5, (0, 1, 0)),
                    ("supply-cold", Service.WATER_COLD, 4.0524, 14.0709, 19.0532, 0.5, (0, 1, 0)))),
)
# The same tub on a slab (FX-B-UTIL-SINK, 2026-10-30): a slab has no floor sleeve to drop a
# trap through, so the trap sits in the cabinet and its arm runs back into the wet wall,
# where the vent tees in before the drop. Local +y is the back. Stubs at 20 in., as above.
UTILITY_TUB = LAUNDRY_TUB.model_copy(update={
    "tag": "FX-UTILITY-SINK-24",
    "name": "Glacier Bay QL033Y utility tub, wall trap arm (slab-on-grade)",
    "ports": tuple(ServicePort(tag=tag, service=service, position=(inch(x), inch(y), inch(z)),
                               connection_size=inch(size), direction=direction,
                               notes="House station; the QL033Y spec sheet is not retrieved")
                   for tag, service, x, y, z, size, direction in (
                       ("drain", Service.DRAIN, 3.5, 8.5, 16, 1.5, (0, 1, 0)),
                       ("supply-hot", Service.WATER_HOT, 8.5, 10, 20, 0.5, (0, 1, 0)),
                       ("supply-cold", Service.WATER_COLD, -5, 10, 20, 0.5, (0, 1, 0)))),
})
LAV_TYPES = (HAVBACK_36, HAVBACK_36_SS, SEKTION_30, SEKTION_60, SEKTION_24_SS, CHULTON_30,
             SUNNERSTA_BAR_SINK, LAUNDRY_TUB, UTILITY_TUB)
