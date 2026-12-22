"""The cover's picture of the house: its street face as clean line, nothing lettered on it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.emit.draw.elevation import FACINGS, ProjectedElevation, project_elevation
from typehaus.emit.draw.elevation_annotate import grade_datum
from typehaus.emit.draw.elevation_project import OUTWARD
from typehaus.emit.draw.scene import Polyline
from typehaus.emit.draw.sheet_style import CUT_PEN, INK, SCREEN
from typehaus.quantities import M_PER_IN

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_GROUND_PEN = CUT_PEN * 1.6  #: the ground, over the outline's weight
_OUTLINE_PEN = CUT_PEN
_LIFT = 0.4                  #: share of the unused height that goes under the ground line
_GROUND_RUN = 0.06           #: ground line past the building each side, of its width
#: What stands lower than this neither sets the picture's width nor takes an outline: a pad
#: or a far garden wall is not the house.
_LOW_IN = 60.0
#: The outline closes over gaps twice this wide, so a downspout reads as part of the wall.
_CLOSE_IN = 5.0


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


def _linework(drawn: ProjectedElevation) -> list[Polyline]:
    """Above grade, without the dashed marks that say how a sash opens."""
    return [node for node in drawn.nodes if isinstance(node, Polyline)
            and node.layer != "A-WALL-BELW" and node.linetype == "CONTINUOUS"]


def draw_elevation(fig, model: ResolvedModel, facing: str,
                   box: tuple[float, float, float, float]) -> tuple[float, float] | None:
    """Draw the face as large as ``box`` (paper inches) allows, black, cladding screened.

    A low house rises off the bottom edge to share out the height it leaves. Returns the
    scale, paper inches per foot, and the ground line's height on the paper; ``None``, with
    nothing drawn, where no part of the face stands tall enough to be a building.
    """
    from shapely.geometry import Polygon

    from typehaus.emit.draw.pen_styles import _stroke_pt
    from typehaus.resolve import overlay

    drawn = project_elevation(model, facing)
    nodes = _linework(drawn)
    grade = grade_datum(model) / M_PER_IN
    shapes = [Polygon(node.points) for node in nodes if node.closed and len(node.points) > 2]
    body = overlay.union_all([shape for shape in shapes if shape.is_valid and shape.area
                              and shape.bounds[3] - grade > _LOW_IN])
    body = body.buffer(_CLOSE_IN, join_style="mitre").buffer(-_CLOSE_IN, join_style="mitre")
    if body.is_empty:
        return None
    u0, _z0, u1, top = body.bounds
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
    for node in sorted(nodes, key=lambda n: n.layer != "A-WALL-FINI"):
        points = [*node.points, node.points[0]] if node.closed else node.points
        ax.plot([p[0] for p in points], [p[1] for p in points], linewidth=_stroke_pt(node)[1],
                color=SCREEN if node.layer == "A-WALL-FINI" else INK,
                solid_joinstyle="miter")
    for part in getattr(body, "geoms", [body]):
        ax.plot(*part.exterior.xy, color=INK, linewidth=_OUTLINE_PEN, zorder=8,
                solid_joinstyle="miter")
    ax.plot([middle - half, middle + half], [grade, grade], color=INK, linewidth=_GROUND_PEN,
            zorder=9, solid_capstyle="butt", clip_on=False)
    return 12.0 / per_in, y0

