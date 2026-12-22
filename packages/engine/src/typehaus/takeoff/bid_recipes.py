"""What a bid package for one trade looks like: which sections it holds, in what order, how
each row is written, and which drawings it points at.

Judgment, authored once. A recipe never invents a quantity — every number is a BOM row's
own — it only decides how a sub wants to read it: lumber by size with a piece count and
the stock it is cut from, sheet goods by the sheet, concrete by the pour in yards, pipe by
system and size in feet with fittings by the piece.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from typehaus.takeoff.labels import _fraction_in

Row = Mapping[str, Any]


def _lumber(row: Row) -> str:
    pieces = row.get("pieces")
    cut = row.get("cut_length_ft")
    return f"{pieces} pcs, {cut} LF cut" if pieces is not None and cut is not None else ""


def _sheets(row: Row) -> str:
    sheets = row.get("sheets")
    area = row.get("net_area_sqft")
    size = row.get("sheet") or "4x8"
    return f"{sheets} sheets {size} over {area} SF net" if sheets is not None else ""


def _sheet_unit(row: Row) -> str:
    return f"sheets {row.get('sheet') or '4x8'}"


def _solid(row: Row) -> str:
    count = row.get("count")
    area = row.get("plan_area_sqft")
    return f"{count} placed, {area} SF plan" if count is not None else ""


def _bar(row: Row) -> str:
    """Pieces and cut length, laps and hooks in (decision #75): what a fabricator ships."""
    length, pieces = row.get("length_ft"), row.get("pieces")
    if length is None:
        return ""
    return (f"{pieces} pc, {length} LF cut incl. {row.get('lap_length_ft')} LF laps + "
            f"{row.get('hook_length_ft')} LF hooks")


def _tread(row: Row) -> str:
    """Who supplies the stock, and the face area it covers."""
    supply = row.get("supply")
    area = row.get("area_sqft")
    return f"{supply}, {area} SF" if supply is not None else ""


def _runs(row: Row) -> str:
    runs = row.get("runs")
    return f"{runs} run(s)" if runs is not None else ""


def _members(row: Row) -> str:
    beddings = row.get("beddings")
    return f"{beddings} bed(s)" if beddings is not None else ""


def _basis(row: Row) -> str:
    return str(row.get("basis") or "")


def _opening(row: Row) -> str:
    width, height = row.get("width_in"), row.get("height_in")
    return (f"{_fraction_in(width)} x {_fraction_in(height)}"
            if width is not None and height is not None else "")


def _railing(row: Row) -> str:
    posts, brackets = row.get("post_count"), row.get("bracket_count")
    if posts is None:
        return ""
    parts = [f"{posts} post(s)", f"{brackets} bracket(s)"]
    if row.get("return_count"):
        parts.append(f"{row['return_count']} wall return(s)")
    if row.get("column_bracket_count"):
        parts.append(f"{row['column_bracket_count']} rail bracket(s) on a concrete column")
    if row.get("splice_count"):
        parts.append(f"{row['splice_count']} splice(s)")
    return ", ".join(parts)


@dataclass(frozen=True)
class Shape:
    """How one estimate section reads in a package: its heading, its unit, and the
    per-row detail a sub wants beside the quantity."""

    heading: str
    detail: Callable[[Row], str] | None = None
    unit: str | None = None  # override the estimate unit's spelling
    unit_of: Callable[[Row], str] | None = None  # ...or spell it per row


SHAPES: dict[str, Shape] = {
    "framing": Shape("Lumber and engineered wood, by size", _lumber, "LF ordered"),
    "sheet_goods": Shape("Sheet goods, by the sheet", _sheets, unit_of=_sheet_unit),
    "hardware": Shape("Connectors and fasteners, by part"),
    "concrete": Shape("Pours, by the yard", _solid),
    "site": Shape("Site solids: stormwater, planting and aggregate", _solid),
    "solids": Shape("Other structural solids", _solid),
    "reinforcement": Shape("Reinforcing steel, by bar", _bar, "lb"),
    "wall_structure": Shape("Wall structure", None),
    "footing_bedding": Shape("Footing bedding", _members, "cy"),
    "excavation": Shape("Excavation, backfill and drain columns", _basis,
                        unit_of=lambda row: str(row.get("unit") or "cy")),
    "window_wells": Shape("Escape wells: block, stone, fabric, cover; window bucks", _basis,
                          unit_of=lambda row: str(row.get("unit") or "ea")),
    "pipe_runs": Shape("Pipe, by system and size", _runs, "LF"),
    "pipe_fittings": Shape("Pipe fittings, by the piece"),
    "sleeves": Shape("Cast-in sleeves, by the piece"),
    "plumbing_specialties": Shape("Valves and specialties, by model"),
    "pipe_insulation": Shape("Pipe insulation", _runs, "LF"),
    "install_parts": Shape("Installation kits, by the piece"),
    "ducts": Shape("Ducts, by system and size", _runs, "LF"),
    "duct_fittings": Shape("Duct fittings, by the piece"),
    "duct_insulation": Shape("Duct insulation", _runs, "LF"),
    "duct_parts": Shape("Duct collars, takeoffs, boots and connectors, by the piece"),
    "duct_supports": Shape("Duct hangers, by the piece"),
    "equipment_hangers": Shape("Equipment trapeze rod, strut and lags"),
    "wall_penetrations": Shape("Metal-wall sleeves, boots, inlets, blocks and strut"),
    "column_trim": Shape("Column reveal bead by the stick, its sealant by the tube"),
    "duct_sealing": Shape("Duct mastic and tape, by the container"),
    "placeables": Shape("Fixtures, devices and equipment, by model"),
    "floor_heat": Shape("Radiant floor heat cable"),
    "conduit": Shape("Conduit, by material and trade size", _runs, "LF"),
    "conduit_fittings": Shape("Conduit fittings, by the piece"),
    "electrical_boxes": Shape("Device boxes, covers and wall plates, by the piece"),
    "electrical_labels": Shape("NEC labels and plaques, by the piece"),
    "grounding": Shape("Grounding rods, clamps and transitions, by the piece"),
    "grounding_conductors": Shape("Grounding and bonding conductors", None, "LF"),
    "conductors": Shape("Conductors"),
    "data_raceways": Shape("Data raceways", _runs, "LF"),
    "solar_modules": Shape("PV modules, by the module", None),
    "freeze_protection": Shape("Heat trace"),
    "openings": Shape("Windows and doors, by product", _opening, "ea"),
    "envelope_layers": Shape("Assembly layers, by material", None, "SF net"),
    "edge_trim": Shape("Trim and flashing, by profile", None, "LF"),
    "roofing": Shape("Shingle accessories", None, "SF"),
    "cladding_trim": Shape("Cladding and roof-edge trim, by part", None, "ea"),
    "bug_screens": Shape("Rainscreen insect screens and strips", None, "LF"),
    "member_protection": Shape("Member protection tape", None, "LF"),
    "fireblock_sealant": Shape("Firestop sealant", None, "LF"),
    "drywall_trims": Shape("Drywall beads and LED shadow gaps", None, "LF"),
    "trim_paint": Shape("Trim paint, by the foot of base and casing", None, "LF"),
    "construction_returns": Shape("Construction returns", None, "LF"),
    "sill_gaskets": Shape("Sill gaskets", None, "LF"),
    "drainage": Shape("Stormwater runs", None, "LF"),
    "floor_finishes": Shape("Floor finishes, by area", None, "SF ordered"),
    "wood_surfaces": Shape("Wood surfaces", None, "SF ordered"),
    "shelving": Shape("Purchased shelving", None, "SF ordered"),
    "countertops": Shape("Countertops", None, "SF"),
    "interior_trim": Shape("Base and door casing, by the LF", None, "LF"),
    "stair_treads": Shape("Treads, winders and landings, by the piece", _tread, "pcs"),
    "stair_kits": Shape("Spiral stair kit, bought whole and set"),
    "railings": Shape("Guards and handrails", _railing, "LF"),
    "allowances": Shape("Owner allowances"),
    "timber": Shape("Timber", _solid),
    "furnishings": Shape("Furnishings"),
}


@dataclass(frozen=True)
class Recipe:
    """One trade's package: what to say first, which sections lead, which sheets matter."""

    title: str
    intro: str
    #: Sections in the order the sub reads them; anything else follows in estimate order.
    section_order: tuple[str, ...] = ()
    #: Views to point at, by id; ``framing.*`` is a family and a trailing ``*`` a prefix. The
    #: package prints the sheets that carry them in this house.
    sheets: tuple[str, ...] = ()
    #: Whether the package lists element tags per line (a framer wants them; a painter does
    #: not) — Appendix A.
    tags_appendix: bool = True


GENERIC_RECIPE = Recipe(
    title="Bid package",
    intro="Quantities are taken off the model and are net of waste unless a line says "
          "otherwise. This is a request for quote: price the scope as you would install "
          "it, and say where your count differs.",
)

RECIPES: dict[str, Recipe] = {
    "general": Recipe("General conditions", "Permits, insurance, testing, dumpsters and "
                      "scaffolding — the owner's own lines, listed for the record.",
                      ("allowances",), ("general.cover",), tags_appendix=False),
    "earth": Recipe("Earthwork", "Excavation, backfill, grading and the stone placed under the "
                    "footings, with the perimeter tile bedded in it.",
                    ("footing_bedding", "excavation", "window_wells", "envelope_layers",
                     "allowances"),
                    ("foundation.plan*", "site.plan")),
    "drainage": Recipe("Drainage", "The stormwater run from the downspout to daylight: leader "
                       "extensions, tile, drywells and the sump.",
                       ("drainage", "site", "allowances"), ("foundation.plan*", "plumbing.*",
                                                              "drainage.*")),
    "landscaping": Recipe("Landscaping", "Final grade, sod, rootzone and the segmental "
                          "retaining block, with its drain pipe and cap adhesive.",
                          ("envelope_layers", "wall_structure", "site", "drainage"),
                          ("site.plan",)),
    "concrete": Recipe("Concrete", "Every pour, by the yard: footings, foundation walls, slabs, "
                       "the cast columns, the reinforcing steel, the cast-in anchors and "
                       "sleeves, and the foam board set with the forms and under the slabs.",
                       ("concrete", "wall_structure", "reinforcement", "hardware",
                        "envelope_layers", "column_trim", "allowances"),
                       ("foundation.plan*", "framing.*", "section.*")),
    "masonry": Recipe("Masonry", "Brick veneer and the fireplace wythe, by the yard.",
                      ("wall_structure", "construction_returns"), ("elevation.*", "section.*")),
    "framing": Recipe("Framing", "Sticks by size with piece counts, sheet goods by the sheet, "
                      "the structural hardware, the decks and their boards, and the tape on "
                      "every member top. Trusses and engineered wood are called out by the "
                      "profile. Set the windows and exterior doors (supplied under Windows "
                      "and doors).",
                      ("framing", "sheet_goods", "hardware", "solids", "timber",
                       "member_protection", "fireblock_sealant", "construction_returns",
                       "sill_gaskets", "envelope_layers", "wall_structure"),
                          ("foundation.plan*", "framing.*", "roof_framing.*", "bracing.*",
                           "schedule.hardware", "section.*", "detail.storey_stack*")),
    "stairs": Recipe("Stairs and guards", "Stringers, treads, risers and newels, and every "
                     "guard and handrail. Owner-milled treads are install only.",
                     ("stair_treads", "stair_kits", "framing", "railings", "solids"),
                     ("section.*", "schedule.stairs", "detail.guards")),
    "roofing": Recipe("Roofing", "Standing seam, underlayment, drip and ridge, and the snow "
                      "retention and clamps fastened into the skin.",
                      ("envelope_layers", "roofing", "edge_trim", "cladding_trim", "hardware",
                       "allowances"),
                      ("roof.plan", "elevation.*", "detail.wall_roof*", "detail.roof_ridge*")),
    "gutters": Recipe("Gutters", "Gutters and downspouts by size in feet, and the formed trim "
                      "bent from the same coil.", ("drainage", "framing", "solids"),
                      ("elevation.*",), tags_appendix=False),
    "siding": Recipe("Siding and trim", "Cladding, the WRB and furring behind it, corners, "
                     "fascia, the eave soffit and the closures.",
                     ("envelope_layers", "edge_trim", "cladding_trim", "bug_screens",
                      "wall_penetrations", "framing",
                      "hardware", "sheet_goods",
                      "wall_structure", "solids", "allowances"),
                     ("elevation.*", "detail.opening_perimeter*", "detail.wall_roof*")),
    "spray_foam": Recipe("Spray foam", "Closed-cell spray foam by thickness and area, the rim "
                         "joist by the foot, and the formed foam blocks.",
                         ("envelope_layers", "construction_returns", "framing"),
                         ("section.*", "detail.storey_stack*")),
    "insulation": Recipe("Insulation and air sealing", "Batts, blown fill, rigid board on the "
                         "framing and the humid-room vapour membrane, plus the air-sealing "
                         "allowance. Spray foam is its own package.",
                         ("envelope_layers", "construction_returns", "sheet_goods", "solids",
                          "allowances"), ("section.*", "detail.wall_roof*")),
    "drywall": Recipe("Drywall", "Board by the sheet and the area behind it, resilient "
                      "channel, the dropped soffit boxes, and the beads by the foot.",
                      ("sheet_goods", "envelope_layers", "construction_returns", "solids",
                       "drywall_trims"),
                      ("plan.*",)),
    "paint": Recipe("Paint", "Wall, ceiling and door coats by area, painted base and casing by "
                    "the foot, the foundation coating and the residual allowance; the systems "
                    "and accepted products are on the paint schedule.",
                    ("envelope_layers", "trim_paint", "allowances"),
                    ("plan.*", "schedule.finishes", "schedule.paint")),
    "openings": Recipe("Windows and doors", "Windows and exterior doors by type and size, with "
                       "their hardware. Supply: the framer sets them.",
                       ("openings", "hardware", "solids", "allowances"),
                          ("schedule.doors", "schedule.windows")),
    "tile": Recipe("Tile", "Floor and wall tile by area with the uncoupling membrane, and "
                   "the tile base by the foot.",
                   ("floor_finishes", "interior_trim", "allowances"),
                          ("plan.*", "enlarged.bath.*")),
    "flooring": Recipe("Wood and LVP flooring", "Plank floors by ordered area: the "
                       "site-milled oak and the LVP, with their underlayment.",
                       ("floor_finishes", "wood_surfaces", "allowances"), ("plan.*",)),
    "resilient": Recipe("Carpet and resilient", "Carpet and pad, sheet vinyl over its "
                        "underlayment and rubber by ordered area, and the flash cove and "
                        "resilient base by the foot.",
                        ("floor_finishes", "interior_trim", "allowances"), ("plan.*",)),
    "carpentry": Recipe("Finish carpentry", "Interior doors to hang with their hardware and "
                        "pocket frames, base, casing and jambs by the foot, casework and "
                        "built-ins by unit, shelving and paneling. Shop-milled stock comes "
                        "from the millwork package: install it.",
                        ("openings", "hardware", "interior_trim", "placeables", "shelving",
                         "wood_surfaces", "envelope_layers", "sheet_goods", "allowances"),
                        ("plan.*", "schedule.doors", "schedule.casework")),
    "millwork": Recipe("Custom millwork", "Shop-milled hardwood: trim and jambs, wood tops and "
                       "panels, and custom wood doors. Supply; the finish carpenter installs. "
                       "The rough board order is `haus millwork`.",
                       ("interior_trim", "countertops", "wood_surfaces", "openings",
                        "allowances"), ("schedule.casework",)),
    "countertops": Recipe("Countertops", "Stone, quartz and solid surface by the square foot, "
                          "templated off the set cabinets, and the solid-surface wall panels.",
                          ("countertops", "wood_surfaces", "envelope_layers", "allowances"),
                          ("schedule.casework",)),
    "plumbing": Recipe("Plumbing", "Pipe by system and size in feet, fittings by the piece, "
                       "the sleeves that go in before the pour, every fixture by model, and "
                       "the water heater.",
                       ("pipe_runs", "pipe_fittings", "sleeves", "plumbing_specialties",
                        "pipe_insulation", "install_parts", "placeables", "solids",
                        "allowances"), ("plumbing.*", "drainage.*", "enlarged.plumbing.*")),
    "electrical": Recipe("Electrical", "Devices and luminaires by model, conduit and "
                         "conductors by the foot, the PV array with its inverter and battery, "
                         "and the appliance control kits.",
                         ("placeables", "conduit", "conduit_fittings", "electrical_boxes",
                          "electrical_labels", "grounding", "grounding_conductors", "conductors",
                          "data_raceways",
                          "solar_modules", "hardware",
                          "install_parts", "freeze_protection", "solids", "allowances"),
                          ("electrical.*", "lighting.*", "schedule.panel",
                           "schedule.luminaires", "schedule.labels")),
    "low_voltage": Recipe("Low voltage", "Data outlets, PoE devices and the media enclosure, "
                          "Class 2 controls, and the LED tape and channel by the foot. The "
                          "electrician sets the boxes, raceways and drivers.",
                          ("placeables", "light_run_materials", "allowances"),
                          ("electrical.*", "schedule.luminaires", "schedule.data")),
    "mechanical": Recipe("Mechanical", "Ducts by system and size in feet, fittings and "
                         "insulation, every register and the equipment by model, and the "
                         "radiant floor cable.",
                         ("ducts", "duct_fittings", "duct_parts", "duct_supports", "duct_sealing",
                          "duct_insulation", "equipment_hangers", "placeables",
                          "floor_heat", "hardware", "solids", "pipe_runs", "allowances"),
                         ("hvac.*", "enlarged.mechanical.*", "schedule.ducts")),
    "furniture": Recipe("Furniture and appliances", "Loose furniture and appliances by model; "
                        "the porch enclosure panels.", ("placeables", "furnishings",
                                                        "allowances"),
                        (), tags_appendix=False),
}


def recipe_for(trade: str) -> Recipe:
    return RECIPES.get(trade, GENERIC_RECIPE)


def shape_for(section: str) -> Shape:
    return SHAPES.get(section, Shape(section.replace("_", " ").capitalize()))


#: Every recipe and shape names things that exist. Checked at import so a typo in a section
#: name fails here rather than silently dropping a section from a package.
def _validate(sections: tuple[str, ...] = ()) -> None:
    if not sections:
        from typehaus.cli.prices import ESTIMATE_PLANS

        sections = tuple(plan[0] for plan in ESTIMATE_PLANS)
    unknown = sorted({s for r in RECIPES.values() for s in r.section_order} - set(sections))
    unknown += sorted(set(SHAPES) - set(sections))
    if unknown:
        raise ValueError(f"bid recipes name sections that do not exist: {unknown}")
