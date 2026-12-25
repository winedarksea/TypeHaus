"""Horizontal air handler coordination: enclosure fit does not establish service access.

A maker's view may size the cabinet and not its connection stations. Preserve that gap
while testing the front service space the type itself requires.
"""

from shapely.geometry import Polygon

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.model.type_parts import is_horizontal_air_handler

CHECK_ID = "mep.air_handler_coordination"


@check(Tier.INTEGRITY, CHECK_ID)
def air_handler_coordination(ctx: CheckContext):
    types = {product.tag: product for product in ctx.plan.library.equipment_types
             if is_horizontal_air_handler(product)}
    objects = {obj.tag: obj for obj in ctx.model.canvas_objects}
    soffits = {soffit.tag: soffit for soffit in ctx.model.soffits}
    findings = []
    for equipment in ctx.plan.all_elements():
        product = types.get(getattr(equipment, "type_ref", None))
        obj = objects.get(equipment.tag)
        if product is None or obj is None:
            continue
        tags = (equipment.tag,)
        soffit = soffits.get(getattr(equipment, "soffit_ref", None))
        if soffit is not None:
            enclosure = Polygon(soffit.outline)
            if any(not enclosure.covers(Polygon(zone)) for zone in obj.required_clearances):
                findings.append(failed(
                    CHECK_ID,
                    f"{equipment.tag}: the front-panel service zone extends through "
                    f"{soffit.tag}'s side enclosure. An underside hatch "
                    "does not provide front-panel access. Revise the orientation/enclosure "
                    "and keep the return duct out of the service zone.",
                    tags + (soffit.tag,)))
            else:
                findings.append(unknown(
                    CHECK_ID, f"{equipment.tag}: the front service zone fits the enclosure; "
                    "duct, suspension and panel-removal access still need coordination.", tags))
        else:
            findings.append(unknown(
                CHECK_ID, f"{equipment.tag}: verify the front-panel service zone against "
                "walls, ducts and suspension; no soffit enclosure was declared.", tags))
        unresolved = [port.tag for port in product.ports if not port.is_exact()]
        if unresolved:
            spec = product.air_handler_installation
            caveat = spec.connection_caveat if spec is not None else None
            findings.append(unknown(
                CHECK_ID, f"{equipment.tag}: connection stations remain schematic for "
                f"{', '.join(unresolved)}. {f'{caveat} ' if caveat else ''}Case-level duct "
                "connectivity does not verify transition fit or drains (linesets: "
                "mep.lineset_reach). "
                "Confirm the delivered cabinet revision before fabrication.", tags))
        else:
            findings.append(passed(
                CHECK_ID, f"{equipment.tag}: all port stations are exact.", tags))
    return findings or [not_applicable(CHECK_ID, "No horizontal air handler is placed.")]
