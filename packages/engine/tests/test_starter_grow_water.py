"""``--grow`` lays the starter's water branches back onto its trunks."""

from __future__ import annotations

from dataclasses import replace
from math import cos, radians, sin

import pytest
from _helpers import STARTER

from typehaus.resolve import resolve
from typehaus.source import load_plan

pytestmark = [pytest.mark.slow, pytest.mark.starter]


def _stripped():
    """The starter without its branches: a trunk is a water run that serves nothing."""
    model, _ = resolve(load_plan(STARTER).plan)
    water = ("water_cold", "water_hot")
    return replace(model, pipe_runs=[
        r for r in model.pipe_runs if r.system not in water or not r.serves])


def test_grow_reaches_the_branches_and_enters_each_valve_on_axis() -> None:
    from typehaus.checks.mep.shower_assembly import endpoint_meets_hub
    from typehaus.cli.cmd_route_grow import grow
    from typehaus.cli.route_options import RouteOptions
    from typehaus.resolve.mep_sleeves import placed_port_point
    from typehaus.routing.cost import RouteCost

    model = _stripped()
    opts = RouteOptions(
        directory=STARTER, cost=RouteCost(), out_dir=None, as_json=False, summary=False,
        explain=False, details=False, evaluate=False, margin_ft=8.0, level=None, band=None,
        avoid=frozenset(), slope=None, alternatives=1, timing=None)
    out = grow(model, (), opts, trades=("supply",))
    asked = [w for w in out.wants if w.trade == "supply"]
    laid = {p.tag.removesuffix("-PROPOSED"): p for p, _s in out.proposals}
    assert len(asked) >= 22 and len(laid) >= LAID, out.problems()

    types = {t.tag: t for t in model.plan.library.fixture_types}
    datum = {s.tag: s.elevation.meters for s in model.plan.storeys}
    checked = 0
    for want in asked:
        made = laid.get(want.tag)
        fixture = next((o for o in model.canvas_objects if o.tag == want.element), None)
        kind = types.get(getattr(model.plan.by_tag(want.element), "type_ref", None))
        spec = getattr(kind, "shower_assembly", None)
        if made is None or spec is None:
            continue
        port = next(p for p in spec.inlet_ports() if p.service.value == want.system)
        local = placed_port_point(model, want.element, port)
        hub = (*local[:2], local[2] + datum[fixture.storey])
        angle = radians(fixture.rotation_degrees)
        dx, dy, dz = port.direction
        out_axis = (dx * cos(angle) - dy * sin(angle), dx * sin(angle) + dy * cos(angle), dz)
        points = [tuple(p) for p in made.points]
        assert any(endpoint_meets_hub(points[i], points[j], hub, out_axis, 0.0254)
                   for i, j in ((0, 1), (-1, -2))), want.tag
        checked += 1
    assert checked >= 4


#: Water points a branch is offered for today; the rest are refused by name.
LAID = 20
