# haus: editable
# Catlin MEP — the hot-water header (owner, 2026-11-03; notes/water_service.md §6).
#
# PR-B-HW-TRUNK (1" copper) runs heater -> header. Eight hot room branches are 1/2" PEX-A
# lines, each off its own ProPEX outlet, so a tap waits on the trunk plus ONE 1/2" line.
# PR-B-HW-SBATH (5.25 WSFU) and PR-B-HW-SUITE (6.75, the studio rides on it) need 3/4" by
# `mep.pipe_sizing` and the outlets are 1/2", so those two tee off the trunk just upstream.
# `haus route houses/catlin --manifold EQ-B-HW-HEADER` proposes the eight together.
#
# Product: Uponor LF2821050, 1" copper branch manifold, eight 1/2" ProPEX LF brass outlets,
# 1" sweat supply (Uponor submittal "ProPEX (type L) copper branch manifolds", read
# 2026-11-04). Sold by SupplyHouse; Uponor's sheet says made to order.
#
# Product frame: body along x, closed end -x, sweat inlet +x, outlets hung DOWN so the
# branches leave at 83 1/2".
# A = 14.675" long, body H = 1.256" OD, G = 2.479" over the outlet tips, D = 1.5" pitch. The
# first outlet sits B + C = 1.626" in from the inlet end (the sheet's letters, off its drawing).

from typehaus import (
    Equipment,
    EquipmentKind,
    EquipmentType,
    Mount,
    MountKind,
    PortCertainty,
    Service,
    ServicePort,
    deg,
    inch,
    pt,
)

EQUIPMENT_TYPES_HEADER = (
    EquipmentType(tag="EQ-T-HW-HEADER-8",
                  name="Hot-water header, Uponor LF2821050 1in copper branch manifold, 8 x 1/2in ProPEX outlets",
                  footprint=(inch(14.675), inch(1.5)), height=inch(2.479),
                  source="Uponor submittal 'ProPEX (type L) copper branch manifolds' (read 2026-11-04): LF2821050, 1in copper, 1in sweat supply, eight 1/2in ProPEX LF brass outlets, A 14.675in, D 1.5in pitch, G 2.479in, H 1.256in, 1.4 lb; 80 psi at 200 F (ASTM F2023 DHW limit 140 F at 80 psi). SupplyHouse lists it as stock.",
                  ports=(ServicePort(tag="inlet", service=Service.WATER_HOT,
                                     position=(inch(7.3375), inch(0), inch(1.851)),
                                     connection_size=inch(1), direction=(1.0, 0.0, 0.0),
                                     certainty=PortCertainty.EXACT,
                                     notes="1in sweat supply, the +x end."),
                         ServicePort(tag="out-1", service=Service.WATER_HOT,
                                     position=(inch(5.7115), inch(0), inch(0)),
                                     connection_size=inch(0.5), direction=(0.0, 0.0, -1.0),
                                     certainty=PortCertainty.EXACT),
                         ServicePort(tag="out-2", service=Service.WATER_HOT,
                                     position=(inch(4.2115), inch(0), inch(0)),
                                     connection_size=inch(0.5), direction=(0.0, 0.0, -1.0),
                                     certainty=PortCertainty.EXACT),
                         ServicePort(tag="out-3", service=Service.WATER_HOT,
                                     position=(inch(2.7115), inch(0), inch(0)),
                                     connection_size=inch(0.5), direction=(0.0, 0.0, -1.0),
                                     certainty=PortCertainty.EXACT),
                         ServicePort(tag="out-4", service=Service.WATER_HOT,
                                     position=(inch(1.2115), inch(0), inch(0)),
                                     connection_size=inch(0.5), direction=(0.0, 0.0, -1.0),
                                     certainty=PortCertainty.EXACT),
                         ServicePort(tag="out-5", service=Service.WATER_HOT,
                                     position=(inch(-0.2885), inch(0), inch(0)),
                                     connection_size=inch(0.5), direction=(0.0, 0.0, -1.0),
                                     certainty=PortCertainty.EXACT),
                         ServicePort(tag="out-6", service=Service.WATER_HOT,
                                     position=(inch(-1.7885), inch(0), inch(0)),
                                     connection_size=inch(0.5), direction=(0.0, 0.0, -1.0),
                                     certainty=PortCertainty.EXACT),
                         ServicePort(tag="out-7", service=Service.WATER_HOT,
                                     position=(inch(-3.2885), inch(0), inch(0)),
                                     connection_size=inch(0.5), direction=(0.0, 0.0, -1.0),
                                     certainty=PortCertainty.EXACT),
                         ServicePort(tag="out-8", service=Service.WATER_HOT,
                                     position=(inch(-4.7885), inch(0), inch(0)),
                                     connection_size=inch(0.5), direction=(0.0, 0.0, -1.0),
                                     certainty=PortCertainty.EXACT))),
)

# ** ON W-B-HALL-W'S WORKSHOP FACE, NORTH END, SINCE 2026-12-21 ** (was x=13'-4"; the wall
# moved to x=10'-0"). Body on x=9'-5", 3 3/4" off the wall, inlet NORTH toward the trunk
# (11.8 ft from the tap), in D-B-SHOP's leaf-free strip; tips at 82.9".
# Copper from the tap: UPC 604.13's 18" holds.
# Each branch drops 2 5/8" to 81 1/2" and turns (a bend support at each). Outlets are
# assigned north to south so no two lanes cross: out-1 BATH, out-2 BATH1, out-3 WASH,
# out-4 BATH2, out-5 BATH2-SH, out-6 KITCH, out-7 FILLER, out-8 SAUNA. KITCH, SAUNA and
# WASH rise behind the header to 103" in the joist webs; the others go west under the drains.
# Lanes drawn by hand and graded by `haus check` (0 FAIL).
EQUIPMENT_HEADER = [
    Equipment(uid="GVKJA0755W", tag="EQ-B-HW-HEADER", kind=EquipmentKind.WATER_MANIFOLD,
              position=pt(inch(113), inch(206.1)), rotation=deg(90),
              footprint=(inch(14.675), inch(1.5)), room="RM-B-WORKSHOP",
              type_ref="EQ-T-HW-HEADER-8",
              mount=Mount(kind=MountKind.CEILING, elevation=inch(84.149)),
              install_parts=("Uponor A5110500 1/2in metal bend support",
                             "Uponor A5110500 1/2in metal bend support",
                             "Uponor A5110500 1/2in metal bend support",
                             "Uponor A5110500 1/2in metal bend support",
                             "Uponor A5110500 1/2in metal bend support",
                             "Uponor A5110500 1/2in metal bend support",
                             "Uponor A5110500 1/2in metal bend support",
                             "Uponor A5110500 1/2in metal bend support")),
]
