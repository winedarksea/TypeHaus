> # ⛔ SUPERSEDED 2026-12-26
>
> **Heat pump 3 is removed**, with its pad, stand, disconnect and line set. Heat pump 2 took its place on
> the backup panel (`../backup_power.md` §5) and a boot dryer warms the mudroom (`../mudroom_heat.md`).

# HP3 north-west relocation — 2026-09-10

`EQ-M-HP3-OD`, `SL-M-HP3PAD`, its four stand legs/anchors and `ED-M-HP3-DISC`
now occupy the open north yard west of the connector. Cabinet x=0..34 3/8 inches;
its rear stands 12 inches north of the house cladding. The fan faces north. Its
20-inch height above nominal grade is unchanged, and defrost drains to gravel away
from the entry and disconnect working area. Do not route defrost water to the tiers.

Clearance basis: Gree Sapphire R32 service manual, installation-space diagram, and
[manufacturer FAQ](https://www.greecomfort.com/faqs/). Reserve 12 inches at the rear,
24 inches each side/above, and 80 inches in the discharge direction. The cabinet is
outside the west garage roof edge; the west screen begins east of x=6 feet. Maintain
snow clearance around the stand and keep the north discharge yard unobstructed.

The disconnect at x=4 feet 4 inches provides the reserved 30-inch-wide working strip
between pad and screen. Its handle is 6 feet 4 inches above nominal grade; final mounting
height must be checked against the actual device handle and finished ground.

The indoor head and backup circuit `CKT-HP3` are retained. The lineset is modelled as
`PR-M-RFG-HP3-STAIR` (plan/mep_linesets.py; lengths in heat_pump_ground_pad.md). It leaves the west-end
valves, drops below the cabinet's base (so the 12 inch rear clearance stays open), runs east
along the wall and enters through the floor rim at x=5 feet 6 inches, west of the screen.
From there it is in the main floor, shows for about a foot on the stair well's north edge
above the kitchen drain, and rises in the wall to the head (2026-12-14; it ran above the
entry door until then). Verify actual developed length, permitted lift, line sizes and extra
charge against the selected unit installation manual before procurement. Price
the relocated disconnect whip explicitly.

Source: [Gree Sapphire R32 service manual](https://www.greecomfort.com/assets/our-products/sapphire-r32/documents/sapphire-r32-service-manual-a.pdf).
