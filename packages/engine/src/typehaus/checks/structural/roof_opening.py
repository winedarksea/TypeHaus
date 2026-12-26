"""Roof openings (IRC R802.9) and bearing walls parallel to floor joists (R502.4).

* ``structural.roof_opening_framing`` grades the header and trimmer members framed for each
  ``RoofOpening`` (``resolve/framing/roof_opening.py``) against R802.9's own thresholds:
  doubled past a 4 ft header span (a single trimmer within 3 ft of its bearing), hangers
  past 6 ft (``joints/roof_opening.py`` derives them), tails over 12 ft on anchors or a
  ledger, which nothing frames.
  An ``overframed`` dormer cuts no host member: N/A.
* ``structural.parallel_wall_support``: a BEARING wall running along a framed floor's joists
  stands on a wall below not authored NONBEARING, a beam or a footing, or on at least two
  joist plies inside its stud band. An overframed dormer's walls stand on a roof deck, and
  a cut-in dormer's may stand on its host's rafters, far above any floor: N/A.
"""

from __future__ import annotations

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result
from typehaus.model.enums import StructuralRole
from typehaus.quantities import M_PER_FT as _FT
from typehaus.resolve.roof_intersection import dormers

_OPENING, _PARALLEL = "structural.roof_opening_framing", "structural.parallel_wall_support"
_R802_9, _R502_4 = "IRC R802.9", "IRC R502.4"
_TOL_M, _REACH_M = 0.0254, 0.6  # a support's top: at the wall base, through a deck below it
_PLIES = {"joist", "sister_joist", "rim"}


@check(Tier.STRUCTURAL, _OPENING)
def roof_opening_framing(ctx: CheckContext) -> list[Finding]:
    records = list(getattr(ctx.model, "roof_openings", ()))
    framed = {r.dormer for r in records}
    # An overframed dormer cuts no host member: the condition R802.9 governs does not exist,
    # earned from its resolved overframe record.
    built = {r.dormer for r in getattr(ctx.model, "overframed_dormers", ())}
    over = [_advisory(_OPENING, f"{d.tag} is overframed on {d.host_roof}'s deck: no host "
                      "member is cut, so no opening is framed", (d.tag,),
                      Result.NOT_APPLICABLE, code=_R802_9) if d.tag in built else
            _advisory(_OPENING, f"{d.tag} is overframed and found no opening in "
                      f"{d.host_roof}", (d.tag,), Result.UNKNOWN, code=_R802_9)
            for d in dormers(ctx.plan) if d.framing == "overframed"]
    out = over + [_advisory(_OPENING, f"{d.tag} is authored and no roof opening is framed "
                            "for it", (d.tag,), Result.UNKNOWN, code=_R802_9)
                  for d in dormers(ctx.plan) if d.tag not in framed and d.framing != "overframed"]
    if not records:
        if out:
            return out
        holes = [r.tag for r in ctx.model.roofs for p in r.planes if p.holes]
        if not holes:
            return [_advisory(_OPENING, "no roof plane has an opening (no Dormer cuts one)",
                              (), Result.NOT_APPLICABLE, code=_R802_9)]
        return [_advisory(_OPENING, "a roof plane has a hole with no framing record",
                          tuple(holes), Result.UNKNOWN, code=_R802_9)]
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.roof_opening import roof_opening_hung_connections

    roofs = {roof.tag: roof for roof in ctx.model.roofs}
    hung = {c.carrier_tag for c in roof_opening_hung_connections(
        ctx.model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection)}
    return out + [_grade_opening(r, roofs.get(r.host_roof), hung) for r in records]


# IRC 2018 R802.9, read here and not from the framing stage.
_DOUBLE_PAST_FT, _HANGER_PAST_FT, _ANCHOR_PAST_FT, _SINGLE_REACH_FT = 4.0, 6.0, 12.0, 3.0


def _grade_opening(r, host, hung: set[str]) -> Finding:
    tags = (r.dormer, r.host_roof)
    members = host.members if host is not None else ()

    def framed(part: str) -> list:
        return [m for m in members if (m.child_key or "").startswith(f"opening-{r.dormer}-{part}-")]
    headers = framed("header")
    sides = [framed(f"trimmer-{side}") for side in ("lo", "hi")]
    if not headers or not all(sides):
        return _advisory(_OPENING, f"{r.dormer} in {r.host_roof}: the opening has no framed "
                         "header or a side has no trimmer", tags, Result.FAIL, code=_R802_9)
    span = max(m.length_m for m in headers) / _FT
    trimmer = min(len(side) for side in sides)
    miss = []
    if span > _DOUBLE_PAST_FT and (len(headers) < 2 or trimmer < 2):
        miss.append(f"a {span:.1f} ft header wants a doubled header and trimmers "
                    f"({len(headers)}-ply header, {trimmer}-ply trimmers)")
    if span <= _DOUBLE_PAST_FT and trimmer < 2:
        reach = _header_reach_ft(headers[0], sides[0][0])
        if reach > _SINGLE_REACH_FT:
            miss.append(f"a single trimmer carries the header {reach:.1f} ft from its "
                        "bearing, past 3 ft")
    hangers = sum(any(f"{host.uid}:{m.child_key}" in hung for m in side) for side in sides)
    if span > _HANGER_PAST_FT and hangers < 2:
        miss.append(f"a {span:.1f} ft header wants an approved hanger at each end and "
                    f"{hangers} is derived")
    if r.longest_tail_m / _FT > _ANCHOR_PAST_FT:
        miss.append(f"a {r.longest_tail_m / _FT:.1f} ft tail wants framing anchors or a "
                    "2x2 ledger and none is framed")
    if miss:
        return _advisory(_OPENING, f"{r.dormer} in {r.host_roof}: " + "; ".join(miss), tags,
                         Result.FAIL, code=_R802_9)
    held = ("a hanger at each end" if span > _HANGER_PAST_FT
            else "nailed (no hanger at or under 6 ft)")
    return _advisory(_OPENING, f"{r.dormer} in {r.host_roof}: {span:.1f} ft header, "
                     f"{len(headers)}-ply header and {trimmer}-ply trimmers, {held}; "
                     f"tails to {r.longest_tail_m / _FT:.1f} ft",
                     tags, Result.PASS, code=_R802_9)


def _header_reach_ft(header, trimmer) -> float:
    """Along the trimmer, from the header to the trimmer's nearer end (its bearing)."""
    mid = ((header.p0[0] + header.p1[0]) / 2, (header.p0[1] + header.p1[1]) / 2)
    run = ((trimmer.p1[0] - trimmer.p0[0]) ** 2 + (trimmer.p1[1] - trimmer.p0[1]) ** 2) ** 0.5
    if run <= 1e-9:
        return 0.0
    t = ((mid[0] - trimmer.p0[0]) * (trimmer.p1[0] - trimmer.p0[0])
         + (mid[1] - trimmer.p0[1]) * (trimmer.p1[1] - trimmer.p0[1])) / run ** 2
    return min(t, 1.0 - t) * trimmer.length_m / _FT


def _along(axis, direction: str) -> bool:
    (ax, ay), (bx, by) = axis
    return abs(bx - ax) < 1e-6 if direction == "y" else abs(by - ay) < 1e-6


def _band(wall, cross: int) -> tuple[float, float] | None:
    pts = [p[cross] for layer in wall.layers if layer.function == "structure"
           for p in layer.polygon]
    return (min(pts), max(pts)) if pts else None


@check(Tier.STRUCTURAL, _PARALLEL)
def parallel_wall_support(ctx: CheckContext) -> list[Finding]:
    from shapely.geometry import Point, Polygon

    out: list[Finding] = []
    unread: dict[str, str] = {}  # wall -> why it could not be placed on a deck
    graded: set[str] = set()
    bearing = [w for w in ctx.model.walls if getattr(ctx.plan.by_tag(w.tag), "structural_role",
                                                     None) is StructuralRole.BEARING]
    on_roof = {t: d for d in dormers(ctx.plan) for t in (*d.front_wall, *d.cheek_walls)}
    on_roof = {w.tag: on_roof[w.tag] for w in bearing if w.tag in on_roof
               and (on_roof[w.tag].framing == "overframed" or _above_floors(ctx, w))}
    out += [_advisory(_PARALLEL, f"{w.tag} stands on {on_roof[w.tag].host_roof}'s "
                      + ("roof deck" if on_roof[w.tag].framing == "overframed" else "rafters")
                      + f" ({on_roof[w.tag].framing} {on_roof[w.tag].tag}), not on a floor's "
                      "joists",
                      (w.tag,), Result.NOT_APPLICABLE, code=_R502_4)
            for w in bearing if w.tag in on_roof]
    bearing = [w for w in bearing if w.tag not in on_roof]
    for floor in ctx.model.floors:
        cross = 0 if floor.direction == "y" else 1
        along = 1 - cross
        for wall in (w for w in bearing if w.storey == floor.storey
                     and _along(w.axis, floor.direction)):
            band = _band(wall, cross)
            if band is None:
                unread[wall.tag] = "it has no structure layer to find its stud band"
                continue
            lo = min(p[along] for p in wall.axis)
            hi = max(p[along] for p in wall.axis)
            plies = [m for m in floor.members if m.category in _PLIES
                     and abs(m.p0[cross] - m.p1[cross]) < 1e-6
                     and band[0] - 1e-6 <= m.p0[cross] <= band[1] + 1e-6
                     and min(m.p0[along], m.p1[along]) < hi and max(m.p0[along], m.p1[along]) > lo]
            mid = Point((wall.axis[0][0] + wall.axis[1][0]) / 2,
                        (wall.axis[0][1] + wall.axis[1][1]) / 2)
            if len(floor.deck_outline) < 3:
                unread.setdefault(wall.tag, f"{floor.tag} has no deck outline")
                continue
            if not Polygon(floor.deck_outline).covers(mid):
                continue  # the wall does not stand on this deck
            graded.add(wall.tag)
            under = _bearing_below(ctx, wall)
            tags = (wall.tag, floor.tag)
            if under:
                out.append(_advisory(_PARALLEL, f"{wall.tag} stands on {under}",
                                     tags, Result.PASS, code=_R502_4))
            elif len(plies) >= 2:
                out.append(_advisory(_PARALLEL, f"{wall.tag} runs along {floor.tag}'s joists "
                                     f"on {len(plies)} plies", tags, Result.PASS, code=_R502_4))
            else:
                idle = _bearing_below(ctx, wall, nonbearing=True)
                out.append(_advisory(_PARALLEL, f"{wall.tag} is BEARING and runs along "
                                     f"{floor.tag}'s joists on {len(plies)} ply; R502.4 wants "
                                     "doubled joists under it", tags, Result.FAIL,
                                     (f"author {idle} under it, now NONBEARING, as "
                                      "BEARING if it carries this wall, or " if idle else "")
                                     + "author a JoistReinforcement on its line", code=_R502_4))
    out += [_advisory(_PARALLEL, f"{tag} is BEARING along a floor's joists and {why}, so "
                      "its support is unread", (tag,), Result.UNKNOWN, code=_R502_4)
            for tag, why in sorted(unread.items()) if tag not in graded]
    if not out:
        out.append(_advisory(_PARALLEL, "no BEARING wall runs along a framed floor's joists",
                             (), Result.NOT_APPLICABLE, code=_R502_4))
    return out


def _above_floors(ctx: CheckContext, wall) -> bool:
    """The wall's base stands clear over every floor framed in its storey."""
    tops = [m.z1_m for floor in ctx.model.floors if floor.storey == wall.storey
            for m in floor.members if m.category in _PLIES]
    return bool(tops) and wall.z0_m > max(tops) + _REACH_M


def _bearing_below(ctx: CheckContext, wall, *, nonbearing: bool = False) -> str | None:
    """What stands under half or more of the wall's stud band, just below its base: a wall
    not authored NONBEARING (a foundation wall has no role), a beam or a footing. With
    ``nonbearing``, the NONBEARING walls there instead, for the hint."""
    from shapely.geometry import Polygon

    from typehaus.resolve.overlay import union_all

    band = union_all([Polygon(layer.polygon) for layer in wall.layers
                      if layer.function == "structure" and len(layer.polygon) >= 3])
    if band.is_empty:
        return None
    base = wall.z0_m
    found: list[tuple[str, object]] = []
    for other in ctx.model.walls:
        top = other.plate_top_z_m if other.plate_top_z_m is not None else other.z1_m
        if (other.tag != wall.tag and base - _REACH_M <= top <= base + _TOL_M
                and (getattr(ctx.plan.by_tag(other.tag), "structural_role", None)
                     is StructuralRole.NONBEARING) is nonbearing):
            found += [(other.tag, Polygon(layer.polygon)) for layer in other.layers
                      if layer.function == "structure" and len(layer.polygon) >= 3]
    for solid in () if nonbearing else ctx.model.solids:
        if (solid.category in ("beam", "footing") and len(solid.outline) >= 3
                and base - _REACH_M <= solid.z1_m <= base + _TOL_M):
            found.append((solid.tag, Polygon(solid.outline)))
    hits = [(tag, poly) for tag, poly in found if poly.intersects(band)]
    if not hits:
        return None
    covered = union_all([poly for _tag, poly in hits]).intersection(band).area
    if covered < 0.5 * band.area:
        return None
    return ", ".join(dict.fromkeys(tag for tag, _poly in hits))
