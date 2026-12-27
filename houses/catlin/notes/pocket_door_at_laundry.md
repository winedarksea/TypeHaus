# D-M-LAUN — the laundry pocket door

The 36" leaf replaces the former 56" bifold and slides east from `W-M-HS3` through
`N-M-E3` into `W-M-HS4`. Both segments have the same wall section. Their node exists
because `W-M-LS` tees into the line, so the pocket framing crosses it while the top and
bottom plates remain continuous. `resolve/framing/pockets.py` finds the full travel;
`integrity.opening_fits` rejects a cavity that runs out of wall.

The opening is x=10'-1 1/2"..13'-1 1/2" on the y=22'-4" datum (11 1/2" east of its old
9'-2"..12'-2" since 2026-11-07, owner); the 2x4 wall and leaf sit 1" north of that axis so
their hall-side gypsum is flush with `W-M-HS2`. The move puts the strike king and jack
(x 118 1/2..121 1/2") under `BM-S-BATH-E`'s south end, on `W-S-SN3`'s plate, at x=10'-0", so the header carries
uniform load only (`header_spans_r602_7.md` §4). The east jamb meets `W-M-LS`'s laundry face,
which takes that casing leg.

The tower stands 1" off `W-M-LS`, within the opening, and is operated from the hall.
The tub is west of it, 1/4" off `W-M-BA2E`, with 25" of standing room reached through
the west end of the opening and the strip in front of the tower. The switch is inside
the strike jamb on `W-M-HS3`.

## WashTower drain rough-in

**Moved west of the tower 2026-12-26 (owner: move the plumbing only, no wall moves).** The washer and
heat-pump dryer share a dedicated open 2" PVC standpipe on `W-M-CLN`. Box, valves, trap and cleanout
stand in the 6 1/2" stud bay x 122 3/4"..129 1/4", so nothing is behind the machine (x 129 3/4" on).
The tub keeps its own trap, dry vent, drain and cleanout. The two wastes meet at the 4" basement
collector, downstream of the two traps.

| Item | Rough-in |
| --- | --- |
| Receptor | Oatey MODA 37970 drain-only box, 4" body x 3 3/8" deep, 6" x 6 1/2" faceplate, rim 36" above finished tile. Outlet axis x=124 7/8", y=217 3/8". It is over the tub's east end. |
| Valves | Two-valve box above it in the same bay, 45" above tile: cold x=123 3/4", hot 125 3/4". |
| Trap and arm | 2" Schedule 40 PVC, Charlotte 706 X trap. Weir 15" above finished tile, 21" under the rim (UPC 804.1: 18" to 30"; trap 6" to 18" up). The barrel drops straight. The trap lies diagonally to the arm at x=127 7/8", y=220 1/4", in the strip between tub and tower. The arm runs 4 1/4" straight back to the vent tee (4" minimum, twice the diameter). |
| Vent | 1 1/2" dry vent straight up from the tee at x=127 7/8", y=216", then 8" west in the upper floor's truss bay onto the tub's dry vent. |
| Tub vent | Its riser moved 4 1/8" west, to x=119 7/8", out of the washer's bay. |
| Drain | The 2" branch drops through the wall plate and rolls 45° to y=219 1/2" under the deck. It runs above the ERV ducts and drops west of them to a 4"×2" wye at x=72", y=215 1/2". |
| Cleanout | `CO-M-WASH`: the vent tee is a double tee and its closet port, straight behind the arm, takes the plug, behind a cover plate in `RM-M-CLOSET` 17" up, under the wire shelf. Keep 18" x 18" clear there. |
| Trap cover | Small removable cover, x=126 1/4"–129 1/2", face about y=221 3/4". It is beside the machine, not behind it. |

**The trap, worked.** 706 X, 2" (Charlotte p. 57): inlet axis to arm hub A = 6 19/32", drop B = 4 3/4",
C = 2 1/4". The elbow's rise is B − C = 2 1/2" and its reach is the same, so inlet to outlet riser is
about 6.59 − 2.4 = 4.2". Inlet (124.9", 217.4") to outlet (127.9", 220.3") is √(3.0² + 2.9²) = 4.17". The
elbow turns on the riser, so the arm can face straight back. Hub radius is about 1.45": the west end
clears stud-003 by 0.7", the east end stops at 129.35", 0.4" short of the tower. The tub's back corner
(125.55", 220.57") is 1.8" off the trap's line, 0.35" clear of a hub. Dry-fit it.

**Depth.** Clear depth 47 1/2" − LG's 4" rear clearance − 32 3/4" body = **10 3/4"** in front of the
tower, the way to the tub (owner accepts, 2026-12-26). LG's hose reach at the final station is still
checked on site.

Use LG's supplied washer/dryer connector, clamp the short outlet hose to it and secure
the hose in the standpipe with the elbow and strap. Keep the receptor open around the
hose and verify the installed outlet height is 24"–38" above the appliance base. Use the
actual hose route to check reach, bend radius and pullout with supplies, cords and hoses
in place. The 41" shown in the manual is a hose reach dimension.

**Before closing the wall:** confirm the inspector accepts the receptor and the closet-side cleanout,
and check the drain. At commissioning, plug and fill the tub, then verify washer pump-out and dryer
condensate discharge without a change in the tub level, leaks, backup or overflow.

The plumbing model draws the standpipe barrel and trap arm separately. Install the
specified P-trap between them. The two dry vents combine above both receptor rims.

```text
WashTower hoses → open standpipe → 2" P-trap → washer vent tee → 2" branch ─┐
Utility sink    → sink trap                 → sink vent tee   → 2" branch ─┴─ 4" sanitary collector

Washer vent tee → 1½" dry vent ─┐
Sink vent tee   → dry vent ─────┴─ to bath vent header above both rims
```

[UPC §804.1 and commentary](https://forms.iapmo.org/email_marketing/codespotlight/2020/june4.htm) ·
[Minnesota fixture and trap sizing](https://www.revisor.mn.gov/rules/4714.0702/) ·
[LG installation manual, pp. 13 and 20–22](https://manuals.plus/m/6195027a9c652c82c7c209b808655b3f4d63c3dc2da64c467e4a6b5ab38f3ada_optim.pdf) ·
[Oatey MODA 37970](https://www.oatey.com/products/p_038753374345/oatey-moda-valves-and-accessories?upc=038753379708) ([sheet](https://res.cloudinary.com/wholesale-plumbing/image/upload/Documents1/Oatey_37970_Specification_Sheet.pdf)) ·
[Charlotte DWV fitting dimensions](https://www.charlottepipe.com/uploads/documents/technical/Plastic_Pipe_Fittings_DC-DWV609.pdf#page=57)

## Pocket framing

The cavity runs 38 1/2" east of the opening, to x=16'-4" (the Eclisse RO). Its end stays short of `N-M-C2`, where bearing
`W-M-C3` and `BM-M-HALL` begin. `W-M-LS` meets the continuous top and bottom plates;
its vertical gypsum edge floats against the split jamb. No fastener over the pocket may
exceed the 1" limit in `resolve/framing/tables.py`. No box, pipe, duct, register, or
backing may occupy the leaf's travel; `mep.pocket_occupancy` checks both wall segments.

`DT-POCKET-INT-36` hangs in an Eclisse EKC3680 steel cassette for this 2x4 host
(`pocket_frame_eclisse.md`); the hardware takeoff bills it per door.
