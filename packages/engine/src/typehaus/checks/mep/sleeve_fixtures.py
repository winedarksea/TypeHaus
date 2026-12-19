"""The drain fixtures over a pour slab that have no sleeve: ``mep.sleeve_alignment``'s walk.

A fixture standing over a structural slab needs a sleeve through THAT slab. The walk reports
those that lack one, and the drain fixtures it could not grade (an unresolved type, or a
position that does not resolve), so the caller can refuse a N/A it has not earned.
"""

from __future__ import annotations

from shapely.geometry import Point, Polygon

from typehaus.checks._authoring import failed as _fail
from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding
from typehaus.model.enums import Service
from typehaus.resolve.placeables import placed_xy
from typehaus.resolve.slab_clip import floor_outline
from typehaus.resolve.solid_categories import is_pour_slab

SLEEVE_ALIGNMENT_CODE = "MN Plumbing Code (ch. 4714) ch. 3, general regulations"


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
                ))
    return out, unwalked


def missing_sleeve_findings(ctx: CheckContext) -> list[Finding]:
    return walk_drain_fixtures(ctx)[0]
