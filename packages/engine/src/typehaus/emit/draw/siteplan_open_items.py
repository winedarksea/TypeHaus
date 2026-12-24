"""What C-101 leaves open: the survey, the lot's own facts, the street and where water goes."""

from __future__ import annotations

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw.issue_status import SURVEY
from typehaus.emit.draw.open_items import PROJECT_DATA, OpenItem, house_address
from typehaus.emit.draw.schedules.component_words import join_words
from typehaus.emit.draw.site_metrics import OPEN_ROOF, buildings, lot_area_ft2
from typehaus.emit.draw.siteplan_beds import drop_items
from typehaus.emit.draw.siteplan_facts import DRIVE, lot_edge, unnamed
from typehaus.model.project import Site
from typehaus.resolve.model import ResolvedModel

LIMITS = "site.zoning_limits"
UNSTATED = "Limit not stated"      #: ``coverage_table``'s own words
LIMITED = ("BUILDING COVERAGE", "BUILDING HEIGHT")   #: what every district limits
#: What takes a buried downspout drain's water into the ground or off the lot.
_RECEIVERS = frozenset({"drywell", "french_drain", "rain_garden_media", "rain_garden_stone",
                        "drain_column", "area_drain"})
_REACH_M = 0.3


def site_open_items(model: ResolvedModel) -> list[OpenItem]:
    project, items = model.plan.project, []
    site = project.site
    if site.parcel_basis != "survey":
        items.append(OpenItem("Certified survey of the lot: lot lines, existing grades and "
                              "contours, trees, public sidewalk and curb, and top of block "
                              "elevation.", "Land surveyor", key=SURVEY))
    if lacking := [words for words, value in (
            ("address", house_address(model)),
            ("parcel number", site.pin), ("legal description", site.legal_description),
            ("lot area", lot_area_ft2(site)), ("zoning district", site.zoning_district),
            ("owner", getattr(project, "owner", None)),
            ("who prepared the drawings", getattr(project, "preparer", None))) if not value]:
        items.append(OpenItem(f"Project data not stated: {', '.join(lacking)}.", "Owner",
                              key=PROJECT_DATA))
    if not site.streets or any(unnamed(s.name) for s in site.streets):
        items.append(OpenItem("Street: its name is not stated.", "Owner"))
    if _drives(model, site):
        items.append(OpenItem("Curb cut: width and location.", "City public works"))
    if garage_in_front(model, site):
        items.append(OpenItem("The garage is nearer the street than the house. Confirm "
                              "with the zoning office that this is allowed.",
                              "Owner and zoning office"))
    if site.utilities:
        kinds = list(dict.fromkeys(line.kind.value for line in site.utilities))
        items.append(OpenItem(f"{join_words(kinds).capitalize()} from the street: "
                              f"{'its size is' if len(kinds) == 1 else 'their sizes are'} not "
                              "stated.", "Plumber, electrician and city public works"))
    if lacking := unstated_limits(model, site):
        items.append(OpenItem(f"Zoning limit not stated: {join_words(lacking)}. The zoning office "
                              "must confirm that the plan is within it.",
                              "Owner and zoning office", key=LIMITS))
    items += [OpenItem(f"{words.capitalize()} is over the district's limit.",
                       "Designer and zoning office") for words in exceeded_limits(model, site)]
    if not site.erosion_controls:
        items.append(OpenItem("Erosion control: the silt fence, rock entrance and inlet "
                              "protection are not drawn.", "Designer"))
    items += drop_items(model)
    if loose := _on_the_lawn(model):
        items.append(OpenItem(f"Downspout drains: {loose} {'ends' if loose == 1 else 'end'} on the "
                              "lawn. Show where the water goes from there.", "Designer"))
    return items


def unstated_limits(model: ResolvedModel, site: Site) -> list[str]:
    """What C-101 measures against no limit, in the table's own words."""
    from typehaus.emit.draw.site_metrics import ZONING_LIMITS, coverage_table

    known = site.zoning_district in ZONING_LIMITS
    return [row[0].lower() for row in coverage_table(model, site)
            if row[2] == UNSTATED or not known and row[0] in LIMITED]


def exceeded_limits(model: ResolvedModel, site: Site) -> list[str]:
    from typehaus.emit.draw.site_metrics import OVER_LIMIT, coverage_table

    return [row[0].lower() for row in coverage_table(model, site) if row[2].endswith(OVER_LIMIT)]


def _drives(model: ResolvedModel, site: Site) -> bool:
    from typehaus.emit.draw.siteplan_frame import ring_in
    from typehaus.emit.draw.siteplan_sheet import paved_word
    from typehaus.resolve.assembly_material import is_flatwork
    from typehaus.resolve.solid_categories import is_pour_slab

    return any(s.kind == "driveway" for s in site.impervious_surfaces) or any(
        paved_word(ring_in(s.outline), site, True, 1) == DRIVE for s in model.solids
        if is_pour_slab(s.category) and len(s.outline) >= 3 and is_flatwork(model.plan, s))


def garage_in_front(model: ResolvedModel, site: Site) -> bool:
    """Whether a garage stands nearer a street's lot line than every part of the house."""
    if len(site.parcel) < 3:
        return False
    garages = [Polygon(r.axis_face) for r in model.rooms
               if r.occupancy == "garage" and len(r.axis_face) >= 3]
    houses = [b.footprint for b in buildings(model) if b.label != OPEN_ROOF
              and "DETACHED" not in b.label]
    for street in site.streets:
        a, b, _side = lot_edge(site, street.edge)
        line = LineString([a, b])
        near = min((g.distance(line) for g in garages), default=None)
        home = min((_house_part(h, garages).distance(line) for h in houses), default=None)
        if near is not None and home is not None and near < home - _REACH_M:
            return True
    return False


def _house_part(footprint, garages):
    """A building's footprint less the garages in it."""
    from typehaus.resolve.overlay import difference, union_all

    rest = difference(footprint, union_all([g.buffer(_REACH_M) for g in garages]))
    return footprint if rest.is_empty else rest


def _on_the_lawn(model: ResolvedModel) -> int:
    """How many downspout drains, their pieces joined, end at nothing that takes their water."""
    from typehaus.emit.draw.floor_sheet.canvas import polygons
    from typehaus.resolve.overlay import union_all

    shapes = [(s.category, Polygon(s.outline)) for s in model.solids if len(s.outline) >= 3]
    takes = [shape for category, shape in shapes if category in _RECEIVERS]
    runs = [shape.buffer(_REACH_M / 2.0) for category, shape in shapes
            if category == "leader_extension"]
    return sum(all(run.distance(end) > _REACH_M / 2.0 for end in takes)
               for run in polygons(union_all(runs))) if runs else 0
