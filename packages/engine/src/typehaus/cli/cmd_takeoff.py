"""`haus takeoff` — the resolved bill of materials, optionally costed.

Registered onto the shared app in :mod:`typehaus.cli._shared`; see that module for why
command bodies keep their imports inside the function.
"""

from __future__ import annotations

from pathlib import Path

import typer

from typehaus.cli._shared import (
    _print_findings,
    _resolve_house,
    app,
    console,
    house_files,
)
from typehaus.cli.takeoff_report import (
    _print_basis,
    _print_bid_ladder,
    _print_driver_overlaps,
    _print_floor_areas,
    _print_per_sf,
    _print_provenance,
    _print_run_schedule,
    _print_takeoff_summary,
    _unpriced_note,
    print_price_gaps,
)
from typehaus.findings import Severity
from typehaus.model.nec import NEC
from typehaus.resolve.strap_braces import STRAP_CATEGORY


@app.command()
def takeoff(
    house: Path | None = typer.Argument(None),
    as_json: bool = typer.Option(False, "--json"),
    summary: bool = typer.Option(False, "--summary",
                                 help="compact per-section counts + $ rollup (#52), instead "
                                      "of the full per-row dump"),
    csv: Path | None = typer.Option(
        None, "--csv", help="Also write the priced estimate as a CSV at this path "
                            "(the RSMeans / Craftsman / Buildertrend intake artifact)."),
    runs: bool = typer.Option(False, "--runs",
                              help="per-run routing schedule (pipe/duct/conduit): developed "
                                   "vs straight length, ratio, elbows, cost — worst first"),
    strict: bool = typer.Option(False, "--strict",
                                help="exit 1 when any BOM row group has no prices.toml row"),
) -> None:
    """Report the resolved bill of materials: framing, solids, sheet goods, glazing,
    hardware, placeables, and radiant floor heat.

    If the house supplies a ``prices.toml`` (user-authored — Type:Haus ships none; see
    :mod:`typehaus.cli.prices` for the format), the report adds a $ / $-range cost
    estimate that is explicit about which rows it could not price.
    """
    payload = _takeoff(house, as_json, summary, csv, runs)
    unpriced = (payload.get("cost_estimate") or {}).get("unpriced") or []
    if strict and unpriced:
        console.print(f"[red]--strict: {len(unpriced)} unpriced row group(s)[/red]")
        raise typer.Exit(1)


def _floor_areas(model) -> dict:
    """CFA and finished area, reported beside the bill; neither drives a quantity."""
    from typehaus.resolve.conditioned_area import SF_PER_M2, conditioned_floor_area
    from typehaus.resolve.finished_area import finished_floor_area

    finished = finished_floor_area(model)
    return {"conditioned_ft2": round(conditioned_floor_area(model).area_ft2, 1),
            "finished_ft2": round(finished.area_m2 * SF_PER_M2, 1),
            "finished_above_grade_ft2": round(finished.above_grade_m2 * SF_PER_M2, 1),
            "finished_below_grade_ft2": round(finished.below_grade_m2 * SF_PER_M2, 1),
            "unfinished_rooms": list(finished.excluded_rooms), "basis": finished.basis}


def _takeoff(house: Path | None, as_json: bool, summary: bool, csv: Path | None,
             runs: bool) -> dict:
    import json
    from collections import Counter

    from typehaus.cli.prices import estimate_costs, load_prices
    from typehaus.preferences import load_preferences
    from typehaus.resolve import resolve
    from typehaus.source import load_plan
    from typehaus.takeoff import bill_of_materials
    from typehaus.takeoff.labels import LabelIndex
    from typehaus.takeoff.product_labels import product_labels
    from typehaus.takeoff.runs import run_schedule
    from typehaus.takeoff.solid_sections import exported
    from typehaus.takeoff.tasks import level_index

    d = _resolve_house(house)
    loaded = load_plan(d)
    if loaded.plan is None:
        _print_findings(loaded.findings)
        raise typer.Exit(1)
    with house_files():
        prices = load_prices(d)
        preferences = load_preferences(d)
    model, findings = resolve(loaded.plan)
    if any(finding.severity is Severity.ERROR for finding in findings):
        _print_findings(findings)
        raise typer.Exit(1)
    framing = Counter(f"{member.category}:{member.profile}" for member in model.all_members()
                      if member.category != STRAP_CATEGORY)
    bom = bill_of_materials(model, preferences=preferences)
    framing_bom = bom["framing"]
    framing_by_size = bom["framing_by_size"]
    radiant = bom["floor_heat"]
    payload = {"framing": dict(sorted(framing.items())),
               "framing_bom": framing_bom, "framing_by_size": framing_by_size,
               "fabricated_members": bom["fabricated_members"],
               "structural_solids": exported(bom["structural_solids"]),
               "steel_members": bom["steel_members"],
               "reinforcement": bom["reinforcement"],
               "floor_heat": radiant, "sheet_goods": bom["sheet_goods"],
               "construction_returns": bom["construction_returns"],
               "sill_gaskets": bom["sill_gaskets"],
               "glazing_panels": bom["glazing_panels"],
               "glazing_trim": bom["glazing_trim"],
               "hardware": bom["hardware"],
               "placeables": bom["placeables"],
               "electrical_devices": bom["electrical_devices"],
               "panel_schedule": bom["panel_schedule"],
               "service_load": bom["service_load"],
               "conduit": bom["conduit"],
               "conduit_fittings": bom["conduit_fittings"],
               "electrical_boxes": bom["electrical_boxes"],
               "electrical_labels": bom["electrical_labels"],
               "grounding": bom["grounding"],
               "grounding_conductors": bom["grounding_conductors"],
               "solar": bom["solar"],
               # The priced by-product view beside the summary dict — a section the payload
               # drops is invisible to the estimate and to `haus variants compare`.
               "solar_modules": bom["solar_modules"],
               "backup_power": bom["backup_power"],
               "luminaire_schedule": bom["luminaire_schedule"],
               "lighting_controls": bom["lighting_controls"],
               "light_runs": bom["light_runs"],
               "light_run_materials": bom["light_run_materials"],
               "track_lighting_materials": bom["track_lighting_materials"],
               "lighting_load": bom["lighting_load"],
               # Same argument as lighting_controls above: a section the CLI drops is
               # invisible to the estimate and to variant compare.
               "data_devices": bom["data_devices"],
               "data_raceways": bom["data_raceways"],
               "poe_budget": bom["poe_budget"],
               # Forwarded here rather than left in bill_of_materials only: a section the
               # CLI drops is invisible to the estimate and to `haus variants compare`.
               "floor_finishes": bom["floor_finishes"],
               "envelope_layers": bom["envelope_layers"],
               "wall_structure": bom["wall_structure"],
               "wood_surfaces": bom["wood_surfaces"],
               "shelving": bom["shelving"],
               # Work surfaces by the square foot. Printed below rather than only
               # forwarded: it is the one section a kitchen conversation is about.
               "countertops": bom["countertops"],
               "interior_trim": bom["interior_trim"],
               # The custom-milling schedule. Forwarded but not PRINTED here: `haus millwork` is
               # its own command with the mill's own column set, and repeating a 17-row cut
               # list inside the BOM dump would bury the sections a builder reads.
               "hardwood": bom["hardwood"],
               "openings": bom["openings"],
               "stair_finish": bom["stair_finish"],
               "stair_treads": bom["stair_treads"],
               "stair_kits": bom["stair_kits"],
               "footing_bedding": bom["footing_bedding"],
               "excavation": bom["excavation"],
               "window_wells": bom["window_wells"],
               "pipe_runs": bom["pipe_runs"],
               "pipe_fittings": bom["pipe_fittings"],
               "plumbing_specialties": bom["plumbing_specialties"],
               "install_parts": bom["install_parts"],
               "pipe_insulation": bom["pipe_insulation"],
               "freeze_protection": bom["freeze_protection"],
               "linesets": bom["linesets"],
               "appliance_vents": bom["appliance_vents"],
               "ducts": bom["ducts"],
               "duct_fittings": bom["duct_fittings"],
               "duct_insulation": bom["duct_insulation"],
               "duct_parts": bom["duct_parts"],
               "duct_supports": bom["duct_supports"],
               "duct_sealing": bom["duct_sealing"],
               "equipment_hangers": bom["equipment_hangers"],
               "wall_penetrations": bom["wall_penetrations"],
               "column_trim": bom["column_trim"],
               "sleeves": bom["sleeves"],
               "conductors": bom["conductors"],
               "railings": bom["railings"],
               "bug_screens": bom["bug_screens"],
               "drainage": bom["drainage"],
               # Counted, unpriced by design: every row lands in the estimate's `unpriced`.
               "planting": bom["planting"],
               "edge_trim": bom["edge_trim"],
               "roofing": bom["roofing"],
               "cladding_trim": bom["cladding_trim"],
               "member_protection": bom["member_protection"],
               "fireblock_sealant": bom["fireblock_sealant"],
               "drywall_trims": bom["drywall_trims"],
               "trim_paint": bom["trim_paint"]}
    # Opt-in because it is a per-RUN view, not a bill: 111 rows that group into the dozen
    # `pipe_runs`/`ducts`/`conduit` lines already in the payload. Carried in `--json` too
    # when asked for, so the before/after diff a reroute is judged on is machine-readable.
    payload["floor_areas"] = _floor_areas(model)
    # Decision #47: what the bill knowingly leaves out.
    from typehaus.takeoff.unmodeled import unmodeled_procurement

    payload["unmodeled_procurement"] = unmodeled_procurement(model)
    if runs:
        payload["runs"] = run_schedule(model, prices)
    if prices is not None:
        # $/sf needs a denominator, and the only honest ones are the space summary's:
        # conditioned area is what the energy code grades, gross is what a builder means
        # by "$/sf". Both come from the model, neither from a constant.
        from typehaus.server.space_summary import build_space_summary, estimate_areas

        space_summary = build_space_summary(model)["overall"]
        areas = estimate_areas(model)
        payload["cost_estimate"] = estimate_costs(bom, prices, areas,
                                                  product_labels(loaded.plan),
                                                  LabelIndex.from_plan(loaded.plan),
                                                  level_of=level_index(model))
        payload["space_summary"] = space_summary
    if csv is not None:
        if prices is None:
            console.print("[red]--csv needs prices: this house has no prices.toml "
                          "or price sheets[/red]")
            raise typer.Exit(2)
        from typehaus.emit.csv_writer import write_csv
        from typehaus.takeoff.costs import load_costs
        from typehaus.takeoff.estimate_csv import ESTIMATE_COLUMNS, estimate_rows

        rows = estimate_rows(payload["cost_estimate"], load_costs(d))
        written = write_csv(csv, ESTIMATE_COLUMNS, rows)
        console.print(f"wrote {written} ({len(rows)} rows)", soft_wrap=True)
    if as_json:
        console.print_json(json.dumps(payload))
        return payload
    if runs:
        _print_run_schedule(payload["runs"], console)
        return payload
    if summary:
        _print_takeoff_summary(payload, console)
        return payload
    _print_floor_areas(payload, console)
    if payload["unmodeled_procurement"]:
        console.print("[bold]Unmodelled procurement[/bold]  (left out of every section below)")
        gaps: dict[tuple[str, str], int] = {}
        for gap in payload["unmodeled_procurement"]:
            key = (gap["item"], gap["reason"])
            gaps[key] = gaps.get(key, 0) + gap["units"]
        for (item, reason), units in gaps.items():
            console.print(f"  {item}: {units} units ({reason})")
    console.print("[bold]Framing bill of materials[/bold]  (size · type: pieces / lineal ft)")
    for row in framing_bom:
        buckets = ", ".join(f"{b['count']}×{b['label']}" for b in row["stock"])
        bf = f" · {row['board_feet']} bf" if row["board_feet"] else ""
        # Two "2x6 plate" rows are two purchases when one is DF-L: say which.
        category = (f"{row['category']} {row['material']}" if row.get("material")
                    and ":" not in str(row["profile"]) else row["category"])
        console.print(f"  {row['profile']:>18} {category:<18} "
                      f"{row['pieces']:>4} pc / {row['cut_length_ft']:>7.1f} LF cut "
                      f"[{buckets}]{bf}")
    if payload["fabricated_members"]:
        # Not a quantity section: every piece here is already billed in the cut list above.
        # It states what a made-to-order member has to be BUILT to — see takeoff/fabrication.
        console.print("[bold]Fabrication schedule[/bold]  (made to length, not cut from stock)")
        for row in payload["fabricated_members"]:
            spacing = f" @ {row['spacing_in']:g}\" o.c." if row["spacing_in"] else ""
            console.print(f"  {row['floor']} {row['profile']} {row['category']}"
                          f"{spacing}: {row['pieces']:>3} @ "
                          f"{row['overall_length_ft_in']} overall")
            if row["clear_span_ft_in"]:
                seats = " / ".join(f"{v:g}\"" for v in (row["bearing_low_in"],
                                                       row["bearing_high_in"])
                                   if v is not None)
                console.print(f"      clear span {row['clear_span_ft_in']}, "
                              f"{row['depth_in']:g}\" deep, bearing {seats}"
                              + (f", {row['chord_clear_opening_in']:g}\" clear chord to chord"
                                 if row["chord_clear_opening_in"] else ""))
    console.print("[bold]Framing rollup by size[/bold]")
    for row in framing_by_size:
        bf = f" · {row['board_feet']} bf" if row["board_feet"] else ""
        console.print(f"  {row['profile']:>18}: {row['pieces']:>4} pc / "
                      f"{row['order_length_ft']:>5} LF ordered{bf}")
    if radiant:
        console.print("[bold]Radiant floor heat[/bold]")
        for zone in radiant:
            console.print(f"  {zone['tag']} ({zone['system']}): {zone['wire_length_ft']:.1f} LF")
    if payload["sheet_goods"]:
        console.print("[bold]Sheet goods (panels)[/bold]")
        for item in payload["sheet_goods"]:
            console.print(f"  {item['scope']}: {item['sheets']} sheets {item['sheet']} of "
                          f"{item['thickness_in']}\" {item['material']} "
                          f"({item['net_area_sqft']} sf net"
                          + (f", {item['rips']} cut pieces laid" if item.get("rips") else "")
                          + ")")
    if payload["structural_solids"]:
        console.print("[bold]Structural solids (concrete + standalone structure)[/bold]")
        for item in payload["structural_solids"]:
            assembly = f" · {item['assembly']}" if item["assembly"] else ""
            console.print(f"  {item['category']}{assembly}: {item['count']} × / "
                          f"{item['volume_cubic_yards']} cy")
    if payload["steel_members"]:
        console.print("[bold]Rolled steel members (by the foot of the section)[/bold]")
        for item in payload["steel_members"]:
            console.print(f"  {item['size']}: {item['count']} × / "
                          f"{item['length_ft']} LF")
    if payload["reinforcement"]:
        console.print("[bold]Reinforcing steel (cut length = placed + laps + hooks)[/bold]")
        total_lb = 0.0
        pieces = 0
        for item in payload["reinforcement"]:
            coating = f" {item['coating']}" if item["coating"] else ""
            total_lb += float(item["weight_lb"])
            pieces += int(item["pieces"])
            console.print(f"  {item['bar']}{coating} in {item['scope']}: {item['pieces']} pc / "
                          f"{item['length_ft']} LF cut ({item['placed_length_ft']} placed + "
                          f"{item['lap_length_ft']} lap + {item['hook_length_ft']} hook) / "
                          f"{item['weight_lb']} lb")
        console.print(f"  [dim]total {pieces:,} pieces, {total_lb:,.0f} lb "
                      f"({total_lb / 2000.0:.2f} ton)[/dim]")
    if payload["construction_returns"]:
        console.print("[bold]Construction returns (#45 pre-framing laps)[/bold]")
        for item in payload["construction_returns"]:
            console.print(f"  {item['category']} ({item['material']}): "
                          f"{item['count']} × / {item['length_ft']} LF")
    if payload["sill_gaskets"]:
        console.print("[bold]Sill seal (under the bearing plates)[/bold]")
        for item in payload["sill_gaskets"]:
            console.print(f"  {item['product']} ({item['thickness_in']}\" compressed): "
                          f"{item['count']} × / {item['length_ft']} LF")
    if payload["glazing_panels"]:
        console.print("[bold]Glazing panels (4x8 sheets)[/bold]")
        for item in payload["glazing_panels"]:
            console.print(f"  {item['assembly']}: {item['sheets']} sheets / "
                          f"{item['panels']} panel(s) ({item['net_area_sqft']} sf net)")
    if payload["glazing_trim"]:
        console.print("[bold]Glazing trim (aluminium extrusion)[/bold]")
        for item in payload["glazing_trim"]:
            weep = " · weep holes" if item["weep_holes"] else ""
            console.print(f"  {item['profile']}-channel ({item['material']}): "
                          f"{item['count']} × / {item['length_ft']} LF{weep}")
    if payload["hardware"]:
        console.print("[bold]Hardware[/bold]  (count · part: basis)")
        for item in payload["hardware"]:
            size = f" {item['size']}" if item["size"] else ""
            console.print(f"  {item['count']:>5} {item['unit']:<5} "
                          f"{item['part_number']}{size} — {item['description']}")
            console.print(f"        [dim]{item['basis']}[/dim]")
    if payload["placeables"]:
        console.print("[bold]Fixtures, appliances & furniture[/bold]  "
                      "(count · type: domain · storey)")
        for item in payload["placeables"]:
            console.print(f"  {item['count']:>5} ea    {item['type']} — "
                          f"{item['domain']} · {item['storey']}")
    if payload["electrical_devices"]:
        console.print("[bold]Electrical devices[/bold]  (count · kind: type)")
        for item in payload["electrical_devices"]:
            label = item["name"] or item["type"]
            nema = f" NEMA {item['nema']}" if item["nema"] and item["nema"] not in label else ""
            console.print(f"  {item['count']:>5} ea    {item['kind']}: {label}{nema}")
    if payload["countertops"]:
        console.print("[bold]Countertops[/bold]  (material · net area · the run it covers)")
        for item in payload["countertops"]:
            stools = item.get("stools") or []
            extra = f" + stools {', '.join(stools)}" if stools else ""
            if item.get("returns"):
                extra += f" + returns {', '.join(item['returns'])}"
            console.print(f"  {item['net_area_sqft']:>7} sf   {item['material']:<16} "
                          f"{item['length_ft']} LF · {', '.join(item['tops'])}{extra}")
    if payload["interior_trim"]:
        console.print("[bold]Base and door casing[/bold]  (kind · material · LF · pieces)")
        totals: dict[tuple[str, str], list[float]] = {}
        for item in payload["interior_trim"]:
            slot = totals.setdefault((item["kind"], item["material"]), [0.0, 0])
            slot[0] += item["length_ft"]
            slot[1] += item["pieces"]
        for (kind, material), (length, pieces) in sorted(totals.items()):
            console.print(f"  {length:>8.1f} LF  {kind:<12} {material:<24} {int(pieces)} pcs")
    if payload["wood_surfaces"]:
        console.print("[bold]Wood surfaces by species[/bold]  (species · material · kind)")
        for item in payload["wood_surfaces"]:
            if item.get("net_area_sqft") is not None:
                qty = (f"{item['net_area_sqft']} sf net / "
                       f"{item['order_area_sqft']} sf order")
            else:
                qty = (f"{item['count']} pc / {item['order_length_ft']} LF ordered")
            bf = f" · {item['board_feet']} bf" if item.get("board_feet") else ""
            console.print(f"  {str(item['species'] or '?'):>9} · {item['material']:<14} "
                          f"{item['kind']:<20} {qty}{bf}")
    if payload["panel_schedule"]:
        load = payload["service_load"]
        console.print(f"[bold]Panel schedule[/bold]  ({len(payload['panel_schedule'])} circuits; "
                      f"demand {load['demand_amps']}A of {load['service_amps']}A service, "
                      f"{load['panel_rating_amps']}A panel"
                      + ("" if load["within_service"] else " — [red]OVER[/red]") + ")")
        for row in payload["panel_schedule"]:
            flags = "".join((" GFCI" if row["gfci"] else "",
                             f" {row['backup_tier'].upper()}" if row["backup_tier"]
                             else "",
                             " SOURCE" if row["source"] else ""))
            console.print(f"  {row['circuit']:<16} {row['breaker_amps']:>3}A/{row['poles']}p "
                          f"{row['connected_va']:>7,.0f} VA{flags} — {row['description']}")
    if payload["conduit"]:
        console.print("[bold]Conduit (EMT trunks)[/bold]")
        for item in payload["conduit"]:
            console.print(f"  {item['trade_size_in']}\": {item['runs']} run(s) / "
                          f"{item['length_ft']} LF — {', '.join(item['tags'])}")
    if payload["solar"]["panels"]:
        solar = payload["solar"]
        kw = solar["total_watts"] / 1000.0
        console.print(f"[bold]Solar[/bold]  {solar['panels']} × "
                      f"{solar['by_product'][0]['product']} = {kw:.2f} kW installed")
    if payload["backup_power"]["components"]:
        console.print("[bold]Backup microgrid[/bold]")
        for item in payload["backup_power"]["components"]:
            console.print(f"  {item['count']:>5} ea    {item['component']}")
            console.print(f"        [dim]{item['basis']}[/dim]")
    runtime = payload["backup_power"]["runtime"]
    if runtime.get("modeled"):
        autonomy, cycle = runtime["autonomy"], runtime["cycle_48h"]
        winter, bridge = runtime["cycle_48h_winter"], runtime["darkness_bridge"]
        hours = autonomy["hours_always_on_only"]
        console.print(f"[bold]Backup runtime[/bold] (estimate)  "
                      f"{autonomy['usable_kwh']:g} kWh usable · always-on tier "
                      + (f"{hours:.1f} h" if hours is not None else "not computable")
                      + f" at {autonomy['battery_w_always_on']:g} W battery-side"
                      + f" · 48h always-on net {cycle['net_kwh_always_on']:+g} summer / "
                        f"{winter['net_kwh_always_on']:+g} Dec kWh"
                      + f" · dark-day bridge needs {bridge['required_kwh']:g} kWh"
                      + f" · surplus tier {cycle['surplus_kwh']:g} summer / "
                        f"{winter['surplus_kwh']:g} Dec kWh")
        console.print(f"        [dim]{runtime['verdict']}[/dim]")
    if payload["luminaire_schedule"]:
        console.print("[bold]Luminaire schedule[/bold]  (mark · qty: description)")
        for row in payload["luminaire_schedule"]:
            qty = (f"{row['count']:>5} ea" if row["count"]
                   else f"{row['length_ft'] or 0:>5.0f} LF")
            photometry = " · ".join(part for part in (
                f"{row['watts']:.0f} W" if row["watts"] else
                (f"{row['watts_per_ft']:.1f} W/ft" if row["watts_per_ft"] else ""),
                f"{row['lumens']:,.0f} lm" if row["lumens"] else "",
                f"{row['cct_k']}K" if row["cct_k"] else "",
                f"CRI {row['cri']}" if row["cri"] else "",
                row["rating"],
            ) if part)
            console.print(f"  {row['mark']:>3}  {qty}    {row['description']}")
            console.print(f"        [dim]{photometry} · {', '.join(row['rooms'])}[/dim]")
        runs = payload["light_runs"]
        if runs["runs"]:
            console.print(f"[bold]LED runs[/bold]  {runs['total_length_ft']} LF total")
            for supply in runs["supplies"]:
                verdict = ("[red]UNDERSIZED[/red]" if supply["adequate"] is False
                           else ("?" if supply["adequate"] is None else "ok"))
                console.print(f"  {supply['psu']}: {supply['length_ft']} LF / "
                              f"{supply['connected_watts']:.0f} W connected, needs "
                              f"{supply['required_watts']:.0f} W at 125% — rated "
                              f"{supply['rated_watts']} W {verdict}")
        load = payload["lighting_load"]
        console.print(f"[bold]Connected lighting load[/bold]  "
                      f"{load['total_connected_va']:,.0f} VA against the "
                      f"{load['allowance_va']:,.0f} VA NEC {NEC.OPTIONAL_GENERAL_LOADS} "
                      f"allowance for {load['conditioned_area_ft2']:,.0f} ft2")
    if prices is not None:
        estimate = payload["cost_estimate"]
        console.print(f"[bold]Cost estimate[/bold]  (from {prices.path.name}; "
                      "user-supplied prices, no defaults shipped)")
        for name, section in estimate["sections"].items():
            aside = "" if section.get("in_total", True) else "  [dim](beside the total)[/dim]"
            console.print(f"  {name}: {section['subtotal_fmt']}{aside}")
            for row in section["rows"]:
                console.print(f"    {row['quantity']:>9,.1f} {row['unit']:<6} "
                              f"{row['key']}: {row['cost_fmt']}")
        console.print(f"  [bold]construction total: {estimate['total_fmt']}[/bold]"
                      f"{_unpriced_note(estimate)}")
        _print_basis(estimate)
        _print_provenance(estimate, console)
        _print_bid_ladder(estimate)
        _print_per_sf(estimate)
        if estimate.get("excluded_sections"):
            console.print(f"  {'+'.join(estimate['excluded_sections'])}: "
                          f"{estimate['excluded_total_fmt']}")
            console.print(f"  [bold]with furnishings: "
                          f"{estimate['grand_total_fmt']}[/bold]")
        print_price_gaps(estimate, console)
        _print_driver_overlaps(estimate, console)
    return payload
