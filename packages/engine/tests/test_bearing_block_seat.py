"""``structural.bearing_block_seat``: a point-load stud over a 2x6 box stands on a cheek."""

from __future__ import annotations

import copy
import dataclasses
from types import SimpleNamespace

from shapely.geometry import Polygon

from typehaus.checks.structural.bearing_block_seat import bearing_block_seat
from typehaus.findings import Result
from typehaus.resolve.framing.footprint import member_footprint


def _findings(model, drop_cheeks_of: str | None = None):
    live = copy.copy(model)  # shallow: only this copy's floors list is replaced
    live.floors = [dataclasses.replace(f, members=tuple(
        m for m in f.members if "-cheek-" not in m.child_key)) if f.tag == drop_cheeks_of else f
        for f in model.floors]
    return bearing_block_seat(SimpleNamespace(plan=model.plan, model=live))


def _boxed_under_bm_m_hall(model, cheek: bool):
    """FS-M-NE's solid block under W-M-C5's end stud redrawn as a box: a top rail, and a
    cheek or none. No run crosses that bay, so the house itself has no box there."""
    [floor] = [f for f in model.floors if f.tag == "FS-M-NE"]
    [stud] = [m for w in model.walls if w.tag == "W-M-C5" for m in w.members
              if m.child_key == "stud-000"]
    ring = Polygon(member_footprint(stud)[0])
    block = max((m for m in floor.members if m.child_key.startswith("bearing-block-")),
                key=lambda m: ring.intersection(Polygon(member_footprint(m)[0])).area)
    parts = [dataclasses.replace(block, child_key=f"{block.child_key}-{part}")
             for part in ("rail-top", *(("cheek-0",) if cheek else ()))]
    live = copy.copy(model)
    live.floors = [dataclasses.replace(f, members=(
        *(m for m in f.members if m is not block), *parts)) if f is floor else f
        for f in model.floors]
    return live


def test_a_beams_end_stud_stands_on_a_cheek(catlin_model_ro) -> None:
    findings = _findings(_boxed_under_bm_m_hall(catlin_model_ro, cheek=True))
    passes = {f.element_tags: f for f in findings if f.result is Result.PASS}
    assert "W-M-C5 stud-000" in passes[("FS-M-NE",)].message


def test_the_same_stud_fails_once_the_box_has_no_cheek(catlin_model_ro) -> None:
    findings = _findings(_boxed_under_bm_m_hall(catlin_model_ro, cheek=False))
    fails = [f.element_tags for f in findings if f.result is Result.FAIL]
    assert ("FS-M-NE", "W-M-C5", "BM-M-HALL") in fails


def test_a_header_jack_fails_once_its_box_has_no_cheek(catlin_model_ro) -> None:
    fails = [f.element_tags for f in _findings(catlin_model_ro, "FS-S-WEST")
             if f.result is Result.FAIL]
    assert ("FS-S-WEST", "W-S-C2B", "header-0") in fails


def test_a_bearing_walls_header_jack_over_a_box_stands_on_a_cheek(catlin_model_ro) -> None:
    # W-S-C2B (BEARING) carries RF-HOUSE and FS-ATTIC on header-0; DU-M-ERV-R-LIVING runs
    # clear of the jack so FS-S-WEST's and FS-S-EAST's boxes keep a cheek under it.
    findings = _findings(catlin_model_ro)
    assert not [f for f in findings if f.result is Result.FAIL]
    passes = {f.element_tags[0]: f.message for f in findings if f.result is Result.PASS}
    assert "W-S-C2B jack-0-l0" in passes["FS-S-WEST"] and "W-S-C2B jack-0-l0" in passes["FS-S-EAST"]
