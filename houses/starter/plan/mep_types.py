"""Starter mechanical and plumbing types (P6, decision #165).

NOT ``# haus: editable``: type rows and ``model_copy``, which that dialect has no room for.
The placements are in the editable ``plan/mep_equipment.py`` and ``plan/placeables.py``.
"""

from __future__ import annotations

from typehaus import (
                      Assembly,
                      ConcreteSpec,
                      EquipmentType,
                      Layer,
                      LayerFunction,
                      RegisterType,
                      Service,
                      ServicePort,
                      ShowerEnclosure,
                      TerminalNeck,
                      ft,
                      inch,
)
from typehaus.library import STARTER_APPLIANCE_TYPES, STARTER_FIXTURE_TYPES
from typehaus.library.hvac_gas import (
                      BROAN_B130E65RT,
                      BROAN_BUEZ330SS,
                      GAS_EQUIPMENT_TYPES,
                      PANASONIC_FV_0511VQ1,
)

# Both tubs take a curtain: no swing, so MN 4714.0408's door rule is N/A, not graded.
_CURTAIN = ShowerEnclosure(kind="curtain", entry_edge="-y", clear_opening=inch(57))
# The sink and dishwasher are the kitchen's hot outlets (2012 IECC R403.4.2 item 3).
_KITCHEN = {"FX-KITCHEN-SINK-33", "APPL-DISHWASHER"}
FIXTURE_TYPES = tuple(
    t.model_copy(update={"shower_enclosure": _CURTAIN}) if t.tag == "FX-TUBSHOWER-60"
    else t.model_copy(update={"kitchen_outlet": True}) if t.tag in _KITCHEN else t
    for t in STARTER_FIXTURE_TYPES)

APPLIANCE_TYPES = (*(t.model_copy(update={"kitchen_outlet": True}) if t.tag in _KITCHEN else t
                     for t in STARTER_APPLIANCE_TYPES), BROAN_BUEZ330SS)

# The house's design: R403.5.2 at 2,748 sf and 3 bedrooms is 0.02 x 2,748 + 15 x 4 = 115 cfm
# total; the ERV runs it continuously, under the Broan's 119 cfm at 0.4 in. w.g.
ERV = BROAN_B130E65RT.model_copy(update={"ventilation_cfm": 115.0})

# The drawn body of a 2 in. PVC sidewall pipe end (coupling plus screen). Geometry only:
# every clearance it is graded by is its appliance's ``vent_terminal_limits``.
PVC_TERMINAL = EquipmentType(
    tag="EQ-T-PVC-TERMINAL-2", name="2 in. PVC sidewall vent terminal",
    footprint=(inch(3), inch(4)), height=inch(3), plan_symbol="register",
    source="Drawn envelope of a 2 in. Sch 40 PVC coupling with screen; no rating.")

# The furnace's side-return box (filter rack): the return trunk drops into its top, the ERV's
# fresh air into its top beside it, and a 16 x 8 neck feeds the blower compartment.
RETURN_BOX = EquipmentType(
    tag="EQ-T-RETURN-BOX", name="Side-return plenum with filter rack, 16 x 26 x 22 in.",
    footprint=(inch(16), inch(26)), height=inch(22), plan_symbol="furnace",
    ports=(ServicePort(tag="return", service=Service.RETURN_AIR, position=(ft(0), ft(0), inch(22))),
           ServicePort(tag="fresh", service=Service.SUPPLY_AIR, position=(ft(0), ft(0), inch(22))),
           ServicePort(tag="neck", service=Service.RETURN_AIR, position=(ft(0), ft(0), inch(11)))),
    source="Shop-made galvanized return box with a 1 in. filter slot, mastic-sealed.")



def _hood(tag: str, name: str, service: Service | None, source: str) -> EquipmentType:
    """A wall hood or cap on the siding: the drawn box the duct end lands in. A cap is
    no manifold, so no ``duct_ports``. The dryer's (no ``Service`` spells dryer exhaust)
    states no port: its run stops on the siding face, under the cap."""
    ports = () if service is None else (
        ServicePort(tag="duct", service=service, position=(ft(0), ft(0), inch(5))),)
    return EquipmentType(
        tag=tag, name=name, footprint=(inch(10), inch(10)), height=inch(10),
        plan_symbol="register", ports=ports, source=source)


# Every outdoor duct end lands in one of these (M1501.1, M1502.3, M1503.1).
HOOD_TYPES = (
    _hood("EQ-T-HOOD-INTAKE", "Wall intake hood, 1/4 in. screen, no damper",
          Service.OUTDOOR_AIR, "Stock galvanized or PVC intake hood, 6 in. collar; house standard."),
    _hood("EQ-T-HOOD-EXHAUST", "Wall exhaust cap with gravity damper",
          Service.EXHAUST_AIR, "Stock wall cap with backdraft damper, 4-7 in. collar; house standard."),
    _hood("EQ-T-HOOD-DRYER", "Dryer wall cap with damper, no screen (M1502.3)",
          None, "Stock 4 in. dryer cap, backdraft damper, no screen; house standard."),
)

EQUIPMENT_TYPES = (*(t for t in GAS_EQUIPMENT_TYPES if t.tag != ERV.tag), ERV, PVC_TERMINAL,
                   RETURN_BOX, *HOOD_TYPES)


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
REGISTER_TYPES = (PANASONIC_FV_0511VQ1, *AIR_TERMINAL_TYPES)

# The outdoor unit's pad: 4" unreinforced exterior concrete on 4" of stone, 2" proud of
# grade. ACI 318 exposure F2 (wet, freeze-thaw, no deicer), S0, W1, C0 (no steel): 4,500 psi,
# w/cm 0.45, 6% air; above IRC Table R402.2's 3,500 psi for severe weathering.
HP_PAD = Assembly(
    tag="HP_PAD_ON_GRADE",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(4.0),
              function=LayerFunction.STRUCTURE,
              concrete=ConcreteSpec(fc_psi=4500.0, w_cm_max=0.45, air_content_pct=6.0,
                                    air_tolerance_pct=1.5, exposure_f="F2", exposure_s="S0",
                                    exposure_w="W1", exposure_c="C0")),
        Layer(name="capillary-break", material_ref="capillary-break-stone", thickness=inch(4.0),
              function=LayerFunction.SHEATHING),
    ),
    source="Starter heat-pump pad: ACI 318 F2/S0/W1/C0, 4,500 psi; no reinforcement.")
