"""``?variants=``: a read-only view of the house with options picked, beside the base house."""

from __future__ import annotations

import time

import pytest
from _helpers import serve

_PICKS = "2x4-ci-vinyl"


@pytest.fixture
def client(starter_copy):
    with serve(starter_copy) as c:
        yield c, starter_copy


def _wall_assemblies(payload) -> set[str]:
    return {wall["assembly"] for wall in payload["walls"]}


def test_a_view_is_another_house_and_leaves_the_base_alone(client):
    c, house = client
    before = c.get("/model").json()
    view = c.get("/model", params={"variants": _PICKS}).json()
    assert "HOUSE_WALL_2X4_CI_VINYL" in _wall_assemblies(view) - _wall_assemblies(before)
    assert view["variants"]["picks"] == [_PICKS]
    assert view["baseRevision"] == before["revision"] != view["revision"]

    after = c.get("/model").json()
    assert after["revision"] == before["revision"] and after["walls"] == before["walls"]
    # Exports go aside, never over the base house's files.
    base_glb = c.get("/model.glb").content
    assert c.get("/model.glb", params={"variants": _PICKS}).content != base_glb
    assert (house / "out" / "model.glb").read_bytes() == base_glb


def test_two_areas_build_as_one_house(client):
    c, _ = client
    both = c.get("/model", params={"variants": f"{_PICKS},finished-basement"}).json()
    assert set(both["variants"]["picks"]) == {_PICKS, "finished-basement"}
    assert "HOUSE_WALL_2X4_CI_VINYL" in _wall_assemblies(both)
    base = c.get("/model").json()
    assert len(both["rooms"]) > len(base["rooms"])


def test_versus_base_is_the_difference_of_the_two_estimates(client):
    c, _ = client
    base, view = (c.get("/costs", params=p).json() for p in ({}, {"variants": _PICKS}))
    assert "versus_base" not in base
    for end in ("low", "high"):
        assert view["versus_base"]["bid_total"][end] == pytest.approx(
            view["estimate"]["bid"]["total"][end] - base["estimate"]["bid"]["total"][end])
    assert view["versus_base"]["bid_total"]["low"] != 0


def test_a_base_edit_refreshes_the_view(client):
    c, _ = client
    params = {"variants": _PICKS}
    before = c.get("/model", params=params).json()
    def wall() -> dict:
        view = c.get("/model", params=params).json()
        return next(w for w in view["walls"] if w["tag"] == "W-101")["layers"]

    was = wall()
    patched = c.patch("/plan", json={"ops": [
        {"op": "update", "type": "Wall", "tag": "W-101", "fields": {"top": "11'"}}]})
    assert patched.status_code == 200, patched.text
    after = c.get("/model", params=params).json()
    assert after["revision"] != before["revision"]
    assert after["baseRevision"] == c.get("/model").json()["revision"]
    assert wall() != was


def test_a_view_gets_its_own_checks(client):
    c, _ = client
    params = {"variants": _PICKS}
    assert c.get("/model", params=params).json()["checksPending"]
    kept = c.app.state.variant_views.kept(_PICKS)
    deadline = time.monotonic() + 100
    while kept.checks_pending:  # not over HTTP: parsing the model again and again starves it
        assert time.monotonic() < deadline
        time.sleep(0.2)
    view = c.get("/model", params=params).json()
    base = c.get("/checks").json()["findings"]
    assert view["findings"] == c.get("/checks", params=params).json()["findings"] != base


@pytest.mark.parametrize(("picks", "said"), [
    ("nope", "no variant named"),
    ("as-authored", "only the command line"),
    ("zip-plain,osb-housewrap", "pick one"),
])
def test_picks_the_panel_does_not_offer_are_refused(client, picks, said):
    c, _ = client
    refused = c.get("/model", params={"variants": picks})
    assert refused.status_code == 400 and said in refused.json()["error"]


def test_a_variant_that_does_not_build_says_why(client):
    c, house = client
    path = house / "variants.toml"
    path.write_text(path.read_text() + """
[[variant]]
name = "broken"
area = "basement"
assembly_swaps = { HOUSE_WALL_2X6_ISS_VINYL = "NO_SUCH_WALL" }
""")
    broken = c.get("/model", params={"variants": "broken"})
    assert broken.status_code == 422 and "NO_SUCH_WALL" in broken.json()["error"]
