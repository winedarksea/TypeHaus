"""What an exterior elevation can see: the geometry IR grouped into the objects it draws."""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.emit.draw.elevation_project import Candidate, ElevationView, solid_vertices
from typehaus.emit.draw.elevation_roof_edge import roof_edge_parts
from typehaus.resolve import overlay
from typehaus.resolve.geometry_ir import ElementGeometry
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_intersection import dormers
from typehaus.resolve.roof_planes import is_cut
from typehaus.resolve.solid_categories import SOLID_CATEGORIES

#: IR element kind -> drawing family (the registry's ``elevation_family``). A kind absent
#: from this table is not drawn, and every
#: absence is a decision: framing (7,469 solids in the reference house) is behind cladding,
#: decking or a ceiling everywhere it exists; plumbing, HVAC, conduit, drain tile and pipe
#: sleeves are buried or interior; ``ceiling`` and ``earth`` are the insides of surfaces this
#: view looks at from outside. Seam clamps and panel straps are excluded for a different
#: reason — they are real and they are visible, but at 1/4"=1'-0" a 3" clip is a dot, and
#: eighty-two dots along an eave read as dirt on the sheet rather than as hardware.
_KIND_FAMILY = {row.name: row.elevation_family for row in SOLID_CATEGORIES.values()
                if row.elevation_family is not None}

#: An opening's own parts split three ways: the glass reads as glass, and everything else —
#: frame, mullion, stile, track, leaf, exterior casing — reads as the product's linework,
#: which is a door's line for a door and a sash's for a window.
_GLASS_PART_KEYS = frozenset({"glass", "lite"})


#: Depth bucket a drawing group is keyed on, in addition to its owner and family. A *run* —
#: a radon vent, a drain, a raceway — reaches the IR as dozens of small elements sharing one
#: parent uid, and grouping the whole run by uid alone sorts every piece of it at the depth of
#: whichever piece is nearest the eye. The radon riser's roof terminal stands proud of the
#: north wall, so the whole run, three storeys of it inside the house, was drawn in front of
#: the facade. Bucketing by depth splits the run back into the planes it actually occupies;
#: 12" is coarse enough that a railing's posts and infill panels stay one railing.
_DEPTH_BUCKET_M = 0.3048


def _base_uid(uid: str) -> str:
    """The owning element's uid: accessory geometry suffixes it (``…-00-back``, ``…::skin``)."""
    return uid.split("::skin", 1)[0].split("-", 1)[0]


def _element_near_depth(element: ElementGeometry, view: ElevationView) -> float:
    """The depth of the point of one IR element closest to the eye."""
    depths = [view.depth_of(x, y)
              for part in element.parts for solid in part.solids
              for x, y, _z in solid_vertices(solid)]
    return min(depths) if depths else float("inf")


def collect_candidates(model: ResolvedModel, view: ElevationView) -> list[Candidate]:
    """Group the geometry IR into the objects one elevation draws, with their depths.

    Grouping is per *element*, not per part: a wall's fourteen layers are one wall outline
    and a railing's two hundred balusters are one railing. That is both what a drawing wants
    and what makes the occlusion pass affordable — 600-odd candidates instead of 11,709
    solids, each culled or projected exactly once.
    """
    geometry = model.geometry
    if geometry is None or not geometry.elements:
        raise ValueError(
            "build_elevation needs the resolved geometry IR; this model was resolved "
            "without it (resolve_preview skips the geometry stage)")
    tags = _tag_index(model)
    doors = {opening.uid for opening in model.openings if opening.is_door}
    # A cut roof's pieces sort one by one: its eave stands in front of a dormer's wall and
    # its slope behind it (resolve/geometry_roofs._cut_band).
    cut_roofs = {roof.uid for roof in model.roofs if is_cut(roof)}
    candidates: dict[tuple[str, str, int], Candidate] = {}
    # (candidate key) -> the depth of the nearest *part* seen so far. A candidate's
    # ``material_ref`` is the material of whichever part stands closest to the eye, which is
    # exactly the definition of "the outermost visible layer" the cladding texture wants.
    outermost: dict[tuple[str, str, int], float] = {}
    roof_framing = {f"{roof.uid}::framing" for roof in model.roofs}
    for element in geometry.elements:
        if element.uid in roof_framing:
            _add_roof_edge(candidates, element, view)
            continue
        if element.kind not in _KIND_FAMILY and element.kind != "opening":
            continue
        near = _element_near_depth(element, view)
        if near == float("inf"):
            continue  # an element with parts but no solids (a preview stub)
        base = _base_uid(element.uid)
        if element.kind == "wall_skin":  # one outline with its wall: no seam at the plate
            near = _element_near_depth(geometry.by_uid(base), view)
        bucket = round(near / _DEPTH_BUCKET_M)
        for part in element.parts:
            family = _family_of(element.kind, part.key, base in doors)
            if family is None:
                continue
            if element.uid in cut_roofs:
                _absorb_pieces(candidates, outermost, element, part, family, base, tags, view)
                continue
            key = (base, family, bucket)
            candidate = candidates.get(key)
            if candidate is None:
                candidate = Candidate(key=key, uid=base, tag=tags.get(base, base),
                                      kind=element.kind, family=family, material_ref=None)
                candidates[key] = candidate
            part_depth = float("inf")
            top = float("-inf")
            for solid in part.solids:
                candidate.absorb(solid, view)
                vertices = solid_vertices(solid)
                part_depth = min(part_depth, min(view.depth_of(x, y) for x, y, _z in vertices))
                top = max(top, max(z for _x, _y, z in vertices))
            if element.kind == "roof":
                # A roof's outermost layer is its top one: by nearest vertex the deck, which
                # runs past the roofing at the eave, was called out as the skin (D2-104).
                part_depth = -top
            if part_depth < outermost.get(key, float("inf")):
                outermost[key] = part_depth
                candidate.material_ref = (part.catalog.material_ref
                                          if part.catalog is not None else None)
    drawn = [candidate for candidate in candidates.values() if candidate.solids]
    _clear_dormers(model, view, drawn)
    return drawn


def _clear_dormers(model: ResolvedModel, view: ElevationView, drawn: list[Candidate]) -> None:
    """A dormer on the slope this view faces stands in front of it, though the eave is nearer."""
    roofs = {roof.tag: roof for roof in model.roofs}
    uids = {wall.tag: wall.uid for wall in model.walls}
    for dormer in dormers(model.plan):
        host, roof = roofs.get(dormer.host_roof), roofs.get(dormer.roof)
        if host is None or roof is None or host.ridge_direction != view.u_axis:
            continue
        own = {roof.uid, *(uids.get(tag) for tag in (*dormer.front_wall, *dormer.cheek_walls))}
        stands = [c for c in drawn if c.uid in own]
        slope = [c for c in drawn if c.uid == host.uid]
        if not stands or not slope:
            continue
        ridge = (min(c.near_depth for c in slope) + max(c.far_depth for c in slope)) / 2.0
        if min(c.near_depth for c in stands) > ridge:
            continue
        whole = overlay.union_all([c.silhouette(view) for c in stands])
        # Its windows are holes in its wall, not in what hides the slope.
        shape = overlay.union_all([Polygon(part.exterior)
                                   for part in getattr(whole, "geoms", (whole,))])
        for candidate in slope:
            candidate.cleared = shape if candidate.cleared is None else overlay.union_all(
                [candidate.cleared, shape])


def _add_roof_edge(candidates, element, view) -> None:
    for index, (part, kind, family) in enumerate(roof_edge_parts(element)):
        candidate = Candidate(key=(f"{element.uid}/{index}", family, 0), uid=part.member_uid,
                              tag=part.catalog.name, kind=kind, family=family,
                              material_ref=part.catalog.material_ref)
        candidates[candidate.key] = candidate
        for solid in part.solids:
            candidate.absorb(solid, view)


def _absorb_pieces(candidates, outermost, element, part, family, base, tags, view) -> None:
    for solid in part.solids:
        vertices = solid_vertices(solid)
        bucket = round(min(view.depth_of(x, y) for x, y, _z in vertices) / _DEPTH_BUCKET_M)
        key = (base, family, bucket)
        candidate = candidates.get(key)
        if candidate is None:
            candidate = Candidate(key=key, uid=base, tag=tags.get(base, base),
                                  kind=element.kind, family=family, material_ref=None)
            candidates[key] = candidate
        candidate.absorb(solid, view)
        depth = -max(z for _x, _y, z in vertices)
        if depth < outermost.get(key, float("inf")):
            outermost[key] = depth
            candidate.material_ref = (part.catalog.material_ref
                                      if part.catalog is not None else None)


def _family_of(kind: str, part_key: str, is_door: bool) -> str | None:
    if kind == "opening":
        if part_key in _GLASS_PART_KEYS:
            return "glaz"
        return "door" if is_door else "sash"
    return _KIND_FAMILY.get(kind)


def _tag_index(model: ResolvedModel) -> dict[str, str]:
    """uid -> authored tag, over every resolved record that owns IR geometry."""
    index: dict[str, str] = {}
    for group in (model.walls, model.openings, model.solids, model.roofs, model.floors,
                  model.soffits, model.canvas_objects):
        for record in group:
            index[record.uid] = record.tag
    return index
