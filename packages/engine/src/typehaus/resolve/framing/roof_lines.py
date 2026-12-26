"""Where a rafter roof's lines stand along its ridge: the module, a framed gable's end rule,
and ``Roof.extra_lines`` off the module (cf. ``resolve/floor_lines.py``)."""

from __future__ import annotations

from typing import NamedTuple

from typehaus.findings import Finding, Result, Severity
from typehaus.model.enums import RoofForm
from typehaus.model.spatial import Roof
from typehaus.quantities import inch

#: The child key of an extra line's rafters: off the module, so no spacing is read off it.
EXTRA_RAFTER_KEY = "rafter-x"
#: Closer than this, two rafters would share one derived tie (``joints/bearing.py``).
_MIN_GAP_M = inch(6).meters
_TOL_M = 1e-6


class GableFace(NamedTuple):
    """One end's gable framing: its inner face, and whether its plates carry the deck edge."""

    inner: float
    carries: bool


def module_lines(low: float, high: float, spacing: float, half: float) -> list[float]:
    """The regular lines over a bearing extent, the end ones wholly inside it."""
    count = int(round((high - low) / spacing))
    lines = [min(high, low + index * spacing) for index in range(count + 1)]
    if lines[-1] < high - 1e-9:
        lines.append(high)
    if len(lines) >= 2 and high - low > 2.0 * half:
        lines[0], lines[-1] = low + half, high - half
    return lines


def clear_gables(lines: list[float], spacing: float, half: float, low: GableFace | None,
                 high: GableFace | None) -> tuple[list[float], frozenset[int]]:
    """``lines`` clear of each gable's framing, and the indexes no joist stands at.

    A line that intrudes on the studs goes. The end line goes too where the wall's plates carry
    the deck edge, or the next joist stands under one flange from it; else it moves against the
    studs' inner face. No bay is left wider, face to face, than a regular one.
    """
    lines, dropped, faces = list(lines), set(), (low, high)
    for side, gable in enumerate(faces):
        if gable is None:
            continue
        sign, end, other = (1.0, 0, len(lines) - 1) if side == 0 else (-1.0, len(lines) - 1, 0)
        clear = []  # each remaining joist's near face, off this gable's inner face
        for index, at in enumerate(lines):
            if index in dropped or index == end or (index == other and side == 0 and high):
                continue
            room = sign * (at - gable.inner) - half
            if room < -_TOL_M:
                dropped.add(index)
            else:
                clear.append(room)
        if faces[1 - side] is not None:
            clear.append(sign * (faces[1 - side].inner - gable.inner))
        gap = min(clear, default=float("inf"))
        if gap < 2 * half - _TOL_M or (gap <= spacing - 2 * half + _TOL_M
                                       and (gable.carries or gap < 4 * half)):
            dropped.add(end)
        else:
            lines[end] = gable.inner + sign * half
    return lines, frozenset(dropped)


def extra_rafter_lines(element: Roof | None, positions: list[float], *, trussed: bool = False,
                       field: tuple[float, float] | None = None
                       ) -> tuple[list[float], list[Finding]]:
    """The extra stations that can be laid among ``positions``, and why any could not.
    ``field`` is the room between framed gables, where that is not the lines' own extent."""
    kept: list[float] = []
    findings: list[Finding] = []
    for length in element.extra_lines if element is not None else ():
        at = length.meters
        nearest = min((abs(at - p) for p in (*positions, *kept)), default=0.0)
        why = ("a truss roof takes whole trusses, not a loose rafter" if trussed
               else "only a gable rafter roof takes one" if element.form is not RoofForm.GABLE
               else "the roof resolves no rafter field to lay it in" if not positions
               else "it lies outside the rafter field"
               if not (field[0] <= at <= field[1] if field
                       else min(positions) < at < max(positions))
               else f"it is {nearest / .0254:.2f}\" from another rafter line, under the 6\" "
                    "that keeps its own tie" if nearest < _MIN_GAP_M - 1e-9 else None)
        if why is None:
            kept.append(at)
            continue
        findings.append(Finding(
            severity=Severity.ERROR, check_id="integrity.roof_extra_line",
            message=f"roof {element.tag}: extra rafter line at {at / .0254:.2f}\" is not laid; "
                    f"{why}", element_tags=(element.tag,), result=Result.FAIL))
    return sorted(kept), findings
