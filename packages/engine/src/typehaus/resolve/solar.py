"""Authored SolarPanel -> tilted corner geometry on its roof plane.

The one place the tilt math lives: a module's four plan corners come from its origin,
its along-ridge width, and its down-slope length foreshortened by the pitch; the corners
ride the roof plane (``roof_height_at``) offset along its normal (``roof_frame``) by the
standoff and thickness. IFC, glTF, and the viewer all read the resolved corners.
"""

from __future__ import annotations

from typehaus.findings import Finding, Result, Severity
from typehaus.model.structure import SolarPanel
from typehaus.resolve.model import ResolvedModel, ResolvedSolarPanel
from typehaus.resolve.roof_frame import roof_frame_at
from typehaus.resolve.roof_geometry import roof_height_at
from typehaus.resolve.roof_layer_setbacks import above_structure_layers


def resolve_solar(model: ResolvedModel) -> list[Finding]:
    findings: list[Finding] = []
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            if isinstance(element, SolarPanel):
                findings.extend(_resolve_panel(model, element, storey.tag))
    return findings


def _resolve_panel(model: ResolvedModel, panel: SolarPanel, storey_tag: str) -> list[Finding]:
    roof = next((r for r in model.roofs if r.tag == panel.roof_ref), None)
    if roof is None:
        return [Finding(
            severity=Severity.ERROR, check_id="integrity.solar_roof_ref",
            message=f"solar panel {panel.tag} references missing roof {panel.roof_ref}",
            element_tags=(panel.tag,), result=Result.FAIL,
        )]

    ox, oy = panel.origin.xy_m
    frame = roof_frame_at(roof, (ox, oy))
    normal = frame.normal
    width = panel.width.meters
    fall = frame.direction * panel.length.meters / frame.factor  # foreshortened, down-slope
    if roof.ridge_direction == "y":
        plan = [(ox, oy), (ox, oy + width), (ox + fall, oy + width), (ox + fall, oy)]
    else:
        plan = [(ox, oy), (ox + width, oy), (ox + width, oy + fall), (ox, oy + fall)]

    # Emitters (the IFC closed shell in particular) require counter-clockwise plan
    # winding; the down-slope direction flips it on one side of the ridge.
    area2 = sum(plan[i][0] * plan[(i + 1) % 4][1] - plan[(i + 1) % 4][0] * plan[i][1]
                for i in range(4))
    if area2 < 0:
        plan.reverse()

    def offset(points, distance):
        return tuple(
            (x + normal[0] * distance, y + normal[1] * distance,
             roof_height_at(roof, (x, y)) + normal[2] * distance)
            for x, y in points)

    # ``roof_height_at`` is the structural deck plane; the clamps grip the standing seam
    # on top of the full above-structure layer stack (8.5" of insulation + roofing on
    # ROOF), so the module rides skin + standoff off the deck, perpendicular.
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    skin = (sum(layer.thickness.meters for layer in above_structure_layers(assembly))
            if assembly is not None else 0.0)
    standoff = skin + panel.standoff.meters
    model.solar_panels.append(ResolvedSolarPanel(
        uid=panel.uid, tag=panel.tag, storey=storey_tag, roof_ref=panel.roof_ref,
        corners_bottom=offset(plan, standoff),
        corners_top=offset(plan, standoff + panel.thickness.meters),
        watts=panel.watts, product=panel.product,
        string=panel.string, voc=panel.voc, voc_cold=panel.voc_cold, isc=panel.isc, rsd=panel.rsd,
    ))
    return []
