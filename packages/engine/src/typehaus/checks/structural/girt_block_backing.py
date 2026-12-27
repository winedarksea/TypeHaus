"""Every girt block's screw finds framing: ``structural.girt_block_backing``.

The crossing screw runs through girt, block and sheathing into a stud, plate, header or post
(``structural.girt_fastening`` grades that screw). A block over an empty bay holds nothing
(FAIL). One that only laps a stick, so the screw at its centre misses it, is UNKNOWN. The screw's
whole diameter must be in wood; ESR-1078 Table 6's edge distances are NOT graded (4D = 1.04 in
does not fit a 1-1/2 in stud face).

* Graded from the foot of the wall's sole plate to its framed top, against the members and
  posts whose face touches the sheathing's back (``sheet_layout_backing``).
* A block opposite a floor is counted in the message and not graded: no rim is modelled there.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, defect, not_applicable, passed, unknown
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section, plan_cross_section_m
from typehaus.resolve.framing.truss_common import BLOCK_CATEGORY
from typehaus.resolve.framing.truss_girts import truss_girt_bands
from typehaus.resolve.model import FramedMember
from typehaus.resolve.sheet_layout_backing import Frame, backing_rects, face_frame
from typehaus.resolve.sheet_layout_runs import direction

_ID = "structural.girt_block_backing"
_CODE = "ICC-ES ESR-1078 (reissued 2026-01)"
_TOL_M = 1e-6
_TOUCH_M = 0.125 * M_PER_IN
_NAMED = 6
_SEAM_M = M_PER_IN / 16.0


@dataclass(frozen=True)
class _Wood:
    """Framing on the sheathing's back: a run of the wall, and its height at the run's start."""

    s0: float
    s1: float
    z0: float
    z1: float
    slope: float = 0.0

    def laps(self, s: float, half: float, z0: float, z1: float) -> bool:
        """Whether this wood is behind any part of the block."""
        if not (self.s0 < s + half - _TOL_M and s - half < self.s1 - _TOL_M):
            return False
        rise = self.slope * (min(max(s, self.s0), self.s1) - self.s0)
        return self.z0 + rise < z1 - _TOL_M and z0 < self.z1 + rise - _TOL_M

    def across(self, s: float, z: float) -> tuple[float, float] | None:
        """The stations this wood covers at ``z``, read at ``s``; None if it is not there."""
        rise = self.slope * (min(max(s, self.s0), self.s1) - self.s0)
        if self.z0 + rise - _TOL_M <= z <= self.z1 + rise + _TOL_M:
            return self.s0, self.s1
        return None


def screw_in_wood(wood: Iterable[_Wood], s: float, z: float, edge: float) -> bool:
    """Whether a screw at ``(s, z)`` has ``edge`` of wood to each side of it. Members that
    abut (a jack and its king) are one piece of wood to it."""
    spans = sorted(span for w in wood if (span := w.across(s, z)) is not None)
    merged: list[list[float]] = []
    for lo, hi in spans:
        if merged and lo <= merged[-1][1] + _SEAM_M:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return any(lo + edge - _TOL_M <= s <= hi - edge + _TOL_M for lo, hi in merged)


def _frame_of(wall) -> Frame | None:
    """The sheathing's back face, on the wall's own stations."""
    solid = [layer for layer in wall.layers if not layer.is_cavity]
    at = next((i for i, layer in enumerate(solid) if layer.function == "structure"), None)
    skin = next((layer for layer in solid if layer.function == "sheathing"), None)
    if at is None or skin is None:
        return None
    return face_frame(skin, solid[at], wall.axis[0], direction(wall), through=True)


def _against(frame: Frame, near: float, far: float) -> bool:
    """Whether framing between these offsets stands at the sheathing's back face."""
    return near <= frame.inner + frame.side * _TOUCH_M <= far


def _posts(model, frame: Frame) -> list[_Wood]:
    out = []
    for solid in model.solids:
        if solid.category != "column":
            continue
        offsets = [frame.offset(p) for p in solid.outline]
        if _against(frame, min(offsets), max(offsets)):
            stations = [frame.station(p) for p in solid.outline]
            out.append(_Wood(min(stations), max(stations), solid.z0_m, solid.z1_m))
    return out


def _sloped(frame: Frame, members: Iterable[FramedMember]) -> list[_Wood]:
    """Raked plates, end rafters and what stiffens them. An I-joist's web stands clear of the
    sheathing, so only its flanges count."""
    out = []
    for m in members:
        run = math.dist(m.p0, m.p1)
        section = cross_section(m.profile)
        offsets = frame.offset(m.p0), frame.offset(m.p1)
        half = (m.plan_width_m or plan_cross_section_m(section, m.z1_m - m.z0_m)) / 2.0
        if (run < _TOL_M or abs(offsets[0] - offsets[1]) > _TOL_M
                or not _against(frame, offsets[0] - half, offsets[0] + half)):
            continue
        low = [(m.z0_m, m.z1_m)]
        if section.shape == "i_joist" and section.flange_thickness_m:
            flange = section.flange_thickness_m * (m.z1_m - m.z0_m) / section.depth_m
            low = [(m.z0_m, m.z0_m + flange), (m.z1_m - flange, m.z1_m)]
        rise = 0.0 if m.z0_end_m is None else m.z0_end_m - m.z0_m
        ends = frame.station(m.p0), frame.station(m.p1)
        back = rise if ends[1] < ends[0] else 0.0
        slope = rise / (ends[1] - ends[0])
        out.extend(_Wood(min(ends), max(ends), z0 + back, z1 + back, slope) for z0, z1 in low)
    return out


def _wall_top(wall, station: float, run: float) -> float:
    if wall.plate_top_z_m is not None:
        return wall.plate_top_z_m
    if wall.top_z0_m is None or wall.top_z1_m is None:
        return wall.z1_m
    t = min(1.0, max(0.0, station / run))
    return wall.top_z0_m + (wall.top_z1_m - wall.top_z0_m) * t


def _screw_half_m(model, wall) -> float:
    """Half the crossing screw's authored diameter, off the outer girt band."""
    bands = truss_girt_bands(model.plan, wall.assembly)
    spec = bands[1].framing if bands else None
    diameter = getattr(spec, "standoff_fastener_diameter_in", None)
    return (diameter or 0.0) * M_PER_IN / 2.0


def bare_blocks(model, wall) -> tuple[list, list, int, int] | None:
    """``(bare blocks, screws missing, graded, opposite a floor)``, or None where no sheathing
    face is read."""
    frame = _frame_of(wall)
    soles = [m.z0_m for m in wall.members if m.category == "plate"]
    if frame is None or not soles:
        return None
    run = frame.station(wall.axis[-1])
    blocks = [m for m in wall.members if m.category == BLOCK_CATEGORY]
    raked = [m for m in wall.members if m.category == "raked_plate"]
    keys = {m.child_key for m in raked}  # read at the block's own station, not in steps
    wood = [_Wood(r.s0, r.s1, r.z0, r.z1)
            for r in backing_rects(model, wall, frame, wall.z0_m, wall.z1_m, 0.0, run)
            if r.key not in keys]
    wood += _posts(model, frame)
    wood += _sloped(frame, [*raked, *(m for roof in model.roofs for m in roof.members)])
    bare, missed, graded, edge = [], [], 0, _screw_half_m(model, wall)
    for block in blocks:
        s = frame.station(block.p0)
        if block.z1_m <= min(soles) + _TOL_M or block.z0_m >= _wall_top(wall, s, run) - _TOL_M:
            continue
        graded += 1
        screw_z = (block.z0_m + block.z1_m) / 2.0  # driven through the block's centre
        half = cross_section(block.profile).depth_m / 2.0
        if not any(w.laps(s, half, block.z0_m, block.z1_m) for w in wood):
            bare.append((s, block))
        elif not screw_in_wood(wood, s, screw_z, edge):
            missed.append((s, block))
    return bare, missed, graded, len(blocks) - graded


def _named(wall, blocks) -> str:
    named = "; ".join(f"station {s / M_PER_IN:.1f} in, {(b.z0_m - wall.z0_m) / M_PER_IN:.1f} "
                      f"in up" for s, b in blocks[:_NAMED])
    return named + (f"; and {len(blocks) - _NAMED} more" if len(blocks) > _NAMED else "")


@check(Tier.STRUCTURAL, _ID)
def girt_block_backing(ctx: CheckContext) -> list[Finding]:
    """Each block under a girt has framing where its screw is driven."""
    out, walls, graded, floor = [], 0, 0, 0
    for wall in ctx.model.walls:
        if truss_girt_bands(ctx.model.plan, wall.assembly) is None:
            continue
        read = bare_blocks(ctx.model, wall)
        if read is None:
            out.append(unknown(_ID, f"{wall.tag}: no framing and sheathing to read behind its "
                                    f"girt blocks", (wall.tag,), code=_CODE))
            continue
        bare, missed, here, opposite = read
        walls, graded, floor = walls + 1, graded + here, floor + opposite
        if bare:
            out.append(defect(_ID, f"{wall.tag}: {len(bare)} girt block(s) with no framing "
                                   f"behind the sheathing, at {_named(wall, bare)}", (wall.tag,),
                              code=_CODE, fix="put a stud, cripple or blocking behind each, or "
                                              "move the opening that displaced it"))
        if missed:
            out.append(unknown(_ID, f"{wall.tag}: {len(missed)} girt block(s) lap framing but "
                                    f"the screw at the block's centre misses it, at "
                                    f"{_named(wall, missed)}. Where else it is driven is not "
                                    f"stated", (wall.tag,), code=_CODE))
    if out:
        return out
    if not walls:
        return [not_applicable(_ID, "no wall carries girts on blocks", code=_CODE)]
    note = f"; {floor} opposite a floor are not graded, where no rim is modelled" if floor else ""
    return [passed(_ID, f"{graded} girt block(s) on {walls} wall(s), each screw into framing{note}",
                   code=_CODE)]
