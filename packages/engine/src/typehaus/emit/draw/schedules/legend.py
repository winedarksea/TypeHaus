"""G-003: a sample of each mark as the sheets draw it, the mark prefixes, line types and short
words.

Samples come from the sheets' own drawing helpers, so a mark that changes changes here.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Callable
from dataclasses import dataclass

from typehaus.emit.draw.braced_wall_marks import hold_down_marks
from typehaus.emit.draw.floor_sheet.canvas import TAG, Canvas
from typehaus.emit.draw.lineweights import CUT, CUT_HEAVY, FAINT, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.mark_key import mark_tables
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import ArchDimension, NamedPoint, Polyline, Symbol, Text
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.openings import HAND_LEGEND
from typehaus.emit.draw.sheet_style import HEADING, LABEL, MARK, text_kw, wrap_text
from typehaus.emit.draw.typography import DIM_STRING_PT, ROOM_NAME_PT, TAG_PT
from typehaus.emit.draw.view_index import ViewRef, view_index
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)
_SCALE = 12.0            #: a scene whose model inch is a paper inch
_PT = 1.0 / 72.0
_SAMPLE_IN = 2.5         #: the column the samples stand in
_LINE_IN = 0.165
_GAP_IN = 0.45           #: between columns
_BLOCK_IN = 0.45         #: between blocks

#: What the sheets abbreviate, shortest useful list, alphabetical.
ABBREVIATIONS = (
    ("AFF", "above finished floor"),
    ("ccSPF", "closed-cell spray polyurethane foam"),
    ("CDX", "exterior-glue plywood sheathing"),
    ("CI", "continuous insulation"),
    ("CLG", "finished floor to finished ceiling"),
    ("EL.", "elevation, measured from the main floor"),
    ("EPS / XPS", "expanded / extruded polystyrene"),
    ("ERV", "energy recovery ventilator"),
    ("KDAT", "kiln-dried after treatment"),
    ("LVL / LSL", "laminated veneer / laminated strand lumber"),
    ("o.c.", "on center"),
    ("PT", "preservative-treated"),
    ("PVDF", "polyvinylidene fluoride coating"),
    ("RO", "rough opening"),
    ("SF / LF / CY", "square foot / lineal foot / cubic yard"),
    ("TJI", "wood I-joist"),
    ("TYP.", "the same at every like place"),
    ("WRB", "water-resistive barrier"),
    ("WSP", "wood structural panel"),
)

_LINES = (
    ("Cut line", "what the drawing cuts through", CUT, "CONTINUOUS"),
    ("Object line", "an edge seen beyond the cut, or in elevation", PROFILE, "CONTINUOUS"),
    ("Light line", "surfaces, layers and furniture", LIGHT, "CONTINUOUS"),
    ("Dashed line", "hidden, overhead or below", LIGHT, "HIDDEN"),
    ("Center line", "a center line or wall line", REFERENCE, "CENTER"),
    ("Fine line", "dimensions, leaders and hatching", FAINT, "CONTINUOUS"),
)


@dataclass(frozen=True)
class Mark:
    """One symbol: its name, what it means, and how a sheet draws it."""

    name: str
    meaning: str
    draw: Callable[[Canvas, list, float, float], None]   #: (canvas, scene, middle x, middle y)
    height: float = 0.55


def _marks(model: ResolvedModel) -> list[tuple[str, list[Mark]]]:
    from typehaus.emit.draw.floor_sheet.wall_types import planned_marks

    views = view_index(model)
    elevation = next((r for v, r in views.refs.items() if v.startswith("elevation.")), None)
    section = views.ref("section.center") or next(
        (r for v, r in views.refs.items() if v.startswith("section.")), None)
    detail = next((r for v, r in views.refs.items() if v.startswith("detail.")), None)
    bracing = views.series("bracing")
    marks = [Mark("Drawing title", "the drawing's number on its sheet, its title and its scale",
                  _caption_spot, 0.70)]
    finish: list[Mark] = []
    if section is not None:
        marks.append(Mark("Section mark", "the building is cut here, seen the way the point "
                          "looks. Drawing number over the sheet it is drawn on", _section(section),
                          0.95))
    if elevation is not None:
        finish.append(Mark("Finish letter", "on an elevation: an outside finish, listed on the "
                           "same sheet", _finish))
        marks.append(Mark("Elevation mark", "this face of the building, seen the way the point "
                          "looks. Drawing number over the sheet it is drawn on",
                          _elevation(elevation), 0.95))
    if detail is not None:
        marks.append(Mark("Detail mark", "drawn larger elsewhere: detail number over the sheet "
                          "it is drawn on", _detail(detail), 0.75))
    marks += [
        Mark("Keyed note", "a keyed note, listed on the same sheet", _keyed),
        Mark("Build-up mark", "on a section: the wall type, roof, floor or slab it points at, "
             "listed on the same sheet", _assembly(next(iter(planned_marks(model)), "EW1"))),
        *finish,
        Mark("Level", "the height of a floor, plate or ridge", _level),
        Mark("Dimension", "between the arrows or ticks, feet and inches", _dimension),
        Mark("Roof pitch", "inches of rise in 12 inches across", _pitch),
        Mark("Match line", "the plan goes on in the part or sheet named", _match, 0.60),
        Mark("North", "true north", lambda c, s, x, y: None, 0.85),
    ]
    out = [("DRAWING MARKS", marks)]
    if bracing:
        out.append(("BRACED WALL MARKS", [
            Mark("Braced wall line", f"a braced wall line, on {bracing}", _braced_line),
            Mark("Braced wall panel", "a length of wall that must be sheathed whole: 1.2 is "
                 "panel 2 on line 1", _braced_panel),
            *([Mark("Hold-down", "a steel strap or anchor, HD in the hold-down schedule",
                    _hold_down)] if hold_down_marks(model) else [])]))
    return out


def _foundation(model: ResolvedModel) -> list[Mark]:
    """The foundation plan's own key, a mark a row."""
    from typehaus.emit.draw.foundationplan import symbol_key

    return [Mark("", row.text, _key_row(row), 0.24) for row in symbol_key(model)]


def _key_row(row) -> Callable:
    def draw(c: Canvas, scene: list, x: float, y: float) -> None:
        scene += row.draw((x - 0.21, y), _PT)
    return draw


def symbol_rows(model: ResolvedModel) -> tuple[tuple[str, str], ...]:
    """Each mark's name and meaning, the opening marks' schedules included."""
    return tuple((m.name, m.meaning) for _title, marks in _marks(model) for m in marks) + (
        _opening_row(model),)


def _opening_row(model: ResolvedModel) -> tuple[str, str]:
    where = view_index(model).cite("schedule.doors", "schedule.windows")
    return "Door and window marks", "one mark a type and size" + (f": see {where}" if where
                                                                  else "")


# --- the samples ----------------------------------------------------------------------

def _caption_spot(c: Canvas, scene: list, x: float, y: float) -> None:
    """Drawn with the figure, in ``write_legend``."""


def _section(ref: ViewRef) -> Callable:
    def draw(c: Canvas, scene: list, x: float, y: float) -> None:
        from typehaus.emit.draw.callouts import CALLOUT_LAYER
        from typehaus.emit.draw.floor_sheet.refs import RADIUS_IN, _bubble

        at = x - 0.6
        _bubble(c, (at, y - 0.08), ref, (0.0, 1.0))
        c.line([(at + RADIUS_IN, y - 0.08), (x + 1.0, y - 0.08)], CALLOUT_LAYER, CUT,
               linetype="PHANTOM")
    return draw


def _elevation(ref: ViewRef) -> Callable:
    def draw(c: Canvas, scene: list, x: float, y: float) -> None:
        from typehaus.emit.draw.floor_sheet.refs import _bubble

        _bubble(c, (x, y - 0.08), ref, (0.0, 1.0))
    return draw


def _detail(ref: ViewRef) -> Callable:
    def draw(c: Canvas, scene: list, x: float, y: float) -> None:
        from typehaus.emit.draw.callouts import callout_nodes

        scene += callout_nodes((x, y), ref.bubble, ref.sheet, _SCALE)
    return draw


def _keyed(c: Canvas, scene: list, x: float, y: float) -> None:
    from typehaus.emit.draw.keyed_notes import bubble_nodes

    scene += bubble_nodes("K1", (x, y), _SCALE)


def _assembly(mark: str) -> Callable:
    def draw(c: Canvas, scene: list, x: float, y: float) -> None:
        _boxed(scene, x, y, mark, 0.16)
    return draw


def _finish(c: Canvas, scene: list, x: float, y: float) -> None:
    _boxed(scene, x, y, "A", 0.115)


def _boxed(scene: list, x: float, y: float, text: str, wide: float) -> None:
    from typehaus.emit.draw.key_marks import KEY_HALF_IN, KEY_LAYER

    half = KEY_HALF_IN
    scene += [Polyline(points=((x - wide, y - half), (x + wide, y - half), (x + wide, y + half),
                               (x - wide, y + half)), closed=True, layer=KEY_LAYER,
                       lineweight=LIGHT),
              Text(anchor=(x, y), content=text, height_pt=TAG_PT, align="center",
                   layer=KEY_LAYER),
              Polyline(points=((x + wide, y), (x + 0.55, y)), layer=KEY_LAYER,
                       lineweight=REFERENCE),
              Polyline(points=tuple((x + 0.55 + 0.022 * math.cos(k * math.pi / 4.0),
                                     y + 0.022 * math.sin(k * math.pi / 4.0)) for k in range(8)),
                       closed=True, layer=KEY_LAYER, lineweight=CUT)]


def _level(c: Canvas, scene: list, x: float, y: float) -> None:
    scene += [Polyline(points=((x - 0.9, y), (x + 0.1, y)), layer="A-ANNO-DIMS",
                       lineweight=REFERENCE),
              Symbol(name="level-marker", insert=(x - 0.45, y), layer="A-ANNO-SYMB"),
              Text(anchor=(x + 0.16, y), content="10'-0\"", height_pt=TAG_PT,
                   layer="A-ANNO-TEXT")]


def _dimension(c: Canvas, scene: list, x: float, y: float) -> None:
    ends = ((x - 0.8, y - 0.05), (x + 0.8, y - 0.05))
    scene.append(ArchDimension(ends=tuple(NamedPoint(xy=p) for p in ends), p0=ends[0],
                               p1=ends[1], offset=0.0, text="12'-6 1/2\""))


def _pitch(c: Canvas, scene: list, x: float, y: float) -> None:
    low, corner, far = (x - 0.2, y - 0.12), (x - 0.2, y + 0.08), (x + 0.2, y + 0.08)
    scene.append(Polyline(points=(low, corner, far), closed=True, layer="A-ANNO-DIMS",
                          lineweight=REFERENCE))
    for text, at in (("12", (x, y + 0.18)), ("6", (x - 0.3, y - 0.02))):
        scene.append(Text(anchor=at, content=text, height_pt=TAG_PT, align="center",
                          layer="A-ANNO-DIMS"))


def _match(c: Canvas, scene: list, x: float, y: float) -> None:
    from typehaus.emit.draw.floor_sheet.refs import MATCH

    c.line([(x - 1.1, y - 0.06), (x + 1.1, y - 0.06)], MATCH, CUT_HEAVY, linetype="PHANTOM",
           fixed=True, anywhere=True)
    c.text((x, y + 0.04), "MATCH LINE", TAG, hard=False)


def _braced_line(c: Canvas, scene: list, x: float, y: float) -> None:
    from typehaus.emit.draw.braced_wall_linework import BUBBLE_PT, BWL_LAYER

    r, at = BUBBLE_PT * _PT, x - 0.6
    scene += [Polyline(points=tuple((at + r * math.cos(math.tau * i / 36),
                                     y + r * math.sin(math.tau * i / 36)) for i in range(36)),
                       closed=True, layer=BWL_LAYER, lineweight=CUT),
              Text(anchor=(at, y), content="1", height_pt=ROOM_NAME_PT, layer=BWL_LAYER,
                   align="center"),
              Polyline(points=((at + r, y), (x + 0.9, y)), layer=BWL_LAYER,
                       lineweight=REFERENCE, linetype="CENTER")]


def _braced_panel(c: Canvas, scene: list, x: float, y: float) -> None:
    from shapely.geometry import box

    from typehaus.emit.draw.braced_wall_linework import _BAR_PT, WALL_FILL
    from typehaus.emit.draw.foundation_legend import SOLID_FILL

    deep = (_BAR_PT[1] - _BAR_PT[0]) * _PT
    wall = box(x - 0.8, y - 0.17, x + 0.8, y - 0.02)
    c.fill(wall, WALL_FILL)
    c.line(list(wall.exterior.coords), "A-WALL", LIGHT, fixed=True)
    bar = y - 0.02 + _BAR_PT[0] * _PT
    c.fill(box(x - 0.6, bar, x + 0.6, bar + deep), SOLID_FILL)
    c.text((x, bar + deep + 0.10), "1.2", TAG)


def _hold_down(c: Canvas, scene: list, x: float, y: float) -> None:
    from typehaus.emit.draw.foundation_legend import triangle

    scene += [triangle((x - 0.15, y), 5.0 * _PT, "S-FNDN-ANCH"),
              Text(anchor=(x, y), content="HD1", height_pt=DIM_STRING_PT, layer="S-FNDN-ANCH")]


# --- the page -------------------------------------------------------------------------

def symbols_legend_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """The word lists beside the drawn marks."""
    return [
        ScheduleTable("ABBREVIATIONS", ("SHORT", "MEANING"), ABBREVIATIONS),
        ScheduleTable("WORDS IN THE DOOR AND WINDOW SCHEDULES", ("WORD", "MEANING"),
                      HAND_LEGEND),
    ]


def _write_symbols_legend(pdf, model: ResolvedModel, number: str, name: str, *,
                          page: int = 0) -> None:
    from typehaus.emit.draw.schedules import tables
    from typehaus.emit.draw.sheet_frame import current_paper
    from typehaus.emit.draw.sheet_geometry import table_box
    from typehaus.emit.draw.table_page import schedule_sheet

    with schedule_sheet(pdf, model, number, name) as fig:
        size = tuple(current_paper())
        x0, foot, x1, top = table_box(size)
        page_ = _Page(fig, model, size)
        third = (x1 - x0 - 2 * _GAP_IN) / 3.0
        columns = [x0 + i * (third + _GAP_IN) for i in range(3)]
        groups = _marks(model)
        y = top
        for title, marks in groups:
            y = page_.block(title, marks, columns[0], y, third) - _BLOCK_IN
        ends = [y]   #: where each column stops
        y = page_.plan_key(columns[1], top) - _BLOCK_IN
        if view_index(model).cite("foundation.plan"):
            y = page_.block("FOUNDATION PLAN MARKS", _foundation(model), columns[1], y,
                            third) - _BLOCK_IN
        ends.append(page_.lines(columns[1], y, third) - _BLOCK_IN)
        y = top
        for block in symbols_legend_tables(model):
            laid = tables.lay(block, third)
            tables.draw_rows(fig, laid, 0, len(laid.rows), columns[2], y)
            y -= _height(laid) + _BLOCK_IN
        ends.append(y)
        for block in mark_tables(model):   # each under whichever column ends highest
            laid = tables.lay(block, third)
            i = max(range(3), key=lambda j: ends[j])
            if ends[i] - _height(laid) < foot:
                report(_LOG, "lost", block.title.lower(), "no room on the sheet",
                       "%s: no room for %s", number, block.title)
                continue
            tables.draw_rows(fig, laid, 0, len(laid.rows), columns[i], ends[i])
            ends[i] -= _height(laid) + _BLOCK_IN
        page_.finish()


def _height(laid) -> float:
    from typehaus.emit.draw.schedules import tables

    return tables.head_height(laid) + sum(row.height for row in laid.rows)


class _Page:
    """Samples gathered on one sheet-inch canvas, lettering straight on the figure."""

    def __init__(self, fig, model: ResolvedModel, size: tuple[float, float]) -> None:
        self.fig, self.model, self.size = fig, model, size
        self.canvas = Canvas(_SCALE)
        self.scene: list = []

    def _say(self, x: float, y: float, text: str, role, **kw) -> None:
        self.fig.text(x / self.size[0], y / self.size[1], text, va="center",
                      **text_kw(role, **kw))

    def _row(self, name: str, meaning: str, x: float, y: float, width: float) -> None:
        """A row's words, centred on ``y``."""
        if not name:  # the sheet's own key says it in one line
            self._say(x + _SAMPLE_IN, y, meaning, LABEL)
            return
        lines = wrap_text(meaning[0].upper() + meaning[1:] + ".", width - _SAMPLE_IN, LABEL)
        head = y + len(lines) * _LINE_IN / 2.0
        self._say(x + _SAMPLE_IN, head, name, MARK)
        for i, line in enumerate(lines, start=1):
            self._say(x + _SAMPLE_IN, head - i * _LINE_IN, line, LABEL)

    def block(self, title: str, marks: list[Mark], x: float, top: float, width: float) -> float:
        self._say(x, top - 0.08, title, HEADING)
        y = top - 0.30
        for mark in marks:
            y -= mark.height / 2.0
            middle = x + _SAMPLE_IN / 2.0 - 0.15
            if mark.draw is _caption_spot:
                self._caption(x, y)
            elif mark.name == "North":
                self._north(middle, y)
            else:
                mark.draw(self.canvas, self.scene, middle, y)
            self._row(mark.name, mark.meaning, x, y, width)
            y -= mark.height / 2.0 + (0.12 if mark.name else 0.0)
        return y

    def _caption(self, x: float, y: float) -> None:
        from typehaus.emit.draw.view_caption import Caption, draw_caption

        draw_caption(self.fig, Caption("1", "Floor plan", "1/4\" = 1'-0\""), x, y + 0.24,
                     _SAMPLE_IN - 0.2, self.size, "")

    def _north(self, x: float, y: float) -> None:
        from typehaus.emit.draw.sheet_furniture import _draw_north_arrow

        _draw_north_arrow(self.fig, self.model, (x - 0.395, y - 0.395, 0.79, 0.79), self.size)

    def plan_key(self, x: float, top: float) -> float:
        from typehaus.emit.draw.floor_sheet.ceiling_lines import HEADS_IN, headroom_area
        from typehaus.emit.draw.floor_sheet.equipment import wall_pipes
        from typehaus.emit.draw.floor_sheet.labels import ALARMS
        from typehaus.emit.draw.floor_sheet.part import _wall_kinds
        from typehaus.emit.draw.floor_sheet.tables import draw_key, sample_marks
        from typehaus.emit.draw.floor_sheet.wall_types import planned_marks
        from typehaus.emit.draw.plan_alarms import _placed_alarms

        storeys = [s.tag for s in self.model.plan.storeys]
        alarms = {alarm.kind.value for s in storeys
                  for alarm, _at in _placed_alarms(self.model, s)} & set(ALARMS)
        walls = {kind for s in storeys for kind in _wall_kinds(self.model, s)}
        marks = sample_marks(self.model, self.model.openings, planned_marks(self.model))
        _w, high = draw_key(self.canvas, (x, top), alarms, marks, walls, True,
                            any(wall_pipes(self.model, s) for s in storeys),
                            any(headroom_area(self.model, r, HEADS_IN[0]) is not None
                                for r in self.model.rooms if len(r.clear_face) >= 3))
        name, meaning = _opening_row(self.model)
        self._say(x + 0.68, top - high, f"{name}: {meaning}.", LABEL)
        return top - high - 0.15

    def lines(self, x: float, top: float, width: float) -> float:
        self._say(x, top - 0.08, "LINES", HEADING)
        y = top - 0.50
        for name, meaning, weight, style in _LINES:
            self.canvas.line([(x, y), (x + _SAMPLE_IN - 0.4, y)], "A-WALL", weight,
                             linetype=style, fixed=True)
            self._row(name, meaning, x, y, width)
            y -= 0.46
        return y

    def finish(self) -> None:
        from typehaus.emit.draw.node_render import _apply_text_scale, _render_nodes
        from typehaus.emit.draw.scene import Scene
        from typehaus.emit.draw.sheet_furniture import paper_axes

        ax = paper_axes(self.fig, self.size)
        scaled = _render_nodes(ax, Scene(name="legend", nodes=(*self.canvas.finished(),
                                                               *self.scene)))
        ax.set_xlim(0.0, self.size[0])
        ax.set_ylim(0.0, self.size[1])
        _apply_text_scale(self.fig, ax, scaled)
