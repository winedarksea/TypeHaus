"""The complete bill of materials: one payload, every section, nothing dropped.

Sections are deliberately parallel rather than merged — a framer orders lumber by size and
type, a concrete sub orders by the yard, and hardware is ordered by part number — but they
are produced together so a caller cannot render half a BOM.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from typehaus.hardware.config import (
    DEFAULT_HARDWARE_TAKEOFF_CONFIG,
    HardwareTakeoffConfig,
)
from typehaus.preferences import Preferences, load_preferences, resolve_profile
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.anchors import sill_gasket_rows
from typehaus.takeoff.appliance_vents import appliance_vent_takeoff
from typehaus.takeoff.attic_markers import depth_marker_rows
from typehaus.takeoff.backup_calc import backup_runtime_summary
from typehaus.takeoff.cladding_trim import cladding_trim_takeoff
from typehaus.takeoff.column_trim import column_trim_takeoff
from typehaus.takeoff.countertops import countertop_takeoff
from typehaus.takeoff.data import data_device_schedule, data_raceway_takeoff, poe_budget
from typehaus.takeoff.device_boxes import device_box_takeoff
from typehaus.takeoff.drainage import drainage_takeoff
from typehaus.takeoff.drywall_trims import drywall_trim_rows
from typehaus.takeoff.duct_parts import (
    duct_part_takeoff,
    duct_sealing_takeoff,
    duct_support_takeoff,
)
from typehaus.takeoff.edge_trim import edge_trim_takeoff
from typehaus.takeoff.electrical import (
    backup_component_rows,
    electrical_device_takeoff,
    panel_schedule,
    service_load_summary,
    solar_takeoff,
)
from typehaus.takeoff.electrical_labels import electrical_label_takeoff
from typehaus.takeoff.envelope import bug_screen_takeoff, envelope_layer_takeoff
from typehaus.takeoff.equipment_hangers import equipment_hanger_takeoff
from typehaus.takeoff.excavation import excavation_takeoff
from typehaus.takeoff.fabrication import fabricated_member_schedule
from typehaus.takeoff.finishes import floor_finish_rows
from typehaus.takeoff.fireblocking import fireblock_sealant_takeoff
from typehaus.takeoff.framing import (
    construction_returns_takeoff,
    framing_bom_by_size,
    framing_takeoff,
    sheet_goods_takeoff,
    structural_solids_takeoff,
)
from typehaus.takeoff.glazing import glazing_panel_takeoff, glazing_trim_takeoff
from typehaus.takeoff.grounding import grounding_conductor_takeoff, grounding_takeoff
from typehaus.takeoff.hardware import hardware_takeoff
from typehaus.takeoff.hardwood import hardwood_takeoff
from typehaus.takeoff.interior_trim import interior_trim_takeoff
from typehaus.takeoff.lighting import (
    connected_lighting_va,
    light_run_materials,
    light_run_takeoff,
    lighting_controls,
    luminaire_schedule,
)
from typehaus.takeoff.linesets import lineset_takeoff
from typehaus.takeoff.member_protection import member_protection_takeoff
from typehaus.takeoff.mep import (
    duct_fitting_takeoff,
    duct_insulation_takeoff,
    duct_takeoff,
    freeze_protection_takeoff,
    pipe_insulation_takeoff,
    pipe_run_takeoff,
    sleeve_takeoff,
)
from typehaus.takeoff.openings import opening_takeoff
from typehaus.takeoff.placeables import floor_heat_takeoff, placeables_takeoff
from typehaus.takeoff.planting import planting_takeoff
from typehaus.takeoff.plumbing import fitting_takeoff
from typehaus.takeoff.plumbing_specialties import (
    install_parts_takeoff,
    plumbing_specialties_takeoff,
)
from typehaus.takeoff.raceways import (
    conductor_takeoff,
    conduit_fitting_takeoff,
    conduit_takeoff,
)
from typehaus.takeoff.railings import railing_takeoff
from typehaus.takeoff.reinforcement import reinforcement_takeoff
from typehaus.takeoff.roofing import roofing_rows
from typehaus.takeoff.shelving import shelving_takeoff
from typehaus.takeoff.sitework import footing_bedding_takeoff
from typehaus.takeoff.solid_sections import STATED_TRADE
from typehaus.takeoff.stair_kits import stair_kit_takeoff
from typehaus.takeoff.stairs import stair_finish_takeoff, stair_tread_takeoff
from typehaus.takeoff.steel import steel_members_takeoff
from typehaus.takeoff.track_lighting import track_lighting_materials
from typehaus.takeoff.trim_paint import trim_paint_rows
from typehaus.takeoff.wall_penetrations import wall_penetration_takeoff
from typehaus.takeoff.wall_structure import wall_structure_takeoff
from typehaus.takeoff.window_wells import window_well_takeoff
from typehaus.takeoff.wood_surfaces import wood_surfaces_takeoff
from typehaus.vocabulary.trade_rules import stated_trades


def _part_price_keys(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    """``[duct_parts]`` price key: the product tag, else ``<kind>-<size>[-<branch>]``."""
    return [{**row, "price_key": row["product"] or "-".join(
        str(p) for p in (row["kind"], row["size"], row["branch"]) if p)} for row in rows]


def house_bill(model: ResolvedModel, house_dir: Path) -> dict:
    """:func:`bill_of_materials` with the settings in ``house_dir``: what every command, export
    and served view of a house bills from. A refused settings file raises ``ValueError``."""
    return bill_of_materials(model, preferences=load_preferences(house_dir))


def bill_of_materials(
    model: ResolvedModel,
    hardware_config: HardwareTakeoffConfig = DEFAULT_HARDWARE_TAKEOFF_CONFIG,
    preferences: Preferences | None = None,
) -> dict:
    """Every BOM section for ``model``.

    ``framing`` is the cut list (one row per size *and* member type, reconciling 1:1 with
    ``model.all_members()``); ``framing_by_size`` rolls it up; ``structural_solids`` covers
    the concrete and standalone structure the member list cannot represent;
    ``construction_returns``, ``sheet_goods`` and ``hardware`` complete the order.
    ``glazing`` covers what none of those could: sheet goods bought as panels rather than as
    sheathing, and the aluminium extrusions that cap them, bought by the lineal foot.
    The ``luminaire_*``/``light_runs``/``light_run_materials``/``lighting_load`` sections are
    the lighting order: fixtures by schedule mark, tape by the lineal foot (blended, then
    split into channel/tape/end-cap/corner-connector order lines), and one supply per cove
    area.
    ``placeables`` counts the free-placed and wall-attached products (casework, appliances,
    fixtures — the UI BOM's placeablesSection twin) and ``floor_heat`` bills each radiant
    zone's element length, so no billable record lives only in a CLI patch or the browser.

    ``test_framing_takeoff`` holds a coverage meta-test over ``ResolvedModel``'s own
    collections so anything the IR learns to resolve cannot quietly go unbilled.
    """
    solar = solar_takeoff(model)
    return _with_trade_facts(model, {
        "framing": framing_takeoff(model),
        "framing_by_size": framing_bom_by_size(model),
        # What a made-to-order member is BUILT to, as opposed to what it is bought as: the
        # overall length, clear span and end bearing a truss fabricator needs. Not a
        # quantity — every piece it lists is already billed in ``framing`` above.
        "fabricated_members": fabricated_member_schedule(model),
        "structural_solids": structural_solids_takeoff(model),
        # Rolled steel members by the FOOT of a named AISC section — the one structural
        # family a $/cy rate cannot buy, and the reason BM-M-FIRE-LINTEL billed $0. These
        # rows are EXCLUDED from ``structural_solids`` above; see ``takeoff/steel.py``.
        "steel_members": steel_members_takeoff(model),
        # Reinforcing steel by the pound. Rebar used to reach the estimate only as an
        # invisible component of the ``[concrete]`` and ``[wall_structure]`` $/cy rates —
        # roughly five tons of it, ordered by nobody. See ``takeoff/reinforcement.py``, and
        # note that a rate still declaring itself rebar-INCLUSIVE against a non-empty
        # section here is a hard error in ``pricing/price_file.py``: that is the double-billing
        # guard, and it is enforced rather than remembered.
        "reinforcement": reinforcement_takeoff(model),
        "floor_heat": floor_heat_takeoff(model),
        "sheet_goods": sheet_goods_takeoff(model),
        "construction_returns": construction_returns_takeoff(model),
        # The seal under the sill plates the line above bills the boards of. Its own table
        # because ``construction_returns`` reconciles 1:1 with the resolved returns
        # (→ ``takeoff/anchors.sill_gasket_rows``).
        "sill_gaskets": sill_gasket_rows(model),
        "glazing_panels": glazing_panel_takeoff(model),
        "glazing_trim": glazing_trim_takeoff(model),
        "hardware": hardware_takeoff(
            model, hardware_config,
            resolve_profile(preferences).rules.wall_top if preferences is not None else ""),
        "placeables": placeables_takeoff(model),
        # The electrical program (→ takeoff/electrical.py): devices by type, the panel
        # schedule + NEC 120.82 service load, raceway LF, the PV array's installed
        # wattage, and the backup subsystem's derived DIN component list.
        "electrical_devices": electrical_device_takeoff(model),
        "panel_schedule": panel_schedule(model),
        "service_load": service_load_summary(model),
        "conduit": conduit_takeoff(model),
        # Raceway parts and device boxes by the piece (→ resolve/conduit_fittings.py,
        # resolve/device_boxes.py).
        "conduit_fittings": conduit_fitting_takeoff(model),
        "electrical_boxes": device_box_takeoff(model),
        # NEC field labels and plaques, each (→ resolve/electrical_labels.py).
        "electrical_labels": electrical_label_takeoff(model),
        # Rods, clamps, transitions and the bonds between them (#123, → takeoff/grounding.py).
        "grounding": grounding_takeoff(model),
        "grounding_conductors": grounding_conductor_takeoff(model),
        "solar": solar,
        # The priced view of the dict above. Every ``ESTIMATE_PLANS`` entry
        # reads a LIST of rows, and ``solar`` is a dict of summaries — panel and watt
        # totals, the per-string cold-Voc check — so it could not be joined to a price
        # without either flattening it (and losing the string check) or teaching the join
        # about dicts (and inviting every future summary to be priced by accident). A
        # second top-level key costs nothing and leaves the existing ``solar`` contract,
        # which the UI reads, exactly as it was.
        "solar_modules": solar["by_product"],
        # The backup microgrid (→ takeoff/electrical.py + takeoff/backup_calc.py): the
        # placed ESS hardware and surplus-tier switching gear, plus the runtime estimate that
        # says whether the system as sized actually carries the house.
        "backup_power": {
            "components": backup_component_rows(model),
            "runtime": backup_runtime_summary(model, preferences),
        },
        # The lighting program (→ takeoff/lighting.py): the E-602 schedule by mark, the
        # switch legs, the LED runs with their supplies sized against them, and the real
        # connected load beside the 2 VA/ft2 allowance the service calculation uses.
        "luminaire_schedule": luminaire_schedule(model),
        "lighting_controls": lighting_controls(model),
        "light_runs": light_run_takeoff(model),
        # The cove/LED order sheet: channel and tape by the foot, end caps and corner
        # connectors by the piece — where ``light_runs`` above bills one blended length.
        "light_run_materials": light_run_materials(model),
        "track_lighting_materials": track_lighting_materials(model),
        "lighting_load": connected_lighting_va(model),
        # The low-voltage program (→ takeoff/data.py): the E-603 device schedule, the data
        # and spare raceways ``conduit`` deliberately excludes, and the PoE draw the panel
        # schedule cannot see because a PoE device names no circuit.
        "data_devices": data_device_schedule(model),
        "data_raceways": data_raceway_takeoff(model),
        "poe_budget": poe_budget(model),
        "floor_finishes": floor_finish_rows(model),
        "envelope_layers": envelope_layer_takeoff(model),
        # The other half of the wall stack: a STRUCTURE layer that does not frame — a pour,
        # an ICF core, a CMU/SRW course, a brick wythe — produces no members and is not a
        # solid, so no other section can bill it. 43 of catlin's 154 walls, ~131 cy.
        # Partitions the walls with `framing` by the same predicate `frame_wall` branches on
        # (→ takeoff/wall_structure.py).
        "wall_structure": wall_structure_takeoff(model),
        # The species rollup — sauna liner, wainscot/tile-splash panelings, timber posts,
        # species floors — in square feet and board feet. Rows mirroring another section
        # carry ``also_in_envelope_layers`` / ``also_in_structural_solids`` /
        # ``also_in_floor_finishes``; the primary billing stays in those sections.
        "wood_surfaces": wood_surfaces_takeoff(model),
        # Separately purchased shelf panels, by material/product.  Host-included shelves
        # bill in placeables and custom-milled shelves are a hardwood view.
        "shelving": shelving_takeoff(model),
        # The work surfaces, by the square foot a slab yard quotes. Mirrors nothing: the
        # cabinets under them bill in `placeables` as carcasses, and the counter each symbol
        # DRAWS on top of one is display geometry that never billed anything.
        "countertops": countertop_takeoff(model),
        # Base and door casing by the LF, off the house's TrimStandard: the room-perimeter
        # number a trim lump stands in for. Custom-milled stock lists again in ``hardwood``.
        "interior_trim": interior_trim_takeoff(model),
        # The milling schedule: the same wood as a CUT LIST in rough stock — finished
        # T x W x L, nominal quarters, rough board feet, and the glue-up flag. A view of
        # ``wood_surfaces``, ``framing`` and ``stair_finish`` for everything it shares with
        # them (the rows say which, ``also_in_*``); the stools and shelf boards are its own
        # and are unpriced by design — the fabrication labour is a prices.toml allowance and
        # the stock is owner-milled (→ takeoff/hardwood.py, ``haus millwork``).
        "hardwood": hardwood_takeoff(model),
        "openings": opening_takeoff(model),
        "stair_finish": stair_finish_takeoff(model),
        # Finish treads, winder blanks and landings by the piece (→ takeoff/stairs.py).
        "stair_treads": stair_tread_takeoff(model),
        # A spiral stair bought whole.
        "stair_kits": stair_kit_takeoff(model),
        "footing_bedding": footing_bedding_takeoff(model),
        # The over-dig and the wall drain columns: cut, haul, backfill, cap, stone, fabric.
        "excavation": excavation_takeoff(model),
        # Escape wells and concrete-wall window bucks (#172).
        "window_wells": window_well_takeoff(model),
        "pipe_runs": pipe_run_takeoff(model),
        # Fittings by the piece, counted off the runs' own 3D polylines and the drainage
        # graph — not estimated. Kept separate so [pipe_runs]'s drain/vent $/LF rates
        # price bare pipe only, not a share of fittings (→ #62).
        "pipe_fittings": fitting_takeoff(model),
        # The supply system's protection budget, which no section could see before
        # `PipeAccessory` existed: valves and preventers by the piece, and the loose
        # gasket/bracket/foam kits that go in with them.
        "plumbing_specialties": plumbing_specialties_takeoff(model),
        # Plus the attic's blown-fill depth markers, each (R303.1.1.1, takeoff/attic_markers).
        "install_parts": install_parts_takeoff(model) + depth_marker_rows(model),
        # Hot-water line insulation by the foot (R403.4.2). A field on the run, so it
        # cannot drift out of length with the pipe it sleeves.
        "pipe_insulation": pipe_insulation_takeoff(model),
        # Heater cable by the foot, the electrical twin of the row above. Kept apart
        # because a traced AND lagged run is the normal outdoor spec in this climate,
        # and one blended row cannot say that.
        "freeze_protection": freeze_protection_takeoff(model),
        # Refrigerant sets, one row each: the kit ordered (→ resolve/linesets.py, #139).
        "linesets": lineset_takeoff(model),
        # A burner's flue and intake, one row each: the supports the maker spaces (#179).
        "appliance_vents": appliance_vent_takeoff(model),
        "ducts": duct_takeoff(model),
        # Elbows by the piece off the ducts' own 3D polylines, the same derivation
        # [pipe_fittings] uses. Only possible since DuctRun gained elevations: a plan
        # polyline has no riser to turn at, so every one of these was invisible.
        "duct_fittings": duct_fitting_takeoff(model),
        # Duct wrap by the foot. An uninsulated outdoor-air duct through conditioned space
        # sweats, so this is not a finish line — it is why the ceiling below stays dry.
        "duct_insulation": duct_insulation_takeoff(model),
        # Every other part, hanger and the sealant on a run (#114, → takeoff/duct_parts.py).
        "duct_parts": _part_price_keys(duct_part_takeoff(model)),
        "duct_supports": duct_support_takeoff(model),
        "duct_sealing": duct_sealing_takeoff(model),
        # A hung machine's trapeze (→ takeoff/equipment_hangers.py).
        "equipment_hangers": equipment_hanger_takeoff(model),
        # Metal-wall sleeves, boots, inlets, blocks and strut (#142).
        "wall_penetrations": wall_penetration_takeoff(model),
        # The bead in a round column's reveal ring and its bed (Post.top).
        "column_trim": column_trim_takeoff(model),
        "sleeves": sleeve_takeoff(model),
        "conductors": conductor_takeoff(model),
        "railings": railing_takeoff(model),
        # The rainscreen's base closure, by the lineal foot — the solids sweep counts the
        # strip, but in cubic feet, which is not how it is bought.
        "bug_screens": bug_screen_takeoff(model),
        # Stormwater by the foot and the piece — gutter and leader were billed only as
        # cubic feet of aluminium, which is not how either is bought.
        "drainage": drainage_takeoff(model),
        # Illustrative planting, counted and deliberately unpriced (→ takeoff/planting.py).
        "planting": planting_takeoff(model),
        # The rest of the edge-run family by the foot: fascia, soffit, flashing and the
        # roof's derived formed trim. Same gap as drainage — flashing billed as cubic feet
        # of aluminium is not an order.
        "edge_trim": edge_trim_takeoff(model),
        # Shingle accessories off the RoofingStandard: ice barrier, starter, ridge vent, nails.
        "roofing": roofing_rows(model),
        "cladding_trim": cladding_trim_takeoff(model),
        # Joist/beam tape by the foot of member it covers. Neither `framing` (sticks by
        # profile, house-wide) nor `structural_solids` (beams by the yard) can address
        # "the two garden decks' joists", so nothing could bill the membrane that keeps
        # water out of a built-up beam's ply seams.
        "member_protection": member_protection_takeoff(model),
        # Firestop sealant by the foot of fireblock penetration; the sheet is in sheet_goods.
        "fireblock_sealant": fireblock_sealant_takeoff(model),
        # Beads and LED shadow-gap beads by the LF, off the DrywallStandard (#103).
        "drywall_trims": drywall_trim_rows(model),
        # Painted base and casing by the LF, off the PaintStandard's trim system (#113).
        "trim_paint": trim_paint_rows(model),
    })


#: Sections whose rows name a ``material`` a mill may have to make (``custom_milled``).
_MILLED_SECTIONS = ("interior_trim", "countertops", "wood_surfaces", "envelope_layers",
                    "sheet_goods")


#: Sections whose rows ``cost_facts``, ``solid_sections`` and the bids file by material.
_MATERIAL_TRADE_SECTIONS = ("structural_solids", "envelope_layers", "sheet_goods",
                            "framing_by_size", "wall_structure", "construction_returns",
                            "wood_surfaces")


def _with_trade_facts(model: ResolvedModel, bom: dict[str, Any]) -> dict[str, Any]:
    """Stamp the material facts ``cost_facts`` files a row by, which the row builders do not
    carry: ``custom_milled`` (the stock is milled to order, so the mill supplies it) and a
    floor finish's ``floor_hatch`` — its own, or for a layer under it, its floor's. A stated
    ``Material.trade`` rides beside them, unexported (``STATED_TRADE``)."""
    materials = {item.tag: item for item in model.plan.library.materials}
    stated = stated_trades(model.plan.library)
    for section in _MATERIAL_TRADE_SECTIONS if stated else ():
        for row in bom.get(section) or ():
            ref = str(row.get("material") or row.get("structure_material") or "").lower()
            if ref in stated:
                row[STATED_TRADE] = {ref: stated[ref]}
    for section in _MILLED_SECTIONS:
        for row in bom.get(section) or ():
            material = materials.get(str(row.get("material") or row.get("key") or ""))
            if material is not None and material.requires_custom_milling:
                row["custom_milled"] = True
    for row in bom.get("floor_finishes") or ():
        floor = materials.get(str(row.get("under") or row.get("finish") or ""))
        if floor is not None and floor.hatch:
            row["floor_hatch"] = floor.hatch
    return bom
