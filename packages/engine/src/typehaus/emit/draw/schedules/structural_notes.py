"""S-001 — general structural notes: criteria, materials, truss orders, open items.

Printed for every house. Everything is read off the resolved model, the jurisdiction profile or
the calculations' own wind basis; a value nothing states prints "Not stated" (decision #32).
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from typehaus.emit.draw.diaphragm_notes import recipe_words
from typehaus.emit.draw.open_items import OpenItem, open_items_table
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import page_count, write_tables
from typehaus.emit.draw.schedules.special_fastening import special_fastening_table
from typehaus.emit.draw.schedules.structural_criteria import (
    criteria_open_items,
    design_criteria_table,
    live_load_table,
)
from typehaus.emit.draw.schedules.structural_materials import (
    concrete_table,
    footing_dowel_notes,
    spacing_table,
    wood_table,
)
from typehaus.emit.draw.schedules.truss_criteria import truss_criteria_tables, trussed_roofs
from typehaus.emit.draw.view_index import view_index
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.checks.jurisdiction import JurisdictionProfile
    from typehaus.checks.registry import Preferences


def structural_specifications(model: ResolvedModel) -> list[tuple[str, list[str]]]:
    """``(section, requirements)`` of divisions 03 and 05; A-002 keeps the rest."""
    import re

    from typehaus.emit.draw.element_places import element_places
    from typehaus.emit.draw.schedules.architectural import specification_sections

    marks = {tag: mark for tag, (_sheet, mark) in element_places(model).items()}
    out = []
    for number, title, bullets in specification_sections(model):
        if number[:2] not in ("03", "05"):
            continue
        words = [recipe_words(model, marks, b).replace(" ONE ", " one ") for b in bullets
                 if not re.search(r"\.md\b", b)]
        out.append((f"{number} {title.capitalize()}", words))
    return out


def register_place(model: ResolvedModel) -> str:
    """Where the engineered items are listed, ``""`` only when the house has none."""
    index = view_index(model)
    return index.cite("schedule.engineering") or (
        "the engineering register in the full set" if index.where("schedule.engineering") else "")


def where_to_find(model: ResolvedModel, house_dir: Path | None = None) -> list[str]:
    """Navigation: the sheets that carry the rest. A series this set does not print is not
    referred to."""
    index = view_index(model)
    return [f"{subject}: {ref}." for subject, ref in (
        ("Foundations, reinforcing and slab joints", index.series("foundation.plan")),
        ("Floor and roof framing, member schedules", index.series("framing", "roof_framing")),
        ("Braced walls and hold-downs", index.series("bracing")),
        ("Connectors and fasteners", index.cite("schedule.hardware")),
        ("Parts that need an engineer", register_place(model))) if ref]


def certification_notes(profile: JurisdictionProfile | None, model: ResolvedModel) -> list[str]:
    """The jurisdiction's own certification sentence, once, in full (Minn. R. 1800.4200 subp. 4);
    every title block refers here. A profile that states none prints none."""
    text = getattr(profile, "seal_certification", None)
    if not text:
        return []
    register = register_place(model)
    return [text,
            "The signature, name, date and license number lines are in the title block of each "
            "sheet. This statement applies only to a sheet a licensee has signed there.",
            *([f"{register[:1].upper()}{register[1:]} lists the parts that need an engineer and "
               "the status of each."] if register else [])]


def structural_open_items(model: ResolvedModel, profile: JurisdictionProfile | None,
                          ) -> list[OpenItem]:
    items = criteria_open_items(model, profile)
    floors = [f for f in model.plan.elements_of_kind("FloorSystem")
              if getattr(f, "truss_order", None) is not None]
    unsupplied = [r for r in trussed_roofs(model)
                  if not getattr(model.plan.by_tag(r.tag), "published_reactions", ())]
    if unsupplied or floors:
        what = " and ".join(w for w, some in (("roof", unsupplied), ("floor", floors)) if some)
        rule = getattr(profile, "deferral_rule", "")
        items.insert(0, OpenItem(
            f"The supplier's sealed {what} truss drawings are not in this set. Sending them after "
            "the permit needs the building official's approval first"
            + (f" ({rule})." if rule else "."),
            "Truss supplier, with the building official's approval"))
    return items


def structural_note_blocks(model: ResolvedModel, profile: JurisdictionProfile | None = None,
                           preferences: Preferences | None = None,
                           house_dir: Path | None = None) -> list[ScheduleBlock]:
    """S-001's blocks, in reading order."""
    certification = certification_notes(profile, model)
    dowels = footing_dowel_notes(model, profile)
    specs = [f"{section}: {text}" for section, bullets in structural_specifications(model)
             for text in bullets]
    blocks: list[ScheduleBlock | None] = [
        design_criteria_table(model, profile, preferences),
        # Second, so it is on S-001 itself: every title block sends its reader here.
        NoteBlock("PROFESSIONAL CERTIFICATION", tuple(certification)) if certification else None,
        live_load_table(model),
        open_items_table(model, structural_open_items(model, profile)),
        concrete_table(model) or NoteBlock("CONCRETE", (
            "No concrete mix, exposure class or bar coating is stated in this set.",)),
        NoteBlock("CONCRETE NOTES", (*dowels, *specs)) if dowels or specs else None,
        wood_table(model),
        *truss_criteria_tables(model, preferences),
        spacing_table(model),
        special_fastening_table(model),
    ]
    if where := where_to_find(model, house_dir):
        blocks.append(NoteBlock("WHERE TO FIND THE REST", tuple(where)))
    return [b for b in blocks if b is not None and (
        not isinstance(b, ScheduleTable) or b.rows or b.notes)]


def structural_notes_pages(model: ResolvedModel, paper: tuple[float, float], *,
                           profile: JurisdictionProfile | None = None,
                           preferences: Preferences | None = None,
                           house_dir: Path | None = None) -> int:
    """How many sheets S-001 takes on ``paper`` — ``S-001``, ``S-001.1`` …"""
    return page_count(structural_note_blocks(model, profile, preferences, house_dir), paper)


def _write_structural_notes(pdf, model: ResolvedModel, number: str, name: str, *,
                            profile: JurisdictionProfile | None = None,
                            preferences: Preferences | None = None,
                            house_dir: Path | None = None, page: int = 0) -> None:
    """S-001 (page ``page`` of it), always emitted."""
    write_tables(pdf, model, number, name,
                 structural_note_blocks(model, profile, preferences, house_dir), page)
