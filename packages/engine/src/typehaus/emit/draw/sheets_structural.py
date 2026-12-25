"""The S-1xx..S-6xx structural sheets of ``build_sheet_index`` (split out of ``sheets.py``).
"""
from __future__ import annotations

from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from typehaus.emit.draw.bracedwallplan import (
    build_braced_wall_plan,
    has_braced_wall_content,
)
from typehaus.emit.draw.foundation_views import VIEW, WHOLE, foundation_key, sheet_parts
from typehaus.emit.draw.foundationplan import build_foundation_plan, has_foundation_content
from typehaus.emit.draw.framingplan import build_framing_plan
from typehaus.emit.draw.roof_framing_level import roof_groups, roof_view_id
from typehaus.emit.draw.roofframingplan import build_roof_framing_plan
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedule_plan_sheet import schedule_plan_sheet
from typehaus.emit.draw.schedules import (
    _write_engineering_register,
    _write_framing_bom,
    _write_hardware_schedule,
)
from typehaus.emit.draw.schedules.hardware_schedule import (
    fastener_takeoff,
    hardware_tables,
    write_fastener_takeoff,
)
from typehaus.emit.draw.schedules.paged_tables import continuation_number
from typehaus.emit.draw.schedules.structural import (
    engineering_register_blocks,
    framing_bom_tables,
)
from typehaus.emit.draw.sheet_sets import FULL_ONLY
from typehaus.emit.draw.sheet_spec import (
    SheetSpec,
    drawing_sheet,
    table_sheet,
)
from typehaus.emit.draw.view_index import DEFAULT_SHEETS, SERIES_SHEETS
from typehaus.emit.draw.view_titles import roof_name, stair_view, storey_view
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff import hardware_takeoff

if TYPE_CHECKING:
    from typehaus.checks.registry import CheckReport
    from typehaus.jurisdictions import JurisdictionProfile
    from typehaus.preferences import Preferences


def structural_sheets(model: ResolvedModel, level_tags: list[str],
                      at: dict[str, ResolvedModel], paper: tuple[float, float],
                      house_dir: Path | None, report: CheckReport | None, *,
                      engineered: bool, profile: JurisdictionProfile | None,
                      preferences: Preferences | None = None) -> list[SheetSpec]:
    """S-100 foundation through S-603 engineering register, in set order."""
    sheets: list[SheetSpec] = []
    if has_foundation_content(model):
        sheets += _foundation_sheets(model, paper, profile)

    # S-101.n — ONE SHEET PER STOREY, not one per ``ResolvedFloor``. Catlin's main floor is
    # six framed bays, which used to be six sheets of one floor; a reviewer holding six
    # sheets of one floor cannot see the floor, and no sheet in that pile could show a beam
    # two bays share. ``framed_levels`` assigns the marks storey-wide, which is what makes
    # the merge honest rather than a collage.
    framed_storeys = [tag for tag in level_tags
                      if any(floor.storey == tag for floor in at[tag].floors)]
    for index, storey_tag in enumerate(framed_storeys, start=1):
        sheets.append(drawing_sheet(_numbered("framing", index, len(framed_storeys)),
                                    storey_view(storey_tag, "framing plan"),
                                    f"framing.{storey_tag}",
                                    schedule_plan_sheet(build_framing_plan, storey_tag,
                                                        view=f"framing.{storey_tag}"),
                                    north_arrow=True, keywords={"storey": storey_tag}))

    # Roof framing keeps its own S-102 series: a roof is a framed level too, but numbering
    # it S-101.n would make the floor-sheet count depend on how many roofs a house has.
    # S-102 is emitted BEFORE S-103 — the loops used to run the other way round, so the set
    # printed every braced-wall sheet and then the roof sheets behind them, out of number
    # order for anyone flipping through the pile.
    groups = roof_groups(model)
    for index, tags in enumerate(groups, start=1):
        names = [roof_name(model, tag) for tag in tags]
        title = " and ".join([names[0], *(name.lower() for name in names[1:])])
        sheets.append(drawing_sheet(_numbered("roof_framing", index, len(groups)),
                                    f"{title} framing plan", roof_view_id(tags),
                                    schedule_plan_sheet(build_roof_framing_plan, roof_tag=tags,
                                                        preferences=preferences,
                                                        profile=profile,
                                                        view=roof_view_id(tags)),
                                    north_arrow=True))

    # S-103.n — the braced wall plan, one per storey that has a braced wall line. MNSPECT
    # requires it per floor and runs a discrete braced-wall inspection against it. It stays
    # its own sheet rather than folding into S-101: braced-wall content exists on the
    # basement and the garage where no framed deck does, and S-101 is now the densest sheet
    # in the set.
    braced_storeys = [tag for tag in level_tags
                      if has_braced_wall_content(model, tag)]
    for index, storey_tag in enumerate(braced_storeys, start=1):
        sheets.append(drawing_sheet(_numbered("bracing", index, len(braced_storeys)),
                                    storey_view(storey_tag, "braced wall plan"),
                                    f"bracing.{storey_tag}",
                                    schedule_plan_sheet(build_braced_wall_plan,
                                                        storey=storey_tag, profile=profile,
                                                        view=f"bracing.{storey_tag}"),
                                    north_arrow=True, keywords={"storey": storey_tag}))

    from typehaus.emit.draw.winder_detail import build_winder_detail

    for index, stair in enumerate((s for s in model.stairs if s.winder_turn is not None), 1):
        sheets.append(drawing_sheet(f"{SERIES_SHEETS['winder']}.{index}",
                                    stair_view(model, stair, "winder geometry and framing"),
                                    f"winder.{stair.tag}",
                                    partial(build_winder_detail, stair_tag=stair.tag)))

    if model.all_members():
        # Full only: a bill of materials is a builder's document, not a plan check's.
        # S-602 stays in the permit set (the framing inspection is run against it) and so
        # does S-603 (it says which items rest on a seal).
        sheets.append(table_sheet("schedule.framing", "Framing schedule / bill of materials",
                                  _write_framing_bom,
                                  framing_bom_tables,
                                  sets=FULL_ONLY))

    # One PageFn emits one page, or the cover's index would drift from the set; a schedule
    # that outgrows its sheet continues on S-602.1, S-602.2 … (``sheet_bind.paged``).
    if hardware_takeoff(model):
        sheets.append(table_sheet("schedule.hardware", "Connection hardware schedule",
                                  _write_hardware_schedule,
                                  hardware_tables))

    # S-603 only where the house actually has engineering in it. A set answered entirely by
    # prescriptive tables gets no page saying so — an empty register reads as an omission,
    # and the cover already states the checklist verdict for that case.
    if engineered:
        sheets.append(table_sheet("schedule.engineering", "Engineering register",
                                  partial(_write_engineering_register, house_dir=house_dir,
                                          report=report, profile=profile),
                                  partial(engineering_register_blocks, house_dir=house_dir,
                                          report=report, profile=profile),
                                  sized=partial(_register_sized, preferences=preferences)))

    if fastener_takeoff(model):
        sheets.append(table_sheet("schedule.fasteners", "Fastener take-off",
                                  write_fastener_takeoff, fastener_takeoff, sets=FULL_ONLY))

    return sheets


def _register_sized(model: ResolvedModel, preferences: Preferences | None) -> list[ScheduleTable]:
    """The register at a row an item, the most it can come to, without running the checks."""
    from typehaus.engineering.registry import EngineeringContext, keys_of, registered_kinds

    ctx = EngineeringContext(plan=model.plan, model=model, preferences=preferences)
    row = ("1", "Retaining walls acting together", "House, main floor to second floor", "10",
           "Bending at the middle of its span", "10,000 lb", "10,000 lb", "1.00", "ASCE 7", "Open")
    items = sum(len(keys_of(kind, ctx)) for kind in registered_kinds())
    return [ScheduleTable("PARTS THAT NEED AN ENGINEER", tuple("X" * len(row)), (row,) * items,
                          notes=("A line of notes under the table.",) * 12)]


def _foundation_sheets(model: ResolvedModel, paper: tuple[float, float],
                       profile: JurisdictionProfile | None) -> list[SheetSpec]:
    """S-100, and S-100.1 for what stands past its match line, the schedules running on."""
    number, sheets = DEFAULT_SHEETS[VIEW], []
    for index, part in enumerate(sheet_parts(model, paper)):
        cut = {} if part is WHOLE else {"part": part, "key": partial(foundation_key, here=part)}
        title = ("Foundation plan" if part.view == VIEW else "Garage foundation plan"
                 if part.name == "GARAGE" else f"Foundation plan, {part.name.lower()}")
        sheets.append(drawing_sheet(
            continuation_number(number, index), title, part.view,
            schedule_plan_sheet(build_foundation_plan, profile=profile,
                                after=VIEW if index else None, view=part.view, **cut),
            north_arrow=True))
    return sheets


def _numbered(family: str, index: int, count: int) -> str:
    """``S-101`` alone, ``S-101.2`` in a series."""
    return SERIES_SHEETS[family] if count == 1 else f"{SERIES_SHEETS[family]}.{index}"
