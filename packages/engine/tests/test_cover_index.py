"""The cover's sheet index paginates onto G-001.n instead of dropping entries."""

from __future__ import annotations

import pytest

from typehaus.emit.draw.cover_sheets import COVER, converge
from typehaus.emit.draw.schedules.cover_index import GROUP_AIR, MAX_COLUMNS, STEPS
from typehaus.emit.draw.sheet_writer import ARCH_D, LEDGER

# At the smallest step: two columns of 10 sheets on the cover, of 20 on each later page.
# Every column opens under its discipline heading (1.25 lines); G to A costs another and air.
_PITCH = STEPS[-1][1]
_HEAD = 1.25
_FIRST = (10 + 2 * _HEAD + GROUP_AIR) * _PITCH
_LATER = (20 + _HEAD) * _PITCH


def _rest(count: int) -> list[tuple[str, str]]:
    return [(f"A-{n:03d}", f"Sheet {n}") for n in range(count)]


def _pages(count: int):
    return converge(_rest(count), first_height_in=_FIRST, later_height_in=_LATER,
                    width_in=12.0)


def _printed(pages) -> list[str]:
    return [row.number for page in pages for row in page.rows if row.number]


def test_an_index_that_fits_stays_on_the_cover():
    pages = _pages(10)
    assert len(pages) == 1 and MAX_COLUMNS == 2
    assert _printed(pages) == [COVER, *(number for number, _ in _rest(10))]


def test_the_continuation_pages_are_themselves_entries():
    """Growing the set one sheet at a time: the index names every page it took, including
    where one more sheet pushes it over and its own new entry has to fit too."""
    for count in range(15, 70):
        pages = _pages(count)
        cover = [COVER, *(f"{COVER}.{i}" for i in range(1, len(pages)))]
        assert _printed(pages) == [*cover, *(number for number, _ in _rest(count))]


@pytest.mark.slow
@pytest.mark.parametrize("sets", ["permit", "full"])
@pytest.mark.parametrize("paper", [LEDGER, ARCH_D])
def test_every_emitted_sheet_is_printed_on_the_index(catlin_sheet_index, sets, paper):
    sheets = catlin_sheet_index(sets=sets, paper=paper)
    numbers = [sheet.number for sheet in sheets]
    assert len(numbers) == len(set(numbers))
    cover = [n for n in numbers if n == COVER or n.startswith(f"{COVER}.")]
    assert numbers[:len(cover)] == cover
    assert cover == [COVER, *(f"{COVER}.{i}" for i in range(1, len(cover)))]
    plan = sheets[0].page.keywords["plan"]
    assert len(plan.pages) == len(cover)
    assert _printed(plan.pages) == numbers
