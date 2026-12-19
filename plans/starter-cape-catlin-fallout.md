# Starter Cape: catlin fallout

Engine fixes from the starter-cape run that move catlin (`houses/catlin/` is not edited in that run). Each entry:
the check or test, before → after, the fix that caused it, and the code read that justifies it. A later catlin
session works this list.

Baseline: branch `starter-cape` at 79016a5af — `haus check houses/catlin`: 4582 pass, 0 fail, 170 not evaluable,
161 N/A, 16 advisory; `haus permit-check houses/catlin` exits 0.

## Wave tallies

| After | `haus check houses/catlin` | permit-check |
|---|---|---|
| Wave 1 (W1-A, W1-B) | 4583 pass, 3 fail, 172 not evaluable, 163 N/A, 16 advisory | exit 1 (vapour retarder) |

W1-A's N/A rules (plumbing, R315 garage, header, deck beam, roof diaphragm, deep slab) left catlin
byte-identical; the new N/As are W1-B's `siding_attachment` and `siding_roof_clearance` (no lap siding).

## Entries

### W1-B: `code.MN_1309_0702_vapor_retarder` (new) — 3 FAIL, 2 UNKNOWN

- Before: no rule. After: FAIL (error) on `EXT_2X6`, `EXT_2X6_BOARD_BATTEN`, `EXT_2X6_LP_PANEL`
  ("no Class I or II layer inboard of the studs"); UNKNOWN on `PLANT_EXT_2X6_HUMID` and
  `PLANT_EXT_2X6_HUMID_BOARD_BATTEN` (`pvc-panel` has no `vapor_permeance_perms`);
  PASS on `SAUNA_LINER_ON_EXT_2X6_LP` (foil polyiso, Class I). The permit item
  "Frame-wall interior vapour retarder" is blocking, so `haus permit-check houses/catlin` now fails.
- Code read: Minn. R. 1309.0702 replaces R702.7 with "A Class I or II vapor retarder is required
  on the interior side of frame walls in Climate Zones 6 and 7. Class II vapor retarders are
  permitted only when specified on the construction documents." The IRC Class III table does
  not survive, so catlin's exterior ccSPF does not exempt the wall by the letter
  (docs/local-code-notes/mn-irc-2018-cape-paraphrase.md).
- For the catlin session: name a Class II interior retarder (e.g. a vapour-retarder primer or
  smart membrane as its own `ControlLayer.VAPOR` layer), or get an AHJ reading on the
  ccSPF wall, then decide whether the item stays blocking. Author `pvc-panel`'s permeance.

### W1-B: `code.energy_prescriptive` above-grade wall rows — message only

- Before: "R-43.4 vs. R-21 required". After: "R-20+26 nominal, U-0.023 vs. R-20 or 13+5
  (U-0.057) required". Still PASS. MN energy is 2012 IECC Table R402.1.1 (CZ6 wood frame
  wall "20 or 13+5", nominal) or the Table R402.1.3 U-factor alternative.

### W2: shingle roof and Cape shell — no catlin result changes

- `haus check houses/catlin --plain --only all` against W1: same 4583 pass / 3 fail. The only new lines
  are N/A: the four `code.R905_*` (no shingle roof), `code.R806_3_vent_space` (truss attics and the
  unvented TJI roof fill no vented rafter bay) and `structural.ridge_published_span` (no ridge beam
  authors a published span row).
- Latent fix: `resolve/header_line_load._roof_tributary` still called the retired
  `LoadIndex._ridge_beam` after the multi-segment ridge change and crashed `haus site validate` on
  catlin; it now reads `_ridge_beams`.
- Guards kept catlin's framing unchanged: rake ladders (`framing/roof_rakes.py`) frame sawn rafters
  only (RF-HOUSE is TJI), and a post above lands a load stud only where its centre stands on the
  lower plates (a tee lapping the post's edge is not a landing).
