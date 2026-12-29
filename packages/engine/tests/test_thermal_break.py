"""``engineering/thermal_break.py`` against ``sunken_garden_court_free_body.md`` §11j-§11l.

The note was worked by hand before the module was rewritten; this file reproduces it. Basis 7
is basis 6's pure isolation joint — ASTM C578 Type X XPS, 15 psi, E ESTIMATED at 525, the
neutral-point demand with the stems' shrinkage credit — with two owner decisions in the model:
every board is set into a STRIPPED BLOCKOUT (no pour lock-in) and ``SL-B-FLOOR``'s 1" perimeter
break states its grade. Basis 8 makes that board FOAMULAR 1000 (Type V, 100 psi) and grades the
sheet's 1/3 sustained-load rule. Basis 9 (§11l) puts a stress-capped EPDM sponge in series
with every board and grades the thrust at its published 3.5 psi maximum: no verdict reads the
estimated modulus. Every item is OK (the stems' floor line was 0.786 until §14's anchors).
§11m adds the house's near footing line in plan and the court's winter contraction, both OK.
The ablations below are the proof that each decision is the lever: take one away and its
numbers come back.

Since 2026-11-24 the court face is LP panel and W-SG-BRKBM (the veneer beam, ``_BEAM``) is in
variant ``court-face-brick`` only. §11l's tables and the ablations read that variant
(``brick_ctx``); the default house's four boards are ``_NOTE_LP``.
"""

from __future__ import annotations

import dataclasses

import pytest
from _helpers import CATLIN

from typehaus.engineering.item import Status
from typehaus.engineering.thermal_break import KIND
from typehaus.preferences import load_preferences

_FOOT, _STEM, _BEAM = ("TB-SG-W1", "TB-SG-E1"), ("TB-SG-W1-STEM", "TB-SG-E1-STEM"), "W-SG-BRKBM"
_ALL = (*_FOOT, *_STEM, _BEAM)     # the brick variant's five boards
_LP_TAGS = (*_FOOT, *_STEM)        # the LP default's four

# Basis 9 (§11l) at the 17'-0" court (§12, 2026-09-22) — RE-WORKED HERE by §11l's own lines;
# §11l itself still prints the 19'-0" figures. What moved, and why:
#   * the beam's board is 17.75" x 216" (the veneer beam, axis to axis), not x 240":
#     ΣA = 2 x 672 + 2 x 1,313.25 + 3,834 = 7,804.5 in², T = 3.5 x 7,804.5 = 27,315.75 lb;
#   * line = 27,315.75 − 2 x 2,580.375 = 22,155 lb; strut 22,155 / 1,512 = 14.65 psi;
#   * global (μ 0.25 x D 375,410 + at-rest 1,450.4 plf x (36.00' − 17.00' opening)) = 93,852.6
#     + 27,557.2 = 121,409.8 / 27,315.75 = 4.4447 (the court retains nothing over 17', not
#     19'). D was 375,794 until W-A-C1/C1B/C2/C2M/C2B stopped at the ridge beam's soffit
#     (123" -> 107", 432" of wall x 16" x 8 psf = −384 lb; §12, 2026-09-23), then gained
#     FT-B-CS/-CS2's 26" of 20" x 8" strip, +361.1 lb: D 375,771.1, FS 4.4480; then the
#     W-M-WELL stair-well wall (+352.3 lb) and W-B-WELL up to the main floor (+49.9 lb):
#     D 376,173.7, friction 94,043.4, FS 121,600.6 / 27,315.75 = 4.4517; then the slab
#     stopped at its footings and the walkout walls at their plates (#107, −13,938 lb):
#     D 362,095.0, friction 90,523.7, FS 118,080.9 / 27,315.75 = 4.3228; then FT-B-S2/S3
#     went 8" -> 10" deep (2 x 20" x 2" x 98" at 150 pcf, +680.6 lb; 2026-11-01), and the
#     far wall's at-rest depth stays on the near line's SHALLOWEST bottom: D 362,775.6;
#     then SL-M-DECK's cover went 4 3/8" -> 4 3/16" (#111, -923.0 lb; 2026-11-01):
#     D 361,672.6, FS 4.3189; then SL-M-DECK became floor trusses and W-B-CN/CN2/CS2 12"
#     pours became framed 2x6 walls (#112, 2026-11-01): −69,829.1 (deck solid, 56,700 in² x
#     14.1875" at 150 pcf), −16,262.5 − 4,537.5 − 5,000.0 (the three pours, 1,951.5/544.5/600
#     in² x 96"), +1,037.4 + 275.9 + 304.0 (the same axes framed at 8 psf x 109.4375"),
#     W-B-CE +9.8: D 267,670.6, friction 66,917.6, FS 94,474.8 / 27,315.75 = 3.4586. §11l
#     (and its §12 restatement) still prints the deck — the note needs re-working;
#   * court friction at 130 pcf, 0.35 x (5,974.8 x 32.667' + 6,174.8 x 18.0') / 1.5 = 71,474
#     (FT-SG-S's 4'-4" toe, free body §12a; 70,634 at one 7'-0" strip);
#   * W-B-S1/S4 are 118" panels (N-B-S1 at 9'-10", was 8'-10", 106"): φMn and φVc go with
#     the panel, x 118/106 — 307,578 and 80,570. φVc is 34,003 by ACI 318-19's no-stirrup
#     formula since 2026-12-25 (free body §7g).
# 2026-11-05 (free body §11p): FT-B-S1..S4 are 25" x 15". D +18,918 lb (footings +22,058,
# slab -3,141 for the wider cut-outs): 286,605; the far wall's soil is 7" deeper, 7.536'.
# FS (71,651.3 + 32,375.0) / 27,315.75 = 3.8083; the near line is a 25" x 13" plain beam.
# 2026-11-05 (free body §11q): W-B-E1/E2 went 12" -> 10" (BASEMENT_10). Walls -6,833.3 (2 x
# 410 in² of core x 96" at 150 pcf), slab +120 (E footing 1.03" further east): D 280,067.
# FS (70,016.7 + 32,375.0) / 27,315.75 = 3.7485; basis 8 102,391.7 / 43,656.2 = 2.3454.
# 2026-11-08: +203.6 lb of house D (the furred tub ends): 102,442.6 -> 3.7503 / 2.3466.
# 2026-11-10: the double eave plate and the taller walls under the raised roof: 3.7522 / 2.3478.
# 2026-11-11: take_down stops weighing wood slabs as 150 pcf concrete: SL-M-TUBDK -487.9 and
# SL-S-KNEE-CAP -23.2 lb (SL-A-HP1-PLATFORM, the attic AH's, never enters); W-S-CLN-S full
# height, +20.75" x ~46" at 8 psf = +53.5 lb. D 280,477.2 -> 280,019.6 (free body, 2026-11-11):
# (70,004.9 + 32,375.0) / 27,315.75 = 3.7480; basis 8 102,379.9 / 43,656.2 = 2.3451.
# 2026-11-25 (basement replan): framed partitions re-laid, +605.1 lb of 8 psf wall in the reach
# (note §11l amendment); brick-variant D 280,160.8 -> 280,766.0 (the 280,160.8 was already in
# the basis-8 row below, 141 lb over the line above). Friction 70,191.5: (70,191.5 + 32,375.0) /
# 27,315.75 = 3.7549; basis 8 102,566.5 / 46,348.0 = 2.2130.
# 2026-12-21 (basement opened up, note §11l amendment): W-B-CW, -CW3 and -CW2 gone, -964.6 lb,
# and the bath's north wall 2" shorter in height-weighted line, -1.4: D 279,800.0. Friction
# 69,950.0: 102,325.0 / 27,315.75 = 3.7460; basis 8 102,325.0 / 46,348.0 = 2.2078.
# 2026-12-21 (the study under the spiral): W-A-GC-S gone, 78.375 x 44 / 18 = -191.6 lb, -47.9 of
# friction: 102,277.1 / 27,315.75 = 3.7442; basis 8 / 46,348.0 = 2.2067.
# §11q.1: corner strips 10" deep, -280.6: 101,996.5 -> 3.7340 and 2.2007.
# 2026-12-28 (battery closet variant-only, note §11l amendment): -145.7: 101,850.8 -> 3.7286, 2.1975.
# 2026-11-04 (veneer note §6k, free body §11o): W-SG-BRKBM's board and TB-SG-W1/E1 moved onto
# one plane flush on the house strips, -4..-6", and the footing boards went 2.5" -> 2".
#   * court run off that plane: 328.0 − 5.0 = 323.0" (the stems stay at 322.565");
#     closure 5.5e-6 x 30 x 323.0 = 0.053295" on the footing boards and the beam's;
#   * a 2" footing board: σ/E x t = 3.5/525 x 2.0 = 0.013333" against 2.0/35 = 0.057143";
#   * D: W-B-BRICK is 3.375" longer and take_down books it at 8 psf, +16.7 lb (3.375 x
#     89.104 / 144 x 8): 267,687.3, FS (66,921.8 + 27,557.2) / 27,315.75 = 3.4588. The
#     beam itself, now inside the slab's 12" reach, is court structure and is
#     NOT house weight (it would have added 3,994 lb). ΣA, T and the near line are unchanged.
_PATH = {
    "house slab-edge bearing": (22_155.0, 151_200.0, 0.1465),
    "house slab-edge sustained load": (22_155.0, 50_394.96, 0.4396),
    "house slab strut compression": (14.6528, 2_040.0, 0.00718),
    "house global sliding": (1.5, 3.728647, 0.40229),
    "house far-wall soil bearing": (61_342.1, 153_355.2, 0.4000),
    "court sliding under break thrust": (0.0, 112_969.1, 0.0),
}
# §11m: the exact beam-on-bed solution (transfer matrices, not FE) and the winter bound.
# The W1|W2 / E1|E2 joints were graded plain (44.07 psi vs 212.13, 0.2077) until 2026-10-11,
# when FT-SG-W2/E2's 6 #4 were spliced across them: now 6 splice bars, cracked, as the run.
# 2026-11-23 (free body §15j): winter contraction is rigid-plastic at a section through the
# side lines — the smaller side's friction, the house side of the strut — graded at the
# specified maximum bed friction 1.00: W1/E1 footings 22,050 + their stems 27,204 (+1,368 of
# W2/E2 past the strut axis) + heel soil to the stem tops at 130 pcf 74,691 + W-SG-BRKBM 3,994
# = 129,306 lb; 1.00 x 129,306 / 2 lines = 64,653 against the existing 6 #4 (64,800). The
# E2|E1 joint: 6 #4 + 6 #5 splices (3.06 in², 165,240). Court sliding reads 0.43: 108,183.
# 2026-11-24 (free body §15n): W1/E1 carry W2's stem steel, so each run adds 16 #4 stem
# horizontals: 22 #4 = 4.40 in² (237,600) and the joint 3.06 + 3.20 = 6.26 in² (338,040).
# FT-SG-S's heel +6" adds 1,875 + 12.5 sf x 9.1198 x 130 = 14,820 to the 130 pcf body:
# court sliding 0.43 x (377,384 + 16,695) / 1.5 = 112,969.
_WINTER = {"court winter tension, side run": (64_653.0, 237_600.0, 0.27211),
           "court winter tension, spliced joint": (64_653.0, 338_040.0, 0.19126)}
_LINE = {"house near-line plan flexure": (50_354.3, 287_262.1, 0.17529),
         "house near-line plan shear": (1_669.59, 18_384.78, 0.09081),
         "house slab-edge peak sustained load": (21.6312, 33.33, 0.64900), **_WINTER}
_CAP = {"compliant layer strain": (0.053223, 0.125, 0.4258),
        "board strain, pour + closing": (0.016667, 0.071429, 0.2333)}
_CAP_2IN = {"compliant layer strain": (0.053295, 0.125, 0.42636),
            "board strain, pour + closing": (0.013333, 0.057143, 0.2333)}
_NOTE = {
    "foot": {**_CAP_2IN, **_PATH, **_LINE},
    "stem": {
        **_CAP,
        "house insulation bearing": (3.5, 15.0, 0.2333),
        "house wall flexure": (48_384.0, 307_578.0, 0.1573),
        "house wall shear": (2_016.0, 34_003.4, 0.0593),
        # Five MASA on each house wall since 2026-11-02: three on the pitch plus two at the
        # wall-top block stations (Minn. R. 1309.0404 fn. f), 5 x 1,095 = 5,475 lb.
        "house floor-line reaction": (2_580.375, 5_475.0, 0.4713),
        **_PATH, **_LINE,
    },
    "beam": {**_CAP_2IN, **_PATH, **_LINE},
}
_CAPPED_TOTAL_LB = 27_315.75
# Basis 8 (§11j-§11k), the uncapped spring — what `compliant=None` must give back. Since
# 2026-11-04 the footing boards are 2": S = Σ E A/t ε = 2 x 176,400 x 1.65e-4 + 2 x
# 275,782.5 x 2.758e-5 + 1,006,425 x 1.65e-4 = 239.484 lb/in; at 110 pcf H 56,210 and the
# base friction μwL 97,508 (§12a) over L 323.0" (μw 301.882), x = 153,718 / (239.484 +
# 603.764) = 182.29" and T = 239.484 x 182.293 = 43,656.2 lb. Global: 94,479.0 / 43,656.2 =
# 2.1642. The three near-line rows are the line solver's at these loads (the foot boards now
# take a larger share of T, so they do not scale with the line), not re-derived by hand.
# Since §15n (FT-SG-S +6") T is 46,348.0 (below): every T-led row x 46,348.0 / 46,737.2.
_PATH_8 = {
    "house slab-edge bearing": (44_695.2, 151_200.0, 0.29560),
    "house slab-edge sustained load": (44_695.2, 50_394.96, 0.88690),
    "house slab strut compression": (29.5603, 2_040.0, 0.01449),
    "house global sliding": (1.5, 2.197525, 0.68259),
    "house far-wall soil bearing": (61_342.1, 153_355.2, 0.4000),
    # Net thrust less the retained soil is NEGATIVE, so the row is a force, not an FS.
    "court sliding under break thrust": (0.0, 112_969.1, 0.0),
    # §11m.1 uncapped: the peak stress is OVER the 1/3 rule — the cap carries this row too.
    "house near-line plan flexure": (95_016.6, 287_262.1, 0.33077),
    "house near-line plan shear": (2_294.51, 18_384.78, 0.12480),
    "house slab-edge peak sustained load": (48.2338, 33.33, 1.44716),
    **_WINTER,
}
# (demand, capacity, ratio) per row, hand-worked in §11j. No fresh-concrete pressure row on
# any board: a blockout takes the pour and the board is set after it is stripped.
_NOTE_8 = {
    # Closure 5.5e-6 x 30 x 182.293 = 0.030078" on a 2" board (σ 525 x 0.030078 / 2 = 7.896
    # psi); the stem's 2.758e-5 x 182.293 = 0.0050277", σ 525 x 0.0050277 / 2.5 = 1.0558 psi,
    # w 12.670 lb/in: M = w x 96² / 8 = 14,595, R 608.1, floor line 608.1 + 12.670 x 13.4375
    # = 778.4 lb; line 43,656.2 − 2 x 778.4 = 42,099.5.
    # §15n: closure 5.5e-6 x 30 x 193.533 = 0.031933" on the 2" boards.
    "foot": {
        "board strain, pour + closing": (0.0319329, 0.057143, 0.55883),
        **_PATH_8,
    },
    "stem": {
        "board strain, pour + closing": (0.00533740, 0.071429, 0.07472),
        "house insulation bearing": (1.12085, 15.0, 0.07472),
        "house wall flexure": (15_494.7, 307_578.0, 0.05038),
        "house wall shear": (645.612, 34_003.4, 0.01899),
        "house floor-line reaction": (826.350, 5_475.0, 0.15093),
        **_PATH_8,
    },
    "beam": {
        "board strain, pour + closing": (0.0319329, 0.057143, 0.55883),
        **_PATH_8,
    },
}
# §15h body (bed friction 0.43): x = (78,174 + 150,839) / (239.484 + 2 x 467.0) = 195.16",
# T = 46,737 lb. §15n (FT-SG-S +6"): x = (77,496 + 157,037) / (239.484 + 2 x 157,037 / 323)
# = 234,533 / 1,211.85 = 193.53", T = 239.484 x 193.53 = 46,348.0 lb.
_NOTE_X_IN = 193.53
_NOTE_SIGMA_PSI = {"TB-SG-W1": 8.3824, "TB-SG-W1-STEM": 1.1209, _BEAM: 8.3824}
# Every board is formed and stripped, so nothing is locked in. The second column is what
# each board WOULD carry as a form face (§11i) — `test_a_formed_and_stripped_board_carries_
# no_pour` reads it back, because a flag with no measured effect is not a lever.
_NOTE_LOCK_LB = {"TB-SG-W1": 0.0, "TB-SG-W1-STEM": 0.0, _BEAM: 0.0}
# The beam's lock-in follows its board: 41,162 x 216/240 = 37,046 lb at the 17'-0" court.
_FORM_FACE_LOCK_LB = {"TB-SG-W1": 233.3, "TB-SG-W1-STEM": 6_238.0, _BEAM: 37_046.0}
_NOTE_TOTAL_LB = 46_348.0
_FORM_FACE_TOTAL_LB = 96_336.4             # 46,348.0 + 2 x 233.3 + 2 x 6,237.8 + 37,046.2
_NOTE_RUN_IN = 323.0

# The LP default (2026-11-24): §11l's lines without the beam's board.
#   * ΣA = 2 x 672 + 2 x 1,313.25 = 3,970.5 in², T = 3.5 x 3,970.5 = 13,896.75 lb;
#   * line = 13,896.75 − 2 x 2,580.375 = 8,736 lb; strut 8,736 / 1,512 = 5.778 psi;
#   * global: the model's friction + at-rest 102,164.0 (W-B-BRICK's 8 psf is no longer house
#     D) / 13,896.75 = 7.3516; the 2026-11-25 basement replan re-laid the framed partitions
#     (+606 lb of 8 psf wall in the zone, +151.5 lb of friction at mu 0.25) = 102,315.5 /
#     13,896.75 = 7.3625 (note §11l); 2026-12-21's opened basement takes 966.0 lb off D,
#     241.5 lb of friction: 102,074.0 / 13,896.75 = 7.3452; the study's W-A-GC-S gone, -47.9:
#     102,026.1 / 13,896.75 = 7.3417; §11q.1 (corner strips 10" deep) -280.6: 7.3215; the battery closet
#     variant-only (2026-12-28), -145.9: 7.3110;
#   * winter: W-SG-BRKBM's 3,994 leaves the body, (129,306 − 3,994) / 2 = 62,656 lb;
#   * the near-line rows are the line solver's, cross-checked by an independent FE (§11q.1).
_PATH_LP = {
    "house slab-edge bearing": (8_736.0, 151_200.0, 0.057778),
    "house slab-edge sustained load": (8_736.0, 50_394.96, 0.17335),
    "house slab strut compression": (5.77778, 2_040.0, 0.002832),
    "house global sliding": (1.5, 7.311031, 0.20517),
    "house far-wall soil bearing": (61_342.1, 153_355.2, 0.4000),
    "court sliding under break thrust": (0.0, 112_969.1, 0.0),
}
_WINTER_LP = {"court winter tension, side run": (62_656.1, 237_600.0, 0.26370),
              "court winter tension, spliced joint": (62_656.1, 338_040.0, 0.18535)}
_LINE_LP = {"house near-line plan flexure": (47_252.1, 287_262.1, 0.16449),
            "house near-line plan shear": (1_106.62, 18_384.78, 0.06019),
            "house slab-edge peak sustained load": (12.5418, 33.33, 0.37629), **_WINTER_LP}
_NOTE_LP = {
    "foot": {**_CAP_2IN, **_PATH_LP, **_LINE_LP},
    "stem": {**{k: v for k, v in _NOTE["stem"].items() if k not in _PATH and k not in _LINE},
             **_PATH_LP, **_LINE_LP},
}
_LP_TOTAL_LB = 13_896.75


def _group(tag):
    return "beam" if tag == _BEAM else ("stem" if tag in _STEM else "foot")


@pytest.fixture(scope="module")
def ctx(catlin_plan, catlin_model_ro):
    from typehaus.engineering import EngineeringContext

    return EngineeringContext(plan=catlin_plan, model=catlin_model_ro, soil_class="GM",
                              preferences=load_preferences(CATLIN))


@pytest.fixture(scope="module")
def brick_ctx(catlin_brick_plan, catlin_brick_model_ro):
    """Variant ``court-face-brick``: the loop with the veneer beam's board, §11l's oracle."""
    from typehaus.engineering import EngineeringContext

    return EngineeringContext(plan=catlin_brick_plan, model=catlin_brick_model_ro,
                              soil_class="GM", preferences=load_preferences(CATLIN))


def _boards_of(recs) -> dict:
    """One view per board of the per-loop records (decision 13): its own rows with the tag
    stripped, then the loop's shared rows; the joint row is the loop's, not a board's."""
    out = {}
    for rec in recs:
        tags = [t for t in rec.element_tags if t in _ALL or t == rec.key]
        for tag in tags:
            own = [dataclasses.replace(st, name=st.name.split(": ", 1)[1])
                   for st in rec.limit_states if st.name.startswith(f"{tag}: ")]
            shared = [st for st in rec.limit_states
                      if ": " not in st.name and st.name != "court-to-house joint closure"]
            inputs = [dataclasses.replace(q, name=q.name.split(":", 1)[1])
                      for q in rec.inputs if q.name.startswith(f"{tag}:")] or list(rec.inputs)
            out[tag] = dataclasses.replace(rec, limit_states=tuple(own + shared),
                                           inputs=tuple(inputs))
        out[rec.key] = rec
    return out


@pytest.fixture(scope="module")
def records(ctx):
    from typehaus.engineering.thermal_break import compute

    return _boards_of(compute(ctx))


@pytest.fixture(scope="module")
def brick_records(brick_ctx):
    from typehaus.engineering.thermal_break import compute

    return _boards_of(compute(brick_ctx))


def _state(record, name):
    return next((s for s in record.limit_states if s.name == name), None)


def _input(record, name):
    return next(q.value for q in record.inputs if q.name == name)


def test_the_kind_is_computed_and_the_beam_board_is_an_item(ctx, records) -> None:
    from typehaus.engineering import DEFERRALS, keys_of

    assert KIND not in DEFERRALS
    assert keys_of(KIND, ctx) == ["W-SG-ARCH"]   # one item per loop (decision 13)
    assert _BEAM not in records and set(_LP_TAGS) <= set(records)  # LP: four boards


def _rows_match(record, expected, tag) -> None:
    assert [s.name for s in record.limit_states] == list(expected), tag
    for name, (demand, capacity, ratio) in expected.items():
        state = _state(record, name)
        assert state.demand == pytest.approx(demand, rel=5e-4), (tag, name)
        assert state.capacity == pytest.approx(capacity, rel=5e-4), (tag, name)
        assert state.ratio == pytest.approx(ratio, rel=1e-3, abs=6e-4), (tag, name)


@pytest.mark.parametrize("tag", _LP_TAGS)
def test_every_row_reproduces_section_11l(records, tag) -> None:
    """The LP default's four boards, on §11l's lines less the beam's board (``_NOTE_LP``)."""
    _rows_match(records[tag], _NOTE_LP[_group(tag)], tag)
    assert _input(records[tag], "board_stress") == 3.5
    assert _input(records[tag], "house_thrust") == pytest.approx(_LP_TOTAL_LB, rel=1e-6)


def test_the_brick_variant_reproduces_section_11l(brick_records) -> None:
    """Variant ``court-face-brick`` keeps the veneer beam's board in the loop (``_BEAM``),
    and every row of §11l is its number (winter 0.272 since §15n's W1/E1 stem steel)."""
    for tag in _ALL:
        _rows_match(brick_records[tag], _NOTE[_group(tag)], tag)
        assert _input(brick_records[tag], "house_thrust") == pytest.approx(
            _CAPPED_TOTAL_LB, rel=1e-6)
    assert _state(brick_records[_BEAM], "court winter tension, side run").ratio == pytest.approx(
        _WINTER["court winter tension, side run"][2], abs=6e-4)


def test_the_joint_takes_only_post_backfill_movement(records) -> None:
    """§11r/§15g/§15n: boards set after backfill — thermal 0.0533" + (95,523 − 76,808) /
    157,037 x 1/4" = 0.0298" of sliding = 0.0831" against 25% of the 1/2" EPDM, 0.125"."""
    joint = _state(records["W-SG-ARCH"], "court-to-house joint closure")
    assert joint.demand == pytest.approx(0.0831, abs=0.0005)
    assert joint.capacity == pytest.approx(0.125)
    assert "boards set after backfill" in joint.citation
    # On the LP default it is the governing row (0.665).
    assert joint.ratio == max(s.ratio for s in records["W-SG-ARCH"].limit_states)


def test_without_the_cap_basis_8_comes_back(brick_ctx, monkeypatch) -> None:
    """§11j-§11k: the uncapped spring, E and the neutral point back in every row."""
    out = _compute_with(brick_ctx, monkeypatch, compliant=None)
    for tag in _ALL:
        _rows_match(out[tag], _NOTE_8[_group(tag)], tag)
        assert "NEUTRAL POINT" in " ".join(out[tag].notes)
        # One record per loop: its stems put the shrinkage flag on it.
        assert "STEM SHRINKAGE" in " ".join(out[tag].notes)
    for tag, sigma in _NOTE_SIGMA_PSI.items():
        assert _input(out[tag], "board_stress") == pytest.approx(sigma, abs=1e-3)
        assert _input(out[tag], "board_lock_in") == _NOTE_LOCK_LB[tag]
    for tag in _ALL:
        assert _input(out[tag], "neutral_point") == pytest.approx(_NOTE_X_IN, abs=0.01)
        assert _input(out[tag], "house_thrust") == pytest.approx(_NOTE_TOTAL_LB, rel=1e-4)
    assert _input(out["TB-SG-W1"], "court_run") == pytest.approx(_NOTE_RUN_IN, abs=1e-3)
    assert _input(out["TB-SG-W1"], "delta_T") == 30.0
    note = " ".join(n for n in out["TB-SG-W1-STEM"].notes if n.startswith("SENSITIVITY"))
    # x1.5 by hand: S 359.23, x = 153,718 / 962.99 = 159.63", T 57,342; the stem's floor
    # line 1.3870 psi x 12 x 61.4375" = 1,022.6 (0.187); line 55,297 (0.366, 1.097).
    assert "house floor-line reaction 0.151 -> 0.108 / 0.206 / 0.252" in note
    assert "house slab-edge bearing 0.296 -> 0.211 / 0.404 / 0.494" in note
    # §11k: the graded 1/3 rule goes over inside the band (x1.5) — why basis 9 exists.
    assert "house slab-edge sustained load 0.887 -> 0.633 / 1.211 / 1.481" in note


@pytest.mark.parametrize("tag", _LP_TAGS)
def test_basis_9_is_ok_with_nothing_open(records, tag) -> None:
    """Every row passes, the joint (§11r, boards set after backfill) included."""
    record = records[tag]
    assert all(s.ok for s in record.limit_states), tag
    assert record.status is Status.OK
    assert record.missing == ()
    assert record.basis_version == "13"
    notes = " ".join(record.notes)
    for flag in ("AN ISOLATION JOINT", "ESTIMATED MODULUS",
                 "FORMED AND STRIPPED", "SENSITIVITY ON E", "STRESS-CAPPED"):
        assert flag in notes, (tag, flag)
    # Nothing graded reads the neutral point, the shrinkage credit or a form face.
    for flag in ("POUR LOCK-IN", "NEUTRAL POINT", "STEM SHRINKAGE"):
        assert flag not in notes, (tag, flag)


def test_the_stem_shrinkage_is_aci_209r() -> None:
    from typehaus.engineering.thermal_break_demand import stem_shrinkage

    assert stem_shrinkage(12.0) * 1e6 == pytest.approx(137.42, abs=0.01)
    # A 16" stem dries slower: §11i's 580 x e^(-1.92), not the 12" wall's credit.
    assert stem_shrinkage(16.0) * 1e6 == pytest.approx(85.03, abs=0.01)


def test_the_shrinkage_credit_reads_the_stem_it_is_for(ctx) -> None:
    from types import SimpleNamespace as NS

    from typehaus.engineering.thermal_break_demand import drying_in
    from typehaus.engineering.thermal_break_geometry import authored_board, isolation_boards
    from typehaus.resolve.rebar.walls import structure_layer

    foot, stem = (dataclasses.replace(authored_board(ctx, b, {}), court_tag=b.connects[0])
                  for b in isolation_boards(ctx)[:2])
    assert (drying_in(ctx, foot), drying_in(ctx, stem)) == (None, 12.0)
    layer = structure_layer(ctx.model.wall(stem.court_tag))
    thick = NS(layers=[dataclasses.replace(layer, thickness_m=16 * 0.0254)])
    deeper = NS(plan=ctx.plan, model=NS(wall=lambda _tag: thick))
    assert drying_in(deeper, stem) == 16.0


@pytest.mark.parametrize("tag", _LP_TAGS)
def test_no_row_moves_across_the_modulus_band(records, tag) -> None:
    """The owner's aim (§11l): the verdict does not hinge on the estimated modulus."""
    note = next(n for n in records[tag].notes if n.startswith("SENSITIVITY"))
    assert note.endswith("no row moves"), note


def _compute_with(ctx, monkeypatch, **values):
    from typehaus.engineering import thermal_break as tb
    from typehaus.engineering import thermal_break_geometry as geo

    real = geo.isolation_boards(ctx)
    monkeypatch.setattr(geo, "isolation_boards",
                        lambda _ctx: [b.model_copy(update=values) for b in real])
    return _boards_of(tb.compute(ctx))


def test_an_unnamed_product_holds_every_row_open(brick_ctx, monkeypatch) -> None:
    out = _compute_with(brick_ctx, monkeypatch, source=None)
    assert out["TB-SG-W1"].limit_states == ()
    assert "IsolationBoard.psi" in " ".join(out["TB-SG-W1"].missing)
    assert out[_BEAM].limit_states == (), "the beam's board names the closure boards' product"


def test_without_a_placement_sequence_a_form_face_pour_is_monolithic(ctx, monkeypatch) -> None:
    out = _compute_with(ctx, monkeypatch, placement_sequence_ref=None,
                        formed_and_stripped=False)
    state = _state(out["TB-SG-W1"], "fresh-concrete pressure")
    assert state.demand == pytest.approx(150 * 117.4375 / 1728.0, abs=1e-4)
    # And the locked-in pour follows it: a 117" head on the footing board, not 8".
    assert _input(out["TB-SG-W1"], "board_lock_in") > 10 * _FORM_FACE_LOCK_LB["TB-SG-W1"]


def _with_site(ctx, **site_values):
    project = ctx.plan.project
    site = project.site.model_copy(update=site_values)
    plan = ctx.plan.model_copy(update={"project": project.model_copy(update={"site": site})})
    return dataclasses.replace(ctx, plan=plan)


def test_no_service_temperature_holds_the_thermal_rows_open(ctx) -> None:
    from typehaus.engineering import thermal_break as tb
    from typehaus.engineering.thermal_break_board import TEMPERATURE_MISSING

    out = _boards_of(tb.compute(_with_site(ctx, concrete_service_temperature=None)))
    record = out["TB-SG-W1"]
    assert TEMPERATURE_MISSING in record.missing
    # Not even a pressure row is left: a stripped board never meets fresh concrete.
    assert record.limit_states == ()
    assert record.status is Status.INCOMPLETE


def test_a_k_v_only_report_leaves_base_rotation_on_its_band(ctx) -> None:
    from typehaus.engineering.base_supports import measured

    report = ctx.plan.project.site.lateral_subgrade_modulus.model_copy(update={"n_h_pci": None})
    assert measured(_with_site(ctx, lateral_subgrade_modulus=report)) is None
    assert measured(ctx) is not None, "catlin authors a presumed n_h since 2026-09-21"


def test_a_formed_and_stripped_board_carries_no_pour(brick_ctx, monkeypatch) -> None:
    """The flag is the lever, and this reads it BOTH ways: off, every board is a form face
    again and basis 6's lock-in, thrust and slab edge come straight back."""
    out = _compute_with(brick_ctx, monkeypatch, formed_and_stripped=False, compliant=None)
    for tag, lock in _FORM_FACE_LOCK_LB.items():
        assert _input(out[tag], "board_lock_in") == pytest.approx(lock, rel=1e-3), tag
        assert _input(out[tag], "house_thrust") == pytest.approx(_FORM_FACE_TOTAL_LB, rel=1e-4)
        assert _state(out[tag], "fresh-concrete pressure") is not None, tag
    # FOAMULAR 1000 does not close the item on its own: the thrust more than doubles, the
    # sustained rule reads 1.733 (93,644.6 − 2 x 3,144.3; 1.864 at 19'-0") and the beam's
    # board is over again.
    assert _state(out["TB-SG-W1"], "house slab-edge sustained load").ratio == pytest.approx(
        89_951.9 / 50_395.0, rel=1e-3)   # 96,336.4 − 2 x 3,192.3 since §15n (was 90,327.2)
    assert _state(out[_BEAM], "board strain, pour + closing").ratio > 1.0
    assert out[_BEAM].status is Status.OVER
    # The cap does not replace the stripping: a board cast against adds its pour in full.
    monkeypatch.undo()
    capped = _compute_with(brick_ctx, monkeypatch, formed_and_stripped=False)
    locked = 2 * _FORM_FACE_LOCK_LB["TB-SG-W1"] + 2 * _FORM_FACE_LOCK_LB["TB-SG-W1-STEM"] \
        + _FORM_FACE_LOCK_LB[_BEAM]
    assert _input(capped["TB-SG-W1"], "house_thrust") == pytest.approx(
        _CAPPED_TOTAL_LB + locked, rel=1e-3)
    assert capped[_BEAM].status is Status.OVER


def test_the_beam_board_inherits_the_stripping_statement(brick_ctx, monkeypatch) -> None:
    """A Layer names no sequence of its own, so the veneer beam's board reads the authored
    boards' statement — 37,046 lb of it at the 17'-0" court (41,162 on the 240" board), 74%
    of the lock-in that would put the record over."""
    assert _input(_compute_with(brick_ctx, monkeypatch, formed_and_stripped=False)[_BEAM],
                  "board_lock_in") == pytest.approx(_FORM_FACE_LOCK_LB[_BEAM], rel=1e-3)
    monkeypatch.undo()
    from typehaus.engineering import thermal_break as tb

    assert _input(_boards_of(tb.compute(brick_ctx))[_BEAM], "board_lock_in") == 0.0


def test_a_stripped_board_must_name_its_placement_annotation(ctx, monkeypatch) -> None:
    out = _compute_with(ctx, monkeypatch, placement_sequence_ref=None)
    assert any("placement_sequence_ref" in m for m in out["TB-SG-W1"].missing)
    assert out["TB-SG-W1"].status is Status.INCOMPLETE


def _with_slab_break(ctx, **values):
    from typehaus.engineering import thermal_break_path as path

    slab = ctx.plan.by_tag("SL-B-FLOOR")
    brk = slab.perimeter_thermal_break.model_copy(update=values)
    return slab.model_copy(update={"perimeter_thermal_break": brk}), path


def test_the_slab_edge_reads_the_authored_grade(brick_ctx, monkeypatch) -> None:
    """Strip the product off SL-B-FLOOR's break and the edge falls back to the C578 floor —
    15 psi, an unstated grade: 1.786 OVER uncapped, 0.977 at the cap since the 17'-0" court
    (1.966 / 1.043 at 19'-0") — but since §11m the near line reads it OVER even capped. It
    never goes INCOMPLETE: an ungraded row can never read over (how 4.14 stayed visible)."""
    from typehaus.engineering import thermal_break as tb

    ctx = brick_ctx
    slab, path = _with_slab_break(ctx, psi=None, modulus_psi=None, source=None,
                                 sustained_load_fraction=None)
    real = path.house_slab
    monkeypatch.setattr(path, "house_slab",
                        lambda c, f: (slab, real(c, f)[1]) if real(c, f) else None)
    record = _boards_of(tb.compute(ctx))["TB-SG-W1"]
    state = _state(record, "house slab-edge bearing")
    assert state.capacity == pytest.approx(15.0 * 3.5 * 432.0)
    assert state.ratio == pytest.approx(22_155.0 / 22_680.0, rel=1e-4)
    assert "grade unstated" in state.citation
    assert _state(record, "house slab-edge sustained load") is None  # no sheet, no rule
    # §11m.1: the unstated break's E is ESTIMATED 35 x 15 = 525, a bed 7x softer, and the near
    # line goes OVER even capped. Since the 25" x 15" strips (free body §11p) it is the bearing
    # that is over, not the flexure. §11q.1: independent FE reads 64,416.1 lb-in / 20.585 psi
    # on the 320" line.
    for name, (demand, ratio) in {"house near-line plan flexure": (64_415.5, 0.22424),
                                  "house slab-edge peak bearing": (20.5853, 1.37235)}.items():
        assert _state(record, name).demand == pytest.approx(demand, rel=5e-4), name
        assert _state(record, name).ratio == pytest.approx(ratio, abs=6e-4), name
    assert "ESTIMATED" in _state(record, "house near-line plan flexure").citation
    assert record.status is Status.OVER and record.missing == ()
    # Uncapped, the same fallback reads OVER — the row is graded, not silently dropped.
    uncapped = _compute_with(ctx, monkeypatch, compliant=None)["TB-SG-W1"]
    edge = _state(uncapped, "house slab-edge bearing")
    assert edge.ratio == pytest.approx(44_695.2 / 22_680.0, rel=1e-3)
    assert uncapped.status is Status.OVER


def test_the_sheets_sustained_load_rule_is_graded_and_foamular_400_fails_it(
        brick_ctx, monkeypatch) -> None:
    """§11k-§11l: the 1/3 rule is a limit state. On FOAMULAR 400 (basis 7's board) even the
    capped 22,155 lb reads 1.099 OVER at the 17'-0" court (1.173 at 19'-0"); FOAMULAR 1000
    reads 0.440."""
    from typehaus.engineering import thermal_break as tb

    ctx = brick_ctx
    slab, path = _with_slab_break(ctx, psi=40.0, modulus_psi=1800.0)
    real = path.house_slab
    monkeypatch.setattr(path, "house_slab",
                        lambda c, f: (slab, real(c, f)[1]) if real(c, f) else None)
    record = _boards_of(tb.compute(ctx))["TB-SG-W1"]
    state = _state(record, "house slab-edge sustained load")
    assert state.ratio == pytest.approx(22_155.0 / (0.3333 * 40.0 * 1_512.0), rel=1e-4)
    assert record.status is Status.OVER


def test_slab_thermal_break_round_trips_and_a_rating_names_its_sheet() -> None:
    import pytest as _pytest

    from typehaus.model.floors import SlabThermalBreak
    from typehaus.quantities import inch

    brk = SlabThermalBreak(material_ref="xps", thickness=inch(1), psi=40.0,
                           modulus_psi=1800.0, sustained_load_fraction=1 / 3,
                           source="Owens Corning FOAMULAR 400, ASTM C578 Type VI")
    assert SlabThermalBreak.model_validate(brk.model_dump()) == brk
    assert not brk.modulus_estimated
    with _pytest.raises(ValueError, match="source"):
        SlabThermalBreak(material_ref="xps", thickness=inch(1), psi=40.0)
    bare = SlabThermalBreak(material_ref="xps", thickness=inch(1))
    assert bare.psi is None and bare.sustained_load_fraction is None


def test_isolation_board_round_trips() -> None:
    from typehaus.model.structure import IsolationBoard
    from typehaus.quantities import ft, inch, pt

    board = IsolationBoard(uid="AAAAAAAAAA", tag="TB-RT", position=pt(ft(0), ft(0)),
                           thickness=inch(2.5), height=inch(8), length=inch(84),
                           elevation=inch(-100), modulus_psi=525.0, source="sheet",
                           modulus_estimated=True, placement_sequence_ref="AN-X")
    assert IsolationBoard.model_validate(board.model_dump()) == board
    assert board.psi == 40.0 and board.material == "xps" and board.modulus_estimated
    assert not board.formed_and_stripped, "a form face is the conservative default"
    assert board.compliant is None, "uncapped is the spring the foam's own E sets"
    from typehaus.model.structure import CompliantLayer

    capped = board.model_copy(update={"compliant": CompliantLayer(
        material="epdm_sponge", thickness=inch(0.5), max_psi=3.5, at_strain=0.25,
        source="sheet")})
    assert IsolationBoard.model_validate(capped.model_dump()) == capped


def test_site_inputs_carry_their_provenance() -> None:
    from typehaus.model import ConcreteServiceTemperature, SubgradeModulus

    presumed = SubgradeModulus(k_v_pci=88.4, provenance="presumed", source="Bowles T9-1",
                               basis="table row")
    assert SubgradeModulus.model_validate(presumed.model_dump()) == presumed
    temps = ConcreteServiceTemperature(max_f=80.0, min_f=0.0, source="AASHTO T3.12.2.1.1-1",
                                       basis="published row", placement_min_f=50.0)
    assert ConcreteServiceTemperature.model_validate(temps.model_dump()) == temps
    assert temps.provenance == "published"


def test_the_near_line_floats_on_the_slab_edge(records, brick_records) -> None:
    """§11q.1: the corner strips stand 4" outboard of S1..S4, so the line ends at x 56"/376" and
    no perpendicular chain meets it: the slab edge carries it all, in both variants."""
    for group in (records, brick_records):
        cite = _state(group["TB-SG-W1"], "house near-line plan flexure").citation
        assert "FT-B-S1+FT-B-S2+FT-B-S3+FT-B-S4 (56..376" in cite
        assert "struts [none]" in cite and "E 3,700 x 3.5\" / 1.5\"" in cite


def test_a_line_flush_to_the_corners_bears_on_the_end_chains(ctx, monkeypatch) -> None:
    """§11m.1 / §11p: with the corner strips flush and 15" deep the line runs 0..432" and the end
    chains are struts; the x = 18' line (gapped at D-B-GYM) is not. The LP loads seat both."""
    from typehaus.engineering import thermal_break as tb

    s1 = next(s for s in ctx.model.solids if s.tag == "FT-B-S1")
    y0, y1 = (f(p[1] for p in s1.outline) for f in (min, max))

    def flush(s):
        if s.tag not in ("FT-B-S1W", "FT-B-S4E"):
            return s
        x0, x1 = (f(p[0] for p in s.outline) for f in (min, max))
        return dataclasses.replace(s, z0_m=s1.z0_m,
                                   outline=[(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    monkeypatch.setattr(ctx.model, "solids", [flush(s) for s in ctx.model.solids])
    record = _boards_of(tb.compute(ctx))["TB-SG-W1"]
    state = _state(record, "house near-line plan flexure")
    assert "FT-B-W2+FT-B-W1" in state.citation and "FT-B-E1+FT-B-E2" in state.citation
    assert "none bear" not in state.citation and "FT-B-CS" not in state.citation
    assert state.demand == pytest.approx(62_147.4, rel=5e-4)


def test_the_line_solver_is_hetenyi_far_from_its_ends() -> None:
    """An 800" beam, P at mid: M = P/(4λ), v = Pλ/(2k) (Hetényi's infinite beam)."""
    from typehaus.engineering.thermal_break_line import solve

    ei, k, p = 2.1496e10, 8_633.3, 2_000.0
    lam = (k / (4.0 * ei)) ** 0.25
    xs = sorted({i * 0.5 for i in range(1601)} - {400.0} | {399.999, 400.001})
    mid = xs.index(399.999)
    q = [p / 0.002 if e == mid else 0.0 for e in range(len(xs) - 1)]
    v, moment, shear = solve(xs, ei, [k] * (len(xs) - 1), {}, q)
    assert moment == pytest.approx(p / (4.0 * lam), rel=2e-3)
    assert v[mid] == pytest.approx(p * lam / (2.0 * k), rel=2e-3)
    # Never under; over by about the bed's load on half an element (4.5 lb here).
    assert p / 2.0 <= shear <= p / 2.0 * 1.01


def test_the_court_side_joint_is_spliced(records) -> None:
    """§11m.2 / §15j: 6 #4 in each braced run, and 6 #4 + 6 #5 splice bars across W1|W2 /
    E1|E2 (``BarSpec.continues_into``), so the joint is graded cracked. §15n: W1/E1's 16 #4
    stem horizontals (8 rows each face) run along the run and lap across the joint too."""
    record = records["TB-SG-W1"]
    assert _input(record, "winter_tension_steel") == pytest.approx(4.40)
    assert _input(record, "winter_joint_steel") == pytest.approx(6.26)
    assert not any(n.startswith("WINTER JOINT") for n in record.notes)
    assert not [s for s in record.limit_states if "unreinforced joint" in s.name]


def test_a_raised_layer_board_stops_at_the_house_concrete(brick_ctx, monkeypatch) -> None:
    """A beam grown into a wall keeps only the board area that faces house concrete: the
    W-B-S2/S3 curb over 196", and W-B-S1/S4's full-height pour over the 10" each end that the
    axis-to-axis board reaches past N-B-S1/N-B-S4. Above the curb it faces a framed wall across
    air and bears on nothing. Today's top is under the curb, so nothing clips (free body §11)."""
    from typehaus.engineering import thermal_break_geometry as geo
    from typehaus.engineering.retaining_system import footing_shortfalls

    ctx = brick_ctx
    loops = footing_shortfalls(ctx)
    before = next(b for b in geo.layer_boards(ctx, loops) if b.tag == _BEAM)
    assert (before.h_in, before.length_in) == (pytest.approx(17.75), pytest.approx(216.0))
    walls = [dataclasses.replace(w, z1_m=-13.333 * 0.0254) if w.tag == _BEAM else w
             for w in ctx.model.walls]
    monkeypatch.setattr(ctx.model, "walls", walls)
    raised = next(b for b in geo.layer_boards(ctx, loops) if b.tag == _BEAM)
    curb, pour = geo.z_extent(ctx, "W-B-S2")[1], geo.z_extent(ctx, "W-B-S1")[1]
    bottom = raised.bottom_in
    faced = 196.0 * (curb - bottom) + 2 * 10.0 * (pour - bottom)
    assert curb - bottom == pytest.approx(18.0, abs=0.01)
    assert raised.area_in2 == pytest.approx(faced, rel=1e-6)
    assert raised.h_in == pytest.approx(26.22, abs=0.01)
