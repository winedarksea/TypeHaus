"""Whether a branch just searched stands: the MEP checks that say so, before it is offered.

A search forgives what its two ends stand in, all the way along, so an answer may run down
the inside of the stack it ties to. ``--evaluate`` still grades everything. docs/routing.md."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover - typing only
    from pathlib import Path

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


#: Read off the branch alone: what it hangs in and cuts.
_ALONE = ("mep.duct_direction_hint", "mep.run_in_finished_volume", "mep.riser_through_deck",
          "mep.run_through_beam", "mep.run_through_header", "mep.run_through_opening",
          "mep.run_through_stud", "mep.run_in_slab", "mep.run_over_void", "mep.drain_slope")
#: Read off the branch among everything laid so far.
_TOGETHER = ("mep.run_interference", "mep.drain_tie_in", "mep.duct_joist_bay",
             "mep.takeoff_collar_fit", "mep.trap_arm_length")
_SIZE = ("mep.pipe_sizing",)


@dataclass(frozen=True)
class Grader:
    """What a grown branch may not fail, under the house's own preferences and place."""

    preferences: Any
    profile: Any

    @classmethod
    def of(cls, directory: Path) -> Grader:
        from typehaus.preferences import load_preferences, resolve_profile

        preferences = load_preferences(directory)
        return cls(preferences, resolve_profile(preferences))

    def _fails(self, ids: tuple[str, ...], model: ResolvedModel) -> list[Any]:
        from typehaus.checks.registry import CheckContext
        from typehaus.checks.run import run_checks

        ctx = CheckContext(model.plan, model, self.preferences, self.profile)
        return [f for f in run_checks(ctx, only=ids).findings if f.result.value == "fail"]

    def faults(self, before: ResolvedModel, runs: list[Any]) -> list[str]:
        """Why ``runs`` do not stand in ``before``: their own fails, and any drain or supply
        their load makes too small."""
        after = with_runs(before, runs)
        own = {r.tag for r in runs}.union(*(getattr(r, "serves", ()) for r in runs))
        alone = replace(after, conduits=[], pipe_runs=[r for r in runs if hasattr(r, "serves")],
                        ducts=[r for r in runs if not hasattr(r, "serves")])
        small = {t for f in self._fails(_SIZE, before) for t in f.element_tags}
        found = [f for ids, model in ((_TOGETHER, after), (_ALONE, alone))
                 for f in self._fails(ids, model)
                 # A crash names nothing; and a hole to be framed is drawn beside the run.
                 if (not f.element_tags or own & set(f.element_tags))
                 and not (f.check_id == "mep.riser_through_deck" and self._only_wide(alone, f))]
        found += [f for f in self._fails(_SIZE, after) if not small & set(f.element_tags)]
        return [f.message.split(". ")[0] for f in found]

    def _only_wide(self, alone: ResolvedModel, finding: Any) -> bool:
        return finding.element_tags[0] in {tag for tag, _deck in self.wide_holes(alone)}

    def wide_holes(self, model: ResolvedModel) -> list[tuple[str, str]]:
        """``(run, floor)`` where a run needs a framed hole and stands on no joist."""
        from typehaus.checks.mep.riser_through_deck import DeckField
        from typehaus.checks.registry import CheckContext
        from typehaus.resolve.mep_envelopes import run_polylines

        field = DeckField(CheckContext(model.plan, model, self.preferences, self.profile))
        return [(tag, t.deck.tag) for _kind, tag, path, z in run_polylines(model)
                for through in (list(field.through(tag, path, z)),)
                if all(t.member(field.radius(tag)) is None for t in through)
                for t in through if not t.in_cavity and 2 * field.radius(tag) >= field.limit_m]


def vent_goes_nowhere(model: ResolvedModel, vent: Any) -> bool:
    """Whether a vent, and the drawn vents it joins, reach no vent stack through the roof."""
    from typehaus.checks.mep.vent_path import chase_through

    return chase_through(model, vent) is None


def _failed(checks: tuple[Any, ...], model: ResolvedModel,
            tags: frozenset[str] | None = None) -> list[str]:
    ctx: Any = SimpleNamespace(model=model, plan=model.plan)
    return [f.message.split(". ")[0] for run in checks for f in run(ctx)
            if f.result.value == "fail" and (tags is None or tags & set(f.element_tags))]
