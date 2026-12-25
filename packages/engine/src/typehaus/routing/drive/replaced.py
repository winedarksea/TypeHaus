"""Which authored runs a proposal stands in for, and the storey it is laid on.

The grader drops these runs from its candidate plan, and cleanout placement reads the same
set, so both see one building."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.proposal import RouteProposal


def _storey_for(model: ResolvedModel, proposal: RouteProposal) -> str:
    """The storey the replaced run lives on, else the one the proposal's tag names."""
    base = proposal.tag.split("-PROPOSED")[0]
    for run in (*model.pipe_runs, *model.ducts, *model.conduits):
        if run.tag == base:
            return str(run.storey)
    for storey in model.plan.storeys:
        if any(getattr(e, "tag", None) == base
               for e in model.plan.storey_elements(storey.tag)):
            return str(storey.tag)
    return str(model.plan.storeys[0].tag) if model.plan.storeys else "main"


def _replaced_tags(model: ResolvedModel, proposal: RouteProposal) -> set[str]:
    """What this proposal stands in for: the run of its own name, and any serving its
    fixtures. Leaving the old run in place would grade the proposal against its own ghost —
    two pipes in one lane, and a ``run_interference`` FAIL that is an artefact of the
    evaluation rather than of the route.

    ``proposal.replaces``, when set, is the whole answer. Otherwise a run the proposal ties
    INTO (an ancestor of what it replaces, with an end of the proposal on it) is never
    replaced, however much of its ``serves`` the proposal covers."""
    runs = {r.tag for r in (*model.pipe_runs, *model.ducts, *model.conduits)}
    if getattr(proposal, "replaces", ()):
        return set(proposal.replaces) & runs
    base = proposal.tag.split("-PROPOSED")[0]
    # **Runs only.** The base of a fixture branch's tag is the FIXTURE, not a run, and
    # dropping it from the candidate storey deletes the very thing the branch drains —
    # every check that reads the fixture then reports UNKNOWN and the evaluation blames
    # the proposal for it.
    out = {base} & runs
    descendants = _descendants(model, base, proposal.system)
    for run in model.pipe_runs:
        # **Same system, and that is not a refinement.** A fixture is served by a drain AND
        # a hot AND a cold run, all three naming it in ``serves``; without this test a drain
        # proposal deleted the supply lines to its own basin, and every ``pipe_ref`` on the
        # house's valves and fixtures then pointed at a run that no longer resolved. It is
        # invisible on a single ``--evaluate`` of one branch and unmissable the moment a
        # campaign evaluates seventeen at once.
        if run.system != proposal.system or run.tag in descendants:
            continue
        # A run replaced serves nothing the proposal does not: the trunk a branch ties
        # into serves the same fixture and stays.
        if proposal.serves and run.serves and set(run.serves) <= set(proposal.serves):
            out.add(run.tag)
    return out - _tied_into(model, proposal, out)


def _tied_into(model: ResolvedModel, proposal: RouteProposal, replaced: set[str]) -> set[str]:
    """Replaced-looking runs that are really the ones the proposal ties into: an ancestor
    (by tie-in) of another replaced run, with an end of the proposal standing on it."""
    parents = _tie_parents(model, proposal.system)
    ancestors = {up for tag in replaced for up in _chain(parents, tag)} & replaced
    if not ancestors or not proposal.points:
        return set()
    # A drain ties in at its arrival end; its start is the fixture, not a tie.
    ends = ((proposal.points[-1],) if proposal.system == "drain"
            else (proposal.points[0], proposal.points[-1]))
    out = set()
    for run in model.pipe_runs:
        if run.tag not in ancestors or not run.z_m or len(run.z_m) != len(run.path):
            continue
        line = [(x, y, z) for (x, y), z in zip(run.path, run.z_m, strict=False)]
        if any(_gap(end, line) <= 0.05 for end in ends):
            out.add(run.tag)
    return out


def _chain(parents: dict[str, str], tag: str) -> list[str]:
    out: list[str] = []
    while tag in parents and parents[tag] not in out:
        tag = parents[tag]
        out.append(tag)
    return out


def _gap(point: tuple, line: list[tuple]) -> float:
    """3-D distance from ``point`` to a polyline (a single vertex counts)."""
    import math

    best = float("inf")
    for a, b in zip(line, line[1:], strict=False) if len(line) > 1 else [(line[0], line[0])]:
        d = [b[i] - a[i] for i in range(3)]
        span = sum(v * v for v in d)
        t = 0.0 if span <= 0 else max(0.0, min(1.0, sum(
            (point[i] - a[i]) * d[i] for i in range(3)) / span))
        best = min(best, math.dist(point, [a[i] + t * d[i] for i in range(3)]))
    return best


def _tie_parents(model: ResolvedModel, system: str) -> dict[str, str]:
    """Child run -> the run it ties into, for the systems that derive one."""
    from typehaus.resolve.mep_ports import placed_ports
    from typehaus.resolve.mep_queries import drain_tie_ins
    from typehaus.resolve.mep_tie_ins import supply_tie_in_records

    runs = [r for r in model.pipe_runs if r.system == system]
    if system == "drain":
        return {c: p for c, p in drain_tie_ins(runs).items() if p}
    if system in ("water_cold", "water_hot"):
        return {rec.child: rec.parent
                for rec in supply_tie_in_records(runs, placed_ports(model)) if rec.parent}
    return {}


def _descendants(model: ResolvedModel, base: str, system: str) -> set[str]:
    """Runs that tie in (transitively) to ``base``. A trunk serves its branches' fixtures,
    but a branch hung off the trunk is downstream of the proposal, not replaced by it."""
    if not any(r.tag == base and r.system == system for r in model.pipe_runs):
        return set()
    parents = _tie_parents(model, system)
    out: set[str] = set()
    grew = True
    while grew:
        found = {c for c, p in parents.items() if (p == base or p in out) and c != base}
        grew = not found <= out
        out |= found
    return out
