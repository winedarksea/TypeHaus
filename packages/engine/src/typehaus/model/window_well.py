"""A below-grade escape opening's well, declared once and derived per window (decision #172).

The house authors intent: a ``WindowWell`` names the opening it serves and its drain. The
construction (block courses or a corrugated liner), the stone bed, cover and ladder come
off the one ``WindowWellStandard``; ``resolve/window_wells.py`` derives the geometry and
``checks/code/mn_residential/window_well.py`` grades it against R310.2.3 and R310.4.
"""

from __future__ import annotations

from typing import Literal

from typehaus.model.base import Element, HausModel
from typehaus.model.registry import register_constructor, register_element
from typehaus.quantities import Length, inch


class WellConstructionRow(HausModel):
    """One kind of well wall. Block fields apply to ``segmental_block``, steel to the liner."""

    kind: Literal["segmental_block", "corrugated_steel"]
    material_ref: str
    product_ref: str | None = None
    source: str | None = None
    #: Block depth into the soil, or the corrugation depth of a liner.
    wall_thickness: Length
    unit_height: Length | None = None
    unit_length: Length | None = None
    #: Each course steps this far back into the retained soil (the unit's rear lip).
    setback_per_course: Length = inch(0)
    cap_product_ref: str | None = None
    cap_height: Length = inch(0)
    #: Compacted #57 levelling pad under the first course.
    base_depth: Length = inch(0)
    #: ``(width, projection, height)`` as the maker lists them: the liner's net clear.
    catalog_sizes: tuple[tuple[Length, Length, Length], ...] = ()
    flange_anchor_ref: str | None = None
    anchors_per_flange: int = 0


class WellCoverRow(HausModel):
    """A sloped cover over the well: sheds rain, and (R310.4) must open from inside."""

    product_ref: str | None = None
    material_ref: str = "polycarbonate-solid"
    thickness: Length = inch(0.25)
    #: Rise per unit run, falling away from the wall to the rim.
    slope: float = 0.25
    releasable_from_inside: bool = True
    source: str | None = None


class WellLadderRow(HausModel):
    """A bolt-on ladder on the well's front wall, derived only for a well deeper than 44"
    (R310.2.3.1). Bar sizes are representative."""

    product_ref: str | None = None
    material_ref: str = "galvanized-steel"
    rung_width: Length = inch(12)  # clear between the rails
    rung_spacing: Length = inch(12)
    rung_diameter: Length = inch(0.75)
    rail_width: Length = inch(1.5)
    rail_thickness: Length = inch(0.25)
    #: Rung centre off the well wall.
    projection: Length = inch(3.5)
    source: str | None = None


@register_element
class WindowWellStandard(Element):
    """How the house builds an escape well. One per plan."""

    rows: tuple[WellConstructionRow, ...] = ()
    default: str = "segmental_block"
    rim_above_grade: Length = inch(3)
    #: The stone's top under the sill.
    floor_below_sill: Length = inch(4)
    #: Washed stone under the well floor.
    bed_depth: Length = inch(12)
    bed_material_ref: str = "capillary-break-stone"
    #: Rough-opening jamb to the inner liner face, each side.
    side_clearance: Length = inch(6)
    #: Plan width of the stone column a ``stone_to_footing_drain`` well drops to the footing.
    drain_column_width: Length = inch(12)
    cover: WellCoverRow | None = None
    ladder: WellLadderRow | None = None
    fabric_material_ref: str | None = None
    source: str | None = None

    def row(self, kind: str | None) -> WellConstructionRow | None:
        want = kind or self.default
        return next((r for r in self.rows if r.kind == want), None)


@register_element
class WindowWell(Element):
    """An areaway serving a below-grade emergency escape opening (R310.2.3).

    ``serves_opening`` names the Window it lets you climb out of; everything else is derived
    off the ``WindowWellStandard``.
    """

    serves_opening: str
    construction: str | None = None  # a row kind; None takes the standard's default
    projection: Length = inch(36)  # net clear, off the wall's finish face
    #: Net clear width; None derives RO + 2 x clearance, at least 36", up to the module.
    width: Length | None = None
    drain: Literal["stone_bed", "stone_to_footing_drain", "standpipe"] = "stone_bed"
    cover: bool = True


for _name, _obj in (("WellConstructionRow", WellConstructionRow),
                    ("WellCoverRow", WellCoverRow), ("WellLadderRow", WellLadderRow),
                    ("WindowWellStandard", WindowWellStandard), ("WindowWell", WindowWell)):
    register_constructor(_name, _obj)
