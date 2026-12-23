"""How each end of a beam sits: the bearing length, what it sits on, and the studs under it."""

from __future__ import annotations

from collections.abc import Mapping

from shapely.geometry import Polygon

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.structural_words import support_words
from typehaus.quantities import M_PER_IN
from typehaus.resolve.beam_bearings import BeamLine, beam_lines
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.load_studs import FULL_HEIGHT
from typehaus.resolve.model import ResolvedModel

_TOUCH_M2 = 0.1 * M_PER_IN * M_PER_IN   #: less of a stud under a beam carries nothing
_PLATES_M = 6.0 * M_PER_IN              #: a stud's top is within the plates of the soffit
_LEAST_M = 0.5 * M_PER_IN               #: a shorter "bearing" is two members touching


def end_bearings(model: ResolvedModel, beam, marks: Mapping[str, str]) -> str:
    """``West: 5 1/2" on a bearing wall, 3 studs``, a line an end; "" where the beam has no
    span of its own between two supports."""
    lines = memo(model, "beam_lines", lambda: {
        line.beam.tag: line for line in beam_lines(model.plan, model) if line.ok})
    line = lines.get(beam.tag)
    if line is None:
        return ""
    found = {id(bearing): bearing for bearing, _lo, _hi in line.landings()}
    if len(found) < 2 or any(b.length_m < _LEAST_M for b in found.values()):
        return ""
    said = []
    for bearing in found.values():
        on = " and ".join(dict.fromkeys(
            _named(support_words(model, ref, marks), ref in marks) for ref in bearing.refs))
        studs = _studs(model, line, bearing)
        said.append(f"{_end(line, bearing)}: {feet_inches(bearing.length_m).removeprefix('0-')} "
                    f"on {on}" + (f", {studs} stud{'s' if studs > 1 else ''}" if studs else ""))
    return "\n".join(said)


def _named(words: str, marked: bool) -> str:
    return words if marked or not words else f"a {words[:1].lower()}{words[1:]}"


def _end(line: BeamLine, bearing) -> str:
    """The way the beam runs from its middle to this support, or that it is the middle one."""
    ends = {0: min(line.bearings, key=lambda b: b.lo), 1: max(line.bearings, key=lambda b: b.hi)}
    if bearing not in ends.values():
        return "Between"
    dx, dy = (v if bearing == ends[1] else -v for v in line.direction)
    if abs(dx) >= abs(dy):
        return "East" if dx > 0 else "West"
    return "North" if dy > 0 else "South"


def _studs(model: ResolvedModel, line: BeamLine, bearing) -> int:
    land, count = Polygon(line.ring(bearing.lo, bearing.hi)), 0
    for ref in bearing.refs:
        wall = model.wall(ref)
        for m in wall.members if wall is not None and not wall.is_foundation else ():
            if (m.category in FULL_HEIGHT and m.p0 == m.p1
                    and 0.0 <= line.soffit_z - m.z1_m <= _PLATES_M
                    and Polygon(member_footprint(m)[0]).intersection(land).area > _TOUCH_M2):
                count += 1
    return count
