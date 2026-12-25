"""The handoff list, against the reference house — counts that must match their sources.

Every item here is a claim about catlin, and the value of the file is that each assertion
re-derives the number from the *other* side: the sleeve count from ``model.sleeves``, the
RO count from ``model.openings``, the hold-down count from the takeoff row it was split out
of. A handoff list that only agreed with itself would not be a check on anything.
"""

from __future__ import annotations

from typehaus.jurisdictions.minnesota import MN_2020
from typehaus.schedule.handoff import handoff_items
from typehaus.schedule.model import Visit
from typehaus.schedule.roof_penetrations import roof_penetrations


def _visit(trade, tags=()):
    return Visit(slug=f"task/{trade}/building", id="x", package=f"task/{trade}/building",
                 label="", trade=trade, storey="building", element_tags=tuple(tags))


def test_the_pour_lists_every_cast_in_sleeve(catlin_model_ro) -> None:
    items = handoff_items(catlin_model_ro, _visit("concrete"))
    sleeves = [item for item in items if item.id.startswith("sleeves:")]
    # A framed-wall sleeve (the two ERV seals, the balcony hydrant's bore) is never cast.
    cast = [s for s in catlin_model_ro.sleeves if s.host_category != "framed_wall"]
    assert len(cast) == len(catlin_model_ro.sleeves) - 3
    assert sum(item.count for item in sleeves) == len(cast)
    # Each cites the sheet that draws it; the plan's sleeves 1-5 are the garage's.
    by_sheet = {ref: sum(i.count for i in sleeves if i.sheet_ref == ref)
                for ref in {i.sheet_ref for i in sleeves}}
    assert by_sheet == {"S-100": len(cast) - 5, "S-100.1": 5}


def test_a_framed_wall_sleeve_rides_the_trade_that_sets_it(catlin_model_ro) -> None:
    """By host, not by purpose: the hydrant's bore is the plumber's, a duct seal mechanical's."""
    def wall_tags(trade):
        return {tag for i in handoff_items(catlin_model_ro, _visit(trade))
                if i.id.startswith("wall_sleeves:") for tag in i.element_tags}
    assert wall_tags("plumbing") == {"SP-S-BALCONY-HYD"}
    assert wall_tags("mechanical") == {"SP-M-ERV-OA-SEAL", "SP-S-ERV-EA-SEAL"}
    assert not wall_tags("concrete")


def test_every_sleeve_item_names_its_own_elements(catlin_model_ro) -> None:
    items = [i for i in handoff_items(catlin_model_ro, _visit("concrete"))
             if i.id.startswith("sleeves:")]
    for item in items:
        assert len(item.element_tags) == item.count


def test_the_mudsill_item_says_it_has_no_positions(catlin_model_ro) -> None:
    items = {i.id: i for i in handoff_items(catlin_model_ro, _visit("concrete"))}
    anchors = items.get("mudsill_anchors")
    assert anchors is not None and anchors.count
    assert "NOT a set of positions" in anchors.derived
    assert not anchors.element_tags


def test_the_holdown_count_matches_the_takeoff_row(catlin_model_ro) -> None:
    from typehaus.takeoff.anchors import strap_holdown_rows
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG

    rows = strap_holdown_rows(catlin_model_ro, CONFIG.sill_plate_anchors,
                              CONFIG.sill_plate_takeoff_category)
    items = {i.id: i for i in handoff_items(catlin_model_ro, _visit("concrete"))}
    if not rows:
        assert "holdowns" not in items
        return
    assert items["holdowns"].count == sum(row["count"] for row in rows)


def test_the_rough_opening_schedule_covers_every_opening(catlin_model_ro) -> None:
    items = [i for i in handoff_items(catlin_model_ro, _visit("framing"))
             if i.id.startswith("rough_openings:")]
    assert sum(item.count for item in items) == len(catlin_model_ro.openings)
    assert all("ARE the rough opening" in item.derived for item in items)


def test_the_window_order_rides_the_openings_visit(catlin_model_ro) -> None:
    items = {i.id: i for i in handoff_items(catlin_model_ro, _visit("openings"))}
    assert items["window_order"].count == len(catlin_model_ro.openings)
    assert items["window_order"].sheet_ref == "A-602"


def test_nothing_penetrates_catlins_roof_and_the_evidence_says_why(catlin_model_ro) -> None:
    found, evidence = roof_penetrations(catlin_model_ro)
    assert found == []
    assert "exits through a wall" in evidence or "no pipe, duct" in evidence
    item = [i for i in handoff_items(catlin_model_ro, _visit("roofing"))
            if i.id == "roof_penetrations"]
    assert item and item[0].count == 0
    assert "stop" in item[0].label


def test_the_roofer_is_told_of_each_vent_through_the_starters_roof(starter_dir) -> None:
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    model, _findings = resolve(load_plan(starter_dir).plan)
    (item,) = [i for i in handoff_items(model, _visit("roofing"))
               if i.id == "roof_penetrations"]
    assert item.element_tags == ("VR-LAUNDRY-vent-TERM", "VR-RADON-radon-TERM",
                                 "VR-STACK-vent-TERM")


def test_the_braced_wall_item_carries_the_lengths_s103_prints(catlin_model_ro) -> None:
    """The framer's list and S-103 quote one number — the panels are modelled now, so the
    item states what R602.10.3 asks of each storey and what stands on it."""
    items = [i for i in handoff_items(catlin_model_ro, _visit("framing"), MN_2020)
             if i.id.startswith("braced_walls:")]
    assert items, "catlin has braced wall lines"
    assert all("provided against" in item.label for item in items)
    refs = {item.id.partition(":")[2]: item.sheet_ref for item in items}
    assert refs["basement"] == "S-103.1"
    assert {refs[tag] for tag in ("main", "garage") if tag in refs} == {"S-103.2"}
    assert all("hold-downs it names" in item.derived for item in items)


def test_each_trade_only_sees_its_own_items(catlin_model_ro) -> None:
    concrete = {i.id for i in handoff_items(catlin_model_ro, _visit("concrete"))}
    openings = {i.id for i in handoff_items(catlin_model_ro, _visit("openings"))}
    assert not any(i.startswith("sleeves:") for i in openings)
    assert "window_order" not in concrete


def test_a_visits_tag_scope_narrows_its_handoff_list(catlin_model_ro) -> None:
    """Two arrivals in one trade must not hand each other the other's list."""
    every = [i for i in handoff_items(catlin_model_ro, _visit("concrete"))
             if i.id.startswith("sleeves:")]
    if len(every) < 2:
        return
    scoped = _visit("concrete", tags=every[0].scope)
    got = [i for i in handoff_items(catlin_model_ro, scoped)
           if i.id.startswith("sleeves:")]
    assert [i.id for i in got] == [every[0].id]


def test_an_unknown_trade_gets_an_empty_list(catlin_model_ro) -> None:
    assert handoff_items(catlin_model_ro, _visit("furniture")) == []
