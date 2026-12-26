"""Optional user-supplied unit prices (``prices.toml``) → $ / $-range estimates.

Type:Haus ships **no** default prices — material cost is local, seasonal, and negotiated,
so any bundled number would be authoritative-looking fiction. If a house directory carries
a ``prices.toml`` (next to ``preferences.toml``), `haus takeoff` and `haus variants
compare` decorate their quantity output with dollar estimates; without the file both
commands behave exactly as before.

Format — every section is optional, and every value is either a single number (an exact
unit price) or an inline table ``{ low = ..., high = ... }`` (a $-range, e.g. quotes from
two yards). Full section-by-section grammar: ``docs/prices-toml-format.md``.

Unpriced rows are never silently dropped from a total: every estimate carries the list of
quantity rows it could not price, so a partial catalog reads as a partial estimate rather
than a low bid.

Nor are they silently *added*: what a sofa costs is not what the house costs. Sections in
``EXCLUDED_FROM_TOTAL`` are priced and reported like any other and then summed into
``excluded_total`` rather than ``total``, which is why there is a [furnishings] table with
the same keys as [placeables] — where the line falls between built-in and loose is the
owner's call, made by which table a type is written into, and no type may sit in both.
"""

from __future__ import annotations

import re
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date as Date
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from typehaus.pricing.price_sheets import PriceBook


PRICES_FILENAME = "prices.toml"

_SECTIONS = ("framing", "sheet_goods", "hardware", "concrete", "site", "solids", "floor_heat",
             "placeables",
             "floor_finishes", "envelope_layers", "wood_surfaces", "shelving", "openings",
             # Work surfaces by the square foot, keyed on material tag.
             "countertops",
             # Base and door casing by the LF, keyed on the trim item (→ interior_trim).
             "interior_trim",
             # Finish treads, winders and landings by the piece, keyed material:use.
             "stair_treads", "stair_kits",
             "footing_bedding",
             # The over-dig and wall drain columns by the yard; fabric by the SF.
             "excavation",
             # Escape wells and window bucks, keyed on the item (#172).
             "window_wells",
             "pipe_runs", "pipe_fittings", "ducts",
             # Duct elbows by the piece and duct wrap by the foot — the air-side mirrors of
             # pipe_fittings/pipe_insulation.
             "duct_fittings", "duct_insulation", "duct_parts", "duct_supports", "duct_sealing",
             "equipment_hangers", "sleeves", "conduit",
             # Raceway parts and device boxes by the piece (→ takeoff/raceways.py,
             # takeoff/device_boxes.py).
             "conduit_fittings", "electrical_boxes", "electrical_labels", "grounding",
             "grounding_conductors",
             # The three electrical tables the model resolves and nothing else prices:
             # branch-circuit wire by the foot, the PV array by the watt, and the low-voltage
             # raceways [conduit] deliberately excludes. Each replaces a lump sum — see
             # ``Prices.conductors``.
             "conductors", "solar_modules", "data_raceways",
             # Plumbing specialties: devices by the piece, their loose install kits, and
             # hot-line insulation by the foot.
             "plumbing_specialties", "install_parts", "pipe_insulation",
             # Self-regulating heater cable by the foot.
             "freeze_protection",
             "edge_trim", "roofing",
             # Metal Sales trim by part and stock length, with closures, sealant, fasteners.
             "cladding_trim", "wall_penetrations", "column_trim",
             # Rainscreen insect screens, panel-end strips and their pads, by the foot.
             "bug_screens",
             # Joist/beam tape by the foot. See ``Prices.member_protection``.
             "member_protection",
             # Firestop sealant by the foot of penetration. See ``Prices.fireblock_sealant``.
             "fireblock_sealant",
             "drywall_trims", "trim_paint",
             # Monolithic wall structure: concrete/masonry walls by the yard.
             "wall_structure",
             # Reinforcing steel by the POUND, which is how it is bought and billed. Keyed
             # on the bar designation and qualified by coating, so `#5:hdg-a767` falls back
             # to `#5` for a house that has not told the two apart. See
             # ``REBAR_INCLUSIVE_SECTIONS`` — a $/cy rate that still claims to contain its
             # own rebar, next to a non-empty reinforcement table, is a hard error.
             "reinforcement",
             # Structural WOOD solids by the yard. See ``Prices.timber``.
             "timber",
             # Rolled STEEL members by the lineal foot of a named AISC section — the third
             # half, and the one a volume rate cannot buy. See ``Prices.steel_members``.
             "steel_members",
             # Sheet-metal families the yard is the wrong unit for: guards and gutter/leader
             # runs by the foot.
             "railings", "drainage",
             # Pre-framing construction-rule returns, by the lineal foot.
             "construction_returns",
             # The sill seal under those plates, by the lineal foot, keyed on the product the
             # resolver picked. See ``Prices.sill_gaskets``.
             "sill_gaskets",
             # Cove/LED run stock: channel and tape by the foot, end caps and corner
             # connectors by the piece. See ``Prices.light_run_materials``.
             "light_run_materials",
             # Loose furnishings — priced, reported, and deliberately *not* summed into the
             # construction total. See ``EXCLUDED_FROM_TOTAL``.
             "furnishings",
             # Lump sums the model cannot resolve. The only section with no BOM table behind
             # it: ``estimate_costs`` synthesises one row per authored key, at quantity 1. See
             # ``Prices.allowances``.
             "allowances",
             # Plants each, keyed on the plant type.
             "planting")


def _dollars(value: float) -> str:
    return f"-${abs(value):,.2f}" if value < 0 else f"${value:,.2f}"


@dataclass(frozen=True)
class PriceRange:
    """An exact price is a range whose ends coincide; arithmetic keeps ends sorted."""

    low: float
    high: float

    @property
    def is_exact(self) -> bool:
        return abs(self.high - self.low) < 1e-9

    def times(self, quantity: float) -> PriceRange:
        ends = sorted((self.low * quantity, self.high * quantity))
        return PriceRange(ends[0], ends[1])

    def plus(self, other: PriceRange) -> PriceRange:
        return PriceRange(self.low + other.low, self.high + other.high)

    def fmt(self, signed: bool = False) -> str:
        prefix = "+" if signed and self.low >= 0 else ""
        if self.is_exact:
            return prefix + _dollars(self.low)
        return f"{prefix}{_dollars(self.low)} – {_dollars(self.high)}"

    def as_dict(self) -> dict[str, float]:
        return {"low": round(self.low, 2), "high": round(self.high, 2)}


ZERO = PriceRange(0.0, 0.0)

#: What a unit price *includes*. Without this a consumer cannot tell a homeowner's material
#: budget from a contractor's installed number, and sales tax (material only, in MN) has
#: nothing to apply itself to.
MATERIAL, LABOUR, INSTALLED = "material", "labour", "installed"
BASES = (MATERIAL, LABOUR, INSTALLED)

#: Units a price row may name *instead of* its section's default, and the BOM field each one
#: reads. Section -> {unit label: BOM field}.
#:
#: The problem this solves: a section joins the BOM on ONE quantity field, chosen for the
#: section as a whole, and for two of them that field is a volume. ``structural_solids`` bills
#: cubic yards because most of what it holds is a pour — but it also holds a sump (one object),
#: a run of drain tile (a length), three foam thermal breaks (three objects) and eighteen bug
#: screens. Pricing those by the yard is not merely awkward, it is *unauditable*: the bug-screen
#: rows are 18 screens against 0.04 cy, so the multiplier is 6,000 and a 25-cent error in the
#: real per-screen price moves the printed $/cy by $1,500. The line total can be right while the
#: rate is a number no estimator, and no future reader, can sanity-check.
#:
#: Splitting the solid taxonomy to fix that is not available: ``ResolvedSolid.category`` is read
#: by a dozen checks and printed in the 3D Inspector, so it is a *label*, not a price axis (the
#: same constraint that produced :data:`~typehaus.pricing.prices.QUALIFIED_KEY_FIELD`). So the price
#: row names its own unit instead, and the engine reads a different field of the same row.
#:
#: Only fields the BOM row already carries are offered — this converts nothing and derives
#: nothing. A unit a section does not list is a hard load-time error, because the alternative is
#: pricing 3.13 cubic yards at a per-foot rate and printing the answer with a dollar sign.
ALTERNATE_UNITS: dict[str, dict[str, str]] = {
    "planting": {"LF": "quantity"},
    # ``structural_solids``: every row carries all four, so any of them is honest.
    **{section: {"ea": "count", "SF": "plan_area_sqft", "cuft": "volume_cuft"}
       for section in ("concrete", "timber", "site", "solids")},
    # A fabricated piece — a welded saddle, a drilled angle — is bought as one part, not by
    # the foot of stock. The default stays LF, which is how mill lengths are quoted.
    "steel_members": {"ea": "count"},
    "cladding_trim": {"ea": "count", "LF": "length_ft"},
    "wall_penetrations": {"LF": "length_ft", "SF": "area_sf"},
    "column_trim": {"LF": "length_ft"},
    # A retaining wall and a brick veneer are sold by the square foot of FACE, and neither is
    # ready-mix; ``net_area_sqft`` is the face the takeoff already measured.
    "wall_structure": {"SF": "net_area_sqft", "ea": "count"},
    # A downspout is quoted per DROP, not per foot of leader — ``count`` is the drop count.
    "drainage": {"ea": "count", "cy": "aggregate_cubic_yards"},
    # The one table whose rows are honestly in TWO units: channel and tape are stock bought
    # by the foot, an end cap and a corner connector are pieces. Both read the SAME
    # ``quantity`` field — the takeoff already wrote each row in its own unit — so this maps
    # a printed LABEL, not a conversion. A piece row must say ``unit = "EA"`` or it prints
    # (and reads) as feet.
    "light_run_materials": {"EA": "quantity"},
    "roofing": {"LF": "quantity", "EA": "quantity"},
    "excavation": {"SF": "quantity"},
    "window_wells": {"cy": "quantity", "SF": "quantity", "LF": "quantity"},
    # Rod and strut are stock by the foot; a lag is a piece.
    "equipment_hangers": {"LF": "length_ft"},
}


@dataclass(frozen=True)
class PriceSource:
    """Where one price came from: a row of a dated sheet (``pricing/price_sheets.py``)."""

    sheet: str
    #: The file as the house names it, e.g. ``prices/2026-08-20-lumber.toml``.
    file: str
    #: ``retail | list | guide | quote | paid | guess``; ``None`` on a ``prices.toml`` row.
    kind: str | None = None
    seller: str | None = None
    date: Date | None = None
    place: str | None = None
    url: str | None = None
    valid_until: Date | None = None
    ref: str | None = None
    tax_included: bool | None = None
    note: str | None = None
    #: "material" / "labour" when the row's two halves came from different places.
    part: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {name: value.isoformat() if isinstance(value, Date) else value
                for name, value in vars(self).items() if value is not None}


@dataclass(frozen=True)
class UnitPrice(PriceRange):
    """A unit price that knows what it includes.

    Subclasses :class:`PriceRange` rather than wrapping it so every existing consumer —
    ``.times()``, ``.plus()``, ``.fmt()``, ``.as_dict()``, ``prices.framing["2x6"].low`` —
    keeps working untouched; the basis simply rides alongside.

    ``material``/``labour`` are set only when the file declares a real split. An
    ``INSTALLED`` row without one is *merged*, and the estimate reports it as merged rather
    than inventing a percentage: a made-up split is worse than an admitted one, because it
    reads exactly like a real one.
    """

    basis: str = MATERIAL
    material: PriceRange | None = None
    labour: PriceRange | None = None
    #: The unit this rate is *per*, when the row overrides its section's default — a key of
    #: :data:`ALTERNATE_UNITS` for the section. ``None`` means the section's own unit.
    unit: str | None = None
    #: An ``[allowances]`` row's QUANTITY SOURCE, and the only place in the file where a rate
    #: is joined to something without a BOM plan behind it. ``None`` — every row in every
    #: other section, and every undriven allowance — means: quantity 1, unit "ls", the number
    #: written is the line total.
    #:
    #: A driver turns a lump sum into rate x model quantity WITHOUT moving it out of
    #: [allowances]. That matters because the two facts an allowance carries are separable:
    #: "nobody has quoted this scope" (still true, so it stays an allowance with an allowance's
    #: range and an allowance's cost code) and "the model cannot measure it" (no longer true).
    #: Grammar and resolution live in :func:`typehaus.pricing.prices._resolve_driver`.
    driver: str | None = None
    #: Where the number came from; empty for a house that keeps no price sheets.
    sources: tuple[PriceSource, ...] = ()

    @property
    def is_split(self) -> bool:
        return self.material is not None and self.labour is not None


@dataclass(frozen=True)
class Prices:
    """The parsed ``prices.toml``: per-section unit prices, each an exact $ or a $-range."""

    path: Path
    #: Rows this house KEEPS on purpose although the BOM visits none of them —
    #: ``"section:key"`` (or a bare ``"section"``) -> the reason, in the author's words.
    #:
    #: The house convention is that a retired product keeps its row: ``glazed-green-brick``,
    #: ``EXT_2X6_SWINBURNE``, the 26 ga cladding rows, a dozen catalog-only window types. A
    #: revert is then a one-line change instead of a price nobody can find again. But that
    #: makes "no BOM row visits this key" useless as a lint on its own — catlin has ~90 such
    #: keys — so this is the opt-out that turns the noise into a report. Anything NOT listed
    #: here and NOT visited is a row that quietly prices nothing, which is the case worth
    #: seeing: a renamed key, a deleted element, a typo.
    retired: Mapping[str, str] = field(default_factory=dict)
    framing: Mapping[str, PriceRange] = field(default_factory=dict)
    sheet_goods: Mapping[str, PriceRange] = field(default_factory=dict)
    hardware: Mapping[str, PriceRange] = field(default_factory=dict)
    # ``structural_solids`` by the cubic yard, keyed on solid CATEGORY and optionally
    # qualified by assembly (``"slab:SLAB_FLOOR"``). Each row prices in exactly one of
    # [concrete] / [timber] / [site] / [solids] — ``takeoff/solid_sections``.
    concrete: Mapping[str, PriceRange] = field(default_factory=dict)
    # Stormwater, planting and aggregate solids: drain tile, drywells, rain-garden media,
    # planting soil, a crushed-stone footing.
    site: Mapping[str, PriceRange] = field(default_factory=dict)
    # Every other solid: glazing, elm and painted posts, an aluminium stand, a composite
    # deck, soffits, bug screens. A row with a material prices only by QUALIFIED key.
    solids: Mapping[str, PriceRange] = field(default_factory=dict)
    floor_heat: Mapping[str, PriceRange] = field(default_factory=dict)
    placeables: Mapping[str, PriceRange] = field(default_factory=dict)
    # An unpriced section is invisible in `haus variants compare`, so every billable family
    # gets a table here even where no house supplies prices yet.
    floor_finishes: Mapping[str, PriceRange] = field(default_factory=dict)
    envelope_layers: Mapping[str, PriceRange] = field(default_factory=dict)
    # Species wood, keyed on material tag. Mind the mirrors: rows flagged ``also_in_*`` are
    # billed primarily in envelope_layers / floor_finishes / structural_solids — price a
    # material here OR there, not in both tables.
    wood_surfaces: Mapping[str, PriceRange] = field(default_factory=dict)
    # Separately purchased shelf boards/panels, by material on ordered face area.  Shelves
    # included with their cabinet never enter this table; custom-milled shelves are a view.
    shelving: Mapping[str, PriceRange] = field(default_factory=dict)
    # Countertops by the square foot, keyed on material tag. Fabricated-and-installed rates:
    # a slab yard quotes the finished top, so the slab yield loss is inside the rate and the
    # takeoff applies no waste on top of it (→ takeoff/countertops.py).
    countertops: Mapping[str, PriceRange] = field(default_factory=dict)
    # Base and casing by the LF, keyed on ``item``: the stock tag for a board, ``tile-base``
    # / ``flash-cove`` for a base the floor trade makes. Owner-milled stock is labour only.
    interior_trim: Mapping[str, PriceRange] = field(default_factory=dict)
    # Stair finish pieces (→ takeoff/stairs.stair_tread_takeoff), keyed ``material:use``.
    # An owner-milled piece is labour only; its stock is the ``haus millwork`` cut list.
    stair_treads: Mapping[str, PriceRange] = field(default_factory=dict)
    stair_kits: Mapping[str, PriceRange] = field(default_factory=dict)
    openings: Mapping[str, PriceRange] = field(default_factory=dict)
    footing_bedding: Mapping[str, PriceRange] = field(default_factory=dict)
    #: ``[excavation]`` — the over-dig by ``item`` (cut, haul-off, backfill, cap,
    #: drain-column-stone in cy; drain-column-geotextile with ``unit = "SF"``).
    excavation: Mapping[str, PriceRange] = field(default_factory=dict)
    pipe_runs: Mapping[str, PriceRange] = field(default_factory=dict)
    # Fittings by the piece, keyed as they are ordered: "elbow-90-4in", "wye-4x2in". Material
    # only by design — a fitting is a part you buy, and the labour of making it up is inside
    # the run's own installed $/LF.
    pipe_fittings: Mapping[str, PriceRange] = field(default_factory=dict)
    ducts: Mapping[str, PriceRange] = field(default_factory=dict)
    # Duct elbows by the piece and duct wrap by the foot, the air-side mirrors of
    # ``pipe_fittings`` and ``pipe_insulation`` above.
    duct_fittings: Mapping[str, PriceRange] = field(default_factory=dict)
    duct_insulation: Mapping[str, PriceRange] = field(default_factory=dict)
    # Parts by the piece (product tag, or ``kind-size[-branch]`` when shop-made), hangers and
    # sealant by product (#114).
    duct_parts: Mapping[str, PriceRange] = field(default_factory=dict)
    duct_supports: Mapping[str, PriceRange] = field(default_factory=dict)
    duct_sealing: Mapping[str, PriceRange] = field(default_factory=dict)
    # A hung machine's trapeze by product: lags each, rod and strut by the foot.
    equipment_hangers: Mapping[str, PriceRange] = field(default_factory=dict)
    sleeves: Mapping[str, PriceRange] = field(default_factory=dict)
    # $/LF keyed on size: a bare size ("0.75") is EMT, anything else names its material
    # ("ENT 0.5", "PVC 1").
    conduit: Mapping[str, PriceRange] = field(default_factory=dict)
    # Raceway parts each, keyed "<kind> <MATERIAL> <size>" ("strap EMT 0.75"). An elbow row
    # priced at zero says the house's bends are field bends.
    conduit_fittings: Mapping[str, PriceRange] = field(default_factory=dict)
    # Device boxes and their covers/rings each, keyed on the Product tag.
    electrical_boxes: Mapping[str, PriceRange] = field(default_factory=dict)
    # NEC labels and plaques each, keyed on the NEC row ("690.31(D)(2)").
    electrical_labels: Mapping[str, PriceRange] = field(default_factory=dict)
    # Grounding hardware each, keyed on the Product tag; bonds $/LF keyed "<size> <material>"
    # ("6 copper", "1/0 aluminum"). The IBT and SPDs price in [placeables] as ED-T-* types.
    grounding: Mapping[str, PriceRange] = field(default_factory=dict)
    grounding_conductors: Mapping[str, PriceRange] = field(default_factory=dict)
    # Branch-circuit conductors by the lineal foot, keyed on ``poles`` — "1" for a 120 V
    # circuit (3 conductors: hot, neutral, ground), "2" for a 240 V one (4, or 3 where it
    # carries no neutral, ``model/circuit_neutral``). The route is
    # [conduit] and this is the wire in it. Mind the mirror: the two are separate purchases
    # at separate rates, and neither includes the other.
    conductors: Mapping[str, PriceRange] = field(default_factory=dict)
    # The PV array by the WATT, keyed on the module product. Solar is the one trade that
    # quotes in $/W rather than $/each, and the model carries the watts, so this is the
    # closest a modelled quantity ever gets to how the trade actually prices. Reads
    # ``solar_modules``, the list view of ``solar["by_product"]``. The inverter, battery and
    # PV junction box stay in [placeables]; this is modules, racking and rapid shutdown.
    solar_modules: Mapping[str, PriceRange] = field(default_factory=dict)
    # Low-voltage raceway by the lineal foot, keyed on ``service`` — "data" or "spare". Its
    # own table rather than more rows in [conduit]: ``data_raceway_takeoff`` deliberately
    # excludes these from the power raceway table, and the two tag families
    # (``CD-*-DATA-*`` / ``CD-*-SPARE-*`` against the power ``CD-B-KITCHEN``-style tags) are
    # disjoint, so pricing here bills each run exactly once.
    data_raceways: Mapping[str, PriceRange] = field(default_factory=dict)
    # Plumbing specialties. Keyed on the accessory *kind* / part name / spec rather than a
    # model number: a price list is written before the model is chosen.
    plumbing_specialties: Mapping[str, PriceRange] = field(default_factory=dict)
    install_parts: Mapping[str, PriceRange] = field(default_factory=dict)
    pipe_insulation: Mapping[str, PriceRange] = field(default_factory=dict)
    # Self-regulating heater cable by the lineal foot, keyed on the spec string the run names
    # in ``PipeRun.freeze_protection``. Deliberately its own table rather than more rows in
    # [pipe_insulation]: cable and lagging are two purchases by two trades, they go on the
    # SAME run one over the other, and a single table keyed on one spec field could only ever
    # hold whichever was written last.
    freeze_protection: Mapping[str, PriceRange] = field(default_factory=dict)
    # Edge trim by the lineal foot, keyed on the row category — fascia, soffit,
    # drip_flashing, edge_cladding, corner_trim, ridge_cap ...
    edge_trim: Mapping[str, PriceRange] = field(default_factory=dict)
    # Ice barrier (SF), starter strip and ridge vent (LF), nails (EA), keyed on the item.
    roofing: Mapping[str, PriceRange] = field(default_factory=dict)
    # Cladding and roof-edge trim keyed on the catalog part number (or the custom profile
    # name): `ea` prices a stock piece, supply fastener or cleat; `LF` a custom cut,
    # closure, tape or sealant bead.
    cladding_trim: Mapping[str, PriceRange] = field(default_factory=dict)
    wall_penetrations: Mapping[str, PriceRange] = field(default_factory=dict)
    window_wells: Mapping[str, PriceRange] = field(default_factory=dict)
    column_trim: Mapping[str, PriceRange] = field(default_factory=dict)
    bug_screens: Mapping[str, PriceRange] = field(default_factory=dict)
    # Self-adhered framing-top membrane by the lineal foot, keyed on the catalog material tag
    # the deck or beam names in ``top_protection``. Priced per foot of MEMBER, not per foot of
    # roll: the tape width comes off the member's own cross-section and rides on the BOM row,
    # so a beam that gains a ply orders wider tape rather than silently under-covering. A
    # 3-ply 2x12 is 4 1/2" across; the common 3 1/8" roll is not enough, and that is a real
    # ordering mistake this row exists to prevent.
    member_protection: Mapping[str, PriceRange] = field(default_factory=dict)
    # Firestop sealant by the lineal foot of fireblock penetration, keyed on material tag.
    fireblock_sealant: Mapping[str, PriceRange] = field(default_factory=dict)
    # Drywall beads and LED shadow-gap beads by the LF, keyed on material (#103).
    drywall_trims: Mapping[str, PriceRange] = field(default_factory=dict)
    # Painted base and casing by the LF, keyed on the paint material, ``:kind`` (#113).
    trim_paint: Mapping[str, PriceRange] = field(default_factory=dict)
    # Monolithic wall structure, keyed on the *assembly* tag rather than the material: a
    # placed yard of SUNKEN_GARDEN_WALL and a yard of BASEMENT_10 are both "concrete"
    # and are not the same price. Priced by the cubic yard; the rows also carry
    # net_area_sqft, so a face-priced second plan entry can be added later — but price each
    # assembly in one table only.
    wall_structure: Mapping[str, PriceRange] = field(default_factory=dict)
    #: ``[reinforcement]`` — $/lb by bar designation, qualified by coating. Hot-dip
    #: galvanized runs roughly +$0.30/lb over black bar, and if the two do not price
    #: separately the whole point of specifying it is invisible in the estimate.
    reinforcement: Mapping[str, PriceRange] = field(default_factory=dict)
    # Structural WOOD solids by the cubic yard, keyed like [concrete] (``"beam:BEAM_LVL"``):
    # the rows whose material is an engineered or treated lumber.
    #
    # A yard is an odd unit for lumber and it is the honest one here: ``structural_solids``
    # measures volume, and these members bill NOWHERE else — the framing takeoff reads
    # walls, floors and roofs, not free-standing Beam/Post elements. Where a house would
    # rather quote by the foot, ``ALTERNATE_UNITS["timber"]`` offers the same row's
    # ``count`` and ``plan_area_sqft``; converting a yard to a foot is the house's business,
    # not the engine's.
    timber: Mapping[str, PriceRange] = field(default_factory=dict)
    #: ``[steel_members]`` — rolled steel by the LINEAL FOOT, keyed on the member's own
    #: ``size`` string (the AISC section, e.g. ``"L3.5x3.5x0.25"``). ``ea`` is available for
    #: a shop-fabricated piece bought as one part.
    #:
    #: Its own table because neither $/cy rate fits: [concrete] would bill a steel angle at
    #: a ready-mix rate, [timber] refuses it on material, and in practice a lintel simply
    #: billed $0 — which is a silent under-estimate, not a visible gap. Steel is bought by
    #: the foot of a NAMED SECTION: an L3-1/2x3-1/2x1/4 and an L3-1/2x3-1/2x3/8 share a
    #: bounding box and are different purchases, so the section string is the only honest
    #: key. ``takeoff/steel.py`` excludes these members from ``structural_solids``, so a
    #: house that prices them here cannot also price them there.
    steel_members: Mapping[str, PriceRange] = field(default_factory=dict)
    # Guards by the lineal foot of guard line, keyed on the railing product type. A count
    # cannot price a railing: a 6-ft balcony guard and a 20-ft stair guard are both "1".
    railings: Mapping[str, PriceRange] = field(default_factory=dict)
    # Gutters and leaders by the foot, keyed on the drainage row category. Mind the mirror:
    # these runs also surface in ``structural_solids`` as a fraction of a cubic yard of sheet
    # metal — price them here, and leave `gutter`/`downspout` blank in [site]. The
    # drywell rows carry length 0 and bill their aggregate there instead.
    drainage: Mapping[str, PriceRange] = field(default_factory=dict)
    # Construction-rule returns by the lineal foot, keyed on the row's ``takeoff_category`` —
    # "pt-sill-plate", "rim-spray-foam", "sauna-liner-return", ...
    #
    # Price a return here only where it is a *separate purchase* — most returns are a *lap*
    # of material some other table already bought (the sauna liner turning a corner is more
    # of the polyiso already in [envelope_layers]) — and leave the pure laps blank rather
    # than billing the same material twice. Mind the same mirror the drainage note describes.
    construction_returns: Mapping[str, PriceRange] = field(default_factory=dict)
    # Sill seal by the lineal foot, keyed on ``gasket_product`` — ``sill-seal-foam`` or
    # ``sill-seal-peel-stick``. Its own table rather than a component of ``pt-sill-plate``:
    # the plate rate above is a *delta* over the SPF board ``[framing]`` already bills, the
    # gasket is a separate purchase at a separate rate, and rolling it into the delta would
    # make the two impossible to move independently — envelope walls and interior walls can
    # carry different gasket products.
    sill_gaskets: Mapping[str, PriceRange] = field(default_factory=dict)
    # Loose furnishings, keyed on the same catalog type tag as [placeables] and read against
    # the same BOM rows. A sofa is not a construction cost, and rolling one into the build
    # number makes the build number wrong in both directions — it is too high to bid against
    # and too volatile to track. Split rather than dropped: the estimate still prices and
    # reports it, beside the total instead of inside it. ``load_prices`` rejects a type
    # priced in both tables.
    # Cove/LED run order stock, keyed on the ``item`` the takeoff writes — "channel",
    # "tape", "end_cap", "corner_connector" — and qualified by the luminaire TYPE
    # (``channel:ED-T-LT-LINEAR-EXT``), because a damp-location exterior extrusion and a
    # sauna-rated silicone tape are not the 24V cove rate. Channel and tape price per LF,
    # caps and connectors per EA with ``unit = "EA"`` (see ``ALTERNATE_UNITS``).
    #
    # Its own table and NOT a [placeables] row: a LightRun is not a placeable, and the BOM
    # keys these on the item rather than the type, so a per-type row under [placeables]
    # would match nothing and bill $0 in silence.
    light_run_materials: Mapping[str, PriceRange] = field(default_factory=dict)
    furnishings: Mapping[str, PriceRange] = field(default_factory=dict)
    # Lump sums, keyed on a slug the house invents. THE ONE SECTION WITH NO QUANTITY BEHIND
    # IT — every other table is a $/unit rate joined to a BOM row the model resolved, and
    # this one is a flat dollar figure for scope the model does not resolve at all:
    # excavation, the utility connections, permits, the general contractor.
    #
    # This is not a hole in decision #28, it is the decision working. The engine still ships
    # no numbers; the *house* says what its site work costs, in its own file, the same way it
    # says what a yard of concrete costs. What changes is only that an allowance has no
    # quantity to multiply, so ``estimate_costs`` synthesises a row at count 1 and the value
    # written here is the line total. Unit is "ls" (lump sum) in every output.
    #
    # Mind the boundary this table makes easy to blur: an allowance must be scope NO OTHER
    # SECTION PRICES. Writing "roofing" here while [envelope_layers] prices standing-seam
    # double-counts the roof, and nothing in the loader can catch it — the BOM join that
    # protects every other table from a mirror does not exist here. Keep each key to
    # something the model provably cannot see, and say in a comment why it cannot.
    allowances: Mapping[str, PriceRange] = field(default_factory=dict)
    #: Plants each by type tag, set and mulched-in; trellis posts and wire by their own item.
    planting: Mapping[str, PriceRange] = field(default_factory=dict)

    # --- what the numbers above include, and what to do with them ------------------------
    #: Section -> "material" | "labour" | "installed". Always complete over ``_SECTIONS``.
    basis: Mapping[str, str] = field(default_factory=dict)
    #: False when the file declares no ``[basis]`` at all, so a reader can tell "this house
    #: says its prices are material" from "nobody has said". Never guessed at silently.
    basis_declared: bool = False
    #: The provenance sentence for each section's basis.
    basis_notes: Mapping[str, str] = field(default_factory=dict)
    #: ``[codes]`` — a builder's own NAHB numbers, keyed "section" or "section:key" (#28).
    codes: Mapping[str, str] = field(default_factory=dict)
    #: ``[categories]`` — the Estimate page's sub-trade group, keyed like ``codes``.
    categories: Mapping[str, str] = field(default_factory=dict)
    adjustments: Adjustments = field(default_factory=lambda: Adjustments())
    #: The sheets behind these prices; ``None`` when ``prices.toml`` is the whole story.
    book: PriceBook | None = None

    def basis_for(self, section: str, key: str) -> str:
        """The basis a specific row is on: its own override, else its section's."""
        price = getattr(self, section, {}).get(key)
        return getattr(price, "basis", None) or self.basis.get(section, MATERIAL)


_VALUE_SHAPES = (
    '   "2x6"  = 1.10                                       # exact, section-default basis\n'
    '   "2x6"  = { low = 1.10, high = 1.40 }                 # a range, section-default basis\n'
    '   "2x10" = { low = 2.8, high = 3.4, basis = "installed" }   # a real merged quote\n'
    '   "LVL"  = { material = { low = 7, high = 9 }, labour = { low = 3, high = 5 } }\n'
    '   "sump" = { low = 900, high = 2200, unit = "ea" }     # priced per object, not per yard\n'
    '   "finish-door-hardware" = { low = 60, high = 220, unit = "ea",\n'
    '                              driver = "openings.count[kind=door]" }  # [allowances] only'
)


def _unit(section: str, key: str, raw: object, path: Path, driven: bool = False) -> str:
    """Validate a row's ``unit =`` override against :data:`ALTERNATE_UNITS`.

    ``driven`` — a :data:`DRIVER_SECTION` row that named a ``driver =`` — takes the unit as a
    free LABEL instead. The two mean different things: everywhere else a unit *selects* which
    BOM field the rate multiplies, and there is exactly one right answer per section, so an
    unoffered unit is a hard error. A driven allowance has already chosen its field, in the
    driver; the unit only says what to print beside the quantity, and "SF" or "ea" or "drop"
    are all equally honest there.
    """
    if driven:
        label = str(raw).strip()
        if not label or len(label) > 12 or any(c.isspace() for c in label):
            raise ValueError(f"{path}: [{section}] {key!r} sets unit = {raw!r}; a driven "
                             f"allowance's unit is a short printed LABEL (\"SF\", \"ea\", "
                             f"\"LF\"), not a phrase")
        return label
    offered = ALTERNATE_UNITS.get(section) or {}
    unit = str(raw)
    if unit not in offered:
        if not offered:
            raise ValueError(
                f"{path}: [{section}] {key!r} sets unit = {unit!r}, but [{section}] prices "
                f"every row on its section unit and offers no alternatives. Only "
                f"{sorted(ALTERNATE_UNITS)} do.")
        raise ValueError(
            f"{path}: [{section}] {key!r} sets unit = {unit!r}; [{section}] offers "
            f"{sorted(offered)}. A unit is only offered where the BOM row already carries "
            f"the field — nothing here converts or derives a quantity.")
    return unit


#: The one section a ``driver =`` may appear in. Every other section already has a BOM join
#: authored in :data:`~typehaus.pricing.prices.ESTIMATE_PLANS` — a second, per-row quantity source
#: there would silently override it, and two ways to reach the same quantity is one too many.
DRIVER_SECTION = "allowances"

#: ``"<bom_table>.<field>"`` with an optional ``[<field>=<value>,...]`` equality filter.
#:
#: Filters are comma-separated and ANDed. One was not enough for the rows this mechanism
#: exists to convert: ``envelope_layers`` reports a layer, not a plane, so "the roof" is
#: ``[scope=roof,function=cladding]`` and ``[scope=roof]`` alone sums nine stacked layers
#: into 12,464 SF of a 2,209 SF roof — a driver that looks right and is 5.6x wrong. A value
#: may therefore not contain a comma (none of the BOM's own do; they are tags and slugs).
_DRIVER_GRAMMAR = re.compile(
    r"^(?P<table>[A-Za-z_][A-Za-z0-9_]*)"
    r"\.(?P<field>[A-Za-z_][A-Za-z0-9_]*)"
    r"(?:\[(?P<filters>[A-Za-z_][A-Za-z0-9_]*!?=[^,\]]*"
    r"(?:,[A-Za-z_][A-Za-z0-9_]*!?=[^,\]]*)*)\])?$")

_DRIVER_SHAPES = (
    '   driver = "envelope_layers.net_area_sqft[material=standing-seam]"\n'
    '   driver = "envelope_layers.net_area_sqft[scope=roof,function=cladding]"\n'
    '   driver = "openings.count[kind=door]"\n'
    '   driver = "openings.count[kind=door,operation!=pocket]"  # != excludes\n'
    '   driver = "panel_schedule.rows"            # `rows` counts rows: a table with no count\n'
    '   driver = "space_summary.gross_sf"         # the two addressable scalars')


def _driver(section: str, key: str, raw: object, path: Path) -> str:
    """Validate a ``driver =``'s SHAPE. Whether it resolves is the BOM's business.

    Split deliberately: this file never sees a bill of materials, so "is ``openings`` a real
    table" is a question it cannot answer and must not pretend to. What it can answer — is
    this section allowed a driver at all, and is the string even a driver — it answers here,
    at load, where the error can name the file and the key.
    """
    if section != DRIVER_SECTION:
        raise ValueError(
            f"{path}: [{section}] {key!r} sets a driver, but only [{DRIVER_SECTION}] may. "
            f"Every other section already joins the BOM through ESTIMATE_PLANS, and a "
            f"per-row second quantity source would silently shadow it.")
    spec = str(raw)
    if not _DRIVER_GRAMMAR.match(spec):
        raise ValueError(
            f"{path}: [{section}] {key!r} has driver {spec!r}, which is not "
            f"\"<bom_table>.<field>\" with optional [<field>=<value>] / [<field>!=<value>] "
            f"filters. "
            f"For example:\n{_DRIVER_SHAPES}")
    return spec


def _range(section: str, key: str, raw: object, path: Path, what: str = "") -> PriceRange:
    label = f"[{section}] {key!r}{what}"
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        value = float(raw)
        if value < 0:
            raise ValueError(f"{path}: {label} is negative")
        return PriceRange(value, value)
    if isinstance(raw, dict) and set(raw) == {"low", "high"}:
        low, high = float(raw["low"]), float(raw["high"])
        if low < 0 or high < low:
            raise ValueError(f"{path}: {label} needs 0 <= low <= high")
        return PriceRange(low, high)
    raise ValueError(f"{path}: {label} must be a number or {{ low, high }} table")


def _price(section: str, key: str, raw: object, path: Path,
           default_basis: str = MATERIAL) -> UnitPrice:
    """One price-table value, in any of the four accepted shapes.

    A bare number or ``{low, high}`` picks up its section's declared basis. The other two
    shapes are a ``basis =`` override and an explicit ``material``/``labour`` split.
    """
    unit: str | None = None
    driver: str | None = None
    if isinstance(raw, dict) and "driver" in raw:
        # Stripped first, and for the same reason `unit` is: a driver says where the QUANTITY
        # comes from and says nothing about the shape of the RATE, so it has to compose with
        # a bare number, a range and a split alike rather than being a shape of its own.
        driver = _driver(section, key, raw["driver"], path)
        raw = {k: v for k, v in raw.items() if k != "driver"}
    if isinstance(raw, dict) and "unit" in raw:
        # Stripped before every other shape check, so `unit` composes with all of them rather
        # than being a fifth shape of its own.
        unit = _unit(section, key, raw["unit"], path, driven=driver is not None)
        raw = {k: v for k, v in raw.items() if k != "unit"}
    if isinstance(raw, dict) and ("material" in raw or "labour" in raw):
        missing = {"material", "labour"} - set(raw)
        extra = set(raw) - {"material", "labour"}
        if missing or extra:
            raise ValueError(
                f"{path}: [{section}] {key!r} is a split price and needs exactly "
                f"`material` and `labour`; accepted shapes are:\n{_VALUE_SHAPES}")
        material = _range(section, key, raw["material"], path, " material")
        labour = _range(section, key, raw["labour"], path, " labour")
        merged = material.plus(labour)
        return UnitPrice(merged.low, merged.high, INSTALLED, material, labour, unit, driver)
    basis = default_basis
    if isinstance(raw, dict) and "basis" in raw:
        basis = str(raw["basis"])
        if basis not in BASES:
            raise ValueError(f"{path}: [{section}] {key!r} has basis {basis!r}; "
                             f"expected one of {list(BASES)}")
        raw = {k: v for k, v in raw.items() if k != "basis"}
    if isinstance(raw, dict) and set(raw) - {"low", "high"}:
        raise ValueError(f"{path}: [{section}] {key!r} has unexpected key(s) "
                         f"{sorted(set(raw) - {'low', 'high'})}; accepted shapes are:\n"
                         f"{_VALUE_SHAPES}")
    value = _range(section, key, raw, path)
    return UnitPrice(value.low, value.high, basis, None, None, unit, driver)


#: Tables that are *not* price sections: they describe the file rather than price a row.
#: Split out so an unknown-section error still names real typos.
_META_SECTIONS = ("basis", "basis_notes", "waste", "contingency", "markup", "tax",
                  "tax_included", "codes", "categories", "rebar_inclusive", "retired",
                  "book", "pins")

#: The $/cy sections whose rate has historically CONTAINED its own reinforcing steel.
#: Keyed to what the money is, because "your rate includes rebar" is useless without
#: "and here is roughly how much of it".
REBAR_INCLUSIVE_SECTIONS = {
    "concrete": "cast concrete by the yard (footings, slabs, pads, piers)",
    "wall_structure": "monolithic wall structure by the yard",
}


@dataclass(frozen=True)
class Adjustments:
    """The four multipliers that turn a net subtotal into a bid number.

    Deliberately four separate stages rather than one blended factor: waste is a *quantity*
    fact, contingency is an *unknowns* fact, markup is the builder's business, and tax is the
    state's. Blending them makes every one unauditable, and which of the four is included is
    the first question anyone asks about an estimate.
    """

    #: Section -> rate, plus ``"section:key"`` per-key overrides.
    waste: Mapping[str, float] = field(default_factory=dict)
    contingency: float = 0.0
    overhead: float = 0.0
    profit: float = 0.0
    #: Applied to the material portion only — which is the whole reason ``[basis]`` exists.
    material_tax_rate: float = 0.0
    #: ``"section"`` / ``"section:key"`` -> True where the authored MATERIAL price already has
    #: sales tax inside it, so the tax stage must not charge it a second time.
    #:
    #: This exists because of where residential price data comes from. A shelf price (Menards,
    #: Home Depot, a lumber yard's $/LF) is quoted PRE-TAX and is the clean case. But a great
    #: deal of published residential cost data is an *installed* figure from a homeowner-facing
    #: cost guide — and that is a contractor's price to a homeowner, which in a
    #: materials-taxing state has the tax embedded. Any material rate back-derived from one of
    #: those already contains tax, and taxing it again is a straight double-count.
    #:
    #: Deliberately a BOOLEAN and not a rate. "Does this number already have tax in it" is a
    #: fact about the source and someone can answer it; "what effective rate is buried in this
    #: national average" is not answerable, and offering a field for it would invite a guess
    #: dressed as a measurement. Same key shape as :attr:`waste` — section, or section:key —
    #: because tax-inclusiveness varies row by row inside a section exactly as waste does.
    tax_included: Mapping[str, bool] = field(default_factory=dict)

    def waste_rate(self, section: str, key: str) -> float:
        override = self.waste.get(f"{section}:{key}")
        return float(override if override is not None else self.waste.get(section, 0.0))

    def tax_is_included(self, section: str, key: str) -> bool:
        """True when this row's material price already carries sales tax."""
        override = self.tax_included.get(f"{section}:{key}")
        return bool(override if override is not None else
                    self.tax_included.get(section, False))


def _rate(path: Path, table: str, key: str, raw: object) -> float:
    if not isinstance(raw, (int, float)) or isinstance(raw, bool):
        raise ValueError(f"{path}: [{table}] {key!r} must be a number (a fraction, e.g. 0.10)")
    value = float(raw)
    if not 0.0 <= value < 1.0:
        raise ValueError(f"{path}: [{table}] {key!r} = {value} must be a fraction in [0, 1) — "
                         f"0.10 means 10%, not 10")
    return value


def _load_basis(data: dict[str, Any], path: Path, priced: set[str]) -> dict[str, str]:
    """Section -> declared basis, with the whole-file default when ``[basis]`` is absent.

    A ``[basis]`` table that exists but does not cover a section the file actually prices is
    a hard error. Half a declaration is worse than none: the reader assumes the sections it
    does cover are the exceptions and silently treats the rest as material.
    """
    declared = data.get("basis") or {}
    unknown = sorted(set(declared) - set(_SECTIONS))
    if unknown:
        raise ValueError(f"{path}: [basis] names unknown section(s) {unknown}")
    for section, value in declared.items():
        if value not in BASES:
            raise ValueError(f"{path}: [basis] {section} = {value!r}; expected one of "
                             f"{list(BASES)}")
    if declared:
        missing = sorted(priced - set(declared))
        if missing:
            raise ValueError(
                f"{path}: [basis] is declared but does not cover {missing}, which this file "
                f"prices. Every priced section needs a basis, or the ones you did declare "
                f"read as the exceptions and the rest are silently assumed material.")
    return {section: str(declared.get(section, MATERIAL)) for section in _SECTIONS}


def _load_adjustments(data: dict[str, Any], path: Path) -> Adjustments:
    waste: dict[str, float] = {}
    for key, raw in (data.get("waste") or {}).items():
        section = str(key).split(":", 1)[0]
        if section not in _SECTIONS:
            raise ValueError(f"{path}: [waste] {key!r} names unknown section {section!r}")
        if section in WASTE_IN_QUANTITY:
            raise ValueError(
                f"{path}: [waste] {key!r} would double-count. {section} is billed on an "
                f"ORDER quantity that already carries its waste — see "
                f"{WASTE_IN_QUANTITY[section]}. Change the factor there, or price the "
                f"section net, but never both.")
        waste[str(key)] = _rate(path, "waste", str(key), raw)
    markup = data.get("markup") or {}
    unknown = sorted(set(markup) - {"overhead", "profit"})
    if unknown:
        raise ValueError(f"{path}: [markup] has unexpected key(s) {unknown}; "
                         f"expected overhead and/or profit")
    tax = data.get("tax") or {}
    unknown = sorted(set(tax) - {"material_rate"})
    if unknown:
        raise ValueError(f"{path}: [tax] has unexpected key(s) {unknown}; expected material_rate")
    contingency = data.get("contingency") or {}
    unknown = sorted(set(contingency) - {"rate"})
    if unknown:
        raise ValueError(f"{path}: [contingency] has unexpected key(s) {unknown}; expected rate")
    tax_included: dict[str, bool] = {}
    for key, raw in (data.get("tax_included") or {}).items():
        section = str(key).split(":", 1)[0]
        if section not in _SECTIONS:
            raise ValueError(f"{path}: [tax_included] {key!r} names unknown section {section!r}")
        if not isinstance(raw, bool):
            raise ValueError(f"{path}: [tax_included] {key!r} must be true or false, not "
                             f"{raw!r}. It is a fact about where the price came from, not a "
                             f"rate — see Adjustments.tax_included.")
        tax_included[str(key)] = raw
    return Adjustments(
        waste=waste,
        tax_included=tax_included,
        contingency=_rate(path, "contingency", "rate", contingency.get("rate", 0.0)),
        overhead=_rate(path, "markup", "overhead", markup.get("overhead", 0.0)),
        profit=_rate(path, "markup", "profit", markup.get("profit", 0.0)),
        material_tax_rate=_rate(path, "tax", "material_rate", tax.get("material_rate", 0.0)),
    )


def load_prices(house_dir: Path) -> Prices | None:
    """Read the house's ``prices.toml`` and price sheets; ``None`` (not an error) if neither.

    A *malformed* file raises ``ValueError`` with the offending key — a mistyped price must
    never be silently priced at zero.
    """
    from typehaus.pricing.price_sheets import apply_book, book_basis, read_book

    path = Path(house_dir) / PRICES_FILENAME
    data = tomllib.loads(path.read_text()) if path.exists() else {}
    read = read_book(Path(house_dir), data, path)
    if read is None and not path.exists():
        return None
    unknown = set(data) - set(_SECTIONS) - set(_META_SECTIONS)
    if unknown:
        raise ValueError(f"{path}: unknown section(s) {sorted(unknown)}; "
                         f"expected {list(_SECTIONS)} or {list(_META_SECTIONS)}")
    priced = {section for section in _SECTIONS if data.get(section)}
    basis = _load_basis(data, path, priced)
    sections = {
        section: {str(key): _price(section, str(key), raw, path, basis[section])
                  for key, raw in (data.get(section) or {}).items()}
        for section in _SECTIONS
    }
    adjustments = _load_adjustments(data, path)
    book = None
    if read is not None:
        sections, book = apply_book(path, sections, read)
        basis = book_basis(basis, data.get("basis") or {}, sections)
        adjustments = _with_sheet_tax(adjustments, sections)
    _check_rebar_not_double_billed(data, path, sections, sheet_only=set(_SECTIONS) - priced)
    notes = {str(k): str(v) for k, v in (data.get("basis_notes") or {}).items()}
    unknown_notes = sorted(set(notes) - set(_SECTIONS))
    if unknown_notes:
        raise ValueError(f"{path}: [basis_notes] names unknown section(s) {unknown_notes}")
    codes = {str(k): str(v) for k, v in (data.get("codes") or {}).items()}
    categories = {str(k): str(v) for k, v in (data.get("categories") or {}).items()}
    for table, keyed in (("codes", codes), ("categories", categories)):
        for key in keyed:
            if key.split(":", 1)[0] not in _SECTIONS:
                raise ValueError(f"{path}: [{table}] {key!r} names an unknown section")
    # [placeables] and [furnishings] price the same BOM rows, so a type in both would be
    # billed twice — once in the construction total and once beside it.
    both = sorted(set(sections["placeables"]) & set(sections["furnishings"]))
    if both:
        raise ValueError(f"{path}: {both} priced in both [placeables] and [furnishings]; "
                         "each catalog type belongs to exactly one (furnishings are "
                         "reported beside the construction total, not inside it)")
    retired = {str(k): str(v) for k, v in (data.get("retired") or {}).items()}
    return Prices(path=path, basis=basis, basis_notes=notes, codes=codes,
                  categories=categories,
                  retired=retired, basis_declared=(
                      bool(data.get("basis")) or (book is not None and not priced)),
                  adjustments=adjustments, book=book, **sections)


def _with_sheet_tax(adjustments: Adjustments,
                    sections: Mapping[str, Mapping[str, UnitPrice]]) -> Adjustments:
    """A sheet row's own ``tax_included`` as a per-key flag; the house's own key still wins."""
    flags = {f"{section}:{key}": source.tax_included
             for section, table in sections.items() for key, price in table.items()
             for source in price.sources[:1]  # material first: the half tax applies to
             if source.tax_included is not None and source.part != LABOUR}
    return replace(adjustments, tax_included={**flags, **adjustments.tax_included})


#: Sections whose BOM quantity is an ORDER quantity — it already carries its waste, so a
#: price-side ``[waste]`` factor on one of these double-counts. Keyed to the takeoff module
#: that owns the factor, because "you already have waste" is useless without "and it is
#: set over there". ``load_prices`` raises with this name attached.
WASTE_IN_QUANTITY = {
    "framing": "takeoff/framing.py::_order_length_ft (stock-length rounding)",
    "sheet_goods": "takeoff/sheet_goods.py + takeoff/glazing.py (`sheets` ceiling)",
    "floor_finishes": "takeoff/finishes.py::floor_waste (Material.floor_waste_fraction)",
    "wood_surfaces": "takeoff/wood_surfaces.py::_WASTE",
    "shelving": "takeoff/shelving.py::_WASTE",
    "reinforcement": "resolve/rebar (cut length = placed + laps + hooks, by counted piece)",
}



def rebar_is_inclusive(data: Mapping[str, Any], section: str) -> bool:
    """Whether ``section``'s $/cy rate still claims to contain its own reinforcing steel.

    **Defaults to TRUE, and that default is the point.** Every price file written before
    reinforcement was a BOM line of its own had the steel buried in the yard rate — that was
    the only place it could be. So silence means "still inclusive", and a house opts OUT
    explicitly once it has actually cut the rates. Defaulting the other way would let a file
    written last year start double-billing the day the new section got a price, silently.
    """
    table = data.get("rebar_inclusive") or {}
    return bool(table.get(section, True))


def _check_rebar_not_double_billed(data: Mapping[str, Any], path: Path,
                                   sections: Mapping[str, Mapping[str, Any]],
                                   sheet_only: set[str]) -> None:
    """Refuse a file that prices reinforcement while a $/cy rate still contains it.

    ``prices.toml`` states in two places that the yard rates must be cut the same day
    reinforcement becomes its own line, and the cost-options study observed that *"nothing
    enforces that"* — against an exposure of roughly five tons and $10,000-18,000. This is
    the enforcement, and it is the same shape the file already uses twice: an explicit opt-in
    boolean deciding whether a part bills separately or rides inside a rate
    (``Material.exposed_fastener``), and a hard error naming the module that owns the factor
    when a section would carry its waste twice (``WASTE_IN_QUANTITY`` above).

    The trigger is PRICING reinforcement, not billing it. An unpriced ``[reinforcement]``
    table is a quantity report: every row lands in the estimate's ``unpriced`` list, the
    total does not move by a cent, and nothing is billed twice. That is deliberate, because
    it is what lets the tonnage ship and be reviewed BEFORE any rate is touched — the
    quantity ships before the dollar does.

    A price sheet's yard rate never contains its rebar, so a section only sheets price is
    exempt unless the house says otherwise.
    """
    if not sections.get("reinforcement"):
        return
    still_inclusive = sorted(
        name for name in REBAR_INCLUSIVE_SECTIONS
        if sections.get(name) and rebar_is_inclusive(data, name)
        and (name not in sheet_only or name in (data.get("rebar_inclusive") or {})))
    if not still_inclusive:
        return
    named = ", ".join(f"[{name}] ({REBAR_INCLUSIVE_SECTIONS[name]})"
                      for name in still_inclusive)
    raise ValueError(
        f"{path}: [reinforcement] is priced while {named} still contains its own rebar, so "
        f"every pound of steel would be billed twice — once by the yard and once by the "
        f"pound. Cut the MATERIAL half out of those rates, then declare the cut:\n"
        f"    [rebar_inclusive]\n"
        + "".join(f"    {name} = false\n" for name in still_inclusive)
        + "Cut the material half only: [basis_notes] says the yard rates are a sourced "
        "material price plus a RESIDUAL labour figure, and subtracting a rebar placer's "
        "wage out of a residual is judgement dressed as arithmetic.")


def waste_in_quantity(section: str) -> bool:
    """True when the BOM already bills this section on an ordered (waste-inclusive) quantity."""
    return section in WASTE_IN_QUANTITY
