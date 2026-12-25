"""S-100's steel: the foundation pours' reinforcement, and the cast columns' cages.

A footing with no steel says "None" (plain concrete is legal, ACI 318-19 §14.1.4); a wall with none
is an open item, and the slabs say it in their own schedule.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Collection
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.foundation_marks import (
    bearing_solids,
    cast_columns,
    column_span,
    foundation_marks,
    grade_beams,
    mark_list,
    mark_order,
)
from typehaus.emit.draw.open_items import open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_common import elevation_text
from typehaus.emit.draw.typography import inches_16th, made_ft_in_m
from typehaus.model.rebar import is_reinforced
from typehaus.resolve.assembly_material import structure_is_concrete
from typehaus.resolve.concrete import concrete_spec_of
from typehaus.resolve.foundation_walls import foundation_walls
from typehaus.resolve.ground_slabs import slabs_on_grade
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.model.assembly import ConcreteSpec
    from typehaus.model.rebar import ReinforcementSpec

#: The open items the schedules' cells cite; ``foundation_open_items`` lists them.
CONCRETE, COVER, LAP = "foundation.concrete", "foundation.cover", "foundation.lap"
SLAB_STEEL, WALL_STEEL = "foundation.slab_steel", "foundation.wall_steel"
SLAB_BASE, DRAIN_OUTLET = "foundation.slab_base", "foundation.drain_outlet"
FIBER_ONLY = "None; fiber only"
#: A curb: no taller than three times its core (the proportion ACI 318-19 §14.1.3(d) permits a
#: plain pedestal).
_CURB_ASPECT = 3.0


def reinforcement_schedule(model: ResolvedModel,
                           shown: Collection[str] | None = None) -> ScheduleTable:
    """The steel in the foundation pours, one row per set of bars, keyed by the plan's marks;
    ``shown`` keeps only these marks, for a section beside its own bars."""
    mark_of = foundation_marks(model).concrete
    everywhere = Counter(mark_of.values())
    grouped: dict[tuple[str, str, str], Counter] = defaultdict(Counter)
    electrodes = {mark_of.get(tag): f"#{bar.bar} grounding electrode bar where shown"
                  for tag, bar in electrode_footings(model)}
    for element in _reinforced_elements(model):
        spec = element.reinforcement
        key = ("\n".join(_bar_text(bar, element.element_kind) for bar in spec.bars
                         if bar.role != "electrode")
               + "".join(f"\n{words}" for mark, words in electrodes.items()
                         if mark == mark_of.get(element.tag)),
               cover_text(spec, concrete_spec_of(model.plan,
                                                  getattr(element, "assembly", None)))
               or open_cell(COVER),
               f"Class {spec.lap_class}" if spec.lap_class else open_cell(LAP))
        grouped[key][mark_of.get(element.tag, "—")] += 1
    for wall, bars in stated_walls(model):
        grouped[f"Vertical: {bars}", open_cell(COVER), open_cell(LAP)][mark_of[wall.tag]] += 1
    curbs, plain = set(fiber_only_curbs(model)), plain_concrete_walls(model)
    for tag in unreinforced(model):
        steel = (FIBER_ONLY if tag in curbs else open_cell(WALL_STEEL) if tag in plain
                 else "None")
        if mark_of[tag] in electrodes:
            steel += f"; {electrodes[mark_of[tag]]}"
        grouped[steel, "—", "—"][mark_of[tag]] += 1
    rows = []
    for (bars, cover, lap), every in grouped.items():
        members = Counter({m: n for m, n in every.items() if shown is None or m in shown})
        if not members:
            continue
        part = sorted((m for m, n in members.items() if n < everywhere[m]), key=mark_order)
        text = mark_list(members) + "".join(
            f" ({members[m]} of {everywhere[m]} {m})" for m in part)
        rows.append((text, bars, cover, lap))
    rows.sort(key=lambda row: mark_order(row[0].split(",")[0].split(" ")[0]))
    return ScheduleTable(
        title="FOUNDATION REINFORCEMENT SCHEDULE",
        columns=("IN", "BARS", "COVER", "LAP"),
        rows=tuple(rows),
        notes=tuple(note for word, note in (
            ("across", "Across is square to the wall over a footing; lengthwise runs with it."),
            ("Class ", "Lap classes are ACI 318-19 §25.5.2.1.")) if any(
                word in cell for row in rows for cell in row)),
    )


#: ``(name on a linear pour, name on a pad or slab)``.
_ROLE_WORDS = {
    "vertical": ("Vertical", "Vertical"), "horizontal": ("Horizontal", "Horizontal"),
    "top-x": ("Top, across", "Top, east-west"),
    "top-y": ("Top, lengthwise", "Top, north-south"),
    "bottom-x": ("Bottom, across", "Bottom, east-west"),
    "bottom-y": ("Bottom, lengthwise", "Bottom, north-south"),
    "ties": ("Ties", "Ties"), "stirrups": ("Stirrups", "Stirrups"),
    "dowels": ("Dowels", "Dowels"), "rib": ("Rib", "Rib"),
}


def _bar_text(bar: Any, kind: str) -> str:
    """``Vertical: #5 @ 41", interior face``."""
    flat = kind in ("Pad", "Slab")
    name = _ROLE_WORDS.get(bar.role, (bar.role.capitalize(),) * 2)[flat]
    if bar.spacing is not None:
        text = f"#{bar.bar} @ {inches_16th(bar.spacing.inches)}"
    elif bar.count is not None and kind == "FoundationWall" and bar.role == "horizontal":
        text = f"{bar.count} rows of #{bar.bar}"
    elif bar.count is not None and kind in ("Footing", "Pad", "Slab"):
        text = f"({bar.count}) #{bar.bar} at each edge"
    else:
        text = f"({bar.count}) #{bar.bar}" if bar.count is not None else f"#{bar.bar}"
    if bar.face is not None:
        text += {"center": ", centered"}.get(bar.face, f", {bar.face} face")
    elif bar.layers > 1:
        text += ", both faces" if kind == "FoundationWall" else f", {bar.layers} layers"
    if bar.hooks and bar.role == "vertical" and "start" in bar.hooks:
        text += ", hooked into the footing"
    if bar.zone is not None:
        text += f", {bar.zone.feet:g}' at each end only"
    return f"{name}: {text}"


def _reinforced_elements(model: ResolvedModel) -> list[Any]:
    """Foundation pours carrying structural bars, in tag order. A grounding electrode is not
    reinforcement, and a cast pier's cage is in ``column_reinforcement_schedule``."""
    drawn = {solid.tag for solid in (*slabs_on_grade(model), *grade_beams(model))}
    return sorted((element for element in model.plan.all_elements()
                   if (element.element_kind in {"FoundationWall", "Footing", "Pad"}
                       or element.tag in drawn)
                   and is_reinforced(getattr(element, "reinforcement", None))),
                  key=lambda element: element.tag)


def stated_walls(model: ResolvedModel) -> list[tuple[Any, str]]:
    """``(wall, bars)`` of the walls whose steel is stated in words, not as a bar schedule."""
    walls = [model.plan.by_tag(w.tag) for w in foundation_walls(model)]
    return [(wall, bars) for wall in walls
            if wall is not None and not is_reinforced(getattr(wall, "reinforcement", None))
            and (bars := getattr(wall, "vertical_reinforcement", None))]


def is_stone_footing(model: ResolvedModel, tag: str) -> bool:
    return getattr(model.plan.by_tag(tag), "material", None) == "crushed_stone"


def unreinforced(model: ResolvedModel) -> list[str]:
    """Tags of the walls, footings, pads and grade beams nothing states steel for."""
    said = {element.tag for element in _reinforced_elements(model)}
    said.update(wall.tag for wall, _bars in stated_walls(model))
    return [item.tag for item in (*foundation_walls(model), *bearing_solids(model),
                                  *grade_beams(model))
            if item.tag not in said and not is_stone_footing(model, item.tag)]


def _crack_control_fiber(model: ResolvedModel, assembly: str | None) -> bool:
    """A stated dose of the fiber that stands in for mesh. Micro-synthetic replaces no steel."""
    spec = concrete_spec_of(model.plan, assembly) if assembly else None
    return (spec is not None and spec.fiber is not None and spec.fiber.dose_pcy is not None
            and spec.fiber.kind in ("macro-synthetic", "steel"))


def fiber_only_slabs(model: ResolvedModel) -> list[str]:
    """Slabs on grade whose mix answers for the steel they do not carry."""
    return [slab.tag for slab in slabs_on_grade(model)
            if getattr(model.plan.by_tag(slab.tag), "reinforcement", None) is None
            and _crack_control_fiber(model, slab.assembly)]


def fiber_only_curbs(model: ResolvedModel) -> list[str]:
    """Bare fiber-mix walls that need no steel: curb height, and stated to hold back no earth."""
    without = set(unreinforced(model))
    curbs = []
    for wall in foundation_walls(model):
        fill = getattr(model.plan.by_tag(wall.tag), "unbalanced_fill", None)
        core = sum(ly.thickness_m for ly in wall.layers if ly.function == "structure")
        if (wall.tag in without and fill is not None and fill.meters <= 0.0
                and wall.z1_m - wall.z0_m <= _CURB_ASPECT * core
                and _crack_control_fiber(model, wall.assembly)):
            curbs.append(wall.tag)
    return curbs


def plain_concrete_walls(model: ResolvedModel) -> set[str]:
    """Concrete foundation walls nothing states steel for, curbs whose fiber answers left out."""
    without = set(unreinforced(model)) - set(fiber_only_curbs(model))
    return {w.tag for w in foundation_walls(model) if w.tag in without
            and structure_is_concrete(model.plan, w.assembly)}


def electrode_footings(model: ResolvedModel) -> list[tuple[str, Any]]:
    """``(footing tag, bar)`` of each concrete-encased grounding electrode (NEC 250.52(A)(3))."""
    return [(element.tag, bar) for element in model.plan.all_elements()
            if element.element_kind == "Footing" and element.reinforcement is not None
            for bar in element.reinforcement.bars if bar.role == "electrode"]


def cover_text(spec: ReinforcementSpec, concrete: ConcreteSpec | None) -> str | None:
    """The element's own cover, else the mix's: a stem cast against earth buys cover the
    plant ticket knows nothing about."""
    if spec.cover is not None:
        return inches_16th(spec.cover.inches)
    if concrete is not None and concrete.cover is not None:
        return inches_16th(concrete.cover.inches)
    return None


def column_reinforcement_schedule(model: ResolvedModel) -> ScheduleTable:
    """The cage in every cast column, one row per mark.

    A dowel set that says "one per vertical" carries no count of its own, so the count is the
    resolved set's (``model.rebar``), printed only where every column in the row agrees.
    """
    marks = foundation_marks(model)
    resolved = {bars.host_tag: Counter(bar.role for bar in bars.bars)
                for bars in model.rebar if bars.host_kind == "Post"}
    grouped: dict[str, list[Any]] = defaultdict(list)
    for post in cast_columns(model):
        grouped[marks.column[post.tag]].append(post)
    rows: list[tuple[str, ...]] = []
    for mark, posts in sorted(grouped.items(), key=lambda item: mark_order(item[0])):
        spec = posts[0].reinforcement
        cells = {"vertical": "—", "ties": "—", "dowels": "—"}
        for bar in spec.bars:
            if bar.role not in cells:
                continue
            counts = {resolved.get(post.tag, Counter())[bar.role] for post in posts}
            count = bar.count if bar.count is not None else (
                counts.pop() if len(counts) == 1 and 0 not in counts else None)
            text = (f"#{bar.bar} @ {inches_16th(bar.spacing.inches)}"
                    if bar.spacing is not None
                    else f"({count}) #{bar.bar}" if count is not None else f"#{bar.bar}")
            if bar.embedment is not None:
                text += f", {inches_16th(bar.embedment.inches)} into the pour below"
            cells[bar.role] = text
        on = {marks.concrete[p.supported_by] for p in posts if p.supported_by in marks.concrete}
        concrete = concrete_spec_of(model.plan, posts[0].assembly)
        span = column_span(model, posts[0])
        rows.append((mark, column_size_text(posts[0]),
                     made_ft_in_m(span[1] - span[0]) if span else "—",
                     elevation_text(span[1]) if span else "—", mark_list(on) or "—",
                     f"{concrete.fc_psi:,.0f} psi" if concrete is not None else open_cell(CONCRETE),
                     cells["vertical"], cells["ties"], cells["dowels"],
                     cover_text(spec, concrete) or open_cell(COVER),
                     f"Class {spec.lap_class}" if spec.lap_class else open_cell(LAP),
                     str(len(posts))))
    return ScheduleTable(
        title="CAST COLUMN SCHEDULE",
        columns=("MARK", "SIZE", "HEIGHT", "TOP EL.", "ON", "CONCRETE", "VERTICAL", "TIES",
                 "DOWELS", "COVER", "LAP", "QTY"),
        rows=tuple(rows),
    )


def column_size_text(post: Any) -> str:
    """``12" round`` for a ``12 round`` post; a sawn size as authored."""
    size = str(post.size)
    number, _, shape = size.partition(" ")
    return f'{number}" {shape}' if shape else size
