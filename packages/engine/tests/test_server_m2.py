"""WP2.1 — FastAPI server: model.json contract, revision precondition, undo/redo."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from typehaus.server.events import EventBus
from typehaus.server.watch import is_project_source_change
from _helpers import serve


@pytest.fixture
def client(starter_copy: Path):
    with serve(starter_copy) as c:
        yield c, starter_copy


def test_model_contract_carries_revision_and_provenance(client):
    c, _ = client
    model = c.get("/model").json()
    assert model["revision"]
    assert model["units"] == "imperial"
    assert "findings" in model
    wall = model["walls"][0]
    assert wall["provenance"]["file"].endswith(".py")
    assert wall["provenance"]["line"] > 0


def test_ok_agrees_with_the_findings_it_was_derived_from(client):
    """`ok` must be a function of the findings in the same payload, at any check state.

    This used to be `assert model["ok"] is True`, which raced the Phase-3 async check job:
    `ok` reflects resolve-time findings alone until the job lands, so the assertion passed
    or failed on timing (measured: 1 of 3 identical runs failed). The invariant that does
    hold at every moment is the agreement between `ok` and `findings` — and it also catches
    the starter house's five real code-check ERRORs once the job has landed, instead of
    hiding them behind a coin flip.
    """
    c, _ = client
    model = c.get("/model").json()
    errors = [f for f in model["findings"] if f["severity"] == "error"]
    assert model["ok"] is (not errors), (model["ok"], model["checksPending"], errors)


def test_asset_creation_is_watched_without_observing_output_files(tmp_path: Path):
    house = tmp_path / "house"
    assert is_project_source_change(house, house / "assets" / "placeables.json")
    assert is_project_source_change(house, house / "plan" / "main.py")
    assert not is_project_source_change(house, house / "out" / "model.ifc")


def test_an_edit_to_a_settings_file_rebuilds_a_house_that_builds(tmp_path: Path):
    for name in ("preferences.toml", "variants.toml", "furniture/imports.json"):
        assert is_project_source_change(tmp_path, tmp_path / name)
        assert not is_project_source_change(tmp_path, tmp_path / "out" / name)
    assert not is_project_source_change(tmp_path, tmp_path / "prices.toml")


def test_only_a_configured_underlay_is_served(starter_copy: Path):
    testclient = pytest.importorskip("fastapi.testclient")
    from typehaus.server.app import create_app

    for name in ("page one.png", "private.png"):
        (starter_copy / name).write_bytes(b"PNG")
    with (starter_copy / "preferences.toml").open("a") as file:
        file.write('\n[[underlay]]\npath = "page one.png"\nstorey = "main"\n'
                   'width_m = 10.0\nheight_m = 8.0\n')
    with testclient.TestClient(create_app(starter_copy)) as c:
        (underlay,) = c.get("/model").json()["underlays"]
        assert c.get(underlay["url"]).content == b"PNG"
        assert c.get("/underlay/private.png").status_code == 403
        assert c.get("/underlay/preferences.toml").status_code == 403


def test_model_contract_carries_opening_product_and_handing(client):
    c, _ = client
    model = c.get("/model").json()
    opening = model["openings"][0]
    assert opening["type_ref"]
    assert isinstance(opening["flip_hinge"], bool)
    assert isinstance(opening["flip_swing"], bool)
    wall_tags = {wall["tag"] for wall in model["walls"]}
    wall_uids = {wall["uid"] for wall in model["walls"]}
    assert all(item["host"] in wall_tags for item in model["openings"])
    assert all(item["host"] not in wall_uids for item in model["openings"])


def test_patch_requires_matching_revision(client):
    c, house = client
    stale = c.patch("/plan", json={
        "revision": "STALE",
        "ops": [{"op": "update", "type": "Wall", "tag": "W-101", "fields": {"top": "11'"}}],
    })
    assert stale.status_code == 409


def test_patch_undo_redo_round_trip(client):
    c, house = client
    state = c.app.state.project
    rev = c.get("/model").json()["revision"]
    ok = c.patch("/plan", json={
        "revision": rev,
        "ops": [{"op": "update", "type": "Wall", "tag": "W-101", "fields": {"top": "11'"}}],
    })
    assert ok.status_code == 200
    # The fast path answers before the source writeback lands (→ Phase 2b); flush it before
    # asserting on disk. undo()/redo() flush internally (source is the ground truth there).
    state._flush_writes()
    main = house / "plan" / "storeys" / "main.py"
    assert "ft(11)" in main.read_text()
    assert c.post("/undo").status_code == 200
    assert "ft(11)" not in main.read_text()
    assert c.post("/redo").status_code == 200
    assert "ft(11)" in main.read_text()


def test_preview_returns_reduced_geometry_without_mutating_state(client):
    c, house = client
    state = c.app.state.project
    rev = c.get("/model").json()["revision"]
    resp = c.post("/preview", json={
        "ops": [{"op": "update", "type": "Wall", "tag": "W-101", "fields": {"top": "11'"}}],
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "walls" in body and "openings" in body and "rooms" in body
    assert any(w["tag"] == "W-101" for w in body["walls"])
    # A preview never mutates project state: revision unchanged, nothing queued to disk.
    assert state.revision() == rev
    main = house / "plan" / "storeys" / "main.py"
    assert "ft(11)" not in main.read_text()


def test_preview_rejects_ops_that_cannot_apply_in_memory(client):
    c, _ = client
    resp = c.post("/preview", json={
        "ops": [{"op": "update", "type": "Wall", "tag": "NO-SUCH-WALL", "fields": {"top": "11'"}}],
    })
    assert resp.status_code == 422


def test_undo_with_empty_journal_is_409(client):
    c, _ = client
    assert c.post("/undo").status_code == 409


def test_checks_run_async_after_a_fast_edit(client):
    """→ Phase 3: the fast path's response lands before the check-tier job finishes; the
    findings/ok update in place afterwards without a further revision bump."""
    c, _ = client
    state = c.app.state.project
    state._flush_checks()  # settle the initial open()'s check job before asserting deltas
    rev = c.get("/model").json()["revision"]
    ok = c.patch("/plan", json={
        "revision": rev,
        "ops": [{"op": "update", "type": "Wall", "tag": "W-101", "fields": {"top": "11'"}}],
    })
    assert ok.status_code == 200
    new_rev = ok.json()["revision"]
    assert new_rev != rev
    state._flush_checks()
    assert state.checks_pending is False
    model = c.get("/model").json()
    assert model["revision"] == new_rev  # checks landing doesn't bump the client revision
    assert model["checksPending"] is False
    state._flush_writes()


def _full_disk(_fd):
    raise OSError("disk full")


def test_underlay_calibration_rewrites_only_the_matching_toml_table(tmp_path: Path, monkeypatch):
    from typehaus.server.underlay_calibration import write_underlay_calibration

    preferences = tmp_path / "preferences.toml"
    preferences.write_text(
        "[envelope]\nwall_r = 40\n\n"
        "[[underlay]]  # scan\npath = \"a.png\"  # scan\nstorey = \"main\"\n"
        "origin_x_m = 0  # from the survey\norigin_y_m = 0\nwidth_m = 10\nheight_m = 10\n"
        "# traced twice\nlocked = true\nopacity = 0.25\n\n"
        "[[underlay]]\npath = \"b.png\"\nstorey = \"second\"\n"
        "origin_x_m = 1\norigin_y_m = 2\nwidth_m = 3\nheight_m = 4\n"
        "rotation_deg = 5\nopacity = 0.2\n"
    )
    body = {"path": "a.png", "storey": "main", "origin_x_m": 4, "origin_y_m": 5,
            "width_m": 6, "height_m": 7, "rotation_deg": 8, "opacity": 0.15}
    before = preferences.read_text()
    with monkeypatch.context() as patch, pytest.raises(OSError, match="disk full"):
        patch.setattr("os.fsync", _full_disk)
        write_underlay_calibration(preferences, body)
    assert preferences.read_text() == before and list(tmp_path.iterdir()) == [preferences]
    write_underlay_calibration(preferences, body)
    text = preferences.read_text()
    assert "wall_r = 40" in text and 'path = "b.png"' in text
    # Only the numbers it owns change, and one the table lacked is added to it.
    assert text.split("\n\n")[1] == (
        '[[underlay]]  # scan\npath = "a.png"  # scan\nstorey = "main"\n'
        "origin_x_m = 4  # from the survey\norigin_y_m = 5\nwidth_m = 6\nheight_m = 7\n"
        "# traced twice\nlocked = true\nopacity = 0.15\nrotation_deg = 8")


def test_events_socket_accepts_the_handshake_and_pushes_build_events(client):
    """The UI's liveness signal is the WS handshake itself — a rejected upgrade reads to the
    user as "haus serve not running" even while every GET succeeds (deferred-import ForwardRef
    regression: the endpoint degraded into a required `ws` query param, closing with 403)."""
    c, _ = client
    with c.websocket_connect("/events") as ws:
        c.post("/build")
        assert ws.receive_json()["type"] == "build"


def test_event_bus_broadcasts_to_clients():
    class _FakeWS:
        def __init__(self) -> None:
            self.events: list[dict] = []
            self.accepted = False

        async def accept(self) -> None:
            self.accepted = True

        async def send_json(self, event: dict) -> None:
            self.events.append(event)

    async def run() -> None:
        bus = EventBus()
        ws = _FakeWS()
        await bus.connect(ws)
        await bus.broadcast({"type": "build"})
        assert ws.accepted and ws.events == [{"type": "build"}]

    asyncio.run(run())


def test_macro_resolves_once(client, monkeypatch):
    """A room-aware macro reads the live model's rooms: one resolve per commit, not two."""
    import typehaus.resolve as resolve_pkg
    import typehaus.server.state as state_mod

    c, _ = client
    calls: list[str] = []
    real_resolve, real_preview = state_mod.resolve, resolve_pkg.resolve_preview
    monkeypatch.setattr(state_mod, "resolve",
                        lambda plan: (calls.append("resolve"), real_resolve(plan))[1])
    monkeypatch.setattr(resolve_pkg, "resolve_preview",
                        lambda plan: (calls.append("preview"), real_preview(plan))[1])
    revision = c.get("/model").json()["revision"]
    response = c.post("/macro", json={"macro": "place_placeable", "storey": "main",
                                      "type_ref": "FURN-ARMCHAIR-35", "position": [3.5, 3.0],
                                      "revision": revision})
    assert response.status_code == 200, response.json()
    assert calls == ["resolve"]


def test_macro_response_carries_structured_impacts(client):
    c, _ = client
    placed = c.post("/macro", json={"macro": "place_placeable", "storey": "main",
                                    "type_ref": "FURN-ARMCHAIR-35", "position": [3.5, 3.0]})
    assert placed.status_code == 200, placed.json()
    tag = next(iter(placed.json()["minted"]))
    c.post("/macro", json={"macro": "attach_placeable", "storey": "main", "tag": tag,
                           "wall": "W-101", "face": "left", "distance": 2})
    moved = c.post("/macro", json={"macro": "move_placeable", "storey": "main", "tag": tag,
                                   "position": [4.0, 4.0]}).json()
    assert moved["impacts"] == [{"tag": tag, "kind": "left_behind",
                                 "reason": f"{tag} attachment to W-101 dropped by a free move"}]
    refused = c.post("/macro", json={"macro": "delete_placeable", "storey": "main",
                                     "tag": "ED-Main-SW1"})
    assert refused.status_code in (200, 400)
