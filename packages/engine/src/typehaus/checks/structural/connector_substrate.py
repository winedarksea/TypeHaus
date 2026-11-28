"""A connector's fasteners against the substrate they land in (→ notes/connector_substrate.md).

Simpson publishes a connector's nails and SD screws as wood fasteners (C-C-2026: "fastener
information for every connector used in wood construction"; a connector "designed and tested
for use with specific types and sizes of nails and Connector Screws"), and no row puts one in
concrete or masonry. A schedule in ``library/hardware/connector_schedules.py`` says what
each part is fastened with and, through ``FASTENER_SUBSTRATES``, what each fastener model is
rated into (default wood; a Titen HD is concrete).

**The substrate is read off geometry, not off ``Connector.connects``**: a tie that names a
wall nails into that wall's sill, and a hanger names the beam it carries. Every body the
connector's solid touches (within 1/8") is a landing: framed members, sill plates and
wood returns are wood; a wall layer, pour, pier or grade beam is concrete or masonry.

* Cast-in parts (a schedule's ``cast_in``, or the ``connector_embedded`` category: MASA,
  HETA) are anchored in the pour by design: contact with it is the cast end, not a nailed
  face.
* A schedule's ``seats_on_plate`` base bears on what is under it; that contact is bearing.
* Any other landing whose class no fastener of the schedule is rated into FAILs.
* Nothing touching the solid is UNKNOWN: the fasteners have no body to read.

Parts with no schedule, or a schedule naming no fastener (the SDS2 bases, DTT2Z: screws ship
in the box), are not graded; the summary counts them.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, failed, not_applicable, passed, unknown
from typehaus.hardware.connector_fastening import (
    CONCRETE,
    MASONRY,
    WOOD,
    connector_fastening,
)
from typehaus.quantities import M_PER_IN

_ID = "structural.connector_substrate"
_CODE = "IRC R104.11; Simpson Strong-Tie C-C-2026 (fasteners as the catalog specifies)"
_TOL_M = M_PER_IN / 8.0
_TOL_AREA = 1e-4
_WOOD_HATCHES = frozenset({"lumber"})


def _mineral_bodies(model) -> list[tuple[str, str, object, float, float]]:
    """``(label, class, polygon, z0, z1)`` of every concrete or masonry body."""
    from shapely.geometry import Polygon

    from typehaus.checks.structural.concrete_interference import (
        CONCRETE_CATEGORIES,
        _non_concrete_footings,
    )
    from typehaus.checks.structural.masonry_interference import _authored, _subjects

    plan, cache = model.plan, {}
    out = []
    for wall, name, poly, z0, z1 in _subjects(model, plan, cache):
        layer = next((ly for ly in wall.layers if ly.name == name), None)
        masonry = layer is not None and (
            getattr(layer, "masonry", None) is not None
            or getattr(layer, "material_ref", "") in _masonry_materials(plan))
        out.append((f"{wall.tag}/{name}", MASONRY if masonry else CONCRETE, poly, z0, z1))
    mineral_tags = _authored(plan, cache)[4]
    stone = _non_concrete_footings(plan)
    for s in model.solids:
        if len(s.outline) < 3 or s.tag in stone:
            continue
        if s.category in CONCRETE_CATEGORIES or s.tag in mineral_tags:
            poly = Polygon(s.outline)
            if poly.is_valid and poly.area > _TOL_AREA:
                out.append((s.tag, CONCRETE, poly, s.z0_m, s.z1_m))
    return out


def _masonry_materials(plan) -> set[str]:
    library = getattr(plan, "library", None)
    return {m.tag for m in getattr(library, "materials", ()) if m.hatch == "masonry"}


def _wood_bodies(model, mineral_tags: set[str]) -> list[tuple[str, object, float, float]]:
    """``(label, polygon, z0, z1)`` of every wood member, sill plate and wood return."""
    from shapely.geometry import Polygon

    from typehaus.checks.structural._interference_geom import framing_candidates

    library = getattr(model.plan, "library", None)
    wood_mats = {m.tag for m in getattr(library, "materials", ()) if m.hatch in _WOOD_HATCHES}
    out = [(c.label, c.poly, c.z_lo, c.z_hi) for c in framing_candidates(model)
           if c.label not in mineral_tags and c.parent not in mineral_tags]
    for s in model.solids:
        if s.category == "sill_plate" and len(s.outline) >= 3 and s.material in wood_mats:
            out.append((s.tag, Polygon(s.outline), s.z0_m, s.z1_m))
    for r in model.construction_returns:
        if r.material_ref in wood_mats and len(r.outline) >= 3:
            poly = Polygon(r.outline)
            if poly.is_valid and poly.area > _TOL_AREA:
                out.append((r.tag, poly, r.z0_m, r.z1_m))
    return out


def _touching(tree, bodies, poly, z0: float, z1: float, zi: tuple[int, int]):
    """Bodies whose plan polygon lies within tolerance of ``poly`` and whose z band meets
    ``[z0, z1]`` within it."""
    for i in tree.query(poly.buffer(_TOL_M), predicate="intersects"):
        body = bodies[int(i)]
        if min(z1, body[zi[1]]) - max(z0, body[zi[0]]) >= -_TOL_M:
            yield body


def _landings(solid, schedule, mineral, wood, trees):
    """``({class: [labels]}, [cast-in or bearing labels])`` for one connector solid."""
    from shapely.geometry import Polygon

    poly = Polygon(solid.outline).buffer(0)
    landed: dict[str, list[str]] = {}
    cleared: list[str] = []
    for label, _poly, _z0, _z1 in _touching(trees[0], wood, poly, solid.z0_m, solid.z1_m,
                                            (2, 3)):
        landed.setdefault(WOOD, []).append(label)
    for label, cls, mpoly, mz0, mz1 in _touching(trees[1], mineral, poly, solid.z0_m,
                                                 solid.z1_m, (3, 4)):
        buried = (poly.intersection(mpoly).area > _TOL_AREA
                  and min(solid.z1_m, mz1) - max(solid.z0_m, mz0) > _TOL_M)
        if schedule.cast_in or solid.category == "connector_embedded":
            cleared.append(f"{label} (cast in)")
        elif schedule.seats_on_plate and not buried and abs(solid.z0_m - mz1) <= _TOL_M:
            cleared.append(f"{label} (bearing)")
        else:
            landed.setdefault(cls, []).append(label)
    return landed, cleared


def grade_one(solid, part, schedule, mineral, wood, trees) -> Finding | None:
    """FAIL or UNKNOWN for one connector solid, ``None`` where it is clear."""
    landed, cleared = _landings(solid, schedule, mineral, wood, trees)
    rated = schedule.rated_substrates()
    bad = {c: v for c, v in landed.items() if c not in rated}
    tags = (solid.tag,)
    if bad:
        where = "; ".join(f"{c} ({', '.join(sorted(set(v))[:3])})" for c, v in bad.items())
        return failed(
            _ID, f"{solid.tag} ({part}): its {'/'.join(sorted(rated))}-rated fasteners "
                 f"land in {where}", tags, code=_CODE,
            fix="fasten it to wood, or give the schedule the anchors for that substrate")
    if not landed:
        return unknown(
            _ID, f"{solid.tag} ({part}): no member or solid lies against it"
                 + (f" but {', '.join(sorted(set(cleared))[:2])}" if cleared else ""),
            tags, code=_CODE, fix="seat it on the member it fastens to")
    return None


@check(Tier.STRUCTURAL, _ID)
def connector_substrate(ctx: CheckContext) -> list[Finding]:
    """Every scheduled connector's fasteners land in a substrate they are rated into."""
    from shapely import STRtree

    model = ctx.model
    if getattr(model, "plan", None) is None:
        return []
    jobs = []
    skipped: set[str] = set()
    for s in model.solids:
        if not s.category.startswith("connector") or len(s.outline) < 3:
            continue
        part = (s.product or "").upper().strip()
        schedule = connector_fastening(part) if part else None
        if schedule is None or not schedule.rated_substrates():
            if part:
                skipped.add(part)
            continue
        jobs.append((s, part, schedule))
    if not jobs:
        return [not_applicable(_ID, "no connector with a fastener schedule is drawn in this "
                                    "plan", code=_CODE)]
    mineral = _mineral_bodies(model)
    mineral_tags = {m[0].split("/")[0] for m in mineral}
    wood = _wood_bodies(model, mineral_tags)
    trees = (STRtree([w[1] for w in wood]), STRtree([m[2] for m in mineral]))
    out = [f for solid, part, schedule in jobs
           if (f := grade_one(solid, part, schedule, mineral, wood, trees)) is not None]
    clear = len(jobs) - len(out)
    if not out:
        note = f"; {len(skipped)} other part numbers have no fastener schedule, not graded" \
            if skipped else ""
        out.append(passed(_ID, f"{clear} scheduled connectors: every fastener lands in a "
                               f"substrate it is rated into{note}", code=_CODE))
    return out
