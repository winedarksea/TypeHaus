"""A house that arranges nothing: the order, grouping and references a bare print gives it."""

from itertools import groupby

import pytest
from _helpers import BUNGALOW
from test_print_layout import _CITED, _printed

pytest.importorskip("matplotlib")


def test_a_house_with_no_print_options_prints_an_ordered_set_that_cites_only_itself():
    from typehaus.checks import load_preferences, run_from_model
    from typehaus.emit.draw.house_layout import index_of
    from typehaus.emit.draw.paper import ARCH_D
    from typehaus.emit.draw.print_report import collect_issues
    from typehaus.emit.draw.sheet_writer import set_paper
    from typehaus.emit.draw.sheets import build_sheet_index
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
