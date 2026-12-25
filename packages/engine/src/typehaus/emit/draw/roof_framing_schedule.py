"""S-102's tables and hardware, read off ``roof_framing_level``."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from typing import TYPE_CHECKING

from typehaus.emit.draw.framing_hardware import NOT_ON_FRAMING, Place, connector_anchor, join_words
from typehaus.emit.draw.hardware_marks import drawn_joints, hardware_items
from typehaus.emit.draw.open_items import open_cell
from typehaus.emit.draw.roof_framing_level import (
    RIDGE,
    ROOF_MEMBER_CATEGORIES,
    TRUSS,
    RoofFrame,
    drawn_members,
    member_kind,
    member_spacing,
    member_title,
    roof_framing_spec,
    spacing_words,
)
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.structural_criteria import CRITERIA
from typehaus.emit.draw.structural_common import IN_PER_FT, outline_bbox
from typehaus.emit.draw.structural_words import counted, member_words, support_words
from typehaus.emit.draw.typography import made_ft_in_m
from typehaus.hardware import roles
from typehaus.resolve.model import ResolvedModel, ResolvedRoof

if TYPE_CHECKING:
    from typehaus.joints.derive import Joint

# A gable's run is half its footprint across the ridge; a shed's run is the whole width.
_GABLE_FORMS = frozenset({"gable", "hip"})

#: Ties met at every rafter, truss or stud: a row says so, and one place on the plan shows it.
_TYPICAL = {
    roles.ROLE_IJOIST_ROOF_TIE: "Typical: each rafter end",
    roles.ROLE_HURRICANE_TIE: "Typical: each truss or rafter bearing on a wall",
    roles.ROLE_RIDGE_PLATE_STRAP: "Typical: each rafter pair, over the ridge",
    roles.ROLE_GABLE_END_TIE: "Typical: gable wall studs to the end rafter",
    roles.ROLE_GABLE_PLATE_TIE: "Typical: gable wall studs to the raked plate",
}
#: Fasteners and block ties the take-off counts by the run: its scope, the member that takes
#: them, and where they go.
_BY_SCOPE = {
    "ridge plate": ("Ridge plate", "Ridge plate to the wall under it"),
    "eave blocking ends": ("Eave blocking", "Eave blocking to the rafters, each end"),
    "eave blocking to plate": ("Eave blocking", "Eave blocking to the wall plate"),
    "diaphragm blocking end angles": ("Joint nailer",
                                      "Collector blocks and joint nailers, each end"),
}


def rise_in_12(roof: ResolvedRoof) -> float | None:
    x0, y0, x1, y1 = outline_bbox(roof.footprint)
    across = (y1 - y0) if roof.ridge_direction == "x" else (x1 - x0)
    run = across / 2.0 if roof.form in _GABLE_FORMS else across
    return (roof.ridge_z_m - roof.eave_z_m) / run * IN_PER_FT if run > 0.0 else None


def _overall_m(member) -> float:
    """A truss ships with its tails; its member runs bearing to bearing only (F4-004)."""
    truss = getattr(member, "truss", None)
    return member.length_m + ((truss.tail_lo_m + truss.tail_hi_m) if truss is not None else 0.0)


def _grouped(frame: RoofFrame, trusses: bool) -> list[tuple[str, list]]:
    order = [category for category, _p, _t in ROOF_MEMBER_CATEGORIES]
    found: dict[str, list] = defaultdict(list)
    for mark, tag, member in frame.members():
        if (member.category == TRUSS) is trusses:
            found[mark].append((tag, member))
    return sorted(found.items(), key=lambda item: (order.index(member_kind(item[1][0][1])),
                                                   int(item[0].lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))))


def truss_schedule(model: ResolvedModel, frame: RoofFrame) -> ScheduleTable:
    """One row a truss mark: what it spans and the snow it is ordered for."""
    roofs = {roof.tag: roof for roof in frame.roofs}
    rows = []
    for mark, found in _grouped(frame, trusses=True):
        tag, member = found[0]
        load = frame.snow.get((tag, member.child_key))
        spec = roof_framing_spec(model, roofs[tag])
        rows.append((
            mark, member_title(member), f"{member_words(spec.member)} chords" if spec else "—",
            spacing_words(model, roofs[tag]), str(len(found)), made_ft_in_m(member.length_m),
            made_ft_in_m(_overall_m(member)),
            *((f"{load.flat_psf:.0f}", f"{load.drift_psf:.1f}" if load.drift_psf >= 0.05 else "0",
               f"{load.total_psf:.1f}") if load
              else (open_cell(CRITERIA),) * 3)))
    return ScheduleTable(
        "ROOF TRUSS SCHEDULE",
        ("MARK", "TRUSS", "SIZE", "SPACING", "QTY", "SPAN", "WITH TAILS", "FLAT-ROOF SNOW PSF",
         "DRIFT PSF", "DESIGN SNOW PSF"), tuple(rows))


def build_roof_framing_schedule(model: ResolvedModel, frame: RoofFrame) -> ScheduleTable:
    """Every other member, by mark."""
    roofs = {roof.tag: roof for roof in frame.roofs}
    rows = []
    for mark, found in _grouped(frame, trusses=False):
        tag, member = found[0]
        title = member_title(member)
        rows.append((mark, title, member_words(member.profile),
                     member_spacing(model, roofs[tag], member), str(len(found)),
                     made_ft_in_m(max(m.length_m for _t, m in found))))
    return ScheduleTable("ROOF MEMBER SCHEDULE",
                         ("MARK", "MEMBER", "SIZE", "SPACING", "QTY", "LONGEST"), tuple(rows))


def ridge_cover_words(model: ResolvedModel, roof: ResolvedRoof) -> str | None:
    """The ridge cover, closures, vent and supplies this roof bills (C7-E10), or None.

    Read from the take-off's own rows for this roof alone, so the sheet and the bill agree.
    """
    from copy import copy

    from typehaus.emit.draw.view_titles import roof_name
    from typehaus.resolve.roof_ridge_trim import END_CLOSURE_CONNECTION
    from typehaus.takeoff.cladding_trim import TrimRows, catalog_roof_edge, roof_edge_rows

    keys = {f"{roof.tag}:{m.child_key}" for m in roof.members
            if (m.category == "ridge_cap" and catalog_roof_edge(m))
            or m.connection == END_CLOSURE_CONNECTION}
    if not keys:
        return None
    one = copy(model)
    one.roofs = [roof]
    taken = TrimRows()
    roof_edge_rows(one, taken)
    items = []
    for row in taken.finish():
        if keys & set(row["tags"]):
            part, item = str(row["part"]), str(row["profile"])
            items.append(f"{item} ({part})" if part.upper() == part else item)
    vented = any(m.connection == "ridge:vented-peak" for m in roof.members)
    return (f"{roof_name(model, roof.tag)} ridge, "
            f"{'vented on both slopes' if vented else 'not vented'}: {'; '.join(items)}.")


def roof_joints(model: ResolvedModel, frame: RoofFrame) -> list[Joint]:
    """The derived ties of these roofs: a joint names a roof, or the ridge member over it."""
    tags = {roof.tag for roof in frame.roofs}
    ridges = {(m.child_key, roof.storey) for roof in frame.roofs for m in roof.members
              if m.category == RIDGE}
    return [j for j in drawn_joints(model)
            if tags & set(j.members)
            or any((name.partition(":")[2], j.storey) in ridges for name in j.members)]


def roof_hardware(model: ResolvedModel, frame: RoofFrame) -> tuple[list[Place], list[tuple]]:
    """``(places, samples)``: every part on this roof, and one point to show each typical tie."""
    items = hardware_items(model)
    marks = {item.part: item.mark for item in items}
    places: list[Place] = []
    samples: list[tuple[str, tuple[float, float]]] = []
    typical: dict[tuple[str, str], list] = defaultdict(list)
    for joint in roof_joints(model, frame):
        if joint.part in marks:
            typical[joint.part, joint.role].append(joint)
    for (part, role), joints in typical.items():
        points = [j.point for j in joints]
        where = _TYPICAL.get(role) or "Gable truss to the top plate"
        if role not in _TYPICAL:
            places.append(Place(marks[part], part, where, role, tuple(points)))
            continue
        places.append(Place(marks[part], part, where, "", (), len(joints)))
        lone = sorted(points)
        samples.append((marks[part], lone[len(lone) // 3]))
    titles = {member_title(m) for r in frame.roofs for m in drawn_members(r)}
    for item in items:
        for row in item.rows:
            member, words = _BY_SCOPE.get(row["scope"], ("", ""))
            if member in titles:
                places.append(Place(item.mark, item.part, words, "", (), int(row["count"])))
    return places + _authored(model, frame, marks), samples


def _authored(model: ResolvedModel, frame: RoofFrame, marks: dict) -> list[Place]:
    known = {r.tag for r in frame.roofs} | {b.tag for b, _s in frame.beams}
    found: dict[tuple[str, str, str], list] = defaultdict(list)
    for c in model.plan.elements_of_kind("Connector"):
        if (c.kind.value in NOT_ON_FRAMING or c.size not in marks
                or not known & set(c.connects)):
            continue
        where = join_words(_words(model, frame, tag) for tag in c.connects[:2])
        found[c.size, connector_anchor(model, c.connects), where].append(c.position.xy_m)
    return [Place(marks[part], part, where, anchor, tuple(points))
            for (part, anchor, where), points in found.items()]


def _words(model: ResolvedModel, frame: RoofFrame, tag: str) -> str:
    from typehaus.emit.draw.view_titles import roof_name

    if tag in frame.marks:
        return frame.marks[tag]
    if any(r.tag == tag for r in model.roofs):
        return roof_name(model, tag).lower()
    if model.wall(tag) is not None and tag not in frame.bearing:
        return "wall below"
    text = support_words(model, tag, frame.marks)
    return text[:1].lower() + text[1:]


def bears_on(model: ResolvedModel, frame: RoofFrame, roof: ResolvedRoof) -> str:
    refs: Sequence[str] = getattr(model.plan.by_tag(roof.tag), "bearing_refs", None) or ()
    return " and ".join(counted(_words(model, frame, r) for r in refs).split(", "))
