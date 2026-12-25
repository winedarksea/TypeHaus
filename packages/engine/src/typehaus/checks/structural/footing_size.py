"""``structural.footing_size`` — each plain concrete wall strip against IRC Table R403.1(1).

R403.1.1 sizes a light-frame house's strip footings off Tables R403.1(1)-(3) and the soil's
R401.4.1 value. Every PLAIN concrete ``Footing`` hosted under a wall (``Footing.under``) is
read against :mod:`footing_tables`, at:

* **stories** — the building's storeys above the footing's storey, a storey sharing a
  ``level`` counted once and one holding only foundation not at all; plus the footing's own
  storey where that is no basement and the wall stops at its floor (frost walls filed on
  ``main``). A stem carrying only a ``level`` storey (a garage) is one story.
  A habitable attic that is a storey in the model counts: the table's attic basis is half
  a storage attic, not a living floor, and it may not be extrapolated. More than three is
  outside the table (UNKNOWN).
* **foundation** — "slab on grade" where a pour on the ground meets the wall at its top and
  none at its foot, with no framed floor bearing on it (and, but for a garage's stem, the
  wall is too low for a basement and its storey is none); or where nothing stands over it, at
  one story. Else "plus basement", the heaviest row: a crawl space is graded conservatively.
* **snow** — ``Site.ground_snow_load_psf``; **soil** — ``checks/soil.site_soil_bearing_psf``;
  **house width** — the short side of the footing storey's wall axes (footnote b).

Out of scope: a reinforced strip (a designed footing, as in ``bearing_wall_footing``'s
projection leg) and a crushed-stone one (R403.4's own table). The footing must meet both W
and T; R403.1.1's 2" <= P <= T is graded by ``structural.bearing_wall_footing``.
"""

from __future__ import annotations

from typehaus.checks._authoring import engineered, failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.soil import expansive_soil, plastic_soil_words, site_soil_bearing_psf
from typehaus.checks.structural._engineering import engineering_context
from typehaus.checks.structural.footing_tables import (
    SNOW_BANDS_PSF,
    SOIL_COLUMNS_PSF,
    required_footing_in,
)
from typehaus.engineering.girder_footing import girder_footing_tags
from typehaus.engineering.item import item_id
from typehaus.findings import Finding
from typehaus.quantities import M_PER_FT as _FT
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.floor_shape import storey_points

_CID = "structural.footing_size"
_CODE = "IRC R403.1.1, Table R403.1(1)"
_TOL_IN = 1e-6
#: How far over its storey's floor datum a wall may top out and still carry that floor.
_AT_FLOOR_M = 0.3


def _stories_over(model, plan, wall) -> int | None:
    from typehaus.resolve.foundation_storeys import foundation_only_storeys
    from typehaus.resolve.ground_slabs import basement_storey

    base = plan.storey(wall.storey)
    if base is None:
        return None
    buried = foundation_only_storeys(model)
    above = {s.level or s.tag for s in plan.storeys
             if s.building == base.building and s.tag not in buried
             and s.elevation.meters > base.elevation.meters + 1e-6} - {base.level or base.tag}
    carries_own = (base.tag not in buried and not basement_storey(model, base.tag)
                   and wall.z1_m <= base.elevation.meters + _AT_FLOOR_M)
    return len(above) + carries_own


def _level_storey_only(model, plan, wall) -> bool:
    """Do only ``level`` storeys' walls stand on this one (an attached garage's stem)? Then
    the garage is all it carries: one story, never the house's stack beside it."""
    from typehaus.resolve.layout_lines import collinear_overlap

    storeys = {s.tag: s for s in plan.storeys}
    base = storeys.get(wall.storey)
    over = []
    for w in model.walls:
        run = (collinear_overlap(wall.axis, w.axis, 0.15)
               if w.storey != wall.storey and w.z0_m >= wall.z1_m - 0.05 else None)
        if run is not None and run[1] - run[0] > 0.05:
            over.append(storeys.get(w.storey))
    over = [s for s in over if s is not None and base is not None
            and s.building == base.building]
    return bool(over) and all(s.level for s in over)


def _house_width_ft(model, storey_tag: str) -> float | None:
    from shapely.geometry import MultiPoint

    points = storey_points(model.plan, model.walls, storey_tag)
    hull = MultiPoint(points).convex_hull if len(points) >= 3 else None
    if hull is None or hull.geom_type != "Polygon":
        return None
    # The least-area rectangle has a side on a hull edge (rotating calipers); shapely's own
    # oriented envelope warns on a plain rectangle.
    ring = list(hull.exterior.coords)
    best: tuple[float, float] | None = None
    for (x0, y0), (x1, y1) in zip(ring, ring[1:], strict=False):
        run = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        if run <= 1e-9:
            continue
        ux, uy = (x1 - x0) / run, (y1 - y0) / run
        along = [x * ux + y * uy for x, y in ring]
        across = [y * ux - x * uy for x, y in ring]
        sides = (max(along) - min(along), max(across) - min(across))
        if best is None or sides[0] * sides[1] < best[0] * best[1]:
            best = sides
    return min(best) / _FT if best else None


@check(Tier.STRUCTURAL, _CID)
def footing_size(ctx: CheckContext) -> list[Finding]:
    """Grade each plain concrete wall strip's W x T against Table R403.1(1), and say what the
    site's soil leaves open whatever stands on it."""
    if ctx.plan is None:
        return []
    return [*_strips(ctx), *expansive_soil(ctx.plan, ctx.profile, _CID)]


def _strips(ctx: CheckContext) -> list[Finding]:
    from typehaus.model.rebar import is_reinforced
    from typehaus.model.structure import Footing
    from typehaus.resolve.construction_sills import _is_concrete_ref
    from typehaus.resolve.ground_slabs import slab_at_top, slabs_on_grade, stem_under_slab

    solids = {s.tag: s for s in ctx.model.solids if s.category == "footing"}
    strips = []
    for footing in ctx.plan.all_elements():
        if not isinstance(footing, Footing) or is_reinforced(footing.reinforcement):
            continue
        wall, solid = ctx.model.wall(footing.under), solids.get(footing.tag)
        # A footing naming no assembly is cast of its own ``material``.
        concrete = (_is_concrete_ref(ctx.model, footing.assembly) if footing.assembly
                    else footing.material == "concrete")
        if wall is None or solid is None or not concrete:
            continue
        strips.append((footing, wall, solid))
    if not strips:
        return [not_applicable(_CID, "no plain cast-in-place concrete strip stands under a "
                               "wall; reinforced and crushed-stone footings are sized "
                               "elsewhere", code=_CODE)]

    site = ctx.plan.project.site
    snow = site.ground_snow_load_psf if site is not None else None
    soil = site_soil_bearing_psf(ctx.plan, ctx.profile)
    pours = slabs_on_grade(ctx.model)
    girder_strips = girder_footing_tags(engineering_context(ctx))
    out: list[Finding] = []
    for footing, wall, solid in sorted(strips, key=lambda s: s[0].tag):
        tags = (footing.tag, wall.tag)
        if footing.tag in girder_strips:
            # Footnote b's rows are distributed light-frame load; a girder's bearing is not.
            out.append(engineered(
                ctx, _CID, item_id("girder_footing", footing.tag),
                f"{footing.tag}: a girder bears on {wall.tag}, outside Table R403.1(1)'s "
                "rows", tags, code=_CODE))
            continue
        garage = _level_storey_only(ctx.model, ctx.plan, wall)
        stories = 1 if garage else _stories_over(ctx.model, ctx.plan, wall)
        width_ft = _house_width_ft(ctx.model, wall.storey)
        why = ("no ground snow load is stated" if snow is None else
               "no soil class or bearing value is stated" if soil is None else
               f"{snow:g} psf ground snow is past the table's last band"
               if snow > SNOW_BANDS_PSF[-1] else
               f"{soil:,.0f} psf soil is under the table's first column (R401.4.1 asks "
               "for a soils investigation)" if soil < SOIL_COLUMNS_PSF[0] else
               f"storey {wall.storey} is not in the plan" if stories is None else
               f"{stories} stories stand over it, past the table's three"
               if stories > 3 else
               "the storey's walls give no house width" if width_ft is None else None)
        if why:
            out.append(unknown(_CID, f"{footing.tag}: {why}, so Table R403.1(1) cannot be "
                               "read", tags, code=_CODE))
            continue
        slab = (not stories or (garage and slab_at_top(ctx.model, wall, pours))
                or stem_under_slab(ctx.model, wall, pours))
        row = (stories or 1, "slab" if slab else "basement")
        need_w, need_t = required_footing_in(*row, snow, soil, width_ft)
        have_w = footing.width.inches if footing.width is not None else None
        have_t = (solid.z1_m - solid.z0_m) / _IN
        if have_w is None:
            out.append(unknown(_CID, f"{footing.tag} authors no width", tags, code=_CODE))
            continue
        read = (f"{row[0]} story{' plus basement' if row[1] == 'basement' else ', slab'}, "
                f"{snow:g} psf snow, {soil:,.0f} psf soil, {width_ft:.1f}' house "
                f"(footnote b){plastic_soil_words(ctx.plan, ctx.profile)}")
        said = f"{footing.tag} is {have_w:.2f}\" x {have_t:.2f}\" against {need_w:.1f}\" x " \
               f"{need_t:.1f}\" ({read})"
        if have_w + _TOL_IN < need_w or have_t + _TOL_IN < need_t:
            out.append(failed(_CID, said, tags, code=_CODE,
                              fix="widen the strip (Footing.width) and deepen it "
                                  "(Footing.depth) to the table, or engineer it"))
        else:
            out.append(passed(_CID, said, tags, code=_CODE))
    return out
