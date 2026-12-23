"""The cover's picture of the house: its street face as clean line, nothing lettered on it."""

from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING

from typehaus.emit.draw.elevation import (
    FACINGS,
    ProjectedElevation,
    drawn_nodes,
    project_elevation,
)
from typehaus.emit.draw.elevation_project import OUTWARD
from typehaus.emit.draw.scene import Hatch, Polyline
from typehaus.emit.draw.sheet_style import CUT_PEN, INK, SCREEN
from typehaus.quantities import M_PER_IN

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_GROUND_PEN = CUT_PEN * 1.6  #: the ground, over the outline's weight
_LIFT = 0.4                  #: share of the unused height that goes under the ground line
_SCREENED = frozenset({"A-WALL-FINI", "A-ROOF-PATT", "A-WALL-BEYD"})
#: Pipes and boxes that stand on a roof or a wall: the keyed elevations show them.
_LEFT_OUT = frozenset({"vent", "equipment"})
_GROUND_RUN = 0.06           #: ground line past the building each side, of its width


def street_facing(model: ResolvedModel) -> str | None:
    """The project-axis key of the face toward the street, or ``None`` if the site says none.

    A named street frontage first (on a corner lot, the one that is also the FRONT setback),
    then the FRONT setback alone.
    """
    site = model.plan.project.site
    ring = [point.xy_m for point in site.parcel]
    fronts = [s.edge for s in site.setbacks if s.label.strip().upper() == "FRONT"]
    streets = [s.edge for s in site.streets]
    edges = [e for e in streets if e in fronts] or streets or fronts
    if len(ring) < 3 or not edges:
        return None
    pairs = list(zip(ring, ring[1:] + ring[:1], strict=True))
    ccw = sum(ax * by - bx * ay for (ax, ay), (bx, by) in pairs) > 0
    (ax, ay), (bx, by) = pairs[edges[0] % len(ring)]
    out = (by - ay, ax - bx) if ccw else (ay - by, bx - ax)
    return max(FACINGS, key=lambda key: OUTWARD[key][0] * out[0] + OUTWARD[key][1] * out[1])


def _drawing(model: ResolvedModel, drawn: ProjectedElevation,
             scale: float) -> list[Hatch | Polyline]:
    """Tone and line above grade, without the slanted marks that say how a sash opens."""
    return [node for node in drawn_nodes(model, drawn, scale)
            if isinstance(node, Hatch) or (isinstance(node, Polyline)
                                           and node.linetype == "CONTINUOUS"
                                           and not _opens(node))]


def _opens(node: Polyline) -> bool:
    return node.layer == "A-GLAZ-SASH" and not node.closed and any(
        abs(a - c) > 1.0 and abs(b - d) > 1.0
        for (a, b), (c, d) in pairwise(node.points))


def draw_elevation(fig, model: ResolvedModel, facing: str,
                   box: tuple[float, float, float, float]) -> tuple[float, float] | None:
    """Draw the face as large as ``box`` (paper inches) allows, black, cladding screened.

    A low house rises off the bottom edge to share out the height it leaves. Returns the
    scale, paper inches per foot, and the ground line's height on the paper; ``None``, with
    nothing drawn, where no part of the face stands tall enough to be a building.
    """
    from typehaus.emit.draw.pen_styles import _stroke_pt

    drawn = project_elevation(model, facing, _LEFT_OUT)
    grade = drawn.grade_z / M_PER_IN
    if not drawn.volumes:
        return None
    shapes = [volume.shape.bounds for volume in drawn.volumes]
    u0, u1, top = (v / M_PER_IN for v in (min(b[0] for b in shapes), max(b[2] for b in shapes),
                                          max(b[3] for b in shapes)))
    run = (u1 - u0) * _GROUND_RUN

    x0, y0, x1, y1 = box
    width, height = fig.get_size_inches()
    per_in = max((u1 - u0 + 2 * run) / (x1 - x0), (top - grade) * 1.01 / (y1 - y0))
    y0 += _LIFT * ((y1 - y0) - (top - grade) * 1.01 / per_in)
    ax = fig.add_axes([x0 / width, y0 / height, (x1 - x0) / width, (y1 - y0) / height])
    ax.axis("off")
    half = (x1 - x0) * per_in / 2.0
    middle = (u0 + u1) / 2.0
    ax.set_xlim(middle - half, middle + half)
    ax.set_ylim(grade, grade + (y1 - y0) * per_in)
    for order, node in enumerate(_drawing(model, drawn, 12.0 / per_in)):
        if isinstance(node, Hatch):
            ax.fill(*zip(*node.boundary, strict=True), facecolor=node.fill, edgecolor="none",
                    linewidth=0.0, zorder=1.0)
            continue
        points = [*node.points, node.points[0]] if node.closed else node.points
        ax.plot([p[0] for p in points], [p[1] for p in points], linewidth=_stroke_pt(node)[1],
                color=SCREEN if node.layer in _SCREENED else INK, zorder=2.0 + order * 1e-5,
                solid_joinstyle="miter")
    ax.plot([middle - half, middle + half], [grade, grade], color=INK, linewidth=_GROUND_PEN,
            zorder=9, solid_capstyle="butt", clip_on=False)
    return 12.0 / per_in, y0
