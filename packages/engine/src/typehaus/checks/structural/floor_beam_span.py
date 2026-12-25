"""``structural.floor_beam_span`` - a beam a floor bears on, against its published load row.

The demand is ``resolve/beam_takedown``'s: the floor's own tributary, the walls standing on the
beam with everything they carry, stair ledgers, and beams landing on it. A maker's row is a
UNIFORM load at a span, so the demand is read as the uniform load giving the same moment or
deflection, total and live, and the end shear is read separately against the maker's shear
(``PublishedSpan.shear_lb``), which a point near a support governs. The span is centre to
centre of bearing. Each end's reaction, the load over the lap included, is then read across
the grain of the plate or sill under it at the softest common species' Fc-perp.

A beam lying on its bearings throughout has no span. No row, or a load the takedown cannot
walk, is UNKNOWN. Deck beams, ledgers and ridge beams keep their own checks. Posts, beam
hangers (an end hung in an opening's trimmers) and the studs under an end are not graded here.
Oracles: houses/starter/notes/starter_basis.md section 5, houses/catlin/notes/center_beams.md.
"""

from __future__ import annotations

from typehaus.checks._authoring import (
    failed,
    not_applicable,
    passed,
    structural_advisory,
    unknown,
)
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.engineering.post_bearing import SAWN_FC_PERP_PSI
from typehaus.findings import Finding, Result
from typehaus.model.floors import FloorSystem
from typehaus.model.structure import Beam
from typehaus.quantities import M_PER_FT as _FT
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.assembly_material import is_cast_beam
from typehaus.resolve.beam_bearings import BeamLine, beam_lines
from typehaus.resolve.beam_takedown import BeamTakedown

from .published_line_load import graded_against_published_line_load

CID = "structural.floor_beam_span"
_CODE = "AWC NDS 2018 §3.10.2"
_DEFLECTION = "L/360"  # IRC Table R301.7, floors
_SEAT_IN = 0.125
_SILL_IN = 1.5
_TAIL_M = 6.0 * _IN  # past its last support by more is a cantilever, not "throughout"


def floor_beams(plan) -> list[Beam]:
    """Beams an interior floor's joists bear on: a bearing line, or an opening's edge."""
    floors = [e for e in plan.all_elements()
              if isinstance(e, FloorSystem) and e.joists is not None and e.service != "deck"]
    refs = {ref for e in floors for ref in e.joists.bearing_refs}
    refs.update(ref for e in floors for tag in e.openings
                if (opening := plan.by_tag(tag)) is not None for ref in opening.bearing_refs)
    return [e for e in plan.all_elements()
            if isinstance(e, Beam) and e.tag in refs and e.ledger_on is None
            and not is_cast_beam(plan, e)]


@check(Tier.STRUCTURAL, CID)
def floor_beam_span(ctx: CheckContext) -> list[Finding]:
    """Each floor beam carries its derived load within its published row and its end bearing."""
    if ctx.plan is None:
        return []
    beams = floor_beams(ctx.plan)
    if not beams:
        return [not_applicable(CID, "no interior floor bears on a beam")]
    lines = {line.beam.tag: line for line in beam_lines(ctx.plan, ctx.model)}
    takedown = BeamTakedown(ctx, lines)
    out: list[Finding] = []
    for beam in beams:
        line = lines.get(beam.tag)
        if line is None:
            out.append(unknown(CID, f"{beam.tag} has no readable level axis", (beam.tag,)))
        else:
            out.extend(_grade(ctx, line, takedown))
    return out


def _grade(ctx: CheckContext, line: BeamLine, takedown: BeamTakedown) -> list[Finding]:
    beam, tags = line.beam, (line.beam.tag,)
    spans = line.spans()
    if not spans:
        on_it = line.bearings
        if on_it and max(on_it[0].lo, line.length_m - on_it[-1].hi) <= _TAIL_M:
            on = "/".join(r for b in line.bearings for r in b.refs)
            return [passed(CID, f"{beam.tag} lies on {on} throughout: no span", tags)]
        return [unknown(CID, f"{beam.tag} ({beam.size}): its bearing_refs give no two supports "
                        "with a span between them", tags,
                        fix="name every wall, post or beam it bears on in bearing_refs")]
    out: list[Finding] = []
    for i, span in enumerate(spans):
        what = f"{beam.tag} ({beam.size}), {_refs(span.left)} to {_refs(span.right)}"
        demand = takedown.demand(line, i)
        feet = span.length_m / _FT
        if beam.published_span is None:
            load = (demand if isinstance(demand, str) else
                    f"derived {demand.total_plf:,.0f} plf total, {demand.live_plf:,.0f} live, "
                    f"{demand.shear_lb:,.0f} lb end shear")
            out.append(structural_advisory(
                CID, f"{what} spans {feet:.2f}' c-c and no published load row is authored for "
                     f"it ({load})", tags, Result.UNKNOWN,
                fix_hint="author a PublishedSpan with capacity_plf, live_capacity_plf and "
                         "shear_lb off the maker's floor-beam table"))
        elif isinstance(demand, str):
            out.append(graded_against_published_line_load(
                CID, what, tags, feet, beam.published_span, beam.size, demand, bearing_in=0.0))
        else:
            points = f"; with {', '.join(demand.points)}" if demand.points else ""
            seats = [b.length_m / _IN for b in (span.left, span.right) if b.kind != "trimmer"]
            out.append(graded_against_published_line_load(
                CID, what, tags, feet, beam.published_span, beam.size, demand.total_plf,
                bearing_in=min(seats, default=None),
                bearing_on="its supports" if len(seats) == 2 else "the end not hung",
                deflection_limit=_DEFLECTION,
                live_plf=demand.live_plf, shear_lb=demand.shear_lb,
                points=bool(demand.points),
                load_basis=f"the uniform load of equal moment or deflection{points}"))
        if not isinstance(demand, str):
            for bearing, reaction in zip((span.left, span.right), demand.reactions_lb,
                                         strict=True):
                if (finding := _end(ctx, line, bearing, reaction)) is not None:
                    out.append(finding)
    return out


def _refs(bearing) -> str:
    return "/".join(bearing.refs) + ("'s trimmers" if bearing.kind == "trimmer" else "")


def _end(ctx: CheckContext, line: BeamLine, bearing, reaction_lb: float) -> Finding | None:
    """The reaction across the grain of the plate (or sill) under one end."""
    if bearing.kind != "wall":
        return None
    beam, on = line.beam, _refs(bearing)
    tags = (beam.tag, *bearing.refs)
    walls = [w for w in ctx.model.walls if w.tag in bearing.refs]
    gaps = []
    for wall in walls:
        plates = [m.z1_m for m in wall.members
                  if m.category == "plate" and m.child_key.startswith("plate-top")]
        gap = (line.soffit_z - (max(plates) if plates else wall.z1_m)) / _IN
        gaps.append(min(abs(gap), abs(gap - _SILL_IN)) if not plates else abs(gap))
    if not gaps:
        return unknown(CID, f"{on} did not resolve to a wall, so {beam.tag}'s seat is not "
                            "derivable", tags, _CODE)
    if min(gaps) > _SEAT_IN:
        return unknown(CID, f"{beam.tag}'s soffit is {min(gaps):.2f}\" off {on}'s top, so its "
                            "seat is not derivable", tags, _CODE)
    width_in = line.section.width_m / _IN
    need = reaction_lb / (SAWN_FC_PERP_PSI * width_in)
    have = bearing.length_m / _IN
    text = (f"{beam.tag} on {on}: {reaction_lb:,.0f} lb needs {need:.1f}\" of its {have:.1f}\" "
            f"lap across the plate's grain ({width_in:.2f}\" wide, Fc-perp "
            f"{SAWN_FC_PERP_PSI:.0f} psi)")
    if need > have + 1e-6:
        return failed(CID, text, tags, _CODE,
                      "lengthen the lap, add a ply, or bear on a denser plate")
    return passed(CID, text, tags, _CODE)
