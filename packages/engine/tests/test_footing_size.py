"""``structural.footing_size``: IRC Table R403.1(1) read with footnotes a and b.

Oracle, read by hand from the IRC 2018 table (50 psf snow, light frame, 32' house):
1,500 psf soil: 2 story plus basement 25x7, 3 story 28x9; 2,000 psf: 19x6 and 21x6.
Footnote b adds 2" of width and 1" of thickness per 2' of depth past 32', so a 36' house is
29x9 and 32x11 at 1,500 psf, 23x8 and 25x8 at 2,000.
"""

from __future__ import annotations

import pytest

from typehaus.checks.structural.footing_size import footing_size
from typehaus.checks.structural.footing_tables import required_footing_in
from typehaus.findings import Result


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


@pytest.mark.catlin
def test_every_catlin_house_strip_meets_the_table(catlin_ctx):
    findings = [f for f in footing_size(catlin_ctx) if f.element_tags[0].startswith("FT-B-")]
    assert len(findings) == 21
    assert all(f.result == Result.PASS for f in findings), \
        [f.message for f in findings if f.result != Result.PASS]
