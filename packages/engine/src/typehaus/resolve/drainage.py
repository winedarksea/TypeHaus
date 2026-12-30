"""Authored site drainage → solids: interceptor trenches and soakaways.

The rest of the stormwater family is derived from something else — a gutter from a roof
edge, a bedding's tile from the excavation it lies in. These two are authored, because
where an interceptor trench runs and where a drywell goes are decisions about the site, not
consequences of the building. They resolve here rather than in :mod:`.accessories` because
that module is envelope trim and hardware; a trench across the yard is neither.
"""

from __future__ import annotations

import dataclasses
import math

from typehaus.findings import Finding, element_error
from typehaus.model.landscape import RainGarden
from typehaus.model.stormwater import AreaDrain
from typehaus.model.structure import Drywell, FrenchDrain
from typehaus.model.trim import Downspout
from typehaus.resolve.area_drain_geometry import basin_mesh, riser_geometry
from typehaus.resolve.edge_runs import leader_profile
from typehaus.resolve.flashing_solids import flashing_solid
from typehaus.resolve.french_drain_geometry import french_drain_solids
from typehaus.resolve.geometry import circle_outline, rect_between
from typehaus.resolve.leader_riser_parts import foot_elbow, leader_adapter
from typehaus.resolve.model import ResolvedModel, ResolvedSolid, SolidSweep
from typehaus.resolve.overlay import difference, union_all
from typehaus.resolve.rain_garden import floor_z_m
from typehaus.resolve.round_solids import PIPE_FACETS
from typehaus.resolve.solid_categories import in_slab_family
from typehaus.resolve.sweep import (
    carried_up,
    clean_path,
    round_profile,
    sweep_plan_silhouette,
    sweep_z_extent,
)

#: Overlap a basin may leave outside its slab and still count as inside it: grid noise.
_BASIN_SLACK_M2 = 1e-8

#: A drywell is a cylinder; the solid IR extrudes a plan outline, so the bore is faceted.
#: Matched to the vent/downspout risers so round things read alike in the viewer.
_DRYWELL_FACETS = 16

#: A soakaway is a hole full of STONE — ``Drywell.aggregate`` says which stone in prose, and
#: the modelled volume is the void the stone fills. Without this the solid names no material
#: at all, and ``resolve/assembly_material.solid_material_ref``'s last-resort default hatched
#: 4.35 cy of #57 washed rock as cast-in-place concrete in every section it was cut in. The
#: ref is the one the drawing palette already carries for below-grade stone
#: (``emit/draw/palette.py``: ``aggregate`` → gravel hatch, #7f7f7f), not a catalog
#: ``Material``: washed rock is bought by the yard, not specified by an R-value.
_AGGREGATE = "aggregate"


def resolve_drainage(model: ResolvedModel) -> list[Finding]:
    """Append french-drain and drywell solids. Findings report unresolvable references."""
    findings: list[Finding] = []
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            if isinstance(element, FrenchDrain):
                findings.extend(_resolve_french_drain(model, element, storey.tag))
            elif isinstance(element, Drywell):
                findings.extend(_resolve_drywell(model, element, storey.tag))
            elif isinstance(element, RainGarden):
                findings.extend(_resolve_rain_garden(model, element, storey.tag))
            elif isinstance(element, Downspout) and element.extension is not None:
                _resolve_leader_extension(model, element, storey.tag)
            elif isinstance(element, AreaDrain):
                findings.extend(_resolve_area_drain(model, element, storey.tag))
    return findings


def _resolve_area_drain(model: ResolvedModel, el: AreaDrain, storey: str) -> list[Finding]:
    """The basin in its slab, and the solid riser from the basin floor to the outlet.

    The basin voids its host slab, so the pour is billed and drawn net of the hole.
    """
    index = next((i for i, s in enumerate(model.solids)
                  if s.tag == el.host_ref and in_slab_family(s.category)), None)
    if index is None:
        return [element_error("integrity.area_drain_host",
                              f"area drain {el.tag} is set in {el.host_ref!r}, which is not "
                              f"a resolved slab", el.tag)]
    host = model.solids[index]
    lift = host.top_plane.lift(*el.position.xy_m) if host.top_plane is not None else 0.0
    rim = el.rim_elevation.meters if el.rim_elevation is not None else host.z1_m + lift
    floor = rim - el.basin_depth.meters
    sizes = (el.grate_size.meters, el.basin_depth.meters, el.outlet_diameter.meters)
    if min(sizes) <= 0.0 or el.outlet_diameter.meters >= el.grate_size.meters \
            or el.outlet_invert.meters > floor + 1e-9:
        return [element_error("integrity.area_drain_geometry",
                              f"area drain {el.tag} needs a positive grate, basin and "
                              f"outlet smaller than the basin, and an outlet invert at or below "
                              f"its basin floor",
                              el.tag)]
    x, y = el.position.xy_m
    half = el.grate_size.meters / 2.0
    ring = rect_between((x - half, y), (x + half, y), -half, half)
    if not _inside_net_slab(host, ring):
        return [element_error("integrity.area_drain_host",
                              f"area drain {el.tag}'s basin is not wholly inside "
                              f"{el.host_ref}'s poured area (outline less its voids)", el.tag)]
    model.solids[index] = dataclasses.replace(
        host, voids=(*host.voids, tuple(tuple(p) for p in ring)))
    model.solids.append(ResolvedSolid(
        uid=f"{el.uid}-00", tag=el.tag, storey=storey, category="area_drain",
        outline=ring, z0_m=floor, z1_m=rim, material="polyethylene",
        product=el.product, body_mesh=basin_mesh(
            (x, y), *sizes, floor, rim)))
    if floor > el.outlet_invert.meters:
        outline, mesh = riser_geometry(
            (x, y), el.outlet_diameter.meters, el.outlet_invert.meters, floor)
        model.solids.append(ResolvedSolid(
            uid=f"{el.uid}-RS", tag=f"{el.tag}-RISER", storey=storey,
            category="area_drain_riser",
            outline=outline, body_mesh=mesh,
            z0_m=el.outlet_invert.meters, z1_m=floor, material=el.outlet_material))
    return []


def _inside_net_slab(host: ResolvedSolid, ring: list[tuple[float, float]]) -> bool:
    """Is the basin inside the slab's outline less its existing voids (to a micron)?"""
    from shapely.geometry import Polygon

    net = difference(Polygon(host.outline), union_all(Polygon(v) for v in host.voids))
    return difference(Polygon(ring), net).area <= _BASIN_SLACK_M2


#: Planting soil, keyed into the drawing palette's existing ``soil`` hatch; the stone under
#: it is the drywell's ``aggregate``.
_MEDIA = "soil"


def _resolve_rain_garden(model: ResolvedModel, el: RainGarden, storey: str) -> list[Finding]:
    """Media under the whole rim (it runs up the side slopes), stone under the media."""
    ring = [point.xy_m for point in el.outline]
    if len(ring) < 3 or el.media_depth.meters <= 0.0:
        return [element_error("integrity.rain_garden_geometry",
                              f"rain garden {el.tag} needs a rim outline and media depth",
                              el.tag)]
    top = floor_z_m(el)
    bottom = top - el.media_depth.meters
    model.solids.append(ResolvedSolid(
        uid=f"{el.uid}-00", tag=el.tag, storey=storey, category="rain_garden_media",
        outline=ring, z0_m=bottom, z1_m=top, material=_MEDIA))
    if el.stone_depth is not None and el.stone_depth.meters > 0.0:
        model.solids.append(ResolvedSolid(
            uid=f"{el.uid}-01", tag=f"{el.tag}-STONE", storey=storey,
            category="rain_garden_stone", outline=ring,
            z0_m=bottom - el.stone_depth.meters, z1_m=bottom, material=_AGGREGATE))
    return []


def _resolve_leader_extension(model: ResolvedModel, el: Downspout, storey: str) -> None:
    """One swept buried pipe on its fall, the riser to the leader's foot and its adapter."""
    ext = el.extension
    assert ext is not None
    # A downspout belongs to its roof storey, but the buried run belongs with the
    # foundation-level site work so the level filter does not hide it with the roof.
    extension_storey = _lowest_building_storey(model, storey)
    path = [point.xy_m for point in ext.path]
    if len(path) < 2:
        return
    if ext.diameter is None:
        _resolve_surface_extension(model, el, storey, path)
        return
    diameter = ext.diameter.meters
    inverts = _segment_inverts(path, ext.inlet_invert.meters, ext.outlet_invert.meters)
    # The authored elevations are pipe inverts. Sweeps are centred, so lift each vertex
    # by the radius; intermediate authored bends keep their distance-weighted fall.
    sweep_path = list(clean_path([
        (x, y, invert + diameter / 2.0)
        for (x, y), invert in zip(path, inverts, strict=True)
    ]))
    x, y = path[0]
    top = el.bottom_elevation.meters
    riser_foot = ext.inlet_invert.meters
    if len(sweep_path) >= 2:
        # A pipe joining under this foot lands on a square corner; an elbow would leave it.
        swept = (sweep_path if _joined_at(model, el, path[0], diameter)
                 else foot_elbow(sweep_path, diameter))
        if swept[0][2] < top:
            sweep_path, riser_foot = swept, swept[0][2]
        sweep = SolidSweep(path=sweep_path,
                           profile=round_profile(diameter / 2.0, PIPE_FACETS))
        z0, z1 = sweep_z_extent(sweep)
        model.solids.append(ResolvedSolid(
            uid=f"{el.uid}-EXT", tag=f"{el.tag}-EXT", storey=extension_storey,
            category="leader_extension", outline=sweep_plan_silhouette(sweep),
            z0_m=z0, z1_m=z1, material=ext.material, sweep=sweep))
    if top <= riser_foot:
        return
    adapter, riser_top = leader_adapter(x, y, top, el.half_extents_m(), diameter)
    model.solids.append(ResolvedSolid(
        uid=f"{el.uid}-RS", tag=f"{el.tag}-EXT-RISER", storey=extension_storey,
        category="leader_extension",
        outline=circle_outline((x, y), diameter / 2.0, PIPE_FACETS),
        z0_m=riser_foot, z1_m=max(riser_top, riser_foot), material=ext.material))
    model.solids.append(flashing_solid(
        uid=f"{el.uid}-AD", tag=f"{el.tag}-EXT-ADAPTER", storey=extension_storey,
        category="leader_extension", material=ext.material, host_ref=el.tag, mesh=adapter))


def _joined_at(model: ResolvedModel, el: Downspout, point: tuple[float, float],
               reach: float) -> bool:
    """Whether another leader's buried pipe ends at ``point``."""
    return any(isinstance(other, Downspout) and other.tag != el.tag
               and other.extension is not None and other.extension.path
               and math.dist(other.extension.path[-1].xy_m, point) <= reach
               for other in model.plan.all_elements())


def _resolve_surface_extension(model: ResolvedModel, el: Downspout, storey: str,
                               path: list[tuple[float, float]]) -> None:
    """The leader's own section turned out through a 45-degree foot and laid on grade.

    It stays on the leader's storey: it is above ground and comes off with the leader.
    """
    ext = el.extension
    assert ext is not None
    (x0, y0), (x1, y1) = path[:2]
    first = math.dist(path[0], path[1])
    if first <= 0.0:
        return
    ux, uy = (x1 - x0) / first, (y1 - y0) / first
    profile = leader_profile(el, (ux, uy))
    half = max(v for _u, v in profile)
    inverts = _segment_inverts(path, ext.inlet_invert.meters, ext.outlet_invert.meters)
    level = [(x, y, invert + half) for (x, y), invert in zip(path, inverts, strict=True)]
    # The foot's two half-turns, one section deep, inside the drop above the invert.
    turn = min(2.0 * half, first / 2.0,
               max(el.bottom_elevation.meters - level[0][2], 0.0))
    t = turn / first
    heel = (x0 + ux * turn, y0 + uy * turn, level[0][2] + (level[1][2] - level[0][2]) * t)
    points = clean_path([(x0, y0, el.bottom_elevation.meters),
                         (x0, y0, level[0][2] + turn), heel, *level[1:]])
    sweep = SolidSweep(path=points, profile=profile, vertical_up=carried_up(points))
    z0, z1 = sweep_z_extent(sweep)
    model.solids.append(ResolvedSolid(
        uid=f"{el.uid}-EXT", tag=f"{el.tag}-EXT", storey=storey,
        category="leader_extension", outline=sweep_plan_silhouette(sweep),
        z0_m=z0, z1_m=z1, material=ext.material, sweep=sweep))


def _lowest_building_storey(model: ResolvedModel, storey: str) -> str:
    """Place below-grade work on the lowest storey of its owning building."""
    candidates = model.plan.storeys_of(model.plan.building_of(storey))
    if not candidates:
        return storey
    return min(candidates, key=lambda candidate: candidate.elevation.meters).tag


def _resolve_french_drain(model: ResolvedModel, el: FrenchDrain,
                          storey: str) -> list[Finding]:
    """Resolve the stone and round tile continuously along the authored fall."""
    path = [point.xy_m for point in el.path]
    if len(path) < 2:
        return [element_error("integrity.french_drain_path",
                              f"french drain {el.tag} needs at least two path points",
                              el.tag)]
    inverts = _segment_inverts(
        path, el.invert.meters,
        el.end_invert.meters if el.end_invert is not None else None)
    model.solids.extend(french_drain_solids(el, storey, path, inverts))
    return []


def _segment_inverts(path, start_m: float, end_m: float | None) -> list[float]:
    """The trench floor at every vertex, interpolated by plan distance along the run.

    By DISTANCE and not by vertex count, because a run whose legs are 2 ft and 40 ft does
    not lose half its fall in the first two feet. ``None`` at the far end is a level run and
    returns the start invert throughout.
    """
    if end_m is None or len(path) < 2:
        return [start_m] * len(path)
    spans = [math.dist(a, b) for a, b in zip(path[:-1], path[1:], strict=True)]
    total = sum(spans)
    if total <= 0.0:
        return [start_m] * len(path)
    run = 0.0
    out = [start_m]
    for span in spans:
        run += span
        out.append(start_m + (end_m - start_m) * run / total)
    return out


def _resolve_drywell(model: ResolvedModel, el: Drywell, storey: str) -> list[Finding]:
    radius = el.diameter.meters / 2.0
    depth = el.depth.meters
    if radius <= 0.0 or depth <= 0.0:
        return [element_error("integrity.drywell_dimensions",
                              f"drywell {el.tag} needs a positive diameter and depth",
                              el.tag)]
    z1 = _drywell_top_m(model, el, storey)
    model.solids.append(ResolvedSolid(
        uid=f"{el.uid}-00", tag=el.tag, storey=storey, category="drywell",
        outline=circle_outline(el.position.xy_m, radius, _DRYWELL_FACETS),
        z0_m=z1 - depth, z1_m=z1, material=_AGGREGATE,
    ))
    return []


def _drywell_top_m(model: ResolvedModel, el: Drywell, storey: str) -> float:
    """Top of stone: authored, else site grade, else the storey datum.

    Grade before the datum because a soakaway is dug from the ground. A well outside the
    garage recorded on the basement storey would otherwise begin at the basement floor and
    be drawn hanging in the excavation.
    """
    if el.top_elevation is not None:
        return el.top_elevation.meters
    grade = model.plan.project.site.grade
    if grade is not None:
        return grade.meters
    storey_def = model.plan.storey(storey)
    return storey_def.elevation.meters if storey_def is not None else 0.0
