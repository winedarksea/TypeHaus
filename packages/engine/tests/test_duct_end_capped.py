"""``DuctRun.end_capped``: a stub for later passes, bills one cap and carries no air."""

from dataclasses import replace

from _box_plan import box_plan
from _helpers import check_context
from test_erv_static_network import EXTRACT, _duct, _served, ctx  # noqa: F401 - a fixture

from typehaus.checks.mep.duct_connectivity import duct_connectivity
from typehaus.checks.mep.duct_parts import duct_terminations
from typehaus.checks.mep.erv_static import delivered_flows, erv_static_budget
from typehaus.findings import Result
from typehaus.model import (
    DuctPartRow,
    DuctRun,
    DuctStandard,
    Occupancy,
    Register,
    Room,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import DuctSystem
from typehaus.resolve import resolve
from typehaus.takeoff.duct_parts import duct_part_takeoff


def _run(tag: str, **fields) -> DuctRun:
    return DuctRun(uid=f"{tag:X<10}"[:10], tag=tag, system=DuctSystem.RETURN, diameter=inch(6),
                   elevations=(ft(8), ft(8)), **fields)


def _stub_house(*extra, capped=True):
    standard = DuctStandard(uid="DS00000001", tag="DS-1", pressure_class_in_wg=0.5,
                            seal_class="A", parts=(DuctPartRow(kind="cap", fabricated=True),))
    stub = _run("STUB", path=(pt(ft(4), ft(5)), pt(ft(8), ft(5))), end_capped=capped)
    room = Room(uid="RM00000001", tag="RM", seed=pt(ft(10), ft(7)),  # or the end is outdoors
                occupancy=Occupancy.UTILITY)
    model, _ = resolve(box_plan(room, standard, stub, *extra))
    return check_context(model=model)


def _end(context):
    """The connectivity finding on STUB's far end (its start is left dangling, unread)."""
    return next(f for f in duct_connectivity(context)
                if "STUB" in f.element_tags and "STUB start" not in f.message)


def test_a_capped_end_passes_and_bills_one_cap():
    context = _stub_house()
    assert _end(context).result is Result.PASS and "capped" in _end(context).message
    assert [f.element_tags for f in duct_terminations(context)
            if "capped" in f.message] == [("STUB",)]
    caps = [row for row in duct_part_takeoff(context.model) if row["kind"] == "cap"]
    # One for the declared end; the free start states nothing and bills nothing.
    assert [(row["count"], row["tags"]) for row in caps] == [(1, ["STUB"])]
    assert _end(_stub_house(capped=False)).result is Result.FAIL


def test_a_register_on_a_capped_run_is_a_contradiction():
    grille = Register(uid="REG0000001", tag="REG", kind=DuctSystem.RETURN, duct_ref="STUB",
                      position=pt(ft(8), ft(5)))
    finding = _end(_stub_house(grille))
    assert finding.result is Result.FAIL and "REG" in finding.message


def test_a_capped_radial_leaves_the_static_budget_alone(ctx):  # noqa: F811
    served = _served(ctx, [*ctx.model.ducts, EXTRACT], ("RADIAL-4", "EXTRACT-6"))
    before = delivered_flows(served)["ERV"]
    radial = replace(_duct("SPARE-4", (22, 0.05), (23, 1), diameter=4), design_cfm=None)
    stub = DuctRun(uid="SPARE00001", tag="SPARE-4", system=DuctSystem.SUPPLY, diameter=inch(4),
                   path=(pt(ft(0), ft(0)), pt(ft(1), ft(0))), end_capped=True)
    plan = served.plan.model_copy(update={"elements": {
        "basement": (*served.plan.elements["basement"], stub)}})
    model = replace(served.model, plan=plan, ducts=[*served.model.ducts, radial])
    after = check_context(model=model)
    assert before is not None and delivered_flows(after)["ERV"] == before
    assert not [f for f in erv_static_budget(after) if "SPARE-4" in f.message]
