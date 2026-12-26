"""The strip of roof deck a gable wall carries where no rafter stands in it, and what it does to
the authored role of that wall and of the walls under it. IRC 2018 R202: a wall "supporting any
vertical load in addition to its own weight" is load-bearing. It names no least load."""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.findings import Finding, Result
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.roof_snow import RoofLoad, roof_load

#: SPF No. 2, NDS Supplement Table 4A, at C_D 1.15 for snow. The size and flat-use increases are
#: left out.
FB_PSI = 875.0 * 1.15
_ASK = ("author the wall BEARING, with its headers off Table R602.7, or have the building official "
        "accept it as nonbearing")


@dataclass(frozen=True)
class Strip:
    roof: str
    width_ft: float | None  # None: the roof's joists are not framed
    load: RoofLoad | str
    #: The walls it comes down through, their own weight not in ``plf``.
    via: tuple[str, ...] = ()
    #: It comes from a gable above, not from this wall's own raked plates.
    below: bool = False

    @property
    def plf(self) -> float | None:
        return (None if isinstance(self.load, str) or self.width_ft is None
                else self.width_ft * self.load.total_psf)

    def describe(self) -> str:
        if self.width_ft is None:
            return f"a strip of {self.roof}'s deck, width not known: its joists are not framed"
        what = f"a {self.width_ft:.2f}' strip of {self.roof}'s deck"
        if isinstance(self.load, str):
            return f"{what}, load not known: {self.load}"
        return f"{what}, {self.plf:.0f} plf ({self.load.words} + dead, on the plan)"

    @property
    def above(self) -> str:
        return f", down through {', '.join(self.via)}, whose weight is not in it" if self.via \
            else ""


def strip_on(plan, condition) -> Strip | None:
    """The deck edges ``condition`` (``LoadIndex.condition``) finds on a wall, as one strip."""
    edges = condition.edges
    if not edges:
        return None
    widths = [edge.width_m for edge in edges]
    return Strip(" and ".join(dict.fromkeys(edge.roof for edge in edges)),
                 None if None in widths else sum(widths) / M_PER_FT, roof_load(plan),
                 condition.via, not condition.gable)


def role_findings(cid: str, strips: dict[str, Strip]) -> list[Finding]:
    """The nonbearing walls under a strip, said once per roof and load: the gables, and the
    walls below them."""
    groups: dict[tuple[bool, str], list[str]] = {}
    for wall, strip in sorted(strips.items()):
        groups.setdefault((strip.below, strip.describe()), []).append(wall)
    return [_advisory(cid, f"NONBEARING {', '.join(walls)} "
                      f"{'under a gable wall' if below else 'on the raked plates'}: {what}. IRC "
                      "R202 calls a wall that supports any vertical load besides its own weight "
                      "load-bearing",
                      tuple(walls), Result.ADVISORY, _ASK, code="IRC R202 / R602.7.4")
            for (below, what), walls in sorted(groups.items())]


def flat_bending_psi(header, plf: float) -> float:
    size = cross_section(header.profile)
    modulus = (size.depth_m / M_PER_IN) * (size.width_m / M_PER_IN) ** 2 / 6
    return plf * (header.length_m / M_PER_FT) ** 2 / 8 * 12 / modulus


def flat_header_findings(cid: str, headers) -> list[Finding]:
    """Each flat header under a strip, bending alone under all of it: ``headers`` holds
    (wall, header, opening, strip). The wall over it is not counted, in a gable or below one."""
    out: list[Finding] = []
    held: list[tuple[float, str, str]] = []
    for wall, header, op, strip in headers:
        plf = strip.plf
        what = f"{op.tag}'s flat {header.profile} in {wall.tag}"
        if plf is None:
            out.append(_advisory(cid, f"{what} is under {strip.describe()}",
                                 (op.tag, wall.tag), Result.UNKNOWN, code="IRC R602.7.4"))
            continue
        stress = flat_bending_psi(header, plf)
        said = (f"{what}: {plf:.0f} plf over {header.length_m / M_PER_IN:.1f}\" bends it to "
                f"{stress:.0f} psi")
        if stress > FB_PSI:
            out.append(_advisory(cid, f"{said}, over {FB_PSI:.0f} psi", (op.tag, wall.tag),
                                 Result.FAIL, "a header off Table R602.7", code="IRC R602.7.4"))
        else:
            held.append((stress, said, op.tag))
    if held:
        out.append(_advisory(
            cid, f"{len(held)} flat header(s) stand in or under gables that carry a strip of roof "
            f"deck. The worst, alone under all of it: {max(held)[1]}, against {FB_PSI:.0f} psi "
            "(SPF No. 2, C_D 1.15). The weight of the wall over a header is not in that",
            tuple(tag for _s, _t, tag in held), Result.ADVISORY, _ASK, code="IRC R202 / R602.7.4"))
    return out
