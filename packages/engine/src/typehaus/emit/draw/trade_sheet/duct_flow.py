"""Which way the air goes in each duct, and what each end meets.

Read off what the ends land on (``duct_terminations.end_landings``): a supply register takes
air out of its duct, a furnace's supply opening puts it in. A trunk follows from its branches.
A duct nothing settles has no direction here, and the plan draws it no arrow.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.trade_sheet import marks
from typehaus.resolve.model import ResolvedModel

#: Machines that move the air; anything else an end lands on is a box or a hood.
_MOVERS = frozenset({"erv", "furnace", "air_handler", "ducted_air_handler"})
_OUTWARD = frozenset({"supply", "exhaust"})    #: the air a machine sends out into its ducts

End = tuple[str, int]      #: (duct tag, 0 or 1)


@dataclass(frozen=True)
class Meets:
    """One end of a duct: ``kind`` is an ``EndLanding``'s, ``other`` the tag it lands on."""

    kind: str | None
    other: str | None
    port: str | None = None


@dataclass(frozen=True)
class Flow:
    ends: tuple[Meets, Meets]
    forward: bool | None        #: air runs from the path's first point to its last

    @property
    def upstream(self) -> Meets:
        return self.ends[0 if self.forward else 1]

    @property
    def downstream(self) -> Meets:
        return self.ends[1 if self.forward else 0]


def duct_flows(model: ResolvedModel) -> dict[str, Flow]:
    return memo(model, "duct flows", lambda: _flows(model))


def _flows(model: ResolvedModel) -> dict[str, Flow]:
    from typehaus.resolve.duct_terminations import dead_legs, end_landings

    ends: dict[End, Meets] = {}
    for end in end_landings(model):
        ends[end.run_tag, int(end.index != 0)] = Meets(
            end.landing, end.other, end.port.port_tag if end.port is not None else None)
    system = {d.tag: d.system for d in model.ducts}
    kinds = {e.tag: e.kind.value for e in model.plan.elements_of_kind("Equipment")}
    enters = _settled(ends, system, kinds)
    idle = dead_legs(model)
    out = {}
    for tag in system:
        first, last = enters.get((tag, 0)), enters.get((tag, 1))
        here = (ends.get((tag, 0), Meets(None, None)), ends.get((tag, 1), Meets(None, None)))
        clash = (first is not None and first == last) or tag in idle  # idle: no air to draw
        out[tag] = Flow(here, None if clash or first is None else first)
    return out


def _settled(ends: dict[End, Meets], system: dict[str, str],
             kinds: dict[str, str]) -> dict[End, bool]:
    """End -> whether air enters its duct there, worked outward from the ends that say so."""
    at: dict[str, list[End]] = {}
    for end, meets in ends.items():
        if meets.kind in ("collar", "port", "equipment") and meets.other:
            at.setdefault(meets.other, []).append(end)
    enters: dict[End, bool] = {}

    def settle(end: End, into: bool) -> bool:
        if end in enters:
            return False
        enters[end] = into
        enters.setdefault((end[0], 1 - end[1]), not into)
        return True

    for end, meets in ends.items():
        air = system[end[0]]
        if meets.kind == "terminal":
            settle(end, air != "supply")
        elif end in at.get(meets.other or "", ()):
            if kinds.get(meets.other) in _MOVERS:
                settle(end, air in _OUTWARD)
            elif meets.other not in kinds:       # a range hood or a dryer
                settle(end, True)
            elif len(at[meets.other]) == 1 and air in ("exhaust", "outdoor_air"):
                settle(end, air == "outdoor_air")
    while any([settle(end, into) for end, into in _implied(ends, system, kinds, at, enters)]):
        pass
    return enters


def _implied(ends, system, kinds, at, enters) -> Iterator[tuple[End, bool]]:
    """What the ends settled so far say of the ones that are not."""
    for end, meets in list(ends.items()):
        if end in enters:
            continue
        if meets.kind in ("joined", "cap") and meets.other in system:
            facing = [e for e in ((meets.other, 0), (meets.other, 1))
                      if ends.get(e, Meets(None, None)).other == end[0] and e in enters]
            if facing:
                yield end, not enters[facing[0]]
            elif meets.kind == "joined" and (meets.other, 0) in enters:   # a branch
                yield end, system[end[0]] == "supply"
        elif end in at.get(meets.other or "", ()) and meets.other in kinds:
            others = [enters[e] for e in at[meets.other] if e != end and e in enters]
            feeds = system[end[0]] != "supply"   # one duct leaves an extract box
            if feeds in others:
                yield end, not feeds
            elif others and len(others) == len(at[meets.other]) - 1:
                yield end, not others[0]


def air_of(model: ResolvedModel, duct) -> str:
    """The air a duct prints as: its system, or ``stale_air`` where it runs to an ERV, whether
    it is typed return or exhaust."""
    return memo(model, "duct air", lambda: _airs(model))[duct.tag]


def _airs(model: ResolvedModel) -> dict[str, str]:
    flows = duct_flows(model)
    ervs = {e.tag for e in model.plan.elements_of_kind("Equipment") if e.kind.value == "erv"}

    def reaches(tag: str, seen: frozenset[str]) -> bool:
        flow = flows[tag]
        if flow.forward is None or tag in seen or flow.downstream.other is None:
            return False
        lands = flow.downstream.other
        onward = [lands] if lands in flows else [
            t for t, f in flows.items() if f.forward is not None and f.upstream.other == lands]
        return lands in ervs or any(reaches(t, seen | {tag}) for t in onward)

    return {d.tag: "stale_air" if d.system in ("return", "exhaust")
            and reaches(d.tag, frozenset()) else d.system for d in model.ducts}


def from_to(model: ResolvedModel) -> dict[str, tuple[str, str]]:
    """Duct tag -> what its air comes from and goes to, by the marks the plans carry."""
    return memo(model, "ducts from to", lambda: {
        duct.tag: ((_words(model, duct.system, flow.upstream, duct.system == "supply"),
                    _words(model, duct.system, flow.downstream, duct.system != "supply"))
                   if flow.forward is not None else (marks.DASH, marks.DASH))
        for duct in model.ducts for flow in (duct_flows(model)[duct.tag],)})


def _words(model: ResolvedModel, system: str, meets: Meets, main: bool) -> str:
    """``main``: at the end that all of the duct's air passes."""
    if meets.kind == "cap" and not main:
        return "Branches"
    if meets.kind is None or meets.other is None:
        return marks.DASH
    named = memo(model, "duct end marks", lambda: {
        **marks.duct_marks(model), **marks.terminal_marks(model), **marks.equipment_marks(model)})
    mark = named.get(meets.other)
    if mark is None:
        words = marks.fixture_words(model).get(meets.other, marks.DASH)
        return "Range hood" if words == "Hood" else words
    opening = _opening(model, system, meets)
    return f"{mark} {opening}" if opening else mark


def _opening(model: ResolvedModel, system: str, meets: Meets) -> str:
    """A ventilator's own word for the opening: four stand inches apart."""
    from typehaus.resolve.mep_ports import placed_ports

    machine = model.plan.by_tag(meets.other or "")
    if getattr(getattr(machine, "kind", None), "value", "") != "erv":
        return ""
    ports = memo(model, "placed ports", lambda: placed_ports(model))
    found = {p.port_tag for p in ports
             if p.equipment_tag == meets.other and p.duct_system == system}
    return meets.port or (found.pop() if len(found) == 1 else "")


def duct_cfm(model: ResolvedModel, duct) -> float | None:
    """The airflow stated for ``duct``; else its one register's, where nothing branches off."""
    if duct.design_cfm:
        return duct.design_cfm
    flows = duct_flows(model)
    if any(meets.other == duct.tag for tag, flow in flows.items() for meets in flow.ends
           if tag not in {m.other for m in flows[duct.tag].ends}):
        return None
    served = [m.other for m in flows[duct.tag].ends if m.kind == "terminal"]
    if len(served) != 1:
        return None
    return getattr(model.plan.by_tag(served[0]), "design_cfm", None)
