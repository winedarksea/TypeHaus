"""A below-grade escape opening's well, declared once and derived per window (decision #172).

The house authors intent: a ``WindowWell`` names the opening it serves and its drain. The
construction (block courses or a corrugated liner), the stone bed, cover and ladder come
off the one ``WindowWellStandard``; ``resolve/window_wells.py`` derives the geometry and
``checks/code/mn_residential/window_well.py`` grades it against R310.2.3 and R310.4.

A ``cast_concrete`` row makes the well a small sunken court (decision #191): walls poured
with the basement to the same top and footing, stone inside, and a tight slab over it
(``resolve/window_well_cast.py``, graded by ``structural.cast_well_wall``).
"""

from __future__ import annotations

from typing import Literal

from typehaus.model.assembly import ConcreteSpec
from typehaus.model.base import Element, HausModel
from typehaus.model.registry import register_constructor, register_element
from typehaus.quantities import Length, Point2D, inch


class CastWellSpec(HausModel):
    """A cast well's concrete, steel, footing and floor. Its walls run from the house wall's
    footing to the house wall's top, so neither elevation is authored."""

    concrete: ConcreteSpec
    footing_concrete: ConcreteSpec
    slab_concrete: ConcreteSpec
    vertical_bar: int
    vertical_spacing: Length
    #: ASTM A615 grade, ksi (the table's note c asks for 60).
    bar_grade_ksi: int = 60
    #: Soil face to the centre of the vertical bars.
    bar_centre_from_soil: Length
    #: Rows of ``horizontal_bar`` up the wall.
    horizontal_bar: int = 4
    horizontal_rows: int = 3
    footing_width: Length = inch(20)
    footing_depth: Length = inch(8)
    slab_thickness: Length = inch(4)
    #: The floor falls this fast away from the house wall. Zero is level.
    slab_fall_in_per_ft: float = 0.125
    #: ``(count, bar)`` over the window in the house wall, and at each side of it.
    lintel_bars: tuple[int, int] | None = None
    jamb_bars: tuple[int, int] | None = None
    #: A lintel bar past each jamb, and a horizontal bar round a corner or into the house wall.
    bar_lap: Length | None = None
    #: The lintel bars' height over the rough opening.
    lintel_cover: Length | None = None


class WellConstructionRow(HausModel):
    """One kind of well wall. Block fields apply to ``segmental_block``, steel to the liner,
    ``cast`` to ``cast_concrete``."""

    kind: Literal["segmental_block", "corrugated_steel", "cast_concrete"]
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
    cast: CastWellSpec | None = None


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


class WellNotch(HausModel):
    """A gap in a cast well's rim for a stair. ``side`` is the well wall it is cut in, in plan
    words (project north), the nearest one on a skew house wall; ``start``/``end`` are project x
    on a north or south wall, else y, read along that wall's inside face."""

    side: Literal["north", "south", "east", "west"]
    start: Length
    end: Length
    sill_elevation: Length


@register_element
class WindowWell(Element):
    """An areaway serving a below-grade emergency escape opening (R310.2.3).

    ``serves_opening`` names the Window it lets you climb out of; everything else is derived
    off the ``WindowWellStandard``.
    """

    serves_opening: str
    #: What the sheets call it; None takes a word from its construction.
    printed_name: str | None = None
    construction: str | None = None  # a row kind; None takes the standard's default
    projection: Length = inch(36)  # net clear, off the wall's finish face
    #: Net clear width; None derives RO + 2 x clearance, at least 36", up to the module.
    width: Length | None = None
    drain: Literal["stone_bed", "stone_to_footing_drain", "standpipe"] = "stone_bed"
    cover: bool = True
    # --- cast_concrete only ---
    #: Holes formed in the floor slab and filled with its stone, as plan rings.
    slab_openings: tuple[tuple[Point2D, ...], ...] = ()
    notch: WellNotch | None = None
    #: The Stair that climbs out, in place of a ladder (R310.2.3.1's "ladder or steps").
    steps_ref: str | None = None


for _name, _obj in (("WellConstructionRow", WellConstructionRow),
                    ("CastWellSpec", CastWellSpec), ("WellNotch", WellNotch),
                    ("WellCoverRow", WellCoverRow), ("WellLadderRow", WellLadderRow),
                    ("WindowWellStandard", WindowWellStandard), ("WindowWell", WindowWell)):
    register_constructor(_name, _obj)
