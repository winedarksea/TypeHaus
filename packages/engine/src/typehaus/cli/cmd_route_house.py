"""Bind the campaign policy to trade searches and print/save review reports.

Campaign occupancy and rip-up live in routing.campaign. Evaluation grades the complete
accepted network. See docs/routing.md for reports and acceptance."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from rich.console import Console

console = Console()


def manifold_branches(model: Any, equipment_tag: str) -> frozenset[str]:
    """Supply runs whose tie-in is an outlet port of ``equipment_tag`` (``--manifold``)."""
    from typehaus.resolve.mep_ports import placed_ports
    from typehaus.resolve.mep_tie_ins import supply_tie_in_records

    prefix = f"{equipment_tag}."
    return frozenset(record.child for record in supply_tie_in_records(
        model.pipe_runs, placed_ports(model))
        if record.reason == "equipment_port" and (record.port or "").startswith(prefix))


def _port_leads(model: Any, tags: frozenset[str], *, inflate_m: float) -> dict[str, list]:
    """Each target's port leads (``routing/drive/route_ports``) as hard prisms, by target tag;
    a target whose ends nothing places has no entry."""
    from typehaus.cli.route_support import _endpoints
    from typehaus.resolve.mep_envelopes import run_envelope
    from typehaus.routing.obstacles import HardPrism

    out: dict[str, list] = {}
    for tag in sorted(tags):
        ends = _endpoints(model, tag, "run", [])
        if ends is None:
            continue
        prisms = out.setdefault(tag, [])
        for lead in (ends.origin_lead, ends.root_lead):
            if lead is None:
                continue
            half = ends.radius_m
            envelope = run_envelope("pipe", f"{tag}-LEAD", [p[:2] for p in lead.points()],
                                    [p[2] for p in lead.points()], (half, half, None),
                                    inflate_m=inflate_m)
            prisms.extend(
                HardPrism(tag=envelope.tag, kind="run", footprint=prism.footprint,
                          z0_m=prism.z0_m, z1_m=prism.z1_m) for prism in envelope.prisms)
    return out


def _crosses(model: Any, gap_m: float) -> Callable[[str, Any], bool]:
    """``(authored run, proposal) -> whether they come closer than two runs may``. A run the
    proposal's target joins is no crossing: the search was allowed onto it too."""
    from typehaus.cli.route_support import _endpoints
    from typehaus.resolve.mep_envelopes import envelopes
    from typehaus.routing.campaign import proposal_prisms
    from typehaus.routing.grid import GRID_M

    authored: dict[str, Any] = {}
    joined: dict[str, frozenset[str]] = {}

    def crosses(tag: str, proposal: Any) -> bool:
        if not authored:
            authored.update((e.tag, e.prisms) for e in envelopes(model))
        target = _target_of(proposal.tag)
        if target not in joined:
            ends = _endpoints(model, target, "run", [])
            joined[target] = ends.touch if ends is not None else frozenset()
        if tag in joined[target]:
            return False
        # A snapped vertex may sit 1/16" nearer than the search left it.
        near = proposal_prisms(proposal, inflate_m=gap_m - GRID_M)
        return any(p.z0_m < q.z1_m and q.z0_m < p.z1_m and p.footprint.intersects(q.footprint)
                   for p in near for q in authored.get(tag, ()))

    return crosses


@dataclass
class CampaignRun:
    """One campaign's outcome, unprinted: the best-ranked result and how it was reached."""

    result: Any  #: routing.campaign.CampaignResult of the best order
    ranked: list  #: every order tried, best first
    targets: list  #: the campaign's targets in the scoped order (trade-bearing only)
    diagnostics: dict[str, Any]  #: the best order's per-target (problems, notices, refusals)
    diagnostics_by_strategy: dict[str, Any]
    unassigned: list[str]  #: scoped runs with no trade
    grades: dict[str, Any] = field(default_factory=dict)  #: NetworkGrade by order strategy


def campaign_result(model: Any, *, trades: list[str] | None, storey: str | None,
                    locked: frozenset[str], margin_ft: float,
                    band: tuple[float, float] | None, avoid: frozenset[str], cost: Any,
                    slope: float | None, alternatives: int, rip_up_budget: int,
                    details: bool = False, orders: int = 1,
                    only: frozenset[str] | None = None,
                    grade: Callable[[Any], Any] | None = None,
                    announce: Callable[[list, list[str]], None] | None = None
                    ) -> CampaignRun:
    """Lay every target in scope and return the result without printing anything.

    ``announce(targets, unassigned)`` is called once, before the searches, so a caller can
    say what it is about to do. ``details`` collects per-proposal explanations. ``grade``
    (:func:`network_grader`) lets grading choose among the orders (``campaign.select``)."""
    from typehaus.cli.cmd_route import _propose
    from typehaus.routing.campaign import (
        ORDER_STRATEGIES,
        Outcome,
        order_targets,
        reorder,
        run_campaign,
        select,
    )
    from typehaus.routing.grid import GRID_M
    from typehaus.routing.obstacles import CLEARANCE_M

    targets = order_targets(model, trades=trades, storey=storey, locked=locked)
    if only is not None:  # --manifold: one machine's branches, nothing else in scope
        targets = [t for t in targets if t.tag in only]
    unassigned = [t.tag for t in targets if not t.trade]
    targets = [t for t in targets if t.trade]
    if announce is not None:
        announce(targets, unassigned)

    # Every target that can be laid again is out of the others' way: only what the campaign has
    # laid is an obstacle, the straight lead off each one's port, and the runs it has to keep.
    tags = frozenset(t.tag for t in targets)
    # Tubes leave a manifold at its own pitch, closer than two runs otherwise keep.
    gap_m = CLEARANCE_M if only is None else GRID_M
    leads = _port_leads(model, tags, inflate_m=gap_m)
    unplaced = tags - leads.keys()
    kept: set[str] = set()
    crosses = _crosses(model, gap_m)
    diagnostics: dict[str, tuple[list[str], list[str], list]] = {}
    made: dict[str, Any] = {}  # every proposal laid so far; occupancy says which still are

    def propose(target: Any, occupancy: list) -> Outcome:
        from typehaus.routing.holes import laid_lines

        laid = {prism.tag for prism in occupancy}
        proposals, problems, notices, refusals = _propose(
            model, [target.tag], mode="run", slope=slope, margin_ft=margin_ft, band=band,
            avoid=avoid, via=[], explain=details,
            cost=cost, alternatives=alternatives,
            # Every other branch's straight lead off its outlet is reserved: outlets 1 1/2"
            # apart leave no room to cross a neighbour's lead and still let it out.
            extra_prisms=[*occupancy, *(prism for tag, prisms in leads.items()
                                        if tag != target.tag for prism in prisms)],
            racks=[p for tag, p in made.items() if tag in laid],
            laid=laid_lines(p for tag, p in made.items() if tag in laid),
            lifted=tags - kept)
        diagnostics[target.tag] = (problems, notices, refusals)
        if proposals:
            made[proposals[0][0].tag] = proposals[0][0]
            return Outcome(proposal=proposals[0][0])
        # The occupancy uses proposal tags; the rip-up ledger uses their authored targets.
        blockers = tuple(sorted({_target_of(b.tag) for r in refusals for b in r.blockers}))
        reason = (refusals[0].render() if refusals
                  else (problems[0] if problems else "no route, and no reason given"))
        return Outcome(reason=reason, blockers=blockers)

    strategies = [name for name, _why in ORDER_STRATEGIES][:max(1, orders)]
    results = []
    diagnostics_by_strategy = {}
    for name in strategies:
        diagnostics = {}
        kept.clear()
        kept.update(unplaced)
        results.append(run_campaign(reorder(targets, name), propose, inflate_m=gap_m,
                                    rip_up_budget=rip_up_budget, strategy=name, kept=kept,
                                    crosses=crosses))
        diagnostics_by_strategy[name] = diagnostics
    ranked, grades = select(results, grade, limit=orders)
    result = ranked[0]
    result.settings.update({
        "storey": storey, "trades": trades, "margin_ft": margin_ft,
        "locked": sorted(locked), "alternatives": alternatives,
        **({"targets": sorted(only)} if only is not None else {}),
    })
    if unassigned:
        result.skipped.extend(
            (tag, "no trade for this run's system — a campaign's order is its whole "
                  "content, so an unassigned run is named rather than placed in it")
            for tag in unassigned)
    return CampaignRun(result, ranked, targets,
                       diagnostics_by_strategy[result.settings["order_strategy"]],
                       diagnostics_by_strategy, unassigned, grades)


def network_grader(directory: Path, model: Any) -> tuple[Callable[[Any], Any], dict]:
    """A ``grade`` for :func:`campaign_result` over one shared baseline, and the cache of
    each graded order's Evaluation (by strategy) so the winner is not graded twice."""
    from typehaus.cli import route_eval

    held: dict[str, Any] = {}
    baseline: list = []  # computed on first use, once: nothing is graded with one order

    def grade(result: Any) -> Any:
        if not baseline:
            baseline.append(route_eval.baseline_findings(model, directory))
        evaluation = route_eval.evaluate_network(directory, model, result.accepted,
                                                 baseline=baseline[0])
        held[result.settings["order_strategy"]] = evaluation
        return network_grade(evaluation, result.accepted)

    return grade, held


def network_grade(evaluation: Any, proposals: list) -> Any:
    """Eligibility: CONSTRUCTIBLE = graded, no CONSTRUCTION_CHECKS FAIL, no forbidden turn."""
    from typehaus.cli.route_check_groups import CONSTRUCTION_CHECKS
    from typehaus.resolve.mep_fitting_direction import forbidden_turns
    from typehaus.resolve.mep_fittings import SERVICE_BY_SYSTEM
    from typehaus.routing.campaign import NetworkGrade

    fails = [f for f in evaluation.introduced if f.result.value == "fail"]
    return NetworkGrade(
        refused=bool(evaluation.refused), fail=len(fails),
        unknown=sum(f.result.value == "unknown" for f in evaluation.introduced),
        construction_fail=sum(f.check_id in CONSTRUCTION_CHECKS for f in fails),
        forbidden=sum(len(forbidden_turns(SERVICE_BY_SYSTEM.get(p.system, p.system), p.points,
                                          getattr(p, "patterns", None))) for p in proposals))


def run_house_campaign(model: Any, *, directory: Path, trades: list[str] | None,
                       storey: str | None, locked: frozenset[str], margin_ft: float,
                       band: tuple[float, float] | None, avoid: frozenset[str],
                       cost: Any, slope: float | None, alternatives: int,
                       rip_up_budget: int, out_dir: Path | None,
                       as_json: bool, explain: bool, evaluate: bool = False,
                       orders: int = 1, summary: bool = False,
                       only: frozenset[str] | None = None) -> int:
    """Lay every target in scope. Returns the process exit code.

    Exit 1 when anything was refused — a campaign that could not serve a terminal is a
    result somebody has to look at, and an exit code is how a script finds out.
    """
    from typehaus.cli.route_eval import as_dict, evaluate_network, render_reports
    from typehaus.cli.route_report import emit_report, proposal_rows
    from typehaus.cli.route_start import nothing_to_lay_again
    from typehaus.routing.corridors import skew_wall_notice
    from typehaus.routing.drive.replaced import storey_for

    undrawn = nothing_to_lay_again(model, trades) if only is None else []

    def announce(targets: list, _unassigned: list[str]) -> None:
        if undrawn and not as_json:
            for line in undrawn:
                console.print(line, style="yellow", markup=False)
        elif not targets and not as_json:
            console.print("[yellow]no target in scope — check --storey and --trades[/yellow]")
        if not as_json and targets:
            console.print(f"[bold]{len(targets)} target(s)[/bold] in campaign order")

    grade, held = network_grader(directory, model) if evaluate else (None, {})
    run = campaign_result(
        model, trades=trades, storey=storey, locked=locked, margin_ft=margin_ft, band=band,
        avoid=avoid, cost=cost, slope=slope, alternatives=alternatives,
        rip_up_budget=rip_up_budget, details=explain or as_json or out_dir is not None,
        orders=orders, only=only, grade=grade, announce=announce)
    result, ranked = run.result, run.ranked
    if len(ranked) > 1 and not as_json:
        console.print("[bold]orders tried, best first[/bold] — fewest refusals outranks "
                      "cheapest, always; among graded orders constructible outranks cheaper")
        for candidate in ranked:
            graded = run.grades.get(candidate.settings["order_strategy"])
            console.print(f"  {candidate.settings['order_strategy']:>14}: "
                          f"{len(candidate.accepted)} laid, {len(candidate.refused)} "
                          f"refused, {sum(p.cost for p in candidate.accepted):.0f}\" "
                          "equivalent" + (f", {graded.as_dict()['class']} ({graded.fail} "
                                          f"FAIL, {graded.unknown} UNKNOWN)" if graded else ""))

    evaluations = []
    if evaluate or as_json:
        evaluation = (held.get(result.settings["order_strategy"])
                      or evaluate_network(directory, model, result.accepted))
        evaluations.append(evaluation)
        result.settings["evaluated"] = True
        if not as_json:
            for line in render_reports(evaluations):
                console.print(line)

    unpriced = skew_wall_notice(model)
    if not as_json:
        for line in unpriced:
            console.print(line, style="yellow", markup=False)
        _print(result, explain=explain)
    if as_json or out_dir is not None:
        report = result.as_dict()
        report["house"] = str(directory)
        report["accepted"] = proposal_rows(
            model, [(proposal, storey_for(model, proposal)) for proposal in result.accepted])
        report["evaluations"] = [as_dict(item) for item in evaluations]
        diagnostics = run.diagnostics
        report["problems"] = undrawn + [line for problems, _, _ in diagnostics.values()
                                        for line in problems]
        report["notices"] = unpriced + [line for _, notices, _ in diagnostics.values()
                             for line in notices]
        report["refusals"] = [item.payload() for _, _, refusals in diagnostics.values()
                              for item in refusals]
        report["orders_tried"] = [
            {"strategy": item.settings["order_strategy"], "accepted": len(item.accepted),
             "refused": len(item.refused), "cost_in_equivalent": sum(p.cost for p in item.accepted),
             "grade": (run.grades[item.settings["order_strategy"]].as_dict()
                       if item.settings["order_strategy"] in run.grades else None)}
            for item in ranked]
        emit_report(report, as_json=as_json, summary=summary, out_dir=out_dir)
    return 1 if result.refused or undrawn else 0


#: How a proposal's tag is built from its target's (→ ``cli/route_eval``, which splits it
#: the same way). ``-PROPOSED`` for a single answer, ``-PROPOSED-A`` and up for alternatives.
_PROPOSED = "-PROPOSED"


def _target_of(tag: str) -> str:
    """The run a blocker's tag is about, whether or not it is one of ours."""
    return tag.split(_PROPOSED)[0]


def _print(result: Any, *, explain: bool) -> None:
    from typehaus.routing.campaign import TRADE_ORDER

    if explain:
        console.print("[dim]order, and why each trade sits where it does:[/dim]")
        for index, (trade, why) in enumerate(TRADE_ORDER, start=1):
            console.print(f"[dim]  {index}. {trade}: {why}[/dim]")
    for proposal in result.accepted:
        console.print(f"[green]laid[/green] {proposal.tag}: "
                      f"{proposal.developed_ft():.2f} ft, {proposal.bends} bend(s)")
        for line in proposal.fitting_lines():
            console.print(f"  [yellow]{line}[/yellow]")
    for lifted, for_whom in result.lifts:
        console.print(f"[cyan]lifted[/cyan] {lifted} to make room for {for_whom}, and "
                      "re-queued it")
    for tag in result.kept:
        again = [other for other, crossed in result.relaid if crossed == tag]
        console.print(f"[cyan]kept[/cyan] {tag} as authored: it has no route"
                      + (f"; laid again clear of it: {', '.join(again)}" if again else ""))
    for tag, reason in result.refused:
        console.print(f"[red]refused[/red] {tag}: {reason}")
    for tag, reason in result.skipped:
        console.print(f"[yellow]skipped[/yellow] {tag}: {reason}")
    console.print(f"[bold]{result.termination}[/bold]")
