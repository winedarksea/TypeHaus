"""Sauna detail vocabulary — the liner base, and the room-scale fit-out.

References: ``sauna_basement_wall_detail_ifc.png`` and ``sauna_shower_basement_detail_ifc.png``.
Liner/wet-floor dimensions come from ``saunashowerdetail.json`` via ``config``;
seating, heater and finished ceiling are cut from resolved placements.

Two scales live here, and the distinction is what keeps them from drawing in the wrong crop:

* **Per wall** — ``sauna_liner_base``: the bottom 6" of the hot-side liner is fiber-cement
  baseboard rather than furring + T&G, flashed at its top, with the liquid floor membrane
  run up its face.
* **Per room** — placed benches, heater body and finished ceiling. These read the sauna's
  interior u-span between the innermost faces of the walls the cut crosses, plus the floor slab
  in frame, and draw once for the room.

Both self-gate on their subject being genuinely cut, so a wall-top junction crop gets nothing
while a floor-to-ceiling sauna section gets the full room.
"""

from __future__ import annotations

from typehaus.emit.draw.detail_components import config as cfg
from typehaus.emit.draw.detail_components.geometry import (
    flashing_nodes,
    layer_intervals,
    path_from_steps,
    rect_region,
    slab_at_junction,
    wall_cut_bounds_m,
    wall_in_frame,
)
from typehaus.emit.draw.detail_components.sauna_seating import (
    sauna_benches,
    sauna_finished_ceilings_in_cut,
    sauna_heaters_in_cut,
)
from typehaus.emit.draw.lineweights import LIGHT, PROFILE
from typehaus.emit.draw.scene import IRNode
from typehaus.emit.draw.section_cavity import opening_splits
from typehaus.quantities import M_PER_IN
from typehaus.resolve.sauna_rooms import sauna_walls

_TOE_IN = 12.0   #: a flush footing's toe past the liner it stands under


def sauna_liner_base(model, wall, crop, direction, station) -> list[IRNode]:
    """Fiber-cement baseboard + flashing + up-turned floor membrane at the liner base.

    A sauna's hot side runs wet at the floor, and T&G cedar sitting in that water rots. The
    bottom 6" is therefore fiber cement, flashed at its head so water sheds out of the wall
    rather than behind the liner, with the floor membrane returned up its face.
    """
    if (bands := _liner_bands(layer_intervals(wall, direction, station))) is None:
        return []
    liner, furring = bands
    lo, hi = min(liner[0], furring[0]), max(liner[1], furring[1])
    in_sign = 1.0 if liner[0] < furring[0] else -1.0  # toward the wall core, away from the room
    hot_face = lo if in_sign > 0 else hi
    # The floor slab stops at a flush footing, whose toe carries the floor on to the wall.
    slab = next((found for toe in (0.0, _TOE_IN) if (found := slab_at_junction(
        model, crop, direction, station, (hot_face - in_sign * toe) * M_PER_IN))), None)
    if slab is None:
        return []
    slab_top = slab.z1_m / M_PER_IN
    board_top = slab_top + cfg.SAUNA_BASEBOARD_IN
    openings = [op for op in model.openings if op.host_wall == wall.tag]
    if any(void for _z0, _z1, void in opening_splits(
            wall, openings, direction, station, slab.z1_m, board_top * M_PER_IN)):
        return []   # a doorway

    nodes = rect_region(lo, slab_top, hi, board_top,
                        "sauna-baseboard", "fiber-cement", "metal", lineweight=PROFILE)
    band_width = abs(hi - lo)
    flash = path_from_steps((hot_face - in_sign * band_width,
                             board_top + cfg.SAUNA_FLASH_IN),
                            [(in_sign * band_width, 0.0),
                             (0.0, -cfg.SAUNA_FLASH_IN * 2.0)])
    nodes += flashing_nodes(flash, tag="sauna-baseboard-flashing")
    nodes += rect_region(hot_face, slab_top, hot_face - in_sign * cfg.SAUNA_MEMBRANE_IN,
                         board_top, "sauna-membrane", "air-barrier", "membrane",
                         lineweight=LIGHT)
    return nodes


def _liner_bands(intervals: dict):
    """The boards of the liner and the furring they are nailed to, whichever face of the wall
    is the hot one: the gypsum on the other face is a finish too."""
    pairs = [(max(a[0], b[0]) - min(a[1], b[1]), a, b) for a in intervals.values()
             for b in intervals.values() if a[2] == "finish" and b[2] == "furring"
             and a[1] - a[0] > 0.1]
    apart, liner, furring = min(pairs, key=lambda pair: pair[0], default=(1e9, None, None))
    return (liner, furring) if apart < 0.3 else None


# --- room scale ---------------------------------------------------------------

def sauna_room_interval(walls, direction: str, station: float):
    """Interior u-span (inches) between the innermost faces of the two sauna walls cut."""
    spans: list[tuple[float, float]] = []
    for wall in walls:
        lo, hi = wall_cut_bounds_m(wall, direction, station)
        if lo is not None:
            spans.append((lo / M_PER_IN, hi / M_PER_IN))
    if len(spans) < 2:
        return None
    spans.sort(key=lambda s: (s[0] + s[1]) / 2.0)
    u_lo = spans[0][1]   # inner (high) face of the leftmost wall
    u_hi = spans[-1][0]  # inner (low) face of the rightmost wall
    if u_hi - u_lo < cfg.SAUNA_MIN_ROOM_WIDTH_IN:
        return None
    return u_lo, u_hi


def build_sauna_room_components(model, walls, crop, direction, station) -> list[IRNode]:
    """Per-room sauna vocabulary: the placed benches, heater and finished ceiling. The floor's
    fall is cut as modelled."""
    interval = sauna_room_interval(walls, direction, station)
    if interval is None:
        return []
    u_lo, u_hi = interval
    (cu0, _cz0), (cu1, _cz1) = crop
    crop_lo, crop_hi = min(cu0, cu1) / M_PER_IN, max(cu0, cu1) / M_PER_IN
    if u_hi <= crop_lo or u_lo >= crop_hi:  # room interior not in frame
        return []
    floor = slab_at_junction(model, crop, direction, station,
                             (u_lo + u_hi) / 2.0 * M_PER_IN)
    if floor is None:
        return []
    nodes: list[IRNode] = []
    nodes += sauna_benches(model, direction, station)
    nodes += sauna_heaters_in_cut(model, direction, station)
    nodes += sauna_finished_ceilings_in_cut(model, direction, station)
    return nodes


def sauna_components(model, walls, crop, direction, station) -> list[IRNode]:
    """Everything the sauna draws for a cut that crosses ``walls`` — per wall, then per room."""
    from typehaus.emit.draw.detail_components.wall_base import slab_thermal_break

    nodes: list[IRNode] = []
    for wall in walls:
        nodes += sauna_liner_base(model, wall, crop, direction, station)
        nodes += slab_thermal_break(model, wall, crop, direction, station)
    if walls:
        nodes += build_sauna_room_components(model, walls, crop, direction, station)
    return nodes


def sauna_overlay_for_slice(model, view) -> list[IRNode]:
    """Sauna vocabulary for an authored floor-section ``Slice`` (documentation-only path).

    The authored-Slice pipeline (``section.build_section``) bypasses the derived
    detail-component machinery, so a hand-authored sauna floor section would otherwise get
    none of the liner base, thermal break or room-scale vocabulary. Self-gated on sauna walls
    actually being in the cut, so it adds nothing to a non-sauna Slice and never mutates
    construction geometry.
    """
    if view.crop is None or view.cut_origin is None:
        return []
    direction = view.cut_direction or "x"
    station = view.cut_origin.xy_m[1] if direction == "x" else view.cut_origin.xy_m[0]
    crop = (view.crop[0].xy_m, view.crop[1].xy_m)
    walls = [w for w in sauna_walls(model) if wall_in_frame(w, direction, station, crop)]
    return sauna_components(model, walls, crop, direction, station) if walls else []
