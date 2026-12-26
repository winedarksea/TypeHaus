> Rib ends, hem sealant and tape: [decision and specification](roof_eave_rib_end_sealing.md).
> Roof dimensions and open approvals: [2026-10-28 assessment](roof_sheathing_and_membranes.md). Historical calculations below are not a new moisture or product approval.

---
title: "Roof-to-Wall Eave Detail Notes"
applied_to:
  - detail: roof_wall_eave_detail
tags:
  - roof
  - wall
  - eave
  - air-barrier
  - vapor-barrier
  - insulation
source:
  - plan/assemblies.py ROOF
  - params/roof_trim.py
---

## Sheet notes

### General
- Roof: TJI 230 at 24" o.c., milled LSL ridge plate. LSTA18, H8 primary.
- Bay: 5" ccSPF on deck, R-30C batt. Foam = air/vapor barrier; no poly/VB primer.
- Deck: 19/32" CDX, 40/20, oversailing the rafter ends to the girt face.
- Butyl membrane 240 F, full field + eave strip-in. 24 ga Image II, nail flange.
- {wall_roof:EXT_2X6|*} Wall: 2x6, 1/2" ply, 4" ccSPF, 1/2" gap, KDAT girts, 1-1/4" PBR. No WRB.
- {wall_roof:INT_2X4*,wall_roof:INT_2X6_PLUMBING*} Partition stops 3/4" under rafters; SDPW19600 screw per crossing.

### Keyed
- {wall_roof:EXT_2X6|*} [K1] Birdsmouth: heel at plate outer face, 2-1/2" seat, 1-1/4" cut. 7/8" beveled stiffeners both sides. H8 each rafter.
- {wall_roof:INT_2X6_BRG*|*} [K2] Foam first lift 1-1/2" min; lap the ridge closure and bevel faces in one pass.
- {wall_roof:EXT_2X6|*} [K3] 2x6 eave block on edge on the plate, every bay. ccSPF over it.
- {wall_roof:EXT_2X6|*} [K4] Wall foam tight to the deck underside: closed-cell fill. No high-expansion foam.
- {wall_roof:EXT_2X6|*} [K5] Membrane to deck edge; gutter flange, then eave leg, on it. Bearing 2.04".
- {wall_roof:EXT_2X6|*} [K6] Strip-in over both flanges, 4" past the hem. 6403899 tape on it; pan over it.
- {wall_roof:EXT_2X6|*} [K7] PBR 5x4 gutter, level, back behind eave face, flange under eave leg.
- {wall_roof:EXT_2X6|*} [K8] Eave face over the gutter back, hemmed into the trough; pan hemmed round the lip, 64032XX bead in the hem.
- {wall_roof:EXT_2X6|*} [K9] 2x6 girt on 3-2x6 standoffs, 2 TLOK08 each. Hanger below the eave face; bracket pending.

### Spec 06 10 00
- All KDAT: field-treat every cut end, notch and drilled hole with 2% copper naphthenate per AWPA M4, before assembly or concealment.
- Keep all LSL dry during delivery, construction staging and erection; store off the ground under a weatherproof cover with ventilation.
- Protect staged and installed LSL from rain, standing water and wet work until dried in; inspect any wetted LSL for swelling before enclosure.

### Spec 07 21 00
- Hold point: sheathing under 16% moisture content, bay by bay, before the foam.
- Hold point: inspect every bay for voids before the batts go in.

### Spec 07 61 00
- House eave: measure offsets off the face of the Extended Eave trim.
- House eave, build order: block, girt, deck, membrane, gutter, eave trim, strip-in, tape, roof pan, rib fill. Insulate after that.

# Notes

**FLASH-AND-BATT.** What follows
is the current stack. `notes/roof_flash_and_batt.md` §Why carries the arithmetic and the code
path that replaced the prior nailbase stack. **Read that note before
changing anything here** — several of the rules it retired look like rules you would want to
reinstate, and each of them was load-bearing only for the stack it belonged to.

- Roof framing: 11-7/8" **TJI 230 at 24" o.c.** on the flat double 2x6 rafter plate, bearing at the
  ridge on a beveled plate over the centre wall (TJ-4000 R14W) — not a rafter-tie roof. **6:12**,
  zero overhang. See `notes/roof_rafter_span_read.md`.

- **Eave seat: TJ-4000's low-end birdsmouth** (owner, 2026-10-31; geometry review C3-E5,
  decision #109). Weyerhaeuser TJ-4000 (Jul 2025) p.31 detail R5, and p.32's overhang
  version: "Birdsmouth cut allowed at low end of joist only", "TJI joist flange must bear
  fully on plate", "Birdsmouth cut must not overhang inside face of plate", "Beveled web
  stiffeners required on both sides. Cut to match roof slope." APA D710A (2009) 10h says the
  same ("Permitted on low end of I-joist only ... shall bear fully and not overhang the
  inside face of plate", bearing stiffeners each side, 1/8" gap at top).

  The heel (plumb cut) sits on the plate's OUTER face and the seat runs inward. The seat is
  the one input; the rest follows, by hand at s = 6/12, d = 11.875", t = 1.25" (TJI 230
  flange, low end of TJ-4000 p.6's 1-1/4"-1-3/8"):
  - flange plumb depth t x sqrt(1 + s^2) = 1.25 x 1.1180 = **1.398"**; the cut at the heel is
    seat x s, so it stays in the flange while seat <= 1.398 / 0.5 = **2.80"**;
  - bearing: TJ-4000 p.32 requires **1-3/4"**, so the legal seat is 1.75"-2.80";
  - **seat 2.50"**: cut 2.50 x 0.5 = **1.25"** (0.15" of flange left at the heel), bearing
    2.50" on the 5-1/2" plate, inside face 3.00" clear.
  - Plane: deck at the heel = plate + d x 1.1180 - 1.25 = 242.25 + 13.277 - 1.25 = 254.277"
    (was 255.25": -0.973"); at the footprint edge, 7.75" outboard, 254.277 - 3.875 =
    **250.402"** (was 251.375"); ridge 250.402 + 223.25 x 0.5 = **362.03"** (was 363.00").
    The legal band moves it 0.60" (1.75") to 1.12" (2.80").
  - Rafter underside at x from the house line: 241.0 + (x - 0.5)/2 = 240.75 + x/2, i.e.
    `x/2` over the 3/4" attic subfloor (was `1 1/2" + x/2`, itself 1.40" optimistic:
    the old model read d plumb).
  - **2026-11-10, double plate:** plate top **243.75"**, so every line above rises 1-1/2": deck
    at the heel 255.777", footprint edge 251.902", ridge **363.53"**, and the rafter underside
    is `1 1/2" + x/2` again. The 2.50" seat is unchanged.

  Stiffeners: a pair per rafter end, two 7/8" plies ripped 6-1/2" (TJ-4000 p.29's minimum for a
  TJI 230 is 7/8" x 2-5/16"; 6-1/2" is NW-D217's 1" past the plate), tight to the bottom flange, 1/8" short
  of the top, beveled to 6:12, 3 8d each side (p.29).

  **Code-approved alternatives**, not taken: a beveled bearing plate (TJ-4000 p.31 R1/R3/R7
  and p.32 "Beveled Plate Requirements" — 1-3/4" bearing allows 1/2:12 without one; APA D710A
  10a, and 10n for the flush bevel-cut end), which would raise the ridge about 4-1/2"; or a
  variable-slope seat connector (TJ-4000 p.31 R3; Simpson VPA, the size for a 2-5/16" flange
  to be read off Simpson's catalog). D710A 10q is the beveled-plate OVERHANG detail and is not
  this eave.

- Cavity, upper: **5" of closed-cell spray foam in direct contact with the deck underside.**
  Minimum 1.5" first lift, full adhesion, no voids. It laps continuously onto the ridge
  beam's side faces and over the hanger flanges IN THE SAME PASS — the most awkward
  air-barrier junction in the roof, free if specified and the detail most likely to be
  skipped. **Moisture-meter hold point: verify the plywood under 16% MC, bay by bay, before
  spraying.** After the batts go in, the deck underside is invisible for the life of the
  house.

- Cavity, lower: **R-30C cathedral batt (8-1/4" nominal) compressed into the remaining
  6-7/8"** — about R-26. It arrives oversized on purpose: friction-fits the flange pockets,
  held tight by the drywall, so there is no sag void over a 20' run of 6:12 slope. The bay is
  packed SOLID; there is no unfilled remainder, and the "condensation margin" a remainder
  would have provided is the foam's own R (see the code path below).

- AIR + VAPOUR barrier: **the ccSPF itself**, bonded and seamless, ~0.32 perm at 5" — a Class
  II retarder, which is what IRC/MSRC R806.5 item 4 requires of an air-impermeable layer in
  climate zones 5-8.
  **The interior is PAINT ONLY**: no ceiling poly, no smart membrane, no
  vapour-retarder primer. That is not a preference here, it is R806.5 item 2 — a Class I
  retarder on the ceiling side of an unvented assembly is prohibited.

- Deck: **19/32" CDX plywood**, smooth (the best bed an adhered membrane and an oil-canning-
  prone pan can have), span-rated 40/20, dries several times faster than OSB and recovers
  strength after wetting. **It oversails the last rafter at each eave and spans the wall
  girts** — the panel clips land on it out to the roof edge. That cantilever is not graded by
  anything in the engine and belongs in the PE scope.

- Membrane: **high-temp self-adhered BUTYL over the whole deck**, 30 mil installed, plus the eave strip-in below
  (GRACE ULTRA dimensional basis; unvented/full-coverage manufacturer approval remains open).
  Henry PE200HT is SBS, not butyl; both chemistries have products that seal fasteners.
  The selected butyl seals around fasteners, and ~1,160 standing-seam clip screws through the field are
  this roof's actual water risk — not pipes, not curbs, and not the 48 non-penetrating S-5!
  PV clamps. **Do NOT substitute a permeable synthetic to save the difference**: there is no
  drying path to protect and no foam sealed on two faces, and the cheap sheet is a mechanically-fastened,
  non-self-sealing water layer under every one of those screws.

- **No vent mat, and no permeable underlayment.** They were one decision, not two: above the
  underlayment sits a 0-perm metal panel, so the only thing a 20-perm sheet could dry into
  was the gap the mat made. Delete either and the other stops earning its cost. The
  condensation criterion is IRC/MSRC **R806.5 item 5.1.3** instead — air-impermeable insulation
  in direct contact with the sheathing at the Table R806.5 R-value (R-25 zone 6, R-30 zone 7;
  5" of ccSPF is R-32.5 and clears both), with the air-permeable insulation directly under
  it — under which outward drying is not required. `code.R806_5_unvented_roof` grades it and
  the condensation gate defers to it by name.

- Roofing: 24 ga Metal Sales Image II Striated, 16" coverage, 1" rib, direct-fastened nail-flange snap-seam.

- Eave bay blocking: a **2x6 on edge in every rafter bay**, standing on the rafter plate with its outer face tight to the wall sheathing band (`Roof.eave_blocking`). It restrains each rafter laterally at its bearing and is the back-nailer the gutter girt screws into. It fills only the lower 5-1/2" of the 11-7/8" bay, so the cold upper corner stays wood-free and the ccSPF fills over the block, sealing to the webs, the deck and the sheathing. The heel is foamed solid, from the heel to the plate's inside face, down to the block and plate; the batt starts at that inside face (`resolve/roof_linings.py`). The heel adds about 345 bf of ccSPF (both eaves), unbilled: the cavity bills off `roof_ceiling_area_m2` to the plate centreline, and it sits inside the 10% `envelope_layers` waste. **The air barrier across the eave is the sheathing band plus that foam**, not the block. With a paint-only interior there is no second line of defence inboard of it, and an unsealed bay vents the ceiling into the joist bay itself.

- Wall: 2x6 studs (LSL on the main storey), 1/2" sheathing, then **4" of closed-cell spray foam around three-ply KDAT blocks**, a 1/2" vent gap, one tier of 1-1/2" KDAT girts at 24" courses, and 1-1/4" PBR panel screwed to the girts. Class III interior paint on drywall. **No WRB:** the foam is the water plane. The cladding face is 7-1/4" proud of the sheathing (`params/roof_trim.py::_WALL_OUTBOARD_IN`), and the eave water chain is set out from it.

- Gutter support (`notes/eave_gutter_girt.md`): a flat 2x6 KDAT girt in the girt layer at the eave, on a 3-2x6 standoff at every rafter bay centre, two TLOK08 per standoff through girt, standoff and sheathing into the 2x6 eave block. The hanger (24" o.c., inside the usual 36" max) sits below the eave face, which blocks a p.46-style strap; its screw goes through the gutter back 4.7" below the crest into the girt (tight edge distance). **Provisional: pending bracket selection, sealed fastener. Drawn, not modelled or billed.**

- Foam interface: wall ccSPF sprayed tight to the oversailing deck underside. No high-expansion foams.

- Extended Eave 52124XX (catalog section built from legs and bends, `library/trim/_image_ii.py`; resolved by `resolve/roof_image_ii.py`; stretch-out 10.0"): 7/8" hem folded flat under, a 5" leg (3-1/2" inboard plus a 1-1/2" lip with a 180 deg open hem), 1-1/2" return, 1-1/2" face, 5/8" kick at 135 deg, 1/2" open hem. Resolved deck bearing 2.036" against FORTIFIED's 2" (graded on the resolved value; thin margin, provisional); fastener land 1.25", fastener 0.63" from the deck edge. The same piece family runs up the rakes: the rake foot sits on the eave leg and lip, so the rake sheds onto the eave, and the eave runs through to the rake's outer face.

- Two-stage membrane (GCP IWSDET-102 option 2 and TL-15, "metal drip edge ... should be placed over the membrane"). This **reverses the old K5/K6 rule** ("flange on bare deck, membrane over"): the field membrane runs to the deck edge, metal goes over it, and a strip-in goes over the metal. Without the strip, water running down the membrane would pass under the flanges and drop onto the wall head. Strip width and the Image II / 19/32 deck / membrane combination await GCP and Metal Sales confirmation.

- Image II pan: rides up over the flange-and-strip stack and hems 180 deg round the eave lip (pan reach u 1.60"); seam legs stop short of the fold. `resolve/roof_panel_hem.py`.

- Gutter: stock PBR 5x4 box gutter 58079XX, installed **level**, back tucked behind the eave face, its 3-1/2" roof flange running up under the eave leg (the combination is this house's: PIM-11 shows the general overlap, PBR guide p.46 the flange; neither shows both). Back top u 0.055, z 0.731 (1.49" above the face bottom); floor 5" below the back top; front crest = back top. Lowest inward route is the flange's upslope end, 1.57" above the crest, so a full or blocked gutter spills outward (`test_a_full_gutter_spills_outward`). Level within 1/8" and never falling from the outlet: `notes/box_gutter_sizing.md` section 8.

- Water paths: *primary* pan, pan hem at the lip, trough, north outlet. *Secondary* field membrane and strip-in under the pan; the guide's hem bead and tape seal the eave, so **it has no secondary outlet, by decision** ([rib-end decision](roof_eave_rib_end_sealing.md)). *Wall head* covered by the gutter flange and eave leg (two metal layers), then the eave face over the gutter back.

- Corners: gutter ends under its end cap at the rake; no 45 deg mitre between unlike sections.

- No fascia and no soffit: roof and wall are one continuous standing-seam skin over a flush zero-overhang edge. Every eave offset is measured off the eave face.

- Build order (water laps downhill, so the eave chain is built backwards): frame and block the eave bays -> 19/32" CDX deck, oversailing the girts -> **moisture-meter hold point, < 16% MC** -> field membrane to the deck edge -> gutter, flange up the slope, back behind where the eave face will hang -> Extended Eave over the flange -> **strip-in membrane over both flanges, lapped onto the field membrane** -> Image II pan over the stack, hemmed round the lip; then, from inside, 5" ccSPF against the deck underside -> **void inspection, every bay** -> R-30C batt -> 5/8" gypsum -> paint. **The insulation is an INTERIOR operation and follows the roof being closed in**: the deck can be dried in on day one and the foam sprayed against a dry deck weeks later.

- Open (tier 2): bracket selection and a section through a support; eave and gutter splices, thermal movement, sealant and fastener schedule; real outlet fitting and north tail; snow protection (gutter front about 2" above the snow-slide line); mock-up. See `plans/TODO.md`.

- Eave references (2026-09-16), what set the drip and gutter:
  - Best Buy Metals, *Standing Seam Architectural Install Guide* p.26, "Eave Detail (with gutter)": extended eave drip edge on the deck, panel hemmed around its kick, gutter back flange up behind the drip face, hidden hanger fixed at the fascia line.
  - Western States Metal Roofing WSD-D4 "Eave with Gutter": pre-hung box gutter with an 8" back sheet whose 6" flange runs onto the deck, a gutter eave trim over it (6" flange, 3-1/8" face into the trough, 1/2" hem), joggle cleat, strap at 1/2" clear for thermal movement.
  - Weyerhaeuser TJ-4000 (Jul 2025): low-end birdsmouth p.31 R5 / p.32, web stiffener sizes p.29, beveled-plate requirements p.32; roof joists laterally restrained at end bearings (the 2x6 eave block).
  - Gutter hangers at 36" o.c. max is the common industry rule (SMACNA *Architectural Sheet Metal Manual* governs; not read directly). Catlin's 24" follows the standoffs.
