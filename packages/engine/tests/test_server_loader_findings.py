"""Loader findings must survive the resolve+checks pipeline and reach the client.

`rebuild()` collected them and `_resolve_and_check` then overwrote `self.findings` with the
resolve findings alone, so `loader.uneditable_movable_element` — the error explaining why a
drag will not persist — never reached `GET /model`. The fast edit path zeroed them too.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from _helpers import CATLIN, serve


def _loader_errors(findings: list[dict]) -> list[dict]:
    return [f for f in findings if f["check_id"] == "loader.uneditable_movable_element"]


@pytest.fixture
def client(uneditable_house: Path):
    with serve(uneditable_house) as c:
        yield c, uneditable_house


def test_loader_findings_reach_the_model_endpoint(client) -> None:
    c, _ = client
    model = c.get("/model").json()
    errs = _loader_errors(model["findings"])
    assert errs, "loader error was swallowed by the resolve/checks overwrite"
    assert model["ok"] is False


def test_loader_findings_survive_a_fast_edit(client) -> None:
    """The fast path never reloads source, so the load-time findings still hold — dropping
    them would make the error blink out until the next full rebuild."""
    c, _ = client
    model = c.get("/model").json()
    # `model["walls"]` is ordered by uid, so which one lands first is arbitrary. A
    # `FoundationWall` 422s ("no editable file hosts update Wall") — a real writeback gap,
    # `type: "Wall"` does not reach a FoundationWall — so pick a wall the op can address.
    foundation = {w["tag"] for w in model["walls"] if w.get("is_foundation")}
    wall = next(w for w in model["walls"] if w["tag"] not in foundation)
    resp = c.patch("/plan", json={
        "revision": model["revision"],
        "ops": [{"op": "update", "type": "Wall", "tag": wall["tag"], "fields": {}}],
    })
    assert resp.status_code == 200, resp.text
    after = c.get("/model").json()
    assert _loader_errors(after["findings"])


def test_clean_house_has_no_loader_errors(starter_dir: Path, tmp_path: Path) -> None:
    """The merge is behavior-neutral for the shipped houses: neither carries a loader ERROR,
    so nothing that passed before starts failing on `ok`."""
    from typehaus.findings import Severity
    from typehaus.source import load_plan

    for house in (starter_dir, CATLIN):
        result = load_plan(house)
        errs = [f for f in result.findings if f.severity is Severity.ERROR]
        assert not errs, (house.name, [f.check_id for f in errs])

pytestmark = pytest.mark.slow


def test_a_missing_enum_member_names_its_enum_and_the_members_there_are(tmp_path: Path) -> None:
    from typehaus.model import Occupancy
    from typehaus.source.load_errors import import_error_finding

    with pytest.raises(AttributeError) as caught:
        Occupancy.HALL  # noqa: B018
    message = import_error_finding(tmp_path, caught.value).message
    assert "Occupancy has no member HALL; its members are BEDROOM" in message
    assert "HALLWAY" in message


@pytest.mark.parametrize(("build", "said"), [
    (lambda m: m.FloorOpening(uid="FO00000001", tag="FO-1"),
     "FloorOpening FO-1 is missing outline"),
    (lambda m: m.Equipment(tag="EQ-1", kind="other", name="Fan"),
     "Equipment EQ-1 is missing footprint; has no field name"),
    (lambda m: m.FloorOpening(tag="FO-1", outline=5), "FloorOpening outline: "),
])
def test_an_element_that_does_not_load_names_the_field(tmp_path: Path, build, said) -> None:
    import typehaus.model
    from typehaus.source.load_errors import import_error_finding

    with pytest.raises(ValueError) as caught:
        build(typehaus.model)
    message = import_error_finding(tmp_path, caught.value).message
    assert message.startswith(f"error importing plan: {said}") and "\n" not in message
