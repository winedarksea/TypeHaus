"""G-002, the general notes; the specifications and the symbol sheet are re-exported, because
the sheet index and the tests import them from here."""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.energy import (  # noqa: F401 — re-exported
    _write_energy_sheet,
    _write_ventilation_sheet,
)
from typehaus.emit.draw.schedules.legend import (  # noqa: F401 — re-exported
    ABBREVIATIONS,
    _write_symbols_legend,
    symbol_rows,
    symbols_legend_tables,
)
from typehaus.emit.draw.schedules.openings import (  # noqa: F401 — re-exported
    HAND_LEGEND,
    _write_opening_schedule,
)
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.schedules.room_schedule import (  # noqa: F401 — re-exported
    _write_room_finish_schedule,
)
from typehaus.emit.draw.schedules.specifications import (  # noqa: F401 — re-exported
    MASTERFORMAT_DIVISIONS,
    _write_specifications,
    specification_blocks,
    specification_sections,
)
from typehaus.emit.draw.view_index import view_index
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:  # pragma: no cover — annotations only
    from typehaus.checks.jurisdiction import JurisdictionProfile


def _write_general_notes(pdf, model: ResolvedModel, number: str, name: str,
                         profile: JurisdictionProfile | None = None, *,
                         page: int = 0) -> None:
    write_tables(pdf, model, number, name, general_notes_blocks(model, profile), page)


def general_notes_blocks(model: ResolvedModel, profile: JurisdictionProfile | None = None,
                         ) -> list[ScheduleBlock]:
    """The notes that hold for every sheet, what the walls and roofs are made of, and where
    each construction detail is."""
    views = view_index(model)
    framing = views.series("framing", "roof_framing")
    foundation = views.series("foundation.plan")
    code = profile.edition if profile else "code named on the cover"
    blocks: list[ScheduleBlock] = [
        NoteBlock("CODE", (
            f"Build to the {code} and the local amendments of the building department.",
            *_see("Energy requirements", views.cite("general.energy")),
            *_see("Ventilation requirements", views.cite("general.ventilation")))),
        NoteBlock("DIMENSIONS", (
            "Written dimensions govern. Do not scale the drawings.",
            "Dimensions and levels are to the nearest 1/8 inch. Ceiling heights and headroom are "
            "rounded down to 1/8 inch. Stair rises, details, and the thickness of a material, are "
            "to the nearest 1/16 inch.",
            "Floor plans: from the outside face of wall sheathing or concrete to the faces of "
            "studs, and to the centers of openings. Openings in concrete are dimensioned to both "
            "edges.",
            *((f"Framing plans, {framing}: to the centers of bearing walls, posts and beams. "
               "Each lists where its floor openings stand.",) if framing else ()),
            *((f"Foundation plan, {foundation}: overall to the faces of the concrete. Footings, "
               "pads, posts and sleeves are to their centers.",) if foundation else ()),
            "Roof plan: to the roof edges and ridges. Overhangs are from the wall face.",
            "Report a difference between two drawings, or between a drawing and the site, before "
            "you proceed.")),
        NoteBlock("CONTRACTOR'S RESPONSIBILITIES", (
            "Check every dimension and existing condition on the site before you order or build.",
            "Confirm quantities before you order. Counts in the schedules are for reference.",
            *_see("Parts that need an engineer's review before they are built",
                  views.cite("general.cover")),
            "Installed products follow the manufacturer's printed instructions.")),
        NoteBlock("SUBSTITUTIONS", (
            "A named product sets the performance required.",
            "Submit an equal product for review before you order it.",
            "Where a report number is given, the substitute needs an equal report for the same "
            "use.")),
        NoteBlock("FIREBLOCKING (IRC R302.11)", _fireblocking_block(model)),
    ]
    rows = tuple(dict.fromkeys(_build_up_rows(model)))   # two assemblies may read alike
    if rows:
        blocks.append(ScheduleTable(
            "EXTERIOR WALL AND ROOF BUILD-UPS", ("WHAT IT IS", "WHERE", "FROM INSIDE TO OUTSIDE"),
            rows, tuple(_see("Insulation values", views.cite("general.energy")))))
    index = _sheet_note_index(model)
    if index:
        blocks.append(ScheduleTable("WHERE THE CONSTRUCTION DETAILS ARE", ("DETAIL", "SHEET"),
                                    index))
    return blocks


def _see(what: str, where: str) -> tuple[str, ...]:
    return (f"{what}: see {where}.",) if where else ()


def _fireblocking_block(model: ResolvedModel) -> tuple[str, ...]:
    """R302.11's places; the soffit and stringer lines only where the model has them."""
    return ("Fireblock hidden wall spaces at each floor and ceiling, and at 10 feet or less along "
            "the wall.",
            *(("Fireblock where a soffit or dropped ceiling meets a wall.",)
              if model.soffits else ()),
            *(("Fireblock between stair stringers at the top and bottom of each run.",)
              if model.stairs else ()),
            "Seal around vents, pipes, ducts and cables where they pass a floor or ceiling.",
            "Use 2x lumber, 23/32 inch wood structural panel, 1/2 inch gypsum board, or batts of "
            "mineral wool or glass fiber held in place (R302.11.1).")


def _build_up_rows(model: ResolvedModel) -> tuple[tuple[str, str, str], ...]:
    """Each wall and roof of the heated envelope, in the sections' own words."""
    from typehaus.checks.code.mn_energy import evaluate_envelope
    from typehaus.emit.draw.schedules.component_words import (
        assembly_name,
        roofs_where,
        us_spelling,
        wall_marks,
        walls_where,
    )
    from typehaus.emit.draw.schedules.opening_facts import code_facts
    from typehaus.emit.draw.section_keys import _build_up

    foam, rows = code_facts(model).exposed_foam, []
    for row in evaluate_envelope(model, model.plan):
        if row.role in ("window", "door", "slab"):
            continue
        ref, roof = row.component, row.role == "roof"
        name = f"Roof, {assembly_name(model, ref)}" if roof else assembly_name(model, ref)
        mark = "" if roof else wall_marks(model, ref)
        report = foam.get(ref)
        built = us_spelling(_build_up(model, ref, "rafters" if roof else "studs"))
        rows.append((f"{name}, {mark}" if mark else name,
                     (roofs_where if roof else walls_where)(model, ref),
                     built[:1].upper() + built[1:]
                     + (f". The room-side foam needs no thermal barrier: {report} (IRC R316.6)"
                        if report else "")))
    return tuple(rows)


def _sheet_note_index(model: ResolvedModel) -> tuple[tuple[str, str], ...]:
    """``(detail, number/sheet)`` for each detail this set prints, in sheet order."""
    from typehaus.emit.draw.callouts import detail_view_id, sheet_sort_key
    from typehaus.emit.draw.detail_names import detail_titles
    from typehaus.emit.draw.details import derive_detail_slices

    details = list(derive_detail_slices(model))
    index, titles = view_index(model), detail_titles(model, details)
    found = []
    for derived in details:
        ref = index.ref(detail_view_id(derived))
        if ref is not None:
            found.append((sheet_sort_key(ref.sheet), ref.bubble,
                          titles[derived.key, derived.part], str(ref)))
    return tuple(dict.fromkeys((title, ref) for *_order, title, ref in sorted(found)))
