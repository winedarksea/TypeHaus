"""A house that arranges nothing: the order, grouping and references a bare print gives it."""

from itertools import groupby

import pytest
from _helpers import BUNGALOW
from test_print_layout import _CITED, _printed

pytest.importorskip("matplotlib")


def test_a_house_with_no_print_options_prints_an_ordered_set_that_cites_only_itself():
    from typehaus.checks import run_from_model
    from typehaus.emit.draw.house_layout import index_of
    from typehaus.emit.draw.paper import ARCH_D
    from typehaus.emit.draw.print_report import collect_issues
    from typehaus.emit.draw.sheet_writer import set_paper
    from typehaus.emit.draw.sheets import build_sheet_index
    from typehaus.preferences import load_preferences
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    model = resolve(load_plan(BUNGALOW).plan)[0]
    with collect_issues() as issues, set_paper(ARCH_D):
        index = build_sheet_index(model, load_preferences(BUNGALOW), paper=ARCH_D, sets="permit",
                                  report=run_from_model(model, [], None))
        printed = list(_printed(index, model))
    numbers = [sheet.number for sheet in index]
    assert [series for series, _ in groupby(n[0] for n in numbers)] == list("GCASME")
    assert len(set(numbers)) == len(numbers)

    cite = index_of(index, index).cite
    for together in (("elevation.north", "elevation.south"), ("schedule.doors", "schedule.windows"),
                     ("general.energy", "general.ventilation")):
        assert len({cite(view).split("/")[-1] for view in together}) == 1, together

    missing = {(sheet, number) for sheet, text in printed
               for number in _CITED.findall(text) if number not in numbers}
    assert not missing
    assert not [issue for issue in issues if issue.kind in ("lost", "reference")]

    # The floor, roof and HVAC plans: one scale, and the model's origin at one place on the paper.
    plans = [sheet for sheet in index if len(sheet.views) == 1 and sheet.scene is not None
             and sheet.views[0].id.split(".")[0] in ("plan", "roof", "hvac")]
    assert len(plans) == 3
    with set_paper(ARCH_D):
        assert len({_origin(sheet.scene(model).frame) for sheet in plans}) == 1


def _origin(frame):
    x, y, w, h = frame.viewport
    per = frame.scale / 12.0
    return (frame.scale_label, round(x + w / 2 - frame.center[0] * per, 2),
            round(y + h / 2 - frame.center[1] * per, 2))


def test_a_series_takes_the_scale_all_its_plans_can_unless_one_would_drag_it_down():
    from typehaus.emit.draw.plan_series import common_scale

    assert common_scale([0.5, 0.375]) == 0.375
    assert common_scale([0.375, 0.375, 0.25]) == 0.375


def test_a_series_is_not_split_to_put_one_of_its_plans_with_another_series():
    from typehaus.emit.draw.paper import ARCH_D
    from typehaus.emit.draw.plan_series import PlanSet, Reach, _Laid

    def laid(low, high):
        """A plan at 3/8", whose origin may stand from about ``low`` to ``high`` on the paper."""
        box = tuple(v * 32.0 for v in (-2.0, 0.82 - low, 12.0, 23.4 - high))
        return _Laid(0.375, "3/8\" = 1'-0\"", Reach(box, 31.4, 0.82), 0)

    plans = {"plan.a": laid(7.0, 7.5), "plan.b": laid(7.0, 7.5), "hvac.a": laid(1.0, 9.0),
             "framing.a": laid(1.0, 6.0), "framing.b": laid(1.0, 9.0)}

    class Plans(PlanSet):
        def __init__(self):
            self._paper, self._views = ARCH_D, dict.fromkeys(plans)

        def _at_scale(self, series):
            return {v: found for v, found in plans.items() if v.startswith(f"{series}.")}

        def _try(self, view_id, spots):
            return plans[view_id]

    at = {view_id: spot.origin for view_id, spot in Plans()._settled().items()}
    assert at["framing.a"] == at["framing.b"] != at["plan.a"]
    assert at["plan.a"] == at["plan.b"] == at["hvac.a"]
