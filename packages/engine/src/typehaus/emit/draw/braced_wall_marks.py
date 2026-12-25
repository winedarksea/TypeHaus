"""What S-103 calls things: one mark a braced wall line and one a hold-down for the whole
house, panels keyed off the line.

Lines that stand over one another share a mark, so line 1 is line 1 on every floor. Nothing
here is graded: a line carries the evaluation and end conditions the checks made of it.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace

from typehaus.checks.registry import run_scope
from typehaus.checks.structural.braced_wall_panels import (
    EndCondition,
    end_conditions,
    line_findings,
)
from typehaus.checks.structural.bracing_eval import LineEvaluation, PanelGrade, evaluate_storey
from typehaus.checks.structural.bracing_tables import MIN_END_HOLDOWN_LB
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import storey_name
from typehaus.findings import Finding
from typehaus.hardware.catalog import AllowableLoads, allowable_for_model
from typehaus.model.enums import ConnectorKind
from typehaus.quantities import M_PER_IN
from typehaus.resolve import compass
from typehaus.resolve.braced_walls import (
    KIND_BRACED,
    KIND_ENGINEERED,
    KIND_FOUNDATION,
    KIND_INTERIOR,
    BracedWallLine,
    braced_wall_lines,
    diaphragm_roof_over,
    line_openings,
    resolved_braced_wall_panels,
)
from typehaus.resolve.model import ResolvedModel

#: Lines this close across their run, on different floors, are one line.
_ONE_LINE_M = 12.0 * M_PER_IN
_LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"   #: no I or O: they read as 1 and 0
_UNMARKED = frozenset({KIND_ENGINEERED, KIND_FOUNDATION, KIND_INTERIOR})
_COMPASS_WORDS = {"N": "north", "E": "east", "S": "south", "W": "west"}

Key = tuple[str, str]


@dataclass(frozen=True)
class SheetLine:
    """One line as the sheet shows it. ``side`` is +1 where outdoors is up or right of it."""

    line: BracedWallLine
    mark: str
    wall: str                                  #: "House west wall"
    side: float
    evaluation: LineEvaluation | None = None
    ends: tuple[EndCondition, ...] = ()
    findings: tuple[Finding, ...] = ()         #: the per-panel rules it fails

    @property
    def across(self) -> float:
        """Its place across its own run, metres."""
        return self.line.p0[1] if self.line.direction == "x" else self.line.p0[0]

    @property
    def panels(self) -> list[tuple[str, PanelGrade]]:
        grades = self.evaluation.panels if self.evaluation is not None else ()
        return [(f"{self.mark}.{i}", grade) for i, grade in enumerate(
            sorted(grades, key=lambda g: self.from_start(g.panel.u0_m, g.panel.u1_m)), 1)]

    @property
    def runs_up(self) -> bool:
        """Whether the line runs north or east from ``p0``."""
        axis = 0 if self.line.direction == "x" else 1
        return self.line.p1[axis] >= self.line.p0[axis]

    def from_start(self, u0: float, u1: float) -> float:
        """How far a run begins from the line's south or west end, metres."""
        return u0 if self.runs_up else self.line.length_m - u1


@dataclass(frozen=True)
class HoldDown:
    mark: str
    tag: str
    part: str
    at: tuple[float, float] | None   #: ``None`` where nobody has placed it
    line: SheetLine | None
    panel: str                    #: the panel end the check credits it at, else ""
    uncounted: str                #: why it is credited nowhere
    embedment_in: float | None    #: cast-in depth of a strap
    anchor: str                   #: the bolt under a seated one
    allowable: AllowableLoads | None


def drawn_lines(model: ResolvedModel, storey: str) -> list[BracedWallLine]:
    """``braced_wall_lines``, once a model: for drawing only, which never mutates it."""
    return list(memo(model, ("braced_lines", storey),
                     lambda: braced_wall_lines(model, storey)))


def line_marks(model: ResolvedModel) -> dict[Key, str]:
    """``(storey, tag) -> mark``: numbers west to east, letters south to north, ``SW`` for an
    engineered wall. House-wide."""
    level = {s: primary.tag for primary, here in model.plan.levels() for s in
             [storey.tag for storey in here]}
    found: dict[str, list[tuple[float, str, Key]]] = {"x": [], "y": []}
    marks: dict[Key, str] = {}
    engineered = 0
    for storey in model.plan.storeys:
        for line in drawn_lines(model, storey.tag):
            key = (storey.tag, line.tag)
            if line.kind == KIND_ENGINEERED:
                engineered += 1
                marks[key] = f"SW{engineered}"
            elif line.kind not in _UNMARKED:
                across = line.p0[1] if line.direction == "x" else line.p0[0]
                found[line.direction].append((across, level.get(storey.tag, storey.tag), key))
    for direction, rows in found.items():
        groups: list[tuple[float, set[str], list[Key]]] = []
        for across, where, key in sorted(rows):
            # The same derived chain first, then the nearest.
            home = min((g for g in groups if across - g[0] < _ONE_LINE_M and where not in g[1]),
                       key=lambda g: (key[1] not in {tag for _s, tag in g[2]}, across - g[0]),
                       default=None)
            if home is None:
                groups.append((across, {where}, [key]))
            else:
                home[1].add(where)
                home[2].append(key)
        for index, (_at, _where, keys) in enumerate(groups):
            mark = str(index + 1) if direction == "y" else _letter(index)
            marks.update(dict.fromkeys(keys, mark))
    return marks


def shear_wall_words(model: ResolvedModel, roofs: Sequence[str]) -> str:
    """``SW1 on S-103.2``: the engineered walls that take ``roofs``' wind load."""
    index, found = view_index(model), {}
    level = {s.tag: primary.tag for primary, here in model.plan.levels() for s in here}
    for (storey, tag), mark in line_marks(model).items():
        line = next(x for x in drawn_lines(model, storey) if x.tag == tag)
        if (line.kind == KIND_ENGINEERED and diaphragm_roof_over(model, line.wall_tags) in roofs
                and (sheet := index.cite(f"bracing.{level.get(storey, storey)}"))):
            found.setdefault(sheet, []).append(mark)
    return "; ".join(f"{', '.join(marks)} on {sheet}" for sheet, marks in found.items())


def _letter(index: int) -> str:
    turn, at = divmod(index, len(_LETTERS))
    return _LETTERS[at] * (turn + 1)


def sheet_lines(model: ResolvedModel, storey: str) -> list[SheetLine]:
    """Every marked line on ``storey``'s level, each graded on its own storey."""
    # Keyed on the set too: a finding's words may cite its sheets. The index is kept beside
    # the lines so its id stays its own.
    index = view_index(model)
    return list(memo(model, ("sheet_lines", storey, id(index)),
                     lambda: (index, _sheet_lines(model, storey)))[1])


def grid_lines(model: ResolvedModel, storey: str, lines: list[SheetLine]) -> list[SheetLine]:
    """Lines of the building's other floors, nearest first, that place this one: the marks this
    level lacks on an axis where it has no two lines of its own to measure between."""
    marks, here = line_marks(model), {s.mark for s in lines}
    order = [primary.tag for primary, _here in model.plan.levels()]
    own = {model.plan.building_of(s.line.storey) for s in lines}
    level = {tag: i for i, primary in enumerate(order) for tag in model.plan.level_of(primary)}
    out: dict[str, SheetLine] = {}
    for direction in ("x", "y"):
        if not lines or sum(s.line.direction == direction for s in lines) > 1:
            continue
        for tag in sorted(level, key=lambda t: abs(level[t] - level[storey])):
            if model.plan.building_of(tag) not in own:
                continue
            for line in drawn_lines(model, tag):
                mark = marks.get((tag, line.tag), "")
                if (line.direction == direction and line.kind == KIND_BRACED
                        and mark and mark not in here):
                    out.setdefault(mark, SheetLine(line, mark, "", _outdoors(model, line)))
    return list(out.values())


def _sheet_lines(model: ResolvedModel, storey: str) -> list[SheetLine]:
    with run_scope():
        return _graded_lines(model, storey)


def _graded_lines(model: ResolvedModel, storey: str) -> list[SheetLine]:
    marks = line_marks(model)
    out = []
    for tag in model.plan.level_of(storey):
        lines = drawn_lines(model, tag)
        graded = {e.line.tag: e for e in evaluate_storey(model, tag)}
        panels = resolved_braced_wall_panels(model, tag, lines)[0]
        for line in lines:
            if (tag, line.tag) not in marks:
                continue
            ends = (tuple(end_conditions(model, tag, line, lines, panels))
                    if line.kind == KIND_BRACED else ())
            mine = [p for p in panels if p.line_tag == line.tag]
            failed = (tuple(line_findings(model, tag, line, lines, mine, panels))
                      if line.kind == KIND_BRACED and mine else ())
            side = _outdoors(model, line)
            out.append(SheetLine(line, marks[tag, line.tag], _wall_name(model, storey, line, side),
                                 side, graded.get(line.tag), ends, failed))
    return sorted(out, key=lambda s: (s.mark.startswith("SW"), s.line.direction == "x",
                                      len(s.mark), s.mark, s.line.storey))


def _outdoors(model: ResolvedModel, line: BracedWallLine) -> float:
    axis = 1 if line.direction == "x" else 0
    # An engineered screen may stand between buildings: outdoors is off the whole level.
    storeys = ({line.storey} if line.kind != KIND_ENGINEERED
               else set(model.plan.level_of(line.storey)))
    ends = [p[axis] for wall in model.walls if wall.storey in storeys for p in wall.axis]
    return 1.0 if line.p0[axis] >= (min(ends) + max(ends)) / 2.0 else -1.0


def _wall_name(model: ResolvedModel, storey: str, line: BracedWallLine, side: float) -> str:
    """``House west wall``: the building only where the level carries lines of several."""
    normal = (0.0, side) if line.direction == "x" else (side, 0.0)
    if line.kind == KIND_ENGINEERED:
        return building_name(model, line.storey)
    facing = _COMPASS_WORDS[compass.facade_name(normal, model.plan.project.site)]
    place = place_names(model, storey).get(line.storey, "")
    return f"{place} {facing} wall" if place else f"{facing.capitalize()} wall"


def building_name(model: ResolvedModel, storey: str) -> str:
    building = model.plan.building(model.plan.building_of(storey))
    return building.name if building is not None else storey_name(storey)


def place_names(model: ResolvedModel, storey: str) -> dict[str, str]:
    """``storey tag -> "House"``, empty where the level's lines are all in one place."""
    here = [tag for tag in model.plan.level_of(storey)
            if any(line.kind not in (KIND_FOUNDATION, KIND_INTERIOR)
                   for line in drawn_lines(model, tag))]
    if len(here) < 2:
        return {}
    names = {}
    for tag in here:
        owner = model.plan.building_of(tag)
        alone = sum(model.plan.building_of(other) == owner for other in here) == 1
        names[tag] = building_name(model, tag) if alone else storey_name(tag)
    return names


#: A device this close to an opening's edge, or to a line's end, stands beside it.
_BESIDE_M = 12.0 * M_PER_IN


def hold_downs(model: ResolvedModel, storey: str, lines: list[SheetLine]) -> list[HoldDown]:
    """Every hold-down at the foot of a wall on the level or named by a panel on it, in line
    order; one with no position last."""
    marks = hold_down_marks(model)
    return [replace(row, mark=marks[row.tag]) for row in _hold_downs(model, storey, lines)]


def hold_down_marks(model: ResolvedModel) -> dict[str, str]:
    """``tag -> HD1``, numbered through the house, lowest floor first."""
    def number() -> dict[str, str]:
        out: dict[str, str] = {}
        for primary, _here in model.plan.levels():
            for row in _hold_downs(model, primary.tag, sheet_lines(model, primary.tag)):
                out.setdefault(row.tag, f"HD{len(out) + 1}")
        return out

    return memo(model, ("hold_down_marks", len(model.embedded_straps)), number)


def _hold_downs(model: ResolvedModel, storey: str, lines: list[SheetLine]) -> list[HoldDown]:
    storeys = set(model.plan.level_of(storey))
    named = {ref: (s, name) for s in lines for name, grade in s.panels
             for ref in grade.panel.hold_down_refs}
    credited = {end.device for s in lines for end in s.ends if end.device}
    straps = {strap.tag: strap for strap in model.embedded_straps}
    bolts = [e for e in model.plan.all_elements() if e.element_kind == "Connector"
             and e.kind is ConnectorKind.ANCHOR_BOLT and e.position is not None]
    rows = [(s.tag, s.part, s.leaf_xy, s.framed_tag) for s in straps.values()]
    here = {e.tag for tag in storeys for e in model.plan.storey_elements(tag)}
    for element in model.plan.all_elements():
        if (element.element_kind == "Connector" and element.kind is ConnectorKind.HOLD_DOWN
                and element.tag not in straps):
            framed = next((t for t in element.connects if (w := model.wall(t)) is not None
                           and not w.is_foundation), None)
            rows.append((element.tag, element.size or "",
                         None if element.position is None else element.position.xy_m, framed))
    found = []
    for tag, part, at, framed in rows:
        wall = model.wall(framed) if framed else None
        if tag not in named and (wall.storey not in storeys if wall is not None
                                 else tag not in here):
            continue
        line, panel = named.get(tag, (None, ""))
        line = next((s for s in lines if framed in s.line.wall_tags), line)
        under = "" if at is None else next(
            (b.size or "" for b in bolts if abs(b.position.xy_m[0] - at[0]) < 0.05
             and abs(b.position.xy_m[1] - at[1]) < 0.05), "")
        order = (at is None, len(lines) if line is None else lines.index(line),
                 0.0 if line is None or at is None
                 else line.from_start(*[line.line.station_m(at)] * 2))
        load, strap = allowable_for_model(part, model.plan), straps.get(tag)
        found.append((order, tag, HoldDown(
            "", tag, part, at, line, panel if tag in credited else "",
            "" if tag in credited else _uncounted(model, line, at, panel, load),
            None if strap is None else strap.embedment_in, under, load)))
    return [row for _order, _tag, row in sorted(found, key=lambda f: f[:2])]


def _uncounted(model: ResolvedModel, line: SheetLine | None, at: tuple[float, float] | None,
               panel: str, load: AllowableLoads | None) -> str:
    if load is None or load.uplift_lb is None:
        return "tension not published"
    if load.uplift_lb < MIN_END_HOLDOWN_LB:
        return f"under {MIN_END_HOLDOWN_LB:.0f} lb"
    if panel:
        return f"no end condition at panel {panel} uses it"
    if line is None or at is None:
        return "no panel end uses it"
    u = line.line.station_m(at)
    if any(min(abs(u - o.u0_m), abs(u - o.u1_m)) <= _BESIDE_M
           for o in line_openings(model, line.line)):
        return "beside an opening"
    if min(u, line.line.length_m - u) <= _BESIDE_M:
        return "at a corner, no panel end uses it"
    return "no panel end uses it"
