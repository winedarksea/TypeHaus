"""``structural.footing_size``: IRC Table R403.1(1) read with footnotes a and b.

Oracle, read by hand from the IRC 2018 table (50 psf snow, light frame, 32' house):
1,500 psf soil: 2 story plus basement 25x7, 3 story 28x9; 2,000 psf: 19x6 and 21x6.
Footnote b adds 2" of width and 1" of thickness per 2' of depth past 32', so a 36' house is
29x9 and 32x11 at 1,500 psf, 23x8 and 25x8 at 2,000.
"""

from __future__ import annotations

import pytest
from _box_plan import box_plan, box_project, resolved
from _helpers import check_context

from typehaus.checks.structural.footing_size import footing_size
from typehaus.checks.structural.footing_tables import required_footing_in
from typehaus.findings import Result
from typehaus.model import Footing, inch


@pytest.mark.parametrize(("stories", "soil", "width_ft", "expected"), [
    (3, 1500.0, 36.0, (32.0, 11.0)),
    (3, 2000.0, 36.0, (25.0, 8.0)),
    (2, 1500.0, 36.0, (29.0, 9.0)),
    (2, 2000.0, 36.0, (23.0, 8.0)),
    (3, 1750.0, 32.0, (24.5, 7.5)),   # footnote a: between columns
    (1, 2000.0, 24.0, (12.0, 6.0)),   # footnote b floors: 16 - 8 -> 12, T never under 6
])
def test_the_table_reads_like_the_hand_note(stories, soil, width_ft, expected):
    assert required_footing_in(stories, "basement", 50.0, soil, width_ft) == \
        pytest.approx(expected)


@pytest.mark.parametrize(("width_in", "expected"), [(24, Result.PASS), (8, Result.FAIL)])
def test_a_strip_is_graded_against_its_row(width_in, expected):
    footing = Footing(uid="FT00000001", tag="FT-1", under="W-1", width=inch(width_in),
                      depth=inch(10))
    plan = box_plan(footing, project=box_project(ground_snow_load_psf=50,
                                                 soil_bearing_psf=2000))
    [found] = footing_size(check_context(plan, resolved(plan)))
    assert found.result is expected, found.message
    assert f'FT-1 is {width_in:.2f}" x 10.00"' in found.message
