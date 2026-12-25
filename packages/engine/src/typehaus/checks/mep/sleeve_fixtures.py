"""The drain fixtures over a pour slab that have no sleeve: ``mep.sleeve_alignment``'s walk.

A fixture standing over a structural slab needs a sleeve through THAT slab. The walk reports
those that lack one, and the drain fixtures it could not grade (an unresolved type, or a
position that does not resolve), so the caller can refuse a N/A it has not earned.
"""

from __future__ import annotations

from shapely.geometry import Point, Polygon

from typehaus.checks._authoring import failed as _fail
from typehaus.checks._authoring import not_applicable as _na
from typehaus.checks._authoring import passed as _pass
from typehaus.checks._authoring import unknown as _unknown
from typehaus.checks.mep.plumbing_common import no_drainage
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.jurisdictions.books import UPC
from typehaus.model.enums import Service
from typehaus.quantities import M_PER_IN
from typehaus.resolve.placeables import placed_xy
from typehaus.resolve.slab_clip import floor_outline
from typehaus.resolve.solid_categories import is_pour_slab

_ALIGNMENT_TOLERANCE_M = 0.0127  # 1/2"
SLEEVE_ALIGNMENT_CODE = "UPC 2018 ch. 3, general regulations"


def walk_drain_fixtures(ctx: CheckContext) -> tuple[list[Finding], list[str]]:
    """``(FAIL findings, tags of drain fixtures over a slab that could not be graded)``.

    A storey tag alone isn't enough: multiple freestanding structures can share one
    (catlin's court balcony slab is also tagged "second") — a fixture only needs a sleeve
    through the specific slab its footprint actually sits on. A storey with no pour slab is
    positive absence, so nothing on it is skipped.
    """
    out: list[Finding] = []
    unwalked: list[str] = []
    slabs = [solid for solid in ctx.model.solids if is_pour_slab(solid.category)]
    served = {(sleeve.serves_fixture, sleeve.host_slab) for sleeve in ctx.model.sleeves
              if sleeve.serves_fixture is not None}
    types = {t.tag: t for t in ctx.plan.library.fixture_types}
    for storey in ctx.plan.storeys:
        storey_slabs = [solid for solid in slabs if solid.storey == storey.tag]
        if not storey_slabs:
            continue
        for fixture in ctx.plan.storey_elements(storey.tag):
            if fixture.element_kind != "Fixture":
                continue
            fixture_type = types.get(fixture.type_ref)
            if fixture_type is None:
                unwalked.append(fixture.tag)  # cannot tell whether it drains
                continue
            if Service.DRAIN not in fixture_type.needs:
                continue
            xy = placed_xy(ctx.model, fixture)
            if xy is None:
                unwalked.append(fixture.tag)
                continue
            point = Point(xy)
            host = next((s for s in storey_slabs
                         if Polygon(floor_outline(ctx.model, s)).contains(point)), None)
            if host is None:
                continue  # fixture isn't over a structural slab at all
            if (fixture.tag, host.tag) not in served:
                out.append(_fail(
                    "mep.sleeve_alignment",
                    f"drain fixture {fixture.tag} sits above structural slab {host.tag} "
                    "with no sleeve serving it", (fixture.tag, host.tag),
                    code=SLEEVE_ALIGNMENT_CODE,
                    fix=f'state serves_fixture="{fixture.tag}" on the sleeve cast under it'
                ))
    return out, unwalked


def missing_sleeve_findings(ctx: CheckContext) -> list[Finding]:
    return walk_drain_fixtures(ctx)[0]


@check(Tier.CODE, "mep.sleeve_alignment", requires=UPC)
def sleeve_alignment(ctx: CheckContext) -> list[Finding]:
    out: list[Finding] = []
    for sleeve in ctx.model.sleeves:
        if sleeve.serves_fixture is None:
            # A supply riser, a wall crossing, a condensate drop: no fixture, so there is no
            # flange for the sleeve to line up under and nothing here to grade. Their
            # positions are not unchecked — `mep.sleeve_coverage` holds every one of them to
            # a routed run actually passing through it, which is the stronger contract.
            continue
        if sleeve.expected_center is None:
            out.append(_unknown(
                "mep.sleeve_alignment",
                f"sleeve {sleeve.tag} has no resolvable expected drain point "
                f"(serves_fixture={sleeve.serves_fixture})", (sleeve.tag,),
                code=SLEEVE_ALIGNMENT_CODE,
            ))
            continue
        if sleeve.offset_m <= _ALIGNMENT_TOLERANCE_M:
            out.append(_pass(
                "mep.sleeve_alignment",
                f"sleeve {sleeve.tag} is {sleeve.offset_m / M_PER_IN:.2f}\" from its "
                "expected drain point (<= 1/2\" tolerance)", (sleeve.tag,),
                code=SLEEVE_ALIGNMENT_CODE,
            ))
            continue
        dx = (sleeve.expected_center[0] - sleeve.center[0]) / M_PER_IN
        dy = (sleeve.expected_center[1] - sleeve.center[1]) / M_PER_IN
        axis, delta = ("x", dx) if abs(dx) >= abs(dy) else ("y", dy)
        sign = "+" if delta >= 0 else "-"
        out.append(_fail(
            "mep.sleeve_alignment",
            f"sleeve {sleeve.tag} is {sleeve.offset_m / M_PER_IN:.2f}\" off its expected "
            f"drain point — move sleeve {abs(delta):.1f}\" {sign}{axis}", (sleeve.tag,),
            code=SLEEVE_ALIGNMENT_CODE,
        ))
    fixture_fails, unwalked = walk_drain_fixtures(ctx)
    out.extend(fixture_fails)
    if unwalked:
        # N/A is earned only when every drain fixture was walked.
        out.append(_unknown(
            "mep.sleeve_alignment",
            f"drain fixture(s) {', '.join(unwalked)} could not be typed or placed, so it is "
            "not known whether a pour slab needs a sleeve under them", tuple(unwalked),
            code=SLEEVE_ALIGNMENT_CODE,
        ))
        return out
    if not out and any(run.system == "drain" for run in ctx.model.pipe_runs):
        # Earned: every drain fixture was walked and none stands over a pour slab, so no
        # sleeve has a fixture flange to line up under (others are sleeve_coverage's).
        return [_na("mep.sleeve_alignment", "no drain fixture stands over a pour slab, so no "
                    "cast sleeve has a fixture outlet to align under", (),
                    code=SLEEVE_ALIGNMENT_CODE)]
    return out or no_drainage(ctx, "mep.sleeve_alignment", code=SLEEVE_ALIGNMENT_CODE)
