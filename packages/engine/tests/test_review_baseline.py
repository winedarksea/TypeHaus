"""Review baseline: mark, edit the source, the change shows with old and new footprints."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from _helpers import copy_house
from typer.testing import CliRunner

from typehaus.cli.app import app


@pytest.fixture
def house(tmp_path: Path, starter_dir: Path) -> Path:
    return copy_house(starter_dir, tmp_path / "starter")


def test_no_baseline_is_null_not_zero_changes(house: Path) -> None:
    result = CliRunner().invoke(app, ["review", "changes", str(house), "--json"])
    assert result.exit_code == 1
    assert json.loads(result.output) == {"baseline": None}


def test_mark_then_move_a_wall_reports_old_and_new_footprints(house: Path) -> None:
    testclient = pytest.importorskip("fastapi.testclient")
    from typehaus.server.app import create_app

    with testclient.TestClient(create_app(house)) as client:
        assert client.get("/review/changes").json() == {"baseline": None}
        head = client.post("/review/baseline", json={"label": "before"}).json()["baseline"]
        assert head["label"] == "before" and head["findings_complete"]
        assert client.get("/review/baseline").json()["baseline"]["baseline_id"] == \
            head["baseline_id"]

        unchanged = client.get("/review/changes").json()
        assert unchanged["changes"] == [] and not unchanged["source_changed"]

        storey = house / "plan" / "storeys" / "main.py"
        # W-102 runs N-2 -> N-3: push both nodes 2 ft east, wherever the template puts them.
        storey.write_text(re.sub(r'(tag="N-[23]", position=pt\(ft\()(\d+)',
                                 lambda m: f"{m[1]}{int(m[2]) + 2}", storey.read_text()))
        client.app.state.project.rebuild()  # what the file watcher does

        payload = client.get("/review/changes").json()
        assert payload["source_changed"] and payload["output_changed"]
        wall = next(c for c in payload["changes"] if c["tag"] == "W-102")
        assert wall["kind"] == "moved" and wall["uid"] and wall["storey"] == "main"
        shift = wall["new"]["bbox"][0] - wall["old"]["bbox"][0]
        assert shift == pytest.approx(2 * 0.3048, abs=1e-3)
        assert wall["old"]["ring"] and wall["new"]["ring"]

        assert client.delete("/review/baseline").json() == {"deleted": True}
        assert client.get("/review/changes").json() == {"baseline": None}


def test_second_untagged_instance_is_changed_and_corrupt_file_is_refused(tmp_path: Path) -> None:
    from typehaus.findings import failed
    from typehaus.review.baseline import (
        BaselineUnreadable,
        open_findings,
        read_baseline,
    )
    from typehaus.review.changes import finding_deltas
    from typehaus.review.identity import baseline_path

    one = [failed("x.rule", "first")]
    baseline = {"findings": open_findings(one), "findings_complete": True}
    deltas = finding_deltas(baseline, one + [failed("x.rule", "second")], False)
    assert deltas["new"] == [] and deltas["changed"][0]["count"] == 2

    path = baseline_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text("{truncated")
    with pytest.raises(BaselineUnreadable):
        read_baseline(tmp_path)
