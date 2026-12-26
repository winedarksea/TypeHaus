"""Do the pipes at a machine's stated connections still end on them.

A water heater moved 8" with its runs left where they were drew no finding: a fixture's or an
appliance's ports are held to their runs by ``mep.fixture_port_connection``, a machine's air
ports by ``mep.equipment_port_service`` and a burner's flue by ``mep.appliance_vent_reach``, and
nothing held a machine's water, drain and gas. ADVISORY, because the plan may be mid-move and
no code section says a drawn end must reach a drawn port.

**Quiet for a stated reason.** Only an EXACT port is asked about, and only a run END of its own
service that is loose: one standing on another run or on another port is spoken for, so a spare
outlet beside a used one says nothing. An end more than :data:`REACH_IN` from any port is not
taken to have been meant for it.
"""

from __future__ import annotations

import math
from typing import Any

from typehaus.checks._authoring import not_applicable, passed, recommendation
from typehaus.checks.mep.run_contacts import run_field
from typehaus.checks.mep.run_ends import delta_words, end_name, reach_text
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.quantities import M_PER_IN
from typehaus.resolve.mep_ports import PlacedPort, placed_ports

CHECK_ID = "mep.equipment_pipe_ports"
PIPED = frozenset({"water_hot", "water_cold", "drain", "gas"})
#: How far off a port a loose end is still read as that port's.
REACH_IN = 24.0
#: More moves than this and the shared distance says it better.
_MOVES_SPELLED = 3


@check(Tier.ADVISORY, CHECK_ID)
def equipment_pipe_ports(ctx: CheckContext) -> list[Finding]:
    """Each machine's exact pipe ports against the loose run ends of their service."""
    every = [p for p in placed_ports(ctx.model) if p.exact]
    ports = [p for p in every if p.service in PIPED]
    if not ports:
        return [not_applicable(CHECK_ID, "no placed machine states an exact water, drain or gas "
                                         "connection, so there is none to end on", ())]
    tolerance = ctx.preferences.plumbing.fixture_port_exact_tolerance_in * M_PER_IN
    ends = [(run, i, (*run.path[i][:2], run.z_m[i])) for run in ctx.model.pipe_runs
            if run.system in PIPED and len(run.path) >= 2 and run.z_m
            and len(run.z_m) == len(run.path) for i in (0, len(run.path) - 1)]

    def on_a_port(end: tuple) -> bool:
        return any(math.dist(end[2], p.point) <= tolerance for p in every
                   if p.service == end[0].system)

    loose = [end for end in ends if not on_a_port(end) and not _on_a_run(ctx, end)]
    bare = [p for p in ports if not any(run.system == p.service
                                        and math.dist(at, p.point) <= tolerance
                                        for run, _i, at in ends)]
    out: list[Finding] = []
    for tag in dict.fromkeys(p.equipment_tag for p in bare):
        out += _machine(ctx, tag, [p for p in bare if p.equipment_tag == tag], loose, tolerance)
    return out or [passed(CHECK_ID, f"{len(ports)} exact water, drain and gas connections on "
                                    "machines: no loose run end stands near one and off it", ())]


def _machine(ctx: CheckContext, tag: str, ports: list[PlacedPort], loose: list,
             tolerance: float) -> list[Finding]:
    """One finding per distance: a machine moved off its runs left all of them by the same one."""
    out: list[Finding] = []
    while True:
        pairs = [(math.dist(end[2], p.point), p, end) for p in ports for end in loose
                 if end[0].system == p.service
                 and math.dist(end[2], p.point) <= REACH_IN * M_PER_IN]
        if not pairs:
            return out
        groups = [_sharing(pair, pairs, tolerance) for pair in pairs]
        group = min(groups, key=lambda g: (-len(g), g[0][0]))
        ports = [p for p in ports if all(p is not q for _d, q, _e in group)]
        loose = [end for end in loose if all(end is not other for _d, _q, other in group)]
        _away, port, end = group[0]
        named = "; ".join(f"{end_name(ctx, run, i)} at port {p.port_tag}"
                          for _d, p, (run, i, _at) in group)
        fix = "".join(reach_text(ctx, "pipe", run, i, p.point, f"{tag}'s port {p.port_tag}")
                      for _d, p, (run, i, _at) in group) if len(group) <= _MOVES_SPELLED else ""
        out.append(recommendation(
            CHECK_ID,
            f"{tag}: {len(group)} run end(s) stop short of its connections, which are "
            f"{delta_words(end[2], port.point)} of them: {named}",
            (tag, *dict.fromkeys(e[0].tag for _d, _p, e in group)),
            fix=fix.strip() or "carry those ends to the ports, or put the machine back where "
                               "they end"))


def _sharing(pair: tuple, pairs: list, tolerance: float) -> list[tuple]:
    """``pair`` and the others that stand off by the same vector, each port and end once."""
    def vector(p: PlacedPort, end: tuple) -> list[float]:
        return [b - a for a, b in zip(end[2], p.point, strict=True)]

    want, group = vector(*pair[1:]), [pair]
    for other in pairs:
        if (math.dist(vector(*other[1:]), want) <= tolerance
                and all(other[1] is not p and other[2] is not e for _d, p, e in group)):
            group.append(other)
    return group


def _on_a_run(ctx: CheckContext, end: tuple[Any, int, tuple]) -> bool:
    from typehaus.resolve.mep_soffit import duct_joint_index

    run, _index, at = end
    field = run_field(ctx)
    return any(tag != run.tag and len(path) >= 2 and field.may_join((run.tag, tag))
               and duct_joint_index(at[:2], at[2], path, z) is not None
               for tag, (path, z) in field.tracks.items())
