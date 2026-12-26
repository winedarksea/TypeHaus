"""The walls' framing, and what any run laid through it does there: the measure behind
``mep.run_through_stud`` and ``mep.run_through_plate``.

:class:`WallField` meets a path with the walls' members (``resolve/mep_bore_geometry``) and
reads each cut against its rule. The checks ask it about the runs as drawn, and ``run_moves``
about one run slid somewhere else.
"""

from __future__ import annotations

from typing import Any

from typehaus.checks.mep.routing_bore_scope import lagging_at_framing, r602_6_role
from typehaus.checks.mep.wall_cavity import CavityField, CavityVerdict
from typehaus.checks.registry import CheckContext, shared
from typehaus.quantities import M_PER_IN

#: Categories that are a stud for R602.6's purposes. A king, a jack and a cripple are all
#: studs; the section does not distinguish them and neither does the drill.
STUD_CATEGORIES = frozenset({"stud", "king", "jack", "cripple"})


class WallField:
    """Every framed wall, indexed by plan footprint. Read-only.

    Indexed because the naive loop is 108 runs against 99 walls against every member of each
    and is the kind of thing that turns a check run from ten seconds into a minute.
    """

    def __init__(self, ctx: CheckContext) -> None:
        from shapely import STRtree
        from shapely.geometry import LineString

        from typehaus.resolve.mep_envelopes import run_sections

        self.walls = [wall for wall in ctx.model.walls if wall.members]
        self._index = STRtree([LineString(wall.axis).buffer(wall.thickness_m)
                               for wall in self.walls])
        self.sections = run_sections(ctx.model)
        self.lagging = lagging_at_framing(ctx)
        self.roles = r602_6_role(ctx)  # bearing or exterior both take R602.6's 40%
        self.ties = plate_ties(ctx)
        self.cavity = CavityField(ctx)

    def cuts(self, tag: str, path: Any, z: Any) -> list[tuple[Any, list[tuple[int, Any]]]]:
        """``(wall, [(leg, MemberCut)])`` for every wall whose framing the path meets."""
        from shapely.geometry import LineString, Point

        from typehaus.resolve.mep_bore_geometry import leg_crossings
        from typehaus.resolve.mep_plate_loss import with_plate_loss

        if not self.walls or len(path) < 2 or len(z) != len(path):
            return []
        radius, half_z, _insulation = self.sections.get(tag, (0.0, 0.0, None))
        # Bare unless the run's lagging runs through the framing (``routing_bore_scope``).
        extra = self.lagging.get(tag, (0.0, ""))[0]
        radius, half_z = radius + extra, half_z + extra
        found: dict[str, list[tuple[int, Any]]] = {}
        legs = list(zip(path, path[1:], z, z[1:], strict=False))
        for i, (a, b, _za, _zb) in enumerate(legs):
            probe = (Point(a) if a == b else LineString([a, b])).buffer(max(radius, half_z))
            for position in self._index.query(probe):
                wall = self.walls[int(position)]
                cuts = leg_crossings(wall, a, b, z[i], z[i + 1], radius, half_z)
                if cuts:
                    found.setdefault(wall.tag, []).extend((i, cut) for cut in cuts)
        return [(wall, list(zip((i for i, _cut in found[wall.tag]),
                                with_plate_loss(wall, found[wall.tag], legs, radius, half_z),
                                strict=True)))
                for wall in self.walls if wall.tag in found]

    def stud(self, wall_tag: str, cut: Any) -> Any:
        """One stud bored for a run, against IRC R602.6."""
        from typehaus.resolve.mep_bores import stud_bore

        return stud_bore(cut.profile, cut.diameter_in, bearing=wall_tag in self.roles,
                         length_in=cut.member_height_m / M_PER_IN or None)

    def plate(self, tag: str, wall_tag: str, cut: Any) -> Any:
        """One top plate cut for a run, against IRC R602.6.1 and any tie across it."""
        from typehaus.resolve.mep_bores import top_plate_cut

        covered = self.ties.get(wall_tag, frozenset())
        # R602.6.1's own scope: exterior walls and interior BEARING walls.
        return top_plate_cut(cut.profile, cut.diameter_in,
                             tie="*" in covered or tag in covered, lost_in=cut.lost_in,
                             governed=wall_tag in self.roles)

    def standing(self, kind: str, tag: str, path: Any, z: Any) -> dict[str, CavityVerdict]:
        """``{wall tag: verdict}`` for the walls the path stands in or against."""
        from typehaus.checks.mep.framing_envelope import track_legs

        section = self.sections.get(tag, (0.0, 0.0, None))
        found = self.cavity.verdicts(track_legs(kind, tag, path, z, section))
        return {wall_tag: verdict for (_tag, wall_tag), verdict in found.items()}

    def faults(self, kind: str, tag: str, path: Any,
               z: Any) -> frozenset[tuple[str, str, int]]:
        """``(wall, "studs" or "top plate", leg)`` for each FAIL the path would draw, and each
        plate it would sever: that reads UNKNOWN, and no move may end there."""
        standing = self.standing(kind, tag, path, z)
        out = {(wall_tag, "studs", verdict.leg)
               for wall_tag, verdict in standing.items() if not verdict.ok}
        for wall, cuts in self.cuts(tag, path, z):
            verdict = standing.get(wall.tag)
            for leg, cut in cuts:
                if cut.category in STUD_CATEGORIES:
                    if (verdict is None or verdict.ok) and self.stud(wall.tag, cut).ok is False:
                        out.add((wall.tag, "studs", leg))
                elif is_top_plate(cut) and (verdict is None or verdict.kind != "beside") \
                        and self.plate(tag, wall.tag, cut).ok is not True:
                    out.add((wall.tag, "top plate", leg))
        return frozenset(out)


def wall_field(ctx: CheckContext) -> WallField:
    """The model's one field for this check run (``registry.shared``)."""
    return shared(ctx, "wall_field.field", lambda: WallField(ctx))


def is_top_plate(cut: Any) -> bool:
    """TOP plates only. R602.6.1 is about the plate that ties the wall together at its head;
    a bottom plate bored for a riser is a hole in a board on a deck and the section has
    nothing to say about it."""
    return cut.category == "plate" and "top" in cut.member_key


def plate_ties(ctx: CheckContext) -> dict[str, frozenset[str]]:
    """``{wall tag: run tags the ties on it cover}``, ``"*"`` meaning every cut in it.

    A ``PlateTie`` is a spec and resolves to nothing, so it is read off the authored plan
    rather than off the resolved model — the same way ``bearing_wall_tags`` reads
    ``JoistSpec.bearing_refs``.
    """
    from typehaus.model.structure import PlateTie

    out: dict[str, set[str]] = {}
    for element in ctx.model.plan.all_elements():
        if isinstance(element, PlateTie):
            out.setdefault(element.wall, set()).update(element.covers or ("*",))
    return {wall: frozenset(covers) for wall, covers in out.items()}
