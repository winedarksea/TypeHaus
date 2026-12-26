"""``haus check --about``: what concerns a run is picked out and nothing that fails is left out."""

from __future__ import annotations

import json
import shutil
import subprocess

import pytest
from typer.testing import CliRunner

from typehaus.cli.about import CHANGED, Options, differing, look, shapes
from typehaus.findings import Result
from typehaus.quantities import inch
from typehaus.source import load_plan


@pytest.fixture(scope="module")
def plan(starter_dir):
    return load_plan(starter_dir).plan


def _look(monkeypatch, plan, house, about, baseline=None):
    from types import SimpleNamespace

    monkeypatch.setattr("typehaus.cli.about.load_plan",
                        lambda _house: SimpleNamespace(plan=plan, findings=[]))
    return look(Options(house, (about,)), (about,), baseline)


def _edited(plan, tag, replacement):
    return plan.model_copy(update={"elements": {
        storey: tuple(e for e in (replacement if e.tag == tag else e for e in items)
                      if e is not None)
        for storey, items in plan.elements.items()}})


def test_a_moved_trunk_reports_the_branches_it_leaves_behind(monkeypatch, plan, starter_dir):
    """Their findings name the branches, never the trunk that was moved."""
    trunk = plan.by_tag("DU-B-SUP-TRUNK")
    point = type(trunk.path[0])
    moved = _edited(plan, trunk.tag, trunk.model_copy(update={"path": tuple(
        point(p.x + inch(30), p.y + inch(18)) for p in trunk.path)}))
    assert differing(shapes(plan), shapes(moved)) == (trunk.tag,)
    seen = _look(monkeypatch, moved, starter_dir, trunk.tag)
    assert any(trunk.tag in f.element_tags for f in seen.near)
    assert any(f.result is Result.FAIL and "lands on nothing" in f.message
               for f in seen.elsewhere)
    assert seen.failed and len(seen.near) + len(seen.elsewhere) == len(seen.findings)


def test_a_deleted_run_is_graded_by_what_it_leaves(monkeypatch, plan, starter_dir):
    seen = _look(monkeypatch, _edited(plan, "PR-M-WASH-DRAIN", None), starter_dir, CHANGED,
                 shapes(plan))
    assert seen.removed == ("PR-M-WASH-DRAIN",) and not seen.tags
    assert any(f.result is Result.FAIL and f.check_id == "integrity.drain_cleanout"
               for f in seen.findings) and seen.failed


def test_an_unknown_tag_fails(starter_dir):
    seen = look(Options(starter_dir, ("NOT-A-TAG",)), ("NOT-A-TAG",), None)
    assert seen.missing == ("NOT-A-TAG",) and seen.failed


def test_json_stays_json_where_git_has_no_head(tmp_path, starter_dir):
    from typehaus.cli.app import app

    house = tmp_path / "copy"
    shutil.copytree(starter_dir, house, ignore=shutil.ignore_patterns("out", "__pycache__"))
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    done = CliRunner().invoke(app, ["check", str(house), "--about", CHANGED, "--json"])
    said = json.loads(done.stdout)
    assert said["loaded"] and "cannot compare with git HEAD" in said["notes"][0]
