"""Which runs stand in the same place: the measure behind ``mep.run_interference``.

:class:`RunField` holds every run's envelope once and answers two questions with one
arithmetic: which pairs interpenetrate as drawn (the check), and which runs a track would
meet if it were laid somewhere else (``run_moves``, which offers a move only after asking).
What pardons a contact (a fitting, a shared hole, a kit lead, a drain tap) is the check's own
docstring; the code for it is here.
"""

from __future__ import annotations

import math
from typing import Any

from typehaus.checks.registry import CheckContext, shared

#: Overlap below this is coordinate noise rather than a clash. A sixteenth of an inch is the
#: grid every coordinate in this repo is authored on, so anything under it is two runs that
#: were drawn to touch.
TOUCH_TOLERANCE_M = 0.0015875

#: A joint is a POINT and a fitting is a BODY, so some reach around the joint is owed: a wye
#: sweeping into a stack occupies several diameters of it, and grading that sweep as a clash
#: would report every fitting in the house. The catalog records no laying length — every
#: ``center_to_face_in`` in ``library/fittings.py`` is ``None`` with a ``data_note`` saying
#: no submittal has been read — so this is a stated convention, not a dimension: **three
#: times the larger of the two runs' half-sections**, which covers a full-sweep fitting on
#: the bigger of the pair. Contact further away than that is not the fitting.
JOINT_REACH_FACTOR = 3.0

#: How far a pair's overlap may stand proud of the shared hole that pardons it — a run's
#: envelope is wider than the hole's edge by its own lagging. The joint band's 3" pad.
SLEEVE_SLACK_M = 0.0762


class RunField:
    """Every run's envelope, and what pardons two of them for touching. Read-only."""

    def __init__(self, ctx: CheckContext) -> None:
        from shapely import STRtree

        from typehaus.resolve.mep_envelopes import (
            envelopes,
            run_polylines,
            run_sections,
            run_systems,
        )
        from typehaus.resolve.mep_queries import schematic_conduits

        # A schematic raceway is disclosed, never graded: see the check.
        self.gaps = schematic_conduits(ctx.model)
        self.every = envelopes(ctx.model)
        self.shells = [e for e in self.every if e.prisms and e.tag not in self.gaps]
        self.tracks: dict[str, tuple[tuple, tuple]] = {}
        self.kinds: dict[str, str] = {}
        for kind, tag, path, z in run_polylines(ctx.model):
            self.tracks[tag], self.kinds[tag] = (path, z), kind
        self.sections = run_sections(ctx.model)
        self.legs = _legs(self.tracks, self.sections)
        self.systems = run_systems(ctx.model)
        self.drain_grades = _drain_grades(ctx)
        self._bundled = _bundled_pairs(ctx)
        self._sleeves = _sleeves(ctx)
        self._leads = _kit_leads(ctx)
        self._taps = _drain_taps(ctx)
        self.flat = [(shell.tag, prism) for shell in self.shells for prism in shell.prisms]
        self._index = STRtree([prism.footprint for _tag, prism in self.flat])

    def worst(self) -> dict[tuple[str, str], tuple[float, Any, int, int]]:
        """``pair -> (score, contact, leg of the first, leg of the second)``, deepest each."""
        out: dict[tuple[str, str], tuple[float, Any, int, int]] = {}
        joints: dict[tuple[str, str], tuple[tuple, float]] = {}
        for position, (tag, prism) in enumerate(self.flat):
            for other_position in self._index.query(prism.footprint):
                other_position = int(other_position)
                if other_position <= position:
                    continue
                other_tag, other = self.flat[other_position]
                if other_tag == tag or not _bands_meet(prism, other):
                    continue
                pair = (tag, other_tag) if tag < other_tag else (other_tag, tag)
                if pair in self._bundled:
                    continue
                if pair not in joints:
                    joints[pair] = self._joints(pair, *(self.tracks.get(t, ((), ()))
                                                        for t in pair))
                near, far = self.legs.get((tag, prism.segment)), self.legs.get(
                    (other_tag, other.segment))
                contact = self._contact(near, prism, far, other, joints[pair])
                if contact is None:
                    continue
                if pair not in out or contact.score_m > out[pair][0]:
                    # In PAIR order, not iteration order: the message names the runs sorted
                    # and would otherwise hang one run's leg off the other's name.
                    ordered = contact if tag < other_tag else _swapped(contact)
                    legs = ((prism.segment, other.segment) if tag < other_tag
                            else (other.segment, prism.segment))
                    out[pair] = (contact.score_m, ordered, *legs)
        return out

    def met_by(self, tag: str, path: tuple, z: tuple, *,
               only: str | None = None) -> frozenset[str]:
        """The runs ``tag`` would interpenetrate if it were laid along ``path`` and ``z``."""
        from typehaus.resolve.mep_envelopes import run_envelope

        section = self.sections.get(tag, (0.0, 0.0, None))
        legs = _legs({tag: (path, z)}, {tag: section})
        joints: dict[tuple[str, str], tuple[tuple, float]] = {}
        out: set[str] = set()
        for prism in run_envelope(self.kinds.get(tag, "pipe"), tag, path, z, section).prisms:
            for position in self._index.query(prism.footprint):
                other_tag, other = self.flat[int(position)]
                if (other_tag == tag or other_tag in out or only not in (None, other_tag)
                        or not _bands_meet(prism, other)):
                    continue
                pair = (tag, other_tag) if tag < other_tag else (other_tag, tag)
                if pair in self._bundled:
                    continue
                if pair not in joints:
                    joints[pair] = self._joints(pair, *(
                        (path, z) if t == tag else self.tracks.get(t, ((), ())) for t in pair))
                if self._contact(legs.get((tag, prism.segment)), prism,
                                 self.legs.get((other_tag, other.segment)), other,
                                 joints[pair]) is not None:
                    out.add(other_tag)
        return frozenset(out)

    def _joints(self, pair: tuple[str, str], first: tuple, second: tuple) -> tuple[tuple, float]:
        from typehaus.resolve.mep_envelopes import run_joints

        return (run_joints(first, second) if self.may_join(pair) else (),
                _joint_reach_m(self.sections, pair))

    def may_join(self, pair: tuple[str, str]) -> bool:
        """Whether this pair's systems can meet at a fitting. A tag with no system record (a
        hand-built test track) keeps the geometric reading."""
        from typehaus.resolve.mep_envelopes import systems_join

        first, second = self.systems.get(pair[0]), self.systems.get(pair[1])
        return first is None or second is None or systems_join(first, second)

    def _contact(self, near: Any, prism: Any, far: Any, other: Any,
                 joints: tuple[tuple, float]) -> Any:
        """The unpardoned contact between two legs whose prisms met, or None."""
        from typehaus.resolve.mep_clearance import segment_clearance

        if near is None or far is None or not prism.footprint.intersects(other.footprint):
            return None
        contact = segment_clearance(near, far, joints=joints[0], joint_reach_m=joints[1])
        if contact is None or contact.score_m <= TOUCH_TOLERANCE_M:
            return None
        tag, other_tag = near.tag, far.tag
        pair = (tag, other_tag) if tag < other_tag else (other_tag, tag)
        if (_in_sleeve(self._sleeves.get(pair, ()), prism, other)
                or _kit_lead_pair(self._leads, tag, other_tag, contact)
                or any(math.dist(contact.point, tap[:2]) <= reach
                       for tap, reach in self._taps.get(pair, ()))):
            return None
        return contact


def run_field(ctx: CheckContext) -> RunField:
    """The model's one field for this check run (``registry.shared``)."""
    return shared(ctx, "run_contacts.field", lambda: RunField(ctx))


def _drain_grades(ctx: CheckContext) -> dict[str, float]:
    """``drain tag -> the fall in inches per foot ``mep.drain_slope`` holds it to``."""
    from typehaus.resolve.mep_slope import (
        CONDENSATE_FLOOR_IN_PER_FT,
        minimum_drain_slope_in_per_ft,
    )

    return {run.tag: (minimum_drain_slope_in_per_ft(
                run.diameter_m, getattr(run, "reduced_slope_approval", None))[0]
                if run.sanitary else CONDENSATE_FLOOR_IN_PER_FT)
            for run in getattr(ctx.model, "pipe_runs", ()) if run.system == "drain"}


def _bands_meet(prism: Any, other: Any) -> bool:
    """The coarse filter: banded prisms that do not meet cannot have a contact, and this is
    the test that keeps the pair loop cheap."""
    return (min(prism.z1_m, other.z1_m) - max(prism.z0_m, other.z0_m)) > TOUCH_TOLERANCE_M


def _swapped(contact: Any) -> Any:
    from typehaus.resolve.mep_clearance import Contact

    return Contact(contact.score_m, contact.plan_depth_m, contact.z_depth_m, contact.point,
                   contact.far_z_m, contact.near_z_m)


def _legs(tracks: dict[str, tuple[tuple, tuple]],
          sections: dict[str, tuple[float, float, str | None]]) -> dict:
    """``(tag, leg index) -> Segment`` — the same geometry the prisms were built from.

    Built from ``run_polylines`` and ``run_sections`` rather than read back off a prism,
    because a prism has already thrown the two things the measure needs away: which way the
    leg falls, and where its centreline is.
    """
    from typehaus.resolve.mep_clearance import Segment
    from typehaus.resolve.mep_envelopes import insulation_thickness_m

    out: dict[tuple[str, int], Segment] = {}
    for tag, (path, z) in tracks.items():
        half_w, half_d, insulation = sections.get(tag, (0.0, 0.0, None))
        lagging = insulation_thickness_m(insulation) or 0.0
        if len(path) < 2 or len(z) != len(path):
            continue
        for leg in range(len(path) - 1):
            out[(tag, leg)] = Segment(tag=tag, index=leg, a=path[leg], b=path[leg + 1],
                                      za=z[leg], zb=z[leg + 1],
                                      half_w_m=half_w + lagging, half_d_m=half_d + lagging)
    return out


def _joint_reach_m(sections: dict, pair: tuple[str, str]) -> float:
    """How far from a joint a fitting may still reach — see :data:`JOINT_REACH_FACTOR`.

    Off the **envelope's** half-section, lagging included, not the bare pipe's. The contact
    being pardoned is a contact between envelopes: two 3/4" hot branches meeting at a tee
    are 7/8" of copper and 2" of fiberglass sleeve, and a reach measured on the copper
    (1.7") is shorter than the overlap the sleeves make at a plain perpendicular tee (3").
    """
    from typehaus.resolve.mep_envelopes import insulation_thickness_m

    return JOINT_REACH_FACTOR * max(
        max(half_w, half_d) + (insulation_thickness_m(lagging) or 0.0)
        for half_w, half_d, lagging in (sections.get(tag, (0.0, 0.0, None)) for tag in pair))


def _in_sleeve(holes, prism, other) -> bool:
    """Whether the WHOLE overlap of these two prisms lies inside one of the pair's holes.

    The overlap, not the contact's deepest station: two risers touching over three storeys
    have their deepest point wherever the measure lands, and a deck hole containing that
    one station would pardon the other two storeys. :data:`SLEEVE_SLACK_M` lets a run's
    envelope stand proud of the hole it passes through.
    """
    if not holes:
        return False
    plan = prism.footprint.intersection(other.footprint)
    z_low, z_high = max(prism.z0_m, other.z0_m), min(prism.z1_m, other.z1_m)
    return any(low - SLEEVE_SLACK_M <= z_low and z_high <= high + SLEEVE_SLACK_M
               and footprint.buffer(SLEEVE_SLACK_M).covers(plan)
               for footprint, low, high in holes)


def _sleeves(ctx: CheckContext) -> dict[tuple[str, str], list[tuple[object, float, float]]]:
    """``pair -> [(hole footprint, z low, z high)]`` for every hole naming both runs.

    Two runs through one sleeve are two runs through one sleeve. The hole was authored for
    both of them, which is a statement somebody made on purpose, and it is the only place
    this check takes the model's word rather than its geometry. **The word covers the hole
    and nothing else**: it used to pardon the pair everywhere, so one shared deck hole would
    have laundered a clash a storey away.

    A wall's rough opening is its band from sill to head; a deck's ``FloorOpening`` is its
    ring over the deck's framing band.
    """
    from shapely.geometry import Polygon

    from typehaus.resolve.mep_envelopes import opening_prisms

    holes: list[tuple[tuple[str, ...], object, float, float]] = [
        (names, prism, low, high)
        for _tag, _door, _host, prism, low, high, names in opening_prisms(ctx.model)]
    for deck in getattr(ctx.model, "floors", ()):
        for _tag, ring, names in getattr(deck, "penetrations", ()):
            if len(ring) < 3:
                continue
            placed = [m.z0_m for m in deck.members if m.z0_m is not None]
            low = min([deck.deck_z0_m, *placed])
            high = max(deck.deck_top_at(*ring[0][:2]), deck.deck_z0_m)
            holes.append((names, Polygon(ring), low, high))
    out: dict[tuple[str, str], list[tuple[object, float, float]]] = {}
    for names, footprint, low, high in holes:
        tags = sorted(set(names))
        for i, first in enumerate(tags):
            for second in tags[i + 1:]:
                out.setdefault((first, second), []).append((footprint, low, high))
    return out


def _kit_leads(ctx: CheckContext) -> dict[str, list[tuple[str, tuple, float]]]:
    """``run -> [(equipment, port point, lead length)]`` for each derived port-kit lead."""
    out: dict[str, list[tuple[str, tuple, float]]] = {}
    for part in getattr(ctx.model, "duct_parts", ()):
        if part.kind in ("flex", "transition") and part.other and part.port:
            out.setdefault(part.run_tag, []).append(
                (part.other, tuple(part.point), part.length_m or 0.0))
    return out


def _drain_taps(ctx: CheckContext) -> dict[tuple[str, str], list[tuple[tuple, float]]]:
    """``(duct, pipe) -> [(tap point, reach)]``: a drain pipe meets its duct at the tee."""
    out: dict[tuple[str, str], list[tuple[tuple, float]]] = {}
    ducts = {d.tag: d for d in ctx.model.ducts}
    for part in getattr(ctx.model, "duct_parts", ()):
        duct = ducts.get(part.run_tag)
        if part.kind != "drain_tee" or not part.other or duct is None:
            continue
        pair = tuple(sorted((part.run_tag, part.other)))
        reach = (duct.diameter_m or duct.width_m) + TOUCH_TOLERANCE_M
        out.setdefault(pair, []).append((tuple(part.point), reach))
    return out


def _kit_lead_pair(leads, tag: str, other_tag: str, contact) -> bool:
    """Two runs touching inside their kit leads off ONE machine: the maker's port spacing.

    Broan's 8" outdoor/exhaust ports stand 9 3/4" apart and its kit puts a lagged lead on
    each, so the two lead envelopes overlap at the collars by construction. That is the
    product, not a route; contact past either lead is still graded."""
    mine, theirs = leads.get(tag), leads.get(other_tag)
    if not mine or not theirs:
        return False

    def within(entries, z, machine):
        reach = sum(length for owner, _pt, length in entries if owner == machine)
        return any(owner == machine and math.dist(
            (*contact.point, z), point) <= reach + TOUCH_TOLERANCE_M
            for owner, point, _length in entries)

    machines = {owner for owner, _pt, _l in mine} & {owner for owner, _pt, _l in theirs}
    return any(within(mine, contact.near_z_m, m) and within(theirs, contact.far_z_m, m)
               for m in machines)


def _bundled_pairs(ctx: CheckContext) -> set[tuple[str, str]]:
    """Pairs of risers that are two systems of ONE ``VentRun`` — see the module docstring."""
    from typehaus.model.mep import VentRun
    from typehaus.resolve.vent_termination import riser_pieces

    out: set[tuple[str, str]] = set()
    for element in ctx.model.plan.all_elements():
        if not isinstance(element, VentRun):
            continue
        tags = sorted(tag for tag, *_rest in riser_pieces(ctx.model, element))
        for i, first in enumerate(tags):
            for second in tags[i + 1:]:
                out.add((first, second))
    return out
