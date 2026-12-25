"""``integrity.header_under_plate`` — a wall header standing inside its own plates (C3-E1/E2).

A box wall with one door: a 6'-8" leaf on the floor leaves room under the 9' plates for its
header; raise the sill to 1'-10 3/4" and the same header runs into them.
"""

from __future__ import annotations

import pytest
from _box_plan import box_library, box_plan
from _helpers import check_context

from typehaus.checks.integrity.header_under_plate import header_under_plate
from typehaus.findings import Result
from typehaus.library import ALL_DOOR_TYPES
from typehaus.model import Door, from_node, ft


def _findings(sill=None, header_spec=None):
    door = Door(uid="D000000001", tag="D-1", host="W-1", type_ref="DT-INT-SWING36",
                position=from_node("N-1", ft(4)), sill_height=sill, header_spec=header_spec)
    library = box_library(door_types=ALL_DOOR_TYPES)
    return header_under_plate(check_context(box_plan(door, library=library)))


@pytest.mark.parametrize("header_spec", [None, "2-2x10"])
def test_a_header_under_the_plates_is_clean(header_spec) -> None:
    assert _findings(header_spec=header_spec) == []


@pytest.mark.parametrize(("header_spec", "into"), [(None, '6.56"'), ("2-2x10", '8.56"')])
def test_a_header_grown_into_the_plates_fails(header_spec, into) -> None:
    [finding] = _findings(sill=ft(1.9), header_spec=header_spec)
    assert finding.result is Result.FAIL
    assert finding.element_tags == ("W-1", "D-1")
    assert f"{into} into its own plates" in finding.message


@pytest.mark.catlin
def test_catlins_headers_all_stand_under_their_plates(catlin_model_ro) -> None:
    assert header_under_plate(check_context(model=catlin_model_ro)) == []
