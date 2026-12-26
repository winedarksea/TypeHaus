"""``structural.point_load_on_plate`` - a concentrated load lands where a stud is under it.

Three loads come down onto a wall's top plate as a point: a floor opening's trimmer pack (across
the wall, ``resolve/floors``), the jack pack under a bearing header of the wall above
(header ends, ``resolve/framing``) and a beam's landing (``resolve/beam_bearings``).
Each is graded against the full-height members of the wall below (stud, king, corner, vertical
blocking), centre to centre along the wall:

* within 1" is the IRC R602.3.2 exception's tolerance (joists "centered over the studs");
* within 5" on a double (or thicker) plate is R602.3.3's limit on how far a framing member may
  bear from the stud beneath, read here for a pack;
* a pack on a SINGLE plate past 1" FAILs where it is a joist (R602.3.2 exception item 2);
* past those, the code publishes no row: UNKNOWN, the plate carrying it as an engineered beam.

A jack pack past those limits takes a derived stud in the wall below, a beam a pack as wide as
itself (``resolve/framing/load_studs.py``); one still graded UNKNOWN fell in a keepout. A load over
a lower header is that header's (``structural.header_span`` reads its point loads).
The load's size is not derived: ``header_loads`` knows *what* bears, not plf. Posts standing
inside a wall are ``structural.wall_post_bearing``'s. Hand check:
houses/catlin/notes/point_load_on_plate.md.
"""

from __future__ import annotations

import math
import re
from types import SimpleNamespace
from typing import Any

from shapely.geometry import Polygon

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import StructuralRole
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.beam_bearings import beam_lines
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.load_studs import CENTRED_IN, DOUBLE_PLATE_IN
from typehaus.resolve.framing.load_studs import FULL_HEIGHT as _FULL
from typehaus.resolve.framing.posts import post_bands, posts_by_wall, sole_top_m, stands_on_sole
from typehaus.resolve.header_loads import LoadIndex
from typehaus.resolve.overlay import union_all
from typehaus.resolve.stacked_ladder import walls_over

CID = "structural.point_load_on_plate"
CODE = "IRC R602.3.2, R602.3.3"
_TRIMMER = re.compile(r"^trimmer-(?P<fo>.+)-(?P<side>\d+)-\d+$")
_JACK = re.compile(r"^jack-(?P<idx>\d+)-(?P<side>[lr])")
_LATERAL_M = 4 * _IN  # a stud this far off the load laterally is in another wall
_SEAT_M = 1.0 * _IN  # a trimmer sits on a plate top within this
_MIN_AREA_M2 = 1e-6
_FIX = ("add a stud (or a 2x block) under the load in the wall below, or move the load onto "
        "an existing stud")


def grade(gap_in: float, plates: int, joist: bool) -> tuple[str, str]:
    """(``pass`` | ``fail`` | ``unknown``, the reading) for a load ``gap_in`` off its stud."""
    if gap_in <= CENTRED_IN + 1e-6:
        return "pass", f"within {CENTRED_IN:.0f}\" of the stud (R602.3.2 exception, item 2)"
    if plates >= 2 and gap_in <= DOUBLE_PLATE_IN + 1e-6:
        return "pass", f"within {DOUBLE_PLATE_IN:.0f}\" of the stud on a double plate (R602.3.3)"
    if plates < 2 and joist:
        return "fail", (f"a joist more than {CENTRED_IN:.0f}\" off the stud on a single top "
                        "plate (R602.3.2 exception, item 2)")
    return "unknown", ("past the 5\" the code allows a member off its stud: no prescriptive "
                       "row, an engineered plate transfer governs")


def _frame(wall):
    (x0, y0), (x1, y1) = wall.axis
    run = math.hypot(x1 - x0, y1 - y0) or 1.0
    return (x0, y0), ((x1 - x0) / run, (y1 - y0) / run)


def _span(ring, origin, direction) -> tuple[float, float]:
    s = [(p[0] - origin[0]) * direction[0] + (p[1] - origin[1]) * direction[1] for p in ring]
    return min(s), max(s)


def _along(plate, member, point) -> float:
    """``point``'s distance from ``member`` along ``plate``'s wall; inf if off its plate."""
    dx, dy = point.x - member.p0[0], point.y - member.p0[1]
    d = plate.direction
    if abs(dx * d[1] - dy * d[0]) > _LATERAL_M:
        return math.inf
    return abs(dx * d[0] + dy * d[1])


class _Plate:
    """A framed wall's top plate: footprint, layers, underside, and what stands under it."""

    def __init__(self, wall, posts=(), solids: dict[str, Any] | None = None):
        self.wall = wall
        self.origin, self.direction = _frame(wall)
        tops = [m for m in wall.members
                if m.category == "plate" and m.child_key.startswith("plate-top")]
        self.ok = bool(tops)
        if not tops:
            return
        self.top_z = max(m.z1_m for m in tops)
        self.under_z = min(m.z0_m for m in tops)
        self.layers = len({round(m.z1_m, 3) for m in tops})
        self.shape = union_all([Polygon(member_footprint(m)[0]) for m in tops])
        self.supports = [
            (m, *_span(member_footprint(m)[0], self.origin, self.direction))
            for m in wall.members
            if m.category in _FULL and m.p0 == m.p1 and m.z1_m >= self.under_z - 0.5 * _IN]
        # Studs added on the sole (``framing/posts``) carry a load as the wall's own do, where
        # they run from the sole to the plates.
        sole = sole_top_m(wall.members)
        for post in filter(stands_on_sole, posts):
            stands = (solids or {}).get(post.tag)
            if (stands is None or sole is None or stands.z0_m > sole + 0.5 * _IN
                    or stands.z1_m < self.under_z - 0.5 * _IN):
                continue
            (s, half), = post_bands((post,), self.origin, self.direction)
            stud = SimpleNamespace(p0=post.position.xy_m, child_key=post.tag)
            self.supports.append((stud, s - half, s + half))
        self.headers = [_span(member_footprint(m)[0], self.origin, self.direction)
                        for m in wall.members if m.category == "header"]

    def over_header(self, point) -> bool:
        """``point`` lies within a header's length. Along the wall only: a flush header is
        thinner than the plate, and a joist bears on the plate's inner side."""
        s, _ = _span([(point.x, point.y)], self.origin, self.direction)
        return any(lo - 1e-6 <= s <= hi + 1e-6 for lo, hi in self.headers)

    def station(self, ring) -> tuple[float, float] | None:
        """The along-wall extent of ``ring``'s overlap with the plate, or None."""
        inter = Polygon(ring).intersection(self.shape)
        if inter.is_empty or inter.area < _MIN_AREA_M2:
            return None
        return _span(inter.exterior.coords if inter.geom_type == "Polygon"
                     else [p for g in inter.geoms for p in g.exterior.coords],
                     self.origin, self.direction)


def _trimmer_loads(ctx: CheckContext, plates: dict[str, _Plate]):
    """(label, tags, plate tags, rings, joist=True) per trimmer pack across a wall."""
    packs: dict[tuple[str, str], tuple[list, set]] = {}
    for floor in ctx.model.floors:
        for m in floor.members:
            match = _TRIMMER.match(m.child_key) if m.category == "trimmer" else None
            if match is None:
                continue
            ring, z_lo, _z_hi = member_footprint(m)
            axis = (m.p1[0] - m.p0[0], m.p1[1] - m.p0[1])
            run = math.hypot(*axis) or 1.0
            for tag, plate in plates.items():
                if abs(plate.top_z - z_lo) > _SEAT_M:
                    continue
                if abs(axis[0] * plate.direction[0] + axis[1] * plate.direction[1]) / run > 0.7:
                    continue  # along the wall: a strip, not a point
                if plate.station(ring) is not None:
                    rings, walls = packs.setdefault((match["fo"], match["side"]), ([], set()))
                    rings.append(ring)
                    walls.add(tag)
    for (fo, side), (rings, walls) in packs.items():
        yield (f"{fo} trimmer pack {side}", (fo, *sorted(walls)), sorted(walls), rings, True)


def _jack_loads(ctx: CheckContext, plates: dict[str, _Plate], index: LoadIndex):
    """The jack pack under each carrying bearing header of a wall standing on ``plates``."""
    below: dict[str, list[str]] = {}
    for lower in plates.values():
        for upper, _run in walls_over(ctx.plan, ctx.model.walls, lower.wall):
            below.setdefault(upper.tag, []).append(lower.wall.tag)
    for upper in ctx.model.walls:
        role = getattr(ctx.plan.by_tag(upper.tag), "structural_role", None)
        if upper.tag not in below or role is not StructuralRole.BEARING:
            continue
        origin, direction = _frame(upper)
        packs: dict[tuple[str, str], list] = {}
        for m in upper.members:
            match = _JACK.match(m.child_key) if m.category == "jack" else None
            if match is not None:
                packs.setdefault((match["idx"], match["side"]), []).append(m)
        for (idx, side), jacks in packs.items():
            header = next((m for m in upper.members if m.category == "header"
                           and m.child_key.endswith(f"-{idx}")), None)
            if header is None or not header.opening_tag:
                continue
            lo, hi = _span(member_footprint(header)[0], origin, direction)
            if not index.condition(upper, lo, hi).carries:
                continue
            rings = [member_footprint(j)[0] for j in jacks]
            walls = sorted(t for t in below[upper.tag]
                           if any(plates[t].station(r) is not None for r in rings))
            if walls:
                yield (f"{header.opening_tag} jack pack {side} ({upper.tag})",
                       (header.opening_tag, upper.tag, *walls), walls, rings, False)


def _beam_loads(ctx: CheckContext, plates: dict[str, _Plate]):
    """Each stretch of a named wall a beam's span delivers its reaction on."""
    for line in beam_lines(ctx.plan, ctx.model):
        for bearing, lo, hi in line.landings():
            walls = sorted(t for t in bearing.refs if t in plates
                           and abs(plates[t].top_z - line.soffit_z) <= _SEAT_M)
            if walls:
                yield (line.beam.tag, (line.beam.tag, *walls), walls,
                       [line.ring(lo, hi)], False)


@check(Tier.STRUCTURAL, CID)
def point_load_on_plate(ctx: CheckContext) -> list[Finding]:
    """Each trimmer pack, header-jack pack or beam landing on a top plate has a stud under it."""
    if ctx.plan is None:
        return []
    posts = posts_by_wall(ctx.plan)
    solids = {s.tag: s for s in ctx.model.solids}
    plates = {w.tag: p for w in ctx.model.walls
              if (p := _Plate(w, posts.get(w.tag, ()), solids)).ok}
    index = LoadIndex.of(ctx.plan, ctx.model)
    loads = list(_trimmer_loads(ctx, plates)) + list(_jack_loads(ctx, plates, index))
    loads += _beam_loads(ctx, plates)
    out: list[Finding] = []
    graded: list[tuple[float, str]] = []
    over_header = 0
    for label, tags, wall_tags, rings, joist in loads:
        land = union_all([Polygon(r) for r in rings]).intersection(
            union_all([plates[t].shape for t in wall_tags]))
        for part in (land.geoms if hasattr(land, "geoms") else [land]):
            if part.is_empty or part.area < _MIN_AREA_M2:
                continue
            touched = [plates[t] for t in wall_tags if plates[t].shape.intersection(part).area
                       > _MIN_AREA_M2]
            centre = part.centroid
            if any(p.over_header(centre) for p in touched):
                over_header += 1
                continue
            walls = "/".join(p.wall.tag for p in touched)
            wide = min(part.bounds[2] - part.bounds[0], part.bounds[3] - part.bounds[1]) / _IN
            what = f"{label} ({wide:.2f}\" wide) on {walls}'s top plate"
            supports = [(m, p) for p in touched for m, _lo, _hi in p.supports]
            if not supports:
                out.append(unknown(CID, f"{what}: no full-height member in the wall", tags,
                                   CODE, _FIX))
                continue
            near, owner, gap = min(((m, p, _along(p, m, centre)) for m, p in supports),
                                   key=lambda t: t[2])
            gap /= _IN
            verdict, reading = grade(gap, min(p.layers for p in touched), joist)
            text = f"{what}, {gap:.1f}\" from {owner.wall.tag} {near.child_key}: {reading}"
            if verdict == "fail":
                out.append(failed(CID, text, tags, CODE, _FIX))
            elif verdict == "unknown":
                out.append(unknown(CID, text, tags, CODE, _FIX))
            else:
                graded.append((gap, f"{label} on {walls} {gap:.1f}\""))
    if not (out or graded or over_header):
        return [not_applicable(CID, "no trimmer, header jack pack or beam lands on a framed "
                               "top plate", (), CODE)]
    if graded or not out:
        worst = max(graded, default=(0.0, "none"))
        out.append(passed(
            CID, f"{len(graded)} point load(s) on a top plate stand over or within reach of "
            f"a stud (worst {worst[1]})"
            + (f"; {over_header} over a lower header (structural.header_span)"
               if over_header else ""), (), CODE))
    return out
