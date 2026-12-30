# Bathroom lavatories, faucets and plumbing

Owner selections implemented 2026-10-24. Replaces the Swan/Arvo allowances and the kids'
quartz/Caxton assembly. [Powder-room support and fittings](main_bath1_basin_spec.md) remain
selected. `plan/lav_types.py`, `bath2_vanity_types.py`, `lav_ports.py` and `bath_finish.py`
hold the catalog; placed elements remain in `fixtures.py`.

*`FX-B-BATH-LAV`'s rows below are the old stair-foot bath's. Since 2026-11-25 it is a SEKTION 24 on
`W-B-SA-N` (centre x 132 1/2" since 2026-12-21).*

## Assemblies

Dimensions below are inches, width × depth. The IKEA footprint includes the ceramic top's
half-inch side overhang. SEKTION cabinets are 30 in. tall, 14¾ in. carcass depth plus fronts,
on a 2¼ in. ledger chase; the 24 and 30 in. assemblies retain their 18 in. room footprint.
Both 30 in. halves remain separate fixtures below **one 61 in. Corian top**, keeping two
bowls, two drains and two lavatory loads. The attic's separate Corian top is 24 × 18 in.

| Fixture | Primary / basin and top | Footprint | Rim AFF | Faucet / finish | Trap | Backing |
|---|---|---|---|---|---|---|
| `FX-B-BATH-LAV` | IKEA HAVBÄCK 36 matte beige + ORRSJÖN 37 | 37 × 21.75 | 36 | Indy KBF-1401SFS, stainless | RÄNNILEN 1-bowl | `BK-B-CW2-VANITY-*` |
| `FX-M-BATH1-LAV` | Duravit 07054500002 | 17.75 × 13.375 | 34 | B21010001U10, chrome | 707BN-1 | `BK-M-HS1-BASIN` |
| `FX-M-BATH2-SINK` | IKEA SEKTION base 15 + 30 + 15 x15x30 AXSTAD on legs (since 2026-12-29) + solid-surface undermount lavatory, 16 3/8 x 13 x 5 | 60 × 18 | 36 | Genta LX 6702, chrome | 707BN-1 | `BK-M-W3-VANITY-RAIL` |
| `FX-S-BATH1-LAV` | IKEA HAVBÄCK 36 matte beige + ORRSJÖN 37 | 37 × 21.75 | 36 | Genta LX 6702, chrome | RÄNNILEN 1-bowl | `BK-S-BA-E1B-VANITY-*` |
| `FX-S-SUITEBATH-LAV` | IKEA SEKTION base 15 + 30 + 15 x15x30 AXSTAD on legs (since 2026-12-29) + solid-surface undermount lavatory, 16 3/8 x 13 x 5 | 60 × 18 | 36 | Genta LX 6702, chrome | 707BN-1 | `BK-S-C2C-*` |
| `FX-S-VANITY-LAV1` | IKEA SEKTION 30x15x30 AXSTAD + solid-surface undermount lavatory, 16 3/8 x 13 x 5 | 30 × 18 | 36 | Genta LX 6702, chrome | 707BN-1 | `BK-S-BD-N-VANITY-*` |
| `FX-S-VANITY-LAV2` | IKEA SEKTION 30x15x30 AXSTAD + solid-surface undermount lavatory, 16 3/8 x 13 x 5 | 30 × 18 | 36 | Genta LX 6702, chrome | 707BN-1 | `BK-S-BD-N-VANITY-*` |
| `FX-A-STUBATH-LAV` | IKEA SEKTION 24x15x30 AXSTAD + solid-surface undermount lavatory, 16 3/8 x 13 x 5 | 24 × 18 | 36 | Indy KBF-1401SFS, stainless | 707BN-1 | `BK-A-HALL-S-VANITY-*` |
| `FX-A-STUDIO-BAR-SINK` | IKEA SUNNERSTA integral sink | 18 × 14 | 36 | Indy KBF-1401SFS, stainless | 707BN-1 | `SUNNERSTA frame` |

The basement and kids' bath each take IKEA US combo 396.344.35. It includes HAVBÄCK
305.740.11, ORRSJÖN 705.451.06 and RÄNNILEN 504.224.13.
[IKEA combo listing](https://www.ikea.com/us/en/p/havbaeck-orrsjoen-bathroom-vanity-w-drawers-and-sink-beige-s39634435/)

Buy one two-pack of black BAGGANÄS 803.384.13 per vanity. Center one 5⅝ in. pull
horizontally on each drawer front with the included washers. IKEA specifies 5 1/16 in.
hole spacing and 3/16 in. drilled holes.
[IKEA handle listing](https://www.ikea.com/us/en/p/bagganaes-handle-black-80338413/)

The theme parameter `finish.bath_theme` (`plan/bath_finish.py`) accepts `chrome` or `brushed-nickel`.
It swaps the five Genta LX 6702 faucets, all of the suite bath's metal (owner, 2026-12-26) and the master bath's
(owner, 2026-12-28) in one edit. The master bath's table is in [bath2_shower.md](bath2_shower.md) §5.

| Suite bath | `chrome` (built) | `brushed-nickel` |
|---|---|---|
| Tub trim and spout | Delta T14459 | T14459-SS, stainless: Delta makes no brushed nickel |
| Showerhead | Delta 52535 | 52535-SS, stainless |
| Entry bar | Moen YG0412CH | YG0412BN |
| Towel hooks | Moen YB0403CH | YB0403BN |
| Paper stand | Kingston Brass CC2101 | CC2108 |
| Mirror light | Hinkley 54623CM | 54623BN |

The suite's gold mirror frame and the other rooms' accessories, brushed nickel already, do not follow it.
The three utility Indy KBF-1401SFS faucets remain stainless; B.2 remains chrome. The declared
`brushed-nickel` variant demonstrates the switch. Invalid values raise `KeyError` at import.

**Chulton drilling gate** (the suite's until 2026-12-26; not used now)**:** Kohler's spec sheet K-REC39579-ASB (US-CA, 10-09-2026; read
2026-11-07, [PDF](https://techcomm.kohler.com/techcomm/pdf/K-REC39579-ASB_spec_US-CA_Kohler_en.pdf)) gives a top of **31 × 22 7/16 in.** and
**39 5/16 in. overall including the 4 in. backsplash**, so the top surface (the flood rim)
is at **35 5/16 in. AFF**. p.1 says "single pre-drilled hole" and the p.3 drawing shows one
hole, but the p.2 table says "Number of Deck Holes: 3, Center(s) 8"". Kohler's own sheet
contradicts itself: **confirm one-hole top on delivery**, which is what 6702 needs.
p.3 draws no stub stations; it draws a **General Rough-In Area 27 in. wide, 7 3/16 to
32 1/4 in. AFF** on the back wall. The house's 20/24 in. stubs (±3 in.) lie inside it, so
the three ports are EXACT house setout like the other lavatories (owner 2026-11-07).

## Connection stations

Plan x/y are project inches. Each cell lists **(x, y; z above finished floor)**. PipeRun
heights are authored above their filing storey's datum; ports use the fixture's storey.
The selected DRAIN station is the **wall/trap-arm stub**, rather than the basin outlet
inside the trap. Adjustable RÄNNILEN tubes or cut-to-fit tubular traps join the basin to it.
The resolver uses the body's actual mount base, including finished-floor build-up, then
adds local port z and converts back to the fixture storey datum. This keeps the plumbing
connection and the 3D port at the same height.

These EXACT ports are **chosen installation setout**, not claims that a maker publishes a
fixed trap height. IKEA's assembly instructions give adjustable plumbing, not fixed outlet
coordinates. The fabricated SEKTION/Corian bowls' mouths are 16⅜ × 13 in., centered across
each cabinet, with local y = -1⅛ in.; their faucet holes are 2½ in. off the back, leaving
the 2¼ in. faucet base clear of the bowl mouth. This moves those bowls ⅝ in. forward from
the earlier generic symbol. Those dimensions do not describe the purchased ORRSJÖN,
Chulton, or SUNNERSTA basins. Their bowl and faucet setbacks must be checked against the
physical products; the model massing is illustrative. Do not fabricate a bowl template
from those meshes.

| Fixture | Drain (x, y; AFF z) | Hot (x, y; AFF z) | Cold (x, y; AFF z) | Certainty |
|---|---|---|---|---|
| `FX-B-BATH-LAV` | (144.000, 218.250; 20.000) | (147.000, 218.250; 24.000) | (141.000, 218.250; 24.000) | EXACT setout |
| `FX-M-BATH1-LAV` | (53.500, 268.000; 20.000) | (50.500, 271.385; 24.000) | (60.000, 271.385; 24.000) | EXACT setout |
| `FX-M-BATH2-SINK` | (6.510, 188.250; 20.000) | (6.510, 185.250; 24.000) | (6.510, 191.250; 24.000) | EXACT setout |
| `FX-S-BATH1-LAV` | (116.745, 374.500; 20.000) | (116.745, 377.500; 24.000) | (116.745, 371.500; 24.000) | EXACT setout |
| `FX-S-SUITEBATH-LAV` | (212.750, 234.500; 20.000) | (212.750, 237.500; 24.000) | (212.750, 231.500; 24.000) | EXACT setout |
| `FX-S-VANITY-LAV1` | (22.375, 316.245; 20.000) | (19.375, 316.245; 24.000) | (25.375, 316.245; 24.000) | EXACT setout |
| `FX-S-VANITY-LAV2` | (52.375, 316.245; 20.000) | (49.375, 316.245; 24.000) | (55.375, 316.245; 24.000) | EXACT setout |
| `FX-A-STUBATH-LAV` | (164.625, 265.625; 20.000) | (161.625, 265.625; 24.000) | (167.625, 265.625; 24.000) | EXACT setout |
| `FX-A-STUDIO-BAR-SINK` | (152.500, 201.740; 20.000) | (149.500, 201.740; 24.000) | (155.500, 201.740; 24.000) | APPROXIMATE |

The standard installation stations are **20 in. waste and 24 in. supply AFF**. Resolved
storey-relative elevations also include each room's finished-floor thickness; the powder
bowl's 20 in. AFF drain is authored at 20.94685 in. above the main-floor storey datum.
`mep.fixture_port_connection` checks
serving run endpoints in plan and elevation (1 in. exact tolerance; 3 in. reporting band for
approximate ports). An approximate station always returns UNKNOWN. Authored drain overrides
more than 1 in. from the port fail independently. Carrier-wall drain snapping is retained.

Each lavatory has dedicated accessible angle stops. Shared isolation stops remain upstream.
The powder-room stops retain their existing tags. The house tubular trap is Dearborn
707BN-1, 1¼ in. 17 ga chrome brass with cleanout, plus a listed 1½ in. wall transition.
RÄNNILEN is accepted for ORRSJÖN under the owner's IKEA-US compatibility policy.

## Routes and room coordination

- Basement: ORRSJÖN remains centered at x = 12 ft. The 37 in. top fits the 39.94 in. run.
  Its 21¾ in. carcass/top envelope clears the WC's required envelope; the recommended
  lavatory front zone overlaps it and remains advisory. **ERV condensate now ends 38 in.
  AFF over the basin**, about two inches above its 36 in. flood rim, through a visible air gap.
  This avoids an unverified receptor behind the drawers and keeps the discharge accessible.
- Kids bath: 37 in. top extends ½ in. past each side of the 36 in. box; east wall and tub
  return remain clear. The cabinet-mounted towel bar/pad follow the actual cabinet side, below the top overhang. The electric
  cable polygon retains 2 in. cabinet clearance and its purchased 338 W cable.
- Alcove: both drain stubs are at real trap-arm height; the shared arm drops at its existing
  connection to the stack. The 30 in. bowl spacing and existing receptacle are retained.
- Suite (2026-12-26): 60 in. of cabinet on W-S-C2C from the north wall, one 61 in. Corian top, bowl centred.
  The top ends 10 1/4 in. short of the south wall. Plumbing is in the 30 in. cabinet; the 15 in. ones are storage.
- Attic: the existing floor drop is retained to avoid FO-A-HALL's trimmer and BM-S-BATH-E.
  A drawn 1½ in. upper branch reaches the new basin, with a revent at the north wall beside
  it, then joins the existing 2 in. branch. The 49 in. undrawn connection is removed.
  The upper branch crosses 2×4 studs within their bore limit and clears the exhaust riser.
- Bath2: the old hot riser moves out of the aisle. Terminal branches run in the west-wall
  service band; the new vent rises above the window head before offsetting north and tying
  into the powder-room vent. Terminal arms and under-floor branches remain distinct runs.

Bath2 and the suite stand on 4 1/2 in. legs with a toe kick; 30 in. of box and a 1 1/2 in. built-up Corian
edge keep the 36 in. rim. Their rail only steadies them, into the studs. Set the legs before the top is templated.
Rail/foot backing is explicit for every floating cabinet. Backing ends land on studs or wall
ends, rather than stopping at the cabinet edge between studs. SEKTION shelves remain
`included_in_host`; drawer cabinets and Chulton's own interior get no separate shelf banks.
The duplicated Bath2 faucet/bowl allowances are removed: role-tagged parts bill separately,
fabricated tops bill by area, and the faucet allowance buys five Genta, three Indy and one B.2.

## Source archive and remaining product facts

- The 36 × 21 × 25⅛ in. HAVBÄCK hangs from its supplied suspension rail. House sets the
  cabinet base at 8⅜ in. AFF, cabinet top at 33½ in. and ceramic rim at 36 in.
  [IKEA HAVBÄCK assembly AA-2400661-2](https://www.ikea.com/us/en/assembly_instructions/havbaeck-bathroom-vanity-with-drawers-beige__AA-2400661-2-100.pdf)
- [ORRSJÖN installation](assets/orrsjoen-sink-white__AA-2376395-4-100.pdf) and
  [RÄNNILEN installation](assets/raennilen-water-trap-1-bowl__AA-2141893-6-100.pdf).
  Ceramic overall basin envelope includes a deeper bowl below the 2½ in. deck rise.
  Neither sheet gives a fixed wall-stub AFF height or dimensioned bowl center setback.
- [SEKTION wall cabinet assembly](assets/ikea-sektion-wall-cabinet-install.pdf) and
  [AXSTAD care](assets/ikea-axstad-care.pdf). The US combinations are 694.614.71 (30 in.)
  and 594.645.35 (24 in., two doors); their kitchen listing is not a bathroom listing.
- [Moen 6702/6702BN specification](assets/moen-6702-spec.pdf): single-hole or optional 4 in.
  centerset plate, 3/8 in. compression, metal pop-up. Allow the published 2½ in. rear
  operating clearance when drilling fabricated tops.
- [Kraus Indy specification](assets/kraus-kbf-1401-spec.pdf) and
  [installation](assets/kraus-kbf-1401-install.pdf): 6¼ in. overall height, 5⅛ in. reach,
  4⅝ in. spout height, 23⅝ in. hoses and 3/8 in. compression; drain selected separately.
- [Kohler white Chulton dimensional image](assets/kohler-chulton-30-dimensions.jpg) and
  [spec sheet K-REC39579-ASB](https://techcomm.kohler.com/techcomm/pdf/K-REC39579-ASB_spec_US-CA_Kohler_en.pdf) p.1-3: rough-in area above; drain
  9 3/16 in. and faucet hole 3 3/16 in. off the top's back edge, on the centreline.
- SUNNERSTA: IKEA AA-1851897-11 and the US product page (art. 40313363) publish no bowl,
  drain or worktop station (read 2026-11-07). **Measure the owner's existing unit, then mark
  the ports EXACT**; until then they stay APPROXIMATE.
- [Dearborn cleanout trap catalog](https://www.oatey.com/products/P_041193054678/dearborn-114-in-brass-tubular-ptrap-with-cleanout).
  No manufacturer dimensional PDF obtained for 707BN-1; cut-to-fit wall connection is a
  house setout rather than a fixed factory dimension.

Manufacturer dimensions and missing facts remain distinguished in `Product.source`.

## 3D product portrayal

Generated assemblies show HAVBÄCK's matte beige frame, two flat drawers with black
BAGGANÄS pulls and 2½ in. ORRSJÖN ceramic top, AXSTAD's matte white recessed-panel
doors and Corian bowls. The ORRSJÖN bowl
mouths are approximate photo-based silhouettes; they do not establish fabrication cutouts.
The SUNNERSTA has an open white frame, steel work surface and stainless basin rather
than a closed cabinet and porcelain lavatory. Its sink rests on the floor-supported frame;
the fixture's 16 in. local base includes the visible waste and keeps its rim at 36 in.

The Genta and Indy have separate bodies, spouts and levers, using the archived sheets'
reach and height envelopes (8 7/16 and 6¼ in. above the deck). Fixture overall heights
include these faucet envelopes; vanity decks remain at 36 in. Chrome, brushed nickel and
utility stainless resolve through the selected materials in the viewer, GLB and IFC.
RÄNNILEN is represented by white plastic rear-routed waste; the house tubular traps are
chrome. Trap curves, bowl curvature and decorative profiles are illustrative, with plumbing
connections still controlled by ServicePorts rather than these visual meshes.
