"""The A-0xx..A-6xx sheets of ``build_sheet_index`` (split out of ``sheets.py``)."""
from __future__ import annotations

from functools import partial

from typehaus.emit.draw.callouts import (
    DetailPage,
    authored_detail_sheets,
    callout_label,
    detail_pages,
    detail_view_id,
    is_starred,
)
from typehaus.emit.draw.detail_annotations import transition_caption
from typehaus.emit.draw.detail_sheet import cell_size, series_title, write_detail_sheet
from typehaus.emit.draw.details import (
    build_authored_detail_scene,
    build_detail,
    derive_detail_slices,
)
from typehaus.emit.draw.elevation import (
    elevation_title,
    keys_by_display,
    scene_titles,
)
from typehaus.emit.draw.elevation_sheet import ElevationSet, ElevationSheet
from typehaus.emit.draw.floor_sheet.part import storey_views
from typehaus.emit.draw.floorplan_sheet import floorplan_sheet
from typehaus.emit.draw.hvacplan import build_hvac_plan
from typehaus.emit.draw.plan_enlarged import enlarged_groups, enlarged_plan_sheet, enlarged_title
from typehaus.emit.draw.roofplan_sheet import roof_plan_sheet
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.schedules import (
    _write_opening_schedule,
    _write_room_finish_schedule,
    _write_specifications,
)
from typehaus.emit.draw.schedules.architectural import specification_blocks, specification_sections
from typehaus.emit.draw.schedules.casework import (
    casework_tables,
    has_casework_schedule,
    write_casework_schedule,
)
from typehaus.emit.draw.schedules.openings import opening_tables
from typehaus.emit.draw.schedules.paged_tables import continuation_number, page_count
from typehaus.emit.draw.schedules.paint import (
    has_paint_schedule,
    paint_tables,
    write_paint_schedule,
)
from typehaus.emit.draw.schedules.room_schedule import room_finish_tables
from typehaus.emit.draw.section import (
    build_annotated_section,
    build_center_section,
    center_section_view,
)
from typehaus.emit.draw.section_sheet import SectionSheet
from typehaus.emit.draw.sheet_frame import current_paper, view_scale
from typehaus.emit.draw.sheet_sets import BOTH_SETS, FULL_ONLY
from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView, drawing_sheet, table_sheet
from typehaus.emit.draw.view_index import DEFAULT_SHEETS
from typehaus.emit.draw.view_titles import detail_titles, part_view, slice_title, storey_view
from typehaus.resolve.model import ResolvedModel


def architectural_sheets(model: ResolvedModel, level_tags: list[str],
                         at: dict[str, ResolvedModel], paper: tuple[float, float],
                         listed: frozenset[str] = frozenset()) -> list[SheetSpec]:
    """A-002 specifications through A-607 casework, in set order. ``listed`` derived details
    are on a sheet the house laid out and take no cell."""
    sheets: list[SheetSpec] = []
    if specification_sections(model):
        sheets.append(table_sheet("notes.specifications", "Architectural specifications",
                                  _write_specifications,
                                  lambda: page_count(specification_blocks(model), paper)))
    drawn = [tag for tag in level_tags if any(wall.storey == tag for wall in at[tag].walls)]
    for number, storey in enumerate(drawn, start=101):
        sheets += _floor_sheets(at[storey], storey, f"A-{number}", paper)
    sheets.append(drawing_sheet(f"A-{101 + len(drawn)}", "Roof plan", "roof.plan",
                                roof_plan_sheet(), north_arrow=True))
    sheets += _elevations_and_sections(model)
    sheets += _enlarged_plans(model, paper)
    for number, item in authored_detail_sheets(model):
        sheets.append(drawing_sheet(number, slice_title(item), detail_view_id(item),
                                    partial(build_authored_detail_scene, view=item, on_sheet=True),
                                    scene_titles=(item.tag,)))
    permit = permit_details(model)
    kinds_seen: set = set()
    for page in detail_pages(model, listed):
        views = detail_views(model, page, permit)
        sheets.append(SheetSpec(page.sheet, series_title(page, page.kind not in kinds_seen),
                                page=write_detail_sheet, views=views,
                                sets=frozenset().union(*(view.sets for view in views))))
        kinds_seen.add(page.kind)
    return sheets + _schedules(model, paper)


def _floor_sheets(level: ResolvedModel, storey: str, number: str,
                  paper: tuple[float, float]) -> list[SheetSpec]:
    """A storey's plan, and ``A-102.1`` for the part past its match line."""
    out = []
    for index, view in enumerate(storey_views(level, storey, paper)):
        out.append(drawing_sheet(
            continuation_number(number, index),
            storey_view(storey, "plan") if index == 0 else part_view(storey, view.name),
            view.id, floorplan_sheet(storey, view), north_arrow=True))
    return out


def _elevations_and_sections(model: ResolvedModel) -> list[SheetSpec]:
    """A-20x named and ordered by TRUE compass (decision #153): A-201 is always the north face,
    whichever project axis it is. One scale for all four (C7-E5). Then the centre cut and the
    authored sections on A-301."""
    elevations = ElevationSet()
    sheets = [drawing_sheet(DEFAULT_SHEETS[f"elevation.{name}"], elevation_title(model, key),
                            f"elevation.{name}", ElevationSheet(elevations, key),
                            scene_titles=scene_titles(model, key))
              for name, key in keys_by_display(model).items()]
    base = DEFAULT_SHEETS["section.center"]
    sheets.append(drawing_sheet(base, "Building section", "section.center",
                                SectionSheet(build_center_section),
                                scene_titles=(center_section_view(model).tag,)))
    sections = [item for item in model.plan.elements_of_kind("Slice")
                if item.kind.value == "section"]
    for index, view in enumerate(sections, start=1):
        # Annotated: an authored section is a SHEET and carries its datums, its ground line
        # and the names of the volumes the cut passes through.
        sheets.append(drawing_sheet(f"{base}.{index}", slice_title(view), f"section.{view.tag}",
                                    SectionSheet(build_annotated_section, view=view),
                                    scene_titles=(view.tag,)))
    return sheets


def _enlarged_plans(model: ResolvedModel, paper: tuple[float, float]) -> list[SheetSpec]:
    """The baths (A-401) and mechanical rooms (A-402) at 1/2" (C7-E8), one sheet per room group.
    A mechanical room enlarges the HVAC plan: its equipment and ducts are what overprint."""
    sheets = []
    for number, kind, occupancies, build in (
            ("A-401", "bath", frozenset({"bathroom"}), None),
            ("A-402", "mechanical", frozenset({"mechanical"}), build_hvac_plan)):
        groups = enlarged_groups(model, occupancies, paper)
        for index, group in enumerate(groups, start=1):
            sheets.append(drawing_sheet(
                number if len(groups) == 1 else f"{number}.{index}",
                enlarged_title(kind, group, model),
                f"enlarged.{kind}.{group.rooms[0]}",
                partial(enlarged_plan_sheet, group=group, build=build, setout=kind == "bath"),
                north_arrow=True))
    return sheets


def permit_details(model: ResolvedModel) -> frozenset[str]:
    """The derived details the permit set prints: every cell of a default page with a starred
    detail on it. Read off the default pages, so what a house lists elsewhere takes nothing out."""
    return frozenset(detail_view_id(item) for page in detail_pages(model)
                     if any(is_starred(d) for _cell, d in page.cells if d.part is None)
                     for _cell, item in page.cells)


def detail_views(model: ResolvedModel, page: DetailPage,
                 permit: frozenset[str]) -> tuple[SheetView, ...]:
    """A shared detail sheet's cells; ``permit`` names those in both sets."""
    titles = detail_titles(model, derive_detail_slices(model))
    return tuple(SheetView(
        detail_view_id(item),
        titles[(item.key, None)] + (f", enlarged {item.part}" if item.part else ""),
        partial(_derived_scene, derived=item), bubble=callout_label(number)[0], detail=item,
        scene_titles=transition_caption(item.transition),
        sets=BOTH_SETS if detail_view_id(item) in permit else FULL_ONLY)
        for number, item in page.cells)


def _derived_scene(model: ResolvedModel, derived) -> Scene:
    """A derived detail off its shared sheet, at the scale a cell there would give it."""
    cell = None if view_scale() is not None else cell_size(current_paper())
    return build_detail(model, derived, cell=cell)[0]


def _schedules(model: ResolvedModel, paper: tuple[float, float]) -> list[SheetSpec]:
    """A-601..A-607, one schedule to a reader, each continuing past its page (C7-E3)."""
    from typehaus.emit.draw.guard_detail import build_guard_detail, has_guard_detail
    from typehaus.emit.draw.schedules.stairs import (
        has_stair_schedule,
        stair_schedule_tables,
        write_stair_schedule,
    )

    sheets = [
        table_sheet("schedule.doors", "Door schedule",
                    partial(_write_opening_schedule, kinds="door"),
                    lambda: page_count(opening_tables(model, "door"), paper)),
        table_sheet("schedule.windows", "Window schedule",
                    partial(_write_opening_schedule, kinds="window"),
                    lambda: page_count(opening_tables(model, "window"), paper)),
        table_sheet("schedule.finishes", "Room finish schedule", _write_room_finish_schedule,
                    lambda: page_count(room_finish_tables(model), paper), sets=FULL_ONLY)]
    if has_paint_schedule(model):
        sheets.append(table_sheet("schedule.paint", "Paint schedule", write_paint_schedule,
                                  lambda: page_count(paint_tables(model), paper),
                                  sets=FULL_ONLY))
    # Stair geometry and guards (S1-103, S3-107): R311.7 / R312 review reads both.
    if has_stair_schedule(model):
        sheets.append(table_sheet("schedule.stairs", "Stair and guard schedule",
                                  write_stair_schedule,
                                  lambda: page_count(stair_schedule_tables(model), paper)))
    if has_guard_detail(model):
        sheets.append(drawing_sheet(DEFAULT_SHEETS["detail.guards"],
                                    "Guard and handrail details", "detail.guards",
                                    build_guard_detail))
    if has_casework_schedule(model):
        sheets.append(table_sheet("schedule.casework", "Casework and countertop schedule",
                                  write_casework_schedule,
                                  lambda: page_count(casework_tables(model), paper),
                                  sets=FULL_ONLY))
    return sheets
