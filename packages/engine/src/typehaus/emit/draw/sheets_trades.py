"""The P/M/E trade sheets of ``build_sheet_index`` (split out of ``sheets.py``)."""
from __future__ import annotations

from functools import partial

from typehaus.emit.draw.drainageplan import has_drainage_content
from typehaus.emit.draw.electricalplan import has_electrical_content
from typehaus.emit.draw.hvacplan import has_hvac_content
from typehaus.emit.draw.lightingplan import has_lighting_content
from typehaus.emit.draw.plan_enlarged import (
    ENLARGED_PLAN_SCALE,
    enlarged_title,
)
from typehaus.emit.draw.plumbingplan import has_plumbing_content
from typehaus.emit.draw.schedules.electrical import (
    _has_data_content,
    _write_data_schedule,
    _write_luminaire_schedule,
    _write_panel_schedule,
    data_tables,
    lighting_tables,
    panel_tables,
)
from typehaus.emit.draw.schedules.electrical_labels import (
    has_label_schedule,
    label_tables,
    write_label_schedule,
)
from typehaus.emit.draw.schedules.grounding import (
    grounding_tables,
    has_grounding_schedule,
    write_grounding_schedule,
)
from typehaus.emit.draw.schedules.mechanical import (
    duct_part_tables,
    has_mechanical_schedule,
    mechanical_tables,
    write_duct_parts,
    write_mechanical_schedule,
)
from typehaus.emit.draw.schedules.paged_tables import continuation_number
from typehaus.emit.draw.schedules.panels import (
    has_runtime,
    runtime_tables,
    write_runtime_schedule,
)
from typehaus.emit.draw.schedules.plumbing import (
    has_plumbing_schedule,
    plumbing_tables,
    write_plumbing_schedule,
)
from typehaus.emit.draw.sheet_sets import FULL_ONLY
from typehaus.emit.draw.sheet_spec import SheetSpec, drawing_sheet, table_sheet
from typehaus.emit.draw.trade_sheet.drainage import DRAINAGE
from typehaus.emit.draw.trade_sheet.electric import ELECTRICAL
from typehaus.emit.draw.trade_sheet.hvac import HVAC
from typehaus.emit.draw.trade_sheet.lighting import LIGHTING
from typehaus.emit.draw.trade_sheet.plumbing import PLUMBING, wet_groups
from typehaus.emit.draw.trade_sheet.sheet import Trade, enlarged_sheet, trade_sheet, trade_views
from typehaus.emit.draw.view_index import SERIES_SHEETS
from typehaus.emit.draw.view_titles import storey_view
from typehaus.preferences import Preferences
from typehaus.resolve.model import ResolvedModel

_PLANS = {"plumbing": "plumbing plan", "drainage": "storm drainage plan", "hvac": "HVAC plan",
          "electrical": "electrical plan", "lighting": "lighting plan"}


def _level_plans(trade: Trade, index: int, storey_tag: str, level: ResolvedModel,
                 paper: tuple[float, float], **spec) -> list[SheetSpec]:
    """``P-101``, ``P-102`` … one plan of ``trade`` per level, and ``P-102.1`` past its match
    line."""
    letter, _, first = SERIES_SHEETS[trade.family].partition("-")
    number = f"{letter}-{int(first) + index - 1}"
    words = _PLANS[trade.family]
    here = " ".join(level.plan.level_of(storey_tag)).lower()
    out = []
    for page, view in enumerate(trade_views(level, storey_tag, paper, trade)):
        title = storey_view(storey_tag, words)
        if page:      # the garage by name, on the level it stands on
            title = (f"{view.name.capitalize()} {words}" if view.name.lower() in here
                     else f"{title}, {view.name.lower()} side")
        out.append(drawing_sheet(continuation_number(number, page), title, view.id,
                                 trade_sheet(trade, storey_tag, view), north_arrow=True, **spec))
    return out


def trade_sheets(model: ResolvedModel, level_tags: list[str],
                 at: dict[str, ResolvedModel], paper: tuple[float, float],
                 preferences: Preferences | None = None) -> list[SheetSpec]:
    """P-1xx/P-2xx/P-401/P-601, M-1xx/M-601, E-1xx/E-2xx and E-60x, in set order."""
    sheets: list[SheetSpec] = []
    plumbing_storeys = [tag for tag in level_tags if has_plumbing_content(at[tag], tag)]
    for index, storey_tag in enumerate(plumbing_storeys, start=1):
        # Full only. The Saint Paul DSI new-construction checklist asks for fixtures on
        # the floor plans and lists no separate P drawings; 1-2 family plumbing is exempt
        # from MN 4714 plan review. `[print] permit_add = ["P-1"]` restores them.
        sheets += _level_plans(PLUMBING, index, storey_tag, at[storey_tag], paper,
                               sets=FULL_ONLY)
    # P-2xx: the drainage plans, one per storey with stormwater content — the same
    # second-series-per-trade convention the lighting sheets use against E-10x. Gutters,
    # leaders, tile, trenches and pits are a different installer (and inspection) from the
    # sanitary/domestic rough-in on P-10x, and merging them buries the buried work.
    drainage_storeys = [tag for tag in level_tags if has_drainage_content(at[tag], tag)]
    for index, storey_tag in enumerate(drainage_storeys, start=1):
        # Full only: the grading and discharge story a reviewer wants belongs on C-101.
        sheets += _level_plans(DRAINAGE, index, storey_tag, at[storey_tag], paper,
                               sets=FULL_ONLY)
    # P-401: the water machines' rooms at 1/2" (M2-106), where P-101 is densest.
    groups = wet_groups(model, paper) if plumbing_storeys else []
    for index, group in enumerate(groups, start=1):
        number = SERIES_SHEETS["enlarged.plumbing"]
        sheets.append(drawing_sheet(number if len(groups) == 1 else f"{number}.{index}",
                                    enlarged_title("plumbing", group, model),
                                    f"enlarged.plumbing.{group.rooms[0]}",
                                    enlarged_sheet(PLUMBING, group, ENLARGED_PLAN_SCALE),
                                    north_arrow=True, sets=FULL_ONLY))
    if has_plumbing_schedule(model):
        # Stub heights off the fixture ports, and the lagged runs' insulation (M2-105).
        sheets.append(table_sheet("schedule.plumbing",
                                  "Plumbing rough-in and pipe insulation schedules",
                                  write_plumbing_schedule,
                                  plumbing_tables,
                                  sets=FULL_ONLY))

    hvac_storeys = [tag for tag in level_tags if has_hvac_content(at[tag], tag)]
    for index, storey_tag in enumerate(hvac_storeys, start=1):
        sheets += _level_plans(HVAC, index, storey_tag, at[storey_tag], paper)
    if has_mechanical_schedule(model):
        # Duct construction + duct/terminal schedules (#114), paged like S-602.
        sheets.append(table_sheet("schedule.ducts", "Duct and air terminal schedules",
                                  write_mechanical_schedule,
                                  mechanical_tables))
        if duct_part_tables(model):
            sheets.append(table_sheet("schedule.duct_parts", "Duct parts and supports",
                                      write_duct_parts, duct_part_tables, sets=FULL_ONLY))

    electrical_storeys = [tag for tag in level_tags if has_electrical_content(at[tag], tag)]
    for index, storey_tag in enumerate(electrical_storeys, start=1):
        # Full only, same reason as P-1xx: electrical is permitted by the State Board of
        # Electricity, not by DSI, and the checklist names no E drawings.
        sheets += _level_plans(ELECTRICAL, index, storey_tag, at[storey_tag], paper,
                               sets=FULL_ONLY)

    # E-2xx: the lighting plans, one per storey that has luminaires. A separate series
    # from the E-10x power sheets on purpose — an electrician wiring devices and a reader
    # checking what hangs over the dining table want two different drawings, and merging
    # them produces a sheet too dense to be either.
    lighting_storeys = [tag for tag in level_tags if has_lighting_content(at[tag], tag)]
    for index, storey_tag in enumerate(lighting_storeys, start=1):
        sheets += _level_plans(LIGHTING, index, storey_tag, at[storey_tag], paper,
                               sets=FULL_ONLY)

    if model.plan.library.circuits:
        sheets.append(table_sheet("schedule.panel", "Panel schedule / service load",
                                  _write_panel_schedule,
                                  panel_tables))

    if lighting_storeys:
        sheets.append(table_sheet("schedule.luminaires", "Luminaire schedule / lighting controls",
                                  _write_luminaire_schedule,
                                  lighting_tables, level=False,
                                  sets=FULL_ONLY))

    if _has_data_content(model):
        sheets.append(table_sheet("schedule.data", "Data / low-voltage schedule",
                                  _write_data_schedule,
                                  data_tables,
                                  sets=FULL_ONLY))

    if has_grounding_schedule(model):
        # Electrodes, bonds and the install notes (#123), paged like M-601.
        sheets.append(table_sheet("schedule.grounding", "Grounding and bonding schedules",
                                  write_grounding_schedule,
                                  grounding_tables,
                                  sets=FULL_ONLY))

    if has_label_schedule(model):
        # The derived NEC labels and plaques (→ resolve/electrical_labels.py).
        sheets.append(table_sheet("schedule.labels", "Electrical label schedule",
                                  write_label_schedule,
                                  label_tables,
                                  sets=FULL_ONLY))

    if has_runtime(model):
        sheets.append(table_sheet("schedule.backup", "Backup power runtime",
                                  partial(write_runtime_schedule, preferences=preferences),
                                  partial(runtime_tables, preferences=preferences),
                                  sets=FULL_ONLY))

    return sheets
