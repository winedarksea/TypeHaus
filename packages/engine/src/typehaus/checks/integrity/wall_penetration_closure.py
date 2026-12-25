"""``integrity.wall_penetration_closure``: every metal-wall crossing and mount is closed (#142).

Reads ``model.wall_penetrations`` / ``mount_blocks`` (``resolve/wall_penetrations.py``):

* each crossing has a sleeve row and a closure (boot, inlet, escutcheon or block);
* a boot, inlet or escutcheon lies within one flat (``panel_flats``); a boot whose row
  ``conforms_to_ribs`` laps features up to ``bridgeable_rib_height``; one trimmed to a batten
  face passes only with at least its row's ``min_trimmed_seal`` left between pipe and cut;
* a boot on a derived block has its whole base on the block's face, uncut; the block's
  grooves clear the battens, its run clears them too (none is cut), and it is screwed to a girt;
* a sleeve clears the girts (``STRAPPING_CATEGORY`` members);
* a strap block sits within one flat, ``batten_clearance`` off its edges, no wider than its
  row;
* a direct-on-flat device sits on one rigid flat and its screw line lands in a girt;
* a device block on metal has its panel's head closure, and its screws land in a girt course
  or stud (``resolve/mount_block_fixing.py``);
* a block or strut clears the base, band, corner and opening trim.
"""

from __future__ import annotations

from typing import Any

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.quantities import M_PER_IN

_CID = "integrity.wall_penetration_closure"
_TOL_M = 1e-3


def _in(m: float) -> str:
    return f'{m / M_PER_IN:.2f}"'


@check(Tier.INTEGRITY, _CID)
def wall_penetration_closure(ctx: CheckContext) -> list[Finding]:
    from typehaus.resolve.mount_blocks import penetration_standard
    from typehaus.resolve.wall_penetrations import unclosed_without_standard

    model = ctx.model
    pens, mounts = model.wall_penetrations, model.mount_blocks
    standard = penetration_standard(ctx.plan)
    if standard is None:
        runs, bodies = unclosed_without_standard(model)
        if runs or bodies:
            named = ", ".join([*runs, *bodies][:6])
            return [unknown(_CID, f"no PenetrationStandard: {len(runs)} run(s) through a metal "
                            f"wall and {len(bodies)} exterior mount(s) have no closure to grade "
                            f"({named})", (*runs, *bodies), fix="author a PenetrationStandard")]
    if not (pens or mounts):
        return [not_applicable(_CID, "no metal-wall crossing or exterior mount")]
    out: list[Finding] = []
    flats = _FlatCache(model, standard.bridgeable_rib_height.meters)
    for pen in pens:
        out.extend(_pen_findings(model, pen, flats))
    for mount in mounts:
        out.extend(_mount_findings(model, standard, mount, flats))
    if out:
        return out
    return [passed(_CID, f"{len(pens)} crossings and {len(mounts)} mounts closed, each on "
                         "its flat, sleeves clear of the girts, blocks closed, screwed to "
                         "backing and clear of the trim")]


class _FlatCache:
    def __init__(self, model: Any, bridge_m: float) -> None:
        from typehaus.resolve.panel_flats import layout_datums

        self.model, self.bridge, self.datums, self.cache = model, bridge_m, layout_datums(
            model), {}

    def get(self, wall_tag: str, bridged: bool) -> list[tuple[float, float]]:
        from typehaus.resolve.panel_flats import panel_flats

        key = (wall_tag, bridged)
        if key not in self.cache:
            wall = self.model.wall(wall_tag)
            self.cache[key] = (panel_flats(self.model, wall, datums=self.datums,
                                           bridge_m=self.bridge if bridged else 0.0)
                               if wall is not None else [])
        return self.cache[key]


def _pen_findings(model: Any, pen: Any, flats: _FlatCache) -> list[Finding]:
    from typehaus.resolve.boot_blocks import seats_on_flat

    tags = (pen.tag, pen.run_tag, pen.wall_tag)
    if pen.sleeve_d_m is None and pen.sleeve_ref is None:
        return [failed(_CID, f"{pen.tag}: no sleeve row passes {_in(pen.outside_d_m)} OD",
                       tags=tags, fix="add a PenetrationSleeveRow / BondSleeveRow")]
    if pen.closure is None:
        return [failed(_CID, f"{pen.tag}: no closure fits ({pen.kind}, "
                             f"{_in(pen.outside_d_m)} OD)", tags=tags,
                       fix="add a BootRow (or the lineset inlet) that fits this run")]
    out = []
    half = _closure_half_width(model, pen)
    block = next((m for m in model.mount_blocks if m.tag == pen.block_ref), None)
    if block is not None:
        out.extend(_boot_block_findings(model, block, pen, flats, tags))
    elif half is not None:
        ok, seal = seats_on_flat(
            flats.get(pen.wall_tag, pen.closure == "boot" and pen.boot_conforms), pen, half)
        if not ok:
            out.append(failed(_CID, (
                    f"{pen.tag}: its {pen.closure} ({_in(2 * half)}) leaves its flat"
                    + (f"; trimmed to the batten it keeps {_in(seal)} of seal"
                       f" (min {_in(pen.min_trimmed_seal_m or 0.0)})" if seal is not None
                       else "")), tags=tags, fix="move the run onto a flat's centre"))
    wall = model.wall(pen.wall_tag)
    if wall is not None and pen.sleeve_d_m and pen.sleeve_ref is None:
        girt = _girt_hit(wall, pen.station_m, pen.z_m, pen.sleeve_d_m / 2)
        if girt is not None:
            out.append(failed(_CID, f"{pen.tag}: its {_in(pen.sleeve_d_m)} sleeve cuts girt "
                                    f"{girt}", tags=tags,
                              fix="move the crossing between girt courses"))
    return out


def _boot_block_findings(model: Any, block: Any, pen: Any, flats: _FlatCache,
                         tags: tuple[str, ...]) -> list[Finding]:
    """A boot on its grooved block: the whole base on its face, no batten cut or crushed."""
    from typehaus.resolve.mount_blocks import penetration_standard

    row = penetration_standard(model.plan).boot_block
    tags = (*tags, block.tag)
    s, r = pen.station_m, pen.outside_d_m / 2
    half_w, half_h, lap = pen.boot_base_m[0] / 2, pen.boot_base_m[1] / 2, row.margin.meters
    out = []

    def fail(message: str, fix: str) -> None:
        out.append(failed(_CID, f"{block.tag}: {message}", tags=tags, fix=fix))

    if (min(s - block.station_lo_m, block.station_hi_m - s) < half_w + lap - _TOL_M
            or min(pen.z_m - block.z0_m, block.z1_m - pen.z_m) < half_h + lap - _TOL_M):
        fail(f"{pen.tag}'s boot base is not whole on its face", "widen the block")
    fl = flats.get(block.wall_tag, pen.boot_conforms)
    for a, b in ((a[1], b[0]) for a, b in zip(fl, fl[1:], strict=False)):
        if b <= block.station_lo_m + _TOL_M or a >= block.station_hi_m - _TOL_M:
            continue
        if not any(g0 <= a and b <= g1 for g0, g1 in block.grooves):
            fail(f"bears on the batten at {_in(a)}-{_in(b)}", "groove its back over the batten")
        gap = max(a - (s + r), (s - r) - b)
        if gap < row.hole_clearance.meters - _TOL_M:
            fail(f"{pen.run_tag} stands {_in(gap)} off the batten at {_in(a)}-{_in(b)}, so its "
                 f"hole cuts the rib (min {_in(row.hole_clearance.meters)})",
                 "move the run clear of the batten")
    cover = block.depth_m - block.groove_depth_m
    if block.grooves and cover < row.min_cover.meters - _TOL_M:
        fail(f"{_in(cover)} left over its groove (min {_in(row.min_cover.meters)})",
             "thicken the block")
    if row.screw_ref is not None and block.backing is None:
        fail("its screws land in no girt course or stud",
             "set the crossing's height so the block laps a girt course")
    return out


def _closure_half_width(model: Any, pen: Any) -> float | None:
    from typehaus.resolve.mount_blocks import penetration_standard, station_of

    if pen.closure in ("boot", "strut_boot") and pen.boot_base_m:
        return pen.boot_base_m[0] / 2
    if pen.closure == "inlet":
        row = penetration_standard(model.plan).lineset_inlet
        return row.flange_width.meters / 2 if row is not None else None
    if pen.closure == "escutcheon" and pen.device_ref:
        obj = next((o for o in model.canvas_objects if o.tag == pen.device_ref), None)
        wall = model.wall(pen.wall_tag)
        if obj is not None and wall is not None:
            stations = [station_of(wall, p) for p in obj.footprint]
            return (max(stations) - min(stations)) / 2
    return None


def _girt_hit(wall: Any, station: float, z: float, r: float) -> str | None:
    from typehaus.resolve.framing.furring import STRAPPING_CATEGORY
    from typehaus.resolve.mount_blocks import station_of

    for m in wall.members:
        if m.category != STRAPPING_CATEGORY:
            continue
        a, b = sorted((station_of(wall, m.p0), station_of(wall, m.p1)))
        if (a - _TOL_M < station < b + _TOL_M
                and m.z0_m < z + r - _TOL_M and z - r + _TOL_M < m.z1_m):
            return m.child_key
    return None


def _mount_findings(model: Any, standard: Any, mount: Any,
                    flats: _FlatCache) -> list[Finding]:
    from typehaus.resolve.panel_flats import flat_holding

    out = []
    tags = (mount.tag, *mount.holds, mount.wall_tag)
    if mount.kind == "strap_block":
        row = standard.strap_block
        clear = row.batten_clearance.meters
        fl = flats.get(mount.wall_tag, True)
        if mount.width_m > row.max_width.meters + _TOL_M:
            out.append(failed(_CID, f"{mount.tag}: {_in(mount.width_m)} wide, over the "
                                    f"{_in(row.max_width.meters)} row", tags=tags))
        if fl and flat_holding(fl, mount.station_lo_m - clear,
                               mount.station_hi_m + clear) is None:
            out.append(failed(_CID, f"{mount.tag}: not on one flat {_in(clear)} off its "
                                    "battens", tags=tags,
                              fix="narrow the block or move the strap onto a flat"))
    elif mount.kind == "flat":
        out.extend(_flat_findings(model, standard, mount, flats, tags))
    elif mount.kind == "block":
        out.extend(_block_findings(model, standard, mount, tags))
    trim = _trim_hit(model, mount)
    if trim is not None:
        out.append(failed(_CID, f"{mount.tag}: its {mount.kind} runs into trim {trim}",
                          tags=(*tags, trim), fix="move the device clear of the trim"))
    return out


def _flat_findings(model: Any, standard: Any, mount: Any, flats: _FlatCache,
                   tags: tuple[str, ...]) -> list[Finding]:
    """A direct-on-flat device: one rigid flat clear of its edges, screws in a girt (#155)."""
    from typehaus.resolve.mount_blocks import girt_holds
    from typehaus.resolve.panel_flats import flat_holding

    row, wall = standard.flat_mount, model.wall(mount.wall_tag)
    if row is None or wall is None:
        return [failed(_CID, f"{mount.tag}: a flat mount with no FlatMountRow", tags=tags)]
    lo, hi, clear = mount.station_lo_m, mount.station_hi_m, row.edge_clearance.meters
    if hi - lo > row.max_width.meters + _TOL_M:
        return [failed(_CID, f"{mount.tag}: {_in(hi - lo)} wide, over the flat row's "
                             f"{_in(row.max_width.meters)}", tags=tags, fix="give it a block")]
    if flat_holding(flats.get(mount.wall_tag, False), lo - clear, hi + clear) is None:
        return [failed(_CID, f"{mount.tag}: not on one rigid flat {_in(clear)} off its ribs",
                       tags=tags, fix="move the device onto a flat's centre")]
    if not girt_holds(wall, lo, hi, (mount.z0_m + mount.z1_m) / 2, row.screw_edge.meters):
        return [failed(_CID, f"{mount.tag}: its screw line misses a girt course", tags=tags,
                       fix="set its height so the mid-line lands in a girt")]
    return []


def _block_findings(model: Any, standard: Any, mount: Any,
                    tags: tuple[str, ...]) -> list[Finding]:
    """A device block: its head closed on a metal panel, its screws in a girt or stud."""
    from typehaus.resolve.metal_skin_profiles import METAL_PANEL_FINISHES
    from typehaus.resolve.panel_flats import panel_profile

    wall = model.wall(mount.wall_tag)
    profile = panel_profile(model, wall) if wall is not None else None
    row = standard.mount_block if profile is not None else standard.lap_mount_block
    out = []
    if profile is not None and mount.head_closure is None:
        # A wall panel's kit left silent is not a wrong block (decision #214).
        verdict = unknown if profile.key in METAL_PANEL_FINISHES else failed
        out.append(verdict(
            _CID, f"{mount.tag}: no closure for its head on the {profile.key} panel", tags=tags,
            fix="name the panel's closure (trim_kit, PANEL_TOP)"))
    if row is not None and row.screw_ref is not None and mount.backing is None:
        out.append(failed(_CID, f"{mount.tag}: its screws land in no girt course or stud",
                          tags=tags, fix="move the device so its block crosses a girt course"))
    return out


def _trim_hit(model: Any, mount: Any) -> str | None:
    """The first trim piece whose body meets the mount's, tested in plan and then in the
    wall's elevation plane (a raked trim's bounding box spans the whole gable)."""
    from shapely.geometry import Polygon

    from typehaus.resolve.overlay import union_all

    s0, s1 = mount.station_lo_m, mount.station_hi_m
    b, n = mount.back_n_m, mount.back_n_m + mount.depth_m
    ring = [mount.point(s, o, 0.0)[:2] for s, o in ((s0, b), (s1, b), (s1, n), (s0, n))]
    body = Polygon(ring).buffer(-_TOL_M)
    top = mount.top_z or (mount.z1_m, mount.z1_m)
    face = Polygon([(s0, mount.z0_m), (s1, mount.z0_m), (s1, top[1]), (s0, top[0])]).buffer(
        -_TOL_M)
    for solid in model.solids:
        if (solid.category != "cladding_trim" or solid.z1_m <= mount.z0_m + _TOL_M
                or solid.z0_m >= mount.z1_m - _TOL_M or len(solid.outline) < 3
                or not Polygon(solid.outline).intersects(body)):
            continue
        mesh = solid.body_mesh
        if mesh is None:
            return solid.tag
        tris = []
        for tri in mesh.triangles:
            pts = [_local(mount, mesh.positions[k]) for k in tri]
            if max(p[1] for p in pts) < b or min(p[1] for p in pts) > n:
                continue  # wholly behind or before the block
            poly = Polygon([(p[0], p[2]) for p in pts])
            if poly.area > 0:
                tris.append(poly)
        if tris and union_all(tris).intersects(face):
            return solid.tag
    return None


def _local(mount: Any, p: tuple[float, float, float]) -> tuple[float, float, float]:
    dx, dy = p[0] - mount.origin[0], p[1] - mount.origin[1]
    return (dx * mount.tangent[0] + dy * mount.tangent[1],
            dx * mount.normal[0] + dy * mount.normal[1], p[2])
