"""Where S-101's hardware stands: every hanger, seat and tie of the level's decks, by its S-602
mark. A tie repeated at each joist is a table row that says so, not forty marks."""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from typehaus.emit.draw.framing_levels import FramedLevel
from typehaus.emit.draw.hardware_marks import (
    ANCHOR,
    drawn_joints,
    hardware_items,
    mark_key,
    part_marks,
)
from typehaus.emit.draw.structural_words import support_words
from typehaus.hardware import roles

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

Pt = tuple[float, float]

#: Ties the framer meets at every joist or stud: said once.
_TYPICAL = {
    roles.ROLE_SILL_TIE: "Typical: each joist and trimmer end on a sill plate",
    roles.ROLE_WALL_TOP_TIE: "Typical: joists and blocking to the top plate of the walls below",
    roles.ROLE_LATERAL_TIE_PLATE: "Typical: bottom plates of the walls above to the floor edge",
}
_KNOT_M = 0.7         #: parts this close print as one mark
_BAND_M = (0.25, 0.10)  #: how far under and over a deck's framing its hardware reaches
NOT_ON_FRAMING = frozenset({"hold_down", "pipe_strap", "equipment_anchor", "standing_seam_clamp",
                       "snow_guard"})  #: on the braced wall plans, or not framing


@dataclass(frozen=True)
class Place:
    """One part at one connection: ``points`` is empty for a typical tie."""

    mark: str
    part: str
    where: str
    anchor: str                    #: what it is fixed to, so a beam's parts share a callout
    points: tuple[Pt, ...] = ()
    typical: int = 0

    @property
    def count(self) -> int:
        return len(self.points) or self.typical


def level_hardware(model: ResolvedModel, levels: Sequence[FramedLevel]) -> list[Place]:
    """The parts that hang, seat and tie this level's decks."""
    items = hardware_items(model)
    marks = part_marks(items)
    families = {item.part: item.family for item in items}
    found: dict[tuple[str, str, str], list[Pt]] = {}
    typical: dict[tuple[str, str], int] = {}
    storeys = {level.floor.storey for level in levels}
    roofs = {roof.tag for roof in model.roofs}
    top = max(m.z1_m for level in levels for m in level.floor.members)
    for joint in drawn_joints(model):
        mark = marks.get(joint.part)
        if mark is None or families[joint.part] == ANCHOR or roofs & set(joint.members):
            continue  # cast in the pour or tying a roof: another plan has it
        level = next((lv for lv in levels if _on(lv, joint.point, joint.z_m)), None)
        if level is None and not (joint.storey in storeys and joint.z_m < top
                                  and not _on_any(model, joint)):
            continue
        if joint.role in _TYPICAL:
            typical[joint.part, joint.role] = typical.get((joint.part, joint.role), 0) + 1
            continue
        where = _joint_words(model, levels, joint)
        found.setdefault((joint.part, joint.members[0], where), []).append(joint.point)
    seats: dict[tuple[str, str], int] = {}
    known = {t for lv in levels for t in (lv.floor.tag, *(b.tag for b, _s in lv.beams),
                                          *(p.tag for p in lv.posts))}
    known |= {stair.tag for stair in model.stairs if stair.storey in storeys}
    for c in model.plan.elements_of_kind("Connector"):
        if (c.kind.value in NOT_ON_FRAMING or not c.size or c.size not in marks
                or c.hanger_spec_pair(model.plan) is not None or not known & set(c.connects)):
            continue
        if any(getattr(model.plan.by_tag(t), "element_kind", "") == "FloorSystem"
               and t not in known for t in c.connects):
            continue  # another level's joists, on a post that reaches this one
        where = join_words(_tag_words(model, levels, tag) for tag in c.connects[:2])
        if any(getattr(model.plan.by_tag(t), "element_kind", "") == "Stair"
               for t in c.connects):  # the stair is not on this plan
            seats[c.size, where] = seats.get((c.size, where), 0) + 1
            continue
        found.setdefault((c.size, connector_anchor(model, c.connects), where), []
                         ).append(c.position.xy_m)
    places = [Place(marks[part], part, where or "As drawn", anchor, tuple(points))
              for (part, anchor, where), points in found.items()]
    places += [Place(marks[part], part, _TYPICAL[role], "", (), count)
               for (part, role), count in typical.items()]
    places += [Place(marks[part], part, where, "", (), n) for (part, where), n in seats.items()]
    return places


def _on(level: FramedLevel, point: Pt, z_m: float) -> bool:
    members = level.floor.members
    xs = [p[0] for m in members for p in (m.p0, m.p1)]
    ys = [p[1] for m in members for p in (m.p0, m.p1)]
    return (min(m.z0_m for m in members) - _BAND_M[0] <= z_m
            <= max(m.z1_m for m in members) + _BAND_M[1]
            and min(xs) - 0.5 <= point[0] <= max(xs) + 0.5
            and min(ys) - 0.5 <= point[1] <= max(ys) + 0.5)


def _on_any(model: ResolvedModel, joint) -> bool:
    """Whether another deck's framing holds the joint."""
    for floor in model.floors:
        if floor.members and (min(m.z0_m for m in floor.members) - _BAND_M[0] <= joint.z_m
                              <= max(m.z1_m for m in floor.members) + _BAND_M[1]):
            return True
    return False


def connector_anchor(model: ResolvedModel, tags: Sequence[str]) -> str:
    kinds = {tag: getattr(model.plan.by_tag(tag), "element_kind", "") for tag in tags}
    for kind in ("Post", "Beam"):
        if found := next((tag for tag in tags if kinds[tag] == kind), None):
            return found
    return "/".join(sorted(tags))


def _joint_words(model: ResolvedModel, levels: Sequence[FramedLevel], joint) -> str:
    """``J2 to BM1``: the member held, then what holds it."""
    carrier, carried = joint.members[0], joint.members[-1]
    near = min(((_gap(joint.point, m), mark) for lv in levels for m in lv.floor.members
                if m.profile == carried and (mark := lv.marks.get(
                    f"{lv.floor.tag}/{m.category}/{carried}"))), default=(1.0, ""))
    held = near[1] if near[0] < _KNOT_M else _tag_words(model, levels, carried)
    to = _tag_words(model, levels, carrier)
    if joint.role in (roles.ROLE_POST_BASE, roles.ROLE_POST_CAP):
        held, to = to, held
    if any(m.category == "landing_framing" and m.profile == carried
           and _gap(joint.point, m) < _KNOT_M
           for stair in model.stairs for m in stair.members):
        return ("Stair landing framing to its posts" if ":" not in carrier else
                "Stair landing joists to its rims")
    return join_words((held, to))


def join_words(words: Iterable[str]) -> str:
    text = " to ".join(w for w in words if w)
    return text[:1].upper() + text[1:]


def _gap(point: Pt, member) -> float:
    return min(math.dist(point, member.p0[:2]), math.dist(point, member.p1[:2]))


def _tag_words(model: ResolvedModel, levels: Sequence[FramedLevel], tag: str) -> str:
    marks = levels[0].marks
    if tag in marks:
        return marks[tag]
    if ":" in tag:  # a floor's own member, ``<floor uid>:trimmer-FO-..``
        uid, key = tag.split(":", 1)
        for level in levels:
            if level.floor.uid == uid:
                member = next((m for m in level.floor.members if m.child_key == key), None)
                if member is not None:
                    return marks.get(f"{level.floor.tag}/{member.category}/{member.profile}", "")
        return ""
    kind = getattr(model.plan.by_tag(tag), "element_kind", "")
    if kind == "FloorSystem":
        return marks.get(f"{tag}/category:joist", "joists")
    if kind == "FloorOpening":
        return "floor opening framing"
    if kind == "Stair":
        return "stair stringers"
    words = support_words(model, tag, marks)
    return words[:1].lower() + words[1:]


@dataclass(frozen=True)
class Callout:
    """What one leader says and the connections it names."""

    text: str
    points: tuple[Pt, ...]


def hardware_callouts(places: Sequence[Place]) -> list[Callout]:
    """Parts on one beam in one callout, and parts at one spot in one callout."""
    lines: dict[str, list[Place]] = {}
    knots: list[tuple[list[Pt], list[Place]]] = []
    for place in places:
        if not place.points:
            continue
        if _reach(place.points) > _KNOT_M:
            lines.setdefault(place.anchor, []).append(place)
            continue
        home = next((k for k in knots if min(math.dist(a, b) for a in k[0]
                                             for b in place.points) < _KNOT_M), None)
        if home is None:
            knots.append((list(place.points), [place]))
        else:
            home[0].extend(place.points)
            home[1].append(place)
    out = [_callout(found) for found in lines.values()]
    return out + [_callout(found) for _points, found in knots]


def _callout(places: Sequence[Place]) -> Callout:
    counts: dict[str, int] = {}
    for place in places:
        counts[place.mark] = counts.get(place.mark, 0) + place.count
    words = [mark if n == 1 else f"{mark} ({n})"
             for mark, n in sorted(counts.items(), key=lambda item: mark_key(item[0]))]
    return Callout(", ".join(words), tuple(dict.fromkeys(p for pl in places for p in pl.points)))


def _reach(points: Sequence[Pt]) -> float:
    return math.dist((min(p[0] for p in points), min(p[1] for p in points)),
                     (max(p[0] for p in points), max(p[1] for p in points)))
