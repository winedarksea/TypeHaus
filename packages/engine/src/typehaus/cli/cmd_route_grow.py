"""``haus route --grow``: from the few runs a person drew, a branch to everything they feed.

The person's lines decide the layout and are never moved; this lays the rest as proposals to
paste. Targets: ``routing/grow``; searches: ``route_grow_lay``. docs/routing.md."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any

from typehaus.cli._shared import console
from typehaus.routing.grow import Missing, Want, loads, seeds, wants

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.cli.route_options import RouteOptions
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.campaign import CampaignResult

#: ``--trades`` with --grow. A vent is laid with its drain.
TRADES = ("drain", "duct", "supply")
_NOUNS = {"drain": "fixture drains", "duct": "registers", "supply": "water points"}


@dataclass
class Grown:
    """Everything one ``--grow`` found, unprinted."""

    seeds: dict[str, frozenset[str]]
    wants: list[Want]
    missing: list[Missing]
    result: CampaignResult
    proposals: list[tuple[Any, str]] = field(default_factory=list)  #: (proposal, storey)
    notices: list[str] = field(default_factory=list)
    refusals: list = field(default_factory=list)
    edits: list[str] = field(default_factory=list)  #: what the drawn elements must now say
    ducted: dict[str, str] = field(default_factory=dict)  #: register -> its grown duct

    def counts(self) -> list[str]:
        """``fixture drains: 8 of 9 laid``, a line per trade."""
        laid = {t.tag for t in self.wants} - {tag for tag, _why in (*self.result.refused,
                                                                     *self.result.skipped)}
        out = []
        for trade, noun in _NOUNS.items():
            asked = [w for w in self.wants if w.trade == trade]
            lacking = sum(m.trade == trade for m in self.missing)
            if trade == "duct" and any(w.tag != w.element for w in asked):
                noun = "registers and wall stacks"
            if asked or lacking:
                done = sum(w.tag in laid for w in asked)
                out.append(f"{noun}: {done} of {len(asked) + lacking} laid"
                           + (f"; {lacking} need something drawn or stated" if lacking else ""))
        return out

    def problems(self) -> list[str]:
        """Everything not laid, by name: refused first, then what is missing."""
        out = [f"{tag}: {why}" for tag, why in (*self.result.refused, *self.result.skipped)]
        types: dict[tuple[str, tuple[str, ...]], list[str]] = {}
        for m in self.missing:
            if m.type_ref:
                types.setdefault((m.type_ref, m.services), []).append(m.element)
            else:
                out.append(f"{m.element}: {m.why}")
        return out + [f"type {ref} states no port for {' or '.join(services)}, so "
                      f"{', '.join(tags)} cannot be reached: give the type a ServicePort for "
                      "each, or draw these runs" for (ref, services), tags in types.items()]


def grow(model: ResolvedModel, tags: tuple[str, ...], opts: RouteOptions, *,
         trades: tuple[str, ...] = TRADES, storey: str | None = None, rip_up_budget: int = 4
         ) -> Grown:
    """Lay a branch from every point nothing reaches to the drawn runs ``tags`` (all when
    empty), biggest trade first, each against the ones before it."""
    from typehaus.cli.route_grow_lay import Ground
    from typehaus.routing.campaign import run_campaign
    from typehaus.routing.obstacles import CLEARANCE_M

    drawn = seeds(model, tags)
    if tags:  # only the trades the named runs carry
        trades = tuple(t for t in trades if drawn[t])
    asked, missing = wants(model, drawn, trades, named=bool(tags))
    if storey is not None:
        here = {e.tag for e in model.plan.storey_elements(storey) if getattr(e, "tag", None)}
        asked = [w for w in asked if w.storey == storey]
        missing = [m for m in missing if m.element in here]
    ground = Ground(model, opts, frozenset().union(*drawn.values()))
    result = run_campaign(asked, ground.propose, inflate_m=CLEARANCE_M,
                          rip_up_budget=rip_up_budget)
    grown = Grown(drawn, asked, missing, result)
    kept = {p.tag for p in result.accepted}
    for want in asked:
        made = ground.made.get(want.tag, [])
        if not made or made[0].tag not in kept:
            grown.refusals += ground.refusals.get(want.tag, [])
            continue
        if want.trade == "duct" and want.tag == want.element:  # a register, not a drawn stack
            grown.ducted[want.element] = made[0].tag
            made = [replace(made[0], after=(
                *made[0].after, f'{want.element}: duct_ref="{made[0].tag}"'))]
        grown.proposals += [(p, want.storey) for p in made]
        grown.notices += ground.notices[want.tag]
    named = loads(model, [p for p, _s in grown.proposals if p.system.startswith("water_")])
    grown.edits = [f'{tag}: duct_ref="{run}"' for tag, run in grown.ducted.items()]
    grown.edits += [f"{tag}: serves=({', '.join(repr(t) for t in tags_)},)".replace("'", '"')
                    for tag, tags_ in sorted(named.items())]
    return grown


def grade(model: ResolvedModel, grown: Grown, opts: RouteOptions) -> Any:
    """The whole grown network on the drawn runs as they stand, each register on its duct."""
    from typehaus.cli.route_eval import baseline_findings, evaluate_network

    plan = model.plan
    for level in model.plan.storeys:
        plan = plan.with_elements(level.tag, tuple(
            e.model_copy(update={"duct_ref": grown.ducted[e.tag]})
            if getattr(e, "tag", None) in grown.ducted else e
            for e in plan.storey_elements(level.tag)))
    graded = evaluate_network(opts.directory, replace(model, plan=plan),
                              [p for p, _s in grown.proposals],
                              baseline=baseline_findings(model, opts.directory))
    graded.tag = "everything grown, together"
    return graded


def route_grow(model: ResolvedModel, tags: list[str], opts: RouteOptions, *,
               trades: list[str], storey: str | None, rip_up_budget: int) -> int:
    """Run and report ``--grow``. Exit 1 when nothing was laid, 2 on a bad tag or trade."""
    from typehaus.cli.route_report import report_proposals
    from typehaus.cli.route_start import what_to_draw

    named = tuple(dict.fromkeys(t for t in tags if t != "all"))
    every = {t for found in seeds(model).values() for t in found}
    if bad := [t for t in named if t not in every]:
        console.print(f"[red]--grow {', '.join(bad)}: not a drain, water or duct run in this "
                      "house with a height at each point[/red]")
        return 2
    if unknown := sorted(set(trades) - set(TRADES)):
        console.print(f"[red]--trades {', '.join(unknown)}: --grow lays {', '.join(TRADES)}, and "
                      "a vent with its drain[/red]")
        return 2
    if storey is not None and storey not in {s.tag for s in model.plan.storeys}:
        console.print(f"[red]--storey {storey} is not a storey in this house[/red]")
        return 2
    grown = grow(model, () if "all" in tags else named, opts, storey=storey,
                 trades=tuple(trades) or TRADES, rip_up_budget=rip_up_budget)
    problems = grown.problems()
    if not grown.proposals:
        problems += what_to_draw(model, tuple(trades) or TRADES)
    evaluations = [grade(model, grown, opts)] if opts.evaluate and grown.proposals else []
    report_proposals(
        model, opts.directory, grown.proposals, evaluations=evaluations, problems=problems,
        notices=[*grown.counts(), *(f"lifted {a} to make room for {b}, then laid it again"
                                    for a, b in grown.result.lifts), *grown.notices],
        refusals=grown.refusals, clock=opts.timing, cost=opts.cost, explain=opts.explain,
        as_json=opts.as_json, summary=opts.summary, out_dir=opts.out_dir, edits=grown.edits)
    return 0 if grown.proposals else 1
