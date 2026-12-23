# haus: editable
# The service and its grounding (NEC 230, 250; decision #123). Elevations are ABSOLUTE
# (project frame); grade is -2'-0".
#
# The 200 A meter-main on the south wall is the service disconnect (2026 NEC 230.70(A)(1):
# outdoors), so ED-PANEL in the basement is a feeder panel with its neutral isolated, and
# its plug-on SPD (CKT-SPD) answers both 215.18 and 230.67(B) Ex. Electrodes: a #4 bar in
# FT-B-S (250.52(A)(3); tie and stub before the pour) and two rods 6' apart (250.53).

from typehaus import (
    BondingConductor,
    DeviceKind,
    ElectricalDevice,
    GroundingElectrode,
    GroundingStandard,
    Mount,
    MountKind,
    ServiceEntrance,
    deg,
    ft,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment

SERVICE_DEVICES = [
    # Glass about 5' above grade; east of WIN-105, over the lateral at x=28'-6".
    ElectricalDevice(uid="WK79DWKCXF", tag="ED-M-METER", kind=DeviceKind.METER, type_ref="ED-T-METER-200",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(24)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101E", face="right", distance_from_start=inch(96),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="K2CZRMGWC7", tag="ED-M-IBT", kind=DeviceKind.JUNCTION_BOX, type_ref="ED-T-IBT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(12)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101E", face="right", distance_from_start=inch(116),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # 4/0 Al SER to ED-PANEL (Table 310.12, 200 A); the main bonding jumper is in the meter-main.
    ServiceEntrance(uid="YFNGZE3FGF", tag="SE-SERVICE", service_ref="ED-M-METER", disconnect_conductors=("4/0",),
                    disconnect_material="al", main_bonding_jumper_ref="ED-M-METER",
                    neutral_isolated_refs=("ED-PANEL",)),
    BondingConductor(uid="09EDCXPQCY", tag="BC-GEC-ROD", role="gec", from_ref="ED-M-METER", to_ref="GE-ROD-1",
                     size="6"),
    # 250.66(B): #4 is the cap for a concrete-encased electrode.
    BondingConductor(uid="B5YN8J0YH6", tag="BC-GEC-CEE", role="gec", from_ref="ED-M-METER", to_ref="GE-CEE",
                     size="4"),
    BondingConductor(uid="58B1496Q9W", tag="BC-IBT", role="ibt", from_ref="ED-M-IBT", to_ref="ED-M-METER",
                     size="6"),
]

GROUNDING = [
    GroundingStandard(uid="DSPF034750", tag="GND-STANDARD", rod_product_ref="GND-ROD-58X8",
                      rod_diameter=inch(0.625), rod_length=ft(8),
                      rod_clamp_product_ref="GND-ACORN-58",
                      encased_clamp_product_ref="GND-UFER-CLAMP", ibt_product_ref="GND-IBT",
                      min_rod_spacing=ft(6)),
    # Stubbed up through the slab off FT-B-S's bar, west of ED-PANEL's working space.
    GroundingElectrode(uid="9C6YH4Z5ZX", tag="GE-CEE", kind="concrete_encased", position=pt(inch(345), inch(11)),
                       top_elevation=inch(-96), host_ref="FT-B-S",
                       description="Concrete-encased electrode stub, inside face of W-B-S"),
    # 3' off the south wall, 6' apart, between the house and the power lateral; tops 6" below grade.
    GroundingElectrode(uid="8HN3NQ18BX", tag="GE-ROD-1", kind="rod", position=pt(ft(36), ft(-3)),
                       top_elevation=inch(-30)),
    GroundingElectrode(uid="QMHVFNET2V", tag="GE-ROD-2", kind="rod", position=pt(ft(42), ft(-3)),
                       top_elevation=inch(-30)),
    BondingConductor(uid="X0GG7KVVN1", tag="BC-ROD-JUMPER", role="gec", from_ref="GE-ROD-1", to_ref="GE-ROD-2",
                     size="6"),
    # 250.104(A): #4 Cu (Table 250.102(C)(1), 4/0 Al). The service and trunks are PEX, so the
    # only metal water piping is the heater's copper pair: clamp the cold, jumper the hot.
    BondingConductor(uid="T83RTAPTFJ", tag="BC-WATER", role="water_bond", from_ref="GE-CEE", to_ref="PR-B-CW-WH",
                     size="4"),
    BondingConductor(uid="DTHA5AEJPG", tag="BC-WATER-JUMPER", role="water_bond", from_ref="PR-B-CW-WH", to_ref="PR-B-HW-WH",
                     size="4"),
    # 250.104(B) and NFPA 54 7.13: the gas piping's bond, on the rigid pipe at the furnace.
    BondingConductor(uid="FCPTAH6488", tag="BC-GAS", role="bonding_jumper", from_ref="GE-CEE",
                     to_ref="EQ-B-FURNACE", size="6"),
]
