"""``haus serve`` outlives a broken house: it opens, names the file, and recovers on the fix."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from _helpers import HOUSES, HOUSE_IGNORE
from fixtures.testland import TESTLAND, as_testland

from typehaus.findings import HouseInputError
from typehaus.server.watch import is_project_source_change
from typehaus.source import PatchOp, WritebackError, fmt_house
from typehaus.source.coordinator import ProjectCoordinator

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from typehaus.server import state as server_state  # noqa: E402
from typehaus.server.app import create_app  # noqa: E402

BREAKS = {
    "editable syntax error": ("plan/storeys/main.py", "\nNODES = [\n", "loader.syntax_error"),
    "manifest error": ("plan/manifest.py", "\nraise KeyError('gone')\n", "loader.import_error"),
    "plan calls sys.exit": ("plan/manifest.py", "\nraise SystemExit(3)\n", "loader.import_error"),
    "bad preferences": ("preferences.toml", "\nnot toml\n", "engine.build_failed"),
}


@pytest.fixture
def house(tmp_path: Path) -> Path:
    return Path(shutil.copytree(HOUSES / "empty", tmp_path / "empty", ignore=HOUSE_IGNORE))


def _blamed(payload: dict) -> dict:
    assert "storeys" not in payload and payload["ok"] is False
    assert payload["checksPending"] is False
    return next(f for f in payload["findings"] if f["severity"] == "error")


@pytest.mark.parametrize("rel, tail, check_id", BREAKS.values(), ids=BREAKS)
def test_broken_house_is_served_and_recovers(house: Path, rel, tail, check_id) -> None:
    good = (house / rel).read_text()
    (house / rel).write_text(good + tail)
    with TestClient(create_app(house)) as client:
        finding = _blamed(client.get("/model").json())
        assert finding["check_id"] == check_id
        assert finding["source_loc"]["file"] == rel
        assert finding["source_loc"]["line"] > good.count("\n")
        assert is_project_source_change(house, house / rel, broken=True)

        (house / rel).write_text(good)
        client.post("/build")
        assert "storeys" in client.get("/model").json()


def test_fmt_and_an_edit_refuse_a_half_typed_file_by_name_and_line(house: Path) -> None:
    main = house / "plan/storeys/main.py"
    line = main.read_text().count("\n") + 2
    main.write_text(main.read_text() + "\nNODES = [\n")
    before = {f: f.read_text() for f in house.rglob("*.py")}
    with pytest.raises(HouseInputError, match=rf"never closed \(plan/storeys/main.py:{line}\)"):
        fmt_house(house)
    op = PatchOp("update", "Wall", "W-NONE", {"top": "8'"})
    with pytest.raises(WritebackError, match=rf"never closed \(plan/storeys/main.py:{line}\)"):
        ProjectCoordinator(house).can_route([op])
    assert {f: f.read_text() for f in house.rglob("*.py")} == before


def test_a_raising_resolver_is_a_finding_not_a_crash(house: Path, monkeypatch) -> None:
    def explode(_plan):
        raise RuntimeError("no such wall")

    with monkeypatch.context() as patched:
        patched.setattr(server_state, "resolve", explode)
        with TestClient(create_app(house)) as client:
            finding = _blamed(client.get("/model").json())
    assert finding["message"] == "resolving the plan failed: RuntimeError: no such wall"


def test_crashed_checks_land_instead_of_hanging(house: Path) -> None:
    state = server_state.ProjectState.open(house)
    state._flush_checks()
    (house / "preferences.toml").write_text("not toml\n")
    assert state.model is not None
    state._queue_checks(state.revision(), state.plan, state.model, [])
    state._flush_checks()
    assert state.broken and not state.checks_pending
    assert state.findings[-1].source_loc.file == "preferences.toml"
    (house / "preferences.toml").write_text("[structural]\nbalcony_planter = { soil = 1 }\n")
    state._queue_checks(state.revision(), state.plan, state.model, [])
    state._flush_checks()
    refused = [f for f in state.findings if "unknown key soil" in f.message]
    assert len(refused) == 1 and refused[0].fix_hint is None   # said once, and no engine line


def test_the_payload_names_the_checks_a_place_does_not_run(house: Path) -> None:
    rules = house / "preferences.toml"
    rules.write_text(rules.read_text().replace('"mn-2020"', f'"{TESTLAND.name}"'))
    with as_testland(), TestClient(create_app(house)) as client:
        client.app.state.project._flush_checks()
        line = client.get("/model").json()["notRun"][0]
        assert "does not adopt" in line and client.get("/checks").json()["notRun"][0] == line
