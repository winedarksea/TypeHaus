"""The floor-truss ORDER criteria: bearing centres, loads beyond the published uniform row.

Printed on S-001's TRUSS CRITERIA block (`emit/draw/schedules/truss_criteria.py`). Every number
is worked in `notes/main_floor_truss_basis.md` §3a/§3c (FS-M-NE) and
`notes/header_spans_r602_7.md` §4b (FS-S-WEST); statics are the engine's, not typed here.
"""

from typehaus import TrussAppliedLoad, TrussOrder, inch

# FS-M-NE, TRIFORCE OJ418S at 16" o.c.: the peninsula's three line loads (872 lb dead + 300 lb of
# stool users = 1,173 lb), a patch over the box's 84" (x 303.4"..387.4", centroid 345"), and the
# fridge/freezer's ~700 lb over lines 332-380 (~175 lb a line within 2'-3" of the x=18' seat).
_PENINSULA = (inch(303.4), inch(387.4))
_FRIDGE = (inch(219), inch(246))
NE_FLOOR_TRUSS_ORDER = TrussOrder(
    bearings=(inch(217), inch(425)),
    live_psf=40.0, dead_psf=15.0,
    deflection=("L/480 live (published)", "L/720 live requested"),
    loads=(
        TrussAppliedLoad(line=inch(316), plies=2, x0=_PENINSULA[0], x1=_PENINSULA[1],
                         load_lb=616.0, source="peninsula back legs, §3a: 8.85/14.25 of 991 lb"),
        TrussAppliedLoad(line=inch(332), plies=2, x0=_PENINSULA[0], x1=_PENINSULA[1],
                         load_lb=443.0, source="peninsula, pair 328.5/332 (effective 330.25): "
                                               "0.379 x 991 + 0.372 x 181"),
        TrussAppliedLoad(line=inch(348), x0=_PENINSULA[0], x1=_PENINSULA[1], load_lb=114.0,
                         source="peninsula front legs, §3a: 0.628 x 181"),
        TrussAppliedLoad(line=inch(332), plies=2, x0=_FRIDGE[0], x1=_FRIDGE[1], load_lb=175.0,
                         source="APPL-M-FRIDGE/-FREEZER, ~700 lb over four lines"),
        TrussAppliedLoad(line=inch(348), x0=_FRIDGE[0], x1=_FRIDGE[1], load_lb=175.0,
                         source="APPL-M-FRIDGE/-FREEZER"),
        TrussAppliedLoad(line=inch(364), x0=_FRIDGE[0], x1=_FRIDGE[1], load_lb=175.0,
                         source="APPL-M-FRIDGE/-FREEZER"),
        TrussAppliedLoad(line=inch(380), x0=_FRIDGE[0], x1=_FRIDGE[1], load_lb=175.0,
                         source="APPL-M-FRIDGE/-FREEZER"),
    ),
    requests=(
        "The 40 psf live load is added to the peninsula's own weight. The maker's span table "
        "covers uniform load only.",
        "Confirm the doubled trusses and the loads where they fall.",
        "The stool load, 300 lb at the back edge of the stone, is assumed. It is not a code load.",
    ),
)

# FS-S-WEST, TrimJoist J12 at 16" o.c.: W-S-SN3 is a bearing wall since 2026-11-22. Its ~240 plf
# (with the attic opening trimmer) reaches the y=272 truss through the 1 1/4" LSL strip
# (x 131"..216"); the 4x4 squash block carries the trimmer's 570 lb to x = 120". ST-M2S's two
# free stringers hang on a block nailed to the doubled truss beside FO-S-STAIR
# (`notes/stair_stringer_ends.md` §6).
WEST_FLOOR_TRUSS_ORDER = TrussOrder(
    bearings=(inch(3.5), inch(215)),
    live_psf=40.0, dead_psf=15.0,
    max_reaction_lb=3500.0,
    deflection=("L/480 live (published)",),
    loads=(
        TrussAppliedLoad(line=inch(272), x0=inch(131), x1=inch(216), load_lb=1700.0,
                         source="W-S-SN3 ~240 plf x 85in through the LSL strip"),
        TrussAppliedLoad(line=inch(272), x0=inch(120), x1=inch(120), load_lb=570.0,
                         source="P-S-SN3-SQUASH, the attic opening trimmer's end load"),
        TrussAppliedLoad(line=inch(310), plies=2, x0=inch(144.406), x1=inch(144.406),
                         load_lb=235.0, source="ST-M2S center stringer, stair_stringer_ends.md"),
        TrussAppliedLoad(line=inch(310), plies=2, x0=inch(162.1875), x1=inch(162.1875),
                         load_lb=146.0, source="ST-M2S inner stringer, stair_stringer_ends.md"),
    ),
    requests=(
        "Published maximum reaction: 3,000 lb on 1-3/4\" of bearing, 3,500 lb on 3-1/2\", "
        "4,000 lb on 5-1/2\". This floor uses 3-1/2\".",
        "Design the trusses below for their concentrated loads. The maker's span table covers "
        "uniform load only.",
        "Confirm the 15 psf dead load where tile is laid.",
        "The stair to the second floor hangs on a 1-3/4\" x 4-7/8\" LVL block nailed to the bottom "
        "chord of the doubled truss beside its opening, 3-16d common nails at each stringer. "
        "Accept the block, its nailing and the two loads, and state how the pair is joined.",
    ),
)
