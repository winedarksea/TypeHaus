"""``haus check --about``: the checks that can speak about named runs, and their findings."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import time
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from shapely.geometry import LineString, Polygon

from typehaus.checks import Tier
from typehaus.checks.reads import KINDS, checks_about
from typehaus.checks.registry import CheckReport, registered, run_checks
from typehaus.checks.run import build_context
from typehaus.findings import Finding, Result, Severity
from typehaus.model.plan import PlanModel
from typehaus.quantities import inch
from typehaus.source import load_plan

#: ``--about changed``: whatever differs from the last look, or from git HEAD on the first.
CHANGED = "changed"
_RUNS = ("PipeRun", "DuctRun", "ConduitRun", "VentRun")
#: Sit on a named run, so every finding naming one is the run's.
_PARTS = ("DrainCleanout", "PipeAccessory", "SleevePenetration", "Register")
_KIND_OF = {"PipeRun": "pipe", "PipeAccessory": "pipe", "DrainCleanout": "pipe",
            "SleevePenetration": "pipe", "VentRun": "pipe", "DuctRun": "duct",
            "Register": "duct", "ConduitRun": "conduit", "Fixture": "fixture"}
_WATCHED = (*_RUNS, *_PARTS, "Fixture")
_REACH_M = inch(12).meters


@dataclass(frozen=True)
class Options:
    house: Path
    about: tuple[str, ...]
    profile: str | None = None
    tier: Tier | None = None
    suppress: bool = True


@dataclass
class Look:
    """One load of the house and what the subset said about the named elements."""

    tags: tuple[str, ...] = ()
    findings: list[Finding] = field(default_factory=list)
    ran: int = 0
    problems: list[Finding] = field(default_factory=list)  # the loader's
    loaded: bool = False
    missing: tuple[str, ...] = ()
    removed: tuple[str, ...] = ()
    shapes: dict[str, Any] = field(default_factory=dict)
    seconds: float = 0.0

    @property
    def failed(self) -> bool:
        errors = (*self.problems, *self.findings)
        return (not self.loaded or bool(self.missing)
                or any(f.severity is Severity.ERROR for f in errors)
                or any(f.result is Result.FAIL for f in self.findings))


def shapes(plan: PlanModel) -> dict[str, Any]:
    """Each run, part and fixture as authored, to tell what an edit moved."""
    return {el.tag: el.model_dump(exclude={"uid"}) for el in plan.all_elements()
            if type(el).__name__ in _WATCHED}


def head_shapes(house: Path) -> dict[str, Any] | str:
    """:func:`shapes` of the house as last committed, or why that cannot be read."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / house.name
        root.mkdir()
        tar = subprocess.run(["git", "-C", str(house), "archive", "HEAD", "--", "."],
                             capture_output=True)
        if tar.returncode != 0:
            return tar.stderr.decode(errors="replace").strip() or "git archive failed"
        subprocess.run(["tar", "-x", "-C", str(root)], input=tar.stdout, check=True)
        cache = house / "out" / ".scan-cache.json"  # keyed by content: unchanged files skip the lint
        if cache.is_file():
            (root / "out").mkdir(exist_ok=True)
            shutil.copy(cache, root / "out" / cache.name)
        result = load_plan(root)
        return "the committed house does not load" if result.plan is None else shapes(result.plan)


def differing(before: dict[str, Any], after: dict[str, Any]) -> tuple[str, ...]:
    return tuple(tag for tag, shape in after.items() if before.get(tag) != shape)


def look(options: Options, tags: Sequence[str], baseline: dict[str, Any] | None,
         seen: Sequence[str] = ()) -> Look:
    """Load, resolve and grade. ``baseline`` adds what differs from it to the named ``tags``
    and to ``seen``, the tags an earlier look already follows."""
    start = time.perf_counter()
    result = load_plan(options.house)
    if result.plan is None:
        return Look(problems=list(result.findings), seconds=time.perf_counter() - start)
    plan = result.plan
    now = shapes(plan)
    named = [t for t in tags if t != CHANGED]
    removed: tuple[str, ...] = ()
    if baseline is not None:
        named += [t for t in (*seen, *differing(baseline, now)) if t not in named]
        removed = tuple(t for t in baseline if t not in now)
    missing = tuple(t for t in tags if t != CHANGED and plan.by_tag(t) is None)
    present = tuple(t for t in named if plan.by_tag(t) is not None)
    out = Look(tags=present, problems=list(result.findings), loaded=True, missing=missing,
               removed=removed, shapes=now)
    if present:
        report, raised = _grade(plan, options, present)
        out.ran = len(report.ran)
        ctx_findings = [*raised, *report.findings]
        out.findings = _about(plan, report.model, ctx_findings, present)
    out.seconds = time.perf_counter() - start
    return out


@dataclass
class _Graded:
    ran: tuple[str, ...]
    findings: list[Finding]
    model: Any


def _grade(plan: PlanModel, options: Options,
           tags: Sequence[str]) -> tuple[_Graded, list[Finding]]:
    ctx, resolved = build_context(plan, options.house, options.profile)
    if not options.suppress:
        ctx.preferences = replace(ctx.preferences, suppressed=frozenset())
    ids = checks_about(registered(options.tier), _kinds(plan, tags))
    report: CheckReport = run_checks(ctx, options.tier, only=ids)
    # resolve's findings are outside the registry, so ``only=`` leaves them out
    raised = [f for f in resolved if f.check_id not in ctx.preferences.suppressed]
    return _Graded(report.ran, report.findings, ctx.model), raised


def _kinds(plan: PlanModel, tags: Sequence[str]) -> frozenset[str]:
    kinds: set[str] = set()
    for tag in tags:
        kind = _KIND_OF.get(type(plan.by_tag(tag)).__name__)
        if kind is None:
            return KINDS
        kinds.add(kind)
        if kind == "fixture":
            kinds.add("pipe")
    return frozenset(kinds)


def _about(plan: PlanModel, model: Any, findings: list[Finding],
           tags: Sequence[str]) -> list[Finding]:
    """Findings naming the tags or their own parts, and what is wrong (not what passed) with
    the walls, floors and fixtures they meet, where no other run is named."""
    own, tied = related(plan, model, tags)
    others = {el.tag for el in plan.all_elements() if type(el).__name__ in _RUNS} - own - tied
    return [f for f in findings
            if f.check_id.endswith(".crash") or own & set(f.element_tags)
            or (f.result not in (Result.PASS, Result.NOT_APPLICABLE)
                and tied & set(f.element_tags) and not others & set(f.element_tags))]


def related(plan: PlanModel, model: Any,
            tags: Sequence[str]) -> tuple[set[str], set[str]]:
    """``(the tags and the parts on them, what they serve, sit in or pass through)``."""
    own, tied = set(tags), set()
    for el in plan.all_elements():
        kind = type(el).__name__
        if kind in _PARTS and (getattr(el, "pipe_ref", None) in own
                               or getattr(el, "duct_ref", None) in own):
            own.add(el.tag)
        elif kind in _RUNS and set(getattr(el, "serves", ())) & set(tags):
            tied.add(el.tag)
    for tag in list(own):
        el = plan.by_tag(tag)
        for name in ("serves", "serves_fixture", "serves_duct", "host_ref", "wall_ref",
                     "wall_refs", "floor_ref", "soffit_ref", "duct_ref", "pipe_ref"):
            value = getattr(el, name, None)
            tied.update(v for v in ([value] if isinstance(value, str) else value or ())
                        if isinstance(v, str))
    for run in (*model.pipe_runs, *model.ducts, *model.conduits):
        if run.tag in own:
            tied |= _crossed(model, run)
    return own, tied - own


def _crossed(model: Any, run: Any) -> set[str]:
    """Walls and floors the run's path meets in plan and in height."""
    zs = [z for z in (getattr(run, "z_m", None) or ()) if z is not None]
    zs = zs or [z for z in (getattr(run, "z_start_m", None), getattr(run, "z_end_m", None))
                if z is not None]
    lo, hi = (min(zs), max(zs)) if zs else (float("-inf"), float("inf"))
    points = [tuple(p) for p in run.path]
    line = LineString(points if len(set(points)) > 1 else [points[0], points[0]])
    reach = line.buffer(0.08)
    out = {wall.tag for wall in model.walls
           if wall.z0_m <= hi and wall.z1_m >= lo
           and any(len(layer.polygon) >= 3 and reach.intersects(Polygon(layer.polygon))
                   for layer in wall.layers)}
    for floor in model.floors:
        zed = [z for m in floor.members for z in (m.z0_m, m.z1_m)]
        if zed and min(zed) - _REACH_M <= hi and max(zed) + _REACH_M >= lo:
            out.add(floor.tag)
    return out
