"""Whole sheets for a set of laid sheathing pieces (decision #146).

A piece spends its drawn height of a sheet's length, not the whole length. Pieces are
stacked end to end into sheet-length strips (widest first, a kerf between cuts), and the
strips are packed first-fit-decreasing across sheets. Where an opening takes a piece's whole
width (a garage door's middle columns) only what is left above and below it is cut. Two
pieces of one wall raked the same way share a diagonal cut, the second turned end for end;
mirror-image rakes would need a sheet hung face in, so they only stack. An end offcut under
``offcut_min`` is scrap. ``short`` pieces (course remainders) are pooled by area, first
against the packed sheets' offcut strips at least ``offcut_min`` wide, and the rest ceiled
once per row.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

_TOL_M = 0.125 * 0.0254


@dataclass(frozen=True)
class PackedSheets:
    sheets: int
    rips: int
    short_area_m2: float


def _rake(piece) -> tuple[float, float] | None:
    """``(near, far)`` end heights of a raked, unholed piece; None for anything else."""
    if (piece.opening_cuts or piece.apex_z is not None
            or abs(piece.z1 - piece.z1_far) <= _TOL_M):
        return None
    return piece.z1 - piece.z0, piece.z1_far - piece.z0


def _parts(pieces, sheet_l: float, kerf: float, vertical: bool) -> list[tuple[float, float]]:
    """``(across, along)`` a sheet for everything cut from one run's pieces."""
    parts, raked = [], []
    for p in pieces:
        if vertical and (ends := _rake(p)):
            raked.append((p.width_m, ends))
            continue
        heights = (p.height_m,) if p.remnants is None else p.remnants
        parts.extend((p.width_m, h) if vertical else (h, p.width_m) for h in heights)
    raked.sort(key=lambda item: -max(item[1]))
    while raked:
        width, (near, far) = raked.pop(0)
        along = max(near, far)
        for j, (mate_width, (mate_near, mate_far)) in enumerate(raked):
            nested = max(near + mate_far, far + mate_near) + kerf
            if (far > near) == (mate_far > mate_near) and nested <= sheet_l + _TOL_M:
                width, along = max(width, mate_width), nested
                raked.pop(j)
                break
        parts.append((width, along))
    return parts


def _strips(parts, sheet_l: float, kerf: float, offcut_min: float) -> list[float]:
    """Widths of the sheet-length strips ``parts`` stack into, widest first."""
    strips: list[list[float]] = []  # [width, length left]
    for width, along in sorted(parts, reverse=True):
        strip = next((s for s in strips if s[1] >= offcut_min
                      and along + kerf <= s[1] + _TOL_M), None)
        if strip is None:
            strips.append([width, sheet_l - along])
        else:
            strip[1] -= along + kerf
    return [width for width, _left in strips]


def pack_pieces(runs, sheet_w: float, sheet_l: float, kerf: float, vertical: bool = True,
                offcut_min: float = 0.0) -> PackedSheets:
    """Sheets for ``runs`` (each one run's ``SheetPiece``s) hung ``vertical`` (length up) or
    not."""
    pieces = [p for run in runs for p in run]
    short_area = sum(p.area_m2 for p in pieces if p.kind == "short")
    parts = [part for run in runs
             for part in _parts([p for p in run if p.kind != "short"], sheet_l, kerf, vertical)]
    bins: list[float] = []
    for width in _strips(parts, sheet_l, kerf, offcut_min):
        need = min(width, sheet_w) + kerf
        slot = next((i for i, left in enumerate(bins) if left + _TOL_M >= need), None)
        if slot is None:
            bins.append(sheet_w + kerf - need)
        else:
            bins[slot] -= need
    offcuts = sum(left - kerf for left in bins if left - kerf >= offcut_min > 0.0) * sheet_l
    still_short = max(0.0, short_area - offcuts)
    pooled = math.ceil(still_short / (sheet_w * sheet_l) - 1e-9) if still_short > 0 else 0
    return PackedSheets(len(bins) + pooled,
                        sum(1 for p in pieces if p.kind not in ("full", "short")), short_area)
