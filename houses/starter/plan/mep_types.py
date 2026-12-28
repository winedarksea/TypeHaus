"""Starter mechanical and plumbing types (P6, decision #165).

NOT ``# haus: editable``: type rows and ``model_copy``, which that dialect has no room for.
The placements are in the editable ``plan/mep_equipment.py`` and ``plan/placeables.py``.
"""

from __future__ import annotations

from typehaus import (
                      ApplianceType,
                      Product,
                      ProductPart,
                      Assembly,
                      EquipmentKind,
                      EquipmentType,
                      Layer,
                      PortCertainty,
                      LayerFunction,
                      Mount,
                      MountKind,
                      RegisterType,
                      Service,
                      ServicePort,
                      ShowerEnclosure,
                      TerminalNeck,
                      ft,
                      inch,
)
from plan import kitchen_types
from typehaus.library import SALTED_EXTERIOR_MIX, STARTER_APPLIANCE_TYPES, STARTER_FIXTURE_TYPES
from typehaus.library.placeables import (
                      BAGGANAS_PULL_BLACK,
                      FAUCET_CHROME,
                      HAVBACK_30,
                      HAVBACK_30_CABINET,
                      ORRSJON_31,
                      RANNILEN,
                      SHOWER_60X32,
                      TUB_SHOWER_RIGHT,
                      VANITY_60_SINGLE,
                      front_zone,
)
from typehaus.library.placeables.ports import LAV_STUB_NOTE, water_stubs
from typehaus.library.hvac import ALL_VENTILATION_EQUIPMENT_TYPES
from typehaus.library.hvac_gas import (
                      GAS_EQUIPMENT_TYPES,
                      PANASONIC_FV_0511VQ1,
                      RHEEM_XG40T06PV40UO,
)

# Water stubs are this house's rough-in, the plumber's to hold, so they are exact. The shower
# valve inlets stay nominal until a valve is chosen.
_SETOUT = "House setout: this house's rough-in position, held by the builder. "
_WATER = (Service.WATER_HOT, Service.WATER_COLD)


def _house_setout(kind, y_in: float | None = None):
    """``kind`` with its water stubs exact, moved to ``y_in`` behind the body's centre."""
    def stub(port):
        x, y, z = port.position
        return port.model_copy(update={
            "certainty": PortCertainty.EXACT, "notes": _SETOUT + port.notes,
            "position": (x, y if y_in is None else inch(y_in), z)})

    return kind.model_copy(update={
        "ports": tuple(stub(p) if p.service in _WATER else p for p in kind.ports)})


# Every shower takes a curtain: no swing, so MN 4714.0408's door rule is N/A, not graded.
_CURTAIN = {
    "FX-TUBSHOWER-60": ShowerEnclosure(kind="curtain", entry_edge="-y", clear_opening=inch(57)),
    "FX-TUBSHOWER-60-RIGHT": ShowerEnclosure(kind="curtain", entry_edge="-y",
                                             clear_opening=inch(57)),
    "FX-SHOWER-36": ShowerEnclosure(kind="curtain", entry_edge="-y", clear_opening=inch(33)),
    "FX-SHOWER-60X32": ShowerEnclosure(kind="curtain", entry_edge="-y", clear_opening=inch(57)),
}
# All three tops are drilled 8 in. widespread: a placeholder row so the BOM carries a
# faucet. Brand and model are unselected.
FAUCET_8WS = Product(
    tag="PROD-FAUCET-8WS-CHROME", brand="Any", model="8 in. widespread lavatory faucet",
    name="8 in. widespread two-handle lavatory faucet, polished chrome, with drain",
    source="Placeholder: not selected. Fits the ORRSJÖN 31 (IKEA US 706.054.40) and the "
           "CALANOVA6122SB's 8 in. drilling.")
_FAUCET = ProductPart(role="faucet", product_ref=FAUCET_8WS.tag)
# Baths 1 and 2: the library's HAVBÄCK 30, wall-hung on its rail (the library row keeps
# catlin's default mount), a black BAGGANÄS pull a drawer.
HAVBACK_30_STARTER = _house_setout(HAVBACK_30, y_in=12).model_copy(update={
    "mount": Mount(kind=MountKind.WALL, elevation=inch(8.375)),
    "parts": (*HAVBACK_30.parts, _FAUCET,
              ProductPart(role="pull", product_ref=BAGGANAS_PULL_BLACK.tag, quantity=2))})
# The primary (notes/starter_basis.md section 2): a 60 x 21 x 33 1/2 base under a 61 x 22 top,
# rim at 34 1/4 in. Home Depot pages refuse automated reads; both rows are search listings.
CANFIELD_60 = Product(
    tag="PROD-GLACIER-BAY-HASSR60D4Y", brand="Glacier Bay", model="Canfield HASSR60D4Y",
    sku="330939964", name="Canfield 60 x 21 x 33 1/2 in. vanity base, no top, sandstone",
    url="https://www.homedepot.com/p/330939964",
    source="Home Depot listing title via search, 2026-12-21: 60 W x 21 D x 33.5 H, "
           "assembled, two doors and four drawers. Page not read: confirm the doors are "
           "centred before ordering. Fallback: a 30 in. sink base between two 15 in. drawer bases.")
CALANOVA_61 = Product(
    tag="PROD-AA-CALANOVA6122SB", brand="A&A Surfaces", model="CALANOVA6122SB",
    sku="322217389", name="61 x 22 in. engineered marble top, single rectangular bowl",
    url="https://www.homedepot.com/p/322217389",
    source="Home Depot listing via search, 2026-12-21 (also listed as Calacatta Nowy "
           "CALNOW6122SB): 61 x 22 in., single rectangular sink, pre-drilled faucet holes, "
           "backsplash. Page not read: confirm the bowl position and the 8 in. drilling.")
VANITY_PRIMARY = VANITY_60_SINGLE.model_copy(update={
    "name": 'Vanity, 61" single-bowl top on a 60" drawer base',
    "footprint": (inch(61), inch(22)), "flood_rim_height": inch(34.25),
    "height": inch(34.25 + 5.5), "product_ref": CANFIELD_60.tag,
    "parts": (ProductPart(role="top", product_ref=CALANOVA_61.tag), _FAUCET),
    "clearances": (front_zone(inch(61), inch(22), inch(21), "lavatory front clearance"),),
    # The trap drops in the base and leaves through its floor: no wall outlet.
    "ports": (ServicePort(tag="DRAIN", service=Service.DRAIN,
                          position=(inch(-0.5), inch(3.375), inch(17.25)),
                          connection_size=inch(1.5), direction=(0, 0, -1),
                          notes="Nominal: the tailpiece under a centered bowl. Confirm on the "
                                "top bought."),
              # Stubs rise inside the base beside the drain.
              *water_stubs(2.375, 20, direction=(0, 0, -1), certainty=PortCertainty.EXACT,
                           note=_SETOUT + "Floor stubs in the base, 2 3/8\" behind its "
                                          "centre; spacing and height as generic. "
                                          + LAV_STUB_NOTE)),
})
VANITY_PRODUCTS = (HAVBACK_30_CABINET, ORRSJON_31, RANNILEN, BAGGANAS_PULL_BLACK, CANFIELD_60,
                   CALANOVA_61, FAUCET_8WS)
VANITY_MATERIALS = (FAUCET_CHROME,)
FIXTURE_TYPES = tuple(
    t.model_copy(update={"shower_enclosure": _CURTAIN[t.tag]}) if t.tag in _CURTAIN
    else t
    for t in (*(_house_setout(t, y_in=15) if t.tag == "FX-TOILET-STD" else t
                for t in STARTER_FIXTURE_TYPES),
              TUB_SHOWER_RIGHT, SHOWER_60X32, HAVBACK_30_STARTER, VANITY_PRIMARY,
              *kitchen_types.KITCHEN_FIXTURE_TYPES))

# Broan Sahale BKSH130 (notes/starter_basis.md §8): HVI 250 cfm high / 150 normal on 7 in.
# round at 1.5 / 5.0 sones; 250 is under Table 501.4.1's 517 cfm makeup threshold.
BROAN_BKSH130 = ApplianceType(
    tag="APPL-BROAN-BKSH130", name='Broan BKSH130 30" under-cabinet hood, 250 cfm, ducted',
    footprint=(inch(30), inch(19.875)), height=inch(5), plan_symbol="under-cabinet-hood", exhaust_cfm=250,
    needs=frozenset({Service.POWER_120, Service.EXHAUST_AIR}),
    ports=(ServicePort(tag="power", service=Service.POWER_120, position=(ft(0), ft(0), inch(5))),
           ServicePort(tag="exhaust", service=Service.EXHAUST_AIR,
                       position=(ft(0), ft(0), inch(3)),
                       notes="Schematic: the 3 1/4 x 10 in. rear (horizontal) outlet.")),
    source=("Broan BKSH130 (Sahale): 300 cfm max blower; 3 1/4 x 10 in. rear or 7 in. top outlet; "
            "HVI-2100 at 0.1 in.: 7 in. round "
            "vertical 150/250 cfm at 1.5/5.0 sones (sibling BKSA1 sheet 99045750B, Lowe's copy: "
            "https://pdf.lowes.com/productdocuments/7f36c4ce-bad4-4513-833d-494461fd8b4a/08325098.pdf); "
            "120 V, 1.4 A; 30 x 19 7/8 x 5 in.; 18-24 in. over the cooktop. Product page: "
            "https://www.broan-nutone.com/en-us/product/rangehoods/bksh130bl"),
)

# A ventless heat-pump dryer, as catlin's: condensate to the laundry standpipe, no duct, cap
# or makeup path (M1502.1 exempts it; ``ductless`` is what code.M1502_dryer_exhaust reads).
HEAT_PUMP_DRYER = ApplianceType(
    tag="APPL-DRYER-HP", name='27" ventless heat-pump dryer', footprint=(ft(2, 3), ft(2, 6)),
    height=ft(3, 2), plan_symbol="dryer", ductless=True,
    needs=frozenset({Service.POWER_240, Service.DRAIN}),
    ports=(ServicePort(tag="power", service=Service.POWER_240, position=(ft(0), ft(0), ft(0))),
           ServicePort(tag="drain", service=Service.DRAIN, position=(ft(0), ft(0), inch(30)),
                       notes="Condensate hose to the washer's standpipe; not a sealed joint.")),
    source="House standard: any 27 in. 240 V heat-pump dryer on a 14-30R; no product read.",
)

# The dishwasher, with the sink, is a kitchen hot outlet (2012 IECC R403.4.2 item 3).
_STARTER_ROWS = {
    "APPL-DISHWASHER": {"kitchen_outlet": True, "plan_symbol": "dishwasher-bar-handle"},
    "APPL-ELECTRIC-RANGE": {"plan_symbol": "front-control-range"},
}
APPLIANCE_TYPES = (*((_house_setout(t) if t.tag == "APPL-WASHER" else t).model_copy(
                       update=_STARTER_ROWS.get(t.tag, {})) for t in STARTER_APPLIANCE_TYPES), BROAN_BKSH130, HEAT_PUMP_DRYER,
                   *kitchen_types.KITCHEN_APPLIANCE_TYPES)

# R403.5.2 at 2,758 sf and 4 bedrooms: 0.02 x 2,758 + 15 x 5 = 130.2 cfm (notes §7). The
# B130E65RT gives 119 at 0.4 in., so the next size: the B160E75RT, 133 cfm at 0.4 in.
_B160 = ("Broan AI-series brochure, B160E75RS/RT column: "
         "https://broan-nutone.com/getmedia/d3837513-9545-406d-b814-855f5089ab64/BROAN-AI-Series.pdf; "
         "product page https://broan-nutone.com/en-us/product/freshairsystems/b160e75rt")
ERV = EquipmentType(
    tag="EQ-T-BROAN-B160E75RT", name="Broan B160E75RT ERV, 133 cfm at 0.4 in. w.g., 6 in. top",
    footprint=(inch(21.0625), inch(16.125)), height=inch(21.5), plan_symbol="erv",
    fan_curve=((0.2, 140.0), (0.4, 133.0)), ventilation_cfm=133.0,
    # The -13 F figure (66 cfm), not the 32 F 75%.
    sensible_recovery_effectiveness=0.63, utilization_connection="cord_and_plug",
    ports=(ServicePort(tag="power", service=Service.POWER_120, position=(ft(0), ft(0), ft(0))),
           *(ServicePort(tag=tag, service=service, position=(ft(0), ft(0), inch(21.5)),
                         connection_size=inch(6), direction=(0, 0, 1),
                         notes="Schematic station; the sheet names the top face, not the point.")
             for tag, service in (("supply", Service.SUPPLY_AIR), ("return", Service.RETURN_AIR),
                                  ("outdoor", Service.OUTDOOR_AIR),
                                  ("exhaust", Service.EXHAUST_AIR)))),
    source=("Broan B160E75RT: 140 cfm at 0.2 in. w.g., 133 at 0.4 (the only two published "
            "stations); SRE 75% at 32 F (65 cfm), 63% at -13 F (66 cfm); 6 in. round top ports; "
            "21 1/2 H x 21 W x 16 1/8 D in.; HVI certified; 120 V, 2.4 A, 163 W, 37 lb (spec "
            "sheet Feb 2025, broan-nutone.com/getmedia/514709ca-fbe8-40d1-9f2b-546bbd33b698/"
            "Spec_Sheet_B160E75RT_B160E75RS_1.pdf). " + _B160),
)

# Rheem ProTerra PROPH65 T2 RH400-SO (notes/p0_reads.md §10). Heights other than A and the
# top connections are UNREAD (the sheet's letter key is in the drawing), so the condensate
# and T&P stations are scaled, not published.
_RHEEM_HP = ("Rheem HP-400-SO spec sheet (2024-07): https://media.rheem.com/blobazrheem/wp-content/"
             "uploads/sites/36/2024/07/HP-400-SO-RHEEM-GenV-with-Shut-Off_0718.pdf; Use & Care "
             "AP23657 Rev 04")
HPWH = EquipmentType(
    tag="EQ-T-RHEEM-PROPH65", name="Rheem ProTerra PROPH65 65 gal heat pump water heater, 240 V",
    footprint=(inch(24.25), inch(24.25)), height=inch(64.1875), plan_symbol="water-heater",
    fuel="electric", storage_gallons=59.0, utilization_connection="fastened",
    needs=frozenset({Service.POWER_240, Service.WATER_COLD, Service.WATER_HOT, Service.DRAIN}),
    ports=(ServicePort(tag="cold", service=Service.WATER_COLD,
                       position=(inch(4), ft(0), inch(64.1875)), connection_size=inch(0.75),
                       direction=(0, 0, 1), certainty=PortCertainty.EXACT,
                       notes="3/4 in. NPT top inlet; height A published, plan offset scaled."),
           ServicePort(tag="hot", service=Service.WATER_HOT,
                       position=(inch(-4), ft(0), inch(64.1875)), connection_size=inch(0.75),
                       direction=(0, 0, 1), certainty=PortCertainty.EXACT,
                       notes="3/4 in. NPT top outlet; height A published, plan offset scaled."),
           ServicePort(tag="condensate", service=Service.DRAIN,
                       position=(ft(0), inch(-12), inch(49)), connection_size=inch(0.75),
                       direction=(0, -1, 0),
                       notes="3/4 in. NPT female primary; height read as C 49 in. (UNREAD key)."),
           ServicePort(tag="relief", service=Service.DRAIN,
                       position=(inch(9.9), inch(4), inch(53.5)), connection_size=inch(0.75),
                       direction=(1, 0, 0), notes="Factory T&P; station scaled, confirm on delivery."),
           ServicePort(tag="power", service=Service.POWER_240, position=(ft(0), ft(0), inch(60)))),
    source=("Rheem PROPH65 T2 RH400-SO: 65 gal (59 rated), FHR 76.6 gal, 27 gph, UEF 4.05, "
            "4,200 Btu/h compressor, 4.5 kW elements, 208-240 V 30 A breaker (max 21 A); "
            "64 3/16 x 24 1/4 in., 245 lb empty; 0 in. sides/rear, 6 in. top; >= 700 ft3 room "
            "unducted (450 ft3 at reduced efficiency). " + _RHEEM_HP),
)

# The drawn body of a 2 in. PVC sidewall pipe end (coupling plus screen). Geometry only:
# every clearance it is graded by is its appliance's ``vent_terminal_limits``.
PVC_TERMINAL = EquipmentType(
    tag="EQ-T-PVC-TERMINAL-2", name="2 in. PVC sidewall vent terminal",
    footprint=(inch(3), inch(4)), height=inch(3), plan_symbol="register",
    source="Drawn envelope of a 2 in. Sch 40 PVC coupling with screen; no rating.",
    kind=EquipmentKind.VENT_TERMINAL)

# The furnace's side-return box (filter rack): the return trunk drops into its top, the ERV's
# fresh air into its top beside it, and a 16 x 8 neck feeds the blower compartment.
RETURN_BOX = EquipmentType(
    tag="EQ-T-RETURN-BOX", name="Side-return plenum with filter rack, 16 x 26 x 22 in.",
    footprint=(inch(16), inch(26)), height=inch(22), plan_symbol="furnace",
    ports=(ServicePort(tag="return", service=Service.RETURN_AIR, position=(ft(0), ft(0), inch(22))),
           ServicePort(tag="fresh", service=Service.SUPPLY_AIR, position=(ft(0), ft(0), inch(22))),
           ServicePort(tag="neck", service=Service.RETURN_AIR, position=(ft(0), ft(0), inch(11)))),
    source="Shop-made galvanized return box with a 1 in. filter slot, mastic-sealed.",
    kind=EquipmentKind.MIXING_BOX)



def _hood(tag: str, name: str, service: Service | None, collar_in: float,
          source: str) -> EquipmentType:
    """A wall hood or cap on the siding: the drawn box the duct end lands in, one collar
    (``duct_ports=1``) for the port census. The dryer's (no ``Service`` spells dryer
    exhaust) states no service port: its run stops on the siding face, under the cap."""
    ports = () if service is None else (
        ServicePort(tag="duct", service=service, position=(ft(0), ft(0), inch(5))),)
    return EquipmentType(
        tag=tag, name=name, footprint=(inch(10), inch(10)), height=inch(10),
        plan_symbol="register", ports=ports, duct_ports=1, port_diameter=inch(collar_in),
        source=source)


# Every outdoor duct end lands in one of these (M1501.1, M1503.1).
HOOD_TYPES = (
    _hood("EQ-T-HOOD-INTAKE", "Wall intake hood, 1/4 in. screen, no damper",
          Service.OUTDOOR_AIR, 6, "Stock galvanized or PVC intake hood, 6 in. collar; house standard."),
    _hood("EQ-T-HOOD-EXHAUST", "Wall exhaust cap with gravity damper",
          Service.EXHAUST_AIR, 6, "Stock wall cap with backdraft damper, 4-7 in. collar; house standard."),
)

# The ERV's fresh-air plenum: the library's fabricated 6-port box (4 in. collars by count).
ERV_MANIFOLD = next(t for t in ALL_VENTILATION_EQUIPMENT_TYPES if t.tag == "EQ-T-ERV-MANIFOLD-6")
_DROPPED = {RHEEM_XG40T06PV40UO.tag, "EQ-T-BROAN-B130E65RT"}
EQUIPMENT_TYPES = (*(t for t in GAS_EQUIPMENT_TYPES if t.tag not in _DROPPED), ERV, HPWH,
                   PVC_TERMINAL, RETURN_BOX, ERV_MANIFOLD, *HOOD_TYPES)


def _air(tag: str, service: Service) -> ServicePort:
    return ServicePort(tag=tag, service=service, position=(ft(0), ft(0), ft(0)))


# Air terminals (P6b). Every supply branch is 3 1/4 x 10 stack duct, so one boot fits all:
# a floor register over a straight boot, or a sidewall stack head. Grille losses are the
# K 5 planning allowance (no curve published for a stamped boot).
_GRILLE_PA = ((10.0, 1.0), (20.0, 4.0), (30.0, 9.0))
_STOCK = ("Stock stamped-steel register and boot, any maker; face and neck sizes are the "
          "nominal catalogue sizes, depths the usual boot depths (not one maker's submittal).")
AIR_TERMINAL_TYPES = (
    RegisterType(tag="REG-T-SUP-FLOOR-4X10", name="4 x 10 floor supply register on a straight 3 1/4 x 10 boot",
                 face_opening=(inch(10), inch(4)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(5.75)), height=inch(1), plan_symbol="register",
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(4),
                                   depth=inch(4), part="4x10 straight boot on 3 1/4 x 10 stack"),
                 source=_STOCK, ports=(_air("supply", Service.SUPPLY_AIR),)),
    RegisterType(tag="REG-T-SUP-WALL-10X6-STACK", name="10 x 6 sidewall supply register on a stack head",
                 face_opening=(inch(10), inch(6)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(1)), height=inch(7.75), plan_symbol="register",
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(6),
                                   depth=inch(3.25), part="3 1/4 x 10 stack head",
                                   entry="bottom"),
                 source=_STOCK, ports=(_air("supply", Service.SUPPLY_AIR),)),
    # The basement's: a ceiling boot on the end of an exposed branch.
    RegisterType(tag="REG-T-SUP-CEIL-10X4", name="10 x 4 ceiling supply register on a 90 boot, 3 1/4 x 10 end entry",
                 face_opening=(inch(10), inch(4)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(5.75)), height=inch(1), plan_symbol="register",
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(4),
                                   depth=inch(3.5), part="10x4 90 ceiling boot on 3 1/4 x 10 duct"),
                 source=_STOCK, ports=(_air("supply", Service.SUPPLY_AIR),)),
    RegisterType(tag="REG-T-SUP-WALL-10X6", name="10 x 6 sidewall supply register on a straight boot",
                 face_opening=(inch(10), inch(6)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(1)), height=inch(7.75), plan_symbol="register",
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(6),
                                   depth=inch(2), part="10x6 boot on 3 1/4 x 10 duct"),
                 source=_STOCK, ports=(_air("supply", Service.SUPPLY_AIR),)),
    RegisterType(tag="REG-T-RET-FLOOR-6X30", name="6 x 30 floor return grille over a 16 x 8 drop",
                 face_opening=(inch(30), inch(6)), face_style="rectangular_grille",
                 footprint=(inch(31.75), inch(7.75)), height=inch(1), plan_symbol="register",
                 needs=frozenset({Service.RETURN_AIR}),
                 neck=TerminalNeck(section="rectangular", width=inch(30), height=inch(6),
                                   depth=inch(4), part="6x30 return boot to 16 x 8"),
                 source=_STOCK, ports=(_air("return", Service.RETURN_AIR),)),
    RegisterType(tag="REG-T-ERV-EXH-FLOOR-4X10", name="ERV stale-air floor grille, 4 x 10, on a 6 in. boot",
                 face_opening=(inch(10), inch(4)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(5.75)), height=inch(1), plan_symbol="register",
                 needs=frozenset({Service.RETURN_AIR}), ventilation_terminal=True,
                 static_loss_pa_at_cfm=_GRILLE_PA,
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(4),
                                   depth=inch(4), part="4x10x6 straight floor boot"),
                 source=_STOCK, ports=(_air("return", Service.RETURN_AIR),)),
    RegisterType(tag="REG-T-ERV-EXH-FLOOR-2X10", name="ERV stale-air floor grille, 2 1/4 x 10, on a 4 in. boot",
                 face_opening=(inch(10), inch(2.25)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(4)), height=inch(1), plan_symbol="register",
                 needs=frozenset({Service.RETURN_AIR}), ventilation_terminal=True,
                 static_loss_pa_at_cfm=_GRILLE_PA,
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(2.25),
                                   depth=inch(4), part="2 1/4x10x4 straight floor boot"),
                 source=_STOCK, ports=(_air("return", Service.RETURN_AIR),)),
)
# Returns, ERV grilles and the passive transfers of the two-storey re-route.
RETURN_AND_ERV_TYPES = (
    RegisterType(tag="REG-T-RET-WALL-10X6-STACK", name="10 x 6 sidewall return grille on a stack head",
                 face_opening=(inch(10), inch(6)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(1)), height=inch(7.75), plan_symbol="register",
                 needs=frozenset({Service.RETURN_AIR}),
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(6),
                                   depth=inch(3.25), part="3 1/4 x 10 stack head",
                                   entry="bottom"),
                 source=_STOCK, ports=(_air("return", Service.RETURN_AIR),)),
    RegisterType(tag="REG-T-RET-FLOOR-6X10", name="6 x 10 floor return grille on a 10 x 6 drop",
                 face_opening=(inch(10), inch(6)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(7.75)), height=inch(1), plan_symbol="register",
                 needs=frozenset({Service.RETURN_AIR}),
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(6),
                                   depth=inch(4), part="6x10 return boot"),
                 source=_STOCK, ports=(_air("return", Service.RETURN_AIR),)),
    RegisterType(tag="REG-T-ERV-SUP-FLOOR-2X10", name="ERV fresh-air floor diffuser, 2 1/4 x 10, on a 4 in. boot",
                 face_opening=(inch(10), inch(2.25)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(4)), height=inch(1), plan_symbol="register",
                 ventilation_terminal=True, static_loss_pa_at_cfm=_GRILLE_PA,
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(2.25),
                                   depth=inch(4), part="2 1/4x10x4 straight floor boot"),
                 source=_STOCK, ports=(_air("supply", Service.SUPPLY_AIR),)),
    # The primary's fresh air, in the 416-432 bay of the 12" strip north of BM-FLUSH, where a
    # 10" boot would cross a joist.
    RegisterType(tag="REG-T-ERV-SUP-FLOOR-4X4", name="ERV fresh-air floor diffuser, 4 x 4, on a 4 in. round boot",
                 face_style="rectangular_grille", face_opening=(inch(4), inch(4)),
                 footprint=(inch(6), inch(6)), height=inch(1), plan_symbol="register",
                 ventilation_terminal=True, static_loss_pa_at_cfm=_GRILLE_PA,
                 neck=TerminalNeck(section="round", width=inch(4), height=inch(4),
                                   depth=inch(4), part="4 in. round straight floor boot"),
                 source=_STOCK, ports=(_air("supply", Service.SUPPLY_AIR),)),
    RegisterType(tag="REG-T-ERV-EXH-WALL-2X10", name="ERV stale-air wall grille, 2 1/4 x 10, on a 4 in. boot",
                 face_opening=(inch(10), inch(2.25)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(1)), height=inch(4), plan_symbol="register",
                 needs=frozenset({Service.RETURN_AIR}), ventilation_terminal=True,
                 static_loss_pa_at_cfm=_GRILLE_PA,
                 neck=TerminalNeck(section="rectangular", width=inch(10), height=inch(2.25),
                                   depth=inch(3.5), part="2 1/4x10x4 wall boot"),
                 source=_STOCK, ports=(_air("return", Service.RETURN_AIR),)),
    # An offset (baffled) pair: high on the closed room's face, low on the hall's, one stud
    # bay apart, so no line of sight. ~48 in2 free per 10 x 8 face (60% of gross).
    # The 3 in. round ERV stacks in the 2x4 partitions end in a 6 x 2 1/4 sidewall grille.
    RegisterType(tag="REG-T-ERV-SUP-WALL-3-STACK", name="ERV fresh-air wall grille, 6 x 2 1/4, on a 3 in. stack",
                 face_opening=(inch(6), inch(2.25)), face_style="rectangular_grille",
                 footprint=(inch(7.75), inch(1)), height=inch(4), plan_symbol="register",
                 ventilation_terminal=True, static_loss_pa_at_cfm=_GRILLE_PA,
                 neck=TerminalNeck(section="rectangular", width=inch(6), height=inch(2.25),
                                   depth=inch(3.25), part="3 in. round to 6 x 2 1/4 stack head",
                                   entry="bottom"),
                 source=_STOCK, ports=(_air("supply", Service.SUPPLY_AIR),)),
    RegisterType(tag="REG-T-ERV-EXH-WALL-3-STACK", name="ERV stale-air wall grille, 6 x 2 1/4, on a 3 in. stack",
                 face_opening=(inch(6), inch(2.25)), face_style="rectangular_grille",
                 footprint=(inch(7.75), inch(1)), height=inch(4), plan_symbol="register",
                 needs=frozenset({Service.RETURN_AIR}), ventilation_terminal=True,
                 static_loss_pa_at_cfm=_GRILLE_PA,
                 neck=TerminalNeck(section="rectangular", width=inch(6), height=inch(2.25),
                                   depth=inch(3.25), part="3 in. round to 6 x 2 1/4 stack head",
                                   entry="bottom"),
                 source=_STOCK, ports=(_air("return", Service.RETURN_AIR),)),
    RegisterType(tag="REG-T-TRANSFER-10X8", name="10 x 8 transfer grille, half of an offset pair",
                 face_opening=(inch(10), inch(8)), face_style="rectangular_grille",
                 footprint=(inch(11.75), inch(1)), height=inch(9.75), plan_symbol="register",
                 needs=frozenset(), source=_STOCK),
)
REGISTER_TYPES = (PANASONIC_FV_0511VQ1, *AIR_TERMINAL_TYPES, *RETURN_AND_ERV_TYPES)

# The outdoor unit's pad: 4" unreinforced exterior concrete on 4" of stone, 2" proud of
# grade. Poured from the one exterior mix (SALTED_EXTERIOR_MIX: F3/S0/W1/C2, 5,000 psi) so it
# is no separate order; F2 (wet, freeze-thaw, no deicer) would do with 4,500.
HP_PAD = Assembly(
    tag="HP_PAD_ON_GRADE",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(4.0),
              function=LayerFunction.STRUCTURE,
              concrete=SALTED_EXTERIOR_MIX),
        Layer(name="capillary-break", material_ref="capillary-break-stone", thickness=inch(4.0),
              function=LayerFunction.SHEATHING),
    ),
    source="Starter heat-pump pad: the stoop and walk mix, F3/S0/W1/C2, 5,000 psi; no reinforcement.")

# The outdoor unit's 18 in. ground stand: four 2 in. legs on the pad, one under each corner
# (DiversiTech QSTD3000 adjustable stand; snow and defrost-drain clearance).
HP_STAND_PRODUCT = Product(
    tag="PROD-HP-STAND-QSTD3000", brand="DiversiTech (Quick-Sling)", model="QSTD3000",
    name="Steel mechanical equipment stand, 18 in.", rated_load_lb=500,
    source="Drawing FL-22415.3 R1 sheet 3 of 23 (Florida Product Approval FL22415), for "
           "QSTD3000/3001: \"MAX. WEIGHT OF CONDENSER EQUIPMENT SUPPORTED ON ANY INDIVIDUAL "
           "STAND IS 500 LBS.\" Steel per the FL22415.3 evaluation report (2024-04-29). The "
           "sheet's anchorage (16 corrosion-resistant anchor points, 4 per foot, each rated "
           "900 lb tension and 100 lb shear, with an engineer's supporting calculations) is for "
           "180 mph wind on a roof or curb; it is not checked here. Read 2026-12-25.",
    url="https://floridabuilding.org/upload/PR_Instl_Docs/"
        "FL22415_R1_II_FL-22415.3-MiniSplit-AND-QuickStand.PDF")
HP_STAND = Assembly(
    tag="HP_STAND_18",
    layers=(Layer(name="hp-stand", material_ref="galvanized-steel", thickness=inch(2.0),
                  function=LayerFunction.STRUCTURE),),
    source="Starter heat-pump ground stand: 18 in. legs, 2 in. square, anchored to SL-M-HP-PAD.")
