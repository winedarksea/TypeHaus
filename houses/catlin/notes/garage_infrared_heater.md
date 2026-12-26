# Garage 1500 W infrared heater — 2026-11-06

The owner selected the **Dr Infrared Heater DR-238**, Home Depot 303985873, at **$110**.
Its black carbon radiant bar replaces the generic unit-heater box. The current
manufacturer manual (v250108) gives a 34.6x7.69x3.33in body. The shared
`infrared-heater` geometry draws the reflector, tube, guard, control end and paired
brackets, aimed 45 degrees down in a 34.6x14x8in installed envelope. The rear 6in is
an allowance for the supplied brackets, to be confirmed at installation.

`EQ-G-HEATER` keeps its factory cord and plugs directly into **ED-G-HEATER-RC**,
90in AFF beside the bar on the south wall (`W-G-S`), on dedicated **20 A GFCI CKT-GAR-HEAT**. No hardwiring or
extension cord. The branch remains 1500 VA; the bare receptacle adds no appliance
load. Keep the cable behind the reflector.

The room is an **insulated garage, occasional spot heat, not a heated room** (`RM-GARAGE`,
`conditioned=False`). 1,500 W is over the energy code's 1.0 W per square foot line, so whether
it counts as spot heat is a question for the building official (G-004).

It moved from the west wall to the south wall with the bench on 2026-12-26, so two cars fit.
The bench stands at x 22'-6" to 27'-6", at the head of the east bay.

The envelope is **94 5/8..102 5/8in AFF**, below a ceiling **118 1/2in** above the floor at
that wall (the floor rises 1/8in per foot away from the door). The manual asks for at least
94.5in to the floor and 15.8in to the ceiling, so there is only about 1/4in to choose from:
measure both before drilling. Leave 19.7in at adjacent walls
and 39.4in ahead of the radiant face, including people and combustible objects.
The workbench is more than 39.4in below the envelope. The manual excludes operation
where gasoline, paint or other flammable liquids are used or stored.

## Framer's layout

**BK-G-S-HEATER:** one **22.5in SPF 2x6**, fitted flush with the inside stud face,
fastened at both ends between `W-G-S` studs at x 24'-0" and 26'-0". Run: wall station
**216.75..239.25in** from the southwest corner. Elevation **76.75..82.25in above the wall
base** means about **95.9..101.4in AFF**, because the slab here is 19.1in below that base.

The current manual's mounting diagram has a **10.8in gap between inner holes**,
with each outer hole another **1.1in** outboard. Centred on the heater at station
228in, the four holes are **221.5, 222.6, 233.4 and 234.5in**, all at **98 5/8in AFF**.
All four land on this block. Confirm the supplied template before drilling; use
wood fasteners appropriate to the brackets and backing rather than masonry plugs.

`advisory.wall_fixing_support` checks each equipment fixing against emitted wood
on the mounting face. Removing the block fails all four fixings.
`advisory.wall_backing_bearing` checks its ends. These checks establish geometry;
fastener capacity is not calculated.

Sources: [manufacturer product](https://drheaterusa.com/products/dr-238),
[current manufacturer manual](https://cdn.shopify.com/s/files/1/0496/6601/files/DR-238_User_Manual_v250108.pdf),
[owner's Home Depot selection](https://www.homedepot.com/p/303985873).
