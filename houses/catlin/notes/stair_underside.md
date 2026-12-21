# Stair undersides — owner decision

**House:** catlin
**Structure:** `ST-B2M`, `ST-M2S` (`Stair.underside_*`); `ST-S2A` is an open steel spiral since 2026-12-21
**Written:** 2026-11-16.
**Derived by:** `resolve/stair_undersides.py`, tested in `tests/test_stair_undersides.py`.

Owner decision (2026-11-16): every stair gets a gypsum underside. None is left as exposed
framing, so the stringers stay plain stock.

| stair | seen from | board | finish |
|---|---|---|---|
| `ST-B2M` | the closet under it (`RM-B-STAIR`, `D-B-CLOSET`) | 5/8" `gwb-x` (Type X, R302.7) | taped, **unpainted** |
| `ST-M2S` | the basement stair below it | 5/8" `gwb` | the room's ceiling coat |

What the engine derives, per stair: a raked board under each flight's stringers, wall face to
wall face (or the outer stringer face on an open side), a flat board under each landing,
plumb returns where a flight meets a landing or the stairhead header and at `ST-B2M`'s
one-riser step between its half landings, and a face board over an open side's outer
stringer. Each outside arris takes a corner bead.

The well partitions' faces are not part of it: `W-B-WELL` and `W-M-WELL` already draw and
bill them.

Found on the way: `REG-M-XFER-MUD`'s top ran 2.9" over `ST-M2S`'s landing underside and into
its ledger on `W-M-STRW`, so the louver and `AO-M-XFER-MUD` dropped 5" (face bottom 37" AFF).
