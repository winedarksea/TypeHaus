"""What the ties holding a deck to a wall (``deck_bracing.wall_ties``) are asked to carry.

**Loads, each placed where it acts in plan** (the tie's torsion depends on it):

* the deck's own wind, ``balcony_wind``'s storey shear per axis, at the sheet's centroid;
* the in-plane share of every shear panel standing on the deck, from the roof frame case
  that loads it (``roof_moment``), at the panel's midpoint along its line;
* wind on the FACE of every framed wall standing on the deck, ``0.6 q G C_f A`` at the
  same C_f ceiling the deck uses, at the wall's midpoint — a wall the deck carries is a
  sail the deck carries;
* IRC R301.5's 200 lb guard load at each end of every guard standing on the deck;
* a strapped-out panel's band push at its chord post, read one way off ``wood_roof_post``'s
  own records.

Oracle: ``houses/catlin/notes/north_entry_piers.md`` §10.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from typehaus.engineering.context import EngineeringContext
from typehaus.engineering.deck_bracing import DeckWind, _xy_ft, sheet_centroid_ft, walls_on_deck
from typehaus.engineering.deck_edge import WallGuard

_FT = 0.3048
#: IRC R301.5 / Table R301.5 note f — the same 200 lb ``pier_basis`` puts on a column base.
GUARD_LOAD_LB = 200.0


@dataclass(frozen=True)
class Load:
    """A plan force (lb, ASD) acting through ``(x_ft, y_ft)``."""

    label: str
    fx: float
    fy: float
    x_ft: float
    y_ft: float


def _chord_push_loads(ctx: EngineeringContext, panels: dict, wind_loads: dict) -> None:
    """A strapped-out panel's band still pushes a chord outward through its slats; the base
    share of that push leaves through the chord's base into its pier and the landing (review
    M4). Taken in the panel's own direction, at the chord, the sense that adds to its share."""
    from typehaus.engineering.wood_roof_post import compute as post_records
    from typehaus.model.structure import Post

    strapped = {tag for tag in panels if strap_point(ctx, tag)}
    worst: dict[str, tuple[float, Any]] = {}
    for record in post_records(ctx):
        post = ctx.plan.by_tag(record.key)
        wall = getattr(post, "within_wall", None) if isinstance(post, Post) else None
        base = next((q.value for q in record.inputs if q.name == "band_push_base_lb"), 0.0)
        # One compression bay per sense pushes ONE chord: the larger, not both.
        if wall in strapped and base > worst.get(wall, (0.0, None))[0]:
            worst[wall] = (base, post)
    for wall, (base, post) in sorted(worst.items()):
        (x0, y0), (x1, y1) = panels[wall]
        axis = "y" if abs(y1 - y0) >= abs(x1 - x0) else "x"
        x, y = _xy_ft(post.position)
        wind_loads[axis].append(Load(
            f"{post.tag} band push base share ({wall}'s slats)",
            base if axis == "x" else 0.0, base if axis == "y" else 0.0, x, y))


def strap_point(ctx: EngineeringContext, wall_tag: str) -> tuple[float, float] | None:
    """Plan point (ft) of a tension strap tying ``wall_tag`` to another wall, else ``None``."""
    from typehaus.engineering.deck_bracing import TENSION_TIE_ROLES
    from typehaus.hardware.catalog import hardware_by_model
    from typehaus.model.elements import Wall
    from typehaus.model.structure import Connector

    for el in ctx.plan.all_elements():
        if not isinstance(el, Connector) or wall_tag not in el.connects:
            continue
        item = hardware_by_model(el.size or "", ctx.plan)
        if item is not None and item.role in TENSION_TIE_ROLES and any(
                t != wall_tag and isinstance(ctx.plan.by_tag(t), Wall) for t in el.connects):
            return _xy_ft(el.position)
    return None


def loads_on(ctx: EngineeringContext, deck: Any, wind: DeckWind
             ) -> tuple[dict[str, list[Load]], list[Load]]:
    """``({axis: wind loads}, guard loads)`` — every force the tie line must take."""
    from typehaus.engineering.diaphragm_shares import panel_forces
    from typehaus.model.spatial import Roof
    from typehaus.wind import velocity_pressure_psf, wind_basis
    from typehaus.wind_tables import asd_solid_band_psf

    cx, cy = sheet_centroid_ft(deck)
    wind_loads: dict[str, list[Load]] = {
        axis: [Load(f"{deck.tag} deck wind", wind.shear_lb[axis] if axis == "x" else 0.0,
                    wind.shear_lb[axis] if axis == "y" else 0.0, cx, cy)]
        for axis in ("x", "y")}
    guards: list[Load] = []
    basis = wind_basis(ctx.plan.project.site)
    on_deck = walls_on_deck(ctx, deck)
    panels = {w.tag: (a, b) for w, a, b in on_deck if getattr(w, "shear_panel", None)}

    for roof in ctx.plan.all_elements():
        if not isinstance(roof, Roof) or roof.diaphragm is None:
            continue
        # The panel's graded share: the frame split, or the 100% envelope where the roof
        # delivers to a neighbour (`diaphragm_shares.panel_forces`, canopy note §4e).
        for axis, here in sorted(panel_forces(ctx, roof.tag).items()):
            for tag, force in sorted(here.items()):
                if tag not in panels:
                    continue
                (x0, y0), (x1, y1) = panels[tag]
                # Where a collector strap takes the share out at the panel's top, it enters
                # the tie system there (landing_tie.py, north_entry_piers.md §10p).
                at = strap_point(ctx, tag) or ((x0 + x1) / 2, (y0 + y1) / 2)
                wind_loads[axis].append(Load(
                    f"{tag} panel share of {roof.tag}",
                    force if axis == "x" else 0.0, force if axis == "y" else 0.0, *at))

    _chord_push_loads(ctx, panels, wind_loads)
    faces = [(w.tag, a, b, z.z0_m / _FT, z.z1_m / _FT) for w, a, b in on_deck
             if (z := ctx.model.wall(w.tag)) is not None]
    # A guard wall running on past this deck: the part of it that is on this one.
    faces += [(g.tag, _xy_ft(g.path[0]), _xy_ft(g.path[-1]), g.base_elevation.meters / _FT,
               (g.base_elevation + g.height).meters / _FT) for g in wind.guards
              if isinstance(g, WallGuard) and g.tag not in {f[0] for f in faces}]
    for tag, (x0, y0), (x1, y1), z0, z1 in faces:
        height = z1 - z0
        length = math.dist((x0, y0), (x1, y1))
        face_axis = "x" if abs(y1 - y0) > abs(x1 - x0) else "y"
        if basis is not None:
            q = velocity_pressure_psf(basis, z1 - wind.ground_ft)
            force = asd_solid_band_psf(q) * length * height
            wind_loads[face_axis].append(Load(
                f"{tag} face wind ({length:.3f}' x {height:.3f}', q {q:.2f} psf)",
                force if face_axis == "x" else 0.0, force if face_axis == "y" else 0.0,
                (x0 + x1) / 2, (y0 + y1) / 2))
    for guard in wind.guards:
        guards += _guard_loads(guard.tag, [_xy_ft(p) for p in guard.path])
    return wind_loads, guards


def _guard_loads(tag: str, points: Any) -> list[Load]:
    """The 200 lb at each end of a guard run, along each axis (the sign is taken later)."""
    return [Load(f"{tag} guard at ({x:.3f}, {y:.3f})", fx, fy, x, y)
            for x, y in points
            for fx, fy in ((GUARD_LOAD_LB, 0.0), (0.0, GUARD_LOAD_LB))]
