"""The plan poché: a small-scale floor plan's wall sandwich drawn as one figure."""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.emit.draw.pen_styles import _LAYER_STYLE
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Pt, Scene

#: The AIA layers a wall's own cut sandwich is filed on — ``_shared.FUNCTION_LAYER`` and
#: ``palette.aia_layer``, which are the same table read from two sides: structure, sheathing,
#: cladding and furring on ``A-WALL``, finish on ``A-WALL-FINI``, insulation on
#: ``A-WALL-INSU``, membrane and air gap on ``A-WALL-PATT``.
_POCHE_LAYERS = frozenset({"A-WALL", "A-WALL-FINI", "A-WALL-INSU", "A-WALL-PATT"})

#: The scale at or below which a wall prints as one poché instead of as its layer stack
#: (→ 20 §143's never-built per-sheet ``simplified_poche``). **1/4" = 1'-0" and smaller.**
#:
#: The arithmetic first: at 1/4" a 1/2" gypsum finish layer is 0.75 printed points wide and
#: ``A-WALL-FINI``'s own 0.6 pt stroke is drawn twice across it, so the band is narrower than
#: its own outline — the "layer" is two touching lines and whatever it was meant to say is
#: gone before the ink is dry. Catlin's truss wall stacks EIGHT of those inside 12-1/4", with
#: batt/osb/lumber hatch between them.
#:
#: The line is drawn at 1/4" and not at 3/8", where the same arithmetic still holds (1.13 pt
#: of band against 1.2 pt of stroke), because **3/8" is where catlin's eight
#: foundation-to-wall detail cards land**, and a detail card is precisely the drawing whose
#: subject IS the stack. A rule that collapses the drawing made to show the layers has
#: mistaken its own scope. Detail scales keep everything; plans get the poché.
_POCHE_MAX_SCALE = 0.25

#: The poché's own fill. Light, because a plan poché is read *through* — the dimension
#: strings, door swings and fixtures that land on a wall have to stay legible over it.
_POCHE_FILL = "#dcd7cd"


def _ring_ccw(points: Sequence[Pt]) -> list[Pt]:
    """``points`` wound counter-clockwise — the shoelace sign, nothing more.

    The compound path below is filled with matplotlib's nonzero winding rule, so two rings
    of *opposite* orientation cancel where they overlap: a junction polygon lying over a
    wall band would punch a hole in the poché instead of merging into it. Normalising every
    ring to one direction is what makes "fill them all" mean union.
    """
    twice_area = 0.0
    count = len(points)
    for index in range(count):
        (x0, y0), (x1, y1) = points[index], points[(index + 1) % count]
        twice_area += x0 * y1 - x1 * y0
    return list(points) if twice_area >= 0.0 else list(reversed(points))


class _WallPoche:
    """A scene's wall sandwiches, collected and printed as one figure rather than as layers.

    Collapsing is a *writer* decision and belongs here: the IR still carries every layer, the
    DXF still exports every layer on its own AIA layer for a reader who wants to switch them
    on, and the same scene drawn at 3/4" still prints the full stack. What changes is what a
    1/4" sheet spends ink on.

    **The union without a geometry library.** The rings are drawn twice into one compound
    path: once stroked at double weight, then once filled on top of that stroke. The fill
    covers every edge interior to the union — an interface between two abutting layers is
    inside the poché, so it disappears — and covers exactly the inner half of the outline on
    the boundary, which is why the stroke is doubled to arrive at the weight asked for. One
    path, one fill operation, so there are no seams between the bands either.
    """

    def __init__(self, ax: object) -> None:
        self._ax = ax
        self._rings: list[list[Pt]] = []
        self._ink, self._weight = _LAYER_STYLE["A-WALL"]

    def absorbs(self, node: IRNode) -> bool:
        """True when ``node`` is part of a wall sandwich and has been taken for the poché.

        A ``Hatch`` on one of these layers *is* the wall pattern — the batt/osb/lumber
        stipple inside the sandwich — so it is swallowed and never drawn. An **open**
        polyline on a wall layer is not a band and is left alone: it is a line somebody drew
        across a wall, and the poché has nothing to say about it.
        """
        if node.layer not in _POCHE_LAYERS or getattr(node, "space", "model") != "model":
            return False
        if isinstance(node, Hatch):
            return len(node.boundary) >= 3
        if not isinstance(node, Polyline) or not node.closed or len(node.points) < 3:
            return False
        self._rings.append(_ring_ccw(node.points))
        return True

    def draw(self) -> None:
        from matplotlib.patches import PathPatch
        from matplotlib.path import Path as MplPath

        if not self._rings:
            return
        verts: list[Pt] = []
        codes: list[int] = []
        for ring in self._rings:
            verts.extend(ring)
            verts.append(ring[0])
            codes.append(int(MplPath.MOVETO))
            codes.extend([int(MplPath.LINETO)] * (len(ring) - 1))
            codes.append(int(MplPath.CLOSEPOLY))
        path = MplPath(verts, codes)
        self._ax.add_patch(PathPatch(path, facecolor="none", edgecolor=self._ink,
                                     linewidth=self._weight * 2.0, zorder=0.80))
        self._ax.add_patch(PathPatch(path, facecolor=_POCHE_FILL, edgecolor="none",
                                     linewidth=0.0, zorder=0.85))


#: ``floorplan.build_floorplan``'s scene name (``plan-<storey>``) — the architectural floor
#: plan, and the only drawing the poché applies to.
#:
#: A per-sheet toggle was the → 20 §143 sketch, and a writer has no sheet: what it is handed
#: is a :class:`Scene`, so the scene's own name is the only place the sheet's identity
#: survives. Sniffing a name is a weak signal and this one is picked to be *narrow* rather
#: than clever — every other scene that carries a wall sandwich is a drawing whose subject IS
#: the sandwich. Measured on catlin's permit set: the four exterior elevations (``A-201``…,
#: 1/8"), the building section (``A-301``, 3/16"), the typical exterior wall section
#: (``A-403``, 3/16") and six detail cards (``A-408``/``409``/``411``/``424``/``439``/``440``,
#: 1/4") all sit at or under ``_POCHE_MAX_SCALE`` and all must keep every layer they draw. A
#: scale test alone would have flattened all twelve.
#:
#: The trade plans need no entry: ``_shared.emit_ghost_walls`` already draws their walls as a
#: single 0.15 mm outline on ``A-WALL-BELW``, which is this same collapse arrived at from the
#: other direction.
_PLAN_SCENE_PREFIX = "plan-"


def _poche_for(scene: Scene, ax: object) -> _WallPoche | None:
    """A :class:`_WallPoche` when this scene is a floor plan at plan scale, else ``None``.

    Two conditions and neither is optional. **A floor plan** (``_PLAN_SCENE_PREFIX``) — see
    there for why the other twelve small-scale sandwich drawings on the set must not be
    touched. **And a chosen scale at or below** ``_POCHE_MAX_SCALE``: a frameless scene has no
    paper, therefore no printed width to judge a band against, so it falls through to
    unpoché'd rendering.
    """
    if scene.frame is None or scene.frame.scale > _POCHE_MAX_SCALE:
        return None
    if not scene.name.startswith(_PLAN_SCENE_PREFIX):
        return None
    return _WallPoche(ax)
