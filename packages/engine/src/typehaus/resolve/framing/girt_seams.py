"""The block at a facade seam where the girts run on but each wall lays out its own studs.

Neither wall's module reaches over such a seam, so the last block of one wall and the first of
the next stood up to two modules apart. Each wall frames an end stud there: one block on one of
the two carries the course. Both walls ask the same question of the same seam, course by course,
so the wall that gives up its own block near the seam does so only where that block stands.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterator, Mapping
from dataclasses import dataclass

from typehaus.resolve.framing.openings import framed_around
from typehaus.resolve.framing.truss_common import STUDLIKE, door_sill_drop
from typehaus.resolve.geometry import sub, wall_frame
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedOpening, ResolvedWall

_TOL = 1e-6
_AT_NODE_M = 1e-3   #: how near the node a course's end is the seam


@dataclass(frozen=True)
class _Side:
    """One wall at the seam, measured from the node into the wall."""

    wall: ResolvedWall
    at_start: bool
    openings: tuple[ResolvedOpening, ...]

    def into(self, station: float) -> float:
        return station if self.at_start else wall_frame(self.wall)[3] - station

    def _at(self, point: tuple[float, float]) -> float:
        origin, tangent, _across, _run = wall_frame(self.wall)
        along = sub(point, origin)
        return self.into(along[0] * tangent[0] + along[1] * tangent[1])

    def carries(self, band: str, z: float, rake: bool) -> bool:
        """Whether a course of ``band`` (or its rake) reaches the node at elevation ``z``."""
        prefix = f"strapping-{band}-"
        return any(
            abs(self._at(point)) < _AT_NODE_M and abs(at_z - z) < _AT_NODE_M
            for m in self.wall.members if m.child_key.startswith(prefix)
            and m.child_key.startswith(f"{prefix}rake-") == rake
            for point, at_z in _ends(m))

    def end_stud(self, face: float) -> float:
        """How far in the wall's end stud stands: the solver centres it on the node, unless
        an opening's king or a corner pack has taken its place."""
        return min((d for m in self.wall.members if m.category in STUDLIKE
                    and -_TOL < (d := self._at(m.p0)) < face), default=0.0)

    def jamb_posts(self, z0: float, face: float, buck: float) -> Iterator[float]:
        """The near jamb post of each framed opening whose height a block at ``z0`` meets."""
        for opening in self.openings:
            sill = self.wall.base_ref_z_m + opening.sill_m
            if (sill - face - door_sill_drop(opening, buck) < z0 + face - _TOL
                    and z0 < sill + opening.height_m + face - _TOL):
                yield (self.into(opening.center_along_m) - opening.width_m / 2.0 - face / 2.0)


def _ends(member: FramedMember) -> tuple[tuple[tuple[float, float], float], ...]:
    end = member.z0_end_m if member.z0_end_m is not None else member.z0_m
    return ((member.p0, member.z0_m), (member.p1, end))


@dataclass(frozen=True)
class SplitSeam:
    """A node the girts run through and the stud grids do not; the seam's owner comes first."""

    sides: tuple[_Side, _Side]

    def block(self, band: str, z: float, z0: float, *, rake: bool, face: float,
              buck: float) -> tuple[str, float] | None:
        """``(wall tag, distance in)`` of the seam block under the course at ``z``.

        It stands on the owner's end stud, or the other wall's where the owner has no course
        there. ``None`` where a jamb post of either wall is within a block's width: its own
        blocks are in the way, and both walls then keep their module as it is.
        """
        for side, other in (self.sides, self.sides[::-1]):
            if not side.carries(band, z, rake):
                continue
            into = side.end_stud(face)
            near = [abs(post - into) for post in side.jamb_posts(z0, face, buck)]
            near += [post + into for post in other.jamb_posts(z0, face, buck)]
            if all(gap >= face - _TOL for gap in near):
                return side.wall.tag, into
        return None


def split_seams(model: ResolvedModel, roles: Mapping[tuple[str, str], str],
                studs: Collection[tuple[str, str]], band: str,
                ) -> dict[tuple[str, str], SplitSeam]:
    """``(wall, endpoint) -> seam`` where ``roles`` runs the girts on and ``studs`` does not."""
    walls = {wall.tag: wall for wall in model.walls}

    def side(end: tuple[str, str]) -> _Side:
        wall = walls[end[0]]
        return _Side(wall, end[1] == "start", tuple(
            o for o in model.openings
            if o.host_wall == wall.tag and framed_around(o, wall, band)))

    out: dict[tuple[str, str], SplitSeam] = {}
    for junction in model.junctions:
        ends = [(i.wall_tag, i.endpoint) for i in junction.incidents
                if i.wall_tag in junction.through_walls]
        if len(ends) != 2 or any(e not in roles or e in studs for e in ends):
            continue
        ends.sort(key=lambda end: roles[end] != "owner")
        out.update(dict.fromkeys(ends, SplitSeam((side(ends[0]), side(ends[1])))))
    return out


def block_split_seams(placed: list[tuple[float, float]],
                      seams: tuple[SplitSeam | None, SplitSeam | None],
                      reaches: tuple[str | None, str | None], *, tag: str, run: float,
                      band: str, course_z: Callable[[float], float], rake: bool, face: float,
                      buck: float) -> list[tuple[float, float]]:
    """``placed`` (station, z0) blocks of wall ``tag`` with a seam's one block, clear of it.

    ``reaches`` is set at an end the segment itself runs through; ``course_z`` is the
    course's elevation at a station, which a rake's blocks hang a ``face`` below.
    """
    drop = face if rake else 0.0
    for end, seam in enumerate(seams):
        if seam is None:
            continue
        node = run if end else 0.0
        z = course_z(node)
        found = seam.block(band, z, z - drop, rake=rake, face=face, buck=buck)
        if found is None:
            continue
        mine = found[0] == tag
        station = node + (found[1] if mine == (end == 0) else -found[1])
        placed = [p for p in placed if abs(p[0] - station) >= face - _TOL]
        if mine and reaches[end] is not None:
            placed = sorted([*placed, (station, course_z(station) - drop)])
    return placed
