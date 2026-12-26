"""The strip of roof a gable wall carries, on its raked plates where no rafter stands in it or
under the gable-end truss that stands on it, and what it does to the authored role of that wall
and of the walls under it. IRC 2018 R202: a wall "supporting any vertical load in addition to its
own weight" is load-bearing. It names no least load."""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.findings import Finding, Result
from typehaus.quantities import M_PER_FT
from typehaus.resolve.roof_snow import RoofLoad, roof_load

_ASK = ("author the wall BEARING, with its headers off Table R602.7, or have the building official "
        "accept it as nonbearing")


@dataclass(frozen=True)
class Strip:
    roof: str
    width_ft: float | None  # None: ``unknown`` says why
    load: RoofLoad | str
    #: It comes from a gable above, not from this wall's own raked plates.
    below: bool = False
    #: It comes down through a gable-end truss.
    truss: bool = False
    unknown: str = ""

    @property
    def plf(self) -> float | None:
        return (None if isinstance(self.load, str) or self.width_ft is None
                else self.width_ft * self.load.total_psf)

    def describe(self) -> str:
        if self.width_ft is None:
            return f"a strip of {self.roof}'s deck, width not known: {self.unknown}"
        what = f"a {self.width_ft:.2f}' strip of {self.roof}'s deck"
        if isinstance(self.load, str):
            return f"{what}, load not known: {self.load}"
        return f"{what}, {self.plf:.0f} plf ({self.load.words} + dead, on the plan)"

    @property
    def where(self) -> str:
        return ("under a gable wall" if self.below else
                "under a gable-end truss" if self.truss else "on the raked plates")


def strip_on(plan, condition) -> Strip | None:
    """The gables' strips ``condition`` (``LoadIndex.condition``) finds on a wall, as one."""
    edges = condition.edges
    if not edges:
        return None
    widths = [edge.width_m for edge in edges]
    return Strip(" and ".join(dict.fromkeys(edge.roof for edge in edges)),
                 None if None in widths else sum(widths) / M_PER_FT, roof_load(plan),
                 not condition.gable, any(edge.truss for edge in edges),
                 next((edge.unknown for edge in edges if edge.width_m is None), ""))


def role_findings(cid: str, strips: dict[str, Strip]) -> list[Finding]:
    """The nonbearing walls under a strip, said once per roof and load: the gables, and the
    walls below them. UNKNOWN where the strip's width is."""
    groups: dict[tuple[str, str, bool], list[str]] = {}
    for wall, strip in sorted(strips.items()):
        groups.setdefault((strip.where, strip.describe(), strip.width_ft is None), []).append(wall)
    return [_advisory(cid, f"NONBEARING {', '.join(walls)} "
                      f"{where}: {what}. IRC "
                      "R202 calls a wall that supports any vertical load besides its own weight "
                      "load-bearing",
                      tuple(walls), Result.UNKNOWN if unsized else Result.ADVISORY, _ASK,
                      code="IRC R202 / R602.7.4")
            for (where, what, unsized), walls in sorted(groups.items())]


def flat_header_findings(cid: str, headers) -> list[Finding]:
    """Each flat header under a strip that no rim carries, by itself: ``headers`` holds
    (wall, header, opening, ``Alone``, why the rim over it is not counted)."""
    out: list[Finding] = []
    held: list[tuple[float, str, str]] = []
    for wall, header, op, alone, rim in headers:
        said = f"{op.tag}'s flat {header.profile} in {wall.tag}. {alone.describe()}"
        if alone.result is Result.PASS:
            held.append((alone.states[0][3], said, op.tag))
            continue
        out.append(_advisory(cid, f"{said}{f'. {rim}' if rim else ''}", (op.tag, wall.tag),
                             alone.result, "a header on edge that carries all that stands over it",
                             code="IRC R602.7.4"))
    if held:
        out.append(_advisory(
            cid, f"{len(held)} flat header(s) stand in or under gables that carry a strip of roof "
            f"deck, and each holds what is over it. The worst, {max(held)[1]}",
            tuple(tag for _r, _s, tag in held), Result.ADVISORY, _ASK,
            code="IRC R202 / R602.7.4"))
    return out
