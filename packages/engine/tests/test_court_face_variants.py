"""The court's brick face is a declared variant, and switching back reproduces it exactly.

The default court face is LP panel on ``W-B-S2-FR``/``W-B-S3-FR``; brick (``W-B-BRICK`` on
``W-SG-BRKBM``) is variant ``court-face-brick`` (``variants.toml``). ``FINGERPRINTS`` are
``main``'s fingerprints from before the switch, one per engineering item (``None``: a NO_CALC
record, which has no fingerprint). Brick reproduces them exactly, so it is not a second design
to re-engineer, except the seven in ``_REDERIVED``: re-derived on BOTH variants by the court
structure change (W1/E1 stem steel, the 3'-0" backfill rule, FT-SG-S's heel), worked in
``notes/sunken_garden_court_free_body.md`` §15n, and pinned here at their new values.

A pin also moves, on both variants alike, when a record starts to fingerprint an input it
already graded on (2026-12): the design is the same one, and its seal now sees more of it.
The canopy's six moved again when its wind height came to be read off the ground within 30 feet.

Slow: one full check run. ``scripts/verify.sh`` runs it; ``--fast`` skips it.
"""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.slow

#: Items the court structure change re-derived on both variants (free body §15n); their pins
#: below are the re-derived values, every other pin is main's pre-switch value.
_REDERIVED = {
    "retaining_system/W-SG-ARCH",
    "column_support/W-SG-W1",
    "column_support/W-SG-E1",
    "retaining_wall/W-SG-S",
    "retaining_wall/W-SG-W2",
    "retaining_wall/W-SG-E2",
    "thermal_break_transfer/W-SG-ARCH",
}

FINGERPRINTS = {
    "base_rotation/PT-SG-BF1": '5a1882933c721d22',
    "base_rotation/PT-SG-BF3": '5adaf4fc5f97a514',
    "base_rotation/PT-SG-BR1": '64f625715d080bbc',
    "base_rotation/PT-SG-BR3": '4ea869953101f3bd',
    "column_head_joint/PT-SG-BF1": 'c3d682c1c01774dc',
    "column_head_joint/PT-SG-BF3": '47e85e1a268ada05',
    "column_head_joint/PT-SG-BR1": '29ee7cfd1cb88e47',
    "column_head_joint/PT-SG-BR3": '2c6890e03abd0214',
    # re-derived by the structure lane (§15n)
    "column_support/W-SG-E1": 'abef83570df2046b',
    # re-derived by the structure lane (§15n)
    "column_support/W-SG-W1": '88288c671f4f3b85',
    "deck_post/PT-SG-BF1": 'f1ab6a8f367abc98',
    "deck_post/PT-SG-BF3": '2161e4f2cd17b69c',
    "deck_post/PT-SG-BR1": '134a933965fa58d9',
    "deck_post/PT-SG-BR3": '6b85e990eea31787',
    "deck_tie/FS-BW-FLOOR": 'b0129f753e47d5e9',
    "glulam_beam/BM-SG-BLE": '2897767354dbc107',
    "glulam_beam/BM-SG-BLW": '86abdbf6e028b69d',
    "lateral_system/RF-BW-CANOPY": 'b4435d6a604e12ca',
    "rafter/RF-BW-CANOPY": None,
    "rafter/RF-GARAGE": None,
    # re-derived by the structure lane (§15n)
    "retaining_system/W-SG-ARCH": 'd1092f9c12dc2c8e',
    # re-derived by the structure lane (§15n)
    "retaining_wall/W-SG-E2": '125406702e91dd5e',
    # re-derived by the structure lane (§15n)
    "retaining_wall/W-SG-S": '5d1cea041225c431',
    # re-derived by the structure lane (§15n)
    "retaining_wall/W-SG-W2": '328cec8f875d404c',
    "roof_beam/BM-BW-RE": '57821a5ce10b91aa',
    "roof_beam/BM-BW-RW": '982414c673cd7a24',
    # re-derived by the structure lane (§15n)
    "thermal_break_transfer/W-SG-ARCH": '41fafd412fadef54',
    "veneer_anchor/W-B-BRICK": None,
    "wood_roof_post/PT-BW-CNW": '1763e3cf12fd676d',
    "wood_roof_post/PT-BW-CW": 'ad05fcff746f2678',
    "wood_roof_post/PT-BW-RE": '00477a08d04fc2f9',
    "wood_roof_post/PT-BW-RNE": '5c065c05f3946f9a',
}


@pytest.fixture(scope="module")
def brick(catlin_brick_ctx):
    from typehaus.checks.run import run_checks

    return catlin_brick_ctx, run_checks(catlin_brick_ctx)


def test_the_brick_variant_has_no_new_check_failures(brick, catlin_check_report) -> None:
    from _helpers import fail_identities

    _ctx, report = brick
    new = fail_identities(report) - fail_identities(catlin_check_report())
    assert not new, sorted(new)


def test_the_brick_variant_has_exactly_the_pre_switch_register(brick) -> None:
    from typehaus.engineering.discovery import engineering_item_ids

    ctx, report = brick
    items = set(engineering_item_ids(ctx.engineering, report.findings))
    assert items == set(FINGERPRINTS)
    assert "veneer_anchor/W-B-BRICK" in items


def test_the_brick_variant_reproduces_the_pre_switch_fingerprints(brick) -> None:
    from typehaus.engineering import Status, fingerprint

    ctx, _report = brick
    got = {item: None if ctx.engineering[item].status is Status.NO_CALC
           else fingerprint(ctx.engineering[item]) for item in FINGERPRINTS}
    assert got == FINGERPRINTS
