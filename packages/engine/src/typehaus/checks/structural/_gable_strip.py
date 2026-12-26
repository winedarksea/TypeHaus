"""The strip of roof deck a gable wall carries where no rafter stands in it, and what it does to
the wall's authored role. IRC 2018 R202: a wall "supporting any vertical load in addition to its
own weight" is load-bearing. It names no least load."""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.findings import Finding, Result
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.roof_gable_edge import edge_strips_m
from typehaus.resolve.roof_snow import RoofLoad, roof_load

#: SPF No. 2, NDS Supplement Table 4A, at C_D 1.15 for snow. The size and flat-use increases are
#: left out.
_FB_PSI = 875.0 * 1.15
_ASK = ("author the wall BEARING, with its headers off Table R602.7, or have the building official "
        "accept it as nonbearing")


@dataclass(frozen=True)
class Strip:
    roof: str
    width_ft: float
    load: RoofLoad | str

    @property
    def plf(self) -> float | None:
        return None if isinstance(self.load, str) else self.width_ft * self.load.total_psf

    def describe(self) -> str:
        what = f"a {self.width_ft:.2f}' strip of {self.roof}'s deck"
        if self.plf is None:
            return f"{what}, load not known: {self.load}"
        return f"{what}, {self.plf:.0f} plf ({self.load.words} + dead, on the plan)"


def gable_strips(ctx) -> dict[str, Strip]:
    load = roof_load(ctx.plan)
    return {wall: Strip(roof.tag, width / M_PER_FT, load) for roof in ctx.model.roofs
            for wall, width in edge_strips_m(ctx.model, roof).items()}


def role_findings(cid: str, strips: dict[str, Strip]) -> list[Finding]:
    """The nonbearing gables that carry a strip, said once per roof and load."""
    groups: dict[str, list[str]] = {}
    for wall, strip in sorted(strips.items()):
        groups.setdefault(strip.describe(), []).append(wall)
    return [_advisory(cid, f"NONBEARING {', '.join(walls)} on the raked plates: {what}. IRC R202 "
                      "calls a wall that supports any vertical load besides its own weight "
                      "load-bearing",
                      tuple(walls), Result.ADVISORY, _ASK, code="IRC R202 / R602.7.4")
            for what, walls in groups.items()]


def flat_header_findings(cid: str, headers, strips: dict[str, Strip]) -> list[Finding]:
    """Each flat header under a strip, bending alone under all of it."""
    out: list[Finding] = []
    held: list[tuple[float, str, str]] = []
    for wall, header, op in headers:
        plf = strips[wall.tag].plf
        size = cross_section(header.profile)
        what = f"{op.tag}'s flat {header.profile} in {wall.tag}"
        if plf is None:
            out.append(_advisory(cid, f"{what} is under {strips[wall.tag].describe()}",
                                 (op.tag, wall.tag), Result.UNKNOWN, code="IRC R602.7.4"))
            continue
        span_ft = header.length_m / M_PER_FT
        modulus = (size.depth_m / M_PER_IN) * (size.width_m / M_PER_IN) ** 2 / 6
        stress = plf * span_ft ** 2 / 8 * 12 / modulus
        said = f"{what}: {plf:.0f} plf over {span_ft * 12:.1f}\" bends it to {stress:.0f} psi"
        if stress > _FB_PSI:
            out.append(_advisory(cid, f"{said}, over {_FB_PSI:.0f} psi", (op.tag, wall.tag),
                                 Result.FAIL, "a header off Table R602.7", code="IRC R602.7.4"))
        else:
            held.append((stress, said, op.tag))
    if held:
        out.append(_advisory(
            cid, f"{len(held)} flat header(s) stand in gables that carry a strip of roof deck. The "
            f"worst, alone under all of it: {max(held)[1]}, against {_FB_PSI:.0f} psi (SPF No. 2, "
            "C_D 1.15)", tuple(tag for _s, _t, tag in held), Result.ADVISORY, _ASK,
            code="IRC R202 / R602.7.4"))
    return out
