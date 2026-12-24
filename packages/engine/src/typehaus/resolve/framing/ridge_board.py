"""A ridge board where ceiling joists tie the rafters at their plates (IRC 2018 R802.3).

``Roof.ridge_seat == "board"`` authors no Beam: the rafters nail opposite each other to a
derived board no shallower than their plumb cut (R802.3), the smallest stock below that
reaches it. Without ceiling joists or rafter ties R802.3 wants a ridge beam on supports, so
``structural.ridge_support`` FAILs a board roof whose ties are missing or spaced wider than
its rafters. Runs after ``frame_roof_openings``, which frames a dormer's ties.
"""

from __future__ import annotations

from dataclasses import replace

from typehaus.findings import Finding, Result, Severity
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedModel
from typehaus.resolve.roof_geometry import roof_slope_factor

_IN = 0.0254
_CID = "structural.ridge_support"
# Ridge board stock, shallowest first: dimension lumber, then LVL past a 2x12.
_STOCK = (("2x6", 5.5), ("2x8", 7.25), ("2x10", 9.25), ("2x12", 11.25),
          ("1.75x14 LVL", 14.0), ("1.75x16 LVL", 16.0), ("1.75x18 LVL", 18.0))


def ridge_boards(model: ResolvedModel) -> list[Finding]:
    """Add each board roof's ridge board and grade its ties."""
    out: list[Finding] = []
    for index, roof in enumerate(model.roofs):
        if (roof.form == "shed"  # no ridge to put one at
                or getattr(model.plan.by_tag(roof.tag), "ridge_seat", None) != "board"):
            continue
        rafters = [m for m in roof.members if m.category == "rafter"]
        if not rafters:
            out.append(_finding(roof.tag, "has no rafters to tie", Result.UNKNOWN))
            continue
        plumb_in = cross_section(rafters[0].profile).depth_m * roof_slope_factor(roof) / _IN
        stock = next((p for p, d in _STOCK if d + 1e-6 >= plumb_in), None)
        if stock is None:
            out.append(_finding(roof.tag, f"a {plumb_in:.1f}\" plumb cut is deeper than any "
                                "ridge board stock", Result.UNKNOWN))
            continue
        from typehaus.resolve.framing.roof import _trim_rafter_to_beam

        width = cross_section(stock).width_m
        members = tuple(_trim_rafter_to_beam(m, roof, width) if m.category == "rafter" else m
                        for m in roof.members)
        rafters = [m for m in members if m.category == "rafter"]
        board = _board(roof, rafters, stock)
        model.roofs[index] = replace(roof, members=members + (board,))
        out.append(_grade_ties(roof, rafters, stock, plumb_in))
    return out


def _board(roof, rafters, stock: str) -> FramedMember:
    along = 0 if roof.ridge_direction == "x" else 1
    ends = [m.p1 for m in rafters]  # p1 is the ridge end
    lo, hi = min(p[along] for p in ends), max(p[along] for p in ends)
    xs, ys = [p[0] for p in roof.footprint], [p[1] for p in roof.footprint]
    line = (min(ys) + max(ys)) / 2 if along == 0 else (min(xs) + max(xs)) / 2
    top = max(m.z1_end_m if m.z1_end_m is not None else m.z1_m for m in rafters)
    depth = cross_section(stock).depth_m

    def point(a: float) -> tuple[float, float]:
        return (a, line) if along == 0 else (line, a)
    return FramedMember(roof.uid, "ridge-board", "plate", stock, point(lo), point(hi),
                        top - depth, top, hi - lo, connection="ridge:board")


def _grade_ties(roof, rafters, stock: str, plumb_in: float) -> Finding:
    along = 0 if roof.ridge_direction == "x" else 1
    stations = sorted({round(m.p0[along], 4) for m in rafters if m.seat is not None})
    gaps = [b - a for a, b in zip(stations, stations[1:], strict=False) if b - a > 0.05]
    spacing = sorted(gaps)[len(gaps) // 2] if gaps else 0.4064
    ties = sorted({round(m.p0[along], 4) for m in roof.members if m.category == "joist"
                   and abs(m.p0[along] - m.p1[along]) < 1e-6})
    board = f"a {stock} ridge board ({plumb_in:.1f}\" plumb cut)"
    if not ties:
        return _finding(roof.tag, f"{board} and no ceiling joist or rafter tie: R802.3 wants "
                        "a ridge beam", Result.FAIL)
    widest = max((b - a for a, b in zip(ties, ties[1:], strict=False)), default=0.0)
    if widest > spacing + _IN:
        return _finding(roof.tag, f"{board}; its ties open a {widest / _IN:.0f}\" gap, wider "
                        f"than the {spacing / _IN:.0f}\" rafters they tie", Result.FAIL)
    return _finding(roof.tag, f"{board}, its rafters tied by {len(ties)} ceiling joists at "
                    f"the plates, {spacing / _IN:.0f}\" o.c.: R802.3 needs no ridge beam",
                    Result.PASS)


def _finding(tag: str, text: str, result: Result) -> Finding:
    return Finding(severity=Severity.WARN, check_id=_CID,
                   message=f"roof {tag}: {text} (IRC R802.3; advisory, not engineering)",
                   element_tags=(tag,), result=result)
