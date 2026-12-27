# Balcony fascia-mount geometry

`RL-SG-BALCONY` is the Williams Colonial panel on Ultralox 3 inch fascia mounts. Nine posts
serve eight bays: seven straight mounts and two outside corners. Every corner bracket meets a
straight bracket across its panel, as the guide requires. The deck, fascia, mounts, rails and
pickets share the resolved deck plane. The bottom-rail clearance is 3 inches.

## The detail (2026-11-05, pads 2026-12-26)

- **Fastener:** four SD04964 5/16 × 6 inch structural screws per bracket, into SG ≥ 0.50
  backing. The stack is ¼ bracket + 1 KDAT pad + 4½ SYP = 5¾ inches, so the tip ends
  ¼ inch past the last ply.
- **Pads:** no bracket bears on PVC. TR-SG-FASCIA stops at all nine, and a 1 inch KDAT
  block, the fascia's full depth and the bracket's width (both wings at a corner), fills the
  gap. Rip it to a full 1 inch, paint every face, and seal both joints to the PVC
  (`Railing.fascia_pad_material`).
- **Backing:**
  - Flanks: the 2x12 KDAT rim plus two blocks tight to its inside face, in each bay beside
    the post's joist line.
  - Front: the edge joist plus two 20-inch sister plies inboard of each interior post, and a
    block to the next joist.
  - Rear: the flank rims oversail the plank by 1½ inches, so the end posts' rear screws
    hold 1⅜ inches (≥ 4D) to the cut end. The north edge joist is doubled into that
    oversail, which puts wood behind the upper rear screws (the rear flashing is now the
    house's band trim, `TR-SG-BAND-*`, clear above it). It runs in two pieces that break with the flashing beyond D-S-BALCONY's casing,
    where the door's own threshold outriggers cross the gap.
  - The movement gap to the cladding is now 1⅛ inches (2026-11-18; 1¾ before, 2¾ before that).
- **Corners:** FM244390 wraps the framed corner. Its outboard walls run full, and its
  inboard walls jog 45° onto flanges that start ⅞ inch past the fascia corner, leaving the
  post's corner open (product drawing). Its holes sit within 4D of the corner by the
  maker's own detail, so the resolver grades corner screws for reaching wood and not for end
  distance. The flank rims lap the edge joist's end, so the wrap sits on solid framing.
- **Post:** the stock 48-inch tube (post kit with cap), uncut. The post bottom is flush
  with the bracket bottom on its ⅛ inch insert, and the bracket top is ½ inch below the rim
  top. That gives 48 − 6 + ⅛ − 2 = **40⅛ inches** over the plank, against R312.1.2's 36.
  The height is derived in params from `post_tube_length`. The resolver refuses a post
  longer than the tube rather than shortening it.
- **Drip:** TR-SG-DRIP is four pieces, one per front bay, field-notched and sealed at each
  bracket's front leaf. The brackets still sit over TR-SG-APRON's upstand.
- **Bought beside each bracket:** the post kit with cap, the bracket screws,
  self-drilling post screws, and the post-bottom plug. All of it sits inside the per-LF
  railing rate.

`resolve/railings/fascia_backing.py` walks each screw through `FS-SG-BALCONY.members`. It
raises "misses its backing" unless the tip lands within ½ inch past the last ply contiguous
with the band (gap ≤ 1/16 inch). For a straight bracket it raises "end distance" under 4D to
the band's end.

## Hand check for the plan reviewer (no engine check)

The load is 200 lb outward at the top rail (R301.5), resisted by one straight bracket. Take
the pivot at the bracket heel bearing on the fascia, 8 inches below the walking surface:

- Moment: M = 200 × (40.125 + 8) = 9,625 in-lb.
- Screw rows are 5½ and 1½ inches above the heel, two screws per row. Elastic share:
  Σd² = 2(5.5² + 1.5²) = 65 in², so T(upper) = 9,625 × 5.5 / 65 = **814 lb per screw**.
- Capacity, using NDS 12.2-1 (lag screw) as the proxy for the 5/16 inch structural screw:
  W = 1800 G^1.5 D^0.75 = 1800 × 0.55^1.5 × 0.3125^0.75 = 307 lb/in.
- Thread in SYP is 4½ − ¼ tip = 4¼ inches. With C_D = 1.0 and C_M = 0.7 (wet service),
  W′ = 307 × 4.25 × 0.7 = **913 lb**. Ratio 0.89.

## Backing screws (2026-12-26)

The bracket pulls outward, square to the ply faces, so a ply screw works **along its axis**
(withdrawal and head pull-through), not in shear. Demand is taken about the foot of the 2x12
pack, 4¾ inches below the bracket heel: M = 200 × (40.125 + 12.75) = 10,575 in-lb. A tie 9½
inches above that foot (1¾ inches below the pack's top) takes T = 10,575 / 9.5 = **1,113 lb**.
Each ply joint is designed for all of T.

Screw: Simpson SDWS22400DB (4 inch, 2⅜ inch thread), square into side grain. IAPMO UES ER-192
rev. 11/10/2026, Table 7, DF/SP, read 2026-12-27: W = 179 lb/in, W_max = 425 lb, both already
the lesser of withdrawal and pull-through of a 1½ inch side member (note 7). C_D = 1.0;
C_M = 0.7 (wet; NDS Table 11.3.3, withdrawal and pull-through).

From either face of the 4½ inch pack, the joint 1½ inches in has the whole thread beyond it:
179 × 2.375 = 425 lb, × 0.7 = **298 lb**. The other joint has only 1 inch of thread beyond it,
so it is **not counted** for screws from that face. 1,113 / 298 = 3.7, so **4 from each face**.

- **Front interior posts (3):** 4 from the edge joist's outer face into the sisters, before the
  fascia and pad go on, and 4 from the inboard face of the inner sister. **8 per post.**
  4 × 298 = 1,190 lb per joint, ratio 0.94.
- **Flank posts (2):** the bracket's screws all land in one bay, so that bay takes all of T.
  **4 from the rim's outer face and 4 from the inboard block face, in each bay.**
- Table 39 (axial): 3¼ inch end distance, 2¼ inch spacing along the grain, 1⅜ inch edge
  distance and row spacing. A 10½ inch block takes two columns. Keep clear of the bracket
  screws. No screw goes into a block end.

## Not closed

- **Rear end posts (2):** each has one bay of blocks **5 inches long**, which cannot give 3¼
  inches of end distance, so no ply screw count is stated for them. The blocking needs
  redesign (a longer block or a sister) before framing.
- **Front corner posts (2):** no plies are added at FM244390 and no load path is worked.
- **The pack back to the joists:** the ply screws only join the plies. A block end or a rim on a
  joist end is end grain, so no screw count closes it. **PROVISIONAL, not drawn and not
  billed:** a tension tie at the top of each pack, on the joist or block that carries it away.
  Candidate: Simpson DTT2Z (DTT2SS in stainless), 1,825 lb DF/SP with 1½ inch wood, tested for
  guard posts (C-C-2021 p.295, updated 07/01/22; read 2026-12-27). That value is at C_D 1.6:
  × 0.7 wet = 1,278 lb, ratio 0.87. At C_D 1.0 it is 798 lb and fails (1.39), so the reviewer
  must accept the guard load as a ten-minute load (NDS Table 2.3.2). The ½ inch rod's washer
  also needs a place behind the pad. On the front, the tie puts the moment on a block whose far
  end is still on the next joist; the reviewer should confirm that path.

## Product evidence and display limits

- [Ultralox 2025 Product Guide](https://www.ultralox.com/wp-content/uploads/2025/06/Ultralox-Product-Guide.pdf),
  p.37 (**governs**). Wood fascia: 4 × SD04964 5/16 × 6 inch screws into SG ≥ 0.50
  blocking. 48-inch tube for the 42-inch system, cut to fit. Post bottom flush with the
  bracket bottom; bracket top ½ inch below the rim top. FM044300 straight, FM144390 inside
  and FM244390 outside corner, 6 inch overall bracket height; FM025900 foot block.
- The June 2024 fascia instruction PDF (5/16 × 4 inch through-bolts) now returns 404 and is
  **superseded**. Its bolts could not reach a block.
- [ESR-3485 Figure 10](https://icc-es.org/wp-content/uploads/report-directory/ESR-3485.pdf):
  3.036 inch pocket, ¼ inch section, 5.64 inch straight flange, 4.63 × 4 inch hole pattern,
  1 inch post screws. The report's fascia row is concrete only.

Threads, drives, head and washer thickness, the corner-hole inset, the corner jog, the
post-bottom insert and the foot-block contours are display geometry, named in
`FasciaMountSpec`. They are not a drilling template.

**Shallow-slope compatibility remains a product assumption.** The deck-following layout runs
at roughly 1.2°. Williams documents 30–40° for its stair panels, which does not establish a
shallow-slope rating for the level panel. Confirm the panel/clip combination before ordering.

Mounts, fasteners and foot blocks resolve once into body meshes, shared by model.json, the
viewer, glTF and IFC. Foot-block screws (2 inches) enter the fascia below the plank. Run
`npm --prefix ui run railing-review` after rebuilding model.json for the close-ups.
