---
title: "Plant Room — permanent high-humidity design (RM-S-PLANT)"
applied_to:
  - room: RM-S-PLANT
  - assembly: PLANT_EXT_2X6_HUMID
  - assembly: PLANT_INT_2X6_BRG_HUMID
  - assembly: PLANT_INT_2X4_HUMID
  - transition: TR-CATLIN-PLANT-OPENING
  - transition: TR-CATLIN-PLANT-RIM
  - register: REG-S-XFER-PLANT-HI
  - register: REG-S-XFER-PLANT-LO
  - door: D-S-PLANT
  - equipment: EQ-S-PLANT-HEATER
tags:
  - building-science
  - vapour-control
  - humidity
  - ventilation
  - electrical
source:
  - plan/assemblies.py
  - plan/storeys/second.py
  - plan/storeys/main.py
  - plan/transitions.py
  - plan/mep_hvac.py
  - plan/mep_registers_second.py
  - plan/lighting_types.py
  - plan/mep_electrical.py
  - plan/electrical.py
  - plan/plant_room.py
  - plan/plant_room_types.py
  - plan/plant_liner_selection.py
  - plan/countertops.py
---

## Sheet notes

### General
- Room at 75 F / 70% RH; dew point 64.4 F.
- Liner, inside out: 1/2" PVC panel, 3/4" furring, membrane. Walls and ceiling.
- The membrane is the air and vapor barrier. Continuous on all six sides.
- Floor: SurePly + seamless sheet; 4" rubber base, silicone toe. No drain.
- Glazing: fixed units only, U-0.14, warm-edge spacer, thermally broken frame.
- No suspended ceiling. No roofing membrane under the vinyl.
- Sealed; vents to Study 2. 1500 W heater.
- Damp location throughout; wet location wherever misted or hosed.

### Keyed
- [K1] Liner trim laps the rubber base, sealed; weep kept open (K4).
- [K2 @ host#layer:humid-membrane:out] Membrane continuous wall to ceiling; seal each penetration.
- {opening_perimeter:*} [K3] Sloped pan over the stool, flashed to the membrane; drains to the room.
- [K4 @ host#layer:liner-furring] Keep the 3/4" furring gap open behind the panel; it is the drying path.
- {opening_perimeter:PLANT_EXT_*} [K9] 12 mm Corian frame glued to the stool; membrane returned behind it.
- {!storey_stack:*} [K5] Wet-location listed luminaires, gasketed, corrosion-resistant housings.
- {!storey_stack:*} [K6] Air-sealed boxes taped to the membrane; WR GFCI, in-use covers.
- {!storey_stack:*} [K7] Grow tubes listed to UL 8800 per NEC Article 410 Part XVI.
- {storey_stack:*} [K8] Rim bay: 3" ccSPF in both floor bands; lap the membrane onto it.

### Spec 06 64 00
- Plant room panels: Extrutech P1600 white, or Trusscore white as an equal. Use one brand and its own trims throughout.
- Cut the panel ends 1/4" short. Set stainless screws snug, not tight. Keep heaters and grow lights 24" off the panel.

### Spec 09 65 16
- Plant room floor: one sheet with no seam. Seal the joint at the base and keep the sealant maintained. Put nothing impermeable under the sheet.

### Spec 23 00 00
- Plant room: no supply or exhaust duct. Two lined 10x6 sleeves open to Study 2. The damper on the plant room face controls the humidity.
- Open the damper above 75% relative humidity. Close it below 60%.

# Notes

`RM-S-PLANT` is a tropical plant room held at **~75 °F / 70 % RH
year-round**, including Minnesota winters at the house's −15 °F heating design temperature.

The room is the second storey's SW corner, x 0'→18' × y 0'→9', 9'-0" ceiling. It is the
**worst location in the house** for this: two exterior walls, four windows, and a floor and
ceiling that are wood I-joist systems shared with conditioned space above and below. It had
an exterior French door as well until 2026-09-03; see Openings.

A 70 %-RH room against −15 °F outdoor air is a natatorium-class vapour drive in a
residential shell. The failure mode is not visible — it is rot and mould inside the stud and
joist bays, discovered years later. Everything below serves one goal: **no moisture-
sensitive material ever sees moist room air.**

## The numbers that govern

At 75 °F / 70 % RH the room's **dew point is 64.4 °F**. Every surface colder than that is
wet.

| Surface | Winter temp at −15 °F out | vs 64.4 °F DP |
|---|---|---|
| Interior face of an R-44 wall | ≈ 73.6 °F | safe, +9 |
| Sheathing (condensing plane), as built | ≈ 25.5 °F | **−39 — catastrophic if vapour reaches it** |
| `WT-3048` glass, U-0.25 | ≈ 59.7 °F | **−4.7 — wet below about +13 °F outdoors** |
| `WT-3048-HP` glass, U-0.14 | ≈ 66.4 °F | +1.9 — dry to roughly −35 °F |
| Window frame / edge-of-glass | 5–8 °F below centre-of-glass | wet at any realistic setpoint |

Two conclusions fall straight out.

**You cannot insulate your way out of this.** Raising the sheathing to 64.4 °F would take
roughly **R-183** of exterior continuous insulation. The interior air + vapour barrier is not
belt-and-braces — it is the *only* thing preventing rot. It must therefore be continuous on
all six sides, sealed at every penetration, and **monitored**, because it has no redundancy.

**The glazing retype is necessary, not gold-plating.** As authored, the plant-room windows
condensed below about +13 °F outdoors — most of a Minnesota winter.
`building_science.glazing_dew_point` is the rule that says so, and it now prints the margin
for every one of the four units.

**The existing wall does not need re-engineering.**
`EXT_2X6`'s exterior insulation is
4" of 2 lb closed-cell spray foam at 1.6 perm-in, which runs **≈ 0.4 perm: Class II**,
in one bonded seamless application. There is no board in this wall, so there is nothing to
specify wrongly; the sprayed foam's 1.6 perm-in is authored
in `library/materials/` and the condensation gate reads it directly.

**If this wall is ever specified with board insulation again: glass-faced or unfaced
polyiso, never foil-faced.** Foil-faced polyiso (the house's own `polyiso-foil`, 0.03 perm)
would sandwich the stud bay between two vapour barriers with wet-prone wood at 25 °F in
between — the one genuinely unrecoverable mistake available here, and the model would not
catch it, because it carries the permeable number.

**RH strategy.** Hold 70 % whenever outdoors is ≥ +10 °F; below that, reset the setpoint down
to ~55 % at −15 °F. With the HP glazing this is a comfort/safety margin on the frames rather
than a necessity, and it keeps a genuinely tropical room for ~95 % of the winter. 60 % is the
agreed fallback if any of this proves too costly; nothing in the design changes if you run it
at 60 %, it only gains margin. The model carries the *design* figure — 75 °F / 70 % — because
that is the condition the assemblies have to survive.

## The design — a six-sided sealed liner

The whole room is one continuous membrane envelope. Named surfaces, and the transitions
between them, matter more than any single material.

### Walls

Three new assemblies, following the **sauna precedent exactly**: the humid side is its own
wall *type*, not a `Room.wall_lining` override. That is deliberate three times over — the
liner changes the wall's thickness (a lining override may not), an asymmetric wall needs
`interior_room` to say which face it lands on, and only a type is a thing the condensation
walk and the humid-room checks can see.

The shared liner (`_HUMID_LINER` in `plan/assemblies.py`), interior → exterior:

| layer | thickness | function | control |
|---|---|---|---|
| `pvc-panel` | 1/2" | FINISH | — |
| `liner-furring` | 3/4" | FURRING | — (drainage + drying gap) |
| `humid-membrane` | ~0.04" | MEMBRANE | **VAPOR + AIR** |

and the three assemblies that carry it:

| tag | where | outboard of the liner |
|---|---|---|
| `PLANT_EXT_2X6_HUMID` | `W-S-S1`, `W-S-W4` | 5/8" `gwb` on the studs (R316.4's thermal barrier over the ccSPF, 2026-09-24), then the whole `EXT_2X6` stack |
| `PLANT_INT_2X6_BRG_HUMID` | `W-S-C1` (x=18' bearing line) | 2x6 + gypsum on the study side |
| `PLANT_INT_2X4_HUMID` | `W-S-PS1`, `W-S-PS2` | 2x4 + gypsum on the study side |

Three things about this that will bite if missed:

- **`INT` is a whole `_`-delimited token** in the two interior tags. `mn_energy.py` splits on
  `_` to decide whether a wall is interior; without it, an interior partition is graded
  against R-21 as though it faced the weather.
- The exterior walls keep `alignment=face("sheathing-ext")`, so the sheathing datum does not
  move (decision #43). **The liner grows inward**, exactly as `W-B-CS` does for the sauna.
- The liner costs ~1 1/4" all round — about 7 sf of floor (159.2 → ~152 sf). Harmless here:
  the room has no egress duty and a smaller floor *improves* the R303.1 glazing ratio. The
  window and door jamb returns all deepen by that amount.
  The model shows it: `clear_face` is the axis cell minus every wall layer, so `RM-S-PLANT`
  resolves at 137.5 sf (it read 159.2 sf while the face was axis-derived).

### FRP is disqualified; PVC is the panel

Nudo's own product limitations state that FRP "should never be exposed to extremely high or
extremely low moisture conditions", must be installed at 60–75 °F and 35–55 % RH, and
"should never be directly installed over studs" — non-compliance **voids the warranty**.
Trusscore-class solid PVC is the opposite: 1/2" tongue-and-groove interlocking, concealed
screw flange, mounts direct to furring with no cellulose substrate, third-party mould-tested
to ISO 846, explicitly marketed for indoor grow rooms.

### The panel is a named product (2026-10-22)

A materials review asked about UV on the PVC. Answer: keep PVC, name the product
(`plan/plant_liner_selection.py`, `PROD-EXTRUTECH-P1600`).

- **Basis of design: Extrutech P1600, white, glossy, flat, 1/2" x 16".** It is 100% virgin
  *exterior-grade* PVC, the only UV-relevant claim anyone in this class publishes. Also:
  ICC-ES ESR-4583, Class A (FSI 10 / SDI 450), ASTM D3273/D3274, 20-yr warranty on white.
  Cut to the inch up to 20', so walls and ceiling run in single lengths. ~$3.00/SF.
- **Accepted equal: Trusscore Wall&CeilingBoard white**, semi-gloss, LRV 0.90, SDI 380,
  ~$3.90/SF. No UV claim, and its warranty excludes sun discolouration.
- **One brand for the whole room**, walls and ceiling, with that brand's own trims. The
  sheens and T&G profiles do not mix.
- **SDI 450 is exactly IRC R302.9.2's limit.** Confirm it on the current ESR at order.
- **White, not gray**: most light back onto the plants; matches the white uPVC window
  frames inside and sets off the black SKUGGRÖNA stands and grow tubes, over the white
  marble-tile print of the sheet floor.
- **Install** per Extrutech's panel instructions: ends cut 1/4-5/16" short, seam gap by
  install temperature, stainless screws snug, not tight. **PVC heat-distorts at 120 F**:
  keep heaters and the grow tubes 24" off it. Confirm support spacing against ESR-4583;
  the furring is 1x4 at 16" o.c.

**UV is a cosmetic risk here, not a durability one.** Sun reaches only patches on the north
and east partitions, through triple low-E glass (SHGC 0.39) that stops most UV. The worst
case is yellowing on a few replaceable T&G panels; UV film on the glass is the fallback.
Rejected: painted 5/16" fiber cement (weight, sealed joints and repainting in a misted room,
and a thinner layer that moves room polygons) and ASA-capped WPC slats (grooves hold dirt
and water; cut ends expose a wood-flour core to 70% RH).

### The panel is *not* the vapour barrier

This is the single most important correction in the whole design, and it changes the
assembly from "panel = barrier" to "panel = liner, membrane = barrier".

No FRP or PVC manufacturer — Crane, Marlite, Nudo, Trusscore, Extrutech — publishes a perm
rating. Neither does any sheet-vinyl maker. So the vapour control layer is a **separate,
continuous, sealed membrane behind the panel**, chosen because it *has* a published ASTM E96
number.

The model says so in the only way that is honest: `pvc-panel`, `vinyl-sheet`, and the
plant-only `catlin-plant-vinyl-raised` finish carry **no**
`vapor_permeance_perms` at all (per the convention in `library/materials/`), and
`humid-room-membrane` carries 0.05 perm with its basis in `source=`. That value is authored
as a **specification** — the loosest the submitted product may test at and still be Class I
with margin — not as a reading off one datasheet.

All three live in `library/materials/`, not in this house. They were authored here first
and promoted the same day (CONTRIBUTING §Promotion flow): none of them carries a project
coordinate, an owner choice or a house-specific dimension, all three are ordinary catalog
products with stable tags — and `takeoff/finishes.py::_WASTE` is *engine* code that names
`vinyl-sheet`, which an engine table may not do for a material only one house defines.

The Glaser walk was meant to start at the membrane, trimming the room-side gap the way it
trims an exterior rainscreen. **It does not today**: the furring is not an AIRGAP layer, so the
walk still reaches the panel, and `building_science.condensation` reads UNKNOWN on the PVC's
missing perm. Either an E96 number for the panel or an AIRGAP furring would close it.

### Ceiling — modelled

PVC panel on furring over the same membrane, continuous with the wall membrane at the
perimeter. **No suspended/tile ceiling** — natatorium guidance is explicit that the cavity
above one reaches at least the room's humidity ratio and cannot be protected.

`FS-ATTIC` still carries no `ceiling_below` (it never needed one: nothing else sits under
it with a ceiling of its own), so authoring the liner here needed a room-scoped override —
`Room.ceiling_lining`, the per-room ceiling construction added alongside the general
ceiling pipeline (`resolve/ceilings.py`). `RM-S-PLANT` authors the same three layers as the
wall liner (`pvc-panel`, `liner-furring`, `humid-membrane`), restated in
`plan/storeys/second.py` since the editable dialect cannot import `assemblies.py`'s
`_HUMID_LINER`. `building_science.humid_room_liner`/`_finish` grade the ceiling exactly
as they grade the walls.

### Plant displays and mounting support

**Added 2026-10-04.** Four black IKEA SKUGGRÖNA stands, article **205.620.18**, carry
twelve individually modelled **3 1/2" pots**. Their centres are 24" apart, centred on the
existing desk; stand bottoms are **48" AFF**. Use the broad-back-against-wall arrangement.
IKEA recommends pots no larger than 3 1/2", and limits each shelf to **6.6 lb total**:
pot, saturated medium, plant and retained water. The shelf heights and foliage are
illustrative; the delivered product and its template govern the installation.

**Structural stud blocking, not ordinary furring, carries the stands.**
`plan/plant_room.py` authors eight 2x8 blocks, 14 1/2" long, fitted between adjacent studs
and flush with the plant-room stud face behind the membrane. Each stand gets two:

| Stand | Host wall | Block stations from wall start | Block elevations above storey datum |
|---|---|---|---|
| 1 | W-S-PS1 | 64 3/4"–79 1/4" | 48"–55 1/4" and 72"–79 1/4" |
| 2 | W-S-PS1 | 96 3/4"–111 1/4" | same |
| 3 | W-S-PS2 | 3/4"–15 1/4" | same |
| 4 | W-S-PS2 | 16 3/4"–31 1/4" | same |

These elevations are **above the storey datum**, not AFF. The finished floor is 1.120"
above that datum. The broad-face brackets are **720 mm / 28.346" apart**; nominal bracket
centres near 49.2" and 77.55" AFF both land within the blocks. Verify delivered holes
before drilling. Secure both ends of each block to its flanking studs; merely filling a
bay does not establish the connection's capacity. Size bracket screws and block-end
connections for the three loaded shelves plus the stand's own weight.

**No separate blanket furring blocking is needed.** Each wall bracket gets a rigid,
corrosion-resistant spacer from the structural block to the mounting face. Its nominal
reach is the 1/2" PVC + 3/4" gap + membrane, about 1.29", adjusted to the installed stack.
Locally clear the furring where a full-depth spacer passes through it. The spacer bears
on the block and keeps clamp pressure off the hollow PVC; screws engage the structural
wood rather than relying on 3/4" furring. Keep surrounding drying space open and give the
PVC clearance around the spacer for expansion. Seal the spacer/fastener penetration
**at the membrane plane** with compatible gasket/tape/sealant. Face caulk alone cannot
seal a membrane hidden 1 1/4" behind the liner. Local furring packing, if needed for panel
support, is a nailer and not the stand's structural anchor.

**Hanging baskets:** `FURN-S-PLANT-HANG-NW/NE` are illustrative 12" baskets, with a 16"
foliage envelope and approximately 24" trailing vines. Both hang beneath
`FS-ATTIC`'s existing east–west joist at **y=8'-0"**. Centres are 18" from their finished
side walls and 8.96" from the north wall. The northeast foliage envelope remains about
6" west of the exhaust grille. The 46" assembly includes 22" cords; its eye plate meets
the finished PVC ceiling and its basket rim is near 7'-0" AFF.

Use a rated closed-eye plate with fasteners arranged **along** the joist's bottom flange,
plus sealed rigid spacers through the ceiling liner. No new cross-blocking is required
at these positions. **50 lb per basket is a provisional fully watered load allowance,
not a verified connection rating.** Confirm the saturated planter weight, actual I-joist
manufacturer/series, flange dimensions, plate rating, fastener pilot holes, thread
embedment, spacing and added joist load before releasing the attachment for construction.
The generic modelled I-joist establishes location only. Do not notch or cut its flange.
Weyerhaeuser TB-808 is an attachment-design reference for its TJI products, not blanket
approval for an unspecified I-joist or screw eye.

**Installation order:** secure the stud blocks and confirm the overhead joist first;
lay out the delivered brackets and selected ceiling plates; install and seal the
penetration interfaces while the membrane is accessible; fit furring, clearance-holed
PVC and measured spacers; then mount the stands and baskets after verifying hardware
capacity. Weigh the complete watered pots and baskets before loading them.

Sources: [IKEA product details](https://www.ikea.com/us/en/p/skuggroena-wall-mounted-plant-stand-black-20562018/),
[IKEA bracket template](https://www.ikea.com/us/en/manuals/skuggroena-wall-mounted-plant-stand-black__AA-2435064-2-100.pdf),
[Trusscore mounting guidance](https://trusscore.com/install/),
[Weyerhaeuser TB-808](https://www.weyerhaeuser.com/application/files/1517/5399/9413/TB-808.pdf).

### Floor

The plant-only `catlin-plant-vinyl-raised` finish is Tarkett First Class FiberFloor,
**Windsor Gatsby 87061** (a 9" white-marble tile print with black diamonds and a gold
pinstripe, 3 mm, 12' rolls; owner 2026-11-03, ~$2.50/SF),
fully adhered over one nominal 1/4" SurePly plywood underlayment. Named alternatives, both
cushioned like First Class: Beauflor Blacktex HD Canvas 109M (13'-2" roll, 16 mil wear
layer, textile back) and Mannington Platinum Tapestry 130451 (12', 130 mil). Its modeled 0.370" build-up above the 3/4" subfloor puts the walking
surface at +1.120" relative to the second-storey datum, 0.380" below the study oak.
The underlayment is a smooth base for the sheet and closes part of the doorway gap;
it is not waterproof. Its exterior-glue bond does not make the wood safe for exposure
to water. Install on a dry, sound subfloor and follow Patriot's panel layout,
acclimation, fastening and joint-preparation instructions. Measure the installed
stack before fabricating the threshold.

**The perimeter is a set-on base, not a flash cove (owner, 2026-10-22).** The sheet stops
at the wall under a **4" Johnsonite (Tarkett) rubber cove base**, adhered to the wall finish,
with a continuous bead of **100% silicone where its toe meets the sheet**. That keeps the
sheet inside its own install guide, so no written Tarkett approval is needed for coving. The
cost is the waterproofing argument: the perimeter is now a sealant joint, not a seamless
turn-up, and it is a maintenance item. Re-tool the toe bead whenever it splits. What still
sits outside the guide is the room's **70% operating RH** (the guide states 40–60% around
installation). Install with the room dry and conditioned, and accept the operating RH as the
owner's risk. The room has **no floor drain or slope**; it is not hoseable.

**Flash cove re-examined, base kept (2026-11-03).** Tarkett publishes no coving detail for
First Class. Mannington (6" cove, MLG-33 chemical seams) and AHF/Armstrong (flash-cove system
guide, S-761 at the cove seams) do, for their 12' sheets; a compact light-commercial sheet
was the firm option. The owner kept the set-on base and First Class.

At `D-S-PLANT`, fit a restrained, shallow solid-surface reducer from the study oak
plane down to the vinyl over roughly 4 1/2" of run. Turn the vinyl up against a
continuous water-stop riser under the reducer and seal the turn and both ends into
the jamb membrane returns, so a spill cannot pass under the profile. The final
profile follows measured installed planes and the delivered door's swing clearance.
The nominal 0.380" drop offers limited passive spill storage. **Revised 2026-11-11:**
the reservoir uses manual filling, a packaged wired leak cutoff and automatic low-water permission
([installation](plant_reservoir.md)); the earlier no-shutoff preference is superseded here.
The Zooz ZAC36 remains retired; the manual stop and house main remain accessible.

**No seam, so nothing to weld (2026-09-25).** The room is 17'-0" x 8'-1" clear, so one
sheet laid across the 8'-1" width covers it whole. That is what retired the earlier
homogeneous commercial sheet and its heat-welded seams. (The flash cove this paragraph
used to require is superseded by the rubber base, 2026-10-22.)

**Do not put roofing membrane under the vinyl.** Sheet vinyl is already effectively Class I;
a second impermeable layer beneath it creates a classic moisture sandwich around the plywood
subfloor with no drying path in either direction, and no sheet-vinyl adhesive is qualified
over TPO/EPDM. The sheet plus the sealed base toe is the waterproofing.

### Openings

- `WIN-S-PLANT1/2/3` are retyped to `WT-3048-HP` and `WT-2736-HP`: identical dimensions,
  better glass (U ≈ 0.14), warm-edge spacer, thermally broken frame. This follows the
  established `-T` tempered-twin precedent — *adding a better unit is a retype, never a move*
  — so no facade or framing rule is disturbed. A third type, `WT-3048-HP-T`, carried
  `WIN-S-PLANT2` while that unit sat within 24" of `D-S-DECK-W` and R308.4.2 made its
  location hazardous; with the door gone the location is not hazardous and the type is gone
  with it.
- **Every unit in this room is FIXED, and that is the U-0.14 spec talking, not a preference.**
  A whole-window U-0.14 is only reachable on a fixed sash: an operable one adds a second frame
  profile, a sash-to-frame gap and hardware through the thermal break, and the same glass
  package in a casement lands nearer U-0.18–0.20 — back inside the condensing band this whole
  retype exists to escape. It is also the right answer for the liner. An openable sash is an
  owner-operable hole in a Class I vapour barrier and a way to put the room at outdoor
  humidity; the room is sealed by design and vents only to Study 2 through its transfer pair.
  R303.1's openable-area half is carried by Exception 1 (2018 IRC as adopted): no R310 opening
  is required here and the whole-house ventilation system is installed (M1505). Neither
  exception asks for a supply terminal in the room.
- **Drained sill pan** under each unit: sloped, flashed into the wall membrane, draining to
  the room, never into framing. Drawn by `TR-CATLIN-PLANT-OPENING`.
- **Window stools are Corian Glacier White, not oak or quartz** (owner, 2026-10-22; 3 cm
  quartz remnants from 2026-09-28; `PLANT_STOOLS` in `plan/countertops.py`): 12 mm with a
  built-up eased front, the same lot as RM-M-BATH2. They sit at south/west glass in full
  sun, quartz resin yellows under UV, and quartz warranties exclude UV. The pan laps over
  the stool's back edge, so the impervious Corian discharges it.
- **The reveals are a Corian picture frame** (owner, 2026-11-05; K9). The liner has no gypsum
  to return, so until then the 10 1/8" reveals had no finish at all. Head and both jambs are
  the stools' 12 mm Glacier White, glued to the stool (its shoulder notches take the jambs)
  and the head over the jambs, each front edge built up by a strip over the 3/8" buck lining.
  The membrane is returned onto the buck behind the frame. Authored as
  `WindowStool.return_material_ref` on `PLANT_STOOLS`; the pieces are in `haus countertops`
  and bill with the stools, about 35 SF for the four windows.
- **Motorized roller shades** (`FURN-S-PLANT-SHADE-1..4`, SmartWings Matter-over-Thread,
  white/reflective back, mould-resistant fabric) inside the Corian reveals. Home Assistant
  closes them only with sun on the glass, the room over setpoint and outdoors >= 63 F;
  otherwise open, and always open on heating-season nights (budget §7). Gate: the motor's
  humidity rating. Grow lights run at night in summer.
- **`D-S-PLANT` is a sealed steel prehung** (`DT-INT-STEEL30-SEALED`, 2026-11-12): Menards
  Mastercraft class, full tempered lite, compression/magnetic weatherstrip, adjustable sill, no
  undercut, <= $500. The plant room is the weather side; the leaf swings into Study 2 on a
  closer with a hold-open, because the door held open is the summer fallback (budget §6).
  Jamb extended to the 7.43" wall; the membrane returns at the jambs. The 0.38" Corian reducer
  stays under the sill as the spill dam's base. Not a storm door.
- **`D-S-DECK-W` IS DELETED (2026-09-03), and `WIN-S-PLANT4` stands on its centre.** A 60"
  exterior French door was the one hole in the six-sided liner that no detail closes: it is
  mostly frame, and frame and edge-of-glass run 5–8 °F below centre of glass, so its threshold
  condenses at design no matter what unit is bought; every use of it dumps 70 %-RH air onto
  the balcony and pulls −15 °F air across the liner; and it is the only opening in the room
  that cannot be a fixed, gasketed unit. The replacement is another `WT-3048-HP` at the
  door's exact centre (x 14'-8"), which is a stud line on `W-S-S1` and continues `PLANT1`/
  `PLANT2`'s 5'-4" beat, still columning over `WIN-M-BED-S2` below. The balcony is reached
  from the study through `D-S-BALCONY`, the only balcony door the source ever drew.
- Every opening returns the membrane into the jamb — `TR-CATLIN-PLANT-OPENING`, cloned from
  `TR-CATLIN-SAUNA-OPENING`. Butting the panel at the jamb is not sealing it. At a window the
  return runs onto the buck under the Corian frame; the panel butts the frame's front strip.

### Penetrations and the rim joists

Every hole is a hole in the only barrier.

- **The rim joists are the hardest detail in the room.** `FS-SECOND` and `FS-ATTIC` joists
  run in `x`, so their **ends bear on `W-S-W4`** and a parallel rim bay sits against
  `W-S-S1`. Both are direct paths from a floor cavity into the coldest part of an exterior
  wall, and neither can take a sheet membrane. **Closed-cell spray foam at the rim** in both
  floor systems along both walls: bonded, monolithic, no seams, and its own vapour retarder.
  Its own sheet, `TR-CATLIN-PLANT-RIM` — everywhere else in this house the rim band is an air
  seal at 35 % RH, and here it is the continuity of a Class I barrier at 70 %.

  It is also its own **`ConstructionRule`**, `CR-PLANT-RIM-FOAM`, and that is not
  bookkeeping. A `Transition` documents and cannot bill (#45), so the detail sheet alone
  would have drawn foam that no takeoff ever ordered. The rule bills it: 50.2 LF (both walls'
  shared run × both floor bands, once a band where two decks meet) of 3" closed-cell foam, through the new
  `wall:rim_cavity_foam` finder in `resolve/construction_rim.py`. Adding it turned out to
  need `construction_returns` to become a *priced* section at all — until now every return
  in that table was a lap of material some other table already bought, and foam in a rim
  cavity is in no assembly and no other table.
- **`FX-S-BALCONY-HYD` pierces `W-S-S1`** — a wall hydrant whose escutcheon is outdoors, plus
  `PA-S-BALCONY-HYD-SEAT` behind it. Its bore (`AO-S-BALCONY-HYD`, blind 12" from outside) stops
  1 1/4" short of the humid membrane, so the liner is not pierced; what the barrel crosses is
  the ccSPF air/vapour plane into a −15 °F wall. **Closed 2026-09-23 by `SP-S-BALCONY-HYD`**
  (`plan/mep_supply_plant.py`): a 2 1/2" PVC sleeve set in the sheathing, taped to it, foam
  sprayed tight to it, the annulus foamed over the barrel's elastomeric sleeve, and the
  escutcheon gasket at the cladding. `mep.exterior_hydrant_protection` grades both halves.
- Electrical boxes, the `ED-S-PLANT-LT` fan-light, the grow-tube suspension points and the
  register boots are all vapour-tight or gasketed to the membrane.
- **Cavity "canary" RH sensors** in a south and a west stud bay. The liner has no redundancy;
  this is how a failure is caught in month three instead of year five. Cheap, and it is the
  difference between a maintainable design and a hopeful one. (`plans/TODO.md` — the model
  has no element kind for a sensor.)

## Ventilation, pressure and humidity control

**The room is sealed, and its humidity comes from watering alone** (owner, 2026-11-12). It
takes no System 1 supply and no ERV extract; both, with the humidifier they needed, are
retired. The arithmetic is [plant_room_moisture_budget.md](plant_room_moisture_budget.md).

1. **Exchange is the control.** Irrigation (capped 0.7 gal/day) evapotranspires ~0.2 lb/h.
   Holding 70% against Study 2 affords **5-7 cfm in winter, 10-13 in summer**, door leakage
   included. More dries the room; less condenses the glass, which is only 1.8 F above dew
   point at design.
2. **A high/low transfer pair through `W-S-C1`** (`REG-S-XFER-PLANT-HI`/`-LO`, Study 2 faces
   `REG-S-XFER-STUDY2-HI`/`-LO`): two 10x6 lined sleeves in the y 64 3/4".."79 1/4" bay,
   ~13.7 cfm fully open by buoyancy at 5 F. The plant face's opposed-blade damper holds its
   setting; the working winter range is about half open.
3. **Pressure is neutral by construction.** Transfer openings cannot pressurise a room, so it
   sits at Study 2's pressure; `mep.humid_room_pressure` passes on that.
4. **A room T/RH sensor with alerts is part of the design.** RH > 75%: open the vent. RH < 60%:
   close it or add pebble trays. Below +10 F outdoors, reset to 55-60% by opening it.
5. **Summer:** shades, grow lights at night, and the door held open to Study 2 (150 cfm) when
   the room floats past ~85 F. An open hour costs ~2.5 lb of vapour.

The single-room ERV survey that used to sit here (Pioneer, Panasonic, Lunos, Zehnder: none
runs balanced at -15 F) is history in `DESIGN-LOG.md`.

## Electrical

Per the NEC, this is a **damp location** throughout and a **wet location** anywhere it is
misted or hosed.

- **Damp is enough for the lights (owner, 2026-10-28)**: they are never misted. The
  fan `ED-S-PLANT-LT` is the Mykonos (`ED-T-LT-FAN52`, mark N, itself ETL wet); mark N2 is
  retired. The spot `ED-S-PLANT-SPOT` is mark J (damp); J2 is retired.
- **Grow tubes must be UL 8800 listed** — NEC Article 410 Part XVI, added in the 2020 cycle,
  requires horticultural lighting equipment to be listed, and UL 8800 admits only damp- or
  wet-rated horticultural luminaires. `ED-T-LT-GROW-BAR` (mark F, two Barron Varius AG90
  bars, damp, ETL to UL 8800) states it.
- `ED-S-PLANT-RC1..RC6`: **WR-listed, GFCI, in-use ("bubble") covers** (`ED-T-LEV-GFCI-WR`).
  In-use covers everywhere, because pumps and heat mats stay plugged in permanently.
- **Every box is air-sealed (K6)**: switches, the timer, the spot and receptacles take
  `BOX-STANDARD`'s air-sealed rows (Lessco/Airfoil class, gasketed flange taped to the
  membrane, gasketed cable entries, extension ring to the PVC face), derived wherever a box
  crosses an air-control membrane and graded by `electrical.box_fill`.
- **Heat** (2026-11-12): `EQ-S-PLANT-HEATER`, a Lasko CD08210-class 1500 W bathroom-rated fan
  heater (ALCI plug) on a shelf 36" AFF on `W-S-PS2`, blowing south over the open floor, ~2'
  clear of the stands and pots. Dedicated 20 A AFCI `CKT-PLANT-HEAT` (12.5 A does not belong on
  `CKT-RC-SECOND`) to an always-on `ED-S-PLANT-HEAT-RC`. Since 2026-11-14 (owner) Home
  Assistant switches the heater through a plug-in Eve Energy (US, Matter over Thread, local;
  spec sheet: max 15 A / 1800 W) driven by a thermostat helper on the room sensor; the D315S
  relay `ED-S-PLANT-HEAT-SW` is gone, so no receptacle is "controlled" (406.11(D)). The heater
  draws 12.5 A continuously: use its 900/1200 W setting where it has one (the room's design
  loss is ~510 W), or confirm continuous duty with Eve. The heater's own thermostat,
  overheat and tip-over cutoffs are the safety loop (`smart_home.md` rule 3). The 52" fan
  mixes. **Gate before purchase:** the manual must allow unattended thermostat operation and
  the unit must resume heating after power loss; else a fixed damp-listed fan-forced heater
  with its own thermostat on the same circuit.
- **Lighting stays on a separate, non-GFCI circuit** (`CKT-LT-UPPER`) from the receptacles
  (`CKT-RC-SECOND`, GFCI at the device per the house convention). Both halves of that matter:
  grow-light drivers have leakage currents that nuisance-trip GFCIs, and a trip on the pumps
  must not take the photoperiod down with it.
- Bare steel and standard EMT will rust at 70 % RH.

## What the checks now say

`haus check houses/catlin --only all`:

- `building_science.condensation` reports `PLANT_EXT_2X6_HUMID @ RM-S-PLANT` UNKNOWN: the
  walk reaches the PVC panel, which has no E96 value (see above).
- `code.R316_4` passes on `PLANT_EXT_2X6_HUMID`: the 4" of ccSPF is behind 5/8" gypsum
  (`gwb-plant`), which sits on the studs, dry side of the membrane.
- `building_science.humid_room_liner` passes on all five bounding walls and the ceiling,
  naming `humid-membrane` at 0.050 perm on the room side of each core.
- `building_science.humid_room_finish` passes on all six surfaces — no paper-faced gypsum
  is room-side of the membrane. The check stops at the first air+vapour layer, so the
  R316.4 board behind it is not read as a room face.
- `building_science.glazing_dew_point` passes all four windows by 1.9 °F **at the centre of
  glass**, and says in the finding that the frame and edge run 5–8 °F colder. That margin is
  the whole reason the frame spec, the sill pans and the glass wash are not optional.
- `mep.humid_room_pressure` passes: transfer openings only, so the room sits at Study 2's pressure.
- `mep.room_heat_source` passes on the heater: 5,118 Btu/h against a 1,309 Btu/h room load.
- `mep.ventilation_distribution` reads the room as unserved, which is true and deliberate; the
  finding is suppressed in `preferences.toml` with that reason.

## Open items

1. ~~**`D-S-DECK-W`** — keep balcony access through the plant room, or relocate it?~~
   CLOSED 2026-09-03: the door is deleted, `WIN-S-PLANT4` takes its station, and balcony
   access is `D-S-BALCONY` off the study. See Openings.
2. ~~**Floor drain** — confirm.~~ CLOSED 2026-09-11, and the answer is **no drain and no
   basin**. **2026-09-23: an interior supply was added anyway** — the owner does not count
   the hydrant, whose thread is outdoors. `PR-M-CW-PLANT-STUB` tees off the hydrant riser in
   `W-S-S1`'s bay to `PA-S-PLANT-WATER-STUB`, a capped 1/2" stop in a recessed box 14" AFF,
   gasketed to the membrane (`plan/mep_supply_plant.py`). The no-drain answer below stands
   for it: bench trays take the drip and the sealed base holds a spill; there is no
   automatic shutoff (2026-11-03, Floor above). Hard-piping irrigation off it
   is P2902.5.3's case (PVB or RPZ). The stated need was never a sink: it is *watering that runs while the house is
   empty*. That is an irrigation question, and irrigation takes no fixture.
   - **The room is served by `FX-S-BALCONY-HYD`**, already modelled: `PR-M-CW-BALCONY-HYD` rises
     inside `W-S-S1` at x=12'-8" (on the balcony, over `FX-M-PORCH-HYD`, since 2026-11-03)
     to the seat at 2'-0" over the balcony deck, with
     `PA-S-BALCONY-HYD-SEAT` behind it (`plan/mep_supply_devices.py`). Watering is a
     **hose-connected drip system on a timer** — tubing, emitters and a hose-thread timer,
     all of it a *purchase* and none of it a plumbing change. Nothing is added to the model
     because nothing about the plumbing moves.
   - **No basin, no drain, no vent, and that is the point.** The nearest DWV is a storey
     down; a basin here would have meant a new drain run and a vent tie-in through
     `FS-S-WEST`'s trusses for a fixture the need does not want. It would also have put a
     trap in a room nobody uses in February — the dry-trap problem `TRAP_PRIMER` exists for.
     Deleting the requirement deletes the drain line, the primer and the slope in
     `FS-SECOND` that this item used to ask for. **The sheet and its sealed base toe**
     are the waterproofing whether or not anything drains, and with no drain they are the
     *only* thing between a spill and the plywood.
   - **Backflow is already bought, and irrigation is exactly why it matters.** Tubing lying
     in wet growing medium is a cross connection in a way a watering can never was.
     `FX-HYDRANT-SD34` (Woodford Model 19) carries an integral **ASSE 1052 hose connection
     backflow preventer** — not the ASSE 1011 vacuum breaker on the garage yard hydrant.
     The distinction is the one a timer raises: an 1011 device may not sit under continuous
     pressure and a timer holds pressure at the thread between cycles; a 1052 device is
     built for it. So no `PA-S-BALCONY-HYD-VB` is authored — `mep.backflow_prevention` reads
     the flag off the fixture type, and a screw-on accessory would double-bill a part the
     hydrant's price already includes.
   - **Keep it hose-connected and portable.** That is what keeps this out of P2902.5.3's
     permanent lawn-irrigation territory, which would want an atmospheric or pressure
     vacuum breaker — or an RPZ — on a dedicated, hard-piped irrigation branch. The day any
     of it is hard-piped, that far heavier assembly is owed.
   - **Controller: a battery hose-end timer, and nothing is authored for it.** The hydrant's
     thread is outdoors. `ED-S-PLANT-RC1` is the nearest receptacle at 1'-4" in plan,
     but it is on the *far side* of `W-S-S1` — a cord to it would cross the Class I liner
     and 4" of continuous exterior insulation, which is a hole in the one membrane this
     room is designed around, punched for a device that does not want one. Hose-end timers
     are battery units by design. No new `ElectricalDevice`, no new circuit, no price row.
     (There is no receptacle on the balcony at all; whether NEC 210.52(E)(3) wants one is a
     question to settle on its own merits, not as a side effect of a hose timer.)
   - **The residual risk, stated rather than hidden: a leak with nothing to catch it.** No
     drain means a burst emitter, a split tube or a timer that fails open empties onto the
     floor until somebody walks in — and the premise of this system is that nobody does.
     The base holds a spill inside the room; it does nothing about the hours. The owner
     accepted that residual in the old hose-fed proposal (2026-11-03). **Superseded
     2026-11-11:** the indoor reservoir now has manual filling and wired pump protection; see
     [reservoir installation](plant_reservoir.md).
   - **What is NOT settled: how the tubing crosses the wall.** The hydrant's escutcheon is
     outdoors at y=−5" (`PR-S-CW-BALCONY-HYD-CU`), so the timer and manifold hang on the
     balcony. That waters balcony planters directly. Reaching the benches *inside*
     `RM-S-PLANT` means a tubing pass through `W-S-S1` — through the liner, the foam and the
     rainscreen — and that is a detail, not a run of tubing out a window. It belongs with
     the sealed, insulated sleeve detail the hydrant barrel itself already owes
     (`plans/TODO.md`, and Openings above). Do not open the wall for it without that detail.
3. **KERDI-BOARD's 0.48 perm** and the **Pioneer/Blauberg latent recovery** figures are
   secondary-source or unpublished. Verify with the manufacturers if either becomes
   load-bearing for a decision.
4. The membrane's 0.05 perm is a **specification**, not a submittal. Replace it with the
   selected product's own ASTM E96 number and source when one is chosen.
5. `[construction_returns]` in `prices.toml` deliberately leaves `pt-sill-plate` and
   `resilient-channel` unpriced: whether either is a *separate purchase* or a second count
   of lumber another table already bought is a question for whoever authored those rules,
   and guessing in either direction would be worse than the blank. The reasons are written
   into the file beside the blanks.

## Reservoir irrigation revision — 2026-11-11

The room supply is an attended manual-fill service, with no permanent reservoir connection,
floor drain or sink. Use a ten-gallon tank, two independently timed groups for up to 24
individual shelf pots, a packaged wired floor-leak cutoff and automatic low-water permission.
Disconnect the potable fill tube afterward; ordinary dry power recovery resumes scheduled watering.
[Reservoir installation](plant_reservoir.md) owns product selections, qualification holds,
water budget, service geometry and commissioning; earlier hose-thread advice does not
replace the plumber-qualified above-rim removable fill arrangement.

## History (superseded)

The room was ventilated mechanically until 2026-11-12: a 75 cfm System 1 supply behind an RH
damper (ceiling boot, then a sidewall over the door, `notes/plant_supply_connection.md`), a 5
cfm ERV extract (`DU-M-ERV-R-PLANT`, routed through W-S-C1, then up W-S-PS1), and a humidifier.
It ran ~70 cfm positive through a 1/2" undercut. The owner sealed it instead; see
`DESIGN-LOG.md`, 2026-11-12.
