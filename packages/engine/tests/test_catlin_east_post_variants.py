"""The canopy's east supports are a SWITCH, and every position has no new FAILs.

``params/north_entry_frame.py`` carries ``EAST_POST_SYSTEM = "steel" | "kdat" | "cast"``
(owner, 2026-09-29), and the promise the switch makes is that changing the word lands on a
known state rather than a design pass. This module keeps the promise: each variant is
copied to a sandbox, the one line is rewritten, the house is loaded and checked, and the
report must carry no failures. The hall-bath WC drain clears its floor truss in every variant.
The north entry's engineering items must be exactly the set
``notes/canopy_garage_diaphragm.md`` works for that variant.

Slow: three full check runs. ``scripts/verify.sh`` runs it; ``--fast`` skips it.
"""

from __future__ import annotations

import pytest
from _helpers import east_variant_house

pytestmark = [pytest.mark.slow, pytest.mark.catlin]

# The four landing piers and the pinned 14" piers under the east posts are footing piers, graded
# prescriptively (decision 16). Steel's 12" piers stand past 3 diameters: deck_post items.
_COMMON = {
    "deck_tie/FS-BW-FLOOR", "lateral_system/RF-BW-CANOPY", "rafter/RF-BW-CANOPY",
    "roof_beam/BM-BW-RE", "roof_beam/BM-BW-RW",
    # The west chords are 6x6 KDAT in every variant: their heads and bases are graded both
    # ways since 2026-09-30 (notes/canopy_west_band.md §5).
    "wood_roof_post/PT-BW-CNW", "wood_roof_post/PT-BW-CW",
}

#: ``variant -> the north entry's engineering items``, per the note's §5-§7.
EXPECTED = {
    "steel": _COMMON | {"steel_post/PT-BW-RE", "steel_post/PT-BW-RNE",
                        "deck_post/PT-BW-PE", "deck_post/PT-BW-PNE"},
    "kdat": _COMMON | {"wood_roof_post/PT-BW-RE", "wood_roof_post/PT-BW-RNE"},
    "cast": _COMMON | {
        "base_rotation/PT-BW-RE", "base_rotation/PT-BW-RNE",
        "column_base/PT-BW-RE", "column_base/PT-BW-RNE",
        "column_head_joint/PT-BW-RE", "column_head_joint/PT-BW-RNE",
        "deck_post/PT-BW-RE", "deck_post/PT-BW-RNE"},
}


def _north_entry(items) -> set[str]:
    return {item for item in items if "-BW-" in item or item.startswith("steel_post/")}


@pytest.fixture(scope="module", params=sorted(EXPECTED))
def variant(request, tmp_path_factory):
    from typehaus.checks.run import build_context, run_checks
    from typehaus.source import load_plan

    name = request.param
    house = east_variant_house(tmp_path_factory.mktemp(f"east-{name}") / "house", name)
    loaded = load_plan(house)
    assert loaded.plan is not None, [f.message for f in loaded.findings]
    ctx, _ = build_context(loaded.plan, house)
    return name, ctx, run_checks(ctx)


def test_the_variant_has_no_new_check_failures(variant, catlin_check_report) -> None:
    from _helpers import fail_identities

    name, _ctx, report = variant
    new = fail_identities(report) - fail_identities(catlin_check_report())
    assert not new, f"EAST_POST_SYSTEM = {name!r}; new failures: {sorted(new)}"


def test_the_variant_has_exactly_its_items(variant) -> None:
    name, ctx, _report = variant
    assert _north_entry(ctx.engineering) == EXPECTED[name]


def test_every_north_entry_item_is_graded(variant) -> None:
    from typehaus.engineering.item import Status

    name, ctx, _report = variant
    for item in sorted(EXPECTED[name] - {"rafter/RF-BW-CANOPY"}):
        record = ctx.engineering[item]
        if item == "lateral_system/RF-BW-CANOPY":
            assert record.status is Status.OK, f"{name}: {record.summary}"
            assert not record.missing
            continue
        if name == "steel" and item.startswith("deck_post/"):
            # A 12" pier under a pinned steel post: nothing holds its head, so k is not known.
            assert record.status is Status.INCOMPLETE
            assert "what holds the head" in record.missing[0]
            continue
        assert record.status is Status.OK, f"{name}: {item} is {record.status}: {record.summary}"


def test_the_canopy_delivers_to_the_garage_in_every_variant(variant) -> None:
    name, ctx, _report = variant
    record = ctx.engineering["lateral_system/RF-BW-CANOPY"]
    names = {s.name for s in record.limit_states}
    assert {"joint boundary nailing, along", "W-G-S delivered shear on the surplus",
            "RF-GARAGE unit-shear increment"} <= names, name
