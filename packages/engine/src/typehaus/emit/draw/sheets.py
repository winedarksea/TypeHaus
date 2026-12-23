"""Declarative permit-sheet composer built on the drawing IR (→ 20).

``build_sheet_index`` is the single source of truth for the sheet list: the cover's
printed index and the emitted pages are both derived from it, so they cannot drift.
Every plan/section/elevation sheet is a pure ``Scene`` builder; only the cover, opening
schedule, and energy summary compose matplotlib tables directly (no IR benefit for a table
page).
"""
from __future__ import annotations

from contextlib import nullcontext
from dataclasses import replace
from functools import partial
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING

from typehaus.emit.draw.callouts import detail_pages
from typehaus.emit.draw.cover_sheets import COVER_TITLE, add_cover, cover_inputs, route_of
from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.floorplan import build_floorplan
from typehaus.emit.draw.house_layout import (
    checked_overrides,
    distinct,
    drawn_ids,
    index_of,
    kept,
    lay_out,
    left_out,
)
from typehaus.emit.draw.open_item_places import place_items
from typehaus.emit.draw.open_item_register import TITLE as REGISTER_TITLE
from typehaus.emit.draw.open_item_register import VIEW as OPEN_ITEMS
from typehaus.emit.draw.open_item_register import register_blocks, write_register
from typehaus.emit.draw.open_item_sources import open_item_register, register_sized
from typehaus.emit.draw.paper import ARCH_D, composed_paper
from typehaus.emit.draw.pdf_navigation import report_dead_references
from typehaus.emit.draw.pdf_reduce import reduce_pdf
from typehaus.emit.draw.plan_series import PlanSet
from typehaus.emit.draw.print_report import built_scene, collect_issues, on_sheet, worst_first
from typehaus.emit.draw.save_sheet import save_sheet
from typehaus.emit.draw.schedules import (  # noqa: F401 — _write_hardware_schedule re-exported
    _write_energy_sheet,
    _write_general_notes,
    _write_hardware_schedule,
    _write_symbols_legend,
    _write_ventilation_sheet,
    write_compare_sheet,
)
from typehaus.emit.draw.schedules.architectural import (
    general_notes_blocks,
    symbols_legend_tables,
)
from typehaus.emit.draw.schedules.energy import energy_blocks, ventilation_blocks
from typehaus.emit.draw.schedules.paged_tables import page_count
from typehaus.emit.draw.schedules.structural_notes import (
    _write_structural_notes,
    structural_note_blocks,
)
from typehaus.emit.draw.sheet_bind import bound, index_bound, paged, run_on
from typehaus.emit.draw.sheet_geometry import review_stamp_for, set_review_stamp
from typehaus.emit.draw.sheet_groups import share_sheets
from typehaus.emit.draw.sheet_manifest import index_entry, issue_id
from typehaus.emit.draw.sheet_sets import (
    BOTH_SETS,
    FULL_ONLY,
    FULL_SET,
    PERMIT_SET,
    resolve_set_name,
)
from typehaus.emit.draw.sheet_spec import (  # noqa: F401 — re-exported
    PageFn,
    SceneFn,
    SheetSpec,
    SheetView,
    _has_engineered_items,
    drawing_sheet,
    table_sheet,
)
from typehaus.emit.draw.sheet_writer import (
    LEDGER,
    PORTRAIT_LEDGER,
    compose_sheet,
    recorded_scales,
    set_paper,
    set_seal_block,
)
from typehaus.emit.draw.sheets_architectural import (
    architectural_sheets,
    detail_views,
    permit_details,
)
from typehaus.emit.draw.sheets_structural import structural_sheets
from typehaus.emit.draw.sheets_trades import trade_sheets
from typehaus.emit.draw.siteplan_layout import site_sheet
from typehaus.emit.draw.title_block import seal_block_for, set_issue_id
from typehaus.emit.draw.view_index import DEFAULT_SHEETS, ViewIndex, set_view_index
from typehaus.resolve.model import ResolvedModel

# The schedule writers live in ``schedules/`` but are re-exported here: this module is
# still the one name the rest of the engine (and the tests) import a permit sheet from.
__all__ = [
    "BOTH_SETS",
    "FULL_ONLY",
    "FULL_SET",
    "PERMIT_SET",
    "PORTRAIT_LEDGER",
    "SheetSpec",
    "resolve_set_name",
    "build_sheet_index",
    "draw_sheet",
    "write_compare_sheet",
    "write_permit_set",
    "write_plan_dxfs",
]

if TYPE_CHECKING:
    from typehaus.checks.jurisdiction import JurisdictionProfile
    from typehaus.checks.registry import CheckReport, Preferences


def build_sheet_index(model: ResolvedModel,
                      preferences: Preferences | None = None,
                      profile: JurisdictionProfile | None = None,
                      details: str | None = None,
                      paper: tuple[float, float] = LEDGER,
                      house_dir: Path | None = None,
                      sets: str = FULL_SET,
                      report: CheckReport | None = None) -> list[SheetSpec]:
    """Assemble the ordered sheet list — the one place sheet order/content lives.

    ``sets="full"`` (the library default) is everything this engine can draw;
    ``"permit"`` is the submittal — no separate E or P drawings, no BOM, no room finish
    schedule, and only the starred derived details. ``haus print`` defaults the other way
    round, to ``permit``, which is the same asymmetry ``details`` already had: a bare call
    in a test wants everything, a person printing wants what they will hand in.

    ``details=`` is the deprecated older name and maps ``"primary"``->``"permit"``,
    ``"all"``->``"full"``.

    ``paper`` is stamped onto every spec on the way out rather than threaded through the
    thirty-odd constructors below: sheet *content* has no opinion about sheet size, and a
    set printed half on 11x17 and half on 24x36 should not be expressible. A bigger sheet
    is not just a bigger picture — ``select_scale`` gets a bigger viewport, so the drawing
    climbs the ladder for free. A ledger set is laid out on ARCH D and reduced
    (``paper.composed_paper``), so its index is the 24x36 index.

    ``report`` is an optional registry run for this same model, house and jurisdiction,
    supplied by a caller that already has one. Only the engineering register reads it (→
    ``_has_engineered_items``); the index is otherwise identical either way. Omitted, the
    registry runs here, which on catlin is the most expensive thing this function does."""
    with set_review_stamp(review_stamp_for(preferences)):
        return _index(model, preferences, profile, details, composed_paper(paper), house_dir,
                      sets, report)


def _index(model: ResolvedModel, preferences: Preferences | None,
           profile: JurisdictionProfile | None, details: str | None,
           paper: tuple[float, float], house_dir: Path | None, sets: str,
           report: CheckReport | None) -> list[SheetSpec]:
    """Every view on its default sheet, then the house's layout, then the set's filter. Only
    once the references are settled is anything paged or drawn."""
    preferences = drawn_ids(model, preferences)
    cover_profile, report = cover_inputs(model, profile, preferences, house_dir, report)
    every = _every(model, preferences, profile, paper, house_dir, report,
                   _has_engineered_items(model, house_dir, report), cover_profile)
    checked_overrides(every, preferences)
    chosen = resolve_set_name(sets, details)
    printed = [spec for sheet in every
               if (spec := kept(sheet, chosen, preferences)) is not None]
    index = index_of(printed, every)
    with set_view_index(index), set_paper(paper):
        permit = {view.id for sheet in every
                  if (spec := kept(sheet, PERMIT_SET, preferences)) is not None
                  for view in spec.views}
        index = replace(index, holds=open_item_register(
            model, every, report, cover_profile, permit, full=chosen == FULL_SET))
    laid = run_on(printed)
    index = replace(index, plans=PlanSet(laid, model, paper, index))
    with set_view_index(index), set_paper(paper):
        final = _paged(laid, model, paper, index)
        final = add_cover(final, model, cover_profile, report, paper)
    cover = next(iter(printed[0].views)) if printed else None
    final = [sheet if sheet.views or cover is None else replace(sheet, views=(cover,))
             for sheet in final]
    index = replace(index, placing=True)
    return [bound(sheet, index) for sheet in distinct(final)]


def _paged(sheets: list[SheetSpec], model: ResolvedModel, paper: tuple[float, float],
           index: ViewIndex) -> list[SheetSpec]:
    """Every page of ``sheets``. The open item register names the others' pages, so it is last."""
    pages: dict[int, list[SheetSpec]] = {}
    late = [any(view.id == OPEN_ITEMS for view in sheet.views) for sheet in sheets]
    for last in (False, True):
        for at, sheet in enumerate(sheets):
            if late[at] is last:
                pages[at] = paged(sheet, model, paper)
        if not last:
            place_items(index, [page for found in pages.values() for page in found])
    return [replace(page, paper=paper) for at in sorted(pages) for page in pages[at]]


def _every(model: ResolvedModel, preferences: Preferences | None,
           profile: JurisdictionProfile | None, paper: tuple[float, float],
           house_dir: Path | None, report: CheckReport | None,
           engineered: bool, checked: JurisdictionProfile | None = None) -> list[SheetSpec]:
    """Every sheet of the house as it lays them out, then as the engine groups the rest, before
    continuations. ``checked`` is the profile ``report`` was run with."""
    layout = preferences.print_options.sheets if preferences is not None else ()
    listed = frozenset(view_id for sheet in layout for view_id, _scale in sheet.views)
    base = [*_general_sheets(model, profile, preferences, paper, house_dir),
            *_level_sheets(model, preferences, profile, paper, house_dir, report, engineered,
                           listed)]
    laid = lay_out(base, layout, _listed_details(model, listed))
    if report is not None and checked is not None:
        laid = register_sized(laid, report, checked)
    return share_sheets(laid, model, preferences, paper, listed)


def house_sheets(model: ResolvedModel) -> list[SheetSpec]:
    """``_every`` for a caller outside a print, off the house's own preferences and with no
    check run. A layout that cannot be printed reads as none: ``haus print`` reports it."""
    from typehaus.checks.print_layout import PrintLayoutError
    from typehaus.checks.run import load_preferences, resolve_profile
    from typehaus.engineering.registry import has_items

    root = getattr(model.plan, "source_root", None)
    try:
        preferences = load_preferences(Path(root)) if root else None
    except PrintLayoutError:
        preferences = None
    known = has_items(model.plan, model, preferences)
    profile = resolve_profile(preferences) if preferences is not None else None
    preferences = drawn_ids(model, preferences)
    with set_review_stamp(review_stamp_for(preferences)):
        try:
            return _every(model, preferences, profile, ARCH_D, None, None, known)
        except PrintLayoutError:
            return _every(model, None, profile, ARCH_D, None, None, known)


def _general_sheets(model: ResolvedModel, profile: JurisdictionProfile | None,
                    preferences: Preferences | None, paper: tuple[float, float],
                    house_dir: Path | None) -> list[SheetSpec]:
    """G-001..G-006, C-101 and S-001.

    The set is bound G, C, A, S, P, M, E (``pdf_navigation.DISCIPLINES``); the second digit is
    the SHEET TYPE: 0 general, 1 plans, 2 elevations, 3 sections, 4 large-scale views, 5 details,
    6 schedules, 7-8 user-defined, 9 3D. Sequence within a type is deliberately
    non-consecutive so a sheet can be inserted without renumbering the set.
    """
    from typehaus.emit.draw.schedules.cover import _write_cover

    notes = {"profile": profile, "preferences": preferences, "house_dir": house_dir}
    return [
        table_sheet("general.cover", COVER_TITLE, _write_cover),  # planned by add_cover
        table_sheet("general.notes", "General notes",
                    partial(_write_general_notes, profile=profile),
                    partial(general_notes_blocks, profile=profile)),
        table_sheet("general.symbols", "Symbols, abbreviations and line weights",
                    _write_symbols_legend,
                    pages=lambda: page_count(symbols_legend_tables(model), paper)),
        table_sheet("general.energy", "Energy compliance summary",
                    partial(_write_energy_sheet, preferences=preferences),
                    partial(energy_blocks, preferences=preferences)),
        # Its own sheet: the MN Energy Code certificate is posted at the panel and read there.
        table_sheet("general.ventilation", "Ventilation and energy certificate",
                    partial(_write_ventilation_sheet, preferences=preferences),
                    partial(ventilation_blocks, preferences=preferences)),
        table_sheet(OPEN_ITEMS, REGISTER_TITLE, write_register, register_blocks),
        drawing_sheet(DEFAULT_SHEETS["site.plan"], "Site plan", "site.plan",
                      site_sheet, north_arrow=True),
        # Unconditional: a house with nothing authored most needs a sheet saying what is and
        # is not known.
        table_sheet("notes.structural", "General structural notes",
                    partial(_write_structural_notes, **notes),
                    partial(structural_note_blocks, **notes)),
    ]


def _level_sheets(model: ResolvedModel, preferences: Preferences | None,
                  profile: JurisdictionProfile | None, paper: tuple[float, float],
                  house_dir: Path | None, report: CheckReport | None, engineered: bool,
                  listed: frozenset[str]) -> list[SheetSpec]:
    """The S, A, P, M and E sheets.

    ONE SHEET PER LEVEL, NOT PER STOREY. A storey is a datum within one building, so catlin has
    five at 0'-0" (the house's main floor, the garage deck, the porch, the north entry, the yard
    pads). A plan is a horizontal cut, and a cut crosses every structure standing on the plane,
    so each level is drawn once, from a model whose elements on that datum all wear the level's
    own tag (→ ``emit/draw/datum``).
    """
    level_tags = [primary.tag for primary, _ in model.plan.levels()]
    at = {tag: model_at_level(model, tag) for tag in level_tags}
    return [*structural_sheets(model, level_tags, at, paper, house_dir, report,
                               engineered=engineered, profile=profile, preferences=preferences),
            *architectural_sheets(model, level_tags, at, paper, listed),
            *trade_sheets(model, level_tags, at, paper)]


def _listed_details(model: ResolvedModel, listed: frozenset[str]) -> list[SheetView]:
    """The derived details the layout takes off their shared sheets."""
    if not any(view_id.startswith("detail.") for view_id in listed):
        return []
    permit = permit_details(model)
    return [view for page in detail_pages(model) for view in detail_views(model, page, permit)
            if view.id in listed]


def write_permit_set(model: ResolvedModel, output: Path,
                     preferences: Preferences | None = None,
                     profile: JurisdictionProfile | None = None,
                     details: str | None = None,
                     paper: tuple[float, float] = LEDGER,
                     house_dir: Path | None = None,
                     sets: str = FULL_SET,
                     report: CheckReport | None = None,
                     content_hash: str = "",
                     ) -> tuple[Path, dict[str, object]]:
    """Compose the permit-set baseline into one multi-page PDF.

    The source plan remains authoritative: plans are drawing-IR scenes and schedules are
    derived from the same resolved openings. Every page is a real sheet — ``paper`` with a
    border and title block (→ sheet_writer), 11x17 ledger by default; scene sheets print
    at TRUE architectural scale with a graphic scale bar, table pages get the same chrome.

    The PDF is vector: it has no resolution and plots at whatever the plotter can do, which
    is why 24x36 is a *paper* choice here and a ``--dpi`` choice only for ``haus render``.
    An 11x17 set is the 24x36 set reduced page by page (``pdf_reduce``). ``content_hash`` is
    the model's, for the id on every sheet.
    """
    from matplotlib.backends.backend_pdf import PdfPages

    from typehaus.checks.registry import Preferences
    from typehaus.checks.run import resolve_profile

    # The set is composed against one jurisdiction, and it has to be the same one the
    # checklist gate used — not "mn-2020" spelled out again on the cover and in the notes.
    if profile is None:
        profile = resolve_profile(preferences or Preferences())
    output.parent.mkdir(parents=True, exist_ok=True)
    # ``set_paper`` is how the table pages learn the paper: they compose their own figures
    # inside ``schedules/`` against a preset name, and this is the only place that knows
    # which paper the *set* is on (→ sheet_writer.schedule_sheet).
    seal = seal_block_for(profile, house_dir)
    composed = composed_paper(paper)
    target = BytesIO()  # written once whole: a sheet that cannot be laid out leaves no file
    with collect_issues() as issues:   # the index too: laying it out measures every drawing
        sheets = build_sheet_index(model, preferences, profile, details=details,
                                   paper=paper, house_dir=house_dir, sets=sets, report=report)
        set_id = issue_id(content_hash, sheets)
        with (PdfPages(target) as pdf, set_paper(composed), set_seal_block(seal),
              set_issue_id(set_id),
              set_review_stamp(review_stamp_for(preferences)), recorded_scales() as scales):
            for sheet in sheets:
                draw_sheet(pdf, sheet, model)
        report_dead_references({sheet.number for sheet in sheets})
    if composed != paper:
        reduce_pdf(target.getvalue(), paper, output)
    else:
        output.write_bytes(target.getvalue())
    return output, {"index": [index_entry(sheet, scales) for sheet in sheets],
                    "route": route_of(sheets),
                    "left_out": left_out(sheets, drawn_ids(model, preferences)), "issue_id": set_id,
                    "issues": worst_first(issues)}


def draw_sheet(pdf, sheet: SheetSpec, model: ResolvedModel) -> None:
    """One page of ``pdf``, under whatever paper, seal and issue the caller has set."""
    with on_sheet(sheet.number, sheet.views[0].id if len(sheet.views) == 1 else ""):
        if sheet.page is not None:
            sheet.page(pdf, model, sheet.number, sheet.title)
        elif sheet.scene is not None:
            scene, index = built_scene(sheet.scene, model), index_bound(sheet)
            with set_view_index(index) if index is not None else nullcontext():
                fig = compose_sheet(scene, sheet, model, size=sheet.size)
            save_sheet(pdf, fig, sheet.number)


def write_plan_dxfs(model: ResolvedModel, output_dir: Path) -> list[Path]:
    """Emit a DXF for every storey plan, alongside the single PDF package."""
    from typehaus.emit.draw.dxf_writer import write_dxf

    output_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for primary, _here in model.plan.levels():
        scoped = model_at_level(model, primary.tag)
        if any(wall.storey == primary.tag for wall in scoped.walls):
            paths.append(write_dxf(build_floorplan(scoped, primary.tag),
                                   output_dir / f"plan_{primary.tag}.dxf"))
    return paths


