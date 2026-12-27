"""S-101's schedules, notes and open items, read off the level's framing (``framing_levels``)."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Sequence
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Point

from typehaus.emit.draw.beam_bearing_words import end_bearings
from typehaus.emit.draw.foundation_marks import column_span
from typehaus.emit.draw.framing_levels import (
    MEMBER_CATEGORY_TITLES,
    FramedLevel,
    jamb_studs,
    joist_spacing_in,
    opening_for_header,
    scheduled_members,
)
from typehaus.emit.draw.open_item_checks import size_item
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.place import house_preferences
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_words import (
    counted,
    member_words,
    structure_words,
    support_words,
)
from typehaus.emit.draw.stud_stack_note import stud_stack_notes
from typehaus.emit.draw.typography import made_ft_in_m
from typehaus.emit.draw.view_index import view_index
from typehaus.findings import Finding, Result, Severity
from typehaus.resolve.model import ResolvedModel, ResolvedWall

if TYPE_CHECKING:
    from typehaus.emit.draw.framing_hardware import Place

NONE = "—"
FLAT = "laid flat"
_FLAT_M = 0.045  #: one 2x on its side
_MEETS_M = 0.1   #: a stud's center this near a header's end holds it
_HELD_M = 0.05    #: a joist end this near a rim's centerline, or a hanger's station, is on it
#: What a joist end is fastened into that keeps it upright.
_HOLDS_END = ("rim", "header", "ledger", "blocking")
#: Where a member kind goes, for the kinds no spacing describes.
_PLACE = {"trimmer": "At openings", "header": "At openings", "rim": "Floor edges",
          "blocking": "As drawn", "sister_joist": "As drawn", "strongback": "As drawn"}


def build_framing_schedules(model: ResolvedModel, level: FramedLevel) -> list[ScheduleTable]:
    """The keyed schedules for one deck."""
    return build_storey_framing_schedules(model, (level,))


def build_storey_framing_schedules(model: ResolvedModel, levels: Sequence[FramedLevel],
                                   hardware: Sequence[Place] = ()) -> list[ScheduleTable]:
    """The keyed schedules for a whole storey: every row is a mark on the plan."""
    if not levels:
        return []
    below = {level.bearing_storey for level in levels}
    tables = [_member_schedule(levels), beam_post_schedule(model, *_borne(levels)),
              header_schedule(model, [(level.marks, *row) for level in levels
                                      for row in level.headers], "WALLS BELOW THIS FLOOR",
                              [wall for wall in model.walls if wall.storey in below]),
              hardware_schedule(model, hardware)]
    return [table for table in tables if table.rows]


def _member_schedule(levels: Sequence[FramedLevel]) -> ScheduleTable:
    rows = []
    for category, _prefix, title in MEMBER_CATEGORY_TITLES:
        found: dict[str, list] = {}
        where: dict[str, str] = {}
        for level in levels:
            for member in scheduled_members(level, category):
                mark = level.marks[f"{level.floor.tag}/{category}/{member.profile}"]
                found.setdefault(mark, []).append(member)
                where[mark] = _PLACE.get(category) or f'{joist_spacing_in(level.system):.0f}" o.c.'
        rows += [(mark, title.capitalize(), member_words(members[0].profile), where[mark],
                  str(len(members)), made_ft_in_m(max(m.length_m for m in members)))
                 for mark, members in found.items()]
    return ScheduleTable(title="JOIST AND FLOOR FRAMING SCHEDULE",
                         columns=("MARK", "MEMBER", "SIZE", "SPACING OR PLACE", "PIECES",
                                  "LONGEST"), rows=tuple(rows))


def _borne(levels: Sequence[FramedLevel]) -> tuple[dict, dict, dict]:
    return (levels[0].marks, {b.tag: (b, span) for lv in levels for b, span in lv.beams},
            {post.tag: post for lv in levels for post in lv.posts})


def _bears(mark: str) -> str:
    return f"framing.bears.{mark}"


def beam_post_schedule(model: ResolvedModel, marks: dict, beams: dict,
                       posts: dict) -> ScheduleTable:
    """``beams`` is ``{tag: (Beam, length m)}``, ``posts`` ``{tag: Post}``."""
    rows = [(marks[tag], "Ledger" if beam.ledger_on else "Beam", _material(model, beam),
             made_ft_in_m(span), beam_supports(model, beam, marks) or open_cell(_bears(marks[tag])))
            for tag, (beam, span) in beams.items()]
    alike: dict[str, list] = {}   # cast columns of one kind share the foundation plan's mark
    for tag, post in posts.items():
        alike.setdefault(marks[tag], []).append(post)
    for mark, found in alike.items():
        spans = [span for p in found if (span := column_span(model, p)) is not None]
        under = dict.fromkeys(support_words(model, p.supported_by or "", marks)
                              or open_cell(_bears(mark)) for p in found)
        rows.append((mark, "Post" if mark.startswith("PS") else "Cast column",
                     _material(model, found[0]),
                     ", ".join(sorted({made_ft_in_m(top - foot) for foot, top in spans})) or NONE,
                     ", ".join(under)))
    return ScheduleTable(title="BEAM AND POST SCHEDULE",
                         columns=("MARK", "MEMBER", "SIZE", "LENGTH", "BEARS ON"),
                         rows=tuple(rows))


def _material(model: ResolvedModel, element) -> str:
    """The size, with the material where the size does not say it."""
    size = member_words(element.size)
    if re.search(r"[A-Za-z]{3}", size.replace("round", "")):
        return size
    words = structure_words(model, element.assembly or "").removesuffix(" post")
    if words[1:2].islower():
        words = words[:1].lower() + words[1:]
    return " ".join(w for w in (size, words) if w)


def beam_supports(model: ResolvedModel, beam, marks: dict) -> str:
    """What carries ``beam`` at its ends: its bearings, then the hangers that hold it."""
    if beam.ledger_on:
        return f"{support_words(model, beam.ledger_on, marks)}, anchored"
    if ends := end_bearings(model, beam, marks):
        return ends
    # An opening's trimmers have no word of their own: the hanger on them is the support.
    words = [w for ref in beam.bearing_refs if (w := support_words(model, ref, marks))]
    hung = len(end_hangers(model, beam)) if len(words) < 2 else 0
    if hung:
        words.append("a hanger at each end" if hung > 1 else "a hanger")
    text = counted(words)
    return text[:1].upper() + text[1:]


def end_hangers(model: ResolvedModel, beam) -> list:
    """The authored hangers that hold up ``beam``'s own ends."""
    ends = [node.position.xy_m for tag in (beam.start_node, beam.end_node)
            if (node := model.plan.by_tag(tag)) is not None]
    return [c for c in model.plan.elements_of_kind("Connector")
            if c.kind.value == "joist_hanger" and beam.tag in c.connects
            and c.hanger_spec_pair(model.plan) is None
            and any(abs(c.position.xy_m[0] - x) + abs(c.position.xy_m[1] - y) < 0.3
                    for x, y in ends)]


def header_schedule(model: ResolvedModel, headers: Sequence[tuple], over: str,
                    walls: Sequence[ResolvedWall] = ()) -> ScheduleTable:
    """``(marks, wall, member, opening tag)`` rows by mark: size, jamb studs and openings, then
    the headers of ``walls`` the plan does not mark."""
    grouped: dict[str, dict[str, tuple]] = {}
    for marks, wall, member, opening in headers:
        key = f"{wall.tag}/{member.child_key}"
        grouped.setdefault(marks[key], {})[key] = (wall, member, opening)
    rows = []
    for mark, found in sorted(grouped.items(), key=lambda item: int(item[0][1:])):
        items = list(found.values())
        wall, member, _opening = items[0]
        rows.append((mark, header_size(member), made_ft_in_m(member.length_m),
                     end_words(model, wall, member), str(len(items)),
                     opening_words(model, [o for _w, _m, o in items])
                     + (" (in the floor edge)" if member.category == "sister_joist" else "")))
    light = _unmarked_headers(model, walls, {(wall.tag, member.child_key)
                                             for _marks, wall, member, _opening in headers})
    notes = (*(("No mark: walls that carry no load.",) if light else ()),
             *(("Laid flat: one 2x on its side, as wide as the wall framing. No cripples are "
                "needed over it (IRC R602.7.4).",)
               if any(FLAT in row[1] for row in (*rows, *light)) else ()))
    return ScheduleTable(title=f"HEADER SCHEDULE: {over}",
                         columns=("MARK", "SIZE", "LENGTH", "EACH END", "QTY",
                                  "OVER"), rows=(*rows, *light), notes=notes)


def _unmarked_headers(model: ResolvedModel, walls: Sequence[ResolvedWall],
                      marked: set[tuple[str, str]]) -> list[tuple]:
    """One row a size, ``No mark``: what the framer builds over a door in a light partition."""
    alike: dict[tuple[str, str], list[tuple[float, str]]] = {}
    for wall in walls:
        for member in wall.members:
            if member.category != "header" or (wall.tag, member.child_key) in marked:
                continue
            key = header_size(member), end_words(model, wall, member)
            opening = member.opening_tag or opening_for_header(model, wall, member)
            alike.setdefault(key, []).append((member.length_m, opening))
    return [("No mark", size, " to ".join(dict.fromkeys(
                (made_ft_in_m(min(found)[0]), made_ft_in_m(max(found)[0])))),
             jambs, str(len(found)), _marks_over(model, [tag for _length, tag in found]))
            for (size, jambs), found in sorted(alike.items())]


def _marks_over(model: ResolvedModel, tags: Sequence[str]) -> str:
    """``D4 × 3, D24``: the openings' plan marks alone, which are many over light walls."""
    from typehaus.emit.draw.plan_marks import opening_type_marks

    marks = opening_type_marks(model)
    count = Counter(marks.get(tag, "Wall opening") for tag in tags)
    return ", ".join(f"{mark} × {n}" if n > 1 else mark for mark, n in sorted(
        count.items(), key=lambda item: (item[0][:1], int(re.sub(r"\D", "", item[0]) or 999))))


def header_size(member) -> str:
    flat = member.z1_m - member.z0_m <= _FLAT_M
    return member_words(member.profile) + (f", {FLAT}" if flat else "")


def jamb_words(jambs: tuple[int, int] | None) -> str:
    if jambs is None:
        return NONE
    return ", ".join(f"{n} {word}{'' if n == 1 else 's'}"
                     for n, word in zip(jambs, ("jack", "king"), strict=True))


def end_words(model: ResolvedModel, wall: ResolvedWall, header) -> str:
    """What holds a header's ends: its jambs, or the studs of the walls it runs between."""
    jambs = jamb_studs(wall, header)
    if jambs is not None or header.category != "header":
        return jamb_words(jambs)
    held = all(any(math.dist(end[:2], stud.p0[:2]) < _MEETS_M
                   for other in model.walls if other.storey == wall.storey and other is not wall
                   for stud in other.members if stud.category in ("stud", "corner"))
               for end in (header.p0, header.p1))
    return "Studs of the walls it meets" if held else "No jacks drawn"


def opening_words(model: ResolvedModel, tags: Sequence[str]) -> str:
    """``D4 SAUNA; W3 LIVING``: the door and window marks, each with its room."""
    from typehaus.emit.draw.plan_marks import opening_type_marks
    from typehaus.emit.draw.schedules.opening_facts import NONE as NO_ROOM
    from typehaus.emit.draw.schedules.opening_facts import OUTSIDE, side_names

    marks = opening_type_marks(model)
    by_tag = {o.tag: o for o in model.openings}
    words = []
    for tag in tags:
        opening = by_tag.get(tag)
        if opening is None:
            continue
        rooms = [n for n in dict.fromkeys(side_names(model, opening))
                 if n not in (NO_ROOM, OUTSIDE)]
        words.append(" ".join([marks.get(tag, "Opening,"), rooms[-1] if rooms else ""]).strip())
    return "; ".join(sorted(dict.fromkeys(words))) or "Wall opening"


def hardware_schedule(model: ResolvedModel, places: Sequence[Place]) -> ScheduleTable:
    rows: dict[str, list] = {}
    for place in places:
        row = rows.setdefault(place.mark, [place.part, {}, 0])
        row[1][place.where] = None
        row[2] += place.count
    from typehaus.emit.draw.hardware_marks import mark_key

    where = view_index(model).cite("schedule.hardware")
    return ScheduleTable(
        title="HARDWARE ON THIS PLAN", columns=("MARK", "PART", "WHERE", "QTY"),
        rows=tuple((mark, part, "; ".join(words), str(count)) for mark, (part, words, count)
                   in sorted(rows.items(), key=lambda item: mark_key(item[0]))),
        notes=(f"{where} describes each part and its fasteners.",) if where and rows else ())


def framing_sheet_findings(model: ResolvedModel, level: FramedLevel) -> list[Finding]:
    """What a framing plan must show that the model does not carry."""
    findings = []
    if not level.declared_bearing_walls and not level.beams:
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.framing.bearing_undeclared",
            message="floor system declares no bearing refs, so the sheet cannot show what "
                    "carries this deck", element_tags=(level.floor.tag,),
            result=Result.UNKNOWN,
            fix_hint="set JoistSpec.bearing_refs on the FloorSystem"))
    bare = [f"{wall.tag}/{member.child_key}" for wall, member, _opening in level.headers
            if member.category == "header" and jamb_studs(wall, member) is None]
    if bare:
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.framing.header_support",
            message="no jack stud or hanger is framed under this header",
            element_tags=tuple(bare), result=Result.UNKNOWN))
    if not _blocked(level) and loose_joist_ends(model, level):
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.framing.joist_blocking",
            message=f"no blocking/bridging is generated for {level.floor.tag}, so the sheet "
                    "shows none at its bearing lines", element_tags=(level.floor.tag,),
            result=Result.UNKNOWN))
    return findings


def _blocked(level: FramedLevel) -> bool:
    return any(member.category == "blocking" for member in level.floor.members)


def loose_joist_ends(model: ResolvedModel, level: FramedLevel) -> list[str]:
    """Joist ends with no rim, header, ledger or authored hanger to hold them upright
    (IRC R502.7)."""
    held = [LineString([m.p0[:2], m.p1[:2]]) for m in level.floor.members
            if m.category in _HOLDS_END and math.dist(m.p0[:2], m.p1[:2]) > 1e-6]
    hangers = [c.position.xy_m for c in model.plan.elements_of_kind("Connector")
               if c.kind.value == "joist_hanger" and level.floor.tag in c.connects]
    loose = []
    for joist in (m for m in level.floor.members if m.category == "joist"):
        (x0, y0), (x1, y1) = joist.p0[:2], joist.p1[:2]
        run = math.hypot(x1 - x0, y1 - y0) or 1.0
        for x, y in ((x0, y0), (x1, y1)):
            if any(line.distance(Point(x, y)) < _HELD_M for line in held) or any(
                    abs((hx - x) * (x1 - x0) + (hy - y) * (y1 - y0)) / run < _HELD_M
                    for hx, hy in hangers):
                continue
            loose.append(joist.child_key)
    return loose


def storey_framing_findings(model: ResolvedModel,
                            levels: Sequence[FramedLevel]) -> list[Finding]:
    """Every deck's gaps, one finding a check with the elements merged."""
    merged: dict[str, Finding] = {}
    for level in levels:
        for finding in framing_sheet_findings(model, level):
            previous = merged.setdefault(finding.check_id, finding)
            tags = tuple(dict.fromkeys(previous.element_tags + finding.element_tags))
            merged[finding.check_id] = previous.model_copy(update={"element_tags": tags})
    return list(merged.values())


def framing_open_items(model: ResolvedModel, levels: Sequence[FramedLevel]) -> list[OpenItem]:
    """The gaps above, by the marks on this plan and who closes each."""
    marks = {key: mark for level in levels for key, mark in level.marks.items()}
    raised = {f.check_id.rsplit(".", 1)[-1]: f for f in storey_framing_findings(model, levels)}

    longest = {level.floor.tag: made_ft_in_m(max(m.length_m for m in level.floor.members
                                                if m.category == "joist"))
               for level in levels if any(m.category == "joist" for m in level.floor.members)}

    def joists(finding: Finding) -> str:
        return ", ".join(f"{marks.get(f'{tag}/category:joist', 'Floor')} joists "
                         f"{longest.get(tag, '')} long" for tag in finding.element_tags)

    items = []
    if finding := raised.get("bearing_undeclared"):
        items.append(OpenItem(f"{joists(finding)}: what they bear on is not stated.",
                              "Designer"))
    if finding := raised.get("joist_blocking"):
        items.append(OpenItem(f"{joists(finding)}: no blocking is specified at their "
                              "bearing lines. Add blocking, or confirm the end ties, hangers "
                              "and rims hold the joists upright.",
                              "Designer, before framing"))
    if finding := raised.get("header_support"):
        names = ", ".join(dict.fromkeys(marks[tag] for tag in finding.element_tags))
        items.append(OpenItem(f"{names}: no jack stud or hanger is specified at the ends of "
                              "this header.", "Designer, before framing"))
    ungraded, unborne = _ungraded_beams(model, marks)
    bare = dict.fromkeys([marks[b.tag] for level in levels for b, _span in level.beams
                          if not beam_supports(model, b, marks)]
                         + [marks[p.tag] for level in levels for p in level.posts
                            if not support_words(model, p.supported_by or "", marks)])
    items += [OpenItem(f"{mark}: what it bears on is not stated.", "Designer", key=_bears(mark))
              for mark in bare]
    unborne = [mark for mark in unborne if mark not in bare]
    if ungraded or unborne:
        items.append(size_item([*ungraded, *(f"{mark} (no bearing recorded at each end)"
                                             for mark in unborne)]))
    return items


def _ungraded_beams(model: ResolvedModel, marks: dict) -> tuple[list[str], list[str]]:
    """Marks of the beams ``structural.floor_beam_span`` cannot grade: no load row, no span."""
    from typehaus.checks.run import build_context_from_model
    from typehaus.checks.structural.floor_beam_span import floor_beam_span
    from typehaus.resolve.beam_bearings import beam_lines

    no_row, no_span = [], []
    ctx = build_context_from_model(model, [], preferences=house_preferences(model))
    lines = {line.beam.tag: line for line in beam_lines(model.plan, model)}
    for finding in floor_beam_span(ctx):
        tag = finding.element_tags[0] if finding.element_tags else None
        if (mark := marks.get(tag)) is not None and finding.result is Result.UNKNOWN:
            (no_span if tag in lines and not lines[tag].spans() else no_row).append(mark)
    return sorted(set(no_row)), sorted(set(no_span))


def storey_framing_notes(model: ResolvedModel, levels: Sequence[FramedLevel]) -> list[str]:
    notes = ["Arrows show the way the joists span. Joists are drawn where they stand."]
    decks = {(level.system.service, level.system.subfloor.material_ref): level.system.subfloor
             for level in levels if level.system.subfloor is not None}
    for (service, ref), deck in sorted(decks.items()):
        material = model.plan.library.material(ref)
        name = getattr(material, "name", "") or ref.replace("-", " ")
        depth = "" if re.search(r"\d/\d", name) else f'{deck.thickness.inches:.2f}" '
        if service == "deck":  # an exterior walking surface: boards, never a glued sheet
            notes.append(f"Exterior decking: {depth}{name}, fastened to "
                         "the joists per the manufacturer's instructions.")
        else:
            notes.append(f"Subfloor: {depth}{name}, glued and fastened "
                         "to the joists.")
    if any(not _blocked(level) and not loose_joist_ends(model, level) for level in levels):
        notes.append("Where no blocking is drawn, the rim or hanger at each joist end holds "
                     "the joist upright (IRC R502.7).")
    notes.append("Do not remove or cut a filled wall below: it is bearing.")
    notes.extend(stud_stack_notes(model, tuple({level.floor.storey for level in levels})))
    index = view_index(model)
    if bracing := index.series("bracing"):
        notes.append(f"Braced wall lines, panels and hold-downs are on {bracing}.")
    register = index.cite("schedule.engineering")
    notes.append("This sheet is not an engineered design."
                 + (f" {register} lists what needs an engineer." if register else ""))
    return notes
