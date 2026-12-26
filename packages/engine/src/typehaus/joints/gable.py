"""Gable-end wall ties — the leg of the uplift chain that had nothing at all.

Every other link was derived and billed: rafter to plate, plate to stud, stud to sill, sill
to pour. The gable end had none, and no check graded one. That is not an oversight anyone
would notice by reading the take-off, because the reason it was missed is the reason it
matters: **no rafter bears on a gable end**, so every bearing rule in this package looks
straight past it. It is the classic out-of-plane wind failure in a house that has everything
else tied.

A gable end is derived, never named. Four questions, and a wall has to answer yes to all:

* it stands on the roof's own storey and its midpoint is **inside the roof's footprint** —
  which is what keeps the breezeway canopy from claiming the garage's walls, since the two
  gable roofs share a storey and only one of them is over those walls;
* it is **exterior** — a weather skin and studs, the same test the stud-plate ties use.
  Without it the attic's interior partitions, which run the same direction and rise to the
  same 9.22 m, would each be handed a row of ties;
* it is **not itself a bearing ref** — an eave wall is tied by the bearing rule already, and
  a second connection at a joint that has one is the double-billing this package exists to
  avoid;
* it runs **perpendicular to the bearing lines**. That is what "gable end" means
  geometrically, and it is the only one of the four that reads off the roof rather than the
  wall.

This catches both shapes in one rule without knowing which it is looking at: catlin's house
roof is rafters on a ridge beam, where the gable wall climbs to the ridge and the ties follow
its raking plate; the garage is trussed, where the wall stops at plate height and the
gable-end truss sits on it. Both are "the exterior wall across the end of the span".

The two take different parts. A stud gable's wall is tied to the rafter above it (LS30); where
the wall itself carries the deck edge (``framing/roof_gable_edge``) no rafter is there, so each
LS30 ties a stud to the raked plates the deck is nailed into. A gable-end truss is designed for
the gable's out-of-plane load itself, so its wall needs no such tie: the truss is tied to the
plate by one LTP4 mid-span; the H2.5A at each heel takes uplift.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.hardware.catalog import (
    ROLE_GABLE_END_TIE,
    ROLE_GABLE_PLATE_TIE,
    ROLE_GABLE_TRUSS_ANCHOR,
)
from typehaus.hardware.config import FT_TO_M, GableEndTieRules
from typehaus.joints.hung import point_along
from typehaus.joints.model import axis_of
from typehaus.planmath import point_in_ring
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.roof_gable_edge import gable_edges
from typehaus.resolve.geometry_walls import wall_top_at
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.partition import faces_weather

_TIED_STUDS = frozenset({"stud", "king", "corner"})
_LEAF_M = 2.25 * M_PER_IN  # the LS30's leg


@dataclass(frozen=True)
class GableEnd:
    """One gable-end wall, and the stations its ties take along the top plate."""

    wall_tag: str
    roof_tag: str
    storey: str
    #: One station per tie, in metres from the wall axis's start. Ends included: a run is a
    #: fencepost count, and a gable end with one tie in the middle is a hinge.
    stations_m: tuple[float, ...]
    p0: tuple
    p1: tuple
    #: The plate the tie lands on — the wall's own top. **A scalar, so on a raked wall it is
    #: only one point of the plate**; ``station_z_m`` is what a tie's own elevation comes
    #: from. Kept because a consumer that wants one number for the run (a label, a storey
    #: band) should not have to pick a station, and because it is the flat-plate answer.
    z_m: float
    #: The plate elevation AT each station, parallel to ``stations_m``.
    #:
    #: A gable wall rakes: its plate climbs from eave to ridge, and a tie lands on the plate
    #: where it stands, not where the wall happens to top out. Until 2026-09-15 every station
    #: took the scalar ``z_m`` above, which on a ``ToRoof`` wall is ``z1_m`` — the BOUNDING
    #: PRISM height, deliberately the ridge (``resolve/model.py`` says so) — so sixteen of
    #: catlin's thirty-six (then H10A) markers drew in the air over the roof, the worst by 9'-0".
    #: On a flat-plate wall (the garage's trussed gables) every entry equals ``z_m`` and
    #: nothing moves.
    station_z_m: tuple[float, ...]
    axis: str
    length_m: float
    #: The gable-end truss seated on this wall's plate, by member key; ``None`` on a stud gable.
    gable_truss: str | None = None
    #: Where the wall carries the deck edge: each tie's (raked plates' underside z, the way its
    #: flat leaf runs along the axis), parallel to ``stations_m``, which are then stud faces.
    plate_seats: tuple[tuple[float, float], ...] = ()
    #: The deck is nailed into this wall's raked plates (``framing/roof_gable_edge``).
    carries_deck: bool = False

    @property
    def role(self) -> str:
        """The hardware role at these stations: a truss anchor, or a stud tie."""
        if self.gable_truss:
            return ROLE_GABLE_TRUSS_ANCHOR
        return ROLE_GABLE_PLATE_TIE if self.carries_deck else ROLE_GABLE_END_TIE


def _is_exterior_framed_wall(wall) -> bool:
    """A wall with a weather skin *and* studs. Same test ``stud_plate_tie_rows`` applies."""
    return faces_weather(wall) and any(
        m.category in ("stud", "king", "corner") for m in wall.members)


def _seated_gable_truss(roof, wall, along) -> str | None:
    """The gable-end truss lying over ``wall``'s axis, parallel and within a plate's width."""
    (x0, y0) = wall.axis[0]
    for member in roof.members:
        if member.truss is None or not member.truss.gable:
            continue
        mid = ((member.p0[0] + member.p1[0]) / 2.0, (member.p0[1] + member.p1[1]) / 2.0)
        # Perpendicular offset of the truss line from the wall axis.
        if abs((mid[0] - x0) * along[1] - (mid[1] - y0) * along[0]) < 0.15:
            return member.child_key
    return None


def _bearing_direction(model: ResolvedModel, refs) -> tuple[float, float] | None:
    """The unit direction of the roof's bearing lines, from whichever refs are walls.

    ``None`` when no ref resolves to a wall — catlin's breezeway canopy bears on two beams,
    and a roof with no bearing WALL has no wall across the end of its span to tie.
    """
    for ref in refs:
        wall = model.wall(ref)
        if wall is None:
            continue
        (x0, y0), (x1, y1) = wall.axis
        run = math.hypot(x1 - x0, y1 - y0)
        if run > 1e-9:
            return ((x1 - x0) / run, (y1 - y0) / run)
    return None


def _stud_seats(wall, along, stations) -> tuple[tuple[float, ...], tuple]:
    """The stud face nearest each station with room for the tie's leaf under the raked plates.

    No stud reaching the plates means no tie: nothing is counted that has no two members.
    """
    def at(p):
        return (p[0] - wall.axis[0][0]) * along[0] + (p[1] - wall.axis[0][1]) * along[1]

    plates = [(at(m.p0), m.z0_m, at(m.p1), m.z0_end_m)
              for m in wall.members if m.category == "raked_plate"]

    def underside(s):
        zs = [z0 + (z1 - z0) * (s - a) / (b - a) for a, z0, b, z1 in plates
              if min(a, b) - 1e-4 <= s <= max(a, b) + 1e-4]
        return min(zs, default=None)

    uprights = [(at(m.p0), cross_section(m.profile).width_m / 2.0, m.z1_m)
                for m in wall.members if m.p0 == m.p1 and m.category in _TIED_STUDS]
    faces = []
    for centre, half, top in uprights:
        for way in (1.0, -1.0):
            face, tip = centre + way * half, centre + way * (half + _LEAF_M)
            seat = [underside(s) for s in (face, tip)]
            if None not in seat and abs(underside(centre) - top) < _LEAF_M \
                    and not any(min(face, tip) < c + h - 1e-6 and max(face, tip) > c - h + 1e-6
                                for c, h, _z in uprights if c != centre):
                faces.append((face, min(seat), way))
    chosen = []
    for station in stations[:len(faces)]:  # a face each, so two stations never share a tie
        chosen.append(min(faces, key=lambda f, s=station: abs(f[0] - s)))
        faces.remove(chosen[-1])
    return (tuple(f[0] for f in sorted(chosen)), tuple((f[1], f[2]) for f in sorted(chosen)))


def gable_end_ties(model: ResolvedModel, rules: GableEndTieRules) -> list[GableEnd]:
    """Every gable-end wall in the model, with its ties located along the top plate."""
    pitch_m = max(rules.tie_pitch_ft, 0.5) * FT_TO_M
    elements = {element.tag: element
                for storey in model.plan.storeys
                for element in model.plan.storey_elements(storey.tag)}

    found: list[GableEnd] = []
    claimed: set[str] = set()
    for roof in sorted(model.roofs, key=lambda r: r.tag):
        if roof.form != "gable":
            continue
        element = elements.get(roof.tag)
        refs = tuple(getattr(element, "bearing_refs", ()) or ())
        direction = _bearing_direction(model, refs)
        if direction is None:
            continue
        deck_carriers = {tag for edge in gable_edges(model, roof) for tag in edge.walls}
        for wall in model.walls:
            if wall.storey != roof.storey or wall.is_foundation or wall.tag in refs:
                continue
            if wall.tag in claimed or not _is_exterior_framed_wall(wall):
                continue
            (x0, y0), (x1, y1) = wall.axis
            length_m = math.hypot(x1 - x0, y1 - y0)
            if length_m < 1e-9:
                continue
            midpoint = ((x0 + x1) / 2.0, (y0 + y1) / 2.0)
            if not point_in_ring(midpoint, roof.footprint):
                continue
            # Perpendicular to the bearing lines, within ~5 degrees. A dot product, so a
            # wall at any angle answers honestly rather than only the axis-aligned ones.
            along = ((x1 - x0) / length_m, (y1 - y0) / length_m)
            if abs(along[0] * direction[0] + along[1] * direction[1]) > 0.09:
                continue
            truss = _seated_gable_truss(roof, wall, along)
            count = (rules.anchors_per_gable_truss if truss else
                     max(rules.minimum_ties_per_wall,
                         int(math.floor(length_m / pitch_m + 1e-9)) + 1))
            claimed.add(wall.tag)
            stations = tuple(
                (length_m / 2.0 if count == 1 else index * length_m / (count - 1))
                for index in range(count))
            seats: tuple[tuple[float, float], ...] = ()
            if wall.tag in deck_carriers:
                stations, seats = _stud_seats(wall, along, stations)
            # Each tie's OWN plate elevation. ``wall_top_at`` interpolates ``top_z0_m`` ->
            # ``top_z1_m`` along the axis and falls back to ``z1_m`` where the wall has no
            # rake, which is exactly the two cases this rule catches in one: catlin's gable
            # walls are split AT THE RIDGE, so each is one monotonic rake and a linear
            # interpolation is the plate; the garage's are trussed and flat, and get ``z1_m``
            # unchanged. **A wall spanning a whole triangle would need the roof plane, not
            # this** — none exists here, so it is said rather than coded.
            # Under a rafter or a rake ladder the plate stops below the deck; past its toe the
            # wall's top member is the sole plate.
            sole_top = wall.frame_base_z_m + 1.5 * M_PER_IN
            station_z = tuple(
                max(sole_top, wall_top_at(wall, *point_along(wall.axis[0], wall.axis[1], s))
                    - wall.rake_plate_drop_m)
                for s in stations)
            found.append(GableEnd(
                wall_tag=wall.tag, roof_tag=roof.tag, storey=wall.storey,
                stations_m=stations,
                p0=wall.axis[0], p1=wall.axis[1],
                z_m=wall.plate_top_z_m if wall.plate_top_z_m is not None else wall.z1_m,
                station_z_m=station_z,
                axis=axis_of(wall.axis[0], wall.axis[1]), length_m=length_m,
                gable_truss=truss, plate_seats=seats,
                carries_deck=wall.tag in deck_carriers))
    return found
