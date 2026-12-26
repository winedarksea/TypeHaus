"""Every catalog fixture's hot port is on the left of its cold one, facing it."""

from __future__ import annotations

import pytest

from typehaus.library import placeables
from typehaus.model import ApplianceType, FixtureType, Service


def _types(value, found: dict) -> dict:
    if isinstance(value, (FixtureType, ApplianceType)):
        found[value.tag] = value
    elif isinstance(value, tuple):
        for item in value:
            _types(item, found)
    return found


_FOUND: dict = {}
for _value in vars(placeables).values():
    _types(_value, _FOUND)
#: States both supplies at the body's centre, so no side to grade (plans/TODO.md).
NO_SIDE = {"APPL-WASHER-DRYER-STACKED"}
WET = sorted(tag for tag, kind in _FOUND.items() if tag not in NO_SIDE
             and {Service.WATER_HOT, Service.WATER_COLD} <= {p.service for p in kind.ports})


@pytest.mark.parametrize("tag", WET)
def test_hot_is_on_the_left_facing_the_fixture(tag: str) -> None:
    kind = _FOUND[tag]
    at = {p.service: tuple(v.meters for v in p.position) for p in kind.ports}
    spec = getattr(kind, "shower_assembly", None)
    nx, ny = spec.wall_direction if spec else (0, 1)  # a wall stub is faced toward +y
    dx, dy = (at[Service.WATER_HOT][i] - at[Service.WATER_COLD][i] for i in (0, 1))
    assert dx * -ny + dy * nx > 0, f"{tag}: hot is on the right"
