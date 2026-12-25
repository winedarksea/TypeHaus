"""Pricing a bill of materials — the join, the roll-up, and what it refuses to guess.

Split from :mod:`typehaus.pricing.price_file`, which owns the *file format*: this module owns
the *join* between a ``prices.toml`` and a ``bill_of_materials`` payload, and the two change
for different reasons. Everything the old single module exported is still importable from
here, so ``from typehaus.pricing.prices import ...`` keeps working for every caller.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from typehaus.pricing.price_file import (  # noqa: F401  (re-exported: this is the public name)
    _SECTIONS,
    ALTERNATE_UNITS,
    BASES,
    INSTALLED,
    LABOUR,
    MATERIAL,
    PRICES_FILENAME,
    WASTE_IN_QUANTITY,
    ZERO,
    Adjustments,
    PriceRange,
    Prices,
    UnitPrice,
    _dollars,
    _price,
    load_prices,
    waste_in_quantity,
)

#: The re-export surface. ``price_file`` owns the file format and this module owns the join,
#: but every existing caller says ``from typehaus.pricing.prices import ...`` — naming the names
#: here keeps that path a declared contract rather than an implicit one.
__all__ = [
    "ALTERNATE_UNITS", "BASES", "INSTALLED", "LABOUR", "MATERIAL", "PRICES_FILENAME",
    "ALLOWANCE_KEY_FIELD", "ALLOWANCES", "Adjustments",
    "ESTIMATE_PLANS", "EXCLUDED_FROM_TOTAL", "MIRRORED_ROWS", "PriceRange", "Prices", "UnitPrice",
    "QUALIFIED_KEY_FIELD", "UNPRICED_VIEWS", "WASTE_IN_QUANTITY", "ZERO",
    "candidate_keys", "qualifier_fields",
    "estimate_costs", "load_prices",
    "waste_in_quantity",
]

from typehaus.takeoff.labels import EMPTY_LABELS, LabelIndex, describe
from typehaus.takeoff.product_labels import specified_product
from typehaus.takeoff.solid_sections import (
    SOLID_SECTIONS,
    bare_key_prices,
    row_section,
    row_trade_material,
)


def _describe(row: Mapping[str, object], section: str, key: str,
              labels: LabelIndex = EMPTY_LABELS) -> str:
    """A description a supplier can quote from, the id kept (→ ``takeoff/labels``)."""
    return describe(section, key, row, labels)


def _sum(ranges: Iterable[PriceRange]) -> PriceRange:
    total = ZERO
    for item in ranges:
        total = total.plus(item)
    return total


#: How each price section joins the BOM, authored once: ``(estimate section, bom key,
#: price key field, quantity field, unit)``. The price table itself is the ``Prices``
#: attribute named by the section. Both :func:`estimate_costs` and the cost-tracking
#: payload (``takeoff/costs.py``) read this — the ``(section, key)`` a paid check-off is
#: stored under has to be the *same* join the estimate prices, or the two views drift.
#:
#: ``waste_in_quantity`` is derived from :data:`WASTE_IN_QUANTITY` rather than repeated as a
#: sixth tuple element: one list, one place to be wrong.
ESTIMATE_PLANS = (
    ("framing", "framing_by_size", "profile", "order_length_ft", "LF"),
    ("sheet_goods", "sheet_goods", "material", "sheets", "sheets"),
    ("hardware", "hardware", "part_number", "count", "ea"),
    # ``structural_solids`` prices in four sections, each row in exactly one of them
    # (``takeoff/solid_sections``): cast concrete, timber, site work, and the rest.
    ("concrete", "structural_solids", "category", "volume_cubic_yards", "cy"),
    ("site", "structural_solids", "category", "volume_cubic_yards", "cy"),
    ("solids", "structural_solids", "category", "volume_cubic_yards", "cy"),
    ("floor_heat", "floor_heat", "system", "wire_length_ft", "LF"),
    ("placeables", "placeables", "type", "count", "ea"),
    # Priced on the *order* quantity, not the net area: a finish is bought with its
    # waste, and pricing net area would under-cost every plank and tile room.
    ("floor_finishes", "floor_finishes", "finish", "order_area_sqft", "SF"),
    ("envelope_layers", "envelope_layers", "material", "net_area_sqft", "SF"),
    # Order quantity like floor_finishes (wood is bought with its waste). Timber rows
    # carry no order_area_sqft and price as 0 here — they bill via structural_solids.
    ("wood_surfaces", "wood_surfaces", "material", "order_area_sqft", "SF"),
    # Factory shelf stock is an independent material order.  Host-included shelves bill in
    # placeables and custom-milled shelves remain the unpriced sawyer view.
    ("shelving", "shelving", "material", "order_area_sqft", "SF"),
    # Net area, not an order quantity: a countertop's slab yield is inside the fabricated
    # rate, so there is no waste to add (→ takeoff/countertops.py).
    ("countertops", "countertops", "material", "net_area_sqft", "SF"),
    # Net LF: trim is ordered and installed by the foot; the cut loss sits in the rate.
    ("interior_trim", "interior_trim", "item", "length_ft", "LF"),
    ("stair_treads", "stair_treads", "material", "pieces", "ea"),
    ("stair_kits", "stair_kits", "product", "count", "ea"),
    ("openings", "openings", "type", "count", "ea"),
    ("footing_bedding", "footing_bedding", "aggregate", "volume_cubic_yards", "cy"),
    # One section over two units, as light_run_materials: the fabric row is SF.
    ("excavation", "excavation", "item", "quantity", "cy"),
    ("window_wells", "window_wells", "item", "quantity", "ea"),
    ("pipe_runs", "pipe_runs", "system", "length_ft", "LF"),
    ("pipe_fittings", "pipe_fittings", "fitting", "count", "ea"),
    ("ducts", "ducts", "system", "length_ft", "LF"),
    ("duct_fittings", "duct_fittings", "fitting", "count", "ea"),
    ("duct_insulation", "duct_insulation", "spec", "length_ft", "LF"),
    # Parts, hangers and sealant by the piece (#114). ``price_key`` is the product tag, or
    # ``<kind>-<size>[-<branch>]`` for a part the shop makes (takeoff/bom.py).
    ("duct_parts", "duct_parts", "price_key", "count", "ea"),
    ("duct_supports", "duct_supports", "product", "count", "ea"),
    ("duct_sealing", "duct_sealing", "product", "count", "ea"),
    # A hung machine's trapeze: lags each; rod and strut rows say ``unit = "LF"``.
    ("equipment_hangers", "equipment_hangers", "product", "count", "ea"),
    ("sleeves", "sleeves", "sleeve_diameter_in", "count", "ea"),
    ("conduit", "conduit", "size", "length_ft", "LF"),
    ("conduit_fittings", "conduit_fittings", "fitting", "count", "ea"),
    ("electrical_boxes", "electrical_boxes", "product", "count", "ea"),
    ("electrical_labels", "electrical_labels", "section", "count", "ea"),
    # Rods, clamps, transitions and seam clips each; bonds by the LF on "<size> <material>".
    ("grounding", "grounding", "product", "count", "ea"),
    ("grounding_conductors", "grounding_conductors", "conductor", "length_ft", "LF"),
    # Three tables the model resolves and nothing else prices, each replacing a lump sum in
    # [allowances]. ``conductors`` keys on ``poles`` (1 = a 120 V circuit's three wires, 2 = a
    # 240 V circuit's four); ``solar_modules`` is billed by the WATT, which is how the PV
    # trade quotes and what the model carries; ``data_raceways`` keys on ``service`` and reads
    # a table ``conduit`` deliberately excludes, so the two tag families stay disjoint and no
    # run bills twice.
    ("conductors", "conductors", "poles", "length_ft", "LF"),
    ("solar_modules", "solar_modules", "product", "watts", "W"),
    ("data_raceways", "data_raceways", "service", "length_ft", "LF"),
    ("plumbing_specialties", "plumbing_specialties", "kind", "count", "ea"),
    ("install_parts", "install_parts", "part", "count", "ea"),
    ("pipe_insulation", "pipe_insulation", "spec", "length_ft", "LF"),
    # Heater cable by the foot, keyed on the spec. Mirrors nothing: [pipe_runs] bills the
    # pipe the cable follows, never the cable.
    ("freeze_protection", "freeze_protection", "spec", "length_ft", "LF"),
    ("edge_trim", "edge_trim", "category", "length_ft", "LF"),
    # Shingle accessories keyed on the item; LF and EA rows say so in ``unit``.
    ("roofing", "roofing", "item", "quantity", "SF"),
    ("cladding_trim", "cladding_trim", "part", "count", "ea"),
    # Sleeves, boots, inlets each; blocks by the SF of sheet, strut by the LF (#142).
    ("wall_penetrations", "wall_penetrations", "product", "count", "ea"),
    # Column reveal bead by the stick and its bed by the tube (Post.top).
    ("column_trim", "column_trim", "product", "count", "ea"),
    # Rainscreen insect screens and panel-end strips by the foot, keyed on the kind.
    ("bug_screens", "bug_screens", "kind", "length_ft", "LF"),
    # Framing-top membrane by the foot, keyed on the material tag. Mirrors nothing: `framing`
    # bills the stick the tape covers, not the tape.
    ("member_protection", "member_protection", "material", "length_ft", "LF"),
    # Firestop sealant by the foot of fireblock penetration (``takeoff/fireblocking.py``).
    ("fireblock_sealant", "fireblock_sealant", "material", "length_ft", "LF"),
    ("drywall_trims", "drywall_trims", "material", "length_ft", "LF"),
    # Painted base and casing by the LF, keyed on the trim paint system (#113).
    ("trim_paint", "trim_paint", "material", "length_ft", "LF"),
    # Placed by the yard, keyed on the assembly — see the field comment on ``Prices``.
    ("wall_structure", "wall_structure", "assembly", "volume_cubic_yards", "cy"),
    # Reinforcing steel by the POUND — how it is milled, shipped, and quoted. The key is the
    # bar designation and the qualifier is the coating, so a house that has not told black
    # and galvanized apart still prices on `#5` while one that has gets `#5:hdg-a767`.
    ("reinforcement", "reinforcement", "bar", "weight_lb", "lb"),
    # The wood section of ``structural_solids``; see ``Prices.timber``.
    ("timber", "structural_solids", "category", "volume_cubic_yards", "cy"),
    # Rolled steel by the foot of its own AISC section. NOT a third read of
    # ``structural_solids``: ``takeoff/steel.py`` is its own table and takes these members
    # OUT of that one, because a member billed by the foot must not also bill by the yard.
    ("steel_members", "steel_members", "size", "length_ft", "LF"),
    ("railings", "railings", "type", "length_ft", "LF"),
    # Pre-framing returns by the foot, keyed on ``takeoff_category``.
    ("construction_returns", "construction_returns", "category", "length_ft", "LF"),
    # The sill seal under those plates, keyed on the product the resolver picked. Priced
    # separately from ``pt-sill-plate`` above, which is a delta over the SPF board and does
    # not carry a foam-sealer component.
    ("sill_gaskets", "sill_gaskets", "product", "length_ft", "LF"),
    ("drainage", "drainage", "category", "length_ft", "LF"),
    # Cove/LED run stock, keyed on the item and qualified by the luminaire type. ONE section
    # over two units: ``quantity`` is the field in both, and a piece row says ``unit = "EA"``
    # to print as pieces (``ALTERNATE_UNITS``). Mind the mirror — [placeables] bills the
    # PSUs, drivers and switches; a run's channel, tape, caps and connectors bill only here.
    ("light_run_materials", "light_run_materials", "item", "quantity", "LF"),
    # Reads the *same* BOM rows as ``placeables`` — see ``EXCLUDED_FROM_TOTAL``.
    ("furnishings", "placeables", "type", "count", "ea"),
    # Lump sums. The BOM table this names does not come from the model — see ``ALLOWANCES``
    # and ``_allowance_rows``.
    ("allowances", "allowances", "item", "count", "ls"),
)

#: The one estimate section whose "BOM" is synthesised from the price table rather than read
#: from the model, and the field its synthetic rows key on.
#:
#: Everything else in :data:`ESTIMATE_PLANS` is a rate joined to a quantity the model
#: resolved, which is the whole discipline of the estimate: a price with nothing to multiply
#: cannot appear. But that discipline also means the total silently omits every real cost the
#: model does not resolve — excavation, the water and sewer connections, permits, the general
#: contractor — and a total that omits the excavator is not a total, it is a subtotal wearing
#: the wrong label.
#:
#: So an allowance is a row at quantity 1 whose "unit price" is the lump sum. Synthesising it
#: here rather than special-casing it downstream is what keeps it honest: it flows through the
#: identical basis split, waste, cost-code, CSV, contingency, markup and tax path as a stick of
#: 2x6, and it is visible on its own line with its own basis rather than folded into a total.
ALLOWANCES = "allowances"
ALLOWANCE_KEY_FIELD = "item"

#: Sections whose price table may key a row more narrowly than its ``key_field`` alone,
#: by appending a second BOM field as ``"<key>:<qualifier>"``. The qualified key is used
#: ONLY when the house's table actually carries it, so a bare-category row keeps pricing
#: exactly as before and no existing ``prices.toml`` changes meaning.
#:
#: ``concrete`` needs this because ``structural_solids`` keys on ``category``, and
#: "slab" is one category covering things that cost wildly different amounts per yard: a
#: slab-on-grade is poured on the ground, while a *suspended* deck carries formwork,
#: shoring, rebar and an engineer's stamp — 3-5x the $/cy. The category taxonomy itself
#: must not be split to say so (``ResolvedSolid.category`` is read by a dozen checks and
#: printed in the 3D Inspector), so the price table qualifies by assembly instead.
#: ``drainage`` needs it for the same reason one step down: ``gutter`` is one category over
#: 47.8 LF of seamless aluminium K-style and 73.7 LF of fabricated dark box gutter, which
#: differ by about 3x per foot, and ``downspout`` is one category over 3" aluminium and 4"
#: dark formed. A single blended rate is weighted correctly only for today's mix and becomes
#: wrong the moment one run changes length. ``takeoff/drainage.py`` already reports the
#: product per row, so qualifying by it costs nothing and makes the box-gutter downgrade in
#: the cost-options study a checkable number instead of an argument about an average.
#: ``wall_structure`` needs it a third time, and for the sharpest version of the same
#: problem: one assembly can now be more than one material. ``Layer.slot`` splits a row of
#: the stack into regions at a height, and catlin's ``BASEMENT_BRICK_VENEER`` is a brown
#: unglazed plinth under a lapis glazed field with two golden-yellow registers in it —
#: three brick colours whose delivered prices differ by 2-3x, since a second glaze colour is
#: its own special-order pallet with its own lead time. One rate on the assembly would be
#: weighted right only for today's band heights and would silently become wrong the moment a
#: band moved. ``wall_structure_takeoff`` already reports the material per row, so
#: qualifying by it costs nothing.
#: ``framing`` needs it a fourth time, one profile string over two products: a truss wall's
#: outriggers are KDAT 2x4 on edge and the studs beside them are SPF 2x4, and treated stock
#: is roughly double. ``framing_by_size`` reports the material per row (``None`` for
#: ordinary lumber, which is every row of every house authored before truss walls), so a
#: table that says nothing prices ``2x4`` exactly as it always did.
#: ``envelope_layers`` needs it a fifth time, and for the sharpest version yet: the SAME
#: material at two depths. A truss wall's closed-cell foam is authored as a 1-1/2" band and
#: a 2-1/2" one — deliberately, so the outrigger inside the outer band parallel-paths — and
#: they are one $/SF rate only if a 2-1/2" spray costs what a 1-1/2" spray costs, which it
#: does not. Qualifying by ``thickness_in`` prices each band at its own rate; a house that
#: keeps its bare ``polyiso`` key keeps one rate over every thickness, unchanged.
#: ``ducts`` needs it a sixth time: one ``supply`` rate covering a 6" insulated riser, a 3"
#: semi-rigid radial and a 14x8 galvanized trunk, because ``ducts`` keys on ``system`` alone.
#: Semi-rigid is roughly half the material of sheet metal and installs in a fraction of the
#: time — that speed IS the argument for a radial system — so one blended rate is weighted
#: for today's mix and silently wrong the moment the mix moves. The takeoff reports
#: ``material`` per row; a row whose material the model never named (the sheet-metal trunks)
#: has an empty string there, which is falsy, so it keeps pricing on the bare key.
#:
#: A value may be a TUPLE, in which case the qualifiers stack most-significant first and a
#: lookup tries progressively less specific keys: ``supply:semi_rigid:3.0`` →
#: ``supply:semi_rigid`` → ``supply``. Because it falls back, every price file that was
#: written against the older, shorter key keeps its exact meaning — a house opts into the
#: finer grain by authoring the finer key and not otherwise. ``[ducts]`` is the case that
#: forced it: a 3" radial branch and a 6" trunk are not the same article at all, and one
#: blended per-foot rate across 246 LF of each was the standing admission in prices.toml.
QUALIFIED_KEY_FIELD: dict[str, str | tuple[str, ...]] = {
    # PV clamps are included in the solar allowance; snow-retention clamps are not.
    "hardware": "scope",
    **{section: "assembly" for section in SOLID_SECTIONS},
    # THE one line that prices black and galvanized bar separately while leaving a house
    # that authors only `#5` completely unchanged — `#5:hdg-a767` falls back to `#5` through
    # ``candidate_keys``. HDG is roughly +$0.30/lb, and if the two do not price apart then
    # specifying it is invisible in the estimate, which is most of the point of specifying it.
    "reinforcement": "coating",
    "drainage": "product", "wall_structure": "material",
    "framing": "material", "envelope_layers": "thickness_in",
    "ducts": ("material", "diameter_in"),
    # Copper Type L is not PEX: `water_hot:copper:0.75` → `water_hot:copper` → `water_hot`.
    # A run naming no material (PEX) has an empty string and keeps the bare system row.
    "pipe_runs": ("material", "diameter_in"),
    # A 4" two-way cleanout is not a 1-1/2" one-way: `cleanout_two_way:4.0` → bare kind.
    "plumbing_specialties": "size_in",
    # ``sheet_goods`` keys on the MATERIAL, and a sheet that gets RIPPED INTO STRIPS is not
    # the same article as the same sheet hung flat: ``takeoff/sheet_rips`` already reports
    # the member category as ``scope`` ("buck rip", "sheathing rip") precisely so the two
    # can price apart. The material cost per sheet is barely moved; the labour is a table
    # saw and a pile of ribbons nobody re-uses. A house that keeps its bare material key
    # keeps one rate over hung and ripped alike.
    "sheet_goods": "scope",
    # A winder blank is not a straight tread, and a landing is not either.
    "stair_treads": "use",
    # A damp-location exterior extrusion, a sauna-rated silicone tape and a 24V cove tape
    # are all ``item = "tape"``/``"channel"``, and they are not one rate. A house that
    # prices the bare item keeps one blended rate over every run.
    "light_run_materials": "type",
    # A casing leg is cut, mitred to nothing and nailed twice; a base run is one long board.
    # ``oak-trim:door casing`` prices the casing apart; a bare stock key prices both.
    "interior_trim": "kind",
    "trim_paint": "kind",
    # One box product, two installs: RACO 232 is Tapcon-set on concrete (surface) and nailed
    # in a cavity where a raceway reaches it (flush_raceway), whose labour is the device's.
    "electrical_boxes": "mounting",
}


def qualifier_fields(section: str) -> tuple[str, ...]:
    """The BOM-row fields whose values qualify ``section``'s price key, most significant
    first. Empty when the section prices on the bare key."""
    field = QUALIFIED_KEY_FIELD.get(section)
    if not field:
        return ()
    return (field,) if isinstance(field, str) else tuple(field)


def row_key(row: Mapping[str, Any], key_field: str) -> object:
    """The key a BOM row prices under; a part with no product prices by its ``item``."""
    key = row.get(key_field)
    return row.get("item") if key is None else key


def candidate_keys(key: object, qualifiers: object = None) -> list[str]:
    """Price-table keys to try for ``key``, most specific first, bare key last.

    ``qualifiers`` is one value or a sequence of them. A falsy qualifier TRUNCATES the
    chain rather than being skipped: the takeoff writes an empty string where the model
    never named a material, and ``supply::3.0`` is not a key anybody would author. That
    truncation is also what keeps a section whose rows have no material pricing on the bare
    key exactly as it did before.

    Values are stringified with ``str()``, which is the same conversion the takeoff row
    carries — ``diameter_in`` is rounded to 2 dp there, so the key is ``:3.0``, never
    ``:3``. Getting that wrong misses SILENTLY and falls back to the blend with no error,
    which is why ``test_duct_prices_qualify_on_diameter`` pins the exact spelling.
    """
    base = str(key)
    values = () if qualifiers is None else (
        (qualifiers,) if isinstance(qualifiers, str | bytes) or not isinstance(
            qualifiers, (list, tuple)) else tuple(qualifiers))
    parts: list[str] = []
    for value in values:
        if not value:
            break
        parts.append(str(value))
    return [f"{base}:{':'.join(parts[:i])}" for i in range(len(parts), 0, -1)] + [base]


def rate_for(prices: Prices, section: str, key: object,
             qualifier: object = None) -> tuple[str, Any]:
    """The unit rate a BOM row prices at, and the price-table key it resolved to.

    The one implementation of the ``[section] key`` / ``[section] key:qualifier`` join.
    :func:`estimate_costs` uses it for every row of every section, and
    :func:`typehaus.takeoff.runs.run_schedule` uses it to put a $ on a single run — and
    they have to be the same lookup or the per-run cost and the estimate line it rolls into
    will disagree. ``[ducts]`` is the case that forces the point: its key is qualified by
    ``material`` and then ``diameter_in`` (see :data:`QUALIFIED_KEY_FIELD`), so a second,
    hand-rolled ``table.get(system)`` would price a 3" semi-rigid radial at the sheet-metal
    rate. ``qualifier`` may be one value or a sequence of them; the lookup walks
    :func:`candidate_keys` most-specific first and returns the first key the table has.

    Returns ``(resolved_key, price_or_None)``. The key is returned because the caller needs
    to *name* what it looked up — in ``unpriced``, in a CSV, in a schedule row.
    """
    table = getattr(prices, _PLAN_TABLE[section])
    candidates = (candidate_keys(key, qualifier) if QUALIFIED_KEY_FIELD.get(section)
                  else [str(key)])
    for candidate in candidates:
        if table.get(candidate) is not None:
            return candidate, table[candidate]
    return candidates[-1], table.get(candidates[-1])


#: Sections priced and reported but held out of the construction total. They stay in
#: ``sections`` (with ``in_total: False``) and roll up into ``excluded_total`` /
#: ``grand_total``, so nothing is hidden — only re-filed.
EXCLUDED_FROM_TOTAL = frozenset({"furnishings"})

#: Sections whose BOM rows can mirror another section's: ``{section: (row flag, section that
#: carries the price)}``. A flagged row stays in the BOM (quantities are the product) but is
#: not priced here, and is listed in the payload's ``priced_elsewhere`` — never as unpriced.
#: Sheathing: the SF side (``envelope_layers``) is priced; its sheet count is the order.
MIRRORED_ROWS = {"sheet_goods": ("also_in_envelope_layers", "envelope_layers")}

#: The price table an estimate section reads: every section shares its table's name.
_PLAN_TABLE = {name: name for name, *_ in ESTIMATE_PLANS}


#: BOM tables no :data:`ESTIMATE_PLANS` entry reads, and why each is not a hole.
#:
#: The estimate's discipline is that a price with nothing to multiply cannot appear. The
#: mirror of that — a *quantity* with no price — is what ``unpriced`` reports. A table no
#: plan named at all must not fall through both silently: not priced, and not listed as
#: unpriced either.
#:
#: The sweep at the end of :func:`estimate_costs` guarantees every BOM table is either priced
#: by a plan, **declared here with a reason**, or listed in ``unpriced``. A new takeoff table
#: added upstream surfaces as unpriced until somebody decides which of the three it is — loud
#: by default, which is the point.
#:
#: A "view" is a table whose scope is genuinely billed somewhere else. Each value says
#: where, and each was checked against the catlin estimate rather than assumed.
UNPRICED_VIEWS: dict[str, str] = {
    # Same sticks, aggregated differently — `framing_by_size` is the priced view.
    "framing": "priced as framing_by_size",
    # Solid categories, so they reach [solids] by qualified key (`glazing:<assembly>`)
    # rather than through a table of their own.
    "glazing_panels": "priced in [solids] as glazing:<assembly> (structural_solids)",
    "glazing_trim": "priced in [solids] as glazing_trim (structural_solids)",
    # Treads bill in [stair_treads] (finish) or [framing] (lumber); the nosings and
    # transitions are an allowance DRIVEN off this table's ``tread_lf``, so the quantity is
    # not unread, only unpriced by a section of its own.
    "stair_finish": ("treads bill in [stair_treads] or [framing]; nosings drive the "
                     "finish-transitions allowance"),
    # The milling schedule. Everything it shares with another section says so (``also_in_*``)
    # and bills there; what is only here — the stool and shelf boards — is deliberately
    # unpriced: the stock is owner-milled at a rate that is not a market price, and the
    # fabrication labour is already in the finish-window-stools and cabinet-study-bookcase
    # allowances. Pricing it would bill that work twice (→ takeoff/hardwood.py).
    "hardwood": ("a rough-stock VIEW; shared rows bill in their own sections, "
                 "stools and shelves in [allowances]"),
    # Every one of these is a schedule *view* of ElectricalDevice placeables, which price
    # per type in [placeables] (the ED-T-* families). Pricing them again would double-count.
    "electrical_devices": "priced in [placeables] as the ED-T-* types",
    "data_devices": "priced in [placeables] as the ED-T-* types",
    "luminaire_schedule": "priced in [placeables] as the ED-T-LT-* types",
    "lighting_controls": "priced in [placeables] as the ED-T-* types",
    "track_lighting_materials": "component order view of track placeables; vendor quote required",
    # Schedule and engineering summaries — a panel schedule is not a thing you buy. The
    # breakers behind it are the electrical-afci-gfci-breakers allowance.
    "panel_schedule": ("schedule data; its row COUNT drives the electrical-afci-gfci "
                       "allowance (2026-08-27)"),
    "service_load": "engineering summary, not a purchase",
    "lighting_load": "engineering summary, not a purchase",
    "poe_budget": "engineering summary, not a purchase",
    "light_runs": "run geometry; its materials price in [light_run_materials]",
    # One row per refrigerant set; a house prices the kits by an allowance driven off
    # ``kit_length_ft`` (decision #139), never per row.
    "linesets": "kit schedule; priced by an allowance driven off kit_length_ft",
    # Pipe bills in [pipe_runs], elbows in [pipe_fittings]; the hangers by an allowance (#179).
    "appliance_vents": "burner vent schedule; hangers priced by an allowance driven off supports",
    # ``solar`` is a dict of summaries (panel/watt totals, the per-string voltage check);
    # the priced view of it is the ``solar_modules`` list beside it — see ``takeoff/bom.py``.
    # ``conductors`` and ``data_raceways`` are priced in their own sections: the model
    # resolves the route *and* the wire.
    "solar": "priced as solar_modules (the by_product view of this dict)",
    "backup_power": "priced in [placeables] as the EQ-T-* types",
}

#: Fields to read an unread table's row key from, most identifying first. A generic reader
#: cannot know a new table's shape, and a coarse "channel / 31.4 LF" line is worth far more
#: than the silence it replaces.
_UNREAD_KEY_FIELDS = ("item", "part", "kind", "category", "material", "spec", "system",
                      "type", "profile", "mark", "tag")


def _unread_table_rows(bom_key: str, table: list[Any]) -> list[dict[str, Any]]:
    """One ``unpriced`` entry per distinct (key, unit) in a table no price plan reads.

    Summed rather than listed row by row, for the same reason the CSV aggregates on
    ``(section, key)``: the reader wants "how much of this is unpriced", not the raw table.
    """
    groups: dict[tuple[str, str], float] = {}
    for row in table:
        if not isinstance(row, Mapping):
            continue
        key = next((str(row[field]) for field in _UNREAD_KEY_FIELDS
                    if isinstance(row.get(field), str) and row[field]), bom_key)
        unit_value = row.get("unit")
        unit = unit_value if isinstance(unit_value, str) and unit_value else "ea"
        quantity = row.get("quantity")
        amount = float(quantity) if isinstance(quantity, (int, float)) else 1.0
        groups[(key, unit)] = groups.get((key, unit), 0.0) + amount
    return [{"section": bom_key, "key": key, "quantity": round(amount, 2), "unit": unit}
            for (key, unit), amount in sorted(groups.items())]



#: The two scalars a driver may address that are not a BOM table: the ``areas`` denominators
#: ``estimate_costs`` is already given. Spelled ``space_summary.<name>`` because that is the
#: module they come from (``takeoff/space_summary.build_space_summary``), and because a house
#: reading its own file should not have to know that the engine calls the mapping "areas".
DRIVER_SCALARS = {"space_summary.conditioned_sf": "conditioned",
                  "space_summary.gross_sf": "gross"}

#: The pseudo-field a driver names to COUNT rows rather than sum a number off them. Some
#: tables are one row per thing and carry no count column — ``panel_schedule`` is one row per
#: circuit, ``data_devices`` one row per device — and "36 circuits" is exactly the quantity a
#: breaker allowance wants. Reserved rather than inferred: a table that really has a ``rows``
#: column would otherwise change meaning silently.
DRIVER_ROW_COUNT = "rows"


#: One driver filter clause: ``(field, negate, value text)``.
DriverFilter = tuple[str, bool, str]


def _driver_parts(spec: str) -> tuple[str, str, list[DriverFilter]]:
    """``"openings.count[kind=door,operation!=pocket]"`` ->
    ``("openings", "count", [("kind", False, "door"), ("operation", True, "pocket")])``.

    The shape was validated at load (``price_file._driver``); this is the same grammar read
    for its parts, and a spec that reaches here has already matched it.
    """
    from typehaus.pricing.price_file import _DRIVER_GRAMMAR

    match = _DRIVER_GRAMMAR.match(spec)
    assert match is not None, spec  # load-time validation is what makes this safe
    raw = match["filters"] or ""
    filters: list[DriverFilter] = []
    for clause in raw.split(",") if raw else ():
        name, value = clause.split("=", 1)
        filters.append((name.rstrip("!"), name.endswith("!"), value))
    return match["table"], match["field"], filters


def _filter_matches(row_value: Any, negate: bool, text: str) -> bool:
    """Compare typed off the row's own value: a bool reads ``true``/``false`` in any case, a
    number compares numerically (``diameter_in=3`` matches 3.0), anything else as text."""
    if isinstance(row_value, bool):
        equal = text.strip().lower() == str(row_value).lower()
    elif isinstance(row_value, (int, float)):
        try:
            equal = float(text) == float(row_value)
        except ValueError:
            equal = False
    else:
        equal = str(row_value) == text
    return equal != negate


def _resolve_driver(bom: Mapping[str, Any], areas: Mapping[str, float] | None,
                    key: str, spec: str) -> tuple[float, list[tuple[str, Mapping[str, Any]]]]:
    """A driven allowance's quantity, and the BOM rows it was measured off.

    The second half of the return is not decoration: it is what the double-count guard reads.
    [allowances]'s one rule is that an allowance must be scope NO OTHER SECTION PRICES, and a
    driver makes a breach easy to write by accident — pointing at
    ``envelope_layers.net_area_sqft[material=gwb]`` is a perfectly valid driver that bills the
    drywall a second time. Nothing can decide that
    automatically (measuring a vent mat off the roof cladding's area is right; billing the
    cladding twice is wrong, and the two drivers look identical), so the rows are carried out
    and :func:`estimate_costs` reports the overlap for a human to judge.

    Raises ``ValueError`` naming the key for an unresolvable driver — an unknown table, a
    field no row carries, a scalar with no ``areas`` behind it. Deliberately the same class of
    failure as a malformed price: a quantity that cannot be found must never quietly become
    zero, which would print the row as free rather than as unpriced.
    """
    if spec in DRIVER_SCALARS:
        if not areas:
            raise ValueError(
                f"[{ALLOWANCES}] {key!r} has driver {spec!r}, but this estimate was built "
                f"without areas. Pass the space summary's conditioned/gross denominators to "
                f"estimate_costs, or drive the row off a BOM table instead.")
        name = DRIVER_SCALARS[spec]
        if name not in areas:
            raise ValueError(f"[{ALLOWANCES}] {key!r} has driver {spec!r}; the areas mapping "
                             f"offers {sorted(areas)}")
        return float(areas[name]), []
    table_name, field, filters = _driver_parts(spec)
    if table_name == "space_summary":
        raise ValueError(f"[{ALLOWANCES}] {key!r} has driver {spec!r}; the addressable "
                         f"scalars are {sorted(DRIVER_SCALARS)}")
    table = bom.get(table_name)
    if not isinstance(table, list):
        raise ValueError(
            f"[{ALLOWANCES}] {key!r} has driver {spec!r}, but the BOM has no LIST table "
            f"{table_name!r}. A driver reads a table of rows; "
            f"{'that key is a summary dict' if table_name in bom else 'no such key exists'}. "
            f"Tables: {sorted(k for k, v in bom.items() if isinstance(v, list))}")
    for filter_field, _negate, _text in filters:
        if not any(filter_field in row for row in table if isinstance(row, Mapping)):
            raise ValueError(f"[{ALLOWANCES}] {key!r} has driver {spec!r}, but no row of "
                             f"{table_name!r} carries a {filter_field!r} field")
    matched = [row for row in table if isinstance(row, Mapping)
               and all(_filter_matches(row.get(f), neg, v) for f, neg, v in filters)]
    if field == DRIVER_ROW_COUNT:
        return float(len(matched)), [(table_name, row) for row in matched]
    if not any(field in row for row in table if isinstance(row, Mapping)):
        raise ValueError(
            f"[{ALLOWANCES}] {key!r} has driver {spec!r}, but no row of {table_name!r} "
            f"carries a {field!r} field. Its fields are "
            f"{sorted({f for row in table if isinstance(row, Mapping) for f in row})}, and "
            f"{DRIVER_ROW_COUNT!r} counts rows.")
    total = 0.0
    consumed: list[tuple[str, Mapping[str, Any]]] = []
    for row in matched:
        value = row.get(field)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            total += float(value)
            consumed.append((table_name, row))
    return total, consumed


def _allowance_rows(prices: Prices, bom: Mapping[str, Any],
                    areas: Mapping[str, float] | None
                    ) -> tuple[list[dict[str, Any]],
                               dict[str, list[tuple[str, Mapping[str, Any]]]]]:
    """One synthetic BOM row per authored allowance, and what each driven one consumed.

    An UNDRIVEN row is quantity 1 and unit "ls": the number in the file is the line total. A
    DRIVEN row carries the model quantity its ``driver =`` resolved instead, so the same rate
    moves when the house does — and it is still an allowance, with an allowance's basis, cost
    code, CSV row and work package. Nothing downstream needs to know which kind it got.

    Sorted so the estimate, the CSV and the task export list them in the same order run to
    run; a lump-sum block that reshuffles between exports is one no reviewer can diff.
    """
    rows: list[dict[str, Any]] = []
    consumed: dict[str, list[tuple[str, Mapping[str, Any]]]] = {}
    for key in sorted(prices.allowances):
        price = prices.allowances[key]
        spec = getattr(price, "driver", None)
        if not spec:
            rows.append({ALLOWANCE_KEY_FIELD: key, "count": 1, "description": key})
            continue
        quantity, used = _resolve_driver(bom, areas, key, spec)
        consumed[key] = used
        rows.append({ALLOWANCE_KEY_FIELD: key, "count": quantity,
                     "description": key, "driver": spec})
    return rows, consumed


def _unused_price_rows(prices, priced: Mapping[str, set[str]]) -> list[dict[str, Any]]:
    """Authored price rows no BOM row ever looked up, less the ones declared ``[retired]``.

    The mirror of ``unpriced``, and the half nothing could see. ``rate_for`` is called per
    BOM ROW, so a key no row visits is simply never looked up: a renamed material, a deleted
    element's row, a typo in a key all price exactly nothing and say exactly nothing. The
    estimate is not wrong — it is silent, which is worse, because the row LOOKS like
    coverage.

    ** THE OPT-OUT IS WHAT MAKES THIS READABLE. ** This house keeps a retired product's row
    on purpose (``glazed-green-brick``, ``EXT_2X6_SWINBURNE``, the 26 ga cladding rows, the
    catalog-only window types) so a revert is one line. Around ninety keys are dead that way,
    and a lint that printed all of them would be noise nobody reads by the second run. A
    ``[retired]`` entry — ``"section:key"`` or a bare ``"section"`` — declares one with its
    reason and takes it out of this list, so what is left is the class actually worth seeing.
    """
    from dataclasses import fields as dataclass_fields

    from typehaus.pricing.price_file import _META_SECTIONS

    # A shared sheet serves many houses, so a row this one never uses is not a dead row.
    book = getattr(prices, "book", None)
    shared = book.shared_only if book is not None else frozenset()
    retired = dict(getattr(prices, "retired", {}) or {})
    out: list[dict[str, Any]] = []
    for spec in dataclass_fields(prices):
        # ``Prices`` carries the meta tables as fields too — [basis], [basis_notes], [codes]
        # and friends describe the file rather than price a row, so "no BOM row visited this
        # key" is not a statement about them at all.
        if spec.name in _META_SECTIONS:
            continue
        table = getattr(prices, spec.name, None)
        if not isinstance(table, Mapping) or not table:
            continue
        if spec.name in retired:
            continue  # a whole section declared retired
        seen = priced.get(spec.name, set())
        for key in sorted(table):
            if (key in seen or f"{spec.name}:{key}" in retired
                    or (spec.name, key) in shared):
                continue
            out.append({"section": spec.name, "key": key})
    return out


def _driver_overlaps(consumed: Mapping[str, list[tuple[str, Mapping[str, Any]]]],
                     priced: Mapping[str, set[str]]) -> list[dict[str, Any]]:
    """Driven allowances whose quantity was measured off rows another section also PRICED.

    ** THE GUARD [allowances] NEVER HAD. ** Its header says an allowance must be scope no
    other section prices and admits that nothing in the loader can catch a breach; the BOM
    join that protects every other table from a mirror does not exist for a lump sum. A
    driver does not create that risk but it does make it one line of TOML away, so this is
    the reporting the mechanism owes.

    An overlap is a FINDING, not an error, and that is the whole design: measuring the roof
    vent mat off the standing seam's area is correct and reports an overlap, while billing
    the standing seam twice is wrong and reports the identical shape. Only a reader knows
    which one is written, so name it and let them look.
    """
    findings = []
    for key in sorted(consumed):
        hits: dict[str, set[str]] = {}
        for bom_key, row in consumed[key]:
            for name, plan_key, key_field, *_ in ESTIMATE_PLANS:
                if plan_key != bom_key or name == ALLOWANCES:
                    continue
                # Both spellings, because a section may price a row under a QUALIFIED key
                # ("supply:semi_rigid") — checking only the bare one under-reports exactly
                # where a section has taken the trouble to price precisely.
                fields = qualifier_fields(name)
                qualifiers = tuple(row.get(field) for field in fields)
                bare = str(row_key(row, key_field))
                for tried in set(candidate_keys(bare, qualifiers)):
                    if tried in priced.get(bom_key, ()):
                        hits.setdefault(name, set()).add(tried)
        if hits:
            findings.append({
                "item": key,
                "sections": {name: sorted(keys) for name, keys in sorted(hits.items())},
            })
    return findings


def estimate_costs(bom: dict[str, Any], prices: Prices,
                   areas: Mapping[str, float] | None = None,
                   products: Mapping[tuple[str, str], str] | None = None,
                   labels: LabelIndex | None = None,
                   level_of: Mapping[str, str] | None = None,
                   ) -> dict[str, Any]:
    """Price a :func:`typehaus.takeoff.bill_of_materials` payload against ``prices``.

    Returns ``{"sections": {name: {"rows": [...], "subtotal": {...}}}, "total": {...},
    "unpriced": [...]}}``. Sections the BOM has no rows for are omitted; rows without a
    price land in ``unpriced`` so the total is honest about what it excludes.

    ``total`` is the *construction* total: sections in :data:`EXCLUDED_FROM_TOTAL` are
    priced and reported like any other, then summed into ``excluded_total`` instead.
    ``grand_total`` is the two together, for the reader who wants one number.

    Three further roll-ups ride alongside, each of them opt-in and each zero unless the
    house's ``prices.toml`` asks for it (decision #28 — the house owns its numbers):

    - ``basis``: material / labour / merged subtotals, per section and overall. A row is
      merged when its price is ``installed`` with no declared split, and a merged number is
      **never divided**.
    - ``bid``: the ``net -> waste -> ordered -> contingency -> markup -> tax -> total``
      ladder from :mod:`typehaus.pricing.cost_model`, each stage its own reported line.
    - ``per_sf``: $/sf against the ``areas`` mapping the caller supplies (conditioned and
      gross, from ``takeoff/space_summary.build_space_summary``). Absent when ``areas`` is.

    ``products`` is the *specified* product per ``(section, key)`` — see
    :func:`typehaus.takeoff.product_labels.product_labels`. A row that has one gains a
    ``product`` label, which is the plan's answer to "which product is this line?" and takes
    no part in any arithmetic: it is not a price, it never reaches a subtotal, and a caller
    that passes nothing gets exactly the payload it got before.

    ``labels`` is what the plan calls its own types, materials and assemblies
    (:class:`typehaus.takeoff.labels.LabelIndex`); it only sharpens ``description`` and,
    like ``products``, takes no part in any arithmetic.

    Every row carries a ``category`` (:mod:`typehaus.takeoff.cost_categories`) and, given
    ``level_of`` (tag -> level, :func:`typehaus.takeoff.tasks.level_index`), a ``level``:
    one level, or ``building``. Both are labels only.
    """
    labels = labels or EMPTY_LABELS
    from typehaus.pricing.cost_model import (
        apply_waste,
        buckets_as_dict,
        empty_buckets,
        per_sf,
        roll_up,
        split_by_basis,
    )
    from typehaus.takeoff.cost_categories import CategoryFacts, category_of
    from typehaus.takeoff.cost_codes import cost_code
    from typehaus.takeoff.tasks import row_level
    sections: dict[str, dict[str, Any]] = {}
    total = ZERO
    excluded_total = ZERO
    # A BOM table may feed more than one price section (``placeables`` feeds both
    # [placeables] and [furnishings]), so a miss is only really unpriced when *no* section
    # reading that table priced the key. Collect misses first, then drop the ones another
    # plan caught — otherwise every furnished row would read as unpriced in the other.
    priced: dict[str, set[str]] = {}
    #: Price section -> the keys a BOM row actually looked up there (→ _unused_price_rows).
    visited: dict[str, set[str]] = {}
    misses: list[tuple[str, dict[str, Any]]] = []
    section_buckets: dict[str, dict[str, PriceRange]] = {}
    priced_elsewhere: list[dict[str, Any]] = []
    section_waste: dict[str, PriceRange] = {}
    # Material whose authored price ALREADY carries sales tax — tracked beside the buckets
    # rather than as a fourth bucket, so ``basis_subtotals`` keeps the shape every consumer
    # and test already reads. See ``Adjustments.tax_included``.
    section_tax_paid: dict[str, PriceRange] = {}
    adjustments = prices.adjustments
    # The allowances "BOM" is the price table itself — see ``ALLOWANCES``. Written into a
    # local copy so a caller's payload is never mutated by having been priced.
    driver_consumed: dict[str, list[tuple[str, Mapping[str, Any]]]] = {}
    facts = CategoryFacts.from_bom(bom)
    if prices.allowances:
        allowance_rows, driver_consumed = _allowance_rows(prices, bom, areas)
        bom = {**bom, ALLOWANCES: allowance_rows}
    for name, bom_key, key_field, section_quantity_field, section_unit in ESTIMATE_PLANS:
        table = getattr(prices, _PLAN_TABLE[name])
        alternates = ALTERNATE_UNITS.get(name) or {}
        rows = []
        buckets = empty_buckets()
        waste_sum = ZERO
        tax_paid_sum = ZERO
        solid = name in SOLID_SECTIONS
        mirror = MIRRORED_ROWS.get(name)
        for row in bom.get(bom_key, []) or []:
            if mirror and row.get(mirror[0]):
                priced_elsewhere.append({
                    "section": name, "key": row.get(key_field), "scope": row.get("scope"),
                    "quantity": float(row.get(section_quantity_field) or 0.0),
                    "unit": section_unit, "priced_in": mirror[1]})
                continue
            if solid:
                # Each solid belongs to exactly one section (``takeoff/solid_sections``),
                # which alone prices it and alone reports it unpriced.
                owner = row_section(row)
                if owner != name:
                    # A rate authored for this row in the wrong section would sit unread. A
                    # bare key is only this row's when the row has no material to share it.
                    bare_ok = not row.get("structure_material")
                    stray = [k for k in candidate_keys(row.get(key_field), row.get("assembly"))
                             if (":" in k or bare_ok) and table.get(k) is not None]
                    if stray:
                        raise ValueError(f"prices.toml [{name}] {stray[0]!r} prices a solid "
                                         f"that belongs in [{owner}]; move the row there")
                    continue
                material = row_trade_material(row)
                if not bare_key_prices(name, material):
                    fields = qualifier_fields(name)
                    keys = candidate_keys(row.get(key_field),
                                          tuple(row.get(f) for f in fields))
                    if not any(table.get(k) is not None for k in keys[:-1]):
                        quantity = float(row.get(section_quantity_field) or 0.0)
                        if quantity:
                            misses.append((bom_key, {
                                "section": name, "key": keys[0],
                                "quantity": round(quantity, 2), "unit": section_unit}))
                        continue
            fields = qualifier_fields(name)
            key, price = rate_for(prices, name, row_key(row, key_field),
                                  tuple(row.get(f) for f in fields) if fields else None)
            # A row that names its own unit is read against a DIFFERENT field of the same BOM
            # row — see ``ALTERNATE_UNITS``. Resolved per row rather than per section, because
            # `sump` is priced each while `footing` beside it is still priced by the yard.
            quantity_field, unit = section_quantity_field, section_unit
            driver = getattr(price, "driver", None) if price is not None else None
            if price is not None and getattr(price, "unit", None):
                unit = price.unit
                # A driven allowance's unit is a printed LABEL — the driver already chose the
                # field, and the resolved quantity is on the synthetic row's ``count``. Every
                # other section's unit SELECTS a field, which is what ``alternates`` maps.
                if not driver:
                    quantity_field = alternates[unit]
            quantity = float(row.get(quantity_field) or 0.0)
            if price is None:
                if quantity:
                    misses.append((bom_key, {"section": name, "key": key,
                                             "quantity": round(quantity, 2), "unit": unit}))
                continue
            if driver and not quantity:
                # A driver that resolved to zero is not a free line, it is a line this house
                # has none of — or a filter that matched nothing, which is the same report to
                # the reader and a different fix. Reported as unpriced, never at $0: an
                # allowance for scope the model says does not exist is exactly the claim the
                # reader has to see to disagree with.
                misses.append((bom_key, {"section": name, "key": key, "quantity": 0.0,
                                         "unit": unit, "driver": driver}))
                continue
            priced.setdefault(bom_key, set()).add(key)
            # Also by PRICE SECTION, which is the axis ``_unused_price_rows`` asks about:
            # ``priced`` above is keyed by BOM table because a table may feed two sections,
            # and "did any section catch this quantity" is a different question from "did any
            # quantity visit this row".
            visited.setdefault(name, set()).add(key)
            # Rounded to the cent *before* it is split or summed, so the three basis
            # subtotals, the section subtotal and the grand total are all sums of the same
            # numbers. Splitting the unrounded value instead lands the bid ladder a cent
            # away from the total printed above it.
            cost = PriceRange(**price.times(quantity).as_dict())
            parts = split_by_basis(cost, price)
            for bucket, value in parts.items():
                buckets[bucket] = buckets[bucket].plus(value)
            waste = apply_waste(name, key, parts, adjustments)
            waste_sum = waste_sum.plus(waste)
            tax_included = adjustments.tax_is_included(name, key)
            if tax_included:
                tax_paid_sum = tax_paid_sum.plus(parts[MATERIAL])
            # ``structure_material`` is absent on every BOM row but a solid's, and
            # only the solids section reads it — see ``cost_codes._solid_code``.
            code = cost_code(name, key, dict(prices.codes),
                             material=row_trade_material(row), row=row)
            # The product the PLAN specifies for this line, where it names one — never the
            # as-bought record, which lives in costs.toml and is the estimator's to write.
            specified = specified_product(name, key, row, products)
            rows.append({"key": key, "description": _describe(row, name, key, labels),
                         **({"product": specified} if specified else {}),
                         **({"driver": driver} if driver else {}),
                         **({"sources": [s.as_dict() for s in price.sources]}
                            if getattr(price, "sources", ()) else {}),
                         "quantity": round(quantity, 2), "unit": unit,
                         "unit_price": price.as_dict(), "cost": cost.as_dict(),
                         "cost_fmt": cost.fmt(),
                         "basis": getattr(price, "basis", MATERIAL),
                         "material": parts[MATERIAL].as_dict(),
                         "labour": parts[LABOUR].as_dict(),
                         "merged": parts["merged"].as_dict(),
                         "waste_pct": round(adjustments.waste_rate(name, key), 4),
                         "tax_included": tax_included,
                         "waste_in_quantity": waste_in_quantity(name),
                         "order_quantity": round(quantity * (1.0 + (
                             0.0 if waste_in_quantity(name)
                             else adjustments.waste_rate(name, key))), 2),
                         **code.as_dict(),
                         "category": category_of(name, key, code.trade, row, facts,
                                                 prices.categories),
                         **({"level": row_level(row.get("tags"), level_of)}
                            if level_of is not None else {})})
        if rows:
            subtotal = _sum(PriceRange(r["cost"]["low"], r["cost"]["high"]) for r in rows)
            in_total = name not in EXCLUDED_FROM_TOTAL
            sections[name] = {"rows": rows, "subtotal": subtotal.as_dict(),
                              "subtotal_fmt": subtotal.fmt(), "in_total": in_total,
                              "basis": prices.basis.get(name, MATERIAL),
                              "basis_note": prices.basis_notes.get(name),
                              "basis_subtotals": buckets_as_dict(buckets),
                              "waste": waste_sum.as_dict(),
                              "material_tax_already_paid": tax_paid_sum.as_dict(),
                              "waste_in_quantity": waste_in_quantity(name)}
            section_buckets[name] = buckets
            section_waste[name] = waste_sum
            section_tax_paid[name] = tax_paid_sum
            if in_total:
                total = total.plus(subtotal)
            else:
                excluded_total = excluded_total.plus(subtotal)
    unpriced = [row for bom_key, row in misses
                if row["key"] not in priced.get(bom_key, ())]
    # Every BOM table is priced, declared a view, or listed here — see ``UNPRICED_VIEWS``.
    read_tables = {bom_key for _, bom_key, *_ in ESTIMATE_PLANS}
    for bom_key, table in bom.items():
        if bom_key in read_tables or bom_key in UNPRICED_VIEWS:
            continue
        if isinstance(table, list) and table:
            unpriced.extend(_unread_table_rows(bom_key, table))
    grand_total = total.plus(excluded_total)
    bid = roll_up(section_buckets, section_waste, adjustments, EXCLUDED_FROM_TOTAL,
                  section_tax_paid)
    payload = {"sections": sections, "total": total.as_dict(), "total_fmt": total.fmt(),
               "excluded_sections": sorted(n for n in sections
                                           if n in EXCLUDED_FROM_TOTAL),
               "excluded_total": excluded_total.as_dict(),
               "excluded_total_fmt": excluded_total.fmt(),
               "grand_total": grand_total.as_dict(), "grand_total_fmt": grand_total.fmt(),
               "basis_declared": prices.basis_declared,
               "basis": dict(prices.basis), "basis_notes": dict(prices.basis_notes),
               "bid": bid,
               # Driven allowances measured off rows another section also priced. A finding
               # for a reader, not an error — see ``_driver_overlaps``.
               "driver_overlaps": _driver_overlaps(driver_consumed, priced),
               # The mirror of ``unpriced``: a price with no quantity. Declared-retired rows
               # are subtracted, so this is the silent class and not the deliberate one.
               "unused_price_rows": _unused_price_rows(prices, visited),
               "priced_elsewhere": priced_elsewhere,
               "unpriced": unpriced}
    if prices.book is not None:
        from typehaus.pricing.price_provenance import provenance

        payload["provenance"] = provenance(sections, prices.book)
    if areas:
        payload["areas"] = dict(areas)
        payload["per_sf"] = {
            "total": per_sf(total.as_dict(), areas),
            "bid_total": per_sf(bid["total"], areas),
            "sections": {name: per_sf(body["subtotal"], areas)
                         for name, body in sections.items()},
        }
    return payload
