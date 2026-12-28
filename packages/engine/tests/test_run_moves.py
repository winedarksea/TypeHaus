"""A finding's suggested move: typed back as printed, it clears that finding."""

from __future__ import annotations

import re

from typehaus import inch, pt
from typehaus.checks.mep._format import plan_inches
from typehaus.checks.mep.run_moves import Track, authored_points, shifted, slid
from typehaus.quantities import M_PER_IN


def _track(*points: tuple[float, float, float]) -> Track:
    return Track("pipe", "PR-X", tuple((x * M_PER_IN, y * M_PER_IN) for x, y, _z in points),
                 tuple(z * M_PER_IN for *_xy, z in points))


def _inches(track: Track) -> list[tuple[float, ...]]:
    return [tuple(round(v / M_PER_IN, 4) for v in (*p, z))
            for p, z in zip(track.path, track.z, strict=True)]


def test_a_dimension_reads_back_as_it_is_typed():
    assert [plan_inches(v * M_PER_IN) for v in (246, 22.0625, -0.0, 1 / 3)] \
        == ['246"', '22.0625"', '0"', '0.33"']


def test_a_leg_carries_the_neighbours_it_would_slant_and_stretches_the_others():
    # East 40, up 30, north 20: slid north, the riser comes along and the last leg shortens.
    move = shifted(_track((0, 0, 0), (40, 0, 0), (40, 0, 30), (40, 20, 30)), 0, 1, 4 * M_PER_IN)
    assert (move.first, move.last) == (0, 2)
    assert _inches(move.after) == [(0, 4, 0), (40, 4, 0), (40, 4, 30), (40, 20, 30)]
    # Past the last leg's length it would turn back on itself: no such move.
    assert shifted(_track((0, 0, 0), (40, 0, 0), (40, 20, 0)), 0, 1, 21 * M_PER_IN) is None


def test_an_end_that_lies_along_the_move_only_stretches():
    move = slid(_track((0, 0, 0), (40, 0, 0)), 1, 1, 0, 3 * M_PER_IN)
    assert _inches(move.after) == [(0, 0, 0), (43, 0, 0)]


def test_a_point_the_resolver_added_is_not_counted_as_the_plans():
    """The drop from a duct's end to its register repeats the last plan point."""
    from types import SimpleNamespace

    from typehaus.model.mep import DuctRun

    duct = DuctRun.model_construct(tag="DU-X", path=(pt(inch(0), inch(0)), pt(inch(40), inch(0))))
    ctx = SimpleNamespace(model=SimpleNamespace(plan=SimpleNamespace(by_tag=lambda _tag: duct)))
    start, end = (0.0, 0.0), (40 * M_PER_IN, 0.0)
    assert authored_points(ctx, "DU-X", (start, end, end)) == range(2)
    assert authored_points(ctx, "DU-X", (start, start, end)) == range(1, 3)
    assert authored_points(ctx, "DU-X", (start, (1.0, 1.0))) is None


def _typed(plan, text: str):
    """The first move ``text`` offers, typed into ``plan`` as printed."""
    first = text.split(": ", 1)[1].split("; or ")[0]
    for a, b, tag, axis, listed in re.findall(
            r'points? (\d+)(?: to (\d+))? of (\S+) [\d.]+"[^,]*, to (x|y|elevation) '
            r'(-?[\d.]+"(?:, -?[\d.]+")*)', first):
        held = range(int(a) - 1, int(b or a))
        values = [float(v) for v in re.findall(r"-?[\d.]+", listed)]
        typed = dict(zip(held, values if len(values) > 1 else values * len(held), strict=True))
        storey, run = next((s, e) for s, group in plan.elements.items() for e in group
                           if e.tag == tag)
        if axis == "elevation":
            update = {"elevations": tuple(inch(typed[i]) if i in held else z
                                          for i, z in enumerate(run.elevations))}
        else:
            k = "xy".index(axis)
            update = {"path": tuple(
                pt(*(inch(typed[i] if i in held and j == k else v / M_PER_IN)
                     for j, v in enumerate(p.xy_m))) for i, p in enumerate(run.path))}
        plan = plan.with_elements(storey, [
            e.model_copy(update=update) if e.tag == tag else e for e in plan.elements[storey]])
    return plan


def test_the_moves_the_findings_print_clear_them(starter_dir):
    """Both of a run's clashes, one after the other: the hot trunk dropped onto the cold one."""
    from typehaus.checks.registry import run_checks
    from typehaus.checks.run import build_context_from_model
    from typehaus.resolve import resolve
    from typehaus.source.loader import load_plan

    tag = "PR-B-HW-TRUNK"

    def failing(plan):
        model, findings = resolve(plan)
        ctx = build_context_from_model(model, findings, starter_dir, None)
        return {f.element_tags: f for f in run_checks(ctx, only=["mep.run_interference"]).findings
                if f.result.value == "fail"}

    plan = load_plan(starter_dir).plan
    storey, run = next((s, e) for s, group in plan.elements.items() for e in group
                       if e.tag == tag)
    moved = run.model_copy(update={
        "path": tuple(pt(inch(p.xy_m[0] / M_PER_IN + 4 * (1 <= i <= 3)),
                         inch(p.xy_m[1] / M_PER_IN)) for i, p in enumerate(run.path)),
        "elevations": tuple(inch(z.inches - 2 * (1 <= i <= 3))
                            for i, z in enumerate(run.elevations))})
    broken = plan.with_elements(storey, [moved if e.tag == tag else e
                                         for e in plan.elements[storey]])
    found = failing(broken)
    assert found
    for pair, finding in found.items():
        assert "clear of the other runs" in finding.fix_hint
        assert pair not in failing(_typed(broken, finding.fix_hint)), finding.fix_hint


def test_a_machine_moved_off_its_pipes_is_said_once_with_the_distance(starter_dir):
    from typehaus.checks.registry import run_checks
    from typehaus.checks.run import build_context_from_model
    from typehaus.resolve import resolve
    from typehaus.source.loader import load_plan

    plan = load_plan(starter_dir).plan
    storey, heater = next((s, e) for s, group in plan.elements.items() for e in group
                          if e.tag == "EQ-B-WH")
    x, y = (v / M_PER_IN for v in heater.position.xy_m)

    def advice(dx):
        placed = heater.model_copy(update={"position": pt(inch(x + dx), inch(y))})
        model, findings = resolve(plan.with_elements(storey, [
            placed if e is heater else e for e in plan.elements[storey]]))
        ctx = build_context_from_model(model, findings, starter_dir, None)
        return run_checks(ctx, only=["mep.equipment_pipe_ports"]).findings

    assert [f.result.value for f in advice(0)] == ["pass"]
    [found] = advice(8)
    assert found.result.value == "advisory" and '8" east' in found.message
    assert {"PR-B-CW-WH", "PR-B-HW-WH"} < set(found.element_tags)
    assert "x 165" in found.fix_hint


def test_a_move_says_what_the_run_still_meets_and_makes_no_fitting(starter_dir):
    """PR-A lies between two crossings: parting it from one drives it into the other, and a
    crossing slid to PR-A's very end is a crossing still, not a tee."""
    from typehaus.checks.registry import run_checks
    from typehaus.checks.run import build_context_from_model
    from typehaus.model.mep import PipeRun
    from typehaus.resolve import resolve
    from typehaus.source.loader import load_plan

    def vent(tag, a, b, z):
        return PipeRun(uid=f"pr-{tag[-1].lower() * 6}", tag=tag, system="vent", material="PVC",
                       diameter=inch(1.5), path=(pt(*map(inch, a)), pt(*map(inch, b))),
                       elevations=(inch(z), inch(z)))

    plan = load_plan(starter_dir).plan
    storey = plan.storeys[0].tag
    model, findings = resolve(plan.with_elements(storey, [
        *plan.elements[storey], vent("PR-A", (-600, 0), (-500, 0), 50),
        vent("PR-B", (-580, -50), (-580, 50), 50.5), vent("PR-C", (-520, -50), (-520, 50), 49.5)]))
    ctx = build_context_from_model(model, findings, starter_dir, None)
    hints = {f.element_tags: f.fix_hint
             for f in run_checks(ctx, only=["mep.run_interference"]).findings
             if f.result.value == "fail"}
    assert set(hints) == {("PR-A", "PR-B"), ("PR-A", "PR-C")}
    for (_a, crossing), hint in hints.items():
        other = {"PR-B": "PR-C", "PR-C": "PR-B"}[crossing]
        for move in hint.split("To part them: ")[1].split(". Path points")[0].split("; or "):
            assert " of PR-A " not in move or f"still meets {other}" in move \
                or "clear of" in move and "1.375" not in move, hint
        assert '17.25"' not in hint, hint
