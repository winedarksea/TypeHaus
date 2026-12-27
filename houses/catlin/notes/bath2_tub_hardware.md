# Bath2 tub hardware — 2026-10-22

![Dimensioned plan and east-wall elevation](assets/bath2_tub_hardware_review.svg)

The Kohler Underscore **K-1130-W1-0** (60 × 32 rectangle, since 2026-10-22; K-5713-W1 oval
before) sits in the deck enclosure. Moen Align T393 chrome
trim replaces the Delta Trinsic filler, using Moen 4794 rough-in. The filler mounts on the
constructed deck, independently of the tub brand. Two Align YB0424CH bars sit side by side
above the tub. Bath2's plumbing fittings and bathroom accessories are chrome; genuine
stainless cabinet pulls remain stainless. Other rooms retain their existing selections.

## Location and fit

Coordinates below are house-plan inches; elevations explicitly distinguish the storey
framing datum from finished floor, which is 1½ in. above that datum.

| Item | Location / dimension |
|---|---|
| Tub and filler centerline | x = 78.49 in. |
| Tub center | y = 232.615 in.; rim x 62.49–94.49, y 202.615–262.615 |
| Filler hole line | y = 200.41 in., unchanged |
| Filler envelope center | x = 78.49, y = 203.800625 in.; faces north |
| Filler mounting plane | 22¾ in. above framing datum = 21¼ in. AFF |
| Handle holes | x = 73.49 and 83.49 in.; 10 in. centers |
| Outlet center | x = 78.49, y = 207.66 in.; 2.61 in. inside the 55 1/8 in. basin top |
| Trim envelope | 15 15/16 × 9 1/32 × 6 13/32 in. |
| Bar centers | y = 218.615 and 246.615 in.; both 54 in. AFF |
| Bar hardware | 25.34 in. overall, 24 in. mounting centers; 2.66 in. between bars |
| Loaded towel allowance | 28 in. drop, 4½ in. wall projection; bottom at 26 in. AFF |
| Towel bottom above tub rim | 4¾ in. |

The manufacturer's drawing distinguishes **7 29/32 in. overall spout reach** from
**7¼ in. to the outlet center**. The spout's overall height is 6 13/32 in.; its outlet
underside is 3 23/32 in. above the deck. These replace the old representative Delta arch.
Uncalled-out tube diameters remain visualization approximations.

The closed levers point outward and their full quarter-turn sweeps clear the center spout.
The escutcheons and 1¼ in. rough holes fit on the foot ledge, south of the shell's outer
rim. The Bask receptacle is now at the head, far from them. The foot bay also holds the end
drain and K-7272, so check the 4794 body against the overflow elbow with the parts in hand. The holes
retain the original ledge station rather than moving with the center of the new envelope.
The 4794 accepts the modeled 2¼ in. rough deck plus ½ in. finish, and includes cold-expansion
PEX adapters for the house's PEX-A supply. Its 13 gpm at 45 psi is a valve rating, not an
installed-flow prediction.

Supplies (2026-10-31): `PR-B-FILLER-CW`/`-HW`, 1/2" PEX off the cold and hot trunks under the
foot, rise inside the trim's footprint between `W-M-TUBDK-S` and the shell to the 4794's two
inlets (hot on the bather's left, `FX-MOEN-ALIGN-ROMAN`'s ports; their depth is an allowance,
the 4794 sheet gives none). Both name the tub, whose fixture-unit row is the filler's demand.
Each riser carries a quarter-turn stop 10 in. above the framing datum
(`PA-M-BATH2-FILLER-STOP-CW`/`-HW`), so a cartridge change does not shut off the house. Through the closet
panel the hot one is 17 3/4 in. from the panel's face and the cold one 30 in., about the reach to the
4794's cold inlet. Turn their levers toward the panel, and try both by hand before the walls close.

## Supports and service handoff

Four towel-bar posts use three SPF 2×6 backing blocks, all flush with the bathroom stud
face and centered at 55½ in. above the framing datum. The middle block supports the two
inner posts. Actual clear bays are y = 244.75–259.25 and 228.75–243.25 on W-M-BA2E,
and 192.75–207.25 on W-M-BA2E2. The southern post crosses the authored wall split at
y = 216 in.; both wall segments are the same continuous physical plane.

The fixing check follows that connected, coplanar continuation and reports its actual wall.
It does not borrow wood across a gap, an offset face, or the opposite staggered stud row.
Loaded-towel, backing/stud, and backing/service intersections are checked in regression tests.

Order **T393 and 4794 together**, and include an ASSE-conforming temperature-limiting device.
Moen's sheet identifies separately purchased 104465 as ASSE 1070 certified. The filler price
includes a $100–200 material allowance for this device and its fittings; that is an allowance,
not a vendor quote or an additional routed valve element.

**Service is from behind the tub (owner, 2026-12-26)**, so the Corian apron has no leaves and
nothing in the bathroom has to stay clear of them. Each panel is site-built
(`plan/tub_access_panel_types.py`): ½ in. painted MDF, flush with the wallboard, gasketed, on four trim screws.

| | Hall, behind the head | Closet, behind the foot |
|---|---|---|
| Panel | `FURN-M-BATH2-TUBDK-AP-N`, 21⅛ × 15⅞ in. | `FURN-M-BATH2-TUBDK-AP`, 14⅝ × 14⅞ in. |
| Framed hole | `AO-M-TUB-HEAD` in W-M-HS2, 20¼ × 15¼ in., x 75–95¼ | `AO-M-TUB-FOOT` in W-M-BA2E2, 14¼ × 14¼ in., y 198½–212¾ |
| Clear, panel off | 20¼ × 15¼ in. | 13¾ × 14¼ in. |
| Bottom | on the base, 3½ in. above the finished floor | the same, behind the low rod's clothes |
| Reaches | Bask power supply and its outlet | end drain, K-7272 and the 4794 |

- **Why the hall:** Kohler's K-1130-W1 sheet (p. 3) draws its 20 × 15 in. minimum panel behind the
  lumbar end, facing the power supply and junction box; the guide (1196030-2-E, p. 4) wants a panel
  for servicing the supply or heater. The keypad is on the rim, so the panel is for repairs only.
- **Fit:** the panel cannot go further west than BATH1's wall, so it stands about 7 in. east of the
  tub's centreline, and its east ½ in. is behind the laundry wall's board.
- **Setting:** hold the wallboard ½ in. back from the hole at the top and sides, so the panel lands on
  the framing and finishes flush. The closet hole's north edge is the room's corner: there it lands on
  a ½ in. stop inside the hole.
- **Why site-built (owner prefers flush, 2026-12-26):** no stock panel read gives 20 × 15 in. clear in
  the hall hole, and a stock flange (1¼ to 1½ in.) fouls the corner and the base at both. The closet
  could take a stock 14 × 14 (Oatey 34056, about $20) only if its hole, vent and drain tee moved 2 in.
- **Bask outlet:** a plain receptacle, 9 in. west of the hall hole and reached by arm (owner accepts). Its GFCI is
  the panel's breaker (`CKT-BATH2-TUB`), so a trip never needs the panel off.
- **Framing:** both walls are nonbearing. A 2-2×6 head and a 2×6 sill nail between two full-height
  studs, no jacks. In the hall those studs stand just inside the end studs of the walls each side.
- **Tub vent:** `PR-M-BATH2-TUB-VENT` rises 8 in. south of where it did, clear of the closet hole, and
  offsets back on two 45s from 60 in. up. It bores that hole's south stud.
- **Before the walls close:** demonstrate access to each valve nut, hose release, drain connection,
  Bask plug and power supply with the actual parts installed, and keep the insulation out of both
  service paths. The model does not represent the rough's complete hose and manifold geometry.

The K-1130-W1 sheet publishes the 59½ × 31½ in. cutout and the 20 × 15 in. heater-end panel;
the carton template and delivered Moen trim still govern final drilling.

## Reviewer points, 2026-10-22

Checked against Kohler's sheets (K-5713-W1 rev 10-08-2026, K-1130-W1 rev 10-14-2026).

| Point | Verdict |
|---|---|
| 32" tub gives more legroom (42" vs 39-9/16") | Not against *our* tub: the K-5713-W1 oval bottom is 43 × 25⅝ in.; the 1130 is 42 × 23½. Switched anyway for a 3¾ in. narrower deck, a published cutout, a 34° backrest and 17⅛ in. of water (81 gal; 57 gal hot against the 80-gal HPWH). The deck face now sits on the shower's front-glass line. |
| Clearflo slotted overflow required | Already selected (K-7272-CP); the 1130 lists the same. |
| Service panel adjacent to the heater | Correct; the old panel and outlet were in the foot bay, 40+ in. from a head-end supply. Fixed as above. |
| Underscore with integral alcove apron | Not worth it. The heated alcove is 60 × 30 (K-1121-RW/LW); it needs end walls both ends (the south end is the open shower), a wall valve instead of the deck filler, and loses the foot ledge the glass stands on. Cheaper, not better. |

Filled with a 200 lb bather the 1130 is ~72 psf over its plan (60 for the oval). The
blocking and sister in `params/main_deck.py` stand; the engineer of record confirms.

## Orderable finishes and costs

Bath2-only chrome variants: two YB0403CH hooks (shower side, and the hand towel over the
vanity since 2026-12-26), YB0408CH paper
holder, Delta Arvo 15840LF lavatory faucet, and Kohler K-7272-CP drain/overflow. The shower
retains its previously selected chrome head and Delta thermostatic trim.

Chrome describes a finish. Moen specifies zinc for the bath towel bars and hooks. These are not solid-stainless
assemblies. Product identity lives in the catalogs; material and installation allowances
live in `prices.toml`. The tub drain remains included in the tub allowance; the Arvo remains
in the plumbing faucet allowance, so neither is billed twice.

Moen's live shop data on 2026-10-22 listed T393 at $534.84 and 4794 at $169.44; the rendered
T393 page showed $501.40. The filler material band covers both plus the limiting-device
allowance. Chrome hardware unit prices were $75.20/bar, $51.20/hand bar, $34.44/hook,
and $62.76/paper holder, before shipping and tax. Reconfirm at ordering.

## Sources and regeneration

- [Moen T393 dimensional drawing](https://assets.moen.com/shared/docs/product-specifications/t393sp.pdf)
- [Moen 4794 rough-in specification](https://assets.moen.com/shared/docs/product-specifications/4794sp.pdf)
- [Moen towel bar specification](https://assets.moen.com/shared/docs/product-specifications/yb0424sp.pdf)
- [Moen hand-towel bar specification](https://assets.moen.com/shared/docs/product-specifications/yb0486sp.pdf)
- [Kohler heated-bath installation guide](https://techcomm.kohler.com/techcomm/pdf/1196030-2.pdf)
- [Kohler K-1130-W1 specification](https://techcomm.kohler.com/techcomm/pdf/K-1130-W1_spec_US-CA_Kohler_en.pdf)
- [Chrome Arvo faucet](https://www.deltafaucet.com/bathroom/product/15840LF.html)
- [Chrome Clearflo drain](https://www.kohler.com/en/products/bathtubs/shop-bathtubs-shower-drains/clearflo-slotted-overflow-bath-drain-7272?skuId=7272-CP)

Regenerate SVG and PNG from the repository root:
`.venv/bin/python scripts/render_bath2_tub_hardware.py`.
