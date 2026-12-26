"""``haus check --about``: the subset leaves out no check that could speak about a run."""

from __future__ import annotations

import pytest

from typehaus.checks.reads import KINDS, checks_about
from typehaus.checks.registry import registered, run_checks
from typehaus.checks.run import build_context
from typehaus.cli.about import Options, _about, differing, look, shapes
from typehaus.quantities import inch
from typehaus.source import load_plan

_RUN_CLASSES = ("PipeRun", "DuctRun", "ConduitRun", "DrainCleanout", "PipeAccessory",
                "SleevePenetration")


@pytest.fixture(scope="module")
def plan(starter_dir):
    return load_plan(starter_dir).plan


def _findings(plan, house):
    ctx, _ = build_context(plan, house)
    out: dict[str, set] = {}
    for f in run_checks(ctx).findings:
        out.setdefault(f.check_id, set()).add((f.result, f.message, f.element_tags))
    return out


def test_every_check_a_run_changes_is_in_the_subset(plan, starter_dir):
    """Taken out, runs change what some checks say. Each of those must be selected, however it
    came to see the run; one seen only through framing belongs in ``reads.INDIRECT``."""
    bare = plan.model_copy(update={"elements": {
        storey: tuple(e for e in items if type(e).__name__ not in _RUN_CLASSES)
        for storey, items in plan.elements.items()}})
    with_runs, without = _findings(plan, starter_dir), _findings(bare, starter_dir)
    changed = {cid for cid in with_runs.keys() | without.keys()
               if with_runs.get(cid) != without.get(cid)}
    ids = {cid for cid, _fn in registered()}
    assert changed & ids <= set(checks_about(registered(), KINDS))


def test_a_moved_vertex_reads_the_same_as_the_full_check(plan, starter_dir):
    tag = next(e.tag for e in plan.all_elements()
               if type(e).__name__ == "PipeRun" and e.system.value == "drain")
    run = plan.by_tag(tag)
    first = run.path[0]
    point = type(first)(first.x + inch(12), first.y)
    moved = run.model_copy(update={"path": (point, *run.path[1:])})
    edited = plan.model_copy(update={"elements": {
        storey: tuple(moved if e.tag == tag else e for e in items)
        for storey, items in plan.elements.items()}})
    assert differing(shapes(plan), shapes(edited)) == (tag,)
    ctx, resolved = build_context(edited, starter_dir)
    full = [*resolved, *run_checks(ctx).findings]
    some = [*resolved, *run_checks(ctx, only=checks_about(
        registered(), frozenset({"pipe"}))).findings]
    assert _about(edited, ctx.model, full, [tag]) == _about(edited, ctx.model, some, [tag])


def test_an_unknown_tag_fails(starter_dir):
    seen = look(Options(starter_dir, ("NOT-A-TAG",)), ("NOT-A-TAG",), None)
    assert seen.missing == ("NOT-A-TAG",) and seen.failed
