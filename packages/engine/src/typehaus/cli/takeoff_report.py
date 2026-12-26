"""The printers behind `haus takeoff`'s text report (split from :mod:`cmd_takeoff`)."""

from __future__ import annotations

from rich.console import Console
from rich.markup import escape

from typehaus.cli._shared import console


def _unpriced_note(estimate: dict) -> str:
    """The headline's own caveat: a total that silently omits unpriced rows reads as a saving."""
    n = len(estimate.get("unpriced") or [])
    return f"  [yellow]— excludes {n} unpriced row group(s)[/yellow]" if n else ""


def print_price_gaps(estimate: dict, console: Console, limit: int | None = None) -> None:
    """What prices.toml and the takeoff do not share, by name: a mistyped key is in both lists."""
    def names(rows: list[dict]) -> str:
        shown = rows if limit is None else rows[:limit]
        more = len(rows) - len(shown)
        return escape(", ".join(f"{row['section']}:{row['key']}" for row in shown)) + (
            f" and {more} more (haus takeoff names them all)" if more else "")

    if missing := estimate["unpriced"]:
        console.print(f"  [yellow]{len(missing)} unpriced row group(s), to add to "
                      f"prices.toml: {names(missing)}[/yellow]")
    # A price with no quantity does not make the total wrong, so it is dim.
    if unused := estimate.get("unused_price_rows") or []:
        console.print(f"  [dim]{len(unused)} price row(s) with no quantity, such as a renamed "
                      r"key, a deleted element or a deliberate revert (declare it in "
                      rf"\[retired]): {names(unused)}[/dim]")


def _print_driver_overlaps(estimate: dict, console: Console) -> None:
    """Driven allowances measured off BOM rows another section also priced.

    Not an error and deliberately not silent. [allowances]'s one rule is that an allowance
    must be scope no other section prices; this is the only automatic check of that rule.
    It cannot decide:
    measuring a roof vent mat off the standing seam's square footage is right, and billing
    the standing seam twice is wrong, and the two are the same shape. It names them so a
    reader can look at the one line where it matters.
    """
    overlaps = estimate.get("driver_overlaps") or []
    if not overlaps:
        return
    console.print(f"  [yellow]{len(overlaps)} driven allowance(s) measured off rows another "
                  f"section prices — confirm each is a MEASUREMENT, not a second "
                  f"bill:[/yellow]")
    for finding in overlaps:
        parts = []
        for name, keys in finding["sections"].items():
            # Truncated on purpose: the reader needs to know WHICH SECTION, not to read 14
            # window types. The full list is in the --json payload's `driver_overlaps`.
            shown = ", ".join(keys[:3])
            more = f" +{len(keys) - 3}" if len(keys) > 3 else ""
            parts.append(f"{name} ({shown}{more})")
        console.print(f"    [yellow]{finding['item']} <- {'; '.join(parts)}[/yellow]")


# Sections whose full-detail rows this rollup never speaks for — the giant nested payloads
# (`cost_estimate`, `space_summary`) get their own compact treatment below rather than a
# meaningless "N keys" line.
_SUMMARY_SKIP = {"cost_estimate", "space_summary", "floor_areas"}


def _print_floor_areas(payload: dict, console: Console) -> None:
    """CFA (the energy code's) beside finished area (an assessor's): two different questions."""
    areas = payload["floor_areas"]
    left_out = ", ".join(areas["unfinished_rooms"]) or "none"
    console.print(f"[bold]Floor area[/bold]  {areas['conditioned_ft2']:,.0f} ft2 conditioned; "
                  f"{areas['finished_ft2']:,.0f} ft2 finished (ANSI Z765-style: "
                  f"{areas['finished_above_grade_ft2']:,.0f} above grade + "
                  f"{areas['finished_below_grade_ft2']:,.0f} below; unfinished: {left_out})")


def _print_run_schedule(rows: list, console: Console) -> None:
    """The routing schedule, worst detour first.

    Printed as one line per run rather than grouped, because the reader is looking for the
    single run to go and look at. ``ratio`` is developed / straight-line-3D; a blank one is
    a run whose endpoints are too close together to grade (see ``runs.MIN_STRAIGHT_FT``),
    not a run that scored zero.
    """
    total = sum(float(row["developed_ft"]) for row in rows)
    console.print(f"[bold]Run schedule[/bold]  ({len(rows)} runs / {total:,.0f} LF developed; "
                  "developed · plan · rise · straight · ratio · elbows)")
    console.print(f"  [dim]{'tag':<24}{'kind':<8}{'dev':>7}{'plan':>7}{'rise':>7}"
                  f"{'strt':>7}{'ratio':>7}{'elb':>5}  cost[/dim]", soft_wrap=True)
    for row in rows:
        ratio = f"{row['ratio']:.2f}" if row["ratio"] is not None else "—"
        low, high = row.get("cost_low"), row.get("cost_high")
        if low is None:
            key = row.get("price_key", "?")
            cost = f"[dim]unpriced ({key})[/dim]" if "price_key" in row else ""
        elif abs(high - low) < 0.005:
            cost = f"${low:,.0f}"
        else:
            cost = f"${low:,.0f} – ${high:,.0f}"
        console.print(f"  {row['tag']:<24}{row['kind']:<8}"
                      f"{row['developed_ft']:>7.1f}{row['plan_ft']:>7.1f}"
                      f"{row['rise_ft']:>7.1f}{row['straight_ft']:>7.1f}"
                      f"{ratio:>7}{row['elbows']:>5}  {cost}", soft_wrap=True)


def _print_takeoff_summary(payload: dict, console: Console) -> None:
    """`haus takeoff --summary` — a compact, context-window-sized BOM rollup for agents (#52).

    Same argument as ``cli/digest.py``'s ``print_summary`` (``haus ls --summary``): the full
    per-row dump is ~1,363 lines / ~860KB on catlin, and most agent workflows only need "how
    many, and how much" per section, not every row. Sourced straight from the same payload
    the full/--json modes print, so it can never disagree with them about a count or a total.
    """
    _print_floor_areas(payload, console)
    console.print("[bold]Bill of materials summary[/bold]  (rows/keys per section)")
    total_rows = 0
    section_count = 0
    for name, value in payload.items():
        if name in _SUMMARY_SKIP:
            continue
        if isinstance(value, list):
            count, unit = len(value), "rows"
        elif isinstance(value, dict):
            count, unit = len(value), "keys"
        else:
            continue
        total_rows += count
        section_count += 1
        console.print(f"  {name:<22} {count:>5} {unit}")
    console.print(f"  [dim]{section_count} sections, {total_rows} rows/keys total[/dim]")
    estimate = payload.get("cost_estimate")
    if estimate is None:
        return
    console.print("[bold]Cost sections[/bold]  (from prices.toml; rows priced · subtotal)")
    for name, section in estimate["sections"].items():
        aside = "" if section.get("in_total", True) else "  [dim](beside the total)[/dim]"
        console.print(f"  {name:<22} {len(section['rows']):>5} rows  "
                      f"{section['subtotal_fmt']}{aside}")
    console.print(f"  [bold]construction total: {estimate['total_fmt']}[/bold]"
                  f"{_unpriced_note(estimate)}")
    if estimate.get("excluded_sections"):
        console.print(f"  [bold]with furnishings: {estimate['grand_total_fmt']}[/bold]")
    _print_provenance(estimate, console)
    print_price_gaps(estimate, console, limit=10)


def _print_basis(estimate: dict) -> None:
    """material / labour / merged, and whether the file actually declared its basis.

    A total that does not say what it includes is the difference between a homeowner's
    shopping list and a contractor's bid.
    """
    net = estimate["bid"]["net"]
    if not estimate.get("basis_declared"):
        console.print(r"  [yellow]no \[basis] table in prices.toml — every section is "
                      "assumed material-only[/yellow]")
    console.print(f"  [dim]basis: material {net['fmt']['material']} · "
                  f"labour {net['fmt']['labour']} · "
                  f"merged (installed, split unknown) {net['fmt']['merged']}[/dim]")


def _print_provenance(estimate: dict, console: Console) -> None:
    """What the total rests on: dollars by kind and age, then the rows worth a look."""
    from rich.markup import escape

    from typehaus.pricing.price_provenance import UNDATED

    facts = estimate.get("provenance")
    if not facts:
        return
    for notice in facts["notices"]:
        console.print(f"  [bold yellow]price sheets: {escape(notice)}[/bold yellow]")
    whole = estimate["total"]["high"] or 1.0

    def shares(table: dict) -> str:
        return " · ".join(f"{name} {slot['high'] / whole:.0%}" for name, slot in table.items())

    anchor = f" at {facts['as_of']}" if facts["as_of"] else ""
    console.print("  [bold]what these prices rest on[/bold]  "
                  f"[dim](share of the high total; {facts['sheets']} sheets{anchor})[/dim]")
    console.print(f"    source: {shares(facts['by_kind'])}")
    console.print(f"    age:    {shares(facts['by_age'])}")
    material = sum(slot["rows"] for slot in facts["material_only"].values())
    flags = [f"{material} material-only rows" if material else "",
             f"{len(facts['undated'])} rows {UNDATED}" if facts["undated"] else ""]
    if any(flags):
        console.print(f"    [dim]{' · '.join(flag for flag in flags if flag)}[/dim]")
    for row in facts["expired"]:
        who = f" from {row['seller']}" if row["seller"] else ""
        console.print(f"    [yellow]expired {row['valid_until']}: "
                      f"{escape(row['section'] + ':' + row['key'] + who)}[/yellow]")
    for row in facts["ties"]:
        console.print(f"    [yellow]tie on {escape(row['section'] + ':' + row['key'])}: "
                      f"{escape(', '.join(row['files']))} (the last is used)[/yellow]")


def _print_likely(estimate: dict) -> None:
    """Where the total probably lands: the plain low and high need every row to go one way."""
    likely = estimate["likely"]["bid"]
    if likely["high"] > likely["low"]:
        console.print(f"  [bold]likely total[/bold] ${likely['low']:,.0f} – "
                      f"${likely['high']:,.0f}, middle ${likely['mid']:,.0f}  "
                      "[dim](p25 to p90; the total above adds every low, then every high)[/dim]")


def _print_bid_ladder(estimate: dict) -> None:
    """The five stages, each on its own line — never folded into a section subtotal."""
    stages = [row for row in estimate["bid"]["stages"]
              if row["low"] or row["high"] or row["label"] in ("subtotal_net", "total")]
    if len(stages) <= 2:
        return  # nothing but net and total: the house declares no adjustments
    console.print("  [bold]bid ladder[/bold]")
    for row in stages:
        rate = f"  [dim]({row['rate'] * 100:.3g}%)[/dim]" if row.get("rate") else ""
        console.print(f"    {row['label']:<18} {row['fmt']}{rate}")
    untaxed = estimate["bid"]["untaxed_merged"]
    if untaxed["high"]:
        console.print(f"    [dim]sales tax could not reach ${untaxed['low']:,.0f}–"
                      f"${untaxed['high']:,.0f} of merged material+labour[/dim]")
    # Said out loud for the same reason: a tax stage that skips a third of the material base
    # is one nobody can check unless it names what it skipped and why.
    paid = estimate["bid"].get("material_tax_already_paid") or {}
    if paid.get("high"):
        console.print(f"    [dim]sales tax skipped ${paid['low']:,.0f}–${paid['high']:,.0f} of "
                      f"material already priced tax-inclusive[/dim]")


def _print_per_sf(estimate: dict) -> None:
    per_sf = estimate.get("per_sf")
    if not per_sf:
        return
    areas = estimate["areas"]
    for name, value in sorted(per_sf["total"].items()):
        console.print(f"  ${value['low']:,.0f}–${value['high']:,.0f} / {name} sf "
                      f"[dim]({areas[name]:,.0f} sf)[/dim]")


#: Payload keys the text report prints itself, or that are not a bill section.
_SHOWN_OR_NOT_A_SECTION = frozenset({
    "framing", "framing_bom", "framing_by_size", "fabricated_members", "floor_heat",
    "sheet_goods", "structural_solids", "steel_members", "reinforcement",
    "construction_returns", "sill_gaskets", "glazing_panels", "glazing_trim", "hardware",
    "placeables", "electrical_devices", "countertops", "interior_trim", "wood_surfaces",
    "panel_schedule", "service_load", "conduit", "solar", "solar_modules", "backup_power",
    "luminaire_schedule", "light_runs", "lighting_load", "floor_areas",
    "unmodeled_procurement", "cost_estimate", "space_summary", "runs",
})


def _print_unshown_sections(payload: dict, console: Console) -> None:
    """Name the non-empty sections this text report leaves to ``--json``."""
    from typehaus.takeoff.labels import SECTION_LABELS

    unshown = [SECTION_LABELS.get(key, key.replace("_", " ").capitalize())
               for key, value in payload.items()
               if value and key not in _SHOWN_OR_NOT_A_SECTION]
    if unshown:
        console.print(f"[bold]Not listed above[/bold] (--json carries them): "
                      f"{', '.join(unshown)}", soft_wrap=True)
