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
                      ShowerEnclosure,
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
FIXTURE_TYPES = tuple(
    t.model_copy(update={"shower_enclosure": _CURTAIN}) if t.tag == "FX-TUBSHOWER-60" else t
    for t in STARTER_FIXTURE_TYPES)

APPLIANCE_TYPES = (*STARTER_APPLIANCE_TYPES, BROAN_BUEZ330SS)

# The house's design: R403.5.2 at 2,748 sf and 3 bedrooms is 0.02 x 2,748 + 15 x 4 = 115 cfm
# total; the ERV runs it continuously, under the Broan's 119 cfm at 0.4 in. w.g.
ERV = BROAN_B130E65RT.model_copy(update={"ventilation_cfm": 115.0})

# The drawn body of a 2 in. PVC sidewall pipe end (coupling plus screen). Geometry only:
# every clearance it is graded by is its appliance's ``vent_terminal_limits``.
PVC_TERMINAL = EquipmentType(
    tag="EQ-T-PVC-TERMINAL-2", name="2 in. PVC sidewall vent terminal",
    footprint=(inch(3), inch(4)), height=inch(3), plan_symbol="register",
    source="Drawn envelope of a 2 in. Sch 40 PVC coupling with screen; no rating.")

EQUIPMENT_TYPES = (*(t for t in GAS_EQUIPMENT_TYPES if t.tag != ERV.tag), ERV, PVC_TERMINAL)
REGISTER_TYPES = (PANASONIC_FV_0511VQ1,)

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
