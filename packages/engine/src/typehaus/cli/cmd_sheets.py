"""`haus ls | fmt | render | print` — reading a plan and drawing it.

Split out of :mod:`typehaus.cli.app` by command family: the commands that report on plan
source (``ls``, ``fmt``) and the ones that emit the drawings a human or a jurisdiction reads
(``render``, ``print``). ``print`` is gated on the permit checklist and ``render`` is not,
deliberately — the agent-eyes snapshot loop (#52) has to work on a plan that does not pass
yet, while a permit set that does not pass must not exist.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import typer
from rich.table import Table

from typehaus.cli._shared import _detail, _print_findings, _resolve_house, app, console
from typehaus.findings import GATE_OK


@app.command()
def ls(
    house: Path | None = typer.Argument(None),
    summary: bool = typer.Option(False, help="compact whole-plan digest (#52)"),
) -> None:
    """List plan elements (or a compact agent-friendly digest with --summary)."""
    from typehaus.source import load_plan

    d = _resolve_house(house)
    result = load_plan(d)
    if result.plan is None:
        _print_findings(result.findings)
        raise typer.Exit(1)
    plan = result.plan
    if summary:
        from typehaus.cli.digest import print_summary

        print_summary(plan, console)
        return
    table = Table("storey", "kind", "tag", "detail")
    for storey in plan.storeys:
        for el in plan.storey_elements(storey.tag):
            table.add_row(storey.tag, el.element_kind, el.tag, _detail(el))
    console.print(table)


@app.command()
def fmt(house: Path | None = typer.Argument(None)) -> None:
    """Normalize editable plan files and assign missing uids (WP2.2)."""
    from typehaus.source import fmt_house

    d = _resolve_house(house)
    report = fmt_house(d)
    total = sum(report.values())
    for rel, added in report.items():
        if added:
            console.print(f"  {rel}: +{added} uid(s)")
    console.print(f"[green]fmt ok[/green] — assigned {total} missing uid(s)")


@app.command()
def render(
    house: Path | None = typer.Argument(None),
    view: str = typer.Option(
        "plan", help="plan | site | section | elevation | details | 3d | all (#52 agent eyes)"),
    fmt: str = typer.Option(
        "png", help="png | svg | psd. svg carries named review layers a vector editor can "
                    "switch off; psd is the same stack as raster layers, for markup on a "
                    "tablet (open it from the Procreate GALLERY — inserting a PSD into an "
                    "existing canvas flattens it)"),
    dpi: int | None = typer.Option(
        None, help="raster resolution, INSTEAD OF --long-edge. An ARCH D sheet at plate "
                   "quality is --dpi 300 → 10800 x 7200 px"),
    long_edge: int | None = typer.Option(
        None, "--long-edge",
        help="size the raster by its longest side in pixels; default 4096. A frameless "
             "snapshot's inch size falls out of how much there was to draw, so a dpi alone "
             "names no pixel count. Ignored by --fmt svg, which has no resolution"),
    paper: str | None = typer.Option(
        None, help="ledger | arch-d — compose onto a real sheet (border, title block, "
                   "graphic scale bar, north arrow) at TRUE architectural scale"),
    scale: str | None = typer.Option(
        None, help="force a scale, e.g. '1/4\" = 1\'-0\"' or 'fit'; implies --paper ledger"),
    slice_: str | None = typer.Option(
        None, "--slice",
        help="with --view section: cut a house-AUTHORED section slice by tag (or 'all') "
             "instead of the derived house-centre cut, annotated the same way"),
    underlay: bool = typer.Option(
        True, "--underlay/--no-underlay",
        help="draw the preferences.toml reference underlays behind the linework. On for "
             "the look-at-it loop; --no-underlay for anything anybody else reads"),
) -> None:
    """Emit headless plan/section snapshots for the edit→build→check→look loop (#52).

    Two kinds of output, and ``--paper`` is the switch: without it a frameless snapshot
    fitted to its content (fast, for looking at), with it a real sheet whose printed scale
    is chosen from the standard ladder and true by construction. The PDF from ``haus
    print`` remains the large-format deliverable — it is vector and has no resolution at
    all; a raster only ever approximates it.
    """
    from typehaus.checks import load_preferences
    from typehaus.emit.draw import render_views, resolve_underlays
    from typehaus.emit.draw.sheet_writer import LEDGER, resolve_paper
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    d = _resolve_house(house)
    result = load_plan(d)
    if result.plan is None:
        _print_findings(result.findings)
        raise typer.Exit(1)
    # `haus print` is the submittal gate; `haus render` is the look-at-it loop. Gating the
    # loop on a professional seal would make the drawings unreadable exactly when needed.
    model, _ = resolve(result.plan)
    # A forced scale is meaningless without a sheet to print it on — the frameless path has
    # no viewport to hold the drawing to — so asking for one asks for the default sheet.
    size = LEDGER if (paper is None and scale is not None) else None
    # The plans go out over the reference underlays configured in preferences.toml, so
    # "look at it" can mean look at it *against the survey* rather than at linework alone.
    underlays = resolve_underlays(d, load_preferences(d).underlays) if underlay else ()
    try:
        if paper is not None:
            size = resolve_paper(paper)
        paths = render_views(model, d / "out" / "render", view=view, fmt=fmt,
                             underlays=underlays, dpi=dpi, paper=size, scale=scale,
                             long_edge=long_edge, slice_tag=slice_)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1) from None
    for p in paths:
        console.print(f"wrote {p}")


@app.command(name="print")
def print_sheets(
    house: Path | None = typer.Argument(None),
    fmt: str = typer.Option("both", help="dxf | pdf | both. --packet and --field are PDF only"),
    handoff: bool = typer.Option(False, help="also write the architect-handoff bundle"),
    profile: str | None = typer.Option(
        None, help="jurisdiction profile (default: preferences.toml, else the engine default)"),
    set_: str = typer.Option(
        "permit", "--set",
        help="permit (default) | full. 'permit' is the submittal a plan checker reviews: "
             "no separate E or P drawings (fixtures are on the floor plans), no bill of "
             "materials, no room finish schedule, and only the starred transition "
             "details. 'full' is every sheet this engine can draw, under its own "
             "filename. A house tunes the split with [print] permit_add / permit_drop."),
    details: str | None = typer.Option(
        None, "--details", hidden=True,
        help="deprecated alias for --set: primary -> permit, all -> full"),
    paper: str = typer.Option(
        "ledger", help="ledger (11x17) | arch-d (24x36). arch-d is the submittal at "
                       "true scale; ledger is the same sheets reduced to fit 11x17, "
                       "stamped DO NOT SCALE"),
    sealed: bool = typer.Option(
        False, "--sealed",
        help="Require the FINAL gate: every engineered requirement sealed by a licensed "
             "professional, with the seal still matching this model. Without it the set "
             "prints at DRAFT, which is the point — draft approval is exactly what a "
             "permit-ready printoff is for."),
    split: bool = typer.Option(
        False, "--split",
        help="also write one PDF per sheet, named by number and title, for a city that "
             "takes the sheets as separate files. Reports any name that moved since the "
             "last export"),
    packet: str | None = typer.Option(
        None, "--packet",
        help="instead of the set, one crew's sheets from the full set behind a front page, "
             "in out/packets/: a crew key from tasks.toml, a trade no crew holds, or 'all'"),
    field: bool = typer.Option(
        False, "--field",
        help="with --paper ledger: 11x17 pages to read and scale from on site, instead of "
             "the 24x36 sheets reduced. Drawings keep their scale and are cut at match "
             "lines; writes permit_set_field.pdf"),
) -> None:
    """Compose the permit-set PDF, plan DXFs, and optional architect handoff (M3).

    The PDF is vector, so ``--paper`` is a statement about the sheet the set is drawn for
    and not about resolution — it plots at whatever the plotter can do. Each paper writes
    its own file (``permit_set.pdf``, ``permit_set_24x36.pdf``) so a set already sent out
    is never silently replaced by one at a different scale.
    """
    from datetime import date

    from typehaus._meta import engine_version
    from typehaus.checks import evaluate_permit_checklist, load_preferences, run
    from typehaus.checks.run import resolve_profile
    from typehaus.emit.draw import write_plan_dxfs
    from typehaus.emit.draw.sheet_manifest import sheet_manifest, write_sheet_manifest
    from typehaus.emit.draw.sheet_writer import PAPER_SUFFIX, resolve_paper
    from typehaus.emit.draw.sheets import resolve_set_name
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    if split and fmt == "dxf":
        raise typer.BadParameter("--split divides the PDF set; use --fmt pdf or both",
                                 param_hint="--split")
    if packet is not None and (split or handoff or field or fmt == "dxf"):
        raise typer.BadParameter("a packet is one PDF; leave out --split, --handoff, --field "
                                 "and --fmt dxf", param_hint="--packet")
    if field and (paper != "ledger" or split or handoff or fmt == "dxf"):
        raise typer.BadParameter("field pages are one 11x17 PDF; use --paper ledger, and leave "
                                 "out --split, --handoff and --fmt dxf", param_hint="--field")
    d = _resolve_house(house)
    if packet is not None:
        from typehaus.cli.packets import check_packet_name

        check_packet_name(packet, d)
    try:
        size = resolve_paper(paper)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1) from None
    result = load_plan(d)
    if result.plan is None:
        _print_findings(result.findings)
        raise typer.Exit(1)
    with _layout_errors():
        preferences = load_preferences(d)
    # One jurisdiction decides both the gate and what the sheets say they were composed
    # against; `--profile` overrides the house's own `[project].jurisdiction`.
    jurisdiction = resolve_profile(preferences, profile)
    # One registry run for the whole command. The checklist gate below reads it, and so
    # does the sheet index (S-603) — which used to run every check a second time to decide
    # whether to append one page.
    report = run(result.plan, d, profile=jurisdiction.name)
    checklist = evaluate_permit_checklist(report, jurisdiction)
    if not checklist.ok:
        console.print(
            "[red]permit print blocked: declared checklist has failures or unknowns[/red]")
        for item in checklist.items:
            if item.blocking and item.result not in GATE_OK:
                console.print(f"  {item.label}: {item.detail}")
        raise typer.Exit(1)
    # The FINAL gate, and it is a second one: ``checklist.ok`` above is the draft gate and
    # opens on this engine's own calculations. Until this was wired, ``--sealed`` was
    # declared and never read, so it silently printed an unsealed set — which is exactly
    # the one thing the submittal gate exists to prevent.
    if sealed and not checklist.sealed:
        console.print("[red]sealed print blocked: engineered requirements are not covered "
                      "by a fresh professional seal[/red]")
        for item in checklist.unsealed:
            state = item.seal.value if item.seal is not None else "unsealed"
            console.print(f"  {item.label}: {state}"
                          + (f" — {', '.join(item.engineering_items)}"
                             if item.engineering_items else ""))
        for item in checklist.stale_seals:
            console.print(f"  [red]STALE[/red] {item.label}: sealed once, and the model or "
                          f"the calculation has moved since")
        console.print("[dim]`haus engineering --unsealed` lists the items; "
                      "`haus engineering --fingerprint <id>` prints what to pin in "
                      "engineering.toml. The engine never writes that file.[/dim]",
                      soft_wrap=True)
        raise typer.Exit(1)
    model, _ = resolve(result.plan)
    out = d / "out"
    issue = issue_status(preferences, size, sealed=sealed)
    if packet is not None:
        from typehaus.cli.packets import write_packet_set

        with _layout_errors():
            write_packet_set(packet, d, model, preferences, jurisdiction, report, checklist,
                             size=size, paper=paper, issue=issue, sealed=sealed,
                             content_hash=result.content_hash)
        return
    if field:
        from typehaus.cli.field_print import write_field_print

        with _layout_errors():
            write_field_print(model, d, preferences, jurisdiction, report, checklist,
                              sets=resolve_set_name(set_, details), sealed=sealed,
                              content_hash=result.content_hash)
        return
    if fmt in ("dxf", "both"):
        for path in write_plan_dxfs(model, out / "sheets"):
            console.print(f"wrote {path}")
    if fmt in ("pdf", "both"):
        # The full set writes its OWN file rather than overwriting the submittal. The two
        # are different documents — one is what was handed in — and a set already sent out
        # must never be silently replaced by a different one.
        chosen = resolve_set_name(set_, details)
        stem = "permit_set_full" if chosen == "full" else "permit_set"
        name = f"{stem}{PAPER_SUFFIX[paper]}.pdf"
        with _layout_errors():
            path, index, left_out = _write_issued_set(
                model, out / name, preferences, jurisdiction, size, report, checklist,
                house_dir=d, sets=chosen, issue=issue, sealed=sealed)
        console.print(f"wrote {path}")
        if split:
            _write_split(path, index)
        for line in left_out if chosen == "permit" else ():
            console.print("[yellow]not in the permit set:[/yellow] ", end="")
            console.print(line, markup=False, soft_wrap=True)
        # The set's own table of contents, on disk. A vector PDF says nothing about which
        # page carries S-101; the viewer's Drawings tab, and anyone scripting against the
        # set, would otherwise have to page through it to find out.
        manifest = sheet_manifest(
            index, pdf_name=name, paper=paper, issue=issue,
            printed_at=date.today().isoformat(), engine_version=engine_version(),
            content_hash=result.content_hash)
        console.print(f"wrote {write_sheet_manifest(path.with_suffix('.json'), manifest)}")
    if handoff:
        with _layout_errors():
            _write_handoff_bundle(d, model, preferences, jurisdiction, size, report, checklist,
                                  issue=issue, sealed=sealed)


@contextmanager
def _layout_errors() -> Iterator[None]:
    """A ``[print]`` table that cannot be drawn is the house's to fix, not a crash."""
    from typehaus.checks.print_layout import PrintLayoutError

    try:
        yield
    except PrintLayoutError as exc:
        console.print("[red]print blocked:[/red] ", end="")
        console.print(str(exc), markup=False, soft_wrap=True)
        raise typer.Exit(1) from None


def issue_status(preferences, size: tuple[float, float], *, sealed: bool) -> str:
    """The issue stamp for a set past its gate, so the stamp cannot claim more than it.

    The wording is the house's: an owner submitting for permit says ``ISSUED FOR PERMIT``,
    and only they can. Failing that the engine's own defaults stand, since it may not assert
    a status nobody authorized.
    """
    from typehaus.emit.draw.sheet_writer import FOR_PLAN_CHECK, LEDGER, NOT_FOR_CONSTRUCTION

    issue = preferences.print_options.issue or (
        FOR_PLAN_CHECK if sealed else NOT_FOR_CONSTRUCTION)
    if sealed:
        issue += " · SEALED"
    # The 11x17 set is the 24x36 sheets reduced (``pdf_reduce``) under their own scale labels.
    return issue + " · REDUCED · DO NOT SCALE" if size == LEDGER else issue


def _write_issued_set(model, output: Path, preferences, profile, size, report, checklist, *,
                      house_dir: Path, sets: str, issue: str, sealed: bool,
                      ) -> tuple[Path, list[tuple[str, str]], list[str]]:
    """Compose one set under its issue and engineering status, then bookmark and link it."""
    from typehaus.emit.draw import write_permit_set
    from typehaus.emit.draw.issue_status import engineering_line
    from typehaus.emit.draw.paper import composed_paper
    from typehaus.emit.draw.pdf_navigation import add_navigation, collect_links
    from typehaus.emit.draw.sheet_writer import set_issue_status

    with (collect_links() as links,
          set_issue_status(issue, engineering_line(checklist, sealed_print=sealed))):
        path, composed = write_permit_set(model, output, preferences, profile=profile,
                                          sets=sets, paper=size, house_dir=house_dir,
                                          report=report)
    index: list[tuple[str, str]] = composed["index"]  # type: ignore[assignment]
    add_navigation(path, index, links, composed_paper(size),
                   title=f"{model.plan.project.name}, {issue.split(' · ')[0].lower()}")
    return path, index, composed["left_out"]  # type: ignore[return-value]


def _write_split(path: Path, index: list[tuple[str, str]]) -> None:
    from typehaus.emit.draw.pdf_split import SPLIT_DIR, split_set

    result = split_set(path, index, path.parent / SPLIT_DIR / path.stem)
    console.print(f"wrote {len(result.names)} sheet files to {result.folder}")
    for old, new in result.renamed:
        console.print(f"[yellow]file name changed since the last export:[/yellow] "
                      f"{old} -> {new}", soft_wrap=True)
    for name in result.gone:
        console.print(f"[yellow]no longer in the set, file removed:[/yellow] {name}",
                      soft_wrap=True)
    if result.unlisted:
        console.print(f"[yellow]in the folder but not from this export; do not submit unless "
                      f"meant:[/yellow] {', '.join(result.unlisted)}", soft_wrap=True)


def _write_handoff_bundle(house: Path, model, preferences, profile, paper, report,
                          checklist, *, issue: str, sealed: bool) -> None:
    """Copy only generated/project-owned artifacts into the architect handoff."""
    import shutil

    from typehaus.emit.draw import write_plan_dxfs
    from typehaus.emit.draw.sheet_sets import FULL_SET
    from typehaus.server.model_json import write_model_json

    # `out/handoff-architect/`, not `out/handoff/`: renamed 2026-09-11 when `haus handoff`
    # took the plain name for the ENGINEER'S bundle. Two different bundles for two different
    # readers — this one is drawings, DXFs and the decision log for an architect; that one is
    # calculations, notes and the models for a PE — and one folder holding whichever ran last
    # is how somebody sends the wrong thing.
    handoff = house / "out" / "handoff-architect"
    handoff.mkdir(parents=True, exist_ok=True)
    # The bundle carries one set, under one name: whoever opens it wants *the* drawings,
    # not a choice between two papers. It is the paper the command was asked for, under the
    # same issue and engineering status as the set ``haus print`` writes.
    _write_issued_set(model, handoff / "permit_set.pdf", preferences, profile, paper, report,
                      checklist, house_dir=house, sets=FULL_SET, issue=issue, sealed=sealed)
    write_plan_dxfs(model, handoff / "dxfs")
    write_model_json(model, handoff / "model.json")
    for source, destination in ((house / "brief.md", handoff / "brief.md"),
                                (house.parent.parent / "plans" / "01-decisions.md",
                                 handoff / "decision_log.md")):
        if source.exists():
            shutil.copy2(source, destination)
    try:
        from typehaus.emit.ifc import emit_ifc

        emit_ifc(model, handoff / "model_core.ifc", lod="core")
    except RuntimeError as exc:
        console.print(f"[yellow]handoff IFC unavailable: {exc}[/yellow]")
    _write_handoff_numbers(house, model, handoff)
    console.print(f"wrote {handoff}")


def _write_handoff_numbers(house: Path, model, handoff: Path) -> None:
    """The estimate, as JSON and as CSV, beside the drawings.

    A contractor bundle that carries only drawings makes whoever receives it re-do the
    takeoff — which is the one thing this repo is *certain* about. The CSV is the intake
    artifact (RSMeans Online, Craftsman Cloud and Buildertrend all read CSV/Excel); the
    JSON carries the basis subtotals, the bid ladder and the $/sf the CSV's flat shape
    cannot. Both are skipped silently when the house supplies no ``prices.toml`` — per
    decision #28 dollars are opt-in, and an empty estimate is not worth a file.
    """
    import json

    from typehaus.cli.prices import estimate_costs, load_prices
    from typehaus.emit.csv_writer import write_csv
    from typehaus.server.space_summary import build_space_summary
    from typehaus.takeoff import bill_of_materials
    from typehaus.takeoff.costs import load_costs
    from typehaus.takeoff.estimate_csv import ESTIMATE_COLUMNS, estimate_rows
    from typehaus.takeoff.product_labels import product_labels

    try:
        prices = load_prices(house)
    except ValueError as exc:
        console.print(f"[yellow]handoff estimate skipped: {exc}[/yellow]")
        return
    if prices is None:
        return
    bom = bill_of_materials(model)
    summary = build_space_summary(model)["overall"]
    estimate = estimate_costs(bom, prices, {"conditioned": summary["conditioned_sf"],
                                            "gross": summary["gross_sf"]},
                              product_labels(model.plan))
    (handoff / "estimate.json").write_text(json.dumps(estimate, indent=2, sort_keys=True))
    write_csv(handoff / "estimate.csv", ESTIMATE_COLUMNS,
              estimate_rows(estimate, load_costs(house)))
