"""The model.json document itself: its header, its assembly order, and its writers.

Every other ``model_json_*`` module answers "how is one domain serialized"; this one
answers "what is a model.json". It owns the envelope fields (revision, content hash, units),
the project/site preamble, the building-science rollup, and — the load-bearing part — the
*order* the domain fragments are spread in, which is the wire contract
``ui/src/model/types.ts`` is checked against.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

from typehaus.checks.registry import Preferences
from typehaus.emit.trade_rules import CANVAS_DOMAIN_TRADE
from typehaus.findings import Finding
from typehaus.model.canvas import canvas_object_types, resolved_canvas_objects
from typehaus.resolve import site_earth
from typehaus.resolve.geometry_countertops import slab_hosts
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_level import roof_level_uids
from typehaus.resolve.site_surface import earth_sheet_mesh
from typehaus.server.model_json_catalog import catalog_json, placed_type_tags
from typehaus.server.model_json_fabric import framing_json, shell_json, wall_graph_json
from typehaus.server.model_json_mesh import mesh_json
from typehaus.server.model_json_placeables import placeables_json
from typehaus.server.model_json_rebar import rebar_summary_json
from typehaus.server.model_json_shared import _findings_json, _provenance
from typehaus.server.model_json_spaces import spaces_json
from typehaus.server.model_json_systems import systems_json
from typehaus.source.provenance import Provenance

if TYPE_CHECKING:
    from typehaus.diff.variants import VariantSpec


def _document_header(
    model: ResolvedModel,
    *,
    revision: str,
    content_hash: str,
    provenance: Provenance | None,
    findings: list[Finding] | None,
    preferences: Preferences | None,
    types: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """The payload preamble: revision/hash/units plus the project, site and storey frame."""
    terminal_meshes = {obj.uid: mesh_json(obj.body_mesh.positions, obj.body_mesh.triangles)
                       for obj in model.canvas_objects if obj.body_mesh is not None}
    return {
        # revision is the PATCH /plan precondition (#30); UI echoes it back on every op.
        "revision": revision,
        # Stable across server restarts unlike `revision` (a fresh uuid per process) — the
        # signal `npm run shots` needs to tell "the house changed" from "the server restarted".
        "contentHash": content_hash,
        "units": "imperial",
        # ``countertop_ref``: the slab drawn over this host (``countertops``), so the viewer
        # skips the symbol's grey counter. Bases without explicit slab holes keep theirs.
        "canvas_objects": [
            {**item, "trades": [CANVAS_DOMAIN_TRADE.get(str(item.get("domain")), "furniture")],
             "countertop_ref": hosted.get(str(item.get("tag"))),
             "body_mesh": terminal_meshes.get(str(item.get("uid")))}
            for hosted in (slab_hosts(model),)
            for item in resolved_canvas_objects(
                model, lambda tag: _provenance(provenance, tag), types)
        ],
        "findings": _findings_json(findings),
        "project": {
            "name": model.plan.project.name,
            "uuid": str(model.plan.project.project_uuid),
            "active_code_profile": model.plan.project.active_code_profile,
            "default_view_pan": list(model.plan.project.default_view_pan),
        },
        "site": {
            "lat": model.plan.project.site.lat,
            "lon": model.plan.project.site.lon,
            "true_north_deg": model.plan.project.site.true_north.degrees,
            "grade_m": (model.plan.project.site.grade.meters
                        if model.plan.project.site.grade is not None else None),
            "parcel": [list(point.xy_m) for point in model.plan.project.site.parcel],
            # Holes the site earth sheet must carry: one merged ring per excavated
            # footprint (house, garage, sunken garden). Derived once in
            # resolve/site_earth.py so the viewer, the IFC lot slab, and any future earth
            # emitter cut the same rings instead of each re-deriving them from rooms —
            # room-derived cuts can only ever see one storey of one structure.
            "earth_voids": [[list(point) for point in ring]
                            for ring in site_earth.earth_plane_void_rings(model)],
            # The sheet draped on the grade stations; null where the site is flat, and the
            # viewer then cuts a plane at grade_m by earth_voids.
            "earth_mesh": (None if (sheet := earth_sheet_mesh(model)) is None
                           else mesh_json(sheet.positions, sheet.triangles)),
            "spot_elevations": [
                {"position": list(spot.position.xy_m), "elevation_m": spot.elevation.meters,
                 "kind": spot.kind}
                for spot in model.plan.project.site.spot_elevations
            ],
        },
        "underlays": [
            {"path": item.path, "storey": item.storey, "origin_x_m": item.origin_x_m,
             "origin_y_m": item.origin_y_m, "width_m": item.width_m, "height_m": item.height_m,
             "rotation_deg": item.rotation_deg, "opacity": item.opacity,
             # Encode '../' rather than letting the browser normalize a reference path before
             # it reaches the deliberately sandboxed /underlay route.
             "url": "/underlay/" + quote(item.path, safe="")}
            for item in (preferences.underlays if preferences is not None else ())
        ],
        # Ordered by (building, elevation) rather than elevation alone: five structures now
        # hold a level at 0'-0", and a flat elevation sort interleaves them arbitrarily.
        "buildings": [
            {"tag": b.tag, "name": b.name, "kind": b.kind}
            for b in model.plan.buildings()
        ],
        # The LEVELS are what a reader picks between: one datum, every storey standing on it.
        # Derived here rather than in the UI because choosing a level's primary tag has a rule
        # (the dwelling's storey wins) that would drift the moment it were written twice.
        "levels": [
            {"key": primary.tag, "elevation_m": primary.elevation.meters,
             "storeys": [s.tag for s in here]}
            for primary, here in model.plan.levels()
        ],
        # The uids the 3D "Roof" level hides, whatever storey each is filed on.
        "roof_level": list(roof_level_uids(model)),
        "storeys": [
            {"tag": s.tag, "elevation_m": s.elevation.meters,
             "ceiling_m": s.default_ceiling_height.meters,
             "building": model.plan.building_of(s.tag)}
            for s in sorted(model.plan.storeys,
                            key=lambda x: (model.plan.building_order(
                                model.plan.building_of(x.tag)), x.elevation.meters))
        ],
    }


def _building_science(
    model: ResolvedModel, preferences: Preferences | None
) -> dict[str, Any] | None:
    """The three advisory physics reports, or None when no preferences are loaded.

    Gated on ``preferences`` because every one of them needs an authored envelope target or
    setpoint; without those the honest payload is absence, not a report over defaults.
    """
    if preferences is None:
        return None
    from typehaus.checks.building_science.condensation import (
        assess_surface,
        conditioned_envelope_surfaces,
    )
    from typehaus.checks.building_science.wwr import analyze_wwr
    from typehaus.checks.registry import CheckContext
    from typehaus.checks.run import resolve_profile
    from typehaus.energy import estimate_block_load

    ctx = CheckContext(plan=model.plan, model=model, preferences=preferences,
                       profile=resolve_profile(preferences))
    # The CHECK's verdict per assembly — gate, R806.5 deferral, screen — so the card can
    # never badge a risk the check graded a pass. Keyed by tag: the house-wide surface when
    # the tag has one, else the first humid room's (an assembly only ever built round a
    # plant room is graded at that room's RH, and the card says so via ``surface``).
    surfaces = conditioned_envelope_surfaces(ctx)
    by_tag: dict[str, Any] = {}
    for surface in sorted(surfaces, key=lambda item: item.room_tag is not None):
        by_tag.setdefault(surface.assembly_tag, surface)
    return {
        "wwr": [item.as_dict() for item in analyze_wwr(model)],
        "energy": estimate_block_load(model, preferences).as_dict(),
        "condensation": [
            {**assess_surface(ctx, surface).as_dict(), "assembly": surface.assembly_tag,
             "surface": surface.label}
            for surface in (by_tag[tag] for tag in dict.fromkeys(
                item.assembly_tag for item in surfaces))
        ],
    }


def model_to_dict(
    model: ResolvedModel,
    *,
    revision: str = "",
    content_hash: str = "",
    provenance: Provenance | None = None,
    findings: list[Finding] | None = None,
    preferences: Preferences | None = None,
    variants: Sequence[VariantSpec] | None = None,
) -> dict[str, Any]:
    """The whole UI contract, composed from the per-domain serializers.

    The spread order below *is* the emitted key order. Fragments are spread at the points
    the monolith emitted them, so re-splitting a domain later cannot silently reorder the
    payload out from under ``test_every_payload_key_has_a_ui_type``.
    """
    # Symbol tessellation is most of the payload's cost: build the types once, with parts
    # only for placed ones, and give the catalog (which pops keys) its own item copies.
    types = canvas_object_types(model.plan, parts_for=placed_type_tags(model))
    return {
        **_document_header(
            model, revision=revision, content_hash=content_hash, provenance=provenance,
            findings=findings, preferences=preferences, types=types,
        ),
        **wall_graph_json(model, provenance),
        **placeables_json(model, provenance),
        **shell_json(model, provenance),
        **systems_json(model, provenance, preferences),
        **framing_json(model, provenance),
        **rebar_summary_json(model, provenance),
        **spaces_json(model, provenance),
        "building_science": _building_science(model, preferences),
        **catalog_json(model, provenance, variants, [dict(item) for item in types]),
    }


def preview_to_dict(model: ResolvedModel) -> dict[str, Any]:
    """A minimal geometry payload for a live drag preview (→ Phase 4): just wall axes,
    opening placements, and room outlines — no layers/members/checks/catalog, so the
    reduced-resolve win isn't spent again re-serializing fields a ghost overlay never
    draws. Not the model.json contract; a preview client discards this once the drag ends
    and the next ``GET /model`` (post the real ``PATCH /plan``) lands."""
    return {
        "walls": [
            {"tag": w.tag, "storey": w.storey, "axis": [list(w.axis[0]), list(w.axis[1])]}
            for w in sorted(model.walls, key=lambda x: x.uid)
        ],
        "openings": [
            {"tag": o.tag, "host": o.host_wall, "kind": o.kind, "is_door": o.is_door,
             "width_m": o.width_m, "center_along_m": o.center_along_m}
            for o in model.openings
        ],
        "rooms": [
            {"tag": r.tag, "storey": r.storey, "area_m2": r.area_m2,
             "clear_face": [list(p) for p in r.clear_face],
             "axis_face": [list(p) for p in r.axis_face]}
            for r in model.rooms
        ],
    }


def write_model_json(
    model: ResolvedModel,
    path: Path,
    *,
    revision: str = "",
    content_hash: str = "",
    provenance: Provenance | None = None,
    findings: list[Finding] | None = None,
    preferences: Preferences | None = None,
    variants: Sequence[VariantSpec] | None = None,
) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = model_to_dict(
        model, revision=revision, content_hash=content_hash, provenance=provenance,
        findings=findings, preferences=preferences, variants=variants,
    )
    # sort_keys for byte-determinism (→ 02 §Determinism).
    path.write_text(json.dumps(payload, indent=2, sort_keys=True))
    return path
