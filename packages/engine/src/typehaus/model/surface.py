"""A material's 3D surface, as parameters for the viewer's pattern generators.

Presentation only (like ``Material.finish``): a new tile or brick is authored here with no
viewer edit. Authored ``surface`` wins over a preset named by ``finish``.
"""

from __future__ import annotations

from typing import Literal

from typehaus.model.base import HausModel
from typehaus.model.registry import register_constructor


class TileSurface(HausModel):
    """A tile (or printed sheet) repeat. Lengths in inches, colours ``#rrggbb``."""

    kind: Literal["tile"] = "tile"
    pattern: Literal["grid", "running-bond"]
    size_in: tuple[float, float]  # one tile, [x, y] in the plan
    joint_in: float
    color: str
    grout: str
    roughness: float
    clearcoat: float | None = None  # a photo tile's glaze lobe; 0 for matte
    variation: Literal["terracotta", "subtle", "none"] = "subtle"  # per-tile shade
    vein_weight: float = 0.0
    joint_roughness: float | None = None  # a joint that is the panel's own relief
    joint_depth_in: float | None = None  # 0 for a printed joint
    repeat: tuple[int, int] = (2, 2)  # tiles per texture repeat, [cols, rows]
    inlay: Literal["gatsby"] | None = None  # a print the viewer draws
    # A product photo the viewer bundles (ui/src/three/tilePhotoCatalog.ts), by key.
    photo: Literal["jume-onyx-blue", "lifeproof-limestone"] | None = None


class MasonrySurface(HausModel):
    """A brick or block coursing. Module in inches, joints included."""

    kind: Literal["masonry"] = "masonry"
    unit_in: tuple[float, float]  # [length, course]
    units_per_repeat: int
    courses_per_repeat: int
    joint_fraction: float  # joint width / unit length
    half_lap: float = 0.5  # bond offset / unit length on odd courses; 0 is stack bond
    mortar: str
    base: str | None = None  # unit colour where the material authors no ``color``
    jitter: tuple[float, float, float] = (0.01, 0.03, 0.08)  # per-unit hue, sat, light
    coating: bool = False  # a film following a module, not a wythe


register_constructor("TileSurface", TileSurface)
register_constructor("MasonrySurface", MasonrySurface)
