"""What both the roofing checks and the roof sheet read off a roof: its shingles and the net
free area of its vents."""

from __future__ import annotations

from typehaus.library.trim._image_ii import PROFILE_VENT_NFA_IN2_PER_FT
from typehaus.model.enums import LayerFunction
from typehaus.model.spatial import Roof
from typehaus.model.trim import EaveTrim
from typehaus.quantities import M_PER_FT
from typehaus.resolve.roof_edge_geometry import roof_ridge_run
from typehaus.resolve.roof_geometry import roof_bearing_footprint
from typehaus.resolve.roof_shingle_ridge import shingle_ridge_layout
from typehaus.resolve.roof_vent_paths import (
    VENTED_SOFFIT,
    bay_vent,
    ridge_nfa_in2_per_ft,
    soffit_nfa_in2_per_ft,
)

VENT_RATIO = 1 / 150.0            #: R806.2 default
BALANCED_VENT_RATIO = 1 / 300.0   #: R806.2 exception 2, with balanced upper/lower distribution
_PROFILE_VENT = "ridge:profile-vent"  # resolve/roof_ridge_trim.py, the RDM p. 41 vented peak


def shingle_roofs(model):
    """``([(plan roof, resolved roof, shingle spec, deck m), ...], [unresolved roof tag])``."""
    library = model.plan.library
    resolved = {r.tag: r for r in model.roofs}
    out, unread = [], []
    for roof in model.plan.all_elements():
        if not isinstance(roof, Roof) or roof.tag not in resolved:
            continue
        assembly = library.resolve_assembly(roof.assembly) if roof.assembly else None
        if assembly is None:
            unread.append(roof.tag)
            continue
        layers = assembly.layers
        spec = next((getattr(library.material(lay.material_ref), "shingle", None)
                     for lay in layers
                     if getattr(library.material(lay.material_ref), "shingle", None)), None)
        if spec is None:
            continue
        deck = next((lay.thickness.meters for lay in layers
                     if lay.function is LayerFunction.SHEATHING), None)
        out.append((roof, resolved[roof.tag], spec, deck))
    return out, unread


def vented_roofs(plan) -> list[tuple[str, EaveTrim]]:
    """Every plan roof whose nested eave trim is vented, as (tag, trim)."""
    return [(element.tag, element.eave_trim) for element in plan.all_elements()
            if isinstance(element, Roof) and element.eave_trim is not None
            and element.eave_trim.soffit_vented]


def _run_length_m(run) -> float:
    points = [p.xy_m for p in getattr(run, "path", ())]
    # Pairwise along the path: ``points[1:]`` is one shorter on purpose.
    return sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
               for a, b in zip(points, points[1:], strict=False))


def vent_areas(model, pairs, soffits) -> tuple[float, float, list[tuple[str, str]]]:
    """Intake and exhaust net free area in in², and every vent run stating no rating.

    Each rating is per foot, so lengths come from the resolved geometry: a roof's vented soffit
    panels (the eave and rake runs its trim closes) and its ridge over the attic (the bearing
    footprint: the run past a gable overhang vents nothing). A ridge with no authored rating
    takes its Profile Vent's printed one. Ratings derive in ``resolve/roof_vent_paths``. An
    unrated run is reported, never counted as zero.
    """
    intake, exhaust = 0.0, 0.0
    unrated: list[tuple[str, str]] = []
    for roof, trim in pairs:
        soffit_ft = sum(m.length_m for m in roof.members
                        if m.connection == VENTED_SOFFIT) / M_PER_FT
        if soffit_ft > 0:
            soffit = soffit_nfa_in2_per_ft(model.plan, roof, trim)
            # A path's NFA is its narrowest element: where a rafter bay carries the air, the
            # baffle's per-bay rating caps the soffit's share (resolve/roof_vent_paths).
            bay = bay_vent(model.plan, roof, trim)
            if soffit is not None and bay is not None and bay.intake_in2 is not None:
                soffit = min(soffit, bay.intake_in2 / (bay.spacing_m / M_PER_FT))
            if soffit is None:
                unrated.append((roof.tag, "soffit net free area"))
            else:
                intake += soffit * soffit_ft
        ridge = roof_ridge_run(roof)
        if ridge is not None:
            rating = ridge_nfa_in2_per_ft(model.plan, trim)
            if rating is None and any(m.connection == _PROFILE_VENT for m in roof.members):
                rating = PROFILE_VENT_NFA_IN2_PER_FT
            layout = shingle_ridge_layout(model, roof)
            if rating is None:
                unrated.append((roof.tag, "ridge vent net free area"))
            elif layout is not None and layout.undimensioned:
                unrated.append((roof.tag, "ridge vent slot dimensions"))
            else:
                exhaust += rating * _ridge_over_attic_m(model, roof, ridge, layout) / M_PER_FT
    for soffit in soffits:
        if soffit.net_free_area_in2_per_ft is None:
            unrated.append((soffit.tag, "net free area"))
        else:
            intake += soffit.net_free_area_in2_per_ft * _run_length_m(soffit) / M_PER_FT
    return intake, exhaust, unrated


def _ridge_over_attic_m(model, roof, ridge, layout) -> float:
    """The ridge run clipped to the bearing footprint's extent along it, and to the slot where
    a shingle ridge vents (the air passes only where the deck is cut)."""
    axis = 0 if roof.ridge_direction == "x" else 1
    start, end = ridge.p0[axis], ridge.p1[axis]
    if layout is not None:
        if layout.slot is None:
            return 0.0
        sign = 1.0 if end >= start else -1.0
        start, end = (start + sign * s for s in layout.slot)
    lo, hi = sorted((start, end))
    footprint = roof_bearing_footprint(model, roof)
    if footprint is not None:
        lo = max(lo, min(p[axis] for p in footprint))
        hi = min(hi, max(p[axis] for p in footprint))
    return max(hi - lo, 0.0)
