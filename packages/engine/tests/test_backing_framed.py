"""``advisory.wall_backing_present`` reads the boards framed, not the band authored."""

from __future__ import annotations

import pytest
from _helpers import check_context
from test_wall_posts import _band, _plan

from typehaus.checks.advisory.backing import wall_backing_present
from typehaus.findings import Result
from typehaus.model import FurnitureType, ft, inch
from typehaus.model.placeables import Location, Mount, MountKind, WallAttachment
from typehaus.model.spatial import Furniture


@pytest.mark.parametrize("low, station, result", [
    (87, 96, Result.ADVISORY),   # over the window, where its header stands
    (87, 40, Result.PASS),       # the same band, clear of the window
    (93, 96, Result.PASS),       # over the header
])
def test_a_band_its_header_stopped_is_not_behind_the_mount(project, wall_assembly, low, station,
                                                           result) -> None:
    band = _band(start=None, length=None, elevation=inch(low))
    plan = _plan(project, wall_assembly, {}, backing=(band, Furniture(
        uid="FU0000WP1", tag="FURN-SHELF", type_ref="FT-SHELF",
        location=Location(attachment=WallAttachment(
            wall_ref="W-S", face="left", distance_from_start=inch(station))),
        mount=Mount(kind=MountKind.WALL, elevation=inch(low + 2)))))
    plan = plan.model_copy(update={"library": plan.library.model_copy(update={
        "furniture_types": (FurnitureType(tag="FT-SHELF", name="Shelf", footprint=(ft(2), inch(8)),
                                          height=inch(4)),)})})
    ctx = check_context(plan)
    (found,) = wall_backing_present(ctx)
    assert found.result is result, found.message
    if result is not Result.PASS:
        for word in ("FURN-SHELF", "BK-S", "header", "WIN-S"):
            assert word in found.message
