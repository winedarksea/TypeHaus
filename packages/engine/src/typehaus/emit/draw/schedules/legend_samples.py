"""How G-003 draws each mark: the sheets' own drawing helpers, each called once."""

from __future__ import annotations

import math
from collections.abc import Callable

from typehaus.emit.draw.floor_sheet.canvas import TAG, Canvas
from typehaus.emit.draw.lineweights import CUT, CUT_HEAVY, LIGHT, REFERENCE
from typehaus.emit.draw.scene import ArchDimension, NamedPoint, Polyline, Symbol, Text
from typehaus.emit.draw.typography import DIM_STRING_PT, ROOM_NAME_PT, TAG_PT
from typehaus.emit.draw.view_index import ViewRef

SCALE = 12.0            #: a scene whose model inch is a paper inch
_PT = 1.0 / 72.0


def _key_row(row) -> Callable:
    def draw(c: Canvas, scene: list, x: float, y: float) -> None:
        scene += row.draw((x - 0.21, y), _PT)
    return draw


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

        scene += callout_nodes((x, y), ref.bubble, ref.sheet, SCALE)
    return draw


def _keyed(c: Canvas, scene: list, x: float, y: float) -> None:
    from typehaus.emit.draw.keyed_notes import bubble_nodes

    scene += bubble_nodes("K1", (x, y), SCALE)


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
