"""C-101's planted ground: the edge of the beds, the pockets in the paving, and any bed that
stands at the top of a drop with nothing to stop a fall."""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.emit.draw.open_items import OpenItem
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_IN
from typehaus.resolve.bed_drops import BedDrop, bed_drops
from typehaus.resolve.model import ResolvedModel

DROP = "site.bed_drop"        #: the open item of a bed over a drop


def pocket_points(model: ResolvedModel) -> list[tuple[float, float]]:
    """Each planted hole in the paving."""
    from typehaus.resolve.landscape import pocket_centres

    return [(x, y) for bed in model.plan.elements_of_kind("PlantingBed")
            if bed.pockets is not None
            for _tag, x, y, _top in pocket_centres(model, bed.pockets.slab_refs)]


def _floor_name(model: ResolvedModel, drop: BedDrop) -> str:
    from typehaus.emit.draw.plan_labels import room_name

    return next((f"the {room_name(model, r.tag).lower()}" for r in model.rooms
                 if len(r.clear_face) >= 3
                 and drop.floor.buffer(0.1).covers(
                     Polygon(r.clear_face).representative_point())),
                "the sunken court" if drop.sunken else "the floor below")


def drop_words(model: ResolvedModel, drops: list[BedDrop]) -> str:
    """``A planted bed stands 9'-1 1/2" over the sunken court with no guard at its edge``."""
    worst = max(drops, key=lambda d: d.drop_m)
    return (f"A planted bed stands {feet_inches_8th(worst.drop_m / M_PER_IN)} over "
            f"{_floor_name(model, worst)} with no guard at its edge")


def drop_items(model: ResolvedModel) -> list[OpenItem]:
    """The model does not say whether a bed is walked on, so somebody must."""
    drops = bed_drops(model)
    return [OpenItem(f"{drop_words(model, drops)}. Confirm that the bed is planted ground nobody "
                     "walks on, or add a guard (IRC R312.1).", "Designer and building official",
                     key=DROP)] if drops else []


def drop_note(model: ResolvedModel, storey: str) -> str:
    """For the plan of the floor below."""
    from typehaus.emit.draw.open_items import cited

    drops = [d for d in bed_drops(model) if d.storey in model.plan.level_of(storey)]
    return f"{drop_words(model, drops)}{cited(DROP)}." if drops else ""

