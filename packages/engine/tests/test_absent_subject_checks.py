"""N/A where the subject is shown absent; UNKNOWN where it is only not drawn yet."""

from __future__ import annotations

from types import SimpleNamespace

from typehaus.checks.integrity import roof_clearance
from typehaus.checks.mep.data import data_reachability
from typehaus.findings import Result


def _ctx(kinds: tuple[str, ...], **model):
    elements = [SimpleNamespace(element_kind=kind, tag=kind, kind=None) for kind in kinds]
    plan = SimpleNamespace(all_elements=lambda: iter(elements),
                           storeys=[SimpleNamespace(tag="main")],
                           storey_elements=lambda tag: elements)
    return SimpleNamespace(plan=plan, model=SimpleNamespace(**model))


def test_roof_clearance_is_na_only_where_nothing_calls_for_a_rail_or_run(monkeypatch):
    monkeypatch.setattr(roof_clearance, "_through_roof_terminations", lambda ctx: {})
    monkeypatch.setattr(roof_clearance, "_bearing_boxes", lambda ctx: {})
    shell = dict(roofs=[object()], solids=[], walls=[object()])
    assert roof_clearance.element_above_roof(_ctx((), **shell))[0].result is Result.NOT_APPLICABLE
    assert roof_clearance.element_above_roof(_ctx(("Stair",), **shell))[0].result is Result.UNKNOWN


def test_data_cabling_is_na_in_a_house_wired_without_it():
    assert data_reachability(_ctx(()))[0].result is Result.UNKNOWN
    wired = data_reachability(_ctx(("ElectricalDevice",)))[0]
    assert wired.result is Result.NOT_APPLICABLE
