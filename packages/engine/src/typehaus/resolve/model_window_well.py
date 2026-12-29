"""The resolved escape well (decision #172): geometry, verdict inputs and quantities.

Billed by ``takeoff/window_wells.py`` and graded by ``checks/code/residential/
window_well.py`` off this record; its solids only draw.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.resolve.model import Ring


@dataclass(frozen=True)
class ResolvedCastWell:
    """A ``cast_concrete`` well as drawn (``window_well_cast.py``): what Minn. R. 1309.0404
    Table R404.1.1(5)-(7) reads, what the drawings letter and what the takeoff bills."""

    thickness_m: float
    #: Table note j: rim to slab underside; note e: highest outside grade to slab top. Both at
    #: the slab's low edge.
    wall_height_m: float
    backfill_m: float
    wall_base_z_m: float
    slab_top_z_m: float  # at the low edge
    slab_thickness_m: float
    slab_fall_in_per_ft: float
    #: Narrowest slab between a formed opening and a wall; None with no opening.
    slab_edge_m: float | None
    footing_width_m: float
    footing_depth_m: float
    footing_fc_psi: float | None
    vertical_bar: int
    vertical_spacing_m: float
    bar_centre_from_soil_m: float
    bar_grade_ksi: int
    horizontal_bar: int
    horizontal_rows: int
    #: Clear lengths between perpendicular walls: the two returns, then the front.
    clear_lengths_m: tuple[float, float]
    wall_plan: tuple[Ring, ...]
    footing_plan: tuple[Ring, ...]
    footing_ring: Ring
    opening_rings: tuple[Ring, ...] = ()
    notch_ring: Ring | None = None
    notch_sill_m: float | None = None
    wall_m3: float = 0.0
    footing_m3: float = 0.0
    slab_m3: float = 0.0
    form_m2: float = 0.0
    vertical_bar_m: float = 0.0
    horizontal_bar_m: float = 0.0
    #: ``(count, bar)`` in the house wall, over the window and at each side of it.
    lintel_bars: tuple[int, int] | None = None
    jamb_bars: tuple[int, int] | None = None
    bar_lap_m: float | None = None       #: None: the row states none, so none is lettered
    lintel_cover_m: float | None = None
    lintel_bar_m: float = 0.0
    jamb_bar_m: float = 0.0
    steps_ref: str | None = None
    #: False when ``steps_ref`` names no resolved stair.
    steps_found: bool = False
    #: How far the stair reaches into the 36 in. clear square in front of the opening.
    steps_encroachment_m: float = 0.0


@dataclass(frozen=True)
class ResolvedWindowWell:
    uid: str
    tag: str
    storey: str
    opening_tag: str
    wall_tag: str
    construction: str
    drain: str
    #: Net clear plan at the narrowest course, and the outermost footprint at the rim.
    inner_ring: Ring
    outer_ring: Ring
    width_m: float
    projection_m: float
    area_m2: float
    grade_m: float
    rim_z_m: float
    floor_z_m: float
    bottom_z_m: float
    sill_z_m: float
    #: Well centre less the opening centre, along the wall; the gap to the finish face.
    centre_offset_m: float
    face_gap_m: float
    #: The rough opening's width inside the well's net clear width.
    covers_opening: bool
    #: The casement sash's 90-degree sweep and whether it clears the well
    #: and its ladder (None: no casement).
    swing_ring: Ring | None = None
    swing_clear: bool | None = None
    sash_m: float = 0.0
    name: str = ""           #: what the sheets call it, sentence case
    product_ref: str | None = None
    courses: int = 0
    units: int = 0
    cap_product_ref: str | None = None
    caps: int = 0
    steel_size_m: tuple[float, float, float] | None = None
    anchor_ref: str | None = None
    anchors: int = 0
    bed_m3: float = 0.0
    base_m3: float = 0.0
    drain_column_m3: float = 0.0
    fabric_m2: float = 0.0
    #: Dug for the well alone (0 inside a house Excavation, whose fill it displaces instead).
    over_dig_m3: float = 0.0
    displaced_m3: float = 0.0
    bed_tag: str | None = None
    drain_tile: bool = False
    tile_discharge: str | None = None
    cover_product_ref: str | None = None
    cover_releasable: bool | None = None
    cover_area_m2: float = 0.0
    ladder_product_ref: str | None = None
    ladder_rungs: int = 0
    ladder_rung_width_m: float = 0.0
    ladder_spacing_m: float = 0.0
    ladder_projection_m: float = 0.0
    #: Plan hull, and the house wall's finish face to the ladder's near face (None: no ladder).
    ladder_ring: Ring | None = None
    ladder_clear_m: float | None = None
    #: Net projection less that clear distance.
    ladder_encroachment_m: float = 0.0
    cast: ResolvedCastWell | None = None

    @property
    def depth_m(self) -> float:
        """Rim to floor: R310.2.3.1's depth."""
        return self.rim_z_m - self.floor_z_m

    def floor_top_at(self, point: tuple[float, float]) -> float:
        """The floor under ``point``: a cast court's falls away from the house wall."""
        if self.cast is None:
            return self.floor_z_m
        near, far = self.inner_ring[0], self.inner_ring[1]  # the house wall's end, then the front
        depth = math.dist(near, far)
        along = sum((p - n) * (f - n) for p, n, f in zip(point, near, far, strict=True)) / depth
        return (self.floor_z_m
                + (depth - along) * self.cast.slab_fall_in_per_ft * 0.0254 / 0.3048)
