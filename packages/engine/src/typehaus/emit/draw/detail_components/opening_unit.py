"""The unit in an opening detail, and the strings that place it (C7-E4, O4-004, O3-010).

The wall cut stops at the rough opening; the product standing in it is the opening's own
resolved geometry (frame, glass, leaf, sill, casing) and its stool, sliced at the detail's
station exactly as the 3D model builds them. The strings read the same pieces: R.O.,
frame height and sill rise off ``WindowSeat``, the threshold off the doorway's floors.
"""

from __future__ import annotations

from typehaus.emit.draw.detail_components.geometry import (
    closed_region,
    condition_opening,
    outboard_is_high,
    wall_cut_bounds_m,
)
from typehaus.emit.draw.detail_components.opening_cover import (
    cover_note,
    example_mark,
    frame_depth_text,
    is_enlarged,
    key_peers,
)
from typehaus.emit.draw.detail_components.stack_dimensions import dim, dim_text
from typehaus.emit.draw.detail_enlarged import stand_off
from typehaus.emit.draw.lineweights import PROFILE
from typehaus.emit.draw.scene import IRNode, Text
from typehaus.emit.draw.view_index import view_index
from typehaus.model.millwork import TrimStandard
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, slice_part

#: Drawn fill per product material key; anything else draws as the dark exterior trim.
_PATTERN = {"glass": ("glass", "glass"), "door_frame": ("spf", "lumber"),
            "door_leaf": ("spf", "lumber"), "lumber": ("spf", "lumber")}


def unit_profiles(model, opening, direction: str, station: float) -> list[tuple]:
    """``(key, material_key, outline_in)`` for every product piece the cut crosses."""
    if model.geometry is None:
        return []
    plane = CutPlane(axis=direction, station_m=station)
    # The door's own casing is cut at its head too (O2-109): jamb, reveal and casing read
    # together, as the TrimStandard derives them.
    owners = [(opening.uid, None),
              *((s.uid, None) for s in model.window_stools if s.window_ref == opening.tag),
              *((c.uid, "casing") for c in model.door_casings if c.opening_uid == opening.uid)]
    out = []
    for uid, label in owners:
        element = model.geometry.by_uid(uid)
        for part in element.parts if element is not None else ():
            if part.key.startswith("hardware"):
                continue
            for profile in slice_part(part, plane):
                out.append((label or part.key, part.material_key,
                            [(u / M_PER_IN, z / M_PER_IN) for u, z in profile.outline]))
    return out


def _clipped(points, crop) -> list:
    """The profile's rings inside the crop: a door leaf runs the full R.O., a crop does not."""
    from shapely.geometry import Polygon, box

    (cu0, cz0), (cu1, cz1) = crop
    window = box(min(cu0, cu1) / M_PER_IN, min(cz0, cz1) / M_PER_IN,
                 max(cu0, cu1) / M_PER_IN, max(cz0, cz1) / M_PER_IN)
    shape = Polygon(points)
    if not shape.is_valid:
        shape = shape.buffer(0)
    piece = shape.intersection(window)
    parts = getattr(piece, "geoms", [piece])
    return [list(g.exterior.coords)[:-1] for g in parts
            if g.geom_type == "Polygon" and not g.is_empty]


def unit_nodes(model, opening, crop, direction: str, station: float) -> list[IRNode]:
    """The product cut: frame and casing dark, glass blue, a door's wood leaf and stool."""
    nodes: list[IRNode] = []
    for key, material, points in unit_profiles(model, opening, direction, station):
        fill, pattern = _PATTERN.get(material, ("metal-dark", "metal"))
        for ring in _clipped(points, crop):
            nodes += closed_region(ring, f"opening-unit-{key.split(':')[0]}", fill, pattern,
                                   lineweight=PROFILE)
    return nodes


def _bounds(profiles, keys) -> tuple[float, float, float, float] | None:
    pts = [p for key, _m, points in profiles if key.split(":")[0] in keys for p in points]
    if not pts:
        return None
    return (min(u for u, _z in pts), min(z for _u, z in pts),
            max(u for u, _z in pts), max(z for _u, z in pts))


def _ro_range_note(model, derived, opening, printed: bool) -> list[str]:
    """O1-006: one detail stands for every opening keyed on it; say when they differ."""
    heights = sorted({round(o.height_m / M_PER_IN * 16) / 16
                      for o in key_peers(model, derived, opening)})
    if len(heights) < 2:
        return []
    schedule = view_index(model).cite(
        "schedule.doors" if opening.is_door else "schedule.windows")
    low, high = dim_text(heights[0]), dim_text(heights[-1])
    if printed:
        return [f"Rough openings in this wall are {low} to {high} high"
                + (f", see {schedule}." if schedule else ".")]
    return [f"R.O. HEIGHTS IN THIS ASSEMBLY {low} – {high}"
            + (f": SEE {schedule}" if schedule else "")]


def _casing_note(model, opening, printed: bool) -> list[str]:
    """The cut casing's stock and reveal, off its derived record and the TrimStandard."""
    casing = next((c for c in model.door_casings if c.opening_uid == opening.uid), None)
    standard = model.plan.standard(TrimStandard)
    if casing is None or standard is None:
        return []
    size = (f"{dim_text(casing.thickness_m / M_PER_IN)} x "
            f"{dim_text(casing.casing_width_m / M_PER_IN)}")
    reveal = dim_text(standard.reveal.meters / M_PER_IN)
    if printed:
        stock = " ".join(w.upper() if w in ("pvc", "mdf", "pt") else w
                         for w in casing.material_ref.split("-"))
        return [f"Casing {size} {stock}, {reveal} reveal to the jamb."]
    return [f"CASING {size} {casing.material_ref}, {reveal} REVEAL TO JAMB"]


def _garage_casing_note(model, opening) -> list[str]:
    """The casing on the far face of a door behind a garage's board."""
    from typehaus.emit.draw.schedules.component_words import material_name
    from typehaus.resolve.lining_openings import lined_openings

    placement = opening.doorway.exterior_placement if opening.doorway else None
    if placement is None or opening.tag not in lined_openings(model):
        return []
    spec = placement.specification
    return [f"Garage side: {dim_text(spec.casing_thickness.inches)} x "
            f"{dim_text(spec.casing_width.inches)} "
            f"{material_name(model, spec.exterior_material_ref)} casing over the edge of the "
            "gypsum board. This door needs no weather flashing."]


def _exterior_reference(model, derived, opening) -> list[str]:
    """Where a liner recipe's exterior head and sill are drawn, numbered from the set."""
    from typehaus.emit.draw.callouts import detail_view_id
    from typehaus.emit.draw.detail_components.opening_cover import borrowed_detail
    from typehaus.emit.draw.detail_enlarged import enlarged_details

    other = borrowed_detail(model, derived)
    if other is None:
        return []
    index = view_index(model)
    parts = [f"{child.part} {ref}" for child in enlarged_details(model, other)
             if (ref := index.ref(detail_view_id(child))) is not None]
    if not parts:
        return []
    depth = frame_depth_text(model, opening)
    own = f"; {depth} frame" if depth else ""
    return [f"Exterior {', '.join(parts)}{own}."]


def _under_notes(lines: list[str], crop) -> list[IRNode]:
    """Notes under the drawing, beside its caption, one per line."""
    (cu0, cz0), (cu1, cz1) = crop
    u, z = min(cu0, cu1) / M_PER_IN, min(cz0, cz1) / M_PER_IN - 10.0
    return [Text(anchor=(u, z - 4.0 * index), content=line, height_pt=6.5,
                 layer="A-ANNO-DIMS") for index, line in enumerate(lines)]


def opening_strings(model, derived, host, crop, direction: str, station: float,
                    part: str | None = None, printed: bool = False) -> list[IRNode]:
    """R.O. outboard; frame and sill rise (window) or threshold (door) inboard.

    ``part`` is ``"head"``/``"sill"`` on an enlarged child, which takes only its own end.
    """
    opening = condition_opening(model, derived.condition)
    lo, hi = wall_cut_bounds_m(host, direction, station) if host is not None else (None, None)
    if opening is None or hi is None:
        return []
    lo, hi = lo / M_PER_IN, hi / M_PER_IN
    sill = (host.base_ref_z_m + opening.sill_m) / M_PER_IN
    head = sill + opening.height_m / M_PER_IN
    high = outboard_is_high(host, direction, station)
    out_u, in_u = (hi + 3.0, lo - 3.0) if high is not False else (lo - 3.0, hi + 3.0)
    profiles = unit_profiles(model, opening, direction, station)
    frame = _bounds(profiles, {"frame"})
    sign = 1.0 if high is not False else -1.0  # outboard
    nodes: list[IRNode] = []
    notes: list[str] = []

    def _differs(name: str, of: str = "") -> str:
        """The drawn unit's mark, where the openings here differ in this measure."""
        def value(o):
            found = getattr(getattr(o, of, None) if of else o, name, None)
            return None if found is None else round(found / M_PER_IN * 16)
        return example_mark(model, derived, opening, value)

    if part is None:
        ro = f"{dim_text(head - sill)} R.O."
        nodes.append(dim((out_u, sill), (out_u, head), 0.0, ro + _differs("height_m")))
        notes += [*cover_note(model, derived, opening),
                  *_ro_range_note(model, derived, opening, printed),
                  *_casing_note(model, opening, printed),
                  *_garage_casing_note(model, opening),
                  *_exterior_reference(model, derived, opening)]
    if frame is not None and (opening.kind == "window" or part == "head"):
        whose = {"frame": example_mark(model, derived, opening),
                 "height": _differs("height_m"), "shim": _differs("head_drop_m", "window_seat"),
                 "rise": _differs("sill_rise_m", "window_seat")}
        nodes += _window_strings(opening, host, frame, profiles, part, out_u, sign, sill,
                                 head, direction, station, whose)
    # A door with an enlarged sill takes its threshold there, where 1" is legible.
    enlarged = part is None and is_enlarged(derived)
    if opening.is_door and (part == "sill" or (part is None and not enlarged)):
        strings, said = _threshold_strings(
            opening, profiles, in_u, out_u, example_mark(model, derived, opening, _rises),
            compact=part is None, printed=printed)
        nodes += strings
        notes += said
    return nodes + _under_notes(notes, crop)


#: How far a short string's label slides off it, model inches (3" = 1'-0"): into the open
#: R.O. (down from a head, up from a sill), clear of the wall the layer ladder labels.
_SLIDE_IN = 4.5


def _window_strings(opening, host, frame, profiles, part, out_u, sign, sill, head,
                    direction, station, whose: dict[str, str]) -> list[IRNode]:
    """Frame height on the whole opening; shim/rise, frame depth and mount plane enlarged.

    Enlarged strings sit in the glass zone (below a head frame, above a sill frame), the
    one place in the crop with no wall to print over. ``whose`` marks a string that is the
    drawn unit's own and not every opening's here."""
    from typehaus.emit.draw.detail_components.geometry import (
        face_of,
        layer_intervals,
        outermost_with_function,
    )

    f_lo, f_bot, f_hi, f_top = frame
    slide, off, step = (v * stand_off() for v in (_SLIDE_IN, 2.5, 3.0))
    if part is None:
        u = out_u + sign * 7.0
        text = f"{dim_text(f_top - f_bot)} frame{whose['height']}"
        return [dim((u, f_bot), (u, f_top), 0.0, text)]
    if part == "head" and head - f_top < 1.0 / 16.0 and opening.is_door:
        # The leaf hangs below the head frame: the label slides outboard, off the leaf.
        z = f_bot - off
        return [dim((f_lo, z), (f_hi, z), 0.0, f"{dim_text(f_hi - f_lo)} frame{whose['frame']}",
                    along=sign * ((f_hi - f_lo) / 2.0 + slide))]
    mid = (sill + head) / 2.0
    end = [p for _k, _m, points in profiles if _k.startswith("frame")
           and (sum(z for _u, z in points) / len(points) > mid) == (part == "head")
           for p in points]
    if not end:
        return []
    f_lo, f_hi = min(u for u, _z in end), max(u for u, _z in end)
    f_bot, f_top = min(z for _u, z in end), max(z for _u, z in end)
    if part == "head":
        nodes = [dim((out_u, f_top), (out_u, head), 0.0,
                     f"{dim_text(head - f_top)} head shim{whose['shim']}", along=-slide)]
        z = f_bot - off
    else:
        nodes = [dim((out_u, sill), (out_u, f_bot), 0.0,
                     f"{dim_text(f_bot - sill)} sill rise{whose['rise']}", along=slide)]
        z = f_top + off - 0.5
    nodes.append(dim((f_lo, z), (f_hi, z), 0.0, f"{dim_text(f_hi - f_lo)} frame{whose['frame']}"))
    seat = opening.window_seat
    sheath = outermost_with_function(layer_intervals(host, direction, station), "sheathing")
    if seat is not None and seat.outer_m is not None and sheath is not None:
        mount = f_hi if sign > 0 else f_lo
        face = face_of(sheath, sign > 0, outer=True)
        zz = z - step if part == "head" else z + step - 0.5
        nodes.append(dim((mount, zz), (face, zz), 0.0,
                         f"{dim_text(abs(face - mount))} mount plane to sheathing"))
    return nodes


def _rises(opening) -> tuple | None:
    """A catalog sill's crest above the floor each side, for telling two doorways apart."""
    doorway = opening.doorway
    crest = getattr(getattr(doorway, "exterior_placement", None), "threshold_crest_z_m", None)
    if crest is None:
        return None
    return tuple(sorted(round((crest - f.deck_top_m) / M_PER_IN * 16 - f.finish_in * 16)
                        for f in doorway.adjacent_floors))


def _threshold_strings(opening, profiles, in_u: float, out_u: float, whose: str = "",
                       compact: bool = False,
                       printed: bool = False) -> tuple[list[IRNode], list[str]]:
    """O3-010: threshold top above the landing and above the finished floor inside, and
    (``compact``) the note naming them."""
    tops = [z for key, _m, points in profiles if "threshold" in key for _u, z in points]
    doorway = opening.doorway
    placement = getattr(doorway, "exterior_placement", None)
    crest = getattr(placement, "threshold_crest_z_m", None)
    if not tops and crest is not None:  # a catalog sill (Endura): its nominal crest
        tops = [crest / M_PER_IN]
    if not tops or doorway is None or not doorway.adjacent_floors:
        return [], []
    top = max(tops)
    floors = sorted(doorway.adjacent_floors,
                    key=lambda f: f.deck_top_m + f.finish_in * M_PER_IN)
    nodes: list[IRNode] = []
    said: list[str] = []
    # Whole-opening: a column past the R.O. string, which it would overlap at the sill.
    step = (7.0 if out_u < in_u else -7.0) if compact else 0.0
    for floor, u in ((floors[0], out_u - step), (floors[-1], in_u)):
        finished = floor.deck_top_m / M_PER_IN + floor.finish_in
        if top - finished > 1.0 / 16.0:
            landing = floor is floors[0]
            text = dim_text(top - finished)
            if printed:
                said.append(f"{text} above the {'landing' if landing else 'finished floor'}")
                label = f"{text} threshold above {'landing' if landing else 'floor'}"
            else:
                where = "landing" if landing else "fin. floor"
                said.append(f"{text} ABOVE {where.upper()}")
                label = f"{text} thr. above {where}"
            # At the whole-opening scale a 7" string holds only its number; the note says
            # what it measures (O3-108). An enlarged sill has room for the words.
            nodes.append(dim((u, finished), (u, top), 0.0, text, along=3.0) if compact else
                         dim((u, finished), (u, top), 0.0, label + whose,
                             along=5.0))
    if not (compact and said):
        return nodes, []
    crest_text = ", ".join(said) + whose
    return nodes, [f"Threshold crest: {crest_text}." if printed else
                   f"THRESHOLD CREST {crest_text}"]
