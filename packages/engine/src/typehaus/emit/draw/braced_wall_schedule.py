"""S-103's schedules and notes: what each braced line owes and has, every table factor read,
the panels, the hold-downs, and what the site must do for the pass to stand.

Every number is off the graded ``LineEvaluation`` of the real model; none is worked out here.
"""

from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from typehaus.checks.structural.bracing_eval import LineEvaluation, PanelGrade
from typehaus.checks.structural.bracing_joints import JOINTS_BLOCKED_METHODS
from typehaus.checks.structural.bracing_tables import (
    END_CONDITIONS,
    GYPSUM_OMITTED_METHODS,
    HOLD_DOWN_FACTOR_METHODS,
    MIN_END_HOLDOWN_LB,
)
from typehaus.checks.structural.portal_frames import FIGURE, PORTAL
from typehaus.checks.structural.sill_bearing import sill_anchor_notes
from typehaus.emit.draw.braced_wall_garage import garage_notes
from typehaus.emit.draw.braced_wall_marks import HoldDown, SheetLine, drawn_lines
from typehaus.emit.draw.braced_wall_minimum import is_tight, minimum_words
from typehaus.emit.draw.braced_wall_nailing import nailing_table
from typehaus.emit.draw.braced_wall_open_items import braced_wall_open_items
from typehaus.emit.draw.braced_wall_portals import portal_table
from typehaus.emit.draw.detail_strap import KEY as STRAP_KEY
from typehaus.emit.draw.detail_strap import passes_floor
from typehaus.emit.draw.foundation_holds import hold_sheets
from typehaus.emit.draw.hardware_marks import hardware_items, part_marks
from typehaus.emit.draw.open_items import open_items_table
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.structural_words import fastener_words
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import roof_name, storey_name
from typehaus.jurisdictions.plain_words import LATERAL
from typehaus.quantities import M_PER_IN
from typehaus.resolve.braced_walls import (
    KIND_ENGINEERED,
    KIND_FOUNDATION,
    KIND_GABLE_END,
    KIND_INFILL,
    KIND_INTERIOR,
    KIND_PLATE,
    diaphragm_roof_over,
)
from typehaus.resolve.framing.strap_studs import needs_double
from typehaus.resolve.model import ResolvedModel

HOLD_DOWNS = "HOLD-DOWN SCHEDULE"
#: Table R602.10.3(2)'s items, as column heads. The first four are read for every line.
_ITEMS = {1: "1:\u00a0WIND EXPOSURE", 2: "2:\u00a0RIDGE HEIGHT", 3: "3:\u00a0STORY HEIGHT",
          4: "4:\u00a0LINE COUNT", 6: "6:\u00a0GYPSUM", 8: "8:\u00a0BLOCKING"}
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


#: A failed per-panel rule, by the section its finding cites.
_FAILS = {
    "IRC R602.10.2": "opening in a panel",
    "IRC R602.10.2.2": "panel spacing",
    "IRC R602.10.2.3": "one panel where two are needed",
    "IRC R602.10.4.4": "unblocked sheathing joint in a panel",
    "IRC R602.10.5": "panel under its minimum length",
    "IRC R602.10.7": "end condition",
    "IRC R602.10.9": "panel support below",
}


def bracing_blocks(model: ResolvedModel, storey: str, lines: Sequence[SheetLine],
                   holds: Sequence[HoldDown], strings: str = "",
                   grid: bool = False) -> list[ScheduleBlock]:
    """``strings`` says what the plan's dimensions run to; ``grid``: it borrows other lines."""
    blocks: list[ScheduleBlock | None] = [
        _line_table(lines), _end_condition_table(lines), _factor_table(lines),
        _other_table(model, lines),
        _panel_table(lines, holds), nailing_table(model, lines), portal_table(model, lines),
        _hold_down_table(model, holds), _key(lines, holds, grid),
        _notes(model, storey, lines, strings),
        open_items_table(model, braced_wall_open_items(model, storey, lines))]
    return [block for block in blocks if block is not None]


def _graded(lines: Sequence[SheetLine]) -> list[SheetLine]:
    return [s for s in lines if s.evaluation is not None]


def _feet(value: float, places: int = 2) -> str:
    return f"{value:.{places}f}'"


def _places(e: LineEvaluation) -> int:
    """Decimals enough that a line short of its length never prints as equal to it."""
    places = 2
    if e.required_ft is not None and not e.ok:
        while places < 6 and _feet(e.required_ft, places) == _feet(e.provided_ft, places):
            places += 1
    return places


def line_result(s: SheetLine) -> str:
    """The checks' verdict on the line: its length and every per-panel rule."""
    e = s.evaluation
    fails = list(dict.fromkeys(_FAILS.get(f.code_ref or "", "panel rule") for f in s.findings))
    if e.panels and e.required_ft is not None and not e.ok:
        fails.insert(0, "length")
    told = f"FAILS: {', '.join(fails)}" if fails else ""
    if not e.panels or e.required_ft is None:
        why = "no panel shown" if not e.panels else "required length not found"
        told = f"Not evaluated: {why}" + (f". {told}" if told else "")
    return told or "Meets"


def _length(meters: float) -> str:
    return feet_inches_8th(meters / M_PER_IN, 8).replace(" ", "\u00a0")


_END = {"W": "west", "E": "east", "S": "south", "N": "north"}


def _compass(s: SheetLine) -> tuple[str, str]:
    """The plan names of a line's first and last end."""
    return ("W", "E") if s.line.direction == "x" else ("S", "N")


def _line_table(lines: Sequence[SheetLine]) -> ScheduleTable | None:
    graded = _graded(lines)
    if not graded:
        return None
    rows = []
    for s in graded:
        e = s.evaluation
        places = _places(e)
        ends = {end.end: end.condition for end in s.ends}
        first, last = ("start", "end") if s.runs_up else ("end", "start")
        told = ", ".join(f"{name} {ends[at] or 'none'}" for name, at in
                         zip(_compass(s), (first, last), strict=True) if at in ends)
        methods = dict.fromkeys(g.panel.method for g in e.panels)
        required = e.required_ft
        rows.append((s.mark, s.wall, ", ".join(methods) or "No panel", _length(s.line.length_m),
                     str(len(e.panels)), "Open" if required is None else _feet(required, places),
                     _feet(e.provided_ft, places), line_result(s), told or "None"))
    return ScheduleTable("BRACED WALL LINE SCHEDULE", (
        "LINE", "WALL", "METHOD", "LENGTH", "PANELS", "REQUIRED", "PROVIDED", "RESULT",
        "END CONDITIONS"), tuple(rows))


def _end_condition_table(lines: Sequence[SheetLine]) -> ScheduleTable | None:
    """What the end-condition numbers of the line schedule stand for."""
    used = sorted({end.condition for s in _graded(lines) for end in s.ends
                   if end.condition is not None})
    if not used:
        return None
    return ScheduleTable("END CONDITIONS, IRC FIGURE R602.10.7", ("NO.", "AT THE END OF THE LINE"),
                         tuple((str(n), _sentence(END_CONDITIONS[n])) for n in used))


def _sentence(words: str) -> str:
    return words[:1].upper() + words[1:]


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
        cells = ["\n".join((f"× {found[i].value:.2f}", *found[i].reading)) if i in found else "–"
                 for i in items]
        required = "Open" if e.required_ft is None else _feet(e.required_ft, _places(e))
        groups.setdefault((f"{speed}\n{story}", spacing, f"{e.base.value:g}'", *cells, required),
                          []).append(s.mark)
    rows = [(", ".join(marks), *cells) for cells, marks in groups.items()]
    methods = sorted({g.panel.method for s in graded for g in s.evaluation.panels})
    notes = ["Base length: IRC Table R602.10.3(1), at the wind speed, story and line spacing "
             "shown. Items 1 to 8: Table R602.10.3(2). Required = base × every item."]
    if not methods:
        notes.append("Items 5, 6 and 8 depend on the panels, and none is shown.")
    elif not set(methods) & set(HOLD_DOWN_FACTOR_METHODS):
        notes.append(f"Item 5 (end hold-downs) is not for method {', '.join(methods)}.")
    else:
        notes.append("Item 5 (end hold-downs) is not claimed.")
    notes += _item_notes(graded) if methods else []
    if any(text.startswith(_NOT_COUNTED) for s in graded for text in s.evaluation.not_taken):
        notes.append("The attic is not counted as a story (IRC R325.6). Its gable walls are in "
                     "item 2.")
    return ScheduleTable("REQUIRED LENGTH, FACTOR BY FACTOR", (
        "LINES", "WIND SPEED, STORY", "LINE SPACING", "BASE",
        *(_ITEMS.get(i, str(i)) for i in items), "REQUIRED"), tuple(rows), tuple(notes))


def _method(s: SheetLine) -> str:
    panels = s.evaluation.panels
    return panels[0].panel.method if panels else "CS-WSP"  # what the check read it as


def _item_notes(graded: Sequence[SheetLine]) -> list[str]:
    """Items 6 and 8 as each line's evaluation read them, one sentence per answer."""
    said: dict[str, list[str]] = {}
    no_gypsum: list[str] = []
    for s in graded:
        e, method = s.evaluation, _method(s)
        found = {f.item: f for f in e.factors}
        if 6 in found:
            bare = set(found[6].found)
            no_gypsum += [m for m, g in s.panels if bare & set(g.panel.wall_tags)]
            told = ""
        elif method in GYPSUM_OMITTED_METHODS:
            told = "Item 6 does not apply: gypsum board is inside every panel"
        else:
            told = f"Item 6 is not for method {method}"
        if told:
            said.setdefault(told, []).append(s.mark)
        if e.blocking == "unblocked":
            heights = ", ".join(f'{h:g}"' for h in found[8].found)
            told = f"Item 8 applies: unblocked sheathing joints at {heights} above the bottom plate"
        else:
            told = {
                "blocked": "Item 8 does not apply: no unblocked horizontal joint in a panel",
                "method": f"Item 8 is not for method {method}"
                + (": block every horizontal joint in a panel"
                   if method in JOINTS_BLOCKED_METHODS else ""),
                "no sheathing": "Item 8 is not evaluated: the walls list no sheathing",
            }.get(e.blocking, "Item 8 is not evaluated: the sheathing sheet length is not given")
        said.setdefault(told, []).append(s.mark)
    everyone = len(graded)
    applies = ([f"Item 6 applies: no gypsum board inside panels {', '.join(no_gypsum)}."]
               if no_gypsum else [])
    return applies + [told + (f" ({_marks_words(marks).replace('Line', 'line')})."
                    if len(marks) < everyone else ".")
            for told, marks in sorted(said.items())]


def _opening(grade: PanelGrade) -> str:
    """The opening beside a panel, then the taller table row it was read at."""
    height, read = grade.panel.adjacent_opening_height_in, grade.minimum
    if height is None or (read is not None and not read.reading):
        return "–"
    whole, part = divmod(Fraction(round(height * 16.0), 16), 1)
    here = f"{whole}\u00a0{part}\"" if part else f'{whole}"'
    return here if read is None or read.reading[0] == here else f"{here} ({read.reading[0]})"


def _panel_table(lines: Sequence[SheetLine], holds: Sequence[HoldDown]) -> ScheduleTable | None:
    at_panel: dict[str, list[str]] = {}
    for hold in holds:
        if hold.panel:
            at_panel.setdefault(hold.panel, []).append(hold.mark)
    rows, under, unlisted = [], [], []
    for s in lines:
        for mark, grade in s.panels:
            p = grade.panel
            rows.append((
                mark, _length(s.from_start(p.u0_m, p.u1_m)), _length(p.u1_m - p.u0_m),
                "Not listed" if grade.minimum is None else minimum_words(grade.minimum.value),
                _opening(grade), _feet(grade.contributes_in / 12.0),
                ", ".join(at_panel.get(mark, ())) or "–"))
            if grade.minimum is None:
                unlisted.append(mark)
            elif grade.contributes_in <= 0.0:
                under.append(mark)
    if not rows:
        return None
    columns = ["PANEL", "STARTS AT", "LENGTH", "MINIMUM", "OPENING BESIDE", "COUNTS", "HOLD-DOWN"]
    beside = any(row[4] != "–" for row in rows)
    notes = ["Starts at: from the line's south or west end. Minimum length: IRC Table R602.10.5"
             + (", for the taller opening beside the panel." if beside else ".")]
    if any("(" in row[4] for row in rows):
        notes.append("In parentheses: the opening height of the table row used.")
    if tight := [mark for s in lines for mark, grade in s.panels if is_tight(grade)]:
        notes.append(f"{', '.join(tight)}: less than 1/2\" over the minimum. Lay out this panel "
                     "first and do not let the opening move toward it.")
    if under:
        notes.append(f"{', '.join(under)}: under the minimum length, so it counts as zero. "
                     "Drawn open.")
    if unlisted:
        notes.append(f"{', '.join(unlisted)}: the table lists no minimum for this method, wall "
                     "height and opening, so it counts as zero. Drawn open.")
    for at in (6, 4):  # a column with nothing in it says nothing
        if all(row[at] == "–" for row in rows):
            columns.pop(at)
            rows = [row[:at] + row[at + 1:] for row in rows]
    return ScheduleTable("BRACED WALL PANEL SCHEDULE", tuple(columns), tuple(rows), tuple(notes))


def _hold_down_table(model: ResolvedModel, holds: Sequence[HoldDown]) -> ScheduleTable | None:
    if not holds:
        return None
    marks = part_marks(hardware_items(model))
    rows = []
    for hold in holds:
        line = hold.line.mark if hold.line is not None else "—"
        if hold.at is None:
            where = "Location not given"
        elif hold.line is None:
            where = "Off the braced lines"
        else:
            s = hold.line
            u = s.line.station_m(hold.at)
            near, far = s.from_start(u, u), s.line.length_m - s.from_start(u, u)
            end = _END[_compass(s)[0 if near <= far else 1]]
            where = f"{_length(max(0.0, min(near, far)))} from {end}"
        cast = (f'Cast in, {hold.embedment_in:g}" deep' if hold.embedment_in is not None
                else f"On {hold.anchor} anchor bolt" if hold.anchor else "—")
        load = hold.allowable
        rows.append((
            hold.mark, f"{hold.part} ({marks[hold.part]})" if hold.part in marks else hold.part,
            line, where, cast,
            "Not published" if load is None or load.uplift_lb is None
            else f"{load.uplift_lb:,.0f} lb",
            f"End of panel {hold.panel}" if hold.panel
            else f"Not counted in this bracing: {hold.uncounted}"))
    notes = []
    if any(hold.at is not None and hold.line is not None for hold in holds):
        cast_on = hold_sheets(model, (hold.tag for hold in holds))
        notes.append("A line ends at the outside corner of the sheathing."
                     + (f" To set one in the forms, use {cast_on}, measured from concrete."
                        if cast_on else ""))
    notes += [f"A panel end hold-down needs {MIN_END_HOLDOWN_LB:.0f} lb or more (IRC Figure "
             "R602.10.7)."]
    if (parts := view_index(model).cite("schedule.hardware")) and any(
            hold.part in marks for hold in holds):
        notes.append(f"AN marks are the parts on {parts}.")
    if any(passes_floor(model, strap) for strap in model.embedded_straps
           if strap.tag in {hold.tag for hold in holds}) and (
            detail := view_index(model).where(f"detail.{STRAP_KEY}")):
        notes.append(f"A strap that passes a floor: see {detail}.")
    if any(hold.embedment_in is not None and needs_double(hold.part) for hold in holds):
        notes.append("Each cast-in strap nails to two studs side by side, centered behind it. "
                     "Add a stud wherever the wall's own spacing leaves one out.")
    for part, load in dict((hold.part, hold.allowable) for hold in holds).items():
        notes.append(f"{part}: fasten as its maker prints it." if load is None
                     else f"Fasten each {part} with {fastener_words(load.fasteners)}.")
    return ScheduleTable(HOLD_DOWNS, (
        "MARK", "PART", "LINE", "FROM END OF LINE", "ANCHORAGE", "TENSION", "FOR"),
        tuple(rows), tuple(notes))


def _other_table(model: ResolvedModel, lines: Sequence[SheetLine]) -> ScheduleTable | None:
    rows = []
    register = view_index(model).where("schedule.engineering")
    for s in lines:
        if s.line.kind == KIND_ENGINEERED:
            roof = diaphragm_roof_over(model, s.line.wall_tags)
            under = f" for the {roof_name(model, roof).lower()}" if roof else ""
            why = f"Engineered shear wall{under}, not prescriptive bracing."
            part = f', "{LATERAL}"' if roof else ""
            rows.append((s.mark, s.wall, _length(s.line.length_m),
                         why + (f" See {register}{part}." if register else "")))
        elif s.line.kind in _WHY:
            rows.append((s.mark, s.wall, _length(s.line.length_m), _WHY[s.line.kind]))
    if not rows:
        return None
    return ScheduleTable("LINES WITH NO REQUIRED PANEL LENGTH",
                         ("LINE", "WALL", "LENGTH", "WHY"), tuple(rows))


def _key(lines: Sequence[SheetLine], holds: Sequence[HoldDown], grid: bool) -> NoteBlock:
    grades = [grade for s in lines for _mark, grade in s.panels]
    rows = [("○", "Braced wall line. Lines that stack from floor to floor share one mark.")]
    if grid:
        rows.append(("○", "Drawn thin: a line on another floor, to measure from."))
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


def _notes(model: ResolvedModel, storey: str, lines: Sequence[SheetLine],
           strings: str) -> NoteBlock:
    """Sentences, numbered: what to build, what to check on site."""
    notes = [strings] if strings else []
    methods = {g.panel.method for s in lines for _mark, g in s.panels}
    storeys = model.plan.level_of(storey)
    if methods:
        notes.append("The panels shown are the designated braced wall panels (IRC R602.10). "
                     "Keep each one full height, with no offset, door or window in it (IRC "
                     "R602.10.2).")
        if "CS-WSP" in methods:
            notes.append("CS-WSP is continuous wood structural panel sheathing: sheathe the "
                         "whole line, above and below openings too (IRC R602.10.4.2).")
        if "WSP" in methods:
            notes.append("WSP is a wood structural panel braced panel (IRC R602.10.4).")
        if PORTAL in methods:
            notes.append(f"{PORTAL} is a continuously sheathed portal frame beside the opening: "
                         f"the header, strapped and nailed to the panels as {FIGURE} shows. See "
                         "PORTAL FRAMES.")
        notes += garage_notes(model, lines)
        first = len(notes) + 1
        notes += [
            "Where joists run square to a panel, put a rim joist, band joist or blocking along "
            "its full length, top and bottom. Where joists run parallel, put a parallel framing "
            "member or full-depth blocking at 16\" o.c. (IRC R602.10.8).",
            "Fasten the plates to the framing per IRC Table R602.3(1), and to concrete per IRC "
            "R403.1.6.",
            f"The bracing results depend on notes {first} and {first + 1}, and the bracing check "
            "did not cover either one. The framer verifies both at every panel before the "
            "framing inspection."]
        notes += _story_notes(lines)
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
    kinds = {line.kind for tag in storeys for line in drawn_lines(model, tag)}
    if KIND_INTERIOR in kinds:
        notes.append("Interior partitions are not braced wall lines on this plan.")
    if KIND_FOUNDATION in kinds:
        notes.append("Concrete foundation walls and curbs need no braced wall panels "
                     "(IRC R404).")
    if not _graded(lines):
        notes.insert(0, "No braced wall panels are drawn: no line on this level needs them (IRC "
                        "R602.10)." + (" The schedule of lines gives the reason for each one."
                                       if lines else ""))
    return NoteBlock("BRACED WALL NOTES", tuple(notes))


def _story_notes(lines: Sequence[SheetLine]) -> list[str]:
    """How many stories each stack was counted as, which picks the table's story row."""
    stacks = dict.fromkeys(s.evaluation.stories for s in _graded(lines) if s.evaluation.stories)
    told = "; ".join(f"{len(stack)} ({', '.join(storey_name(tag).lower() for tag in stack)})"
                     for stack in stacks)
    return [f"Stories counted for bracing: {told}."] if told else []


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
