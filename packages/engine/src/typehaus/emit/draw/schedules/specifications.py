"""A-002: the written specifications, by MasterFormat section. The interior trim prints with
the room finishes, A-603."""

from __future__ import annotations

from collections.abc import Iterable
from math import gcd
from pathlib import Path

from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.component_words import (
    join_words,
    material_name,
    us_spelling,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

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

    The ``### Spec <section>`` blocks of ``source/sheet_notes.py``. CSI's split is that
    **drawings carry quantity, location and dimension; specifications carry quality,
    performance and procedure** — "bucks before foam" is not a dimension and printing it on
    six detail sheets is the duplication *say it once* exists to stop. A residential set
    without a project manual has nowhere to put it; this sheet is that somewhere, which is
    what sets like this one actually do.

    Requirements are de-duplicated across files, because two details of the same wall
    legitimately name the same procedure and a reader should meet it once.
    """
    from typehaus.emit.draw.details import derive_detail_slices
    from typehaus.source.sheet_notes import parse_sheet_notes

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


#: Section titles a reader looks for; a section not here prints under its division's.
_SECTION_TITLES = {
    "06 10 00": "ROUGH CARPENTRY",
    "06 17 53": "SHOP-FABRICATED WOOD TRUSSES",
    "06 64 00": "PLASTIC PANELING",
    "07 21 00": "THERMAL INSULATION",
    "07 25 00": "WEATHER BARRIERS",
    "07 26 00": "VAPOR RETARDERS",
    "07 27 00": "AIR BARRIERS",
    "07 42 13": "METAL WALL PANELS",
    "07 61 00": "SHEET METAL ROOFING",
    "07 84 00": "FIRESTOPPING",
    "07 92 00": "JOINT SEALANTS",
    "09 28 16": "GLASS-MAT BACKING BOARD",
    "09 65 16": "RESILIENT SHEET FLOORING",
}
_PROFILES = {"S4S": "square-edged, smooth on four sides (S4S)"}


def specification_blocks(model: ResolvedModel) -> list[ScheduleBlock]:
    """Divisions 03 and 05 are structural and print on S-001; this sheet takes the rest, so no
    section can vanish between the two."""
    blocks: list[tuple[str, ScheduleBlock]] = [
        (number, NoteBlock(f"{number}  {_SECTION_TITLES.get(number, division)}",
                           tuple(us_spelling(line).replace(" degF", " °F") for line in lines)))
        for number, division, lines in specification_sections(model)
        if number[:2] not in {"03", "05"}]
    blocks.sort(key=lambda item: item[0])
    return [block for _number, block in blocks] or [
        NoteBlock("SPECIFICATIONS", ("The drawings and schedules carry the requirements.",),
                  numbered=False)]


def interior_trim_blocks(model: ResolvedModel) -> list[ScheduleBlock]:
    """The house's one ``TrimStandard``: base and casing by place, then how they are cut."""
    from typehaus.emit.draw.plan_labels import room_name
    from typehaus.resolve.door_product_spec import house_trim_standard

    std = house_trim_standard(model.plan)
    if std is None:
        return []

    def stock(ref: str, *across: float) -> str:
        size = " x ".join(inch_words(v) for v in (std.thickness_for(ref).inches, *across))
        return f"{size} {material_name(model, ref)}"

    def step(base: str, casing: str) -> str:
        by = std.thickness_for(base).inches - std.thickness_for(casing).inches
        if abs(by) < 1e-4:
            return "Flush"
        return f"{'Base' if by > 0 else 'Casing'} stands {inch_words(abs(by))} proud"

    def rooms(tags: Iterable[str]) -> str:
        words = join_words(room_name(model, tag).lower() for tag in tags)
        return words[:1].upper() + words[1:]

    casing_w, base_h = std.casing_width.inches, std.base_height.inches
    base = std.base_material_ref or std.material_ref
    rows = [("Everywhere else" if std.room_trims else "Every room",
             stock(base, base_h), stock(std.material_ref, casing_w),
             step(base, std.material_ref))]
    for override in std.room_trims:
        casing = override.casing_material_ref or override.material_ref
        rows.insert(len(rows) - 1, (rooms(override.rooms), stock(override.material_ref, base_h),
                                    stock(casing, casing_w),
                                    step(override.material_ref, casing)))
    if std.excluded_rooms:
        rows.insert(len(rows) - 1, (rooms(std.excluded_rooms), "None", "None", "—"))
    for accent in std.door_trims:
        width = accent.casing_width.inches if accent.casing_width else casing_w
        face = f", {room_name(model, accent.room).lower()} side" if accent.room else ""
        rows.append((f"{_doors(model, accent.doors)}{face}", "As the room",
                     stock(accent.material_ref, width), "—"))
    return [ScheduleTable("INTERIOR TRIM",
                          ("WHERE", "BASE", "DOOR CASING", "BASE TO CASING"), tuple(rows)),
            NoteBlock("INTERIOR TRIM NOTES", tuple(_trim_notes(model, std)))]


def _trim_notes(model: ResolvedModel, std) -> list[str]:
    from typehaus.emit.draw.plan_labels import room_name

    materials = {m.tag: m for m in model.plan.library.materials}
    used = {std.material_ref, std.base_material_ref, *(
        ref for o in std.room_trims for ref in (o.material_ref, o.casing_material_ref)), *(
        accent.material_ref for accent in std.door_trims)} - {None}
    milled = sorted(material_name(model, ref) for ref in used
                    if getattr(materials.get(ref), "requires_custom_milling", False))
    notes = [f"Casing profile: {_PROFILES.get(std.profile, std.profile)}. Set it back "
             f"{inch_words(std.reveal.inches)} from the jamb edge."]
    if milled:
        notes.append(f"Milled to order: {join_words(milled)}. The rest is stock trim.")
    for opening in model.openings:
        sizing = opening.sizing
        if sizing is not None and sizing.jamb_material_ref and sizing.jamb_depth_m:
            ref = sizing.jamb_material_ref
            notes.append(f"{_doors(model, (opening.tag,))}: flat jamb the full depth of the wall, "
                         f"one piece, {inch_words(std.thickness_for(ref).inches)} x "
                         f"{inch_words(sizing.jamb_depth_m / M_PER_IN)} "
                         f"{material_name(model, ref)}.")
        if sizing is not None and sizing.extension_material_ref:
            ref = sizing.extension_material_ref
            notes.append(f"{_doors(model, (opening.tag,))}: extend the unit's own jamb with "
                         f"{inch_words(std.thickness_for(ref).inches)} x "
                         f"{inch_words(sizing.jamb_extension_m / M_PER_IN)} "
                         f"{material_name(model, ref)}.")
    if std.jamb_stock_depths:
        depths = " and ".join(inch_words(d.inches) for d in std.jamb_stock_depths)
        notes.append(f"Stock door jambs are {depths} deep. Rip the next size up to suit the wall, "
                     "or extend the deepest. The door schedule gives each jamb.")
    if std.stair_skirt is not None:
        skirt = std.stair_skirt
        length = std.stock_length_for(skirt.material_ref)
        notes.append(f"Stair skirt: {inch_words(skirt.thickness.inches)} x "
                     f"{inch_words(skirt.board_width.inches)} "
                     f"{material_name(model, skirt.material_ref)}"
                     + (f", from {length.feet:g} ft boards" if length else "") + ".")
    if std.uncased_doors:
        notes.append(f"No casing, wallboard to the jamb: {_doors(model, std.uncased_doors)}.")
    for door, room in std.uncased_faces:
        notes.append(f"No casing on the {room_name(model, room).lower()} side, wallboard returned "
                     f"to the jamb: {_doors(model, (door,))}.")
    return notes


def _doors(model: ResolvedModel, tags: Iterable[str]) -> str:
    """``Door D19b, hall to bed 1``: a mark may be on more doors than the one meant."""
    from typehaus.emit.draw.plan_marks import opening_type_marks
    from typehaus.emit.draw.schedules.opening_facts import side_names

    marks = opening_type_marks(model)
    by_tag = {o.tag: o for o in model.openings}
    said = []
    for tag in tags:
        opening = by_tag.get(tag)
        if opening is None:
            continue
        a, b = (name.lower() for name in side_names(model, opening))
        said.append(f"Door {marks.get(tag, '')}, {a} to {b}")
    return "; ".join(said)


def inch_words(value_in: float) -> str:
    """Inches to the 1/32": ``0.71875`` -> ``23/32"``, ``3.5`` -> ``3 1/2"``."""
    whole, ticks = divmod(round(value_in * 32), 32)
    if not ticks:
        return f'{whole}"'
    common = gcd(ticks, 32)
    fraction = f"{ticks // common}/{32 // common}"
    return f'{whole} {fraction}"' if whole else f'{fraction}"'
