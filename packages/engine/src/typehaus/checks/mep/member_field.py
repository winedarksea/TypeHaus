"""One floor's members, and what every run crossing them does: ``mep.run_member_crossing``'s
measure, held so that a run can be asked again somewhere else.

:class:`FloorField` meets every run with one floor once. :meth:`FloorField.graded` is the
check's reading of one run; :meth:`FloorField.missed` is the same reading, leg by leg, of that
run slid elsewhere, with every OTHER run's holes where they are, because R502.8.1's spacing
rule and the rim's are questions about the pair.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from typehaus.checks.mep.rim_hole_spacing import RimHole, rim_spacing_findings
from typehaus.checks.registry import CheckContext, shared
from typehaus.findings import Finding, Result
from typehaus.resolve.mep_crossings import MemberCrossing, member_window
from typehaus.resolve.mep_envelopes import insulation_thickness_m
from typehaus.resolve.model import EDGE_RIM_PREFIX
from typehaus.resolve.rim_loads import rim_header_spans, rim_point_loads


@dataclass(frozen=True)
class Met:
    """One crossing, the leg that makes it, and how much its angle stretches the hole."""

    crossing: MemberCrossing
    leg: int
    stretch: float


class FloorField:
    """``floor`` with every run of the model met with its members."""

    def __init__(self, ctx: CheckContext, floor: Any, runs: list, radii: dict,
                 sections: dict) -> None:
        from typehaus.checks.mep.routing_members import _ijoist_chart
        from typehaus.resolve.mep_crossings import floor_supports

        self.ctx, self.floor, self.radii, self.sections = ctx, floor, radii, sections
        self.chart = _ijoist_chart(ctx, floor)
        self.window = member_window(floor, chart=self.chart)
        self.met: dict[str, list[Met]] = {}
        if self.window is None:
            return
        self.by_chart = self.chart is not None and self.window.kind == "i_joist"
        self.supports = floor_supports(ctx.model, floor) if self.by_chart else ()
        # An open-web deck that quotes the maker's openings narrows the window ALONG the
        # member as well as across it: a run lands in an opening it fits, or it lands on a
        # web. Unquoted, no member carries a shape and the reading is unchanged —
        # ``mep.open_web_panel`` is the one that says so, once, naming the floor.
        self.webbed = {m.child_key: m for m in floor.members if m.web is not None}
        self.rims = {m.child_key: m for m in floor.members
                     if m.child_key.startswith(EDGE_RIM_PREFIX)}
        self.rim_windows = {key: member_window(floor, m) for key, m in self.rims.items()}
        self.rim_loads = {key: rim_point_loads(ctx.model, floor, m)
                          for key, m in self.rims.items()}
        self.rim_spans = {key: rim_header_spans(ctx.model, floor, m)
                          for key, m in self.rims.items()}
        # Every crossing on this floor first, keyed by member, because R502.8.1's spacing
        # rule is a question about the OTHER holes in the same joist and no per-run pass can
        # see them. Two 2" drains 1 1/2" apart each fit the window and each clear D/3; the
        # pair is what the section forbids.
        self.by_member: dict[str, list[tuple[str, float, float]]] = {}
        self.rim_holes: dict[str, list[RimHole]] = {}
        self._spaced: set = set()
        for kind, tag, path, z in runs:
            met = self.meet(path, z)
            if met:
                self.met.setdefault(tag, []).extend(met)
                self._drill(self.by_member, self.rim_holes, kind, tag, met)

    def meet(self, path: Any, z: Any) -> list[Met]:
        from typehaus.resolve.mep_crossings import leg_crossings

        if len(path) < 2 or len(z) != len(path):
            return []
        return [Met(crossing, i, _stretch(path[i], path[i + 1], self.floor.direction == "x"))
                for i in range(len(path) - 1)
                for crossing in leg_crossings(self.floor, path[i], path[i + 1], z[i], z[i + 1])]

    def _drill(self, by_member: dict, rim_holes: dict, kind: str, tag: str,
               met: list[Met]) -> None:
        radius = self.radii.get(tag, 0.0)
        hw, hd, is_round = rim_hole_dims(self.sections, tag, radius)
        for m in met:
            key, station = m.crossing.member_key, m.crossing.station_m
            by_member.setdefault(key, []).append((tag, station, radius))
            if key in self.rims:
                holes = rim_holes.setdefault(key, [])
                if not any(h.tag == tag and abs(h.station_m - station) < 1e-6 for h in holes):
                    holes.append(RimHole(kind, tag, station, 2 * hw * m.stretch, is_round,
                                         m.crossing.z_m - hd, m.crossing.z_m + hd))

    def graded(self, kind: str, tag: str) -> list[tuple[Finding, Met]]:
        """Every finding of this run on this floor, with the crossing each is about."""
        return self._grade(kind, tag, self.met[tag], self.by_member, self.rim_holes,
                           self._spaced)

    def missed(self, kind: str, tag: str, path: Any, z: Any) -> frozenset[int]:
        """The legs that would FAIL on this floor were the run laid along ``path``."""
        met = self.meet(path, z)
        if not met:
            return frozenset()
        by_member = {key: [hole for hole in holes if hole[0] != tag]
                     for key, holes in self.by_member.items()}
        rim_holes = {key: [hole for hole in holes if hole.tag != tag]
                     for key, holes in self.rim_holes.items()}
        self._drill(by_member, rim_holes, kind, tag, met)
        out = set()
        for leg in {m.leg for m in met}:
            mine = [m for m in met if m.leg == leg]
            if any(f.result is Result.FAIL for f, _at in
                   self._grade(kind, tag, mine, by_member, rim_holes, set())):
                out.add(leg)
        return frozenset(out)

    def _grade(self, kind: str, tag: str, met: list[Met], by_member: dict, rim_holes: dict,
               spaced: set) -> list[tuple[Finding, Met]]:
        from typehaus.checks.mep import routing_members as say
        from typehaus.resolve.mep_crossings import web_grade

        floor, rims, window = self.floor, self.rims, self.window
        radius = self.radii.get(tag, 0.0)
        _half_w, half_d, lagging = self.sections.get(tag, (radius, radius, None))
        # The window must hold the envelope, lagging included, not the bare pipe.
        half_d += insulation_thickness_m(lagging) or 0.0
        hw, hd, is_round = rim_hole_dims(self.sections, tag, radius)
        tightest: tuple | None = None
        on_web: tuple[float, str, float, str] | None = None
        tight_at = web_at = met[0]
        rim: dict[str, tuple[Finding, Met]] = {}
        for m in met:
            crossing = m.crossing
            key, station = crossing.member_key, crossing.station_m
            hole_m = 2 * hw * m.stretch
            if key in rims:
                for name, finding in (
                        ("end", say._rim_end_finding(kind, tag, floor, rims[key], station,
                                                     hole_m, is_round)),
                        ("load", say._rim_load_finding(kind, tag, floor, key, station, hole_m,
                                                       self.rim_loads[key])),
                        ("span", say._rim_load_finding(kind, tag, floor, key, station, hole_m,
                                                       self.rim_spans[key],
                                                       say._RIM_HEADER_RULE))):
                    if finding is not None:
                        rim.setdefault(name, (finding, m))
            # An edge rim (``JoistSpec.edge_rims``) is a rim board, not the field member.
            here = self.rim_windows.get(key, window)
            crown_gap = here.z1_m - (crossing.z_m + half_d)
            invert_gap = (crossing.z_m - half_d) - here.z0_m
            worst = min(crown_gap, invert_gap)
            if tightest is None or worst < tightest[0]:
                tightest = (worst, crown_gap, invert_gap, key, station, here)
                tight_at = m
            member = self.webbed.get(key)
            grade = (web_grade(floor, member, station, crossing.z_m, hole_m, 2 * hd, is_round)
                     if member is not None else None)
            if grade is not None and not grade.ok:
                # The first miss is named; later ones add only the count.
                if on_web is None:
                    on_web, web_at = (1.0, key, station, grade.why), m
                else:
                    on_web = (on_web[0] + 1, *on_web[1:])
        assert tightest is not None  # ``met`` is never empty
        out = [(say._finding(kind, tag, floor.tag, half_d, tightest), tight_at)]
        if on_web is not None:
            out.append((say._web_finding(kind, tag, floor.tag, on_web), web_at))
        out.extend(rim[name] for name in ("end", "load", "span") if name in rim)
        bored = {m.crossing.member_key: m for m in reversed(met) if m.crossing.member_key in rims}
        for key, m in reversed(bored.items()):
            k = 0 if floor.direction == "x" else 1
            ends = sorted((rims[key].p0[k], rims[key].p1[k]))
            out.extend((f, m) for f in rim_spacing_findings(
                say._CID, floor, key, rim_holes[key], self.rim_windows[key], spaced,
                tuple(ends)))
        crossings = [m.crossing for m in met]
        bore = (say._ijoist_finding(floor, self.chart, tag, radius, crossings, by_member,
                                    self.supports) if self.by_chart else
                say._bore_finding(self.ctx, floor, window, tag, radius, crossings, by_member))
        if bore is not None:
            finding, index = bore
            out.append((finding, met[index]))
        return out


def floor_fields(ctx: CheckContext) -> list[FloorField]:
    """Every floor whose section gives a run a window, for this check run."""
    from typehaus.checks.mep.routing_geometry import run_polylines, run_radii
    from typehaus.resolve.mep_envelopes import run_sections

    def build() -> list[FloorField]:
        # A rectangular duct is its width across the member and its depth in the window.
        runs, radii = run_polylines(ctx), run_radii(ctx)
        sections = run_sections(ctx.model)
        fields = [FloorField(ctx, floor, runs, radii, sections) for floor in ctx.model.floors]
        return [field for field in fields if field.window is not None]

    return shared(ctx, "member_field.floors", build)


def rim_hole_dims(sections: dict, tag: str, radius: float) -> tuple[float, float, bool]:
    """(half width, half depth, round?) of the rim hole a run needs: the hole passes the
    lagged bundle, so lagging adds to both; roundness is the bare section's."""
    hw, hd, lagging = sections.get(tag, (radius, radius, None))
    ins = insulation_thickness_m(lagging) or 0.0
    return hw + ins, hd + ins, abs(hw - hd) < 1e-9


def _stretch(a: Any, b: Any, along_x: bool) -> float:
    """``1 / sin`` of the angle a leg makes with the member lines: a round run crossing
    obliquely occupies that much more of the member's length."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    across = abs(dy) if along_x else abs(dx)
    return math.hypot(dx, dy) / across if across > 1e-9 else 1.0
