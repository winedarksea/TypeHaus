"""Product envelope dimensions are distinct from the framed hole around a unit."""

from typehaus.model.millwork import TrimStandard
from typehaus.model.plan import PlanModel
from typehaus.model.window_install import WindowCasing


def opening_product_dimensions(model, opening):
    sizing = getattr(opening, "sizing", None)
    if sizing is not None and sizing.installed_unit is not None:
        return sizing.installed_unit
    return opening.width_m, opening.height_m


def opening_product_area_m2(model, opening):
    width, height = opening_product_dimensions(model, opening)
    return width * height


def window_faces(plan: PlanModel, type_ref: str | None) -> dict:
    """A window's authored frame, sash and exterior casing sizes, for the product geometry."""
    window_type = next((t for t in plan.library.window_types if t.tag == type_ref), None)
    trim = plan.standard(TrimStandard)
    casing = ((window_type.exterior_casing if window_type is not None else None)
              or (trim.window_casing if trim is not None else None) or WindowCasing())
    faces = {"casing_width_m": casing.width.meters if casing.applied else 0.0,
             "casing_proud_m": casing.depth.meters if casing.applied else 0.0}
    if window_type is None:
        return faces
    frame, sash = window_type.frame_face_width, window_type.sash_face_width
    head, sill = window_type.frame_head_face_width, window_type.frame_sill_face_width
    return {**faces, "frame_face_width_m": frame.meters if frame is not None else None,
            "sash_face_width_m": sash.meters if sash is not None else 0.0,
            "frame_head_face_width_m": head.meters if head is not None else None,
            "frame_sill_face_width_m": sill.meters if sill is not None else None,
            "lites": window_type.lites,
            "mullion_face_width_m": (window_type.mullion_face_width.meters
                                     if window_type.mullion_face_width is not None else None)}
