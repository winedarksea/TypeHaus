"""The rainscreen cavity drains, vents and is insect-tight at its base, heads and band.

Base: an open air and water path under the raised steel trim, through a screen of 1/8" holes,
at the net free area DIN 18516-1 asks of an inlet; no KDAT on the aluminium; the Z, screen
and EPDM where the detail puts them. Heads: a cap floors the cavity and drains over the head
trim; a non-metal rainscreen's head takes a Z drip flashing instead (``rainscreen_drip_head``).
Band: the BBD75 outlet strip's net free area. A panel end hangs at most 1/8" over solid metal
trim, or sits on a perforated strip (``notes/metal_trim_kit.md``). Hole size and open fraction
are read off the screen's Material. The slot is graded off the trim and EPDM; a panel bottom is
graded against the trim or strip under it.
"""

from __future__ import annotations

from typehaus.checks.integrity.cladding_trim_runs import spans_cover
from typehaus.checks.integrity.rainscreen_drip_head import CITE as DRIP_CITE
from typehaus.checks.integrity.rainscreen_drip_head import grade_drip_head
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import failed, not_applicable, passed, unknown
from typehaus.quantities import M_PER_IN
from typehaus.resolve.opening_head_drip import DRIP_HEAD_PRODUCT
from typehaus.resolve.rainscreen_closures import (
    BASE_SCREEN_PRODUCT,
    BUG_SCREEN_HEIGHT_IN,
    MIN_NET_FREE_AREA_CM2_PER_M,
    base_flashing_spec,
    base_run_spans,
    cavity_base_run,
    net_free_area_cm2_per_m,
    opening_head_spans,
    pan_top_z,
    screens_rainscreen_base,
)
from typehaus.resolve.rainscreen_strips import (
    BAND_OUTLET_PRODUCT,
    PANEL_END_GAP_IN,
    STRIP_PRODUCT,
    band_screen_spans,
    base_foot_drop_m,
    panel_hangs,
)

CAVITY = "integrity.rainscreen_cavity"
_TOL = 1e-6
_MAX_HOLE_IN = 0.125
_CITE = "metal_trim_kit.md, Wall base stack; DIN 18516-1 (50 cm2/m)"
_HEAD_CITE = "opening_flashing_spec.md §4; IRC R703.4"
#: Categories of the girt band's wood: the girts, the blocks, the head and sill courses.
_GIRT_WOOD = {"strapping", "truss_block", "truss_blocking"}
_ALUMINIUM = {BASE_SCREEN_PRODUCT, STRIP_PRODUCT, BAND_OUTLET_PRODUCT}


def _offsets(piece, n):
    return [x * n[0] + y * n[1] for x, y, _ in piece.body_mesh.positions]


def _along(piece, d):
    stations = [x * d[0] + y * d[1] for x, y, _ in piece.body_mesh.positions]
    return min(stations), max(stations)


def _mine(model, host, products):
    return [s for s in model.solids if s.host_ref == host and s.product in products
            and s.body_mesh is not None]


def perforation(model, pieces):
    """``(hole in, open fraction)`` authored on the pieces' Material, or None if unstated."""
    tags = {p.material for p in pieces}
    if len(tags) != 1:
        return None
    material = model.plan.library.material(next(iter(tags)) or "")
    if material is None or material.perforation_hole_in is None \
            or material.open_area_fraction is None:
        return None
    return material.perforation_hole_in, material.open_area_fraction


def _unstated(tag, what):
    return unknown(CAVITY, f"{tag}: the {what} Material states no perforation_hole_in and "
                   "open_area_fraction, so its insect-tightness and net free area are unread",
                   (tag,), code=_CITE)


def _base(model):
    findings, graded, areas, boxed = [], 0, [], []
    for wall in model.walls:
        run = cavity_base_run(model, wall)
        if run is None:
            continue
        spec = base_flashing_spec(model, wall)
        if spec is None:
            from typehaus.resolve.cladding_trim.openings import is_profiled_metal_wall

            if is_profiled_metal_wall(model, wall):
                findings.append(failed(CAVITY, f"{wall.tag} screened cavity has no base "
                                       "flashing specification", (wall.tag,), code=_CITE))
            else:
                boxed.append(wall.tag)
            continue
        before = len(findings)
        findings += _base_wall(model, wall, run, spec, areas)
        graded += len(findings) == before
    if boxed:
        findings.append(unknown(CAVITY, f"{len(boxed)} screened cavity bases have no "
                                "RainscreenBaseFlashing, so their drainage and vent path are "
                                "not graded", tuple(boxed), code=_CITE))
    if graded and not any(f.result.name == "FAIL" for f in findings):
        findings.append(passed(CAVITY, f"{graded} cavity bases drain and breathe through a "
                               "screened slot under the raised base trim (net free area "
                               f"{min(areas):.0f} cm2/m or more)", code=_CITE))
    return findings


def _base_wall(model, wall, run, spec, areas):
    out, tag, n, d = [], wall.tag, run.outward, run.direction

    def fail(message, fix=None):
        out.append(failed(CAVITY, f"{tag}: {message}", (tag,), code=_CITE, fix=fix))

    z_pieces = _mine(model, tag, {"RAINSCREEN_BASE_Z"})
    screens = _mine(model, tag, {BASE_SCREEN_PRODUCT})
    epdm = _mine(model, tag, {"EPDM_BASE_ISOLATION"})
    trim = [s for s in model.solids if s.host_ref == tag and s.body_mesh is not None
            and s.tag.startswith(f"TRIM-{tag}-BASE-")]
    # Each stretch between doors is covered; the door's own opening is not.
    stretches = base_run_spans(model, wall, run)

    def covered(pieces):
        along = [_along(p, d) for p in pieces]
        return all(spans_cover(along, lo, hi) for lo, hi in stretches)

    if not covered(z_pieces):
        fail("the cavity has no continuous Z flashing to drain it")
    if not covered(screens):
        fail("the cavity base is open to insects: no continuous insect screen")
        return out
    holes = perforation(model, screens)
    if holes is None:
        out.append(_unstated(tag, "base screen"))
        return out
    if holes[0] > _MAX_HOLE_IN:
        fail(f"insects pass the screen's {holes[0]:.3f} in holes (over 1/8 in)")
    if spec.upstand.meters + _TOL < BUG_SCREEN_HEIGHT_IN * M_PER_IN:
        fail("the Z upstand is shorter than the screen it holds")
    outer_pan = pan_top_z(wall, spec, run, run.outer_offset)
    if any(abs(min(z for *_, z in p.body_mesh.positions) - outer_pan) > _TOL for p in screens):
        fail("the screen is not seated on its Z pan")
    for piece in z_pieces:
        points = [(x * n[0] + y * n[1], z) for x, y, z in piece.body_mesh.positions]
        inner = pan_top_z(wall, spec, run, run.inner_offset)
        if not (any(abs(o - run.inner_offset) < _TOL and abs(z - inner) < _TOL
                    for o, z in points)
                and any(abs(o - run.outer_offset) < _TOL and abs(z - outer_pan) < _TOL
                        for o, z in points)):
            fail("the Z is displaced from its bearing seat")
            break
    if not trim:
        return out
    trim_offsets = [o for p in trim for o in _offsets(p, n)]
    if min(trim_offsets) < run.outer_offset + spec.isolation_thickness.meters - _TOL:
        fail("the steel base trim reaches the aluminium (no EPDM between them)")
    leg = run.outer_offset + spec.isolation_thickness.meters + 0.05 * M_PER_IN
    foot = min(z for p in trim for x, y, z in p.body_mesh.positions
               if x * n[0] + y * n[1] <= leg)
    exposed = foot  # the screen's outer leg breathes from the pan up to the lap
    if not covered(epdm):
        fail("no continuous EPDM where the steel trim laps the screen")
    else:
        e_off = [o for p in epdm for o in _offsets(p, n)]
        e_z = [z for p in epdm for *_, z in p.body_mesh.positions]
        if (abs(min(e_off) - run.outer_offset) > _TOL
                or abs(max(e_off) - run.outer_offset - spec.isolation_thickness.meters) > _TOL
                or abs(min(e_z) - wall.z0_m - spec.trim_rise.meters) > _TOL
                or max(e_z) < foot + _TOL):
            fail("the EPDM is displaced from the trim's lap on the screen")
        exposed = min(e_z)
    open_height = exposed - outer_pan
    area = net_free_area_cm2_per_m(open_height, holes[1])
    areas.append(area)
    if foot - outer_pan <= _TOL or open_height <= _TOL:
        fail("the base trim dams the pan edge: no open slot for air or water under it",
             fix="raise the base trim foot off the seat (RainscreenBaseFlashing.trim_rise)")
    elif area + 1e-9 < MIN_NET_FREE_AREA_CM2_PER_M:
        fail(f"the cavity cannot breathe: {open_height / M_PER_IN:.2f} in of open screen is "
             f"{area:.0f} cm2/m net free area, under {MIN_NET_FREE_AREA_CM2_PER_M:.0f}")
    out += _foundation_clear(model, wall, run)
    return out


def _kdat(model):
    findings, graded = [], 0
    for wall in model.walls:
        found = _kdat_on_aluminium(model, wall)
        graded += found is not None
        findings += found or []
    if graded and not findings:
        findings.append(passed(CAVITY, f"no girt-band KDAT touches the aluminium on {graded} "
                               "walls", code="AWC DCA6"))
    return findings


def _kdat_on_aluminium(model, wall):
    """Treated wood on aluminium corrodes it (AWC DCA6): no girt-band wood may touch any
    aluminium piece on the wall or its openings (the base Z and U, every strip)."""
    from shapely.geometry import MultiPoint, Polygon

    from typehaus.resolve.framing.footprint import member_footprint

    hosts = {wall.tag} | {o.tag for o in model.openings if o.host_wall == wall.tag}
    metal = [s for s in model.solids if s.host_ref in hosts and s.product in _ALUMINIUM
             and s.body_mesh is not None]
    wood = [m for m in wall.members if m.category in _GIRT_WOOD and m.material == "kdat"]
    if not metal or not wood:
        return None
    shapes = []
    for piece in metal:
        zs = [z for *_, z in piece.body_mesh.positions]
        hull = MultiPoint([(x, y) for x, y, _ in piece.body_mesh.positions]).convex_hull
        shapes.append((piece, hull, min(zs), max(zs)))
    for member in wood:
        ring, z_lo, z_hi = member_footprint(member)
        plan = Polygon(ring)
        for piece, hull, bottom, top in shapes:
            # Touching counts: wood resting on the metal is the contact this forbids.
            if z_lo > top + _TOL or z_hi < bottom - _TOL or plan.distance(hull) > _TOL:
                continue
            return [failed(CAVITY, f"{wall.tag}: KDAT {member.child_key} bears on aluminium "
                           f"{piece.tag}", (wall.tag,), code="AWC DCA6",
                           fix="raise the starter girt (RainscreenBaseFlashing.starter_rise) "
                               "or hold the strip off the wood")]
    return []


def _foundation_clear(model, wall, run):
    n, d = run.outward, run.direction
    for foundation in model.walls:
        if not foundation.is_foundation or abs(foundation.z1_m - wall.z0_m) > 0.01:
            continue
        gap = abs(sum((a - b) * c for a, b, c in zip(
            foundation.axis[0], wall.axis[0], n, strict=True)))
        stations = sorted(sum(a * b for a, b in zip(point, d, strict=True))
                          for point in foundation.axis)
        if gap > 0.05 or min(stations[1], run.end) - max(stations[0], run.start) <= 0.01:
            continue
        offsets = [max(x * n[0] + y * n[1] for x, y in layer.polygon)
                   for layer in foundation.layers if layer.polygon
                   and layer.band(foundation)[1] >= wall.z0_m - 0.01]
        if offsets and max(offsets) >= run.outer_offset - _TOL:
            return [failed(CAVITY, f"{wall.tag}: the Z drip does not clear the foundation "
                           "face", (wall.tag, foundation.tag), code=_CITE)]
    return []


def _heads(model):
    from typehaus.resolve.cladding_trim.openings import is_window_head
    from typehaus.resolve.opening_flashing import opening_flashing_frame
    from typehaus.resolve.opening_head_cap import CAP_HEAD_LAP_IN, CAP_PRODUCT, head_cap

    findings, graded, dripped, bare = [], 0, 0, []
    for wall in model.walls:
        for opening, s0, s1, _z in opening_head_spans(model, wall):
            head = {s.product for s in model.solids if s.host_ref == opening.tag
                    and (is_window_head(s.product, model.plan)
                         or s.product in ("DOOR_HEAD_CUSTOM", DRIP_HEAD_PRODUCT))}
            if not head:
                bare.append(opening.tag)  # a catalog unit's head (a hold point), or no kit
                continue
            frame = opening_flashing_frame(model, wall, opening)
            tag, d = opening.tag, frame.along
            before = len(findings)
            if any(is_window_head(product, model.plan) for product in head):
                caps = _mine(model, tag, {CAP_PRODUCT})
                cap = head_cap(model, wall, opening, frame)
                lo, hi = (frame.point(s, 0, 0) for s in (s0, s1))
                span = sorted(x * d[0] + y * d[1] for x, y, _ in (lo, hi))
                if not caps or not spans_cover([_along(p, d) for p in caps], *span):
                    findings.append(failed(CAVITY, f"{tag}: the cavity over the head has no "
                                           "cap to floor and drain it", (tag,), code=_HEAD_CITE))
                # The face leg shingles over the back leg: it starts above its top and reaches
                # 1 in down it.
                elif cap is None or cap.course_top < cap.head_trim_top or min(
                        z for p in caps for *_, z in p.body_mesh.positions) \
                        > cap.head_trim_top - CAP_HEAD_LAP_IN * M_PER_IN + 0.05 * M_PER_IN:
                    findings.append(failed(CAVITY, f"{tag}: the head cap's face leg does not "
                                           "lap the head trim by 1 in", (tag,), code=_HEAD_CITE))
            if DRIP_HEAD_PRODUCT in head:
                findings += grade_drip_head(model, wall, opening, frame, CAVITY)
            # Solid metal trim closes a hung panel end; over any other siding it takes a strip.
            if not panel_hangs(model, wall) and not _mine(model, tag, {STRIP_PRODUCT}):
                findings.append(failed(CAVITY, f"{tag}: the panel end over the head opens its "
                                       "voids to insects (no perforated strip)", (tag,),
                                       code=_HEAD_CITE))
            if DRIP_HEAD_PRODUCT in head:
                dripped += len(findings) == before
            else:
                graded += len(findings) == before
    if bare:
        findings.append(unknown(CAVITY, f"no kit head trim over {len(bare)} cavity head(s), "
                                "so no cap or strip is derived there (a catalog unit's head "
                                "is a hold point)", tuple(bare), code=_HEAD_CITE))
    if graded and not any(f.result.name == "FAIL" for f in findings):
        findings.append(passed(CAVITY, f"{graded} window and door heads are capped, drain "
                               "over their trim, and close their panel end on its seat or a strip",
                               code=_HEAD_CITE))
    if dripped and not any(f.result.name == "FAIL" for f in findings):
        findings.append(passed(CAVITY, f"{dripped} window and door heads on a non-metal "
                               "rainscreen take a dammed Z drip flashing taped under the WRB, "
                               "draining past the casing, with the cavity's foot closed by a "
                               "perforated strip 1/4 in clear of it", code=DRIP_CITE))
    return findings


def _panel_ends(model):
    """Every free panel end over a screened base is closed to insects: a metal panel hangs
    over its trim by at most the 1/8" limit, any other sits on a strip; none passes through."""
    from typehaus.resolve.cladding_trim.base import base_trim_spans

    findings, graded, checked = [], 0, set()
    for face, _key, span, lo, hi, z, _depth in base_trim_spans(model):
        wall = face.wall
        if not screens_rainscreen_base(model, wall):
            continue
        graded += 1
        hangs = panel_hangs(model, wall)
        if hangs:
            under = [s for s in model.solids
                     if s.tag.startswith(f"TRIM-{wall.tag}-BASE-S{span}-")]
        else:
            under = [s for s in _mine(model, wall.tag, {STRIP_PRODUCT})
                     if s.tag.startswith(f"{wall.tag}-BASESTRIP-S{span}-")]
        if not spans_cover([_along(p, face.d) for p in under], lo, hi):
            findings.append(failed(CAVITY, f"{wall.tag}: the panel end at the base opens its "
                                   f"voids to insects (no {'trim' if hangs else 'perforated strip'}"
                                   " under it)", (wall.tag,), code=_CITE))
        if wall.tag in checked:
            continue
        checked.add(wall.tag)
        if (low := _panel_bottom(wall)) is None:
            continue
        if hangs:
            layer = next(ly for ly in wall.layers if ly.function == "cladding")
            top, slot = z, (low - z + base_foot_drop_m(model, layer)) / M_PER_IN
            if slot > PANEL_END_GAP_IN + 1e-4:
                findings.append(failed(CAVITY, f"{wall.tag}: the panel end stands {slot:.3f} in "
                                       "clear of the base trim, over the 1/8 in insect limit",
                                       (wall.tag,), code=_CITE))
        else:
            top = max((v for s in under for *_, v in s.body_mesh.positions), default=low)
        if low < top - _TOL:
            findings.append(failed(
                CAVITY, f"{wall.tag}: the panel bottom is {(top - low) / M_PER_IN:.3f} in below "
                "what it stands over, so it passes through the trim foot", (wall.tag,),
                code=_CITE, fix="set the panel end (resolve.rainscreen_closures.panel_bottom_z)"))
    if graded and not findings:
        findings.append(passed(CAVITY, f"{graded} base panel-end runs are closed: hung at most "
                               "1/8 in over solid trim, or seated on a perforated strip",
                               code=_CITE))
    return findings


def _panel_bottom(wall):
    """The lowest z of the wall's drawn panel surfaces, or None if none is resolved."""
    return min((z for layer in wall.layers if layer.function == "cladding"
                and layer.surface_mesh is not None
                for *_, z in layer.surface_mesh.positions), default=None)


def _band(model):
    from typehaus.resolve.cladding_trim.runs import cladding_face

    findings, graded, areas = [], 0, []
    for wall in model.walls:
        spans = band_screen_spans(model, wall)
        if not spans:
            continue
        face = cladding_face(wall, next(ly for ly in wall.layers if ly.function == "cladding"))
        before = len(findings)
        lower = _mine(model, wall.tag, {BAND_OUTLET_PRODUCT})
        for _joint, lo, hi in spans:
            if not spans_cover([_along(p, face.d) for p in lower], lo, hi):
                findings.append(failed(CAVITY, f"{wall.tag}: the band has no vented outlet "
                                       "strip, so the cavity below it cannot breathe out",
                                       (wall.tag,), code=_CITE))
                break
        holes = perforation(model, lower)
        if lower and holes is None:
            findings.append(_unstated(wall.tag, "band outlet strip"))
            continue
        for piece in lower:
            offsets = _offsets(piece, face.n)
            area = net_free_area_cm2_per_m(max(offsets) - min(offsets), holes[1])
            areas.append(area)
            if area + 1e-9 < MIN_NET_FREE_AREA_CM2_PER_M:
                findings.append(failed(CAVITY, f"{wall.tag}: the band outlet is too small to "
                                       f"breathe: {area:.0f} cm2/m net free area", (wall.tag,),
                                       code=_CITE))
                break
        graded += len(findings) == before
    if graded and not findings:
        findings.append(passed(CAVITY, f"{graded} BBD75 bands vent the cavity through a "
                               f"perforated outlet ({min(areas):.0f} cm2/m); the upper panel hangs "
                               "1/4 in over the shelf (BBD75 p. 40)", code=_CITE))
    return findings


def _no_rainscreen_reason(model) -> str:
    """Name what the walls carry instead: a hung siding's hollow is not a furred cavity."""
    from typehaus.resolve.cladding_trim.runs import cladding_face, hem_depth

    hung = sorted({wall.tag for wall in model.walls for layer in wall.layers
                   if layer.function == "cladding" and (face := cladding_face(wall, layer))
                   and hem_depth(face) < 0})
    reason = "no wall carries a drained and vented rainscreen"
    if hung:
        reason += (f"; {len(hung)} wall(s) hang lap siding on its hems straight over the WRB, "
                   "back-vented by its own profile (CTS205), not over a furred cavity")
    return reason


@check(Tier.INTEGRITY, CAVITY)
def rainscreen_cavity(ctx: CheckContext) -> list:
    model = ctx.model
    if not any(screens_rainscreen_base(model, wall) or opening_head_spans(model, wall)
               for wall in model.walls):
        return [not_applicable(CAVITY, _no_rainscreen_reason(model))]
    return [*_base(model), *_kdat(model), *_panel_ends(model), *_heads(model),
            *_band(model)]
