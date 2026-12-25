"""A deck that hands its lateral load to its neighbour — the joint, the receiver, its walls.

``lateral_system`` grades a deck against the lines standing UNDER it. A canopy on pinned
posts has, in one direction or both, no line of its own: its ``DiaphragmSpec.delivers_to``
names the structure it is tied to, and this module grades every part of that path at 100%
of the deck-level shear, with no stiffness judgement across the joint and no relief
credited (``notes/canopy_garage_diaphragm.md``'s envelope):

* **open front** — SDPWS 4.2.5.2, ``L'`` and ``L'/W'``, where the deck is held on one edge;
* **the joint** — continuous deck boundary nailing for along-joint shear, installed axial
  strap ratings for across-joint tension and the rotation couple, and wood beneath both
  nail groups with its local connection to the deck;
* **the plate clips** — the receiving roof's frame into the wall under it;
* **the receiving roof** — its unit-shear INCREMENT, lever rule on the resultant, and its
  span-to-depth;
* **each receiving line** — the delivered shear over its SURPLUS braced length (IRC
  R301.1.3) at its authored SDPWS 4.3A row, and the overturning at the line's authored
  hold-down, no dead load credited.

Every reference must resolve and the geometry must agree; otherwise the row is refused and
the reason goes in ``missing`` by name — a delivery with a part missing is not graded.

The open front's chord force, its couple into the far lines and its drift N/A are
``open_front``'s (``notes/canopy_west_band.md`` §6).

**Oracle.** ``houses/catlin/notes/canopy_garage_diaphragm.md`` §3 and §4;
``tests/test_diaphragm_delivery_calcs.py`` reproduces it.
"""

from __future__ import annotations

from typing import Any

from typehaus.engineering import delivery_working as DW
from typehaus.engineering import lateral_working as W
from typehaus.engineering.canopy_service import DRY_UNDER_ROOFING
from typehaus.engineering.item import LimitState, Quantity
from typehaus.engineering.receiving_wall import DeliveryRows, _overturning, _surplus

_M_PER_FT = 0.3048

#: SDPWS-2015 §4.2.5.2 — the open-front limits for a one-story structure.
OPEN_FRONT_MAX_DEPTH_FT = 25.0
OPEN_FRONT_ASPECT_ONE_STORY = 1.0


def _xy_ft(element: Any) -> tuple[float, float] | None:
    position = getattr(element, "position", None)
    if position is None:
        return None
    x, y = position.xy_m
    return x / _M_PER_FT, y / _M_PER_FT


def _direction(axis: str) -> str:
    return "E-W" if axis == "x" else "N-S"


def delivery_rows(ctx: Any, element: Any, resolved_roof: Any, wind: Any,
                  shears: dict[str, float], resultants: dict[str, float],
                  collector_shares: dict[str, float] | None = None) -> DeliveryRows:
    """Every row a declared ``delivers_to`` owes.

    ``shears`` is the deck-level ASD shear per axis (the frame's own where cast columns
    share it, the pinned-post demand otherwise) and ``resultants`` where each resolves ACROSS
    the wind. Both are graded at 100% here whatever any column took.
    """
    from typehaus.engineering.lateral_lines import on_boundary, panel_runs_along
    from typehaus.model.spatial import Roof

    rows = DeliveryRows(collector_shares=dict(collector_shares or {}))
    delivery = element.diaphragm.delivers_to
    receiver = ctx.plan.by_tag(delivery.roof)
    if not isinstance(receiver, Roof) or receiver.diaphragm is None:
        rows.missing.append(
            f"the receiving roof `{delivery.roof}` with a DiaphragmSpec of its own: "
            + ("it does not resolve" if receiver is None else "it declares no diaphragm"))
        return rows
    receiver_resolved = next((r for r in ctx.model.roofs if r.tag == delivery.roof), None)
    rows.element_tags.append(delivery.roof)

    joints = [ctx.plan.by_tag(t) for t in delivery.joint_refs]
    clips = [ctx.plan.by_tag(t) for t in delivery.plate_clip_refs]
    for tag, part in (*zip(delivery.joint_refs, joints, strict=True),
                      *zip(delivery.plate_clip_refs, clips, strict=True)):
        if part is None:
            rows.missing.append(f"joint connector `{tag}` named by {element.tag}'s "
                                f"delivers_to — it does not resolve")
    if not joints:
        rows.missing.append(f"a joint: {element.tag}'s delivers_to names no connector across "
                            f"it, and a delivery with nothing drawn across the joint is a claim")
    if rows.missing:
        return rows

    walls: dict[str, Any] = {}
    for line in delivery.lines:
        wall = ctx.plan.by_tag(line.wall)
        if wall is None:
            rows.missing.append(f"receiving wall `{line.wall}` — it does not resolve")
            continue
        boundary = on_boundary(ctx, wall, resolved_roof)
        under = (line.wall in (receiver.bearing_refs or ())
                 or (receiver_resolved is not None
                     and on_boundary(ctx, wall, receiver_resolved)))
        if not (boundary or under):
            rows.missing.append(
                f"receiving wall `{line.wall}` in agreement with the geometry: it lies "
                f"neither on {element.tag}'s boundary nor under {delivery.roof}'s bearing")
            continue
        walls[line.wall] = (wall, line, boundary)
    if rows.missing:
        return rows
    rows.element_tags += sorted(walls)

    # ** THE JOINT'S LINE AND WHICH AXIS RUNS ALONG IT, read off the parts themselves. **
    stations = [xy for xy in (_xy_ft(j) for j in joints) if xy is not None]
    xs, ys = [p[0] for p in stations], [p[1] for p in stations]
    along = "x" if (max(xs) - min(xs)) >= (max(ys) - min(ys)) else "y"
    across = "y" if along == "x" else "x"
    joint_len = (max(xs) - min(xs)) if along == "x" else (max(ys) - min(ys))
    joint_at = (sum(ys) / len(ys)) if along == "x" else (sum(xs) / len(xs))
    if joint_len <= 0.0:
        rows.missing.append("a joint with length: its connectors stand on one station")
        return rows

    fx = [p[0] / _M_PER_FT for p in resolved_roof.footprint]
    fy = [p[1] / _M_PER_FT for p in resolved_roof.footprint]
    depth = (max(fy) - min(fy)) if along == "x" else (max(fx) - min(fx))
    width = (max(fx) - min(fx)) if along == "x" else (max(fy) - min(fy))
    if delivery.open_front:
        rows.states += [
            LimitState("open front, L'", depth, OPEN_FRONT_MAX_DEPTH_FT, "ft",
                       f"SDPWS-2015 §4.2.5.2 — the deck's dimension normal to its open side, "
                       f"{depth:.3f}', against 25'", **W.cw(W.GEOMETRY),
                       working=W.open_front_depth(depth, OPEN_FRONT_MAX_DEPTH_FT)),
            LimitState("open front, L'/W'", depth / width, OPEN_FRONT_ASPECT_ONE_STORY, "",
                       f"SDPWS-2015 §4.2.5.2, one-story: {depth:.3f}' / {width:.3f}'",
                       **W.cw(W.GEOMETRY),
                       working=W.open_front_aspect(depth, width, OPEN_FRONT_ASPECT_ONE_STORY))]

    spec = element.diaphragm
    v_along = shears.get(along, 0.0)
    v_across = shears.get(across, 0.0)
    rows.inputs += [Quantity(f"delivered_shear_{a}", shears.get(a, 0.0), "lb", 1.0)
                    for a in ("x", "y")]
    rows.states.append(LimitState(
        "joint boundary nailing, along", v_along / joint_len, spec.unit_shear_asd_plf, "plf",
        f"{spec.source}; {_direction(along)} {v_along:,.1f} lb along {joint_len:.2f}' of "
        f"joint, where the last bay lands on {delivery.roof}'s frame", **W.cw(W.WIND_ASD),
        working=W.joint_nailing(v_along, joint_len, spec.unit_shear_asd_plf,
                                _direction(along))))
    _straps(ctx, rows, joints, v_along, v_across, along, joint_at, joint_len,
            resultants.get(along), element)
    _clips(ctx, rows, clips, v_along, along)

    # ** THE RECEIVING LINES. ** Along the joint the boundary walls take it directly; across
    # it the receiving roof carries it to the walls parallel to it, by the lever rule.
    boundary = [(w, ln) for w, ln, on in walls.values() if on and panel_runs_along(ctx, w, along)]
    far = [(w, ln) for w, ln, on in walls.values()
           if not on and panel_runs_along(ctx, w, across)]
    total_len = 0.0
    readings = {}
    for _wall, line in boundary:
        reading = _surplus(ctx, rows, line.wall)
        if reading is not None:
            readings[line.wall] = reading
            total_len += reading[1] - reading[2]
    for wall, line in boundary:
        if line.wall in readings and total_len > 0.0:
            _, provided, required = readings[line.wall]
            share = v_along * (provided - required) / total_len
            _line_rows(ctx, rows, wall, line, share, readings[line.wall], along, True)
    if far:
        _receiving_roof(ctx, rows, receiver, receiver_resolved, far, v_across,
                        resultants.get(across), across)
    if delivery.open_front:
        from typehaus.engineering.open_front import open_front_rows

        far_readings = {ln.wall: r for _w, ln in far
                        if (r := _surplus(ctx, rows, ln.wall)) is not None}
        open_front_rows(ctx, rows, element, joints, v_along, along, far, far_readings)
        from typehaus.engineering.diaphragm_chord import chord_rows
        from typehaus.engineering.diaphragm_walls import wall_sum_rows

        chord_rows(ctx, rows, element, resolved_roof, joints, along, resultants.get(across),
                   far, far_readings)
        wall_sum_rows(ctx, rows, delivery.lines, [w for w, _l in far], along)

    rows.states.append(LimitState(
        "torsional stability, delivered", 0.0 if (boundary and len(far) >= 2) else 1.0, 1.0,
        "", f"the deck is held along its {_direction(along)} joint by "
            f"{', '.join(w.tag for w, _ in boundary) or 'no wall'} and across it through "
            f"{delivery.roof} by {', '.join(w.tag for w, _ in far) or 'nothing'}: two "
            f"directions and a couple, so the open front is not a mechanism",
        is_detailing=True))
    if delivery.differential_movement:
        rows.notes.append(f"DIFFERENTIAL MOVEMENT: {delivery.differential_movement}")
    if delivery.joint_attachment_missing:
        rows.missing.append(f"joint attachment for {element.tag}: "
                            f"{delivery.joint_attachment_missing}")
    rows.notes.append(
        f"THE ENVELOPE: {delivery.roof} and its walls are graded at 100% of the "
        f"deck-level shear ({v_along:,.1f} lb {_direction(along)}, {v_across:,.1f} lb "
        f"{_direction(across)}), and every panel on this deck is ALSO graded at 100% along "
        f"its own run. No stiffness judgement is made across a joint between two separately "
        f"founded structures, and no relief is credited to either path.")
    return rows


def _straps(ctx: Any, rows: DeliveryRows, joints: list[Any], v_along: float, v_across: float,
            along: str, joint_at: float, joint_len: float, resultant: float | None,
            element: Any) -> None:
    from typehaus.engineering.joint_attachment import (
        installed_strap_capacity,
        joint_attachment_rows,
    )
    from typehaus.hardware.catalog import allowable_for_model

    allowable = allowable_for_model(joints[0].size or "", ctx.plan)
    capacity = installed_strap_capacity(element.diaphragm.delivers_to,
                                       getattr(allowable, "uplift_lb", None))
    if allowable is None or capacity is None:
        rows.missing.append(f"a published allowable for the joint strap `{joints[0].size}`")
        return
    rows.strap_capacity_lb = capacity
    rated = rows.strap_rated_lb = allowable.uplift_lb
    delivery = element.diaphragm.delivers_to
    n = len(joints)
    cite = allowable.citation.split(":")[0]
    rows.states += [
        LimitState(f"{joints[0].size} joint straps, across", v_across / n, capacity, "lb",
                   f"{cite}; {v_across:,.1f} lb of strap tension over {n} straps; "
                   f"capacity reduced for the installed end nail schedule; the straps are "
                   f"{DRY_UNDER_ROOFING}", **W.cw(W.WIND_ASD),
                   working=DW.strap_across(v_across, n, delivery, rated, capacity))]
    if resultant is None:
        joint_attachment_rows(ctx, rows, element, joints, along, v_across / n,
                              parts=(v_across / n, None, None))
        return
    # The along-joint resultant sits off the joint; the strap line closes the couple.
    index = 0 if along == "x" else 1
    stations = [p.position.xy_m[index] / _M_PER_FT for p in joints]
    centre = sum(stations) / n
    second = sum((s - centre) ** 2 for s in stations)
    lever = abs(joint_at - resultant)
    couple = v_along * lever
    worst = couple * max(abs(s - centre) for s in stations) / second if second else 0.0
    rows.inputs.append(Quantity("joint_couple_lb_ft", couple, "lb-ft", 1.0))
    rows.states.append(LimitState(
        f"{joints[0].size} joint straps, rotation couple", worst, capacity, "lb",
        f"the {_direction(along)} resultant stands {lever:.3f}' off the joint, M = "
        f"{v_along:,.1f} x {lever:.3f} = {couple:,.1f} lb-ft, taken as a linear couple over "
        f"the strap stations (sum x^2 = {second:.1f} ft2); the straps are {DRY_UNDER_ROOFING}",
        **W.cw(W.WIND_ASD),
        working=DW.strap_rotation(v_along, lever, couple, second,
                                  max(abs(s - centre) for s in stations), worst, delivery,
                                  rated, capacity)))
    chord_bound = couple / joint_len
    joint_attachment_rows(ctx=ctx, rows=rows, element=element, joints=joints,
                          along=along, demand=v_across / n + max(worst, chord_bound),
                          parts=(v_across / n, worst, chord_bound))


def _clips(ctx: Any, rows: DeliveryRows, clips: list[Any], v_along: float,
           along: str) -> None:
    from typehaus.hardware.catalog import allowable_for_model

    if not clips:
        rows.notes.append("NO PLATE CLIPS are named: the receiving frame's own bearing on the "
                          "wall is the only path from the joint into the wall, and it is not "
                          "graded")
        return
    allowable = allowable_for_model(clips[0].size or "", ctx.plan)
    values = [v for v in (getattr(allowable, "lateral_f1_lb", None),
                          getattr(allowable, "lateral_f2_lb", None)) if v]
    if allowable is None or not values:
        rows.missing.append(f"a published lateral allowable for the plate clip `{clips[0].size}`")
        return
    rows.states.append(LimitState(
        f"{clips[0].size} plate clips, frame into wall", v_along / len(clips), min(values), "lb",
        f"{allowable.citation}; {_direction(along)} {v_along:,.1f} lb over {len(clips)} "
        f"clips at the LOWER of the two published directions, so no direction needs knowing. "
        f"{allowable.fasteners}", **W.cw(W.WIND_ASD),
        working=DW.plate_clips(v_along, len(clips), clips[0].size, min(values))))


def _line_rows(ctx: Any, rows: DeliveryRows, wall: Any, line: Any, force: float,
               reading: tuple[str, float, float], axis: str, overturning: bool) -> None:
    line_tag, provided, required = reading
    surplus = provided - required
    rows.inputs.append(Quantity(f"receiving_{line.wall}_lb", force, "lb", 1.0))
    rows.states.append(LimitState(
        f"{line.wall} delivered shear on the surplus", force / surplus if surplus > 0 else
        float("inf"), line.unit_shear_asd_plf, "plf",
        f"{line.source}; IRC R301.1.3 — {line_tag} keeps its R602.10 grade for its own "
        f"building, and the {_direction(axis)} {force:,.1f} lb delivered is graded on the "
        f"{surplus:.3f}' of surplus ({provided:.3f}' provided less {required:.3f}' required)",
        **W.cw(W.WIND_ASD),
        working=DW.line_shear(force, provided, required, surplus,
                              force / surplus if surplus > 0 else float("inf"),
                              line.unit_shear_asd_plf, line.wall)))
    if overturning:
        _overturning(ctx, rows, wall, force, provided)


def _receiving_roof(ctx: Any, rows: DeliveryRows, receiver: Any, resolved: Any,
                    far: list[tuple[Any, Any]], shear: float, resultant: float | None,
                    axis: str) -> None:
    """The receiving deck's unit-shear increment and its lines, lever rule on the resultant."""
    from typehaus.engineering.diaphragm_basis import (
        DIAPHRAGM_ASPECT_BLOCKED,
        DIAPHRAGM_ASPECT_UNBLOCKED,
    )
    from typehaus.engineering.lateral_lines import _ends_ft, panel_geometry_ft

    if resolved is None or resultant is None or len(far) < 2:
        rows.missing.append(
            f"two receiving lines under {receiver.tag} and a resultant to split between "
            f"them — a single line cannot take a load it does not stand under")
        return
    index = 0 if axis == "y" else 1
    placed = []
    for wall, line in far:
        ends = _ends_ft(ctx, wall)
        placed.append(((ends[0][index] + ends[1][index]) / 2.0, wall, line))
    placed.sort(key=lambda row: row[0])
    (lo, w_lo, l_lo), (hi, w_hi, l_hi) = placed[0], placed[-1]
    span = hi - lo
    if span <= 0.0:
        return
    to_hi = shear * (resultant - lo) / span
    to_lo = shear - to_hi
    # The depth is the receiving WALLS' own length — the boundary the shear enters them
    # along — not the roof's footprint, whose overhang carries no boundary shear.
    lengths = [panel_geometry_ft(ctx, w)[0] for w, _ in far if panel_geometry_ft(ctx, w)]
    depth = min(lengths) if lengths else 0.0
    if depth <= 0.0:
        return
    spec = receiver.diaphragm
    limit = DIAPHRAGM_ASPECT_BLOCKED if spec.blocked else DIAPHRAGM_ASPECT_UNBLOCKED
    rows.states += [
        LimitState(f"{receiver.tag} unit-shear increment", max(to_hi, to_lo) / depth,
                   spec.unit_shear_asd_plf, "plf",
                   f"{spec.source}; the {_direction(axis)} {shear:,.1f} lb enters along its "
                   f"edge at {resultant:.3f}' and splits by the lever rule, {to_lo:,.1f} lb "
                   f"to {w_lo.tag} and {to_hi:,.1f} lb to {w_hi.tag}, over {depth:.2f}' of "
                   f"depth. The INCREMENT — its own roof shear is the prescriptive path's",
                   **W.cw(W.WIND_ASD),
                   working=DW.roof_increment(shear, resultant, lo, hi, to_hi, to_lo, depth,
                                             max(to_hi, to_lo) / depth,
                                             spec.unit_shear_asd_plf, receiver.tag)),
        LimitState(f"{receiver.tag} span-to-depth", span / depth, limit, "",
                   f"SDPWS Table 4.2.4, {'blocked' if spec.blocked else 'unblocked'}: "
                   f"{span:.2f}' between {w_lo.tag} and {w_hi.tag} over {depth:.2f}'",
                   is_detailing=True, **W.cw(W.GEOMETRY),
                   working=W.deck_aspect(span, depth, limit, spec.blocked))]
    for wall, line, force in ((w_lo, l_lo, to_lo), (w_hi, l_hi, to_hi)):
        reading = _surplus(ctx, rows, line.wall)
        if reading is not None:
            _line_rows(ctx, rows, wall, line, force, reading, axis, False)
