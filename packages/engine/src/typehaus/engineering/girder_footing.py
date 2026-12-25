"""A plain strip under a framed bearing wall that a girder bears on — ``girder_footing/<tag>``.

IRC Table R403.1(1) sizes a strip for distributed light-frame load; its footnote b basis is a
house whose centre wall carries half the tributary. A strip under the wall a girder lands on
carries the girder's reactions and whatever posts stand on the line, which no row of that
table describes, so ``structural.footing_size`` hands it here: the average bearing pressure
against the site's R401.4.1 allowable.

**The take-down is a tributary bound along the bearing line** (the footing wall's axis):

* the length carried: the footing, plus each girder's span to its next support on the line
  times 5/8 (a span continuous over the wall reads as a propped cantilever, not 1/2);
* every floor whose joists bear on a member of the line: D + L (R301.5) over half the
  distance to its nearest parallel bearing each side;
* every wall on the line: its own assembly's weight (``resolve/assembly_weight``);
* every post standing on the line: the axial its ``ridge_post`` record grades;
* the footing's own concrete at 150 pcf.

Oracle: ``houses/starter/notes/cape_basis.md`` §3; ``tests/test_ridge_post_calcs.py``.
"""

from __future__ import annotations

from typing import Any

from typehaus.engineering.context import EngineeringContext
from typehaus.engineering.item import (
    EngineeringRecord,
    LimitState,
    Oracle,
    Quantity,
    Status,
    item_id,
)
from typehaus.engineering.registry import calc, keys, oracled_by
from typehaus.loads import FLOOR_TOTAL_LOAD_PSF

KIND = "girder_footing"
#: 1: the kind as introduced, 2026-12-19.
BASIS_VERSION = "1"
BASIS = ("IRC R401.4.1 (presumptive bearing), R301.5 (floor loads), R403.1.1; a tributary "
         "take-down along the bearing line")
oracled_by(KIND, Oracle(note="cape_basis.md", section="§3",
                        test="tests/test_ridge_post_calcs.py"))

CONCRETE_PCF = 150.0
#: A girder continuous over a long wall bearing: the far span's reaction share at the wall.
CONTINUOUS_SHARE = 5.0 / 8.0
_FT = 0.3048
_IN = 0.0254
_ON_LINE_M = 0.15


def _strips(ctx: EngineeringContext) -> list[tuple[Any, Any, list[Any]]]:
    """(footing, wall, girders) for each plain concrete strip under a framed wall a beam
    bears on."""
    from typehaus.model.elements import Wall
    from typehaus.model.rebar import is_reinforced
    from typehaus.model.structure import Beam, Footing

    beams = [e for e in ctx.plan.all_elements() if isinstance(e, Beam)]
    out = []
    for footing in ctx.plan.all_elements():
        if not isinstance(footing, Footing) or footing.material != "concrete" \
                or is_reinforced(footing.reinforcement):
            continue
        wall = ctx.plan.by_tag(footing.under)
        if type(wall) is not Wall:
            continue
        girders = [b for b in beams if footing.under in (b.bearing_refs or ())]
        if girders:
            out.append((footing, wall, girders))
    return sorted(out, key=lambda row: row[0].tag)


def girder_footing_tags(ctx: EngineeringContext) -> set[str]:
    return {footing.tag for footing, _wall, _girders in _strips(ctx)}


@keys(KIND)
def enumerate_girder_footings(ctx: EngineeringContext) -> list[str]:
    return sorted(girder_footing_tags(ctx))


@calc(KIND)
def compute(ctx: EngineeringContext) -> list[EngineeringRecord]:
    return [_one(ctx, *row) for row in _strips(ctx)]


class _Line:
    """The footing wall's axis as (s along, d across), metres."""

    def __init__(self, axis: Any) -> None:
        (x0, y0), (x1, y1) = axis
        length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        self.o, self.u = (x0, y0), ((x1 - x0) / length, (y1 - y0) / length)

    def s(self, p: Any) -> float:
        return (p[0] - self.o[0]) * self.u[0] + (p[1] - self.o[1]) * self.u[1]

    def d(self, p: Any) -> float:
        return (p[0] - self.o[0]) * self.u[1] - (p[1] - self.o[1]) * self.u[0]

    def on(self, a: Any, b: Any) -> bool:
        return abs(self.d(a)) < _ON_LINE_M and abs(self.d(b)) < _ON_LINE_M

    def parallel(self, a: Any, b: Any) -> bool:
        return abs(self.d(a) - self.d(b)) < _ON_LINE_M


def _ends(ctx: EngineeringContext, tag: str) -> tuple[Any, Any] | None:
    """A wall's resolved axis, or a beam's node positions, in metres."""
    wall = ctx.model.wall(tag)
    if wall is not None:
        return tuple(wall.axis)  # type: ignore[return-value]
    element = ctx.plan.by_tag(tag)
    nodes = [ctx.plan.by_tag(getattr(element, n, "") or "") for n in ("start_node", "end_node")]
    if all(getattr(n, "position", None) is not None for n in nodes):
        return tuple(n.position.xy_m for n in nodes)  # type: ignore[return-value]
    return None


def _carried(ctx: EngineeringContext, line: _Line, s0: float, s1: float,
             girders: list[Any], wall_tag: str) -> tuple[float, float, list[str]]:
    """(lo, hi) of the line the strip answers for, and the prose of each girder's share."""
    lo, hi, said = s0, s1, []
    for beam in girders:
        ends = _ends(ctx, beam.tag)
        if ends is None or not line.on(*ends):
            continue
        b0, b1 = sorted(line.s(p) for p in ends)
        stations = []
        for ref in beam.bearing_refs or ():
            ref_ends = _ends(ctx, ref) if ref != wall_tag else None
            if ref_ends is not None:
                stations.append(sum(line.s(p) for p in ref_ends) / 2.0
                                if line.on(*ref_ends) else _crossing(line, ref_ends))
        west = max((s for s in stations if s is not None and s < s0), default=b0)
        east = min((s for s in stations if s is not None and s > s1), default=b1)
        lo = min(lo, s0 - CONTINUOUS_SHARE * (s0 - west))
        hi = max(hi, s1 + CONTINUOUS_SHARE * (east - s1))
        beyond = [f"{gap / _FT:.2f}'" for gap in (s0 - west, east - s1) if gap > 0.0]
        said.append(f"{beam.tag}: {' and '.join(beyond) or 'none'} to its next "
                    f"support{'s' if len(beyond) > 1 else ''}, x 5/8")
    return lo, hi, said


def _crossing(line: _Line, ends: Any) -> float | None:
    da, db = line.d(ends[0]), line.d(ends[1])
    if abs(da - db) < 1e-9:
        return None
    t = da / (da - db)
    return line.s(ends[0]) + t * (line.s(ends[1]) - line.s(ends[0]))


def _one(ctx: EngineeringContext, footing: Any, wall: Any, girders: list[Any]) -> EngineeringRecord:
    from typehaus.engineering.ridge_post import ridge_post_axial_lb
    from typehaus.engineering.soil import expansive_words, owner_soil_inputs, presumptive
    from typehaus.model.elements import Wall
    from typehaus.model.floors import FloorSystem
    from typehaus.model.structure import Beam, Post
    from typehaus.resolve.assembly_weight import dead_load_plf

    ident = item_id(KIND, footing.tag)
    resolved = ctx.model.wall(wall.tag)
    solid = next((s for s in ctx.model.solids
                  if s.category == "footing" and s.tag == footing.tag), None)
    site = ctx.plan.project.site
    soil = getattr(site, "soil_bearing_psf", None)
    row = presumptive(ctx.soil_class, basis=ctx.soil_basis, retained=False)
    if soil is None:
        soil = row.allowable_bearing_psf if row is not None else None
    tags = (footing.tag, wall.tag, *(g.tag for g in girders))
    missing = [t for ok, t in ((resolved is not None and solid is not None,
                                "the wall and footing resolved"),
                               (soil is not None, "a soil class or bearing value"))
               if not ok]
    line = _Line(resolved.axis) if resolved is not None else None
    if line is not None and solid is not None:
        s0, s1 = sorted((min(line.s(p) for p in solid.outline),
                         max(line.s(p) for p in solid.outline)))
        lo, hi, girder_text = _carried(ctx, line, s0, s1, girders, wall.tag)
        members = {e.tag for e in ctx.plan.all_elements() if isinstance(e, (Wall, Beam))
                   and (ends := _ends(ctx, e.tag)) is not None and line.on(*ends)}
        parts: list[tuple[str, float]] = []
        for floor in (e for e in ctx.plan.all_elements() if isinstance(e, FloorSystem)):
            refs = set(floor.joists.bearing_refs or ()) if floor.joists else set()
            if not refs & members:
                continue
            offsets = [line.d(ends[0]) for r in refs - members
                       if (ends := _ends(ctx, r)) is not None and line.parallel(*ends)]
            left = min((o for o in offsets if o > 0), default=None)
            right = max((o for o in offsets if o < 0), default=None)
            if left is None or right is None:
                missing.append(f"{floor.tag}'s bearings either side of the line")
                continue
            trib_ft = (left - right) / 2.0 / _FT
            if floor.service == "deck":
                tags = (*tags, floor.tag)  # deck_snow reads it
            parts.append((f"{floor.tag} {trib_ft:.2f}' x {FLOOR_TOTAL_LOAD_PSF:g} psf x "
                          f"{(hi - lo) / _FT:.2f}'",
                          trib_ft * FLOOR_TOTAL_LOAD_PSF * (hi - lo) / _FT))
        for tag in sorted(t for t in members if ctx.model.wall(t) is not None):
            rw = ctx.model.wall(tag)
            a, b = sorted(line.s(p) for p in rw.axis)
            overlap = max(0.0, min(b, hi) - max(a, lo))
            if overlap <= 0.0:
                continue
            plf = dead_load_plf(ctx, rw, rw.z1_m - rw.z0_m)
            if plf is None:
                missing.append(f"a density on every layer of {tag}")
                continue
            parts.append((f"{tag} {plf:.0f} plf x {overlap / _FT:.2f}'", plf * overlap / _FT))
        for post in (e for e in ctx.plan.all_elements() if isinstance(e, Post)):
            p = post.position.xy_m
            if abs(line.d(p)) < _ON_LINE_M and lo - 1e-6 <= line.s(p) <= hi + 1e-6:
                axial = ridge_post_axial_lb(ctx, post.tag)
                if axial is None:
                    missing.append(f"a graded axial for {post.tag} (ridge_post)")
                    continue
                parts.append((f"{post.tag} {axial:,.0f} lb", axial))
    if missing:
        return EngineeringRecord(item_id=ident, kind=KIND, key=footing.tag,
                                 basis_version=BASIS_VERSION, basis=BASIS,
                                 status=Status.INCOMPLETE,
                                 summary=f"{footing.tag}: the girder footing could not be graded",
                                 missing=tuple(missing), element_tags=tags)
    width_ft = footing.width.inches / 12.0
    depth_ft = (solid.z1_m - solid.z0_m) / _FT
    length_ft = (s1 - s0) / _FT
    own = CONCRETE_PCF * width_ft * depth_ft * length_ft
    parts.append((f"footing {width_ft * 12:.0f}\" x {depth_ft * 12:.1f}\" x {length_ft:.2f}' "
                  f"at {CONCRETE_PCF:g} pcf", own))
    total = sum(v for _t, v in parts)
    area = width_ft * length_ft
    pressure = total / area
    state = LimitState(
        "average bearing pressure, R401.4.1", pressure, soil, "psf",
        f"{total:,.0f} lb over {width_ft:.2f}' x {length_ft:.2f}' = {area:.2f} sf; "
        + "; ".join(f"{t} = {v:,.0f} lb" for t, v in parts)
        + f"; line carried {(hi - lo) / _FT:.2f}' ({'; '.join(girder_text)})",
        combination="D + L + S (posts) as received", combination_factors=())
    inputs = (Quantity("total_lb", total, "lb", 1.0),
              Quantity("bearing_area_sf", area, "sf", 0.01),
              Quantity("soil_bearing_psf", soil, "psf", 1.0),
              Quantity("width_in", width_ft * 12.0, "in", 0.01),
              *(owner_soil_inputs(row) if row is not None else ()))
    return EngineeringRecord(
        item_id=ident, kind=KIND, key=footing.tag, basis_version=BASIS_VERSION, basis=BASIS,
        status=Status.OK if state.ok else Status.OVER,
        summary=(f"{footing.tag}: {pressure:,.0f} psf average under {total / 1000:.1f} k, "
                 f"against {soil:,.0f} psf ({pressure / soil:.2f})"
                 f"{expansive_words(ctx.soil_class, getattr(ctx.soil_basis, 'expansive', None))}"),
        inputs=inputs, limit_states=(state,), element_tags=tags,
        notes=("Average pressure on a rigid strip; the girder and the wall over it spread a "
               "post's load along the strip.",))
