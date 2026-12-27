"""Stormwater by the foot and the piece: gutters, leaders, trenches, soakaways.

Cubic feet of aluminium and stone is not how any of this is bought.
``takeoff/glazing.py::glazing_trim_takeoff`` bills the same extrusion family the same way;
this is the rest of that family, whose head is a hung channel and whose tail is a hole full
of rock.

One flat section rather than four, with a uniform row shape, because it is one order: an
estimator pricing drainage wants the leaders on the same page as the gutter they hang off.
``length_ft`` and ``aggregate_cubic_yards`` are both present on every row and zero where the
product is not bought that way — a trench is bought by the foot *and* by the yard.

Gutters come from two places and both belong on the order: the authored :class:`Gutter` runs
and the :class:`EaveGutter` bands a roof derives along its own eaves. An estimator buying
gutter does not care which of those the drawing happened to use.
"""

from __future__ import annotations

import math

from typehaus.quantities import FT_PER_M, M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.measures import path_length_m
from typehaus.takeoff.srw_accessories import add_srw_accessories

_M3_TO_CY = 1.30795062


class _Rows:
    """Accumulator keyed on what makes two runs the same line on the order."""

    def __init__(self) -> None:
        self._rows: dict[tuple, dict[str, object]] = {}

    def add(self, category: str, product: str, size_in: float, *, tag: str,
            length_m: float = 0.0, volume_m3: float = 0.0, count: int = 1) -> None:
        key = (category, product, round(size_in, 2))
        row = self._rows.get(key)
        if row is None:
            row = self._rows[key] = {
                "category": category, "product": product, "size_in": round(size_in, 2),
                "count": 0, "length_m": 0.0, "volume_m3": 0.0, "tags": [],
            }
        row["count"] = int(row["count"]) + count
        row["length_m"] = float(row["length_m"]) + length_m
        row["volume_m3"] = float(row["volume_m3"]) + volume_m3
        tags = row["tags"]
        assert isinstance(tags, list)
        tags.append(tag)

    def finish(self) -> list[dict[str, object]]:
        return [
            {"category": row["category"], "product": row["product"],
             "size_in": row["size_in"], "count": int(row["count"]),
             "length_ft": round(float(row["length_m"]) * FT_PER_M, 1),
             "aggregate_cubic_yards": round(float(row["volume_m3"]) * _M3_TO_CY, 2),
             "tags": sorted(row["tags"])}
            for _, row in sorted(self._rows.items(), key=lambda kv: tuple(map(str, kv[0])))
        ]


def leader_length_m(leader) -> float:
    """A leader's drop, plus its gooseneck offset when the outlet is not over the drop."""
    offset = (path_length_m([leader.outlet.xy_m, leader.position.xy_m])
              if leader.outlet is not None else 0.0)
    return max(leader.top_elevation.meters - leader.bottom_elevation.meters, 0.0) + offset


def drainage_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """The stormwater order: gutter and leader by the foot, trenches and wells by both."""
    from typehaus.library.trim.catalog import trim_profiles
    from typehaus.model.landscape import RainGarden
    from typehaus.model.stormwater import AreaDrain
    from typehaus.model.structure import Drywell, FrenchDrain
    from typehaus.model.trim import Downspout, Gutter

    rows = _Rows()
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            if isinstance(element, Gutter):
                # A catalog run is billed by part number under [cladding_trim]; a formed
                # stock section with no parts list (K-style) is still bought by the foot.
                if element.product in trim_profiles(model.plan):
                    continue
                rows.add("gutter", element.material or "",
                         element.depth.meters / M_PER_IN, tag=element.tag,
                         length_m=path_length_m([p.xy_m for p in element.path]))
            elif isinstance(element, Downspout):
                # A leader is billed by its drop, plus the gooseneck's offset when its
                # outlet is not over the drop (the elbows are in the rate). A catalog one
                # bills by part under [cladding_trim]; its buried extension stays here.
                if element.product not in trim_profiles(model.plan):
                    size_m = 2.0 * max(element.half_extents_m())
                    rows.add("downspout", element.material or "", size_m / M_PER_IN,
                             tag=element.tag, length_m=leader_length_m(element))
                if element.extension is not None:
                    ext = element.extension
                    # The run plus the riser from the leader's foot down to its inlet.
                    run = path_length_m([p.xy_m for p in ext.path])
                    drop = max(element.bottom_elevation.meters - ext.inlet_invert.meters, 0.0)
                    rows.add("leader_extension", ext.material,
                             element.extension_size_m() / M_PER_IN, tag=element.tag,
                             length_m=run + drop)
            elif isinstance(element, FrenchDrain):
                length = path_length_m([p.xy_m for p in element.path])
                rows.add("french_drain", element.tile.material if element.tile else "stone",
                         element.trench_width.meters / M_PER_IN, tag=element.tag,
                         length_m=length,
                         volume_m3=(length * element.trench_width.meters
                                    * element.trench_depth.meters))
            elif isinstance(element, Drywell):
                radius = element.diameter.meters / 2.0
                rows.add("drywell", element.aggregate,
                         element.diameter.meters / M_PER_IN, tag=element.tag,
                         volume_m3=math.pi * radius ** 2 * element.depth.meters)

            elif isinstance(element, RainGarden):
                _add_rain_garden(rows, element)
            elif isinstance(element, AreaDrain):
                _add_area_drain(model, rows, element)

    _add_derived_eave_gutters(model, rows)
    add_srw_accessories(model, rows)
    return rows.finish()


def _add_derived_eave_gutters(model: ResolvedModel, rows: _Rows) -> None:
    """The channels a roof hangs along its own eaves (``EaveGutter``).

    A derived channel resolves as three bands of an open U. Its *length* is one band's run —
    billing all three would treble the order — and its size is the channel height, which
    only the back sheet stands the full depth of.
    """
    for roof in model.roofs:
        by_run: dict[str, dict[str, object]] = {}
        for member in roof.members:
            if member.category != "gutter":
                continue
            run_key, _, band = member.child_key.rpartition("-")
            entry = by_run.setdefault(run_key, {"material": member.material or ""})
            if band == "bottom":
                entry["length_m"] = member.length_m
            elif band == "back":
                entry["height_m"] = member.z1_m - member.z0_m
        for run_key, entry in sorted(by_run.items()):
            length = float(entry.get("length_m", 0.0))
            if length <= 0.0:
                continue
            rows.add("gutter", str(entry["material"]),
                     float(entry.get("height_m", 0.0)) / M_PER_IN,
                     tag=f"{roof.tag}:{run_key}", length_m=length)


def _add_area_drain(model: ResolvedModel, rows: _Rows, el) -> None:
    """The basin by the piece, the riser by the foot off its RESOLVED solid."""
    rows.add("area_drain", el.product or "area drain", el.grate_size.meters / M_PER_IN,
             tag=el.tag)
    riser = next((s for s in model.solids if s.tag == f"{el.tag}-RISER"), None)
    if riser is not None:
        rows.add("area_drain_riser", el.outlet_material, el.outlet_diameter.meters / M_PER_IN,
                 tag=el.tag, length_m=riser.z1_m - riser.z0_m)


def _add_rain_garden(rows: _Rows, el) -> None:
    """Media and stone by the yard over the whole rim, like the drywell's stone."""
    from shapely.geometry import Polygon

    area = Polygon([p.xy_m for p in el.outline]).area
    rows.add("rain_garden_media", el.media, 0.0, tag=el.tag,
             volume_m3=area * el.media_depth.meters)
    if el.stone_depth is not None and el.stone_depth.meters > 0.0:
        rows.add("rain_garden_stone", el.stone or "stone", 0.0, tag=el.tag,
                 volume_m3=area * el.stone_depth.meters)
