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

The washer and heat-pump dryer share a dedicated open 2" PVC standpipe on `W-M-CLN`,
west of the supply valves. The tub keeps its own trap, dry vent, drain and cleanout.
The two wastes meet at the 4" basement collector, downstream of the two traps.

| Item | Rough-in |
| --- | --- |
| Receptor | Oatey MODA 37970 drain-only box with matching faceplate, rim 36" above finished tile. Outlet axis x=133 1/4", y=216 3/4" in house coordinates. |
| Trap and arm | 2" Schedule 40 PVC, Charlotte 706 X trap as the dimensional basis. Weir 12" above finished tile. The barrel offsets toward the laundry face below the box to clear the staggered studs. The east-running arm reaches its vent tee before the deck drop. |
| Vent | 1 1/2" dry vent rises from the tee at x=143 5/8", y=216 5/8". It offsets west above the closet backing, clears the suite WC drain and joins the sink's dry vent in the upper floor truss bay. |
| Drain | The 2" branch drops through the wall plate and offsets past the basement partition. It runs above the ERV ducts and drops west of them to a 4"×2" wye at x=72", y=215 1/2". |
| Service pocket | Removable laundry-side cover over the low trap and cleanout, nominal x=131"–146" with its face at y=221 5/8". Keep the studs and closet-side membrane continuous. Provide 18" of working depth and width at the cleanout with the tower pulled out. Verify the fitting hubs, cover and access on a full-size layout. |

Use LG's supplied washer/dryer connector, clamp the short outlet hose to it and secure
the hose in the standpipe with the elbow and strap. Keep the receptor open around the
hose and verify the installed outlet height is 24"–38" above the appliance base. Use the
actual hose route to check reach, bend radius and pullout with supplies, cords and hoses
in place. The 41" shown in the manual is a hose reach dimension.

**Hold the laundry rough-in for layout and inspection.** The tower's trial position is
1 1/2" farther forward to clear the pocket. It leaves about 12 1/4" at the door and
about 1/8" at the nominal panel face. With that panel face and LG's 4" rear clearance,
the front access strip would be about 8 3/8". Recover at least 3 5/8" of effective depth
by recessing the service face or changing the alcove before releasing the rough-in.
Confirm that the inspector accepts the receptor and cleanout access with the tower
pulled out, and confirm the inlet hose and recessed receptacle fit at the final station.
Check the drain before closing the wall. At commissioning, plug and fill the tub, then
verify washer pump-out and dryer condensate discharge without a change in the tub level,
leaks, backup or overflow.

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
[Oatey MODA 37970](https://www.oatey.com/products/p_038753374345/oatey-moda-valves-and-accessories?upc=038753379708) ·
[Charlotte DWV fitting dimensions](https://www.charlottepipe.com/uploads/documents/technical/Plastic_Pipe_Fittings_DC-DWV609.pdf#page=57)

## Pocket framing

The cavity runs 38 1/2" east of the opening, to x=16'-4" (the Eclisse RO). Its end stays short of `N-M-C2`, where bearing
`W-M-C3` and `BM-M-HALL` begin. `W-M-LS` meets the continuous top and bottom plates;
its vertical gypsum edge floats against the split jamb. No fastener over the pocket may
exceed the 1" limit in `resolve/framing/tables.py`. No box, pipe, duct, register, or
backing may occupy the leaf's travel; `mep.pocket_occupancy` checks both wall segments.

`DT-POCKET-INT-36` hangs in an Eclisse EKC3680 steel cassette for this 2x4 host
(`pocket_frame_eclisse.md`); the hardware takeoff bills it per door.
