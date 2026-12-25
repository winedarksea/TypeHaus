"""``structural.footing_bearing`` — a footing beside a deeper dig bears below its cut face.

IRC R403.1 puts footings on undisturbed natural soil or engineered fill. Beside a basement the
over-dig (``Excavation``) is open to its laid-back cut face and refilled, so a footing whose
underside stands above that face lands on backfill: it must step down past it. The face is read
at the deepest-dug point under each footing (``resolve/excavation.hole_floor_at``). A footing
whose own bed the dig hosts bears on the dig's floor and is not a subject.
"""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.excavation import Excavation
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.excavation import hole_floor_at, zone_plans

_CID, _CODE = "structural.footing_bearing", "IRC R403.1 / R401.4"
_TOL_M = 1.0 * _IN


@check(Tier.STRUCTURAL, _CID)
def footing_bearing(ctx: CheckContext) -> list[Finding]:
    digs = [e for e in ctx.plan.all_elements() if isinstance(e, Excavation)]
    if not digs:
        return [not_applicable(_CID, "no Excavation is authored, so no footing stands over a "
                               "modelled over-dig", code=_CODE)]
    beds = {b.tag: b for b in ctx.model.footing_beddings}
    solids = {s.tag: s for s in ctx.model.solids if s.category == "footing"}
    out: list[Finding] = []
    clear: list[tuple[float, str]] = []
    for dig in digs:
        own = [Polygon(beds[t].outline) for t in dig.hosts if t in beds]
        for tag, solid in sorted(solids.items()):
            plan = Polygon(solid.outline)
            if any(bed.intersection(plan).area > 0.5 * plan.area for bed in own):
                continue
            face = hole_floor_at(ctx.model, dig, plan)
            if face is None:
                continue
            above = solid.z0_m - face
            if above <= _TOL_M:
                clear.append((-above / _IN, tag))
                continue
            zone = next((row for row, area in zone_plans(dig) if area.contains(plan)), None)
            if zone is not None:
                out.append(unknown(
                    _CID, f"{tag}'s underside stands {above / _IN:.0f}\" over {dig.tag}'s cut "
                    f"face, on the {zone.material} zone: engineered fill needs its own design "
                    "and compaction report", (tag, dig.tag), code=_CODE))
                continue
            out.append(failed(
                _CID, f"{tag}'s underside stands {above / _IN:.0f}\" over {dig.tag}'s cut face, "
                "so it bears on backfill", (tag, dig.tag), code=_CODE,
                fix=f"step it down {above / _IN:.0f}\" to undisturbed soil, or move it past "
                    "the cut"))
    if clear:
        out.append(passed(_CID, f"{len(clear)} footing(s) over a dig bear at or under its cut "
                          f"face; least {min(clear)[0]:.1f}\" ({min(clear)[1]})",
                          tuple(tag for _d, tag in clear), code=_CODE))
    return out or [not_applicable(_CID, "no footing but the dig's own stands inside "
                                  f"{', '.join(d.tag for d in digs)}'s cut", code=_CODE)]
