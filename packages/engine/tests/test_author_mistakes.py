"""An author's mistake is named: the element, the bad name, the storey and the nearest name.

Each case breaks one reference in a small house and reads the resolver's ERROR.
"""

from __future__ import annotations

import pytest
from _helpers import BUNGALOW
from test_envelope_resolution import _envelope_plan

from typehaus.model import ConstructionRule, WallPaneling, inch
from typehaus.model.paneling import PanelingSubstrate
from typehaus.resolve import resolve


@pytest.fixture(scope="module")
def bungalow():
    from typehaus.source import load_plan

    return load_plan(BUNGALOW).plan


def _errors(findings, check_id):
    return [f for f in findings if f.check_id == check_id and f.severity.value == "error"]


def _named(findings, check_id, tag, bad, nearest, storey=None):
    """The one finding of ``check_id``, saying all four things."""
    (finding,) = _errors(findings, check_id)
    assert finding.element_tags == (tag,)
    assert repr(bad) in finding.message and tag in finding.message
    assert storey is None or f"on storey {storey}" in finding.message
    assert repr(nearest) in finding.fix_hint


def _swap(plan, storey, tag, **update):
    return plan.with_elements(storey, [
        e.model_copy(update=update) if e.tag == tag else e for e in plan.storey_elements(storey)])


def _with_library(plan, **update):
    return plan.model_copy(update={"library": plan.library.model_copy(update=update)})


def test_a_construction_rule_with_an_unknown_predicate_is_named():
    rule = ConstructionRule(tag="CR-X", applies_to="wall:framed-on-concrete", kind="blocking")
    _, findings = resolve(_with_library(_envelope_plan(), construction_rules=(rule,)))
    _named(findings, "integrity.construction_rule", "CR-X", rule.applies_to,
           "wall:framed_on_concrete")


def test_substrates_on_a_wall_with_no_finish_layer_are_an_error_not_a_crash():
    plan = _envelope_plan()
    band = WallPaneling(uid="PANEL00009", tag="WP-X", room="RM-M", material_ref="wood",
                        replaces_wall_finish=True, 
                        substrates=(PanelingSubstrate(material_ref="wood", thickness=inch(0.5)),))
    model, findings = resolve(plan.with_elements(
        "main", (*plan.storey_elements("main"), band)))
    assert _errors(findings, "integrity.paneling_ref")
    assert {p.tag for p in model.panelings} == {"WP-X"}  # the band stands, its substrate does not


def test_a_wall_naming_a_missing_node_or_assembly_is_named(bungalow, tmp_path):
    from typehaus.checks.run import run_from_model
    from typehaus.emit.ifc import emit_ifc

    plan = _swap(bungalow, "main", "W-N3", assembly="HOUSE_WALL_2X6_ZIP_VINLY")  # two receptacles
    plan = _swap(plan, "main", "W-X1", start_node="N-SXX")
    model, findings = resolve(plan)
    _named(findings, "integrity.wall_assembly", "W-N3", "HOUSE_WALL_2X6_ZIP_VINLY",
           "HOUSE_WALL_2X6_ZIP_VINYL", "main")
    _named(findings, "integrity.unknown_node", "W-X1", "N-SXX", "N-SX", "main")
    # The devices the lost wall hosts stand nowhere, and no reader falls over them.
    assert model.wall("W-N3") is None
    assert len(_errors(run_from_model(model, findings).findings, "integrity.wall_assembly")) == 1
    emit_ifc(model, tmp_path / "model.ifc")
