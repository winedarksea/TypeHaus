"""The general-notes, specification and legend table pages.

The cover is in ``cover.py``, the opening/finish schedules in ``openings.py`` and the two
energy sheets in ``energy.py``; those three names are re-exported here because
``schedules/__init__`` and a handful of tests already import them from this module.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from contextlib import suppress
from pathlib import Path
from typing import TYPE_CHECKING

from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleTable, note_blocks
from typehaus.emit.draw.schedules.energy import (  # noqa: F401 — re-exported
    _write_energy_sheet,
    _write_ventilation_sheet,
)
from typehaus.emit.draw.schedules.openings import (  # noqa: F401 — re-exported
    HAND_LEGEND,
    _write_opening_schedule,
    _write_room_finish_schedule,
)
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:  # pragma: no cover — annotations only
    from typehaus.checks.jurisdiction import JurisdictionProfile


def general_notes_blocks(model: ResolvedModel,
                         profile: JurisdictionProfile | None = None) -> list[NoteBlock]:
    return note_blocks(_general_note_blocks(model, profile))


def _write_general_notes(pdf, model: ResolvedModel, number: str, name: str,
                         profile: JurisdictionProfile | None = None, *,
                         page: int = 0) -> None:
    """G-002 — the general notes, and an index of where every sheet note is.

    The note text itself is on the A-5xx details, keyed: what this sheet owes a reader is a
    way to FIND it.
    """
    write_tables(pdf, model, number, name, general_notes_blocks(model, profile), page)


def _general_note_blocks(model: ResolvedModel, profile: JurisdictionProfile | None,
                         ) -> list[tuple[str, list[str]]]:
    """The derived blocks, then the sheet-note index. All bounded by construction."""
    edition = profile.edition if profile else "see cover"
    checklist = profile.name if profile else "see cover"
    views = view_index(model)
    framing = views.series("framing", "roof_framing", "bracing")
    foundation = views.cite("foundation.plan")
    energy = views.cite("general.energy")
    blocks: list[tuple[str, list[str]]] = [
        ("CODE & JURISDICTION", [
            f"• Code: {edition}; declared checklist {checklist}.",
            "• Verify local amendments with the authority having jurisdiction.",
            "• Climate zone 6." + (f" See {energy} for the envelope summary." if energy else ""),
        ]),
        ("DIMENSIONS", [
            "• Written dimensions govern; do not scale the drawings.",
            "• All strings to the nearest 1/8\"; chains sum to overall.",
            "• Exterior strings: to face of sheathing.",
            "• Interior strings: to face of stud, both faces.",
            "• Openings: to centreline; in concrete or masonry, to rough-opening edges.",
            f"• Framing plans{_at(framing)}: bearing / braced wall lines c/c; posts and beams to "
            "centreline, floor openings to edges; overall to face of sheathing or foundation "
            "(O/A FACE WALL).",
            f"• Foundation plan{_at(foundation)}: overall to face of foundation; footings, pads, "
            "posts and sleeves to centreline.",
            "• Roof plan: strings to ROOF EDGE and ridge, chained from the roofs' SW corner; "
            "overhangs from the wall face.",
            "• Report a discrepancy before proceeding.",
        ]),
        ("SCOPE", [
            "• This set encodes a declared subset only.",
            "• Verify engineering, MEP and energy compliance before construction.",
            "• Quantities shown are derived from the model and are the contractor's to confirm "
            "in the field.",
        ]),
        ("ENVELOPE", _envelope_block(model)),
        ("SUBSTITUTIONS", [
            "• A named product is a performance specification.",
            "• Submit an equal for review before ordering.",
            "• Where a report number is cited, the substitute carries an equivalent listing for "
            "the same use.",
        ]),
        ("FIREBLOCKING (R302.11)", _fireblocking_block(model)),
    ]
    index = _sheet_note_index(model)
    if index:
        blocks.append(("SHEET NOTE INDEX", index))
    return blocks


def _at(ref: str) -> str:
    return f" {ref}" if ref else ""


def _fireblocking_block(model: ResolvedModel) -> list[str]:
    """R302.11 in concealed spaces; the soffit and stringer lines only where the model has
    soffits or stairs (F2-009). Materials per R302.11.1."""
    lines = ["• Fireblock concealed wall spaces at each floor and ceiling level, and at 10 ft "
             "max horizontally."]
    if model.soffits:
        lines.append("• At soffits and drop ceilings, where concealed vertical and horizontal "
                     "spaces meet.")
    if model.stairs:
        lines.append("• Between stair stringers at the top and bottom of each run.")
    return lines + ["• Seal vent, pipe, duct and cable penetrations at floor and ceiling with "
                    "approved material.",
                    "• R302.11.1: 2x lumber, 23/32\" WSP, 1/2\" gypsum, or mineral wool / glass "
                    "fiber batts held in place."]


def _envelope_block(model: ResolvedModel) -> list[str]:
    """The envelope assemblies actually used, named once each with their R-value.

    Derived, and bounded by the number of DISTINCT exterior assemblies rather than by the
    number of walls — catlin has five, not 241.
    """
    from typehaus.checks.building_science.energy_load import _assembly_r_value

    seen: dict[str, float | None] = {}
    unknown: list[str] = []
    for wall in model.walls:
        ref = getattr(wall, "assembly", None) or ""
        # "INT" in the tag is how this house takes an interior assembly out of the envelope
        # (→ memory: INT token keeps walls out of the envelope), and it is the same test
        # ``mn_energy`` applies. One rule, not two.
        if not ref or ref in seen or "INT" in ref:
            continue
        with suppress(Exception):
            seen[ref] = _assembly_r_value(model, ref, unknown)
    out = ["• Exterior assemblies in this set:"]
    for ref, r_value in sorted(seen.items()):
        out.append(f"  {ref}" + (f"  R-{r_value:.0f}" if r_value else ""))
    out.append("• See the details for each junction.")
    return out


def _sheet_note_index(model: ResolvedModel) -> list[str]:
    """``note title -> the sheet numbers it prints on``, in this set only: the permit set's
    G-002 must not send a reader to a full-set-only detail.

    One line per notes file, so it is bounded by the files rather than by their prose.
    """
    from typehaus.emit.draw.callouts import detail_view_id, sheet_sort_key
    from typehaus.emit.draw.details import derive_detail_slices

    index = view_index(model)
    where: dict[str, list[str]] = {}
    for derived in derive_detail_slices(model):
        rel = getattr(derived.transition, "notes", None) if derived.transition else None
        ref = index.ref(detail_view_id(derived)) if rel else None
        if ref is not None:
            where.setdefault(Path(rel).stem.replace("_", " ").upper(), []).append(ref.sheet)
    out: list[str] = []
    for title, numbers in sorted(where.items()):
        ordered = sorted(set(numbers), key=sheet_sort_key)
        out.append(f"• {title}")
        out.append(f"  {_sheet_runs(ordered)}")
    return out


def _sheet_runs(numbers: Sequence[str]) -> str:
    """``A-501, A-570..A-573``: a range only over numbers that follow one another."""
    runs: list[list[str]] = []
    for number in numbers:
        head, last = re.fullmatch(r"(.*?)(\d+)", number).groups()
        if runs and runs[-1][-1] == f"{head}{int(last) - 1:0{len(last)}d}":
            runs[-1].append(number)
        else:
            runs.append([number])
    return ", ".join(f"{run[0]}..{run[-1]}" if len(run) > 2 else ", ".join(run) for run in runs)



#: MasterFormat divisions, in order, with the titles a spec sheet prints. Only the
#: divisions this engine's houses actually reach — a full MasterFormat listing on a
#: residential set is a table of contents for a book nobody wrote.
MASTERFORMAT_DIVISIONS = {
    "03": "CONCRETE",
    "04": "MASONRY",
    "05": "METALS",
    "06": "WOOD, PLASTICS AND COMPOSITES",
    "07": "THERMAL AND MOISTURE PROTECTION",
    "08": "OPENINGS",
    "09": "FINISHES",
    "22": "PLUMBING",
    "23": "HEATING, VENTILATING AND AIR CONDITIONING",
    "26": "ELECTRICAL",
    "31": "EARTHWORK",
    "32": "EXTERIOR IMPROVEMENTS",
}


def specification_sections(model: ResolvedModel) -> list[tuple[str, str, list[str]]]:
    """``(section number, division title, requirements)`` from every bound notes file.

    The ``### Spec <section>`` blocks of ``emit/draw/sheet_notes.py``. CSI's split is that
    **drawings carry quantity, location and dimension; specifications carry quality,
    performance and procedure** — "bucks before foam" is not a dimension and printing it on
    six detail sheets is the duplication *say it once* exists to stop. A residential set
    without a project manual has nowhere to put it; this sheet is that somewhere, which is
    what sets like this one actually do.

    Requirements are de-duplicated across files, because two details of the same wall
    legitimately name the same procedure and a reader should meet it once.
    """
    from typehaus.emit.draw.details import derive_detail_slices
    from typehaus.emit.draw.sheet_notes import parse_sheet_notes

    root = model.plan.source_root
    by_section: dict[str, list[str]] = {}
    seen_files: set[str] = set()
    for derived in derive_detail_slices(model):
        rel = getattr(derived.transition, "notes", None) if derived.transition else None
        if not rel or rel in seen_files or not root:
            continue
        seen_files.add(rel)
        path = Path(root) / rel
        if not path.exists():
            continue
        for note in parse_sheet_notes(path.read_text(encoding="utf-8"),
                                      source=path.name).spec:
            bucket = by_section.setdefault(note.spec_section or "01 00 00", [])
            if note.text not in bucket:
                bucket.append(note.text)
    out = []
    for number in sorted(by_section):
        division = MASTERFORMAT_DIVISIONS.get(number[:2], "GENERAL REQUIREMENTS")
        out.append((number, division, by_section[number]))
    return out


def specification_blocks(model: ResolvedModel) -> list[NoteBlock]:
    """A-002 — the specification sheet, MasterFormat-ordered.

    Divisions 03 and 05 are structural and print on S-001; this sheet takes the remainder
    rather than a second allow-list, so no section can vanish between the two.
    """
    sections = [s for s in specification_sections(model) if s[0][:2] not in {"03", "05"}]
    blocks = [(f"{num}  {title}", [f"• {line}" for line in lines])
              for num, title, lines in sections]
    trim = interior_trim_spec(model)
    if trim:  # MasterFormat order: after the last section that sorts ahead of it
        at = sum(1 for num, _title, _lines in sections if num < "06 22 00")
        blocks.insert(at, ("06 22 00  INTERIOR TRIM", trim))
    return note_blocks(blocks or [
        ("SPECIFICATIONS", ["No specification content is authored for this discipline."])])


def _write_specifications(pdf, model: ResolvedModel, number: str, name: str, *,
                          page: int = 0) -> None:
    write_tables(pdf, model, number, name, specification_blocks(model), page)


def interior_trim_spec(model: ResolvedModel) -> list[str]:
    """A-002's 06 22 00 block, read off the house's ``TrimStandard`` (C7-E11): stocks, real
    thicknesses, reveal, which stock stands proud, milled or bought, jambs and skirt."""
    from typehaus.resolve.door_floor_finish import trim_standard_of

    std = trim_standard_of(model.plan)
    if std is None:
        return []
    mats = {m.tag: m for m in model.plan.library.materials}

    def stock(ref: str) -> str:
        how = "milled" if getattr(mats.get(ref), "requires_custom_milling", False) else "bought"
        return f"{ref} {_inch(std.thickness_for(ref).inches)}, {how}"

    def proud(base: str, casing: str) -> str:
        step = std.thickness_for(base).inches - std.thickness_for(casing).inches
        if abs(step) < 1e-4:
            return "base and casing flush"
        return f"{'base' if step > 0 else 'casing'} stands {_inch(abs(step))} proud"

    base = std.base_material_ref or std.material_ref
    lines = [f"• Casing {stock(std.material_ref)}, "
             f"{_inch(std.casing_width.inches)} {std.profile}; "
             f"{_inch(std.reveal.inches)} reveal.",
             f"• Base {stock(base)}, {_inch(std.base_height.inches)}; "
             f"{proud(base, std.material_ref)} of the casing."]
    for override in std.room_trims:
        casing = override.casing_material_ref or override.material_ref
        lines.append(f"• {', '.join(override.rooms)}: base {stock(override.material_ref)}"
                     + ("" if casing == override.material_ref else f"; casing {casing}")
                     + f"; {proud(override.material_ref, casing)}.")
    for accent in std.door_trims:
        width = f", {_inch(accent.casing_width.inches)} wide" if accent.casing_width else ""
        face = f" ({accent.room} face)" if accent.room else ""
        lines.append(f"• {', '.join(accent.doors)}{face}: casing {accent.material_ref}{width}.")
    for opening in model.openings:
        sizing = opening.sizing
        if sizing is not None and sizing.jamb_material_ref and sizing.jamb_depth_m:
            ref = sizing.jamb_material_ref
            lines.append(f"• {opening.tag}: full-depth flat jamb, {ref}, "
                         f"{_inch(std.thickness_for(ref).inches)} x "
                         f"{_inch(sizing.jamb_depth_m / M_PER_IN)}, one piece.")
    if std.jamb_stock_depths:
        depths = " / ".join(_inch(d.inches) for d in std.jamb_stock_depths)
        lines.append(f"• Stock jambs {depths}: ripped from the next stock up or extended from "
                     "the deepest (door schedule, Jamb column); billed as door jamb rip / "
                     "extension.")
    if std.stair_skirt is not None:
        skirt = std.stair_skirt
        length = std.stock_length_for(skirt.material_ref)
        lines.append(f"• Stair skirt {skirt.material_ref} {_inch(skirt.thickness.inches)} x "
                     f"{_inch(skirt.board_width.inches)} on {', '.join(skirt.stair_refs)}"
                     + (f", {length.feet:g}' stock." if length else "."))
    if std.uncased_doors:
        lines.append(f"• Uncased (jamb and drywall): {', '.join(std.uncased_doors)}.")
    if std.uncased_faces:
        faces = [f"{door} ({room} face)" for door, room in std.uncased_faces]
        lines.append(f"• Drywall return, uncased: {', '.join(faces)}.")
    if std.excluded_rooms:
        lines.append(f"• No base or casing: {', '.join(std.excluded_rooms)}.")
    return lines


def _inch(value_in: float) -> str:
    """Inches to the 1/32": ``0.71875`` -> ``23/32"``, ``3.5`` -> ``3 1/2"``."""
    from math import gcd

    whole, ticks = divmod(round(value_in * 32), 32)
    if not ticks:
        return f'{whole}"'
    common = gcd(ticks, 32)
    fraction = f"{ticks // common}/{32 // common}"
    return f'{whole} {fraction}"' if whole else f'{fraction}"'


#: Abbreviations this set actually prints, and what each expands to. Kept short and
#: honest — a legend listing forty abbreviations a set never uses trains a reader to skip
#: it, and the one they needed is then in a list they have learned to ignore.
ABBREVIATIONS = (
    ("AFF", "above finished floor"),
    ("ccSPF", "closed-cell spray polyurethane foam"),
    ("CDX", "exterior-glue plywood sheathing"),
    ("CI", "continuous insulation"),
    ("CLG", "ceiling"),
    ("EPS / XPS", "expanded / extruded polystyrene"),
    ("ERV", "energy recovery ventilator"),
    ("FS", "factor of safety"),
    ("ICF", "insulating concrete form"),
    ("KDAT", "kiln-dried after treatment"),
    ("LVL / LSL", "laminated veneer / laminated strand lumber"),
    ("o.c.", "on centre"),
    ("PT", "preservative-treated"),
    ("PVDF", "polyvinylidene fluoride coating"),
    ("R.O.", "rough opening"),
    ("SF / LF / CY", "square foot / lineal foot / cubic yard"),
    ("TJI", "wood I-joist"),
    ("WRB", "water-resistive barrier"),
    ("WSP", "wood structural panel (IRC R602.10.4)"),
)

def symbol_rows(model: ResolvedModel) -> tuple[tuple[str, str], ...]:
    """What each symbol on the sheets means; every row names a thing the set draws."""
    views = view_index(model)
    schedules = views.cite("schedule.doors", "schedule.windows")
    bracing = views.series("bracing")
    return (
        ("D13a, W3 in a bubble", "door / window mark, one per type, RO and frame"
         + (f"; keyed to {schedules}" if schedules else "")),
        ("K1 in a circle", "keyed note, listed in the notes band on that sheet"),
        ("Split circle, number over sheet", "a view and the sheet it is drawn on; every view's "
         "caption carries its number, title and scale"),
        ("Medium red line" + (f" on {bracing}" if bracing else ""), "braced wall line"),
        *_SYMBOLS)


_SYMBOLS = (
    ("Heavy red line offset beside it",
     "braced wall panel, tagged with its width and R602.10.4 method; drawn light where it "
     "is under Table R602.10.5's minimum and contributes nothing"),
    ("Triangle with a level name", "storey datum, on sections and elevations"),
    ("Hatched band in a wall cut", "material, named in that sheet's own legend"),
)

#: The lineweight hierarchy, said once for a reader who is about to trust it. Sourced from
#: ``emit/draw/lineweights.py`` rather than restated, so the sheet cannot drift from the pen.
_WEIGHT_ROWS = (
    ("CUT", "material the cut plane passes through"),
    ("PROFILE", "material seen beyond the cut; anything drawn in elevation"),
    ("LIGHT", "surfaces, hatches, layer boundaries, furniture"),
    ("REFERENCE", "dimensions, leaders, grids, bubbles"),
    ("FAINT", "construction lines, underlay, centrelines"),
)


def symbols_legend_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """G-003 — symbols, abbreviations and the lineweight hierarchy: every convention the set
    prints, and no more."""
    from typehaus.emit.draw import lineweights

    weights = [(name, f"{getattr(lineweights, name):.2f} mm", meaning)
               for name, meaning in _WEIGHT_ROWS]
    return [
        ScheduleTable("SYMBOLS", ("Symbol", "Meaning"), symbol_rows(model)),
        ScheduleTable("LINE WEIGHTS", ("Name", "Width", "What it draws"), weights),
        ScheduleTable("DOOR HAND AND OPENING SCHEDULES",
                      ("Column / value", "Meaning"), HAND_LEGEND),
        ScheduleTable("ABBREVIATIONS", ("", ""), ABBREVIATIONS),
    ]


def _write_symbols_legend(pdf, model: ResolvedModel, number: str, name: str, *,
                          page: int = 0) -> None:
    write_tables(pdf, model, number, name, symbols_legend_tables(model), page)
