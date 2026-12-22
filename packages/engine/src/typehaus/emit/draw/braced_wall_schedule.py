"""S-103's schedules and notes: what each braced line owes and has, every table factor read,
the panels, the hold-downs, and what the site must do for the pass to stand.

Every number is off the graded ``LineEvaluation`` of the real model; none is worked out here.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from typehaus.checks.structural.bracing_tables import (
    END_CONDITIONS,
    HOLD_DOWN_FACTOR_METHODS,
    MIN_END_HOLDOWN_LB,
)
from typehaus.checks.structural.sill_bearing import sill_anchor_notes
from typehaus.emit.draw.braced_wall_marks import HoldDown, SheetLine
from typehaus.emit.draw.plan_labels import feet_inches
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import roof_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.braced_walls import (
    KIND_ENGINEERED,
    KIND_FOUNDATION,
    KIND_GABLE_END,
    KIND_INFILL,
    KIND_INTERIOR,
    KIND_PLATE,
    braced_wall_lines,
    diaphragm_roof_over,
    resolved_braced_wall_panels,
)
from typehaus.resolve.model import ResolvedModel

#: Table R602.10.3(2)'s items, as column heads. The first four are read for every line.
_ITEMS = {1: "1: WIND EXPOSURE", 2: "2: RIDGE HEIGHT", 3: "3: STORY HEIGHT",
          4: "4: LINE COUNT", 6: "6: GYPSUM", 8: "8: BLOCKING"}
_ALWAYS = (1, 2, 3, 4)
_NOT_COUNTED = "counting the attic as a story is NOT taken"

#: Why a marked line owes no length, one sentence per measured kind.
_WHY = {
    KIND_PLATE: "Rafter plate under 12\" tall. It is not a wall.",
    KIND_GABLE_END: "Gable end on the top story, braced by the roof assembly. Sheathe it "
                    "(IRC R602.10.4.2).",
    KIND_INFILL: "Framed wall between concrete foundation walls, which brace this story "
                 "(IRC R404).",
}


def bracing_blocks(model: ResolvedModel, storey: str, lines: Sequence[SheetLine],
                   holds: Sequence[HoldDown]) -> list[ScheduleBlock]:
    blocks: list[ScheduleBlock | None] = [
        _line_table(lines), _factor_table(lines), _other_table(model, lines),
        _panel_table(lines, holds), _hold_down_table(holds), _key(lines, holds),
        _notes(model, storey, lines)]
    return [block for block in blocks if block is not None]


def _graded(lines: Sequence[SheetLine]) -> list[SheetLine]:
    return [s for s in lines if s.evaluation is not None]


def _feet(value: float) -> str:
    return f"{value:.2f}'"


def _length(meters: float) -> str:
    return feet_inches(meters / M_PER_IN, 8).replace(" ", "\u00a0")


def _compass(s: SheetLine) -> tuple[str, str]:
    """The plan names of a line's first and last end."""
    return ("W", "E") if s.line.direction == "x" else ("S", "N")


def _line_table(lines: Sequence[SheetLine]) -> ScheduleTable | None:
    graded = _graded(lines)
    if not graded:
        return None
    rows, used = [], set()
    for s in graded:
        e = s.evaluation
        ends = {end.end: end.condition for end in s.ends}
        used |= {c for c in ends.values() if c is not None}
        first, last = ("start", "end") if s.runs_up else ("end", "start")
        told = ", ".join(f"{name} {ends[at] or 'none'}" for name, at in
                         zip(_compass(s), (first, last), strict=True) if at in ends)
        methods = dict.fromkeys(g.panel.method for g in e.panels)
        required = e.required_ft
        rows.append((s.mark, s.wall, ", ".join(methods) or "No panel", _length(s.line.length_m),
                     str(len(e.panels)), "Open" if required is None else _feet(required),
                     _feet(e.provided_ft),
                     "Open item" if required is None else "Meets" if e.ok else "SHORT",
                     told or "Open"))
    notes = ["End conditions, IRC Figure R602.10.7: " + "; ".join(
        f"{n} = {END_CONDITIONS[n]}" for n in sorted(used)) + "."] if used else []
    return ScheduleTable("BRACED WALL LINE SCHEDULE", (
        "LINE", "WALL", "METHOD", "LENGTH", "PANELS", "REQUIRED", "PROVIDED", "RESULT",
        "END CONDITIONS"), tuple(rows), tuple(notes))


def _factor_table(lines: Sequence[SheetLine]) -> ScheduleTable | None:
    """One row for the lines that read the same table rows."""
    graded = [s for s in _graded(lines) if s.evaluation.base is not None]
    if not graded:
        return None
    items = sorted({f.item for s in graded for f in s.evaluation.factors if f.item}
                   | set(_ALWAYS))
    groups: dict[tuple, list[str]] = {}
    for s in graded:
        e = s.evaluation
        speed, story, spacing = e.base.reading
        found = {f.item: f for f in e.factors}
        cells = [f"× {found[i].value:.2f}\n{found[i].reading[0]}" if i in found else "–"
                 for i in items]
        required = "Open" if e.required_ft is None else _feet(e.required_ft)
        groups.setdefault((f"{speed}\n{story}", spacing, f"{e.base.value:g}'", *cells, required),
                          []).append(s.mark)
    rows = [(", ".join(marks), *cells) for cells, marks in groups.items()]
    methods = sorted({g.panel.method for s in graded for g in s.evaluation.panels})
    notes = ["Base length: IRC Table R602.10.3(1), at the wind speed, story and line spacing "
             "shown. Items 1 to 8: Table R602.10.3(2). Required = base × every item."]
    unused = []
    if 5 not in items:
        unused.append("5 (end hold-downs) is " + (
            "not claimed" if set(methods) & set(HOLD_DOWN_FACTOR_METHODS)
            else f"not for method {', '.join(methods)}"))
    if 6 not in items:
        unused.append("6 (gypsum omitted) does not apply")
    if 8 not in items:
        unused.append("8 (blocking omitted) does not apply: no panel has an unblocked "
                      "horizontal joint")
    if unused:
        notes.append("Not used: " + "; ".join(unused) + ".")
    if any(text.startswith(_NOT_COUNTED) for s in graded for text in s.evaluation.not_taken):
        notes.append("The attic is not counted as a story (IRC R325.6). Its gable walls are in "
                     "item 2.")
    return ScheduleTable("REQUIRED LENGTH, FACTOR BY FACTOR", (
        "LINES", "WIND SPEED, STORY", "LINE SPACING", "BASE",
        *(_ITEMS.get(i, str(i)) for i in items), "REQUIRED"), tuple(rows), tuple(notes))


def _panel_table(lines: Sequence[SheetLine], holds: Sequence[HoldDown]) -> ScheduleTable | None:
    at_panel: dict[str, list[str]] = {}
    for hold in holds:
        if hold.panel:
            at_panel.setdefault(hold.panel, []).append(hold.mark)
    rows = []
    for s in lines:
        for mark, grade in s.panels:
            p = grade.panel
            opening = p.adjacent_opening_height_in
            rows.append((
                mark, _length(s.from_start(p.u0_m, p.u1_m)), _length(p.u1_m - p.u0_m),
                "Not listed" if grade.minimum is None else f'{grade.minimum.value:g}"',
                "–" if opening is None else f'{opening:.0f}"',
                _feet(grade.contributes_in / 12.0),
                ", ".join(at_panel.get(mark, ())) or "–"))
    if not rows:
        return None
    notes = ["Starts at: from the line's south or west end. Minimum length: IRC Table R602.10.5, "
             "for the taller opening beside the panel."]
    if any(row[5] == _feet(0.0) for row in rows):
        notes.append("A panel that counts 0.00' is under its minimum length. It is drawn open.")
    return ScheduleTable("BRACED WALL PANEL SCHEDULE", (
        "PANEL", "STARTS AT", "LENGTH", "MINIMUM", "OPENING BESIDE", "COUNTS", "HOLD-DOWN"),
        tuple(rows), tuple(notes))


def _fasteners(text: str) -> str:
    """The schedule out of a catalog's fastener note: its first clause, asides left out."""
    said = re.sub(r"\s*\((?!\d+\))[^)]*\)", "", text.split(";")[0])
    return re.sub(r"(\d) in\b", r'\1"', said)


def _hold_down_table(holds: Sequence[HoldDown]) -> ScheduleTable | None:
    if not holds:
        return None
    rows = []
    for hold in holds:
        if hold.line is None:
            where = "Off the braced lines"
        else:
            s = hold.line
            u = s.line.station_m(hold.at)
            near, far = s.from_start(u, u), s.line.length_m - s.from_start(u, u)
            end = _compass(s)[0 if near <= far else 1]
            where = f"{s.mark}, {_length(max(0.0, min(near, far)))} from {end}"
        cast = (f'Cast in, {hold.embedment_in:g}" deep' if hold.embedment_in is not None
                else f"On {hold.anchor} anchor bolt" if hold.anchor else "Not stated")
        load = hold.allowable
        rows.append((
            hold.mark, hold.part, where, cast,
            "Not published" if load is None or load.uplift_lb is None
            else f"{load.uplift_lb:,.0f} lb",
            f"End of panel {hold.panel}" if hold.panel
            else "Foundation corner" if hold.derived else "Beside an opening"))
    notes = [f"A panel end hold-down needs {MIN_END_HOLDOWN_LB:.0f} lb or more (IRC Figure "
             "R602.10.7). One not at a panel end is not counted in this bracing."]
    for part, load in dict((hold.part, hold.allowable) for hold in holds).items():
        notes.append(f"Fasten each {part} with {_fasteners(load.fasteners)}." if load is not None
                     else f"{part}: fasteners not stated.")
    return ScheduleTable("HOLD-DOWN SCHEDULE", (
        "MARK", "PART", "ON LINE", "ANCHORAGE", "TENSION", "FOR"),
        tuple(rows), tuple(notes))


def _other_table(model: ResolvedModel, lines: Sequence[SheetLine]) -> ScheduleTable | None:
    rows = []
    register = view_index(model).where("schedule.engineering")
    for s in lines:
        if s.line.kind == KIND_ENGINEERED:
            roof = diaphragm_roof_over(model, s.line.wall_tags)
            under = f" for the {roof_name(model, roof).lower()}" if roof else ""
            why = f"Engineered shear wall{under}, not prescriptive bracing."
            rows.append((s.mark, s.wall, _length(s.line.length_m),
                         why + (f" See {register}." if register else "")))
        elif s.line.kind in _WHY:
            rows.append((s.mark, s.wall, _length(s.line.length_m), _WHY[s.line.kind]))
    if not rows:
        return None
    return ScheduleTable("LINES WITH NO REQUIRED PANEL LENGTH",
                         ("LINE", "WALL", "LENGTH", "WHY"), tuple(rows))


def _key(lines: Sequence[SheetLine], holds: Sequence[HoldDown]) -> NoteBlock:
    grades = [grade for s in lines for _mark, grade in s.panels]
    rows = [("○", "Braced wall line. It keeps its number or letter on every floor.")]
    if any(g.contributes_in > 0.0 for g in grades):
        rows.append(("■", "Braced wall panel: 1.2 is panel 2 on line 1."))
    if any(g.contributes_in <= 0.0 for g in grades):
        rows.append(("□", "Panel that does not count."))
    if holds:
        rows.append(("▲", "Hold-down, HD in the schedule."))
    if any(s.line.kind == KIND_ENGINEERED for s in lines):
        rows.append(("SW", "Engineered shear wall, hatched."))
    return NoteBlock("PLAN KEY", tuple(f"{sign}    {words}" for sign, words in rows),
                     numbered=False)


def _notes(model: ResolvedModel, storey: str, lines: Sequence[SheetLine]) -> NoteBlock:
    """Sentences, numbered: what to build, what to check on site, what is still open."""
    notes: list[str] = []
    methods = {g.panel.method for s in lines for _mark, g in s.panels}
    storeys = model.plan.level_of(storey)
    if methods:
        notes.append("The panels shown are the designated braced wall panels (IRC R602.10). "
                     "Keep each one full height, with no door or window in it (IRC R602.10.2).")
        if "CS-WSP" in methods:
            notes.append("CS-WSP is continuous wood structural panel sheathing: sheathe the "
                         "whole line, above and below openings too (IRC R602.10.4.2).")
        if "WSP" in methods:
            notes.append("WSP is a wood structural panel braced panel (IRC R602.10.4).")
        if "CS-PF" in methods:
            notes.append("CS-PF is a continuously sheathed portal frame beside the opening. Build "
                         "it as IRC Figure R602.10.6.4 shows.")
        first = len(notes) + 1
        notes += [
            "Where joists run square to a panel, put a rim joist, band joist or blocking along "
            "its full length, top and bottom. Where joists run parallel, put a parallel framing "
            "member or full-depth blocking at 16\" o.c. (IRC R602.10.8).",
            "Fasten the plates to the framing per IRC Table R602.3(1), and to concrete per IRC "
            "R403.1.6.",
            f"The framer checks notes {first} and {first + 1} at every panel before the framing "
            "inspection. The results on this sheet depend on them."]
    by_wall = {tag: s.mark for s in lines for tag in s.line.wall_tags
               if s.line.storey in storeys}
    notes += sill_anchor_notes(model, storeys, lambda tags: _lines_words(tags, by_wall))
    delivered: dict[str, list[str]] = {}
    for s in _graded(lines):
        for roof in s.line.delivered_by:
            delivered.setdefault(roof, []).append(s.mark)
    register = view_index(model).where("schedule.engineering")
    for roof, marks in delivered.items():
        notes.append(f"{_marks_words(marks)} also carry the lateral load of the "
                     f"{roof_name(model, roof).lower()} (IRC R301.1.3), on the length provided "
                     "past the length required."
                     + (f" See {register}." if register else ""))
    kinds = {line.kind for tag in storeys for line in braced_wall_lines(model, tag)}
    if KIND_INTERIOR in kinds:
        notes.append("Interior partitions are not braced wall lines on this plan.")
    if KIND_FOUNDATION in kinds:
        notes.append("Concrete foundation walls and curbs need no braced wall panels "
                     "(IRC R404).")
    if not _graded(lines):
        notes.insert(0, "No line on this level needs braced wall panels (IRC R602.10).")
    for s in _graded(lines):
        if s.evaluation.required_ft is None:
            notes.append(f"Open item, line {s.mark}: the required length is not determined. "
                         f"{'; '.join(s.evaluation.gaps)}. The designer closes it before the "
                         "permit is issued.")
    for tag in storeys:
        for panel in resolved_braced_wall_panels(model, tag)[1]:
            notes.append(f"Open item: braced wall panel {panel.tag} {panel.reason}. The designer "
                         "closes it before framing.")
    return NoteBlock("BRACED WALL NOTES", tuple(notes))


def _marks_words(marks: Sequence[str]) -> str:
    if len(marks) == 1:
        return f"Line {marks[0]}"
    return f"Lines {', '.join(marks[:-1])} and {marks[-1]}"


def _lines_words(tags: Sequence[str], by_wall: dict[str, str]) -> str:
    marks = sorted({by_wall[tag] for tag in tags if tag in by_wall})
    words = _marks_words(marks).replace("Line", "line") if marks else ""
    if any(tag not in by_wall for tag in tags):
        return f"{words} and the other walls" if words else "the other walls"
    return words
