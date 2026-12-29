# Owner wood supply against demand — 2026-10-16 (sauna rows re-read 2026-11-25)

The owner's log pile, and what `haus millwork` asks of it after the red-oak reassignment
(the "white oak" was red oak). Demand is read off `haus millwork houses/catlin`, rough board
feet with its width and length allowances. **Supply is an estimate to replace with the
sawyer's tally**, not a measurement.

## How the gross volume is estimated

International 1/4" log rule, 8' logs, two 4' sections tapering 1/2", small-end diameter
taken as DBH − 2":

    BF = 0.905 × Σ (0.22 D² − 0.71 D)   over D and D + 1/2

Usable is ~75% of gross for heart defects and checking, ~60% for locust (heartwood only, no
sapwood). Large basswood and aspen often have hollow or rotten hearts, so their tally decides
the sauna.

## Supply against demand

| species | logs (DBH) | gross bf | usable bf | demand bf | flag |
|---|---|---|---|---|---|
| red oak | many | unlimited | — | ~420 (re-read 2026-12-29, was ~1,490: the second floor and stair landings are store-bought strip) | none; all oak window stools use bought white oak since 2026-10-18 |
| ash | 15", 12", 16" | ~144 | ~108 | ~113 (table 52, counter 37, five living-room stools 25) | **short by ~5 bf: one more ash log still advised.** Boards run to ~11" (quartered ~4–6"), so the counter (three boards since 2026-10-20), table and stools are all glue-ups; the one 114 5/8" slab needs a 10'+ log, not 14' |
| locust | 12", 14" | ~73 | ~44 | ~18 (sauna base 3: 6.8 LF along the aisle since 2026-11-25; four stools 7; bath shelf nosings and face strips 8) | covered without the extra logs: bath shelves use plywood with locust nosings, and all kitchen stools are quartz (2026-10-18). Fallback for the nosings: `cherry-shelf-4q`, then bought white oak |
| elm | 20", 20" (lengths unconfirmed) + ~24" DBH being harvested 2026-11 | ~218 + ~205-225 (24" tree, one 10'-6" butt log) | ~164 + ~155-170 | ~190 (slats and plates 91.5 on 6/4, mantel 13, posts 85), plus ~22 slat overage | **covered once the 24" tree is milled**, provided the logs are long enough. Slats need logs bucked 10'-0"-10'-6" (103 11/16" finished, ~108" rough; an 8' log yields none), the posts 10'+. The 24" butt log covers the screen and mantel; the posts take the 20" logs only if they are 10'+. 6/4 rough since 2026-11-27 for straightening margin; mill ~25% extra slats to reject movers |
| cherry | unknown | — | — | suite stools and bedroom-face door casing only | Confirm the stack against the current millwork schedule. Base is bought painted pine (2026-10-19); headboard is bought MDF and S4S poplar (2026-10-20), removing the former ~65 bf wainscot demand. |
| white oak (bought) | — | — | — | ~54 (19 stools, 5/4) | order ~60 bf of 5/4, select heartwood widths of 11"+; includes hall/stair stools since 2026-10-18 for condensation resistance |
| cedar (owner) | "a little" | — | — | ~34 (D-B-SAUNA's flat jamb 22.5 and casing 9.6, six 8' boards; the stool 2) | clear heartwood, no knots; **confirm "a little" covers six 8' boards (three of them 10" wide for the jamb)**, else the casing goes back to locust (one line in `plan/millwork.py`) |
| basswood | 24", 17", 16" | ~304 | ~228 | ~286 (wall liner 247.5, bench slats 38.6: 14 slats x 80 9/16 + 3 on the step) | see below; re-read off `haus millwork` after the 2026-11-25 re-lay (deck cut lists 7 slats + 7 bearers each, reading platform 0 ea) |
| aspen | 16", 12" | ~91 | ~68 | ~61 (the ceiling liner, 55 SF) | see below |
| willow | 14.5" | ~48 | ~36 | none since 2026-10-18 (was the ceiling) | not used in the sauna |
| Douglas fir (bought) | — | — | — | ~15 bearers (14 at 28", 2 at 10"; net, since the 2026-11-25 re-lay) + ~30 allowance (legs, stretchers, recliner, heater fence) | bought KD 2x4/4x4; off `haus millwork` |
| walnut (bought) | — | — | — | ~79 | bought, priced in `[placeables]` |

## The sauna is about 70 bf short

Since 2026-10-18 the frame is bought Douglas fir and the ceiling is aspen; willow is out.
Basswood and aspen together: ~395 bf gross, ~296 usable, against ~367 of owner-stock demand
(liner 308: walls 247.5 + ceiling 60.5; bench slats ~39 on 4/4; and a ~20 bf margin for picking
the clearest slat stock). Before the 2026-11-25 re-lay the gap was ~105 bf: the room is
smaller (225 SF of wall liner, 55 SF of ceiling) and the reading platform's slats are gone.
That is one more basswood or aspen log of 18-20" (~63-82 usable each, close) or one of about
24" (~169 gross, ~126 usable). Allocation by job puts the best wood where skin touches it: the
clearest basswood (mostly off the 24" log) to the bench slats (clear aspen is equal), the
aspen to the ceiling, the rest of the basswood and the new log to the walls.

## What to replace

Every gross and usable figure here, once the sawyer has the logs on the mill. Then set the
ash and locust `max_board_width_in` (`plan/assemblies/materials_hardwood.py`, 11" and 7"
today) to the widest board the tally shows, and `haus millwork` re-plans the glue-ups.
