"""Coordinate catalog sections and evidence; clearance is not assembly certification."""

from dataclasses import replace

from typehaus.engineering.exterior_door_support import (
    cantilever_support_report,
    foam_bed_support_report,
)
from typehaus.resolve.exterior_door_catalog_layout import catalog_installation_layout
from typehaus.resolve.exterior_door_catalog_parts import catalog_sill_sections

_IN = 0.0254


def receiver_substrate_left(spec):
    """Sill body left over its underside (outline z 0, on the pan) under a receiver hole drilled
    to ``receiver_depth`` from the cap top at ``receiver_station`` (the outline's rear edge is
    x 0); negative, the drill breaks through."""
    from shapely.geometry import LineString, Polygon

    x = spec.receiver_station.meters
    cut = Polygon(spec.sill_outline_m).intersection(LineString(((x, -1.0), (x, 1.0))))
    return cut.bounds[3] - spec.receiver_depth.meters


def unsourced_parts(spec):
    """The bought parts this installation uses with no product or no source stated."""
    parts = (
        ("sill pan", spec.pan_product and spec.pan_source_url),
        ("approach board", spec.support_kind == "girt_bridge" or spec.approach_source_url),
        ("head flashing", not spec.stock_head_flashing or spec.head_source_url),
        ("end transition", not spec.independent_landing_flashing or spec.transition_source_url),
        ("bolt receiver", spec.receiver_source),
    )
    return tuple(name for name, stated in parts if not stated)


def add_catalog_installation(model, wall, opening, assembly, clad):
    placement = assembly.exterior_placement
    installation = placement.specification
    spec = installation.catalog_installation
    layout = catalog_installation_layout(model, wall, opening, assembly, clad)
    sections = catalog_sill_sections(spec, installation, placement, opening, layout)
    unknown, conflicts = (list(assembly.unknown), list(assembly.conflicts))
    foam_bed = spec.support_kind == "foam_bed"
    bridge = spec.support_kind == "girt_bridge"
    if bridge:
        from typehaus.resolve.exterior_door_bridge import bridge_installation

        support, bridge_sections, bridge_conflicts, bridge_unknown = bridge_installation(
            model, wall, opening, placement, layout, clad)
        sections = (*sections, *bridge_sections)
        conflicts.extend(bridge_conflicts)
        unknown.extend(bridge_unknown)
    else:
        support = (foam_bed_support_report(spec) if foam_bed
                   else cantilever_support_report(spec, layout.projection, layout.spacing))
    if not any(item.tag == spec.support_ref for item in (*model.walls, *model.floors)):
        conflicts.append(f"approach support reference {spec.support_ref} does not resolve")
    if support["member_status"] == "UNKNOWN":
        unknown.append("foam-bed tread: a profiled underside with no bearing plate or "
                       "authored contact area leaves its bearing on the foam ungraded")
    if support["member_status"] == "FAIL":
        conflicts.append("catalog approach support member exceeds strength or deflection limit")
    # A girt bridge's connection reports its own findings (resolve/girt_sill_connection.py).
    status = None if bridge else support["connection_status"]
    if status == "UNKNOWN":
        unknown.append(
            "approach root connection capacity/development is undocumented; "
            "member calculations do not verify the load path"
        )
    elif status == "FAIL":
        conflicts.append("approach support connection exceeds its documented capacity")
    if layout.end >= layout.outlet and not bridge:
        conflicts.append("catalog sill leaves no exterior approach")
    # A foam-bed tread lies ON its water sheet by design, with no bearers in its path.
    if (not foam_bed and not bridge
            and layout.approach_front - layout.thickness <= layout.pan_front + layout.membrane):
        conflicts.append("catalog approach blocks the membrane drainage path")
    # The receiver hole, from the cap top at its station: the sill body left under it.
    # Inside the outline's own accuracy it is in the body; only a gross break-through fails.
    receiver_left = receiver_substrate_left(spec)
    if receiver_left < -spec.outline_tolerance.meters:
        conflicts.append(
            f"bolt receiver drilling to {spec.receiver_depth.meters / _IN:g}\" breaks through the "
            f"sill body by {-receiver_left / _IN:.3f}\" "
            f"({spec.receiver_source or 'source not stated'})"
        )
    if missing := unsourced_parts(spec):
        unknown.append(f"no product or source is stated for the {', '.join(missing)}")
    report = _installation_report(assembly, placement, spec, layout, support)
    if layout.landing_gap is not None and layout.landing_gap <= spec.movement_horizontal.meters:
        conflicts.append("house/deck movement closes the approach gap")
    if spec.flashing_overlap.meters <= spec.movement_vertical.meters:
        conflicts.append("house/deck movement exhausts flashing overlap")
    if foam_bed:
        from typehaus.resolve.exterior_door_foam_bed import foam_bed_water_path

        water, water_conflicts, water_unknown, water_report = foam_bed_water_path(
            model, wall, opening, placement, layout)
        sections = (*sections, *water)
        conflicts.extend(water_conflicts)
        unknown.extend(water_unknown)
        report.update(water_report)
    elif not bridge:
        unknown.append("the approach board is an outer envelope; board/rib and cross-bearer "
                       "drainage detailing needs installed sections")
    unknown.extend(
        (
            "catalog outline does not establish installed sweep compression or hinge datum",
            # A foam-bed sheet is shingled under the pan, so no apron bond is claimed.
            "the pan's installed section and pan-to-sill sealant remain unconfirmed"
            if foam_bed else
            "the pan's installed section, compatible apron bond and pan-to-sill sealant "
            "remain unconfirmed",
        )
    )
    conflicts.extend(
        _opening_coordination_conflicts(model, opening, installation, spec, layout, report)
    )
    boards = tuple(
        replace(
            b,
            height_m=b.height_m + b.z_m - b.height_m / 2 - layout.seat,
            z_m=(b.z_m + b.height_m / 2 + layout.seat) / 2,
        )
        if "jamb" in b.name
        else b
        for b in placement.boards
    )
    placement = replace(
        placement,
        boards=boards,
        sections=tuple(sections),
        sill_design_status="CATALOG_DESIGN",
        threshold_crest_z_m=layout.crest,
        threshold_upper_z_m=layout.crest + spec.height_tolerance.meters,
        installation_report=report,
    )
    from typehaus.resolve.exterior_door_catalog_flashing import catalog_flashing_sections

    placement = replace(
        placement,
        sections=(
            *placement.sections,
            *catalog_flashing_sections(placement, opening, assembly, clad),
        ),
    )
    from typehaus.resolve.exterior_door_catalog_fit import (
        catalog_drainage_conflicts,
        catalog_section_clashes,
    )

    conflicts.extend(catalog_drainage_conflicts(placement))
    seat_conflicts, coordination = catalog_section_clashes(model, wall, opening, placement)
    unknown.extend(f"{clash}: cut or coordinate it in the field" for clash in coordination)
    report["seat_interference_status"] = "FAIL" if seat_conflicts else "PASS"
    report["seat_interference_conflicts"] = seat_conflicts
    conflicts.extend(seat_conflicts)
    if spec.stock_head_flashing:
        unknown.append("stock head flashing outline requires installed sections/bond evidence")
    if spec.independent_landing_flashing:
        unknown.append("silicone end-transition outlines require installed sections/bond evidence")
    return replace(
        assembly,
        exterior_placement=placement,
        unknown=tuple(unknown),
        conflicts=tuple(conflicts),
        leaf_bottom_z_m=layout.crest + 0.125 * _IN,
        jamb_bottom_z_m=layout.seat,
    )


def _installation_report(assembly, placement, spec, layout, support):
    sign = placement.outward_sign
    exterior = assembly.adjacent_floors[0 if sign < 0 else 1]
    interior = assembly.adjacent_floors[1 if sign < 0 else 0]
    floor_report = {}
    for name, floor in (("interior", interior), ("exterior", exterior)):
        floor_report[f"{name}_surface_z_m"] = floor.surface_m if floor else None
        floor_report[f"crest_above_{name}_in"] = (
            (layout.crest - floor.surface_m) / _IN
            if floor and floor.surface_m is not None
            else None
        )
    return dict(
        **floor_report,
        source_url=spec.source_url,
        source_drawing=spec.source_drawing,
        sill_extender_ref=spec.sill_extender_ref,
        sill_extender_source_url=spec.sill_extender_source_url,
        sill_extender_depth_in=spec.sill_extender_depth.meters / _IN,
        profile_status="DIGITIZED_OUTLINE",
        approach_outlet_depth_m=layout.outlet,
        landing_edge_depth_m=layout.landing_edge,
        pan_product=spec.pan_product,
        pan_height_basis="maximum published allowance; installed pan section pending",
        support=support,
        installation_complete=False,
        approach_board_count=layout.board_count,
        approach_board_cut_length_in=(layout.outlet - layout.end) / _IN,
        support_count=layout.count,
        support_spacing_in=layout.spacing / _IN,
        nominal_crest_z_m=layout.crest,
        conservative_crest_z_m=layout.crest + spec.height_tolerance.meters,
        approach_back_z_m=layout.approach_back,
        approach_front_z_m=layout.approach_front,
        approach_slope=layout.slope,
        drainage_clearance_in=(
            layout.approach_front - layout.thickness - layout.pan_front - layout.membrane
        )
        / _IN,
        receiver_substrate_left_in=receiver_substrate_left(spec) / _IN,
        movement_gap_in=layout.landing_gap / _IN if layout.landing_gap is not None else None,
        minimum_movement_gap_in=(layout.landing_gap - spec.movement_horizontal.meters) / _IN
        if layout.landing_gap is not None
        else None,
        minimum_flashing_overlap_in=(spec.flashing_overlap.meters - spec.movement_vertical.meters)
        / _IN,
    )


def _opening_coordination_conflicts(model, opening, installation, spec, layout, report):
    conflicts = []
    if installation.exterior_opening_ref:
        reveal = next(o for o in model.openings if o.tag == installation.exterior_opening_ref)
        veneer = model.wall(reveal.host_wall)
        head_z = veneer.base_ref_z_m + reveal.sill_m + reveal.height_m
        report["centreline_reveal_clear_height_in"] = (
            head_z - layout.crest - spec.height_tolerance.meters
        ) / _IN
        if report["centreline_reveal_clear_height_in"] < 78:
            conflicts.append("brick reveal centreline leaves less than the 78 inch "
                             "project clear headroom")
    if installation.seat_opening_ref:
        notch = next((o for o in model.openings if o.tag == installation.seat_opening_ref), None)
        curb = model.wall(notch.host_wall) if notch else None
        if (
            curb is None
            or abs(curb.base_ref_z_m + notch.sill_m - layout.base) > 0.001
            or notch.width_m + 0.001 < opening.width_m
        ):
            conflicts.append("concrete seat opening does not match the door elevation/width")
    return conflicts
