"""A braced wall panel with almost nothing to spare: its minimum length, printed as a minimum
where the framer lays the wall out."""

from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from math import ceil

from typehaus.checks.structural.bracing_eval import PanelGrade
from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.scene import ArchDimension, NamedPoint, SceneBuilder
from typehaus.emit.draw.typography import model_in_per_pt
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.model import ResolvedModel, ResolvedWall

#: Under this much to spare, inches, the length is a limit a framer can cross by accident.
TIGHT_IN = 0.5
_STRING_PT = 16.0  #: the string, off the wall's inside face


def minimum_words(value_in: float) -> str:
    """The minimum to the next 1/16" up, so what prints is never short of it."""
    whole, part = divmod(Fraction(ceil(round(value_in * 16.0, 3)), 16), 1)
    return f'{whole} {part}"' if part else f'{whole}"'


def is_tight(grade: PanelGrade) -> bool:
    return (grade.minimum is not None and grade.contributes_in > 0.0
            and grade.panel.length_in - grade.minimum.value < TIGHT_IN)


def _tight_panels(model: ResolvedModel, storey: str) -> list[PanelGrade]:
    from typehaus.checks.registry import run_scope
    from typehaus.checks.structural.bracing_eval import evaluate_storey

    def read() -> list[PanelGrade]:
        with run_scope():  # what the sheet reads of the checks is computed once
            return [g for e in evaluate_storey(model, storey) for g in e.panels
                    if is_tight(g) and any(h is not None for h in
                                           g.panel.adjacent_opening_heights_in)]
    return memo(model, ("tight_panels", storey), read)


def emit_panel_minimums(b: SceneBuilder, model: ResolvedModel,
                        walls: Sequence[ResolvedWall], scale: float) -> None:
    """``24 5/16" MIN.`` inside each of ``walls`` where an opening leaves a panel no slack."""
    from typehaus.checks.structural.bracing_eval import braced_lines

    here = {wall.tag: wall for wall in walls}
    off = _STRING_PT * model_in_per_pt(scale) * M_PER_IN
    for storey in dict.fromkeys(wall.storey for wall in walls):
        lines = {line.tag: line for line in braced_lines(model, storey)}
        for grade in _tight_panels(model, storey):
            panel = grade.panel
            wall = next((here[tag] for tag in panel.wall_tags if tag in here), None)
            if wall is None:
                continue
            line = lines[panel.line_tag]
            run = [(q - p) / line.length_m for p, q in zip(line.p0, line.p1, strict=True)]
            ends = [(line.p0[0] + run[0] * u, line.p0[1] + run[1] * u)
                    for u in (panel.u0_m, panel.u1_m)]
            _origin, _along, normal, _length = wall_frame(wall)
            inside = [p for la in wall.layers for p in la.polygon]
            reach = [(p[0] - ends[0][0]) * normal[0] + (p[1] - ends[0][1]) * normal[1]
                     for p in inside]
            room = _room_sign(model, wall)
            face = max(reach) if room > 0 else min(reach)
            p0, p1 = (to_in((e[0] + normal[0] * face, e[1] + normal[1] * face)) for e in ends)
            # A string's offset runs to the left of p0 -> p1.
            left = (-(p1[1] - p0[1]), p1[0] - p0[0])
            sign = room if left[0] * normal[0] + left[1] * normal[1] > 0 else -room
            b.add(ArchDimension(
                kind="aligned", ends=(NamedPoint(xy=p0), NamedPoint(xy=p1)), p0=p0, p1=p1,
                offset=sign * off / M_PER_IN, terminator="tick",
                text=f"{minimum_words(grade.minimum.value)} MIN."))


def _room_sign(model: ResolvedModel, wall: ResolvedWall) -> float:
    """+1 where the wall's normal points indoors."""
    from shapely.geometry import Point, Polygon

    _origin, _along, normal, _length = wall_frame(wall)
    mid = [(a + c) / 2.0 for a, c in zip(*wall.axis, strict=True)]
    probe = Point(mid[0] + normal[0] * 0.6, mid[1] + normal[1] * 0.6)
    return 1.0 if any(len(r.clear_face) > 2 and r.storey == wall.storey
                      and Polygon(r.clear_face).contains(probe) for r in model.rooms) else -1.0
