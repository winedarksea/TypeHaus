"""Whether a branch just searched stands: the few MEP checks that say so, on it alone.

A search forgives what its two ends stand in, all the way along, so an answer may run down
the inside of the stack it ties to. This asks before the answer is offered; ``--evaluate``
still grades everything. docs/routing.md."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel


def resolved(model: ResolvedModel, proposal: Any) -> Any:
    """One pipe or duct proposal as the resolver would have it, the house not resolved again."""
    from typehaus.cli.route_eval import candidate_element
    from typehaus.resolve.mep import _resolve_duct_run, _resolve_pipe_run

    storey, element = candidate_element(model, proposal)
    level = next(s for s in model.plan.storeys if s.tag == storey)
    scratch = replace(model, pipe_runs=[], ducts=[], solids=[])
    (_resolve_pipe_run if proposal.kind == "pipe" else _resolve_duct_run)(scratch, element, level)
    return (scratch.pipe_runs or scratch.ducts)[0]


def with_runs(model: ResolvedModel, runs: Iterable[Any],
              without: frozenset[str] = frozenset()) -> ResolvedModel:
    """``model`` with ``runs`` in it and the runs named ``without`` out."""
    runs = list(runs)
    return replace(model, pipe_runs=[
        *(r for r in model.pipe_runs if r.tag not in without),
        *(r for r in runs if hasattr(r, "serves"))], ducts=[
        *(d for d in model.ducts if d.tag not in without),
        *(d for d in runs if not hasattr(d, "serves"))])


def stands_through(model: ResolvedModel, tags: frozenset[str]) -> list[str]:
    """What the runs named ``tags`` run through (joists too), or arrive on wrongly."""
    from typehaus.checks.mep.drain_tie_in import drain_tie_in
    from typehaus.checks.mep.hvac import duct_joist_bay
    from typehaus.checks.mep.run_interference import run_interference

    return _failed((run_interference, drain_tie_in, duct_joist_bay), model, tags)


def vent_faults(model: ResolvedModel, fixture: str, directory: Path) -> list[str]:
    """What is wrong between a fixture's trap and its vent, in this model."""
    from typehaus.checks.mep.trap_arm import trap_arm_length
    from typehaus.preferences import load_preferences, resolve_profile

    return _failed((trap_arm_length,), model, frozenset({fixture}),
                   profile=resolve_profile(load_preferences(directory)))


def branch_faults(model: ResolvedModel, proposals: list[Any]) -> list[str]:
    """What a ``--fixture`` branch does wrong in the place of the run it replaces, the pipes
    downstream that its load is now too much for included."""
    from typehaus.checks.mep.plumbing_dwv import pipe_sizing
    from typehaus.routing.drive.replaced import replaced_tags

    gone = frozenset().union(*(replaced_tags(model, p) for p in proposals))
    after = with_runs(model, [resolved(model, p) for p in proposals], gone)
    was = set(_failed((pipe_sizing,), model))
    return [*stands_through(after, frozenset(p.tag for p in proposals)),
            *(m for m in _failed((pipe_sizing,), after) if m not in was)]


def _failed(checks: tuple[Any, ...], model: ResolvedModel,
            tags: frozenset[str] | None = None, **more: Any) -> list[str]:
    from typehaus.preferences import Preferences, load_preferences

    # A failing run's message says which move clears it, by the house's own limits.
    root = getattr(model.plan, "source_root", None)
    settings = Preferences() if root is None else load_preferences(Path(root))
    ctx: Any = SimpleNamespace(model=model, plan=model.plan, preferences=settings, **more)
    return [f.message.split(". ")[0] for run in checks for f in run(ctx)
            if f.result.value == "fail" and (tags is None or tags & set(f.element_tags))]
