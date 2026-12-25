"""Catalog sill, pan and approach sections with explicit product provenance."""

from math import radians, tan

from typehaus.resolve.exterior_door_sections import DoorSectionBuilder

_IN = 0.0254


def catalog_sill_sections(spec, installation, placement, opening, layout):
    builder = DoorSectionBuilder(placement.outward_sign, layout.width)
    _add_factory_sill(builder, spec, layout)
    # A girt bridge has no boards and no supports of its own; its apron, drip and draining
    # strips come from ``exterior_door_bridge.add_bridge_sections``.
    bridge = spec.support_kind == "girt_bridge"
    if spec.support_kind == "foam_bed":
        _add_foam_bed_tread(builder, spec, layout)
    elif not bridge:
        _add_approach_boards(builder, spec, layout)
    pan_end = placement.outward_sign * placement.frame_outer_m if bridge else layout.end
    _add_pan_and_apron(builder, spec, opening, layout, apron=not bridge, pan_end=pan_end)
    if spec.support_kind not in ("foam_bed", "girt_bridge"):
        _add_approach_supports(builder, spec, placement, layout)
    return tuple(builder.sections)


def _add_foam_bed_tread(builder, spec, layout):
    """One board the reveal's width, laid on the foam; the foam is the host's own layers."""
    builder.section(
        "approach-tread",
        (
            (layout.end, layout.approach_back - layout.thickness),
            (layout.outlet, layout.approach_front - layout.thickness),
            (layout.outlet, layout.approach_front),
            (layout.end, layout.approach_back),
        ),
        spec.approach_material_ref,
        "floor",
        span=layout.width,
        source_url=spec.approach_source_url,
    )
    plate = spec.bearing_plate_thickness.meters
    if spec.bearing_plate_material_ref is not None:
        builder.section(
            "approach-bearing-plate",
            (
                (layout.end, layout.approach_back - layout.thickness - plate),
                (layout.outlet, layout.approach_front - layout.thickness - plate),
                (layout.outlet, layout.approach_front - layout.thickness),
                (layout.end, layout.approach_back - layout.thickness),
            ),
            spec.bearing_plate_material_ref,
            "rigid",
            span=layout.width,
        )
    # The host foam's top course, cut down and replaced in the rated foam under the sheet;
    # a plate takes its thickness off the course, so the course's underside holds.
    bottom = layout.pan_front + plate - spec.foam_course_depth.meters
    # A face coat stops at the tread's nose, so drips clear it: the course is cut back for it.
    coat = spec.bed_face_coating_thickness.meters if spec.bed_face_coating_material_ref else 0.0
    front = layout.outlet - coat
    builder.section(
        "foam-bed-course",
        (
            (layout.end, bottom),
            (front, bottom),
            (front, layout.pan_front),
            (layout.end, layout.apron_back),
        ),
        spec.support_material_ref,
        "rigid",
        span=layout.width,
    )
    if spec.bed_face_coating_material_ref is not None:
        builder.rectangle(
            "foam-bed-face-coating", front, layout.outlet, bottom, layout.pan_front,
            spec.bed_face_coating_material_ref, "finish", span=layout.width)


def _add_factory_sill(builder, spec, layout):
    section = builder.section
    section(
        "catalog-sill-outline",
        ((layout.start + x, layout.seat + z) for x, z in spec.sill_outline_m),
        spec.sill_material_ref,
        "door_hardware",
        span=layout.unit_width,
        purchase="factory_included",
        source_url=spec.source_url,
        geometry_status="DIGITIZED_OUTLINE",
    )
    if spec.sill_extender_ref:
        extension_drop = spec.sill_extender_depth.meters * tan(
            radians(spec.sill_extender_slope_degrees)
        )
        # A 5-degree extender falls nearly to a feather edge; keep its 1/16" nose wall.
        extension_top = max(spec.sill_extender_height.meters - extension_drop, _IN / 16)
        section(
            f"catalog-sill-extender-{spec.sill_extender_ref}",
            (
                (layout.sill_end, layout.seat),
                (layout.sill_end + spec.sill_extender_depth.meters, layout.seat),
                (layout.sill_end + spec.sill_extender_depth.meters, layout.seat + extension_top),
                (layout.sill_end, layout.seat + spec.sill_extender_height.meters),
            ),
            spec.sill_material_ref,
            "door_hardware",
            span=layout.unit_width,
            purchase="separate",
            source_url=spec.sill_extender_source_url,
        )


def _add_approach_boards(builder, spec, layout):
    section = builder.section
    rectangle = builder.rectangle
    for index in range(layout.board_count):
        board_width = min(
            spec.approach_board_width.meters,
            layout.width - index * spec.approach_board_width.meters,
        )
        along = -layout.width / 2 + index * spec.approach_board_width.meters + board_width / 2
        section(
            f"approach-board-envelope-{index}",
            (
                (layout.end, layout.approach_back - layout.thickness),
                (layout.outlet, layout.approach_front - layout.thickness),
                (layout.outlet, layout.approach_front),
                (layout.end, layout.approach_back),
            ),
            spec.approach_material_ref,
            "floor",
            span=board_width,
            along=along,
            source_url=spec.approach_source_url,
        )
    rectangle(
        "approach-nose-trim",
        layout.outlet,
        layout.outlet + layout.membrane,
        layout.approach_front - layout.thickness,
        layout.approach_front,
        spec.approach_material_ref,
        "floor",
        source_url=spec.approach_source_url,
    )


def _add_pan_and_apron(builder, spec, opening, layout, apron=True, pan_end=None):
    rectangle = builder.rectangle
    pan_end = layout.end if pan_end is None else pan_end
    if apron:
        _add_apron(builder, spec, layout)
    rectangle(
        "pan-back-dam",
        layout.start - layout.membrane,
        layout.start,
        layout.pan_back,
        layout.seat + 1.5 * _IN,
        spec.pan_material_ref,
        "membrane",
    )
    rectangle(
        "stock-pan-coordination-envelope",
        layout.start,
        pan_end,
        layout.base,
        layout.seat,
        spec.frame_material_ref,
        "door_frame",
        span=opening.width_m - 2 * layout.membrane,
        purchase="kit_included",
        source_url=spec.pan_source_url,
    )
    for side in (-1, 1):
        rectangle(
            f"pan-jamb-end-dam-{side}",
            layout.start,
            pan_end,
            layout.pan_back,
            layout.seat + 6 * _IN,
            spec.pan_material_ref,
            "membrane",
            span=layout.membrane,
            along=side * (layout.width / 2 + layout.membrane / 2),
        )


def _add_apron(builder, spec, layout):
    section = builder.section
    section(
        "impermeable-pan-apron",
        (
            (layout.end, layout.apron_back),
            (layout.outlet, layout.pan_front),
            (layout.outlet, layout.pan_front + layout.membrane),
            (layout.end, layout.apron_back + layout.membrane),
        ),
        spec.apron_material_ref or spec.pan_material_ref,
        "membrane",
    )
    section(
        "pan-outlet-drop",
        (
            (layout.end, layout.pan_back),
            (layout.end + layout.membrane, layout.pan_back),
            (layout.end + layout.membrane, layout.apron_back),
            (layout.end, layout.apron_back),
        ),
        spec.pan_material_ref,
        "membrane",
    )


def _add_approach_supports(builder, spec, placement, layout):
    sign = placement.outward_sign
    rectangle = builder.rectangle
    for index in range(1 if spec.support_kind == "concrete_cantilever" else layout.count):
        along = -(layout.width - spec.support_width.meters) / 2 + index * layout.spacing
        back = (
            sign * placement.frame_outer_m - spec.support_backspan.meters
            if spec.support_kind == "timber_outriggers"
            else sign * placement.frame_outer_m
        )
        rectangle(
            f"approach-support-{index}",
            back,
            layout.outlet,
            layout.support_top - spec.support_depth.meters,
            layout.support_top,
            spec.support_material_ref,
            "stud" if spec.support_kind == "timber_outriggers" else "slab",
            span=layout.width
            if spec.support_kind == "concrete_cantilever"
            else spec.support_width.meters,
            along=0 if spec.support_kind == "concrete_cantilever" else along,
        )
    for station in (layout.end, layout.outlet - spec.cross_bearer_width.meters):
        rectangle(
            f"approach-cross-bearer-{station:.4f}",
            station,
            station + spec.cross_bearer_width.meters,
            layout.approach_front - layout.thickness - spec.cross_bearer_depth.meters,
            layout.approach_front - layout.thickness,
            spec.support_material_ref,
            "stud",
        )
