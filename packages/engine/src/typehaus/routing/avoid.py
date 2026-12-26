"""``--avoid`` as a box: "not through here", where no element stands to be named."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

from typehaus.routing.grid import GRID_M

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.obstacles import HardPrism


@dataclass(frozen=True)
class AvoidBox:
    """A plan rectangle in metres, full height unless it states an elevation band.

    It travels beside tags in the ``avoid`` set, so every mode that honours a tag honours
    it. ``datum_m`` is what its elevations are measured from (``placed``)."""

    x0: float
    y0: float
    x1: float
    y1: float
    z0: float | None = None
    z1: float | None = None
    text: str = ""
    datum_m: float = 0.0

    @property
    def tag(self) -> str:
        return f"--avoid {self.text}"

    def prism(self, inflate_m: float, z_inflate_m: float) -> HardPrism:
        from shapely.geometry import box

        from typehaus.routing.obstacles import HardPrism

        i = inflate_m
        low = float("-inf") if self.z0 is None else self.datum_m + self.z0 - z_inflate_m
        high = float("inf") if self.z1 is None else self.datum_m + self.z1 + z_inflate_m
        return HardPrism(tag=self.tag, kind="avoid", z0_m=low, z1_m=high, lane_m=2.0 * GRID_M,
                         footprint=box(self.x0 - i, self.y0 - i, self.x1 + i, self.y1 + i))

    def meets(self, bbox: tuple[float, float, float, float]) -> bool:
        return (self.x0 <= bbox[2] and bbox[0] <= self.x1
                and self.y0 <= bbox[3] and bbox[1] <= self.y1)


def boxes(avoid: Iterable[Any]) -> list[AvoidBox]:
    return sorted((a for a in avoid if isinstance(a, AvoidBox)), key=lambda b: b.text)


def placed(avoid: frozenset[Any], datum_m: float) -> frozenset[Any]:
    """``avoid`` with its boxes' elevations measured from ``datum_m``: the storey the run is
    authored on, or 0 for a raceway, whose elevations are absolute."""
    if not boxes(avoid):
        return avoid
    return frozenset(replace(a, datum_m=datum_m) if isinstance(a, AvoidBox) else a
                     for a in avoid)
