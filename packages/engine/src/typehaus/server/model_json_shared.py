"""The primitives every model.json domain serializer shares.

A provenance badge, a framed member, a wall layer, a finding, an enum — the five shapes
that recur across walls, roofs, floors, stairs and the catalog. They live here rather than
in any one domain module because the payload's whole value is that a member serialized for
a wall and a member serialized for a stair are byte-for-byte the same shape: the 3D panel
picks them with one reader. A second copy of :func:`_member_json` would be a second
contract.
"""

from __future__ import annotations

from typing import Any

from typehaus.emit.trade_rules import layer_trade
from typehaus.findings import Finding
from typehaus.resolve.coatings import coating_skin_ring
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember
from typehaus.server.model_json_mesh import mesh_json
from typehaus.source.provenance import Provenance
from typehaus.takeoff.labels import EMPTY_LABELS, lumber_label


def _provenance(prov: Provenance | None, tag: str) -> dict[str, Any] | None:
    if prov is None:
        return None
    loc = prov.location(tag)
    if loc is None:
        return None
    # editable=False marks runtime-captured (params-generated) authorship: the badge is
    # a read-only "defined here" pointer, never a writeback destination.
    return {"file": loc.file, "line": loc.line, "editable": prov.is_editable(tag)}


def _surface_mesh_json(mesh) -> dict[str, Any]:
    return mesh_json(mesh.positions, mesh.triangles, mesh.normals)


def _member_json(m: FramedMember) -> dict[str, Any]:
    """The one member serialization every trade (walls/roofs/floors/stairs) shares.

    The UI never parses ``profile`` strings — this is the only place that calls
    :func:`cross_section`, so every consumer gets ``shape``/``width_m``/``depth_m``
    (and i-joist flange/web dims) pre-resolved.

    ``key`` is the member's identity: unique within its parent (wall/roof/floor/stair), so
    ``<parent uid>/<key>`` names one member stably across rebuilds. The 3D panel's per-member
    picking addresses studs that way rather than by draw-call index, which would shift the
    moment the framer re-lays a wall. ``length_m`` is the resolver's own run length — a raked
    rafter's true sloped length, which p0/p1 alone cannot give the client.
    """
    section = cross_section(m.profile)
    return {
        **({"surface_mesh": _surface_mesh_json(m.surface_mesh)}
           if m.surface_mesh is not None else {}),
        **({"under_skin": True} if m.under_skin else {}),
        "key": m.child_key, "category": m.category, "profile": m.profile,
        # Who the member *belongs* to, which is not always the container it is serialized
        # under: a wall→roof closure band is resolved by the roof but is the wall's own skin
        # carried past the top plate (``roof_edge.py``), and it carries the wall's uid here.
        # Consumers group and select by this, so a gable-end closure cannot be filed under
        # the roof toggle away from the wall it finishes.
        "parent_uid": m.parent_uid,
        "p0": list(m.p0), "p1": list(m.p1), "z0_m": m.z0_m, "z1_m": m.z1_m,
        "length_m": m.length_m,
        "z0_end_m": m.z0_end_m, "z1_end_m": m.z1_end_m,
        "plan_outline": [list(point) for point in m.plan_outline] if m.plan_outline else None,
        "riser_line": [list(point) for point in m.riser_line] if m.riser_line else None,
        "nosing_line": [list(point) for point in m.nosing_line] if m.nosing_line else None,
        "stock_profile": m.stock_profile,
        "start_connection": m.start_connection,
        # The birdsmouth, when this member has one, so the viewer can draw the notch rather
        # than a bounding box across the plate it bears on.
        "seat": ({"plate_top_z_m": m.seat.plate_top_z_m, "heel": list(m.seat.heel),
                  "seat_run_m": m.seat.seat_run_m, "bearing_run_m": m.seat.bearing_run_m}
                 if m.seat is not None else None),
        # A formed section (the pitched drip edge): a ring in the run's (left-normal, up)
        # frame from the axis at ``z0_m``, which the viewer sweeps exactly as the engine does.
        "section_ring": ([list(point) for point in m.section_ring]
                         if m.section_ring is not None else None),
        "elevation_profile": ([list(point) for point in m.elevation_profile]
                              if m.elevation_profile is not None else None),
        "cut_length_m": m.cut_length_m,
        # The truss inside a ``roof_truss`` member's envelope — the raised heel, the eave
        # tails, and whether it is a studded gable end. Null on every other member; the
        # viewer draws chords and webs from it, which no model here resolves.
        "truss": ({"heel_m": m.truss.heel_m, "tail_lo_m": m.truss.tail_lo_m,
                   "tail_hi_m": m.truss.tail_hi_m, "gable": m.truss.gable}
                  if m.truss is not None else None),
        # An open-web floor truss's derived web layout (``resolve/open_web.OpenWebShape``):
        # OSB TrimEnd blocks, chase posts and Warren diagonals as run-from-p0 / height-above-
        # bottom sticks, which the viewer draws instead of any convention of its own.
        "web": ({"stock_m": m.web.stock_m, "trim_lo_m": m.web.trim_lo_m,
                 "trim_hi_m": m.web.trim_hi_m, "chase_run_m": m.web.chase_run_m,
                 "sticks": [[stick.kind, stick.run0_m, stick.z0_m, stick.run1_m, stick.z1_m]
                            for stick in m.web.sticks]}
                if m.web is not None else None),
        "shape": section.shape, "width_m": section.width_m, "depth_m": section.depth_m,
        "flange_width_m": section.flange_width_m,
        "flange_thickness_m": section.flange_thickness_m,
        "web_thickness_m": section.web_thickness_m, "plies": section.plies,
        "orient": list(m.orient) if m.orient is not None else None,
        # A taper's own plan width, when the vertical extent cannot classify it (a drainage
        # wedge is neither flat-laid nor on edge); null leaves the viewer on the same
        # flat-vs-on-edge rule resolve/geometry_members.py uses.
        "plan_width_m": m.plan_width_m,
        "connection": m.connection,
        "material": m.material,
        # What the yard is asked for, worded as the cut list words it (an LSL rim board, a
        # TJI, SPF): the inspector shows this rather than guessing at a bare profile.
        "stock": lumber_label(m.profile, m.material, EMPTY_LABELS) if m.profile else None,
        # Explicit visibility trade override (fascia is trim *and* framing); ``None`` leaves
        # the consumer on its category-derived default.
        "trade": m.trade,
        # Sticks of one physical part (a drip edge's legs) select and inspect as one.
        "group": m.group,
    }


def _layer_json(layer, scope: str = "wall", wall=None) -> dict[str, Any]:
    """One resolved layer, including its band when it has one.

    ``z0_m``/``z1_m`` are ``Layer.extent`` resolved to absolute elevations — null on the
    full-height layers that are almost all of them. The viewer needs them for the same
    reason the glTF emitter and the takeoff do: a banded layer covers part of the wall,
    and drawing it full height puts a protection panel over nine feet of buried foam, or
    stacks three brick colours on top of each other in one place.

    A coating's zero-width ring is served as its display skin (``coating_skin_ring``), so
    the viewer extrudes it like any layer.
    """
    polygon = (coating_skin_ring(wall, layer) if layer.coating and wall is not None
               else layer.polygon)
    plane = getattr(layer, "bottom_plane", None)
    return {**({"surface_mesh": _surface_mesh_json(layer.surface_mesh)}
               if layer.surface_mesh is not None else {}),
            # A finish on a falling pour: its foot rides this plane (resolve/layer_seat.py).
            **({"bottom_plane": {"origin": list(plane.origin),
                                 "lift_at_origin_m": plane.lift_at_origin_m,
                                 "gradient": list(plane.gradient)}}
               if plane is not None else {}),
            "name": layer.name, "material": layer.material_ref, "function": layer.function,
            "thickness_m": layer.thickness_m, "polygon": [list(point) for point in polygon],
            "coating": layer.coating,
            "control": sorted(layer.control),
            "view_trade": layer.view_trade,
            "is_cavity": layer.is_cavity, "cavity_host": layer.cavity_host,
            "z0_m": layer.z0_m, "z1_m": layer.z1_m,
            "board_run": layer.board_run,
            # True when the band is really sticks at a spacing (the layer carries a
            # ``FramingSpec`` and the members are in this wall's `members`). The 3-D viewer
            # skips the furring and stud bands it draws as members.
            "framed": layer.framed,
            # The trade this band belongs to; the viewer derives visibility from it.
            "trades": [layer_trade(layer.function, scope, layer.material_ref)]}


def _findings_json(findings: list[Finding] | None) -> list[dict[str, Any]]:
    return [f.model_dump(mode="json") for f in (findings or [])]


def _enum_value(value: Any) -> Any:
    return value.value if hasattr(value, "value") else value
