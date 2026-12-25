"""R403.4.2 items 2, 5 and 8 for ``mep.pipe_insulation``, read off the model.

Item 5 (heater to a distribution manifold) is a graph fact: a hot run ending on a water
manifold's hot inlet. Items 2 (more than one dwelling unit) and 8 (a recirculation loop) are
absences, and each is earned from positive evidence, never from "nothing found":

* 2: exactly one ``dwelling`` building, every hot-water terminal in its rooms, and every
  kitchen outlet in one room (R202: a second unit has its own kitchen).
* 8: the loop must close on the source, so no hot run may end on a heater port other than its
  hot outlet, nor tie into a cold run, and the heater type declares no second water port.
"""

from __future__ import annotations

import math
from typing import Any

from typehaus.model.enums import EquipmentKind, Service
from typehaus.planmath import nearest_on_segment
from typehaus.resolve.mep_ports import placed_ports

_TIE_M = 0.0127  # a stated 1/2" in 3D, the manifold ports' own tolerance


def _on(point: tuple[float, float, float], port: Any) -> bool:
    return math.dist(point, port.point) <= _TIE_M * 2 ** 0.5


def _end_points(run: Any) -> list[tuple[float, float, float]]:
    if not run.path or not run.z_m or len(run.z_m) != len(run.path):
        return []
    return [(*run.path[i][:2], run.z_m[i]) for i in (0, -1)]


def _on_run(point, run) -> bool:
    pts = [(*run.path[i][:2], run.z_m[i]) for i in range(len(run.path))] \
        if run.z_m and len(run.z_m) == len(run.path) else []
    return any(nearest_on_segment(point, a, b)[0] <= _TIE_M
               for a, b in zip(pts, pts[1:], strict=False))


def manifold_feeds(ctx: Any, hot: list) -> tuple[dict[str, str], list[str]]:
    """``({run tag: "from H to M" | "to M"}, manifolds with no feeding run)`` for item 5."""
    ports = placed_ports(ctx.model)
    kinds = {e.tag: getattr(e, "kind", None) for e in ctx.plan.all_elements()
             if e.element_kind == "Equipment"}
    heater = [p for p in ports if kinds.get(p.equipment_tag) is EquipmentKind.WATER_HEATER
              and p.service == Service.WATER_HOT.value]
    inlets = [p for p in ports if kinds.get(p.equipment_tag) is EquipmentKind.WATER_MANIFOLD
              and p.service == Service.WATER_HOT.value and p.port_tag == "inlet"]
    feeds: dict[str, str] = {}
    fed: set[str] = set()
    for run in hot:
        ends = _end_points(run)
        for inlet in inlets:
            if ends and _on(ends[-1], inlet):
                src = next((h.equipment_tag for h in heater if _on(ends[0], h)), None)
                feeds[run.tag] = (f"from {src} to {inlet.equipment_tag}" if src
                                  else f"to {inlet.equipment_tag}")
                fed.add(inlet.equipment_tag)
    return feeds, sorted({i.equipment_tag for i in inlets} - fed)


def one_dwelling(ctx: Any, hot: list, kitchen: frozenset[str]) -> tuple[bool, str]:
    """Item 2 absent? ``(earned, evidence or why not)``."""
    plan = ctx.plan
    dwellings = [b.tag for b in plan.buildings() if b.kind == "dwelling"]
    if len(dwellings) != 1:
        return False, f"{len(dwellings)} dwelling-kind buildings are authored"
    rooms = {r.tag: r for r in ctx.model.rooms}
    elements = {e.tag: e for e in plan.all_elements()}
    where, kitchens = {}, set()
    for tag in sorted({t for r in hot for t in r.serves}):
        room = rooms.get(getattr(elements.get(tag), "room", None))
        if room is None:
            return False, f"{tag}, a hot-water terminal, has no resolved room"
        where[tag] = plan.building_of(room.storey)
        if tag in kitchen:
            kitchens.add(room.tag)
    outside = sorted(t for t, b in where.items() if b != dwellings[0])
    if outside:
        return False, f"{', '.join(outside)} stand outside the dwelling building"
    if not kitchens:
        return False, (f"no hot run lists kitchen outlet {', '.join(sorted(kitchen))} in serves"
                       if kitchen else "no placed fixture's type states kitchen_outlet=True (the "
                       "kitchen sink's should), so the one kitchen is not shown")
    if len(kitchens) != 1:
        return False, f"kitchen outlets stand in {len(kitchens)} rooms"
    return True, (f"one dwelling building ({dwellings[0]}) holds all {len(where)} hot-water "
                  f"terminals, and every kitchen outlet is in {next(iter(kitchens))}")


def no_recirculation(ctx: Any, hot: list) -> tuple[bool, str]:
    """Item 8 absent? ``(earned, evidence or why not)``."""
    ports = placed_ports(ctx.model)
    heaters = {e.tag: e for e in ctx.plan.all_elements()
               if e.element_kind == "Equipment" and e.kind is EquipmentKind.WATER_HEATER}
    if not heaters:
        return False, "no water heater is modeled, so no loop source is known"
    wet = [p for p in ports if p.equipment_tag in heaters
           and p.service in (Service.WATER_HOT.value, Service.WATER_COLD.value)]
    extra = sorted(f"{p.equipment_tag}.{p.port_tag}" for p in wet
                   if p.port_tag not in ("hot", "cold"))
    if extra or len(wet) != 2 * len(heaters):
        return False, f"a heater declares a water port beyond hot and cold: {extra}"
    cold = [r for r in ctx.model.pipe_runs if r.system == "water_cold"]
    for run in hot:
        for end in _end_points(run):
            if any(_on(end, p) for p in wet if p.port_tag != "hot"):
                return False, f"{run.tag} ends on a heater port other than the hot outlet"
            if any(_on_run(end, c) for c in cold):
                return False, f"{run.tag} ends on a cold-water run"
    return True, (f"{', '.join(sorted(heaters))} declares one hot and one cold port and no "
                  f"return, and none of the {len(hot)} hot runs touch a heater's cold side or a "
                  "cold-water run, so no loop closes")
