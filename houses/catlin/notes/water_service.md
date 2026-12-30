---
title: "Water service, heater envelope, thermal expansion and the tank's floor"
applied_to:
  - equipment: EQ-B-WH
  - equipment_type: EQ-T-WATER-HEATER
  - pipe_run: PR-G-HYDRANT-CW
  - pipe_run: PR-G-SERVICE-CW
  - pipe_run: PR-B-CW-TRUNK
  - equipment: EQ-B-HW-HEADER
  - pipe_run: PR-B-HW-TRUNK
  - pipe_accessory: PA-B-WH-XTANK
tags:
  - plumbing
  - water-supply
  - water-heater
source:
  - plan/mep_hvac.py
  - plan/mep_supply.py
  - plan/mep_drainage.py
  - plan/mep_supply_header.py
  - plan/mep_supply_devices.py
---

# Notes

Written 2026-10-29. **2026-12-21: the tank stands un-ducted in a niche open to the
stair hall (the old stair-foot bath's footprint); §1, §2 and §6 are re-read for it.** Research only where it says so. Since 2026-11-14 the expansion tank
`PA-B-WH-XTANK` is modelled and priced (§4); the PRV is not.

## 1. The heater, as Rheem publishes it (PROPH80 T0 RH120-MSO)

The 120 V, element-free plug-in (`notes/backup_power.md` §5), 2026-11-02. Sources: spec sheet
RH-PIHP-SC-SO Rev. 7 (03/25) p.2; Use & Care p.11 (typical installation) and p.34.

| letter | what | PROPH80 |
|---|---|---|
| A | tank height (top, filter grille) | 74 3/16" |
| B | tank diameter | 24 1/4" |
| C | condensate (3/4" NPT female) | 59" |
| D | drain valve / bottom of the HydroBoost riser | 3 7/8" |
| E | hot outlet, top fitting of the riser | 42 3/8" |
| F x I | plan envelope incl. T&P and riser | 29 1/2" x 29" |
| G | top of the riser cover | 54 5/16" |
| H | overall height, **ducted** | 91" |
| J | ducted plan depth | 27 3/8" |
| K | cold inlet | 5 1/16" |

3/4" NPT hot and cold, "use MIP fittings". Factory cord "plugs directly into a standard wall
outlet" (grounded; not a circuit already loaded past half its breaker). Clearances 0" rear and
sides, 6" above for the filter, 6" all round for service, 2" for the T&P release. Heat trap 6" min on the cold; flexible connections recommended (here
copper or listed stainless flex: UPC 604.13 bars PEX in the first 18").

**Ports (model, `EQ-T-WATER-HEATER`).** Heights published except the T&P's; every plan
position SCALED off p.2 (+-1"). Tank centre (143 1/2", 243") since 2026-12-21, in the niche off
`RM-B-STAIR` (clear x 123 1/4"..163 3/4", y 216"..259 1/8"), rotation -45: the display faces
south-west, the riser and exhaust south-south-east into the lobe, the T&P and condensate `W-B-STR2`.

| port | product frame | world (x, y, z AFF) |
|---|---|---|
| hot (E) | ~70 deg right of front, r ~15" | (149.9", 229.4", 42 3/8") |
| cold (K) | ~42 deg right of front, r ~16", riser foot | (142.7", 227.0", 5 1/16") |
| T&P outlet | ~20 deg left of front, r ~15.4", ~46" scaled | (129.5", 236.5", ~46") |
| condensate (C) | front-left shoulder | (130.4", 240.5", 59") |
| side exhaust | ~70 deg right of front, 65 1/2" (scaled) | (148.6", 232.0", 65 1/2"), blows 25 deg east of south |

The riser cover is drawn as a lobe on the footprint, south-south-east in plan, full height
though it stops at G. Model height is A, 74 3/16". Filter (top) wants 6" over the tank.

**Why the niche (owner, 2026-12-21).** The hall's west wall moved to x=10'-0", so the old alcove
opens to the hall on its whole south side and the tank needs no ducts. A keyless light and switch
on `W-B-STR2` and `ED-B-WH-RC` (GFCI, `CKT-WH`, AFCI since the hall is a dwelling area) serve it.

**Air.** Not ducted; volume reading in `notes/basement_winter_heat.md`. Minimum clearances without
ducting: 0" rear, 0" sides, 6" top (AP22654 p.7); 6" rear and sides are recommended for service
(07.25-RH-PIHP-SC-SO-SS p.3); 2" for the T&P release (p.2). Niche 40 1/2" x 43 1/8" clear: 8 1/8"
each side of the tank body, 4" behind it. Nothing below 80 3/16" over the tank. Aim the side
exhaust out of the niche's open south side, not at `W-B-BA-E`. Rheem publishes no sound level for
this model; its 50-gal dedicated-circuit sibling, with a larger compressor, is listed at 55 dBA
(07.25-RH-PIHP-DC-SS p.2).

**Pan.** None, as §5: UPC 507.5 / IRC P2801.6 want one only where a leak would damage the
building; this tank stands on the slab with nothing below, and `AL-B-WH-LEAK` ((153 1/2",
227")) sits beside its riser foot.

**Runs** (developed lengths off the model, 2026-12-21):
- `PR-B-HW-TRUNK` (11.8 ft; 12.4 in the alcove): an elbow at the tap, 19" level into
  `W-B-BA-E`'s y=19'-10" bay, up inside it to 86" (under `DU-B-ERV-R-PLAY`, over every head), out
  past the tank's side, south to y=18'-3 1/2" and west through `W-B-STR2`'s end stud bay into `EQ-B-HW-HEADER`'s
  inlet. Copper at the tap (UPC 604.13).
- `PR-B-CW-WH` (13.7 ft): tees off `PR-B-CW-TRUNK`'s y=14'-8" leg at x=13'-11", north in the joist
  webs at 100 5/8", down inside `W-B-BA-E` at y=18'-2 1/2", and out 5" up to the riser-foot tap. The
  full-height drop is the heat trap. `PA-B-WH-STOP-CW` and then `PA-B-WH-XTANK` are on that low
  leg, in the open, reached from the hall. The tank is 11" across: at (155 1/2", 222 1/2") it clears the
  heater's body by 6" (Rheem's service room) and the riser cover by 3". No riser stands in the hall's or niche's open air.
- `PR-B-WH-TPR` (2.5 ft; 2026-12-27): full-size 3/4" copper from the T&P port, a 45, west on y=19'-7"
  through `W-B-STR2` at about 45 1/2", over the utility sink's 43" faucet, and down to 36 1/2": a
  2 1/2" air gap over `FX-B-UTIL-SINK`'s 34" rim. Never into the condensate. Minn. R. 4714.0608 (3)
  takes "an air gap to a safe place of disposal or within 18 inches of the floor". The old end, 6"
  over the hall slab, met the second half; Rheem's manual says the pipe "must go directly to a
  suitable open drain" and must not reach people, and children use that hall. The inspector's
  answer on the sink is open (`construction_holds.md`).

**Settings (owner, 2026-12-26).** Tank about 132 F, the HydroBoost mixing valve at 120 F, so taps get
120 F. No gate now; `BK-B-STR2-GATE` and `BK-B-BA-E-GATE` back one, 8" to 38" up. A gate may be open
bars only, never a solid door (the air above), and must fit south of the expansion tank (its
edge is at y=217"). Leaks stay alert-only.

## 2. Condensate

`PR-B-WH-COND` (3.3 ft): 3/4" PVC off the port (59" AFF), an elbow, west along
y=20'-0 1/2" through `W-B-STR2` into the workshop, down 1" off that wall to 44", west 6" over the bowl
and down to its own 6" air gap over `FX-B-UTIL-SINK`'s 34" rim (2026-12-27: it used to end over the
sink's back edge, probably the faucet deck). Every sloped leg >= 1/4"/ft. Rheem: pitch >= 1/8"/ft, 3/4" minimum, never
into the heater's own pan, trap only if it meets a sewer (it ends at an air gap). It crosses
no doorway or swing. A heat-pump water heater makes roughly 1/2-1 gal a day in summer, a
rounding error against the ERV core's.

## 3. The service lateral and the hydrant branch

**The hydrant tees off the trunk (owner, 2026-10-29).** `PR-G-SERVICE-CW` (1 1/4" PEX) is the
lateral, street entry (11'-4", 48'-6") to the house at (11'-4", 35'-6"), 6' under grade, through
`SP-GF-S-SVC` (3", under `FT-GF-S-DR`) and `SP-B-N2-SVC` (2 1/2", `W-B-N2`). It feeds
`PR-B-CW-TRUNK` alone, which rises past `PA-B-MAIN-SHUTOFF` (3'-0") 6" inboard at y=35'-0"
(2026-10-31: on the 35'-6" line the riser, tee and dual check stood 2" inside `W-B-N2`'s
concrete). Under the landing, at 3'-9", it turns west and climbs inside `W-B-STR`'s stud bay
(2026-12-29), so no pipe shows over the stair. `PR-G-HYDRANT-CW` (3/4")
tees off that riser at 3'-6", carries `PA-G-HYD-BFP` (3/4" dual check, 3'-0", beside the main
shutoff), leaves through `SP-B-N3-HYD` (back to 1 1/2") and runs 4" west of the lateral to the
yard hydrant through `SP-GF-S-HYD` (back to 2"). The **house trunk is open**: the dual check
guards the hydrant branch only, and the main shutoff isolates the hydrant too. The **street
main, curb stop and meter are Saint Paul's and are not runs in this model.**

The lateral passes 4" east of the hydrant's buried valve, inside its weep stone
(`DRW-G-HYDRANT`), and the street utility line moved to x=11'-4" with it (`plan/site.py`).
`mep.hydrant_freeze_depth` now ignores a vertex inside a conditioned room (the branch's tee and
drop, the trunk), since a warm high point is not a freeze point; the buried legs hold 72".

### Fixture branches (2026-10-31)

Every WC stop, shower and tub valve body and the dishwasher has a branch reaching its port
(`plan/mep_supply_branches.py`, all 1/2" PEX except the hall bath's 3/4" shower cold, which
also feeds its WC: 5.5 WSFU). WCs get an angle stop each. Three are floor-fed: `FX-M-BATH2-WC`
(its wall bay is `FX-M-BATH1-WC`'s DuoFit carrier), `FX-S-BATH1-WC` (owner: no pipe in exterior
`W-S-W1`; the stop tees off the shower cold in the chase and runs through `FS-S-WEST`) and
`FX-B-BATH-WC`'s (2026-11-25) is wall-fed off `PR-B-LAV-TERMINAL-CW` (off `PR-B-CW-SAUNA`), down `W-B-SA-N`'s
150 3/4"-165 1/4" bay. The hall bath's shower pair runs north in `FS-ATTIC`'s webs and
drops down `W-S-CH-W`: `DU-M-ERV-EXH-TRUNK` fills `FS-S-WEST`'s depth between the risers and the
chase. `PA-M-DW-WHA-HW` is on the dishwasher's own stub. The basement shower's (once the sauna's) stubs were swapped so hot
meets the R10000's hot-left inlet. Updated 2026-11-09: all five showers now have axial
side-hub arrivals from shared assemblies. Since 2026-11-25 the basement shower's valve is
on `W-B-SA-N`, fed by `PR-B-CW-SAUNA` (3/4") and `PR-B-HW-SAUNA`; BATH1's
WC tee stays at its original chase drop, and the attic elbows move into the hub plane above
the vents. [Shower assembly coordination](shower_assemblies.md) records the stations,
and BATH2's retained hot/drain clearance (the sauna qualification retired with its shower).

## 4. Thermal expansion (tank modelled 2026-11-14; PRV pending SPRWS)

**What the code says.** Minn. R. 4714.0050 adopts the **2018 UPC**, Chapters 2-11, 16, 17.
Minn. R. 4714.0608 (the part titled "Water pressure, pressure regulators, pressure relief
valves...") amends **only 608.5**, the discharge piping; it does not touch 608.2 or 608.3, so
both apply as printed (revisor.mn.gov/rules/4714.0608, read 2026-10-29).
- UPC 608.2 (secondary source, not read in the 2018 text): static pressure over 80 psi needs
  a pressure-reducing valve, on the street side of the meter in West St. Paul's own handout.
- UPC 608.3 (IAPMO 2018 UPC Illustrated Training Manual, Codes Spotlight 2018-08-16): a system
  with "a check valve, backflow preventer, or other normally closed device" needs "an approved,
  listed, and adequately sized expansion tank" on the **building side** of that device. It does
  not name the meter.

**What I could not find.** I found **no Saint Paul Regional Water Services statement** of (a)
whether its meter sets carry a check or dual check, or (b) a typical or maximum static pressure.
The SPRWS water supply plan lists five pressure zones and ~94,000 Neptune meters and gives no
psi; its FAQ pages did not load. Generic sources put US homes at 40-80 psi, which is no
evidence for this parcel. (West St. Paul is a different utility.) **Ask SPRWS Engineering,
651-266-6270 / water service desk 651-266-6350**, two questions: does the meter set include a
check valve, and what is the static pressure at the (still unchosen) parcel's main.

**Reading of the model.** Before 2026-11-14 it had no PRV, no meter check and no expansion device. The
only check drawn is `PA-G-HYD-BFP` (3/4", ASSE 1024, on the hydrant branch only), not in series
with the heater. The two on indoor branches were deleted 2026-12-26: the fixtures they served
protect themselves, and the utility sink's hose has its own vacuum breaker. So the
heater is on a closed system only if the meter set has a check: **still to confirm with
SPRWS.**

**Recommendation.** Do **not** rely on the T&P: it is for temperature/pressure runaway, and
Rheem's own manual (p.10) says to fit an expansion tank where the system is closed. Assume
closed until SPRWS says otherwise and put a **listed potable expansion tank on the cold feed at
the tank inlet, downstream of the stop `PA-B-WH-STOP-CW`**, with its air charge set to the
measured static pressure. An 80 gal tank heated roughly 50 to 130 F expands by about 1.3 gal.

**Modelled (2026-11-14, owner).** `PA-B-WH-XTANK` (`PipeAccessoryKind.EXPANSION_TANK`,
`plan/mep_supply_devices.py`) sits on `PR-B-CW-WH`'s low leg, tank side of the stop (2026-12-21), so
the stop isolates it with the heater. Size is the maker's table, not the "2 gal class" guess
this section carried: Amtrol Therm-X-Trol brochure MC4090-09/25, sizing table at the lowest
(140 F) setting, 80 gal row = **ST-12** at 40, 60 and 80 psig (basis: 40 F incoming, 150 psi
T&P, precharge equal to static). ST-12: 4.4 gal, 11" x 15", 3/4" NPTM, factory precharge
50 psig. Re-set the precharge to the measured static pressure at install. Priced in
`prices.toml [plumbing_specialties] "expansion_tank"` (in-stock listings $84-$141, read
2026-11-14).

**PRV: pending.** `PipeAccessoryKind.PRV` exists in the engine, but no PRV is authored. It
waits on SPRWS's static-pressure answer: if static pressure is over 80 psi (UPC 608.2), add
a PRV ahead of the meter set and re-check the tank row against the reduced pressure.

## 5. The floor under the tank: no plinth

The tank stays on the slab (`MountKind.FLOOR`, `elevation=None`).
- No stand: the 18" ignition rule is for fuel-fired units in garages; a heat-pump unit has
  none. Rheem asks only for a floor that takes the filled weight (about 950 lb: 281 shipped + 80 gal) and a vibration
  kit only on non-concrete floors.
- No pan: UPC/Rheem want a pan only where a leak damages the area below or adjacent. This
  tank stands on the basement slab; nothing is below it. Its T&P discharge, into the
  utility sink, and the heater's LeakGuard sensor are the protection.
  Condensate must **not** drain into a pan (Rheem), which is one more reason not to add one.
- Flood: the exposure is a burst pipe or tank failure, not groundwater, and the room walks out
  onto a drained court with a 7 1/4" threshold. A 4" pad would buy a few inches against a
  slow leak and would move every port literal and the 6" filter clearance; not worth it.
  Closed.

## 6. The hot side: a header, not a trunk with tees (owner, 2026-11-03; modelled 2026-11-04)

**The study** (2026-11-03, prices are ranges, no quotes). A full PEX home-run with a
two-sided manifold came out about level with the trunk-and-branch it would replace
(~$7.3-12.3k against ~$7.2-11.9k): catlin is already PEX-A, so the labour a home-run saves on
fittings is mostly already saved, MN 4714.0610 holds every branch to 1/2" (no 3/8" lav runs),
and ~26 tubes would have to rise through cavities that are already tight. A hot-side header
alone is ~$0.3-0.7k cheaper and cuts the wait for hot water; the cold side has nothing to
gain and stays a trunk. No recirculation is modelled and the header makes one unnecessary,
which suits a heat-pump heater that should not be fed a recirc loop's return.

**What is built.** `PR-B-HW-TRUNK` (1" copper) ends at `EQ-B-HW-HEADER`, an Uponor
LF2821050: 1" copper body, 1" sweat supply, eight 1/2" ProPEX LF brass outlets on 1 1/2"
centres (Uponor submittal "ProPEX (type L) copper branch manifolds", read 2026-11-04;
SupplyHouse lists the 10-outlet LF2831050 at $202.82 the same day, and Uponor's sheet calls
the line made to order). `PR-B-HW-SBATH` (5.25 WSFU) and `PR-B-HW-SUITE` (6.75 WSFU: it
carries the studio) need 3/4" by `mep.pipe_sizing`, and a 1/2" outlet cannot feed them, so
both tee off the trunk ahead of the header. 1/2" lines need no insulation (N1103.4.2 starts
at 3/4").

**Where it hangs (2026-12-21).** On `W-B-HALL-W`'s workshop face, north end (x=9'-5", inlet
north, tips at 82 7/8"); it moved with that wall. The trunk is 11.8 ft (12.4 with the header at
x=13'-4", 7.2 with the tank in the workshop corner, 19.3 in the closet). A foot of 1" copper holds what 4.7 ft of 1/2" PEX does, so the
shortest trunk is the shortest wait. Branch lanes: `plan/mep_supply_header.py`.

**Volumes, worked by hand** (gal/ft from the inside diameter: 1" type L copper, ID 1.025",
0.0429; 1/2" PEX-A, ID 0.475", 0.0092; 3/4" PEX-A, ID 0.681", 0.0189; 3/4" type L copper, ID
0.785", 0.0251). Developed lengths off the model, tap to fixture stub, each with the whole
trunk (conservative for the two 3/4" tees): 19.3 ft x 0.0429 = 0.83 gal in the closet, 11.8 ft x
0.0429 = 0.51 gal now.

| fixture | branch ft (closet) | gal (closet) | branch ft (now) | gal (now) |
| --- | --- | --- | --- | --- |
| kitchen sink, `PR-B-HW-KITCH` | 57.0 | 1.35 | 46.0 | 0.93 |
| main bath shower, `PR-B-BATH2-SH-HW` | 17.1 | 0.99 | 10.3 | 0.60 |
| main bath tub, `PR-B-FILLER-HW` | 12.5 | 0.94 | 6.7 | 0.57 |
| main bath sink, `PR-B-HW-BATH2` | 22.1 | 1.03 | 16.7 | 0.66 |
| laundry, `PR-B-HW-WASH` | 16.5 | 0.98 | 9.3 | 0.59 |
| basement bath shower and lav, `PR-B-HW-SAUNA` (the sauna shower's until 2026-11-25) | 32.1 | 1.12 | 23.1 | 0.72 |
| powder lav, `PR-B-HW-BATH1` | 12.8 | 0.95 | 14.9 | 0.64 |
| utility sink, `PR-B-HW-BATH` (the old stair-foot bath's lav until 2026-11-25) | 15.8 | 0.97 | 6.4 | 0.56 |
| suite and attic (`PR-B-HW-SUITE`, 3/4" PEX) | 41.0 | 1.60 | 25.5 | 0.99 |
| hall bath shower upstairs (`PR-B-HW-SBATH`, 3/4" PEX-A since 2026-11-19, + `PR-S-BATH1-SH-HW`) | 21.7 | 1.37 | 33.2 + 21.2 | 1.33 |

At 1.5 gpm the kitchen waits ~37 s (was ~54 s in the closet). Two branches are longer than in the
closet: the powder lav (+2.1 ft) and the hall bath upstairs (+11.5 ft of 3/4"); every one waits less, on
a 7.5 ft shorter trunk. The hall bath upstairs is the longest wait left; a ninth outlet cannot feed
it (3/4" by `mep.pipe_sizing`).

**`PR-B-HW-SBATH` went PEX-A on 2026-11-19 (design review §10).** It has the same 7/8" OD and a
smaller bore: 33.2 ft x 0.0189 = 0.63 gal against 33.2 x 0.0251 = 0.83 gal in copper. The cost is
friction. Hazen-Williams at C = 150 and 5 gpm (the straight branch, before fittings) gives 2.72
psi/100 ft x 33.2 ft = 0.9 psi in copper (ID 0.785") and 5.44 psi/100 ft = 1.8 psi in PEX (ID
0.681"). Its fittings are all catalogued (`mep.fitting_pattern`), and the tee stays on the copper
trunk, 11 ft from the heater (`mep.pex_water_heater_clearance`).

**Traced to the shower valve (2026-12-21).** Tap to the SBATH tee is 11.3 ft of the trunk's 11.8
(0.48 gal), then 33.2 ft of 3/4" PEX-A (0.63 gal) and `PR-S-BATH1-SH-HW`'s 21.2 ft of 1/2" PEX
(0.19 gal): 1.30 gal, ~52 s at 1.5 gpm (56 s before). Use 52 s as the comparison if the bath or heater moves; 5 s more does not justify
recirculation.

**Pressure on the 1/2" kitchen branch, by hand (2026-11-08).** Hazen-Williams, C = 150, ID
0.475": psi/100 ft = 0.433 x 0.2083 x (100/150)^1.852 x Q^1.852 / 0.475^4.8655. Length was
`PR-B-HW-KITCH`'s 57.3 ft off the model (46.0 ft since 2026-12-21, so these losses fall by a fifth), plus 15% for fittings (an allowance) = 66 ft. Lift
is 86.1" to 129.4", 3.6 ft = 1.6 psi.

| case | Q | loss | with lift | velocity |
| --- | --- | --- | --- | --- |
| sink alone | 1.5 gpm | 3.37 psi/100 ft, 2.2 psi | 3.8 psi | 2.7 ft/s |
| sink + dishwasher filling (1.5 gpm assumed) | 3.0 gpm | 12.2 psi/100 ft, 8.0 psi | 9.6 psi | 5.4 ft/s |

The basin (`PR-B-HW-BATH1`, 14.9 ft, 1.2 gpm) loses under 0.5 psi. So the sink holds a 15 psi
fixture minimum (the usual UPC 608 figure, not read here) with about 25 psi at the header, even
with both running. Against the still-unmeasured street pressure above, that is the number to
compare. The 3.0 gpm case is worst-case; the dishwasher's fill rate is an assumption.

**BATH2 drain bay coordination, 2026-11-09.** The new y=186-inch TJI requires the BATH2-lavatory
and basement-bath hot (`PR-B-HW-SAUNA`) turns at y=188 inches. That hot crosses at x=176 (2026-12-21) to
separate its web bore from the x=200 cold trunk. The shower hot riser is y=189.5 and its
48-inch valve station stays fixed. `notes/bath2_shower.md` §5 gives the drain and framing
setout; manifold outlets and branch diameters are unchanged.

`mep.water_manifold_ports` holds one run per outlet. `haus route houses/catlin --manifold
EQ-B-HW-HEADER` re-lays the eight together; per-branch proposals for the workshop header ran
branches through `W-B-HALL-W`'s cavity and around the old furnace room, so the lanes were drawn by
hand (fixture-end legs kept) and graded by `haus check` (0 FAIL).

