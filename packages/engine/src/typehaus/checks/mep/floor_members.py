"""``mep.run_through_floor_member`` — a trimmer, header or block standing in a run's way.

``mep.run_member_crossing`` grades joists and rims, and only legs that CROSS them inside the
floor's window. Nothing graded a framing member against a run's envelope otherwise: when
``FO-M-ERV-OA`` was framed on 2026-09-15 its full-bay LVL trimmer packs landed on six live
risers at 0 FAIL. This reads every solid (non-I-joist) floor member — trimmer, header,
blocking, a solid-sawn joist or rim — against the envelope (``resolve/mep_envelopes``):

* a **riser** through a member's plan, or a leg running **along** inside it, occupies the
  member itself: that is not a hole anyone drills, it is the member's removal. FAIL.
* a leg **across** a trimmer, header or block is a bore, graded by ``mep_bores`` — which is
  an honest UNKNOWN for an LVL, whose holes come off the maker's chart. Across a joist, a
  rim or an open-web trimmer (a truss line) it is ``mep.run_member_crossing``'s, and
  skipped here.

A riser through a FLAT member (a block laid on its face) is a drilled hole, not a removal,
and is graded as a bore. I-joist members are ``mep.run_in_joist_flange``'s; the 2x6 boxes
framed around a crossing are ``mep.run_through_blocking``'s, and both are skipped.
``Tier.STRUCTURAL``, no ``PermitItemSpec`` — the ``mep.run_through_beam`` footing.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable
from typing import Any

from typehaus.checks._authoring import failed as _fail
from typehaus.checks._authoring import not_applicable as _na
from typehaus.checks._authoring import passed as _pass
from typehaus.checks._authoring import unknown as _unknown
from typehaus.checks.mep.framing_envelope import (
    TOLERANCE_M,
    Leg,
    at,
    band_over,
    bite,
    legs,
    member_axis,
    member_footprint,
    relation,
    z_overlap,
)
from typehaus.checks.registry import CheckContext, Tier, check, shared
from typehaus.findings import Finding, Result
from typehaus.quantities import M_PER_IN
from typehaus.resolve.mep_crossings import is_member_line, is_solid_floor_member

_CID = "mep.run_through_floor_member"
_HEADER_KEY = re.compile(r"^header-(.+)-\d+$")


def _opening_tag(member) -> str:
    """The floor opening a ``header-<TAG>-<n>`` member frames, else ``""``."""
    found = _HEADER_KEY.match(member.child_key)
    return found.group(1) if found else ""


def solid_members(floor) -> list:
    """``(member, footprint, z0, z1)`` for every non-I-joist member this check reads."""
    out = []
    for member in floor.members:
        if is_solid_floor_member(member):
            solid = member_footprint(member)
            if solid is not None:
                out.append((member, *solid))
    return out


def _plan_width(footprint, normal) -> float:
    from typehaus.checks.mep.framing_envelope import extent_along

    low, high = extent_along(footprint, normal)
    return high - low


def _opening_charts(ctx: CheckContext) -> dict[str, object]:
    """``{floor-opening tag: PublishedHole}`` for every opening whose header the house quoted."""
    from typehaus.model import FloorOpening

    plan = getattr(ctx.model, "plan", None)
    return {el.tag: el.published_hole for el in (plan.all_elements() if plan else ())
            if isinstance(el, FloorOpening) and el.published_hole is not None}


def _chart_station(member, leg) -> dict:
    """Where a bore meets its header: along the span, in the depth, and its diameter.

    The station is the leg's own crossing of the member axis; ``from_bearing_in`` is its
    distance to the nearer end of the header (the clear span the chart's thirds are of),
    ``edge_clear_in`` the wood left to the nearer face over the run's full envelope.
    """
    from shapely.geometry import LineString

    point = leg.axis().intersection(LineString([member.p0, member.p1]))
    if point.is_empty or point.geom_type != "Point":
        return {}
    ratio = (math.dist(leg.a, (point.x, point.y)) / leg.plan_m) if leg.plan_m > 1e-9 else 0.0
    z = leg.za + (leg.zb - leg.za) * ratio
    span = math.dist(member.p0, member.p1)
    along = math.dist(member.p0, (point.x, point.y))
    clear = min(member.z1_m - (z + leg.half_z_m), (z - leg.half_z_m) - member.z0_m)
    return {"from_bearing_in": min(along, span - along) / M_PER_IN,
            "span_in": span / M_PER_IN, "edge_clear_in": clear / M_PER_IN}


def _bore(member, diameter_in: float, chart=None, station: dict | None = None):
    from typehaus.resolve.mep_bores import header_bore, joist_bore

    if member.category == "header":
        return header_bore(member.profile, diameter_in, chart=chart, **(station or {}))
    return joist_bore(member.profile, diameter_in)


class SolidField:
    """Every floor's solid members, indexed; :meth:`hits` meets any legs with them."""

    def __init__(self, ctx: CheckContext) -> None:
        from shapely import STRtree

        self.floors = [(floor, solids, STRtree([footprint for _m, footprint, _a, _b in solids]))
                       for floor in ctx.model.floors if (solids := solid_members(floor))]
        self.charts = _opening_charts(ctx)

    @staticmethod
    def hits(solids: list, index: Any, of: Iterable[Leg]) -> dict[str, list[tuple]]:
        """``{run: [(how, member, leg, depth)]}`` on one floor."""
        hits: dict[str, list[tuple]] = {}
        for leg in of:
            for position in index.query(leg.footprint):
                member, footprint, z0, z1 = solids[int(position)]
                band = band_over(leg, footprint)
                if band is None or z_overlap(leg, band, z0, z1) <= TOLERANCE_M:
                    continue
                _direction, normal = member_axis(member)
                how = relation(leg, member)
                flat = how == "riser" and z1 - z0 < _plan_width(footprint, normal)
                if how == "across" or flat:
                    # A leg across a member line is ``mep.run_member_crossing``'s.
                    if not is_member_line(member) or flat:
                        hits.setdefault(leg.tag, []).append(("bore", member, leg, 0.0))
                    continue
                depth = bite(leg, footprint, normal)
                if depth > TOLERANCE_M:
                    hits.setdefault(leg.tag, []).append((how, member, leg, depth))
        return hits

    def faults(self, of: Iterable[Leg]) -> set[tuple[str, int]]:
        """``(floor, leg)`` for each FAIL one run's ``of`` would draw."""
        of, out = list(of), set()
        for floor, solids, index in self.floors:
            for tag, found in self.hits(solids, index, of).items():
                for leg in {hit[2].index for hit in found}:
                    mine = [hit for hit in found if hit[2].index == leg]
                    if _grade(tag, floor, mine, self.charts).result is Result.FAIL:
                        out.add((floor.tag, leg))
        return out


def solid_field(ctx: CheckContext) -> SolidField:
    """The model's one field for this check run (``registry.shared``)."""
    return shared(ctx, "floor_members.field", lambda: SolidField(ctx))


@check(Tier.STRUCTURAL, _CID)
def run_through_floor_member(ctx: CheckContext) -> list[Finding]:
    """One finding per (run, floor) whose envelope meets a solid floor member."""
    field = solid_field(ctx)
    if not field.floors:
        return [_na(_CID, "no resolved floor carries a solid (non-I-joist) member")]
    all_legs = legs(ctx.model)
    out: list[Finding] = []
    for floor, solids, index in field.floors:
        hits = field.hits(solids, index, all_legs)
        out.extend(_grade(tag, floor, found, field.charts) for tag, found in hits.items())
        if not hits:
            out.append(_pass(_CID, f"{floor.tag}: no run's envelope meets any of its "
                                   f"{len(solids)} solid member(s)", (floor.tag,)))
    return out


def _grade(tag: str, floor, found: list[tuple], charts: dict) -> Finding:
    occupied = [hit for hit in found if hit[0] != "bore"]
    if occupied:
        how, member, leg, depth = max(occupied, key=lambda hit: hit[3])
        keys = sorted({hit[1].child_key for hit in occupied})
        verb = ("stands through" if how == "riser" else "runs along inside")
        where = at(leg.a) if how == "riser" else f"{at(leg.a)}-{at(leg.b)}"
        return _fail(
            _CID,
            f"{leg.kind} {tag} {verb} {floor.tag}'s {member.category} {member.child_key} "
            f"({member.profile}) at {where}: its {2 * leg.radius_m / M_PER_IN:.2f}\" "
            f"envelope reaches {depth / M_PER_IN:.3f}\" into the member over its depth — not "
            f"a hole anyone drills but the member's removal. Members met: "
            f"{', '.join(keys)}",
            (tag, floor.tag),
            fix=("move the run clear of the member's faces, or re-frame the member (and any "
                 "opening it trims) around the run; a vertical hole through a floor member is "
                 "never on a chart"))
    verdicts = [(member, leg, _bore(member, 2 * leg.radius_m / M_PER_IN,
                                    charts.get(_opening_tag(member)), _chart_station(member, leg)))
                for _how, member, leg, _d in found]
    bad = [v for v in verdicts if v[2].ok is False]
    unsure = [v for v in verdicts if v[2].ok is None]
    member, leg, verdict = (bad or unsure or verdicts)[0]
    where = (f"{leg.kind} {tag} crosses {floor.tag}'s {member.category} {member.child_key} "
             f"at {at(leg.a)}-{at(leg.b)}")
    if bad:
        return _fail(_CID, f"{where}: {verdict.basis}", (tag, floor.tag),
                     fix=verdict.remedy or "take the leg under or around the member")
    if unsure:
        return _unknown(_CID, f"{where}: {verdict.basis}", (tag, floor.tag),
                        fix=verdict.remedy)
    return _pass(_CID, f"{where}: {verdict.basis}", (tag, floor.tag))
