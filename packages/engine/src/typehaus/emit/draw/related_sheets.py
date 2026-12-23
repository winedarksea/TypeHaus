"""The sheets a reader of one sheet goes to next, for its title strip.

Read off the set's own ``ViewIndex`` by what each view is: a floor plan leads to its framing,
its enlarged rooms and the opening schedules, a detail to the sections that call it. A row is
one relation, however many sheets answer it; a sheet this set does not print makes none.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.view_index import ViewIndex, printed_index, selects

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

MAX_ROWS = 6
#: The last row of every strip: the way back.
_HOME = {"general.cover": "sheet index", "general.notes": "general notes",
         "general.symbols": "symbols"}
_SHEET = re.compile(r"[A-Z]+-\d+(?:\.\d+)*")
_CALLERS, _CALLED, _ROOMS, _UNDER = "callers", "called", "rooms", "under"

#: relation -> (what several such sheets are called, the views it takes). ``{floor}`` is the
#: storey of the view being read; the names above are worked out from the model.
_RELATIONS: dict[str, tuple[str, tuple[str, ...]]] = {
    "floor": ("Floor plans", ("plan.{floor}", "plan.{floor}.*")),
    "floors": ("Floor plans", ("plan.*",)),
    "framing here": ("Floor framing plans", ("framing.{floor}",)),
    "framing": ("Floor framing plans", ("framing.*",)),
    "roof framing": ("Roof framing plans", ("roof_framing.*",)),
    "bracing here": ("Braced wall plans", ("bracing.{floor}",)),
    "bracing": ("Braced wall plans", ("bracing.*",)),
    "foundation": ("Foundation plans", ("foundation.plan", "foundation.plan.*")),
    "foundation here": ("Foundation plans", (_UNDER,)),
    "roof": ("Roof plan", ("roof.plan",)),
    "rooms": ("Enlarged plans", (_ROOMS,)),
    "elevations": ("Exterior elevations", ("elevation.*",)),
    "sections": ("Building sections", ("section.*",)),
    "callers": ("Sections this is called from", (_CALLERS,)),
    "called": ("Details called from here", (_CALLED,)),
    "foundation details": ("Foundation details", ("detail.wall_foundation:*",
                                                  "detail.wall_slab:*")),
    "floor details": ("Floor line details", ("detail.storey_stack:*",
                                             "detail.stack_width_change:*")),
    "opening details": ("Opening details", ("detail.opening_perimeter:*",)),
    "roof details": ("Roof edge details", ("detail.wall_roof:*", "detail.roof_ridge:*")),
    "guards": ("Guard and handrail details", ("detail.guards",)),
    "openings": ("Door and window schedules", ("schedule.doors", "schedule.windows")),
    "stairs": ("Stair schedule", ("schedule.stairs", "winder.*")),
    "finishes": ("Finish and paint schedules", ("schedule.finishes", "schedule.paint")),
    "hardware": ("Hardware schedule", ("schedule.hardware",)),
    "engineering": ("Engineering register", ("schedule.engineering",)),
    "structural notes": ("Structural notes", ("notes.structural",)),
    "notes": ("General notes", ("general.notes", "notes.specifications")),
    "symbols": ("Symbols", ("general.symbols",)),
    "energy": ("Energy compliance", ("general.energy", "general.ventilation")),
    "site": ("Site plan", ("site.plan",)),
    "ducts here": ("HVAC plans", ("hvac.{floor}", "hvac.{floor}.*")),
    "ducts": ("HVAC plans", ("hvac.*",)),
    "duct schedule": ("Duct schedules", ("schedule.ducts",)),
    "pipes here": ("Plumbing plans", ("plumbing.{floor}", "plumbing.{floor}.*")),
    "pipes": ("Plumbing plans", ("plumbing.*", "drainage.*", "enlarged.plumbing.*")),
    "pipe schedule": ("Plumbing schedule", ("schedule.plumbing",)),
    "power here": ("Electrical and lighting plans", (
        "electrical.{floor}", "electrical.{floor}.*", "lighting.{floor}", "lighting.{floor}.*")),
    "power": ("Electrical and lighting plans", ("electrical.*", "lighting.*")),
    "panel": ("Panel schedule", ("schedule.panel",)),
    "electrical schedules": ("Electrical schedules", (
        "schedule.luminaires", "schedule.data", "schedule.grounding", "schedule.labels")),
}

#: What a view leads to, nearest first; the longest key that starts its id. ``a|b`` is, for each
#: view, the first of the two this set prints.
_LEADS_TO: dict[str, tuple[str, ...]] = {
    "general.notes": ("structural notes", "notes", "symbols", "energy", "openings"),
    "general.symbols": ("notes", "structural notes", "floors", "openings", "bracing"),
    "general.energy": ("energy", "sections", "openings", "ducts", "duct schedule"),
    "general.ventilation": ("energy", "ducts", "duct schedule", "panel"),
    "notes.structural": ("foundation", "framing", "roof framing", "bracing", "hardware",
                         "engineering"),
    "notes.specifications": ("notes", "sections", "openings", "finishes", "energy"),
    "site.plan": ("foundation", "floors", "roof", "elevations", "pipes"),
    "foundation.plan": ("foundation", "foundation details", "framing", "sections",
                        "structural notes", "hardware"),
    "framing": ("floor", "framing", "foundation", "bracing here", "floor details", "hardware"),
    "roof_framing": ("roof framing", "roof", "roof details", "sections", "hardware",
                     "engineering"),
    "bracing": ("floor", "bracing", "framing here|foundation here", "hardware", "structural notes",
                "engineering"),
    "winder": ("stairs", "floors", "sections", "framing"),
    "plan": ("floor", "framing here|foundation here", "rooms", "openings", "sections", "elevations",
             "ducts here"),
    "enlarged": ("floor", "framing here|foundation here", "openings", "ducts here", "pipes here",
                 "pipe schedule", "finishes"),
    "roof.plan": ("roof framing", "roof details", "elevations", "sections", "site"),
    "elevation": ("elevations", "openings", "floors", "roof", "sections", "opening details"),
    "section": ("called", "sections", "floors", "foundation", "framing", "elevations"),
    "detail": ("callers", "sections"),
    "detail.wall_foundation:": ("callers", "foundation", "sections", "structural notes",
                                "floor details"),
    "detail.wall_slab:": ("callers", "foundation", "sections", "structural notes"),
    "detail.storey_stack:": ("callers", "framing", "sections", "foundation details",
                             "roof details"),
    "detail.stack_width_change:": ("callers", "framing", "sections"),
    "detail.opening_perimeter:": ("openings", "callers", "opening details", "elevations",
                                  "floors"),
    "detail.wall_roof:": ("callers", "roof framing", "roof", "sections", "floor details"),
    "detail.roof_ridge:": ("callers", "roof framing", "roof", "sections"),
    "detail.guards": ("stairs", "callers", "floors", "sections"),
    "schedule.doors": ("floors", "openings", "opening details", "elevations"),
    "schedule.windows": ("floors", "openings", "elevations", "opening details", "energy"),
    "schedule.finishes": ("floors", "rooms", "finishes", "openings"),
    "schedule.paint": ("floors", "finishes", "openings"),
    "schedule.stairs": ("guards", "stairs", "floors", "sections", "framing"),
    "schedule.casework": ("floors", "rooms", "finishes"),
    "schedule.framing": ("framing", "roof framing", "foundation", "hardware"),
    "schedule.hardware": ("foundation", "framing", "roof framing", "bracing",
                          "structural notes", "engineering"),
    "schedule.fasteners": ("hardware", "framing", "roof framing", "structural notes"),
    "schedule.engineering": ("structural notes", "foundation", "framing", "roof framing",
                             "bracing", "hardware"),
    "schedule.plumbing": ("pipes", "floors", "rooms"),
    "schedule.duct_parts": ("duct schedule", "ducts"),
    "schedule.backup": ("panel", "electrical schedules", "power"),
    "schedule.ducts": ("ducts", "energy", "panel"),
    "schedule.panel": ("power", "electrical schedules", "ducts", "floors", "energy"),
    "schedule": ("power", "electrical schedules", "panel", "floors"),
    "hvac": ("ducts", "duct schedule", "floor", "framing here|foundation here", "energy", "panel"),
    "electrical": ("power here", "panel", "floor", "electrical schedules", "ducts here"),
    "lighting": ("power here", "panel", "floor", "electrical schedules"),
    "plumbing": ("pipes", "pipe schedule", "floor", "framing here|foundation here", "rooms"),
    "drainage": ("pipes", "pipe schedule", "site", "foundation", "floor"),
}

#: What a detail the house drew itself leads to besides, by the condition it says it shows.
_DRAWN_AT: dict[str, tuple[str, ...]] = {
    "wall_foundation": ("foundation",), "wall_slab": ("foundation",),
    "wall_roof": ("roof framing", "roof"), "roof_ridge": ("roof framing", "roof"),
}


@dataclass(frozen=True)
class RelatedRow:
    sheets: tuple[str, ...]
    title: str


def related_rows(model: ResolvedModel, number: str,
                 most: int = MAX_ROWS) -> tuple[RelatedRow, ...]:
    """Where the reader of sheet ``number`` goes next, nearest first; nothing outside a print."""
    index = printed_index()
    if index is None:
        return ()
    base = number
    while base and not (views := [v for v, ref in index.refs.items()
                                  if ref.sheet == base]):
        base = base.rpartition(".")[0]   # a continuation leads where its first page does
    if not base:
        return ()
    reads = [_Reader(model, index, base, view) for view in views]
    listed = {base}
    rows = [RelatedRow((base,), index.titles.get(base, ""))] if base != number else []
    leads = [_leads(model, view) for view in views]
    for at in range(max(map(len, leads), default=0)):
        for name in dict.fromkeys(lead[at] for lead in leads if at < len(lead)):
            found: dict[str, dict[str, None]] = {}
            for read in reads:
                for one in name.split("|"):
                    if got := read.sheets(one):
                        found.setdefault(one, {}).update(dict.fromkeys(got))
                        break
            for one, numbers in found.items():
                sheets = tuple(s for s in numbers if s not in listed)
                if sheets and len(rows) < most:
                    listed.update(sheets)
                    rows.append(RelatedRow(sheets, index.titles.get(sheets[0], "")
                                           if len(sheets) == 1 else _RELATIONS[one][0]))
    home = {ref.sheet: words for view, words in _HOME.items()
            if (ref := index.refs.get(view)) and ref.sheet not in listed}
    if rows and home:
        words = ", ".join(home.values())
        rows.append(RelatedRow(tuple(home), words[0].upper() + words[1:]))
    return tuple(rows)


def _leads(model: ResolvedModel, view_id: str) -> tuple[str, ...]:
    keys = [key for key in _LEADS_TO if view_id == key or view_id.startswith(
        key if key.endswith(":") else f"{key}.")]
    if not keys:
        return ()
    key = max(keys, key=len)
    return _LEADS_TO[key] + (_DRAWN_AT.get(_drawn_condition(model, view_id), ())
                             if key == "detail" else ())


def _drawn_condition(model: ResolvedModel, view_id: str) -> str:
    """The kind of condition an authored detail claims, or takes its notes from."""
    tag = view_id.partition(".")[2]
    drawn = next((s for s in model.plan.elements_of_kind("Slice") if s.tag == tag), None)
    key = (drawn.condition_key or drawn.notes_key or "") if drawn is not None else ""
    return key.partition(":")[0]


class _Reader:
    """One view of the sheet being read, and the sheets each relation finds for it."""

    def __init__(self, model: ResolvedModel, index: ViewIndex, sheet: str, view: str) -> None:
        self.model, self.index, self.sheet, self.view = model, index, sheet, view
        family, _, rest = view.partition(".")
        if family == "enlarged":
            self.floor = _room_floor(model, rest.partition(".")[2])
        else:
            self.floor = rest.partition(".")[0]

    def sheets(self, relation: str) -> list[str]:
        out: list[str] = []
        for wanted in _RELATIONS[relation][1]:
            if wanted == _CALLERS:
                out += _callers(self.model, self.index).get(self.view, ())
            elif wanted == _CALLED:
                out += [self.index.refs[detail].sheet
                        for detail, callers in _callers(self.model, self.index).items()
                        if self.sheet in callers and detail in self.index.refs]
            elif wanted == _ROOMS:
                out += [ref.sheet for view, ref in self.index.refs.items()
                        if view.startswith("enlarged.")
                        and _room_floor(self.model, view.split(".", 2)[2]) == self.floor]
            elif wanted == _UNDER:   # the part of the foundation this part of the floor stands on
                part = ".".join(self.view.split(".")[2:])
                ref = (self.index.refs.get(f"foundation.plan.{part}")
                       or self.index.refs.get("foundation.plan"))
                out += [ref.sheet] if ref else []
            else:
                selector = wanted.replace("{floor}", self.floor)
                out += [ref.sheet for view, ref in self.index.refs.items()
                        if selects(selector, view)]
        return list(dict.fromkeys(out))


def _room_floor(model: ResolvedModel, room: str) -> str:
    """The floor plan room ``room`` is drawn on: the tag its level goes by."""
    storey = next((r.storey for r in model.rooms if r.tag == room), "")
    return next((primary.tag for primary, here in model.plan.levels()
                 if any(s.tag == storey for s in here)), storey)


def _callers(model: ResolvedModel, index: ViewIndex) -> dict[str, tuple[str, ...]]:
    """``detail view id -> the sheets whose bubbles name it``."""
    from typehaus.emit.draw.section_callouts import called_from

    return memo(model, ("called from", tuple(index.refs.values())), lambda: {
        view: tuple(_SHEET.findall(str(cited))) for view, cited in called_from(model).items()})
