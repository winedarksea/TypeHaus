"""Which parts of a door or window move, and on what joints, for a simulator.

Leaf boxes are read off the drawn parts (``geometry_openings``), so picture and motion agree.
World plan frame, metres, z up, closed pose; a joint value of 0 is closed and a positive
axis follows the right-hand rule. A leaf's ``modes`` are alternative joints: one at a time,
changed only from closed. Boxes are square-edged and drawn without running gaps, so a
consumer should not collide a leaf with its own frame.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

from typehaus.model.enums import DoorOperation, WindowOperation
from typehaus.resolve.compass import wall_outward_normal
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.geometry_door_products import handing
from typehaus.resolve.geometry_ir import GPrism
from typehaus.resolve.opening_hand import opening_operation, passive_leaf_index

#: No product in the model publishes a tilt angle; exported with ``nominal`` set.
NOMINAL_TILT_DEGREES = 8.0
_BIFOLD_MAXIMUM_DEGREES = 90.0  # leaves meet face to face

_MOVING = {"leaf", "glass", "glazing", "sliding_panel", "bifold_leaf", "sash"}


@dataclass(frozen=True)
class Box:
    center: tuple[float, float, float]
    half: tuple[float, float, float]  # along the leaf, across it, up
    yaw_degrees: float


@dataclass(frozen=True)
class Joint:
    name: str  # swing | fold | slide | turn | tilt
    kind: str  # "hinge" (degrees) | "slide" (metres)
    pivot: tuple[float, float, float]
    axis: tuple[float, float, float]
    range: tuple[float, float]
    follows: str | None = None  # leaf whose joint drives this one, at ``ratio``
    ratio: float | None = None
    nominal: bool = False  # the limit is assumed, not a product fact


@dataclass(frozen=True)
class Leaf:
    name: str
    box: Box
    modes: tuple[Joint, ...]
    parent: str | None = None  # None: the wall
    passive: bool = False  # normally bolted


@dataclass(frozen=True)
class OpeningMotion:
    leaves: tuple[Leaf, ...] = ()
    pocket_cavity: Box | None = None  # the slot a simulator leaves open in its wall
    not_modelled: str | None = None
    note: str | None = None


@dataclass(frozen=True)
class _Span:
    """A drawn box in its wall's frame: along from the wall start, normal off the axis."""

    a0: float
    a1: float
    n0: float
    n1: float
    z0: float
    z1: float

    @property
    def along(self) -> float:
        return (self.a0 + self.a1) / 2

    @property
    def normal(self) -> float:
        return (self.n0 + self.n1) / 2

    def face(self, side: float) -> float:
        return self.n1 if side > 0 else self.n0


def _union(spans) -> _Span:
    lows, highs = ("a0", "n0", "z0"), ("a1", "n1", "z1")
    return _Span(**{f: min(getattr(s, f) for s in spans) for f in lows},
                 **{f: max(getattr(s, f) for s in spans) for f in highs})


class _Frame:
    def __init__(self, wall) -> None:  # noqa: ANN001
        self.origin, self.t, self.n, _length = wall_frame(wall)
        self.yaw = math.degrees(math.atan2(self.t[1], self.t[0]))

    def point(self, along: float, normal: float, z: float) -> tuple[float, float, float]:
        return tuple(self.origin[i] + self.t[i] * along + self.n[i] * normal
                     for i in (0, 1)) + (z,)

    def span(self, solid: GPrism) -> _Span:
        rel = [(x - self.origin[0], y - self.origin[1]) for x, y in solid.ring]
        a = [x * self.t[0] + y * self.t[1] for x, y in rel]
        n = [x * self.n[0] + y * self.n[1] for x, y in rel]
        return _Span(min(a), max(a), min(n), max(n), solid.z0_m, solid.z1_m)

    def box(self, s: _Span) -> Box:
        return Box(self.point(s.along, s.normal, (s.z0 + s.z1) / 2),
                   ((s.a1 - s.a0) / 2, (s.n1 - s.n0) / 2, (s.z1 - s.z0) / 2), self.yaw)

    def hinge(self, name: str, span: _Span, edge: float, side: float,
              opening_side: float, maximum: float, nominal: bool) -> Joint:
        """A vertical hinge at ``edge`` (-1/+1 end of the leaf) on the ``opening_side`` face."""
        along = span.a1 if edge > 0 else span.a0
        return Joint(name, "hinge", self.point(along, span.face(side), span.z0),
                     (0.0, 0.0, -edge * opening_side), (0.0, maximum), nominal=nominal)


def opening_motion(model, opening) -> OpeningMotion:  # noqa: ANN001
    """The moving leaves of one resolved opening; empty for a void or a fixed unit."""
    if opening.kind == "rough_opening":
        return OpeningMotion()
    element = model.plan.by_tag(opening.tag)
    operation = opening_operation(model.plan, element)
    is_window = opening.kind == "window"
    if is_window and operation == WindowOperation.FIXED.value:
        return OpeningMotion()
    if is_window and operation is None:
        return OpeningMotion(not_modelled="untyped window: operation unknown")
    if operation == DoorOperation.OVERHEAD.value:
        return OpeningMotion(not_modelled="overhead sectional door: track and panels unmodelled")
    if is_window and operation != WindowOperation.TILT_TURN.value:
        return OpeningMotion(not_modelled=f"{operation} window: motion unmodelled")
    if is_window and opening.lites > 1:
        return OpeningMotion(not_modelled="mulled tilt-turn: which lites open is unstated")
    wall = model.wall(opening.host_wall)
    drawn = model.geometry.by_uid(opening.uid) if model.geometry is not None else None
    frame = _Frame(wall) if wall is not None else None
    moving = {"sash", "glass"} if is_window else _MOVING
    spans = [] if drawn is None else [
        frame.span(solid) for part in drawn.parts
        if part.key.split(":")[0] in moving or part.key.startswith("bookcase_")
        for solid in part.solids if isinstance(solid, GPrism)]
    if not spans:
        return OpeningMotion(not_modelled="no leaf is drawn")
    maximum = float(getattr(element, "maximum_opening_degrees", 90.0))
    assumed = "maximum_opening_degrees" not in element.model_fields_set  # the 90 default
    hinge_sign, swing_sign = handing(opening)

    if is_window:
        outward = wall_outward_normal(wall, model)
        inward = -1.0 if outward[0] * frame.n[0] + outward[1] * frame.n[1] > 0 else 1.0
        sash = _union(spans)
        tilt = Joint("tilt", "hinge", frame.point(sash.along, sash.face(inward), sash.z0),
                     (-inward * frame.t[0], -inward * frame.t[1], 0.0),
                     (0.0, NOMINAL_TILT_DEGREES), nominal=True)
        turn = frame.hinge("turn", sash, hinge_sign, inward, inward, maximum, assumed)
        return OpeningMotion((Leaf("sash", frame.box(sash), (turn, tilt)),))
    if operation == DoorOperation.BIFOLD.value:
        return OpeningMotion(_bifold(frame, spans, hinge_sign, swing_sign,
                                     min(maximum, _BIFOLD_MAXIMUM_DEGREES), assumed))
    if operation == DoorOperation.POCKET.value:
        return _pocket(frame, opening, _union(spans))
    middle = opening.center_along_m
    pair = [_union([s for s in spans if (s.along > middle) == high])
            for high in (False, True)] if operation in (
                DoorOperation.SLIDE.value, DoorOperation.DOUBLE_SWING.value) else []
    if operation == DoorOperation.SLIDE.value:
        return _sliding(frame, pair, swing_sign)
    if operation == DoorOperation.DOUBLE_SWING.value:
        joints = [frame.hinge("swing", span, edge, swing_sign, swing_sign, maximum, assumed)
                  for edge, span in zip((-1.0, 1.0), pair, strict=True)]
        word = opening.hand.passive_leaf  # None for a word that names neither jamb
        hinges = [[j.pivot[:2]] for j in joints]
        passive = None if word is None else passive_leaf_index(word, hinges)
        return OpeningMotion(tuple(
            Leaf(f"leaf_{i}", frame.box(span), (joint,), passive=i == passive)
            for i, (span, joint) in enumerate(zip(pair, joints, strict=True))))
    leaf = _union(spans)
    joint = frame.hinge("swing", leaf, hinge_sign, swing_sign, swing_sign, maximum, assumed)
    return OpeningMotion((Leaf("leaf", frame.box(leaf), (joint,)),))


def _bifold(frame: _Frame, spans, hinge: float, swing: float,  # noqa: ANN001
            maximum: float, assumed: bool) -> tuple[Leaf, ...]:
    """Two pairs, or with two panels the one at the ``hinge`` jamb: the outer leaf hangs on its
    jamb and the inner folds back at twice the angle.

    The jamb pivot is on the swing face and the fold on the other, which stacks the pair face
    to face and holds the inner leaf's free end on the jamb pivot's line.
    """
    ordered = sorted(spans, key=lambda s: s.along)
    leaves: list[Leaf] = []
    pairs = [("start", -1.0, ordered[:2]), ("end", 1.0, ordered[::-1][:2])]
    if len(ordered) == 2:
        pairs = [pairs[hinge > 0]]
    for side, edge, (outer, inner) in pairs:
        jamb = frame.hinge("fold", outer, edge, swing, swing, maximum, assumed)
        gap_middle = ((outer.a1 + inner.a0) if edge < 0 else (outer.a0 + inner.a1)) / 2
        fold = Joint("fold", "hinge", frame.point(gap_middle, outer.face(-swing), outer.z0),
                     jamb.axis, (-2 * maximum, 0.0), follows=f"{side}_outer", ratio=-2.0,
                     nominal=assumed)
        leaves += [Leaf(f"{side}_outer", frame.box(outer), (jamb,)),
                   Leaf(f"{side}_inner", frame.box(inner), (fold,), parent=f"{side}_outer")]
    return tuple(leaves)


def _pocket(frame: _Frame, opening, leaf: _Span) -> OpeningMotion:  # noqa: ANN001
    sign = opening.pocket_sign
    if not sign or not opening.pocket_run_m:
        return OpeningMotion(not_modelled="pocket door with no resolved cavity")
    cased, middle = opening.cased_product, opening.center_along_m
    face = opening.width_m / 2 - (cased.jamb_allowance_m if cased else 0.0)
    trailing, leading = (leaf.a0, leaf.a1) if sign > 0 else (leaf.a1, leaf.a0)
    cavity_end = middle + sign * (opening.width_m / 2 + opening.pocket_run_m)
    travel = min(sign * (middle + sign * face - trailing), sign * (cavity_end - leading))
    half_slot = (leaf.n1 - leaf.n0) / 2 + (cased.pocket_slot_gap_m if cased else 0.0)
    ends = sorted((middle + sign * face, cavity_end))
    cavity = _Span(*ends, leaf.normal - half_slot, leaf.normal + half_slot,
                   cased.base_z_m if cased else leaf.z0, cased.head_z_m if cased else leaf.z1)
    joint = Joint("slide", "slide", frame.point(leaf.along, leaf.normal, leaf.z0),
                  (sign * frame.t[0], sign * frame.t[1], 0.0), (0.0, travel))
    return OpeningMotion((Leaf("leaf", frame.box(leaf), (joint,)),),
                         pocket_cavity=frame.box(cavity))


def _sliding(frame: _Frame, pair: list[_Span], room: float) -> OpeningMotion:
    """Two panels, each running behind the other in its own lane."""
    note = None
    low, high = pair
    if abs(low.normal - high.normal) < 1e-6:  # a glazed slider is drawn coplanar
        shift = room * (low.n1 - low.n0) / 2
        low, high = (_Span(s.a0, s.a1, s.n0 + d, s.n1 + d, s.z0, s.z1)
                     for s, d in ((low, shift), (high, -shift)))
        note = "drawn coplanar; boxes are offset half a thickness into two lanes"
    travel = high.along - low.along
    leaves = tuple(
        Leaf(f"panel_{i}", frame.box(span), (Joint(
            "slide", "slide", frame.point(span.along, span.normal, span.z0),
            (way * frame.t[0], way * frame.t[1], 0.0), (0.0, travel)),))
        for i, (span, way) in enumerate(((low, 1.0), (high, -1.0))))
    return OpeningMotion(leaves, note=note)


def _rounded(value):  # noqa: ANN001, ANN202
    if isinstance(value, float):
        return round(value, 6) + 0.0  # no -0.0
    if isinstance(value, dict):
        return {key: _rounded(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_rounded(item) for item in value]
    return value


def motion_json(model, opening) -> dict:  # noqa: ANN001
    return _rounded(asdict(opening_motion(model, opening)))


__all__ = ["NOMINAL_TILT_DEGREES", "Box", "Joint", "Leaf", "OpeningMotion",
           "motion_json", "opening_motion"]
