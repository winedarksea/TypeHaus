"""Transition details — live-cut junction drawings + editable annotations.

A transition detail is a DETAIL ``Slice`` cutting the live ResolvedModel through
``build_section`` with a derived ``JointPlan`` (per-layer laps + treatment fills), overlaid
with authored ``DetailAnnotation`` elements. One detail is scaffolded per distinct bound
condition key; authored ``Slice.condition_key`` suppresses that key's auto-scaffold.

Annotations are anchored ``(element uid, face role) + 2D slice-frame offset``; an unresolvable
anchor degrades to a ``detail.anchor_unresolved`` finding + error marker, never silent staleness.
"""

from __future__ import annotations

from functools import partial

from typehaus.emit.draw.annotation_layout_detail import (
    DetailLayoutRequest,
    as_captions,
    layout_detail,
)
from typehaus.emit.draw.detail_anchors import resolve_anchor
from typehaus.emit.draw.detail_annotations import (  # noqa: F401 — re-exported
    ANNOTATION_TEXT_PT,
    HOST_ANCHOR,
    _annotation_nodes,
    _dodge_point,
    _face_role,
    _frame,
    _keyed_anchor,
    _keyed_note_nodes,
    _load_markdown_notes,
    _notes_lines,
    _notes_path,
    _seed_nodes,
    _sheet_note_set,
    drawn_keys,
)
from typehaus.emit.draw.detail_derive import (
    DerivedDetail,
    derive_detail_slices,
    detail_index,
)
from typehaus.emit.draw.detail_flashing import flashing_notes
from typehaus.emit.draw.detail_jamb import PART as JAMB
from typehaus.emit.draw.detail_jamb import jamb_scene
from typehaus.emit.draw.detail_station import door_flatwork_note
from typehaus.emit.draw.detail_strap import KEY as STRAP_KEY
from typehaus.emit.draw.detail_strap import strap_notes
from typehaus.emit.draw.joints import build_joint_plan
from typehaus.emit.draw.palette import with_table_fills
from typehaus.emit.draw.scene import Scene, Text
from typehaus.emit.draw.section import build_section
from typehaus.emit.draw.section_rim import rim_is_filled
from typehaus.findings import Finding
from typehaus.model.views import Slice
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

# ``derive_detail_slices`` / ``detail_index`` moved to ``detail_derive`` and
# ``resolve_anchor`` to ``detail_anchors``; they are re-exported here (alongside
# ``detail_payload``, defined below) because this module is the name the server, the CLI
# and the tests import a detail from.
__all__ = [
    "DerivedDetail",
    "build_authored_detail_scene",
    "build_detail",
    "derive_detail_slices",
    "detail_index",
    "detail_payload",
    "resolve_anchor",
]


def _annotation_specs(model: ResolvedModel, derived: DerivedDetail) -> list[dict]:
    authored = [a for a in model.plan.elements_of_kind("DetailAnnotation")
                if getattr(a, "condition_key", None) == derived.key]
    specs = []
    for a in authored:
        specs.append({
            "uid": a.uid or None, "tag": a.tag, "kind": a.kind, "anchor_uid": a.anchor_uid,
            "anchor_face": a.anchor_face, "text": a.text,
            "offset": [a.offset.x.meters, a.offset.y.meters] if a.offset is not None else None,
            "state": "authored",
        })
    return specs


def build_detail(model: ResolvedModel, derived: DerivedDetail,
                 cell: tuple[float, float] | None = None) -> tuple[Scene, list[Finding]]:
    """Build the detail scene: model cut + joint treatments + annotation nodes.

    ``cell`` frames it for one cell of a shared sheet (``detail_card.card_for_crop``).
    Returns the scene and any anchor-resolution findings.
    """
    if derived.part == JAMB:
        frame = _detail_frame(model, derived, None, cell)
        return jamb_scene(model, derived, frame), []
    if cell is not None and derived.view.crop is not None:
        from typehaus.emit.draw.detail_window import print_view

        derived = print_view(model, derived)
    joints = build_joint_plan(model, derived.condition, derived.transition,
                              derived.direction, derived.station)
    joints.stand_in_beyond = _interior_under_roof(model, derived)
    frame = _detail_frame(model, derived, joints, cell)
    scene = build_section(model, derived.view, joints=joints, frame=frame)
    if cell is not None and derived.view.crop is not None:
        return _printed_detail(model, derived, scene, frame), []

    # ``build_section`` stamps an oversized slice tag above the crop; the derived
    # detail's own title block (below) carries the identity, so drop the duplicate
    # rather than let a 40-character tag sprawl across the top of the drawing.
    tag_text = derived.view.tag
    scene = scene.model_copy(update={"nodes": tuple(
        n for n in scene.nodes
        if not (isinstance(n, Text) and n.content == tag_text))})

    # Detail components (grade, soil, perimeter drain) go in *behind* the cut geometry —
    # they are the context the junction sits in, not something drawn over it.
    context = _detail_components(model, derived)
    if context:
        scene = scene.model_copy(update={"nodes": tuple(context) + scene.nodes})

    # Overlay-driven flashings/gutter/gaskets go *over* the cut — they are sheet metal
    # and sealant applied at the junction, not context behind it.
    overlay = _overlay_components(model, derived, scene.frame)
    if overlay:
        scene = scene.model_copy(update={"nodes": scene.nodes + tuple(overlay)})

    # Dimension strings live *in* the drawing, measured off the resolved layers; before the
    # keyed bubbles, which dodge them.
    dims = _dimension_nodes(model, derived)
    if dims:
        scene = scene.model_copy(update={"nodes": scene.nodes + tuple(dims)})

    nodes, findings = _annotation_nodes(model, derived, scene)
    if nodes:
        scene = scene.model_copy(update={"nodes": scene.nodes + tuple(nodes)})
    # Dims, stray leaders, caption and bubbles dodge as one set at the card's scale.
    scene = layout_detail(scene, scene.frame)

    # Legend / title block sit *around* the drawing — each placed on a clear side of
    # the current scene bounds so nothing overprints the cut or its callouts.
    chrome = _chrome(model, derived, scene)
    if chrome:
        scene = scene.model_copy(update={"nodes": scene.nodes + tuple(chrome)})

    notes = _notes_lines(model, derived, drawn_keys(scene))
    if notes:
        scene = scene.model_copy(update={"notes": tuple(notes)})
    return scene, findings


def _printed_detail(model: ResolvedModel, derived: DerivedDetail, scene: Scene, frame) -> Scene:
    """The detail as a shared sheet prints it (→ ``detail_print``)."""
    from typehaus.emit.draw.detail_annotations import keyed_callouts
    from typehaus.emit.draw.detail_components.geometry import condition_walls
    from typehaus.emit.draw.detail_grid import cell_scale
    from typehaus.emit.draw.detail_layers import continuity_note
    from typehaus.emit.draw.detail_print import drawn_key_set, print_frame, printed

    most = cell_scale(model, derived, frame.viewport[2])
    overlay = _overlay_components(model, derived, frame)
    dims = _dimension_nodes(model, derived)
    under = [n for n in dims if isinstance(n, Text)] + [
        n for n in overlay if isinstance(n, Text) and not _on_part(n, derived.view)]
    keyed = keyed_callouts(model, derived)
    shown = {c.key for c in keyed} | drawn_key_set(overlay)
    walls = condition_walls(model, derived.condition) or []
    held = continuity_note(model, derived.transition, walls,
                           rim_is_filled(model, derived))
    notes = [*_notes_lines(model, derived, shown), *(n.content for n in under),
             *([held] if held else []), *flashing_notes(model, derived),
             *door_flatwork_note(model, derived),
             *(strap_notes(model, derived) if derived.key == STRAP_KEY else [])]
    return printed(model, derived.view, scene, print_frame(derived.view, frame, largest=most),
                   context=_detail_components(model, derived),
                   overlay=[n for n in overlay if n not in under],
                   dimensions=[n for n in dims if not isinstance(n, Text)],
                   keyed=keyed, notes=notes, derived=derived, most=most)


def _interior_under_roof(model: ResolvedModel, derived: DerivedDetail) -> bool:
    """A wall-to-roof detail whose walls are all unclad: a partition, not an eave."""
    from typehaus.emit.draw.detail_components.geometry import condition_walls
    from typehaus.model.enums import ConditionKind
    from typehaus.resolve.partition import is_clad

    if derived.condition.kind is not ConditionKind.WALL_ROOF:
        return False
    walls = condition_walls(model, derived.condition)
    return bool(walls) and not any(is_clad(wall) for wall in walls)


def _detail_frame(model: ResolvedModel, derived: DerivedDetail, joints, cell=None):
    """Choose the card before anything is cut, from ``derived.view.crop``.

    The crop is exactly what the geometry will be clipped to, so it is the drawing's size —
    known without drawing anything, which is what keeps this a single pass.

    A view with no crop has nothing to measure, so it takes the two-pass the module docstring
    describes: cut frameless, measure the *geometry* (never the lettering — that is the whole
    rule), choose, and the caller cuts again with the frame. Deliberate, not an oversight.
    """
    from typehaus.emit.draw.detail_card import card_for_crop, cell_for
    from typehaus.emit.draw.pdf_writer import geometry_bounds
    from typehaus.emit.draw.sheet_frame import view_scale

    crop = derived.view.crop
    if crop is not None:
        (cu0, cz0), (cu1, cz1) = (crop[0].xy_m, crop[1].xy_m)
        u0, z0 = min(cu0, cu1) / M_PER_IN, min(cz0, cz1) / M_PER_IN
        u1, z1 = max(cu0, cu1) / M_PER_IN, max(cz0, cz1) / M_PER_IN
    else:
        bounds = geometry_bounds(build_section(model, derived.view, joints=joints))
        if bounds is None:
            return None
        u0, z0, u1, z1 = bounds
    held = view_scale()
    if held is not None:
        cell = cell_for(u1 - u0, z1 - z0, held[0])
    card = card_for_crop(u1 - u0, z1 - z0, ((u0 + u1) / 2.0, (z0 + z1) / 2.0), cell=cell)
    if derived.part is not None:  # an enlarged head/sill: the sheet's scale, not the card's
        from typehaus.emit.draw.detail_enlarged import enlarged_frame

        card = enlarged_frame(card, (u0 + u1) / 2.0, (z0 + z1) / 2.0)
    return card


def build_authored_detail_scene(model: ResolvedModel, view: Slice,
                                on_sheet: bool = False) -> Scene:
    """Authored DETAIL Slice → scene, with the authored-slice detail vocabulary over the cut.

    Authored Slices go straight through ``build_section``, which bypasses the derived
    detail-component machinery. A hand-authored sauna floor section still wants the liner
    base, thermal break and room-scale vocabulary the derived path dispatches; a breezeway
    cross section wants its drainage wedges, weeping channels and gasketed fixings. Each
    overlay self-gates on its own subject being in the cut, so a detail that is neither is
    byte-identical to the plain ``build_section`` output and nothing here mutates
    construction geometry.
    """
    from typehaus.emit.draw.detail_components import (
        eave_overlay_for_slice,
        glazed_roof_overlay_for_slice,
        ridge_overlay_for_slice,
        sauna_overlay_for_slice,
        shower_overlay_for_slice,
    )

    notes = _claimed_notes(model, view)
    on_sheet = on_sheet and view.crop is not None
    if on_sheet:
        from typehaus.emit.draw.detail_print import print_frame

        frame = print_frame(view, notes=bool(notes))
    else:
        frame = _authored_frame(view)
    scene = bare = build_section(model, view, frame=frame)
    if frame is not None:  # the card is the drawing's identity; the cut's oversized tag is not
        scene = scene.model_copy(update={"nodes": tuple(
            n for n in scene.nodes if not (isinstance(n, Text) and n.content == view.tag))})
    eave = partial(eave_overlay_for_slice, scale=frame.scale if frame is not None else None)
    over: list = []
    for recipe in (sauna_overlay_for_slice, glazed_roof_overlay_for_slice,
                   shower_overlay_for_slice, ridge_overlay_for_slice, eave):
        overlay = recipe(model, view)
        if overlay:
            over += overlay
            scene = scene.model_copy(update={"nodes": scene.nodes + tuple(overlay)})
    # Strings last: authored anchors read the cut drawn above (C7-E4).
    from typehaus.emit.draw.detail_dimensions import authored_dimension_nodes

    dims = authored_dimension_nodes(model, view, scene)
    if on_sheet:
        return _printed_authored(model, view, bare, frame, over, dims, notes)
    if dims:
        scene = scene.model_copy(update={"nodes": scene.nodes + tuple(dims)})
    if notes:
        scene = scene.model_copy(update={"notes": notes})
    if frame is not None:
        return layout_detail(scene, frame)
    return scene.model_copy(update={"annotation_requests": (
        *scene.annotation_requests, DetailLayoutRequest())})


def _on_part(node: Text, view: Slice) -> bool:
    """Lettering set on the drawing names a part there; under it, it is a sheet note."""
    (u0, z0), (u1, z1) = (corner.xy_m for corner in view.crop)
    u, z = (v * M_PER_IN for v in node.anchor)
    return min(u0, u1) <= u <= max(u0, u1) and min(z0, z1) <= z <= max(z0, z1)


def _printed_authored(model, view, bare, frame, over, dims, notes) -> Scene:
    from typehaus.emit.draw.detail_print import printed

    said = [n.content for n in (*over, *dims) if isinstance(n, Text) and not _on_part(n, view)]
    return printed(model, view, bare, frame, cell=False,
                   overlay=[n for n in over if not isinstance(n, Text) or _on_part(n, view)],
                   dimensions=[n for n in dims if not isinstance(n, Text)],
                   notes=(*notes, *said))


def _claimed_notes(model: ResolvedModel, view: Slice) -> tuple[str, ...]:
    """An authored detail claiming a condition prints that condition's sheet notes (E2-103):
    a suppressed transition that defers to the authored cut must not lose its notes."""
    from pathlib import Path

    from typehaus.emit.draw.sheet_notes import parse_sheet_notes
    from typehaus.model.patterns import first_match

    key = view.condition_key or view.notes_key
    transition = first_match(model.plan.library.transitions, key) if key else None
    rel, root = getattr(transition, "notes", None), getattr(model.plan, "source_root", None)
    path = Path(root) / rel if rel and root else None
    if path is None or not path.exists():
        return ()
    lines = parse_sheet_notes(path.read_text(encoding="utf-8"),
                              source=path.name).for_condition(key).sheet_lines()
    return tuple(lines[1:] if lines[:1] == ["NOTES:"] else lines)  # the panel heads itself


def _authored_frame(view: Slice):
    """A true-scale card for an authored detail that states its scale, else ``None``.

    Only a slice that sets ``scale`` gets one, so every older authored detail keeps its
    frameless drawing; the card's ladder picks the scale the crop admits.
    """
    from typehaus.emit.draw.detail_card import card_for_crop, cell_for
    from typehaus.emit.draw.sheet_frame import view_scale

    if "scale" not in view.model_fields_set or view.crop is None:
        return None
    (cu0, cz0), (cu1, cz1) = (view.crop[0].xy_m, view.crop[1].xy_m)
    span_u, span_z = abs(cu1 - cu0) / M_PER_IN, abs(cz1 - cz0) / M_PER_IN
    center = ((cu0 + cu1) / 2.0 / M_PER_IN, (cz0 + cz1) / 2.0 / M_PER_IN)
    held = view_scale()
    return card_for_crop(span_u, span_z, center, notes=False,
                         cell=cell_for(span_u, span_z, held[0]) if held is not None else None)


def _detail_components(model: ResolvedModel, derived: DerivedDetail) -> list:
    """Derived 2D detail components for this junction, or nothing if it has none."""
    from typehaus.emit.draw.detail_components import build_below_grade_components
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    crop = derived.view.crop
    if crop is None:
        return []
    window = (crop[0].xy_m, crop[1].xy_m)
    out: list = []
    for wall in condition_walls(model, derived.condition):
        if not wall.is_foundation:
            continue
        out.extend(build_below_grade_components(model, wall, window,
                                                derived.direction, derived.station))
    return out


def _overlay_components(model: ResolvedModel, derived: DerivedDetail, frame=None) -> list:
    """Per-detail vocabulary dispatched off ``Transition.overlay`` (recipe id)."""
    from typehaus.emit.draw.detail_components import build_overlay_components

    return build_overlay_components(
        model, derived, frame.scale if frame is not None else None)


def _dimension_nodes(model: ResolvedModel, derived: DerivedDetail) -> list:
    from typehaus.emit.draw.detail_components import dimension_strings

    crop = derived.view.crop
    if crop is None or derived.key == STRAP_KEY:   # its strings are the strap's
        return []
    return as_captions(dimension_strings(model, derived, (crop[0].xy_m, crop[1].xy_m),
                                         derived.direction, derived.station, derived.part))


def _chrome(model: ResolvedModel, derived: DerivedDetail, scene: Scene) -> list:
    """Title block and material legend — in **paper space**, in the card's own bands.

    Measuring off scene bounds would import the private ``pdf_writer._scene_bounds`` and
    make the drawing's extent depend on its own annotation. Bands cut that loop — a title
    strip is 0.9 paper inches tall because the card says so.

    A frameless scene keeps the old model-space placement, because it has no bands to use.
    """
    from typehaus.emit.draw.detail_components import material_legend
    from typehaus.emit.draw.detail_components.chrome import drawn_materials

    frame = scene.frame
    if frame is not None:
        out: list = []
        title_band = frame.bands.get("title")
        if title_band is not None:
            out.extend(_paper_title_block(model, derived, title_band))
        legend_band = frame.bands.get("legend")
        if legend_band is not None:
            out.extend(material_legend(model, derived, 0.0, 0.0, band=legend_band,
                                       drawn=drawn_materials(scene)))
        return out

    from typehaus.emit.draw.pdf_writer import _scene_bounds

    crop = derived.view.crop
    if crop is None:
        return []
    bounds = _scene_bounds(scene)
    if bounds is None:
        (cu0, cz0), (cu1, cz1) = (crop[0].xy_m, crop[1].xy_m)
        bounds = (cu0 / M_PER_IN, cz0 / M_PER_IN, cu1 / M_PER_IN, cz1 / M_PER_IN)
    min_u, min_z, max_u, max_z = bounds
    span = max(max_u - min_u, max_z - min_z)
    margin = max(4.0, span * 0.03)

    out = []
    out.extend(_title_block(model, derived, min_u, max_z + margin))
    out.extend(material_legend(model, derived, min_u, min_z - margin))
    return out


def _detail_title(model: ResolvedModel, derived: DerivedDetail) -> tuple[str, str]:
    tr = derived.transition
    title = (tr.tag if tr is not None else derived.view.title) or derived.key
    overlay = getattr(tr, "overlay", "") or ""
    return title, overlay


def _paper_title_block(model: ResolvedModel, derived: DerivedDetail, band) -> list:
    """Project, detail identity, sheet number, scale and attribution, in the title strip.

    The sheet number and the scale are here because a detail has to be self-identifying:
    NCS puts the scale with the DRAWING and not only in the title block, since a sheet may
    carry several drawings at several scales and a block can state only one. And a detail
    pulled off a pile that cannot say which sheet it is has broken the cross-reference at
    the only end a reader is holding.
    """
    from typehaus.emit.draw.callouts import detail_view_id
    from typehaus.emit.draw.view_index import view_index

    x, y, _w, h = band
    title, overlay = _detail_title(model, derived)
    sheet = view_index(model).cite(detail_view_id(derived))
    lines = [
        (model.plan.project.name, 13.0),
        (f"{title}  ·  {overlay}".strip().rstrip(" ·"), 8.0),
        (f"DETAIL {sheet}" if sheet else "", 7.0),
        ("Type:Haus — derived transition detail", 6.5),
    ]
    out: list = []
    z = y + h
    for content, size_pt in lines:
        if not content:
            continue
        z -= (size_pt + 4.0) / 72.0
        out.append(Text(anchor=(x, z), content=content, height_pt=size_pt,
                        layer="A-ANNO-TEXT", space="paper"))
    return out


def _title_block(model: ResolvedModel, derived: DerivedDetail, u: float,
                 z: float) -> list:
    """Project/attribution title, stacked upward from ``z`` so it clears the drawing."""
    title, overlay = _detail_title(model, derived)
    # bottom → top; anchors advance upward so every line sits above the cut.
    lines = [
        ("Type:Haus — derived transition detail", 1.4),
        (f"{title}  ·  {overlay}".strip().rstrip(" ·"), 2.0),
        (model.plan.project.name, 3.2),
    ]
    out: list = []
    y = z
    for content, height in lines:
        out.append(Text(anchor=(u, y), content=content, height=height,
                        layer="A-ANNO-TEXT"))
        y += height * 2.4
    return out


def detail_payload(model: ResolvedModel, key: str) -> dict | None:
    """Scene + annotations + notes for one detail key (server ``/detail`` + Pyodide)."""
    derived = next((d for d in derive_detail_slices(model) if d.key == key), None)
    if derived is None:
        return None
    scene, findings = build_detail(model, derived)
    tr = derived.transition
    notes_path = _notes_path(model, derived)
    return {
        "key": key,
        "scene": with_table_fills(scene.model_dump(mode="json")),
        "annotations": _annotation_specs(model, derived),
        "notes": getattr(tr, "notes", None) if tr is not None else None,
        "notes_markdown": (notes_path.read_text(encoding="utf-8")
                          if notes_path is not None else None),
        "findings": [{"check_id": f.check_id, "message": f.message} for f in findings],
    }
