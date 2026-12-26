# In-wall backing — the height schedule and where it comes from

**House:** catlin
**Structure:** every `WallBacking` in `plan/backing.py`, `plan/backing_wet.py` and
`plan/plant_room.py` (74 bands).
**Written:** 2026-09-09. **Revised 2026-09-12**: the wet-wall plywood band became three 2x
courses (§4), and `advisory.wall_backing_bearing` was added (§5). **Revised 2026-10-10**:
backing follows a designated body, and a grab-bar course stands only at a tub, shower or WC
(§4).
**Oracle for:** nothing. This is a **sources note**, not a calculation note — there is no
arithmetic here to reproduce, only a set of heights and the authority behind each one.
`advisory.wall_backing_present` grades coverage against it; no engine table repeats it.
TP-holder backing is in `plan/backing_bath_accessories.py`; towel support is in
`plan/backing_towel_accessories.py`. `advisory.wall_fixing_support` checks every declared
mounting post against emitted framing. Vanity-mounted bars use internal plywood pads and
through-fastened plates; their cabinet host and explicit placement are checked separately.
**Companions:** `notes/interior_selections.md` §"What has to reach a trade before a wall
closes" — the prose this file finally makes buildable.
**What is asked of the reviewer:** confirm that each height below is the one *this* family
wants, and that the fixtures with no grab course (§4) are the trade you mean to make.

> ⚠ **This is the only irreversible item in the house.** Every other decision here can be
> revisited with a screwdriver. Retrofit backing after tile is $1,500–4,000 per wall.

> ⚠ **Almost none of this is code.** Do not let the presence of a citation column suggest
> otherwise. See §2.

---

## 1. The height schedule

| Item | Band | Where the number comes from |
| --- | --- | --- |
| Grab bar | 32" to 39 1/4", 2x8 nominal min, flush with framing | CRC R328.1.1 |
| Grab bar (bar centreline) | 33"–36" | ADA 609.4 |
| Mirror / medicine cabinet | blocks topping at 40" and 76" | Fox Cities Habitat QRG ch. 10a |
| Towel bar | block topping at 60" (bar lands 48"–54") | Habitat QRG ch. 10a |
| *(this house)* bath courses | 32"–39 1/4", 44"–53 1/4", 72"–79 1/4" | §4 — CRC R328.1.1 plus two chosen heights |
| Toilet paper holder | selected Catlin hardware: 5½″ band centred at 26″ AFF, cut to actual stud bays | `plan/backing_bath_accessories.py` |
| Kitchen upper cabinets | ~54" (36" counter + 18" clear) and ~84" for a 30" box | NKBA 2023 Planning Guidelines |
| Wall-hung vanity | bracket band under a 32"–34" top | manufacturer rough-ins |
| Closet rod | 66" single; 80" / 40" double | trade practice |
| Handrail | 34"–38" above the nosings | IRC R311.7.8 |
| TV mount | screen centre 42"–48" | trade practice — **not** 60" |

The Habitat numbers are a production spec rather than an opinion, which is why they are
preferred over the many contradictory blog figures: they are what a builder hands a framing
crew, and all of them are 2x6 laid flat.

## 2. What the code requires, and what it does not

**Required.** A handrail or guard carries **IRC Table R301.5**'s 200 lb concentrated load,
applied in any direction at any point along the top — adopted by Minnesota as the 2020
Minnesota Residential Code through Minn. Rules ch. 1309. The IRC states the load and
prescribes **no attachment detail at all**, so the blocking behind a rail is discretionary in
form and mandatory in effect.

> ⚠ The 200 lb load is **Table R301.5**, not R311.7.8.5. R311.7.8.5 is *grip size*, and the
> subsection numbering moves between editions — cite the table.

**Not required, anywhere in a Minnesota single-family house.**

* ADA does not reach a private residence; it governs public accommodations and government
  facilities. Its 609.4 (33"–36") and 609.8 (250 lb) are the numbers everyone borrows.
* The 250 lb grab-bar load is **IBC 1607.7**, whose one- and two-family exception reduces
  handrails and guards to the 200 lb case. The IRC sets no grab-bar load whatsoever.
* The A117.1 "reinforcement in lieu of grab bars" allowance is a multifamily / Group R
  accessible-unit rule.
* No Minnesota amendment analogous to CRC R328 was found. Confirm with DLI before relying on
  that as a *negative* finding.

**So the geometry above is borrowed, and California's is the version worth borrowing.**
CRC **R328.1.1** requires grab-bar reinforcement in dwellings: not less than 2x8 nominal,
32" to 39 1/4" above the floor, flush with the framing; continuous in a shower; continuous at
each end and the back wall of a tub; both side walls of a water closet, or one side plus the
back. It is the best-written statement of this requirement in any US code.

This is why `advisory.wall_backing_present` is ADVISORY and says whose number it is. A
preference dressed as code trains the reader to ignore the code findings too.

## 3. Not fireblocking

IRC **R302.11** is a *draft stop* that fills the cavity edge to edge. Backing is a *fastening
target* laid flat on the stud face. They are different members and a block that satisfies one
rarely satisfies the other.

R302.11's horizontal rule bites at intervals **not exceeding 10 ft**, so an ordinary 8' wall
triggers none — every horizontal 2x in a catlin bathroom is backing, not fireblocking. The
places it would bite here are the walls over 10 ft and, more sharply, R302.11 item 2's
soffits and dropped ceilings and item 3's stair-stringer tops and bottoms.

Since 2026-10-13 the engine models R302.11 at one place only: a floor chase stacked through two
or more decks (`FloorOpening.fireblock`, graded by `code.fireblock_chase`; catlin's NW chase).
Wall-cavity, soffit and stair-stringer fireblocking stay un-modelled, and nothing in
`plan/backing.py` changes that; they are the framer's and the inspector's to carry.

## 4. What this house bought

Until 2026-09-12 every wet wall carried **one continuous 3/4" Structural 1 plywood band,
48" tall, 32"–80" AFF** — 17 of them, 106 LF + 8 LF ordered, about 13 sheets. It is retired.
**Every one of those walls puts gypsum straight on the studs** (5/8" then; 1/2" since the
2026-10-23 wall board policy), so a 3/4" sheet either
stands proud of the finish plane or is let into them; §5 of this note used to claim the
second, which for a 48"-tall band means routing a 3/4" × 48" dado across roughly 65 studs.
Nothing draws that and nothing prices it. The three courses below are laid flat and **fitted
between the studs** (and butt a post standing in the wall), which is what the kitchen rails have always meant by "2x8 flat": nothing
stands proud, nothing is dadoed, and the framer cuts to the bay.

### The three bath courses

| Course | Profile | Bottom | Top | What it answers |
| --- | --- | --- | --- | --- |
| `-GRAB` | 2x8 | 32" | 39 1/4" | CRC R328.1.1 verbatim — 2x8 nominal min, 32"–39 1/4", flush with the framing |
| `-MID` | 2x10 | 44" | 53 1/4" | mirror bottom cleats, `FURN-M-BATH2-CAB`'s 48" rail |
| `-HIGH` | 2x8 | 72" | 79 1/4" | mirror top cleats, the closet wire shelf's 80" clips |
| `BK-M-HS1-HIGH` | 2x8 | 78" | 85 1/4" | exception: the TÄNNFORSEN pair's suspension rail (~83") |

**The policy since 2026-10-10: backing follows a designated body.** Until then these were
three standard anchor heights on 16 wet walls, authored where a screw *might* land. That put
~725 LF of band in the house, ~280 LF of it with nothing in front. Now a band stands behind
something the model hangs, stands or rails against the wall. It covers the whole stud bays
around that thing, ends on stud faces, and runs full length only when it would cover about
2/3 of the wall anyway. A `-GRAB` course stands **only where a tub, shower or WC does**, read
off the wall the fixture's footprint is against and never off `Fixture.wall_ref`. That
leaves 14 bath courses (was 49). Where a `-MID` or `-HIGH` course already backed a mirror or
cabinet, it stays and is renamed for that body.

Fixtures with **no grab course** today, by geometry: the two Sterling tub-showers
(`FX-S-BATH1-SH`, `FX-S-SUITEBATH-TUBSH`) have **factory backers, no framing**: a bar goes only
on the wall set's own backers (§4a). `FX-B-BATH-WC` and `FX-B-BATH-SH` (`W-B-SA-N`, `W-B-CS3`) and
`FX-A-STUBATH-SH` were declined by the owner on 2026-12-06, as was the suite WC's side wall.
Each is a band to add if a bar is wanted there later. Added that day: `BK-S-W1-GRAB` behind
`FX-S-BATH1-WC` (three bays, 31 3/4" AFF so the window bay's 2x8 fits tight under
WIN-S-BATH-W's rough sill) and `BK-M-HS1-GRAB-S-V` for BATH2's vertical bar (§4a).

**Tub flange nailers (not grab courses).** `FX-S-BATH1-SH` and `FX-S-SUITEBATH-TUBSH` are the same
Sterling insert, flange top 74 1/4", so each has a 72"-75 1/2" 2x4 course for it. BATH1's
(`BK-S-N3-TUB-NAILER`, `BK-S-CH-W-TUB-NAILER`) are furred, the flange standing off the studs; the
suite's (`BK-S-SN3-TUB-NAILER`, `BK-S-C2C-TUB-NAILER`, `BK-S-STE-TUB-NAILER`, 2026-11-28) are fitted
blocks, the flange lying on the board; C2C's south bay is the mirror's `BK-S-C2C-HIGH`.

**What it gains beyond the flat wall.** A per-bay block can be omitted or shifted at the bay
a shower valve and its risers occupy. A continuous sheet cannot, and §5 flags that overlap as
ungraded.

**Only one of the four anchors the old prose named is finish backing.** The valve body, the
tub spout and the shower arm are the plumber's **rough-in blocking**, set with the rough-in.
Only the grab bar is this file's business.

**Take-off after the 2026-10-10 trim:** 2x8 blocking 356 LF ordered (was 624), 2x10 24 LF
(was 106), 2x6 26 LF (was 28). About $880–1,425 off the framing range. `prices.toml` keeps
the two retired plywood rows at 0 LF.

## 4a. Grab bars (2026-12-06, owner)

A young family: buy what is cheap now and costly later, not an aging-in-place fit-out.

**Sterling tub-showers (S-BATH1, SUITEBATH).** Both inserts (71370116 left, 71370126 right) use
wall set **71374106**, tongue-and-groove with **Aging in Place backerboards**. Its p.2 note:
"Attach grab bars at the specified backerboard locations only." Each tub takes one Sterling
**80001018-N** (18", brackets 12"–15 1/2" c-c, ASTM F446, no load published), billed as a part of
the fixture type. No framing: the backer is in the panel.

![Sterling 71374106 backer zones, transcribed from the 71370116 sheet p.2](assets/sterling_backer_zones.svg)

Transcribed from p.2 (drawn once, unmirrored, on both sheets; not to scale):

| Wall | Backer | Position |
| --- | --- | --- |
| End | vertical strip at the front (apron) edge | 20" to 38 1/2" above the datum line |
| End | short horizontal pad, lower, near the front | about 12 1/2" above datum, 5 1/4" in (read off a small figure) |
| Back | four Ø5" discs | columns 24" c-c, the first 16 1/2" off the end; rows 7" and 15" above datum |

**Datum.** The dimensions run from the line where the panels seat on the bath, which the
same view puts **17 1/2" above the floor**, so the end strip is about 37 1/2"–56" AFF. The
80001018 fits it vertical (12"–15 1/2" in an 18 1/2" strip).

**Which end.** The entry bar goes vertical at the front edge of the end wall **away from the
valve**, which in both rooms is the step-in side with the open floor: in S-BATH1 the east end,
whose panel nails to the millwork return (FT-BATH1-SHELF-1630); the valve end at W-S-CH-W has
the WC in front of it. In the suite the west end at W-S-STE, on the door side; the valve end at
W-S-C2C has the lav in front of it. The sheet draws one end wall and does not say which; if
the far panel has no strip, the bar goes at the valve end instead. That is read off the panels
at install and changes no framing or order (one bar per tub either way). The datum is
confirmed: the sheet's 7" and 17 1/2" dimensions both end on the top-of-rim line (re-read
2026-12-06). Sterling publishes no load rating for the 80001018, only ASTM F446.

**BATH2 shared vertical bar.** `FURN-M-BATH2-GRAB`, a Moen Align YG0424CH (24", chrome, to
match the TP holder), vertical on W-M-HS1's south face in bay B (studs x 40/56), centre x 51".
Flanges at 33" and 57" AFF: the lower on `BK-M-HS1-GRAB-S` (32"–39 1/4"), the upper on
`BK-M-HS1-GRAB-S-V` (53 1/2"–60 3/4", above MID-S's 51 3/4" top). It clears the WC's 15"
side line (x 45) and the cabinets (x 48) and stands short of the tub deck face (x 58.6).
It is a pull for rising off the WC and a steady over the deck at the tub head. **It is not
ADA side-wall geometry and cannot be:** the tub side is open deck and the west wall holds
WIN-M-BATH2. 24" is the mounting centres (Moen names its bars by centres: the Iso sheet
spc14389 gives 24" nominal = 24" centres, 27 1/4" overall, as Align's listings do); rated 500 lb
pull into studs or blocking.
`PR-B-HW-BATH1`'s stub at (50.5, 266.25) tops at 25" above the main datum, 7 1/2" under the
GRAB-S block, so the lower flange's screws meet no pipe.

## 5. Not done, and why

* **Handrail backing is authored only where a support misses a stud.** A raked rail cannot
  take a level band, but its supports are discrete. Since 2026-10-09 the rail-to-wall
  association is solved (`resolve/railings/wall_contact.py`: the parallel finish face, across
  storeys). Opening-aware mounting checks now reject hardware that cannot reach solid wall.
  `BK-G-W-RAIL-FOOT` and `BK-S-E1-HANDRAIL-FOOT/-JAMB` back the garage rail foot and the
  attic rail's supports beside WIN-S-STUDY3; `BK-M-STRW2-RAIL-TOP` retired with W-M-STRW2 on 2026-10-13,
  when the rail's top return moved onto W-M-STRW's corner studs
  (`notes/titanium_handrail_backsplash.md` §3). **Still open, and it is the item with a code
  load behind it (§2):** no check grades a support against the stud or block behind it —
  `advisory.wall_backing_present` reads placeables, not railing supports.
* **Backing capacity is not computed anywhere.** Whether a 3/4" plywood band carries a 250 lb
  grab bar is an engineering question and belongs to a named register item (decision #65),
  not to a check with no load to compute against. `advisory.wall_backing_present` grades
  *coverage*, the discipline `mep.deck_equipment_support` already keeps.
* **Nothing grades a band against a pipe or a wire.** `structural.member_interference` reads
  members only, and there is no member-versus-`PipeRun` check in `checks/mep/`. A course at
  44"–53 1/4" in a wet wall passes straight through the plane a shower valve and its risers
  occupy, at 0 FAIL, and a reader should not infer that silence means clearance. What the
  three courses change is the *remedy*: a 2x fitted between studs can be omitted or shifted
  at the one bay the valve occupies, and the framer decides that at the wall. The continuous
  sheet that used to stand here could not be, which is part of why it is gone (§4).
* **A band's ends are graded; its middle is not.** `advisory.wall_backing_bearing` (added
  2026-09-12) requires both ends of every resolved band run to land within 1" of a stud face
  or at the wall's own end, because a block with a free end is nailed at one end only. It was
  written against a real defect: `BK-G-W-RAIL-FOOT` was a 12" block in a 24" o.c. bay that
  lapped one stud by 1/4" and floated 10 1/4" clear at the other end, at 0 FAIL. It is now
  cut to fill its bay, 192 3/4"–215 1/4". The check says nothing about what the band spans
  between those ends, and nothing about capacity.

## 6. Sources

* IRC Table R301.5 / R311.7.8 as adopted — Minn. Rules ch. 1309; City of Anoka MN residential
  handrail handout.
* CRC R328.1.1 — aging-in-place grab-bar reinforcement.
* IBC 1607.7 — loads on handrails, guards, grab bars.
* 2010 ADA Standards 609.4, 609.8, 604.5, 604.7 — US Access Board.
* Fox Cities Habitat for Humanity, "Blocking for Bathroom", QRG ch. 10a, Jan 2025.
* NKBA Kitchen & Bath Planning Guidelines, 2023.
* IRC R302.11 fireblocking — ICC; City of Austin MN residential fireblocking handout.

## Mirror selection amendment — 2026-10-22

`plan/mirrors.py` adds the selected mirrors' support bands. Its lower courses support the
body mounting elevations; its separate hanging courses follow the manufacturer rails.
The Kohler arch rail sits about 9 3/16 in. below the head, requiring backing around
64.8 in. AFF, rather than the historical generic 72-inch course. `BK-S-BD-N-MID` starts
at 40 in. for the two 42-inch mirror bottoms. Karlie junction boxes receive their own
bands, and the attic fixture box fastens to the 168-inch stud with a 5/8-inch offset behind
its backplate; a high horizontal band would be omitted at the raked wall's low end. Full installation
heights, factory sources, and drawing: [mirror selections](mirror_selections.md).
