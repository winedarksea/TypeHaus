"""``structural.floor_beam_span`` - a beam a floor, a post or a spiral bears on, against its row.

The demand is ``resolve/beam_takedown``'s: the floor's own tributary, the walls standing on the
beam with everything they carry, stair ledgers and stairs hung on its face, posts and a spiral's
column on it, and beams landing on it. A maker's row is a
UNIFORM load at a span, so the demand is read as the uniform load giving the same moment or
deflection, total and live, and the end shear is read separately against the maker's shear
(``PublishedSpan.shear_lb``), which a point near a support governs. The span is centre to
centre of bearing. Each end's reaction is then read across the grain of the plate or sill
under it, and of the plate on the studs under that, at the softest common species' Fc-perp.
What stands over the lap counts: a beam above it on its own wall (``resolve/beam_stack``). Each
post on the beam is read across the beam's grain, on the part of its end that is on it.

A beam lying on its bearings throughout has no span. No row, or a load the takedown cannot
walk, is UNKNOWN; so is an end in an opening's trimmers with no hanger authored. Deck beams,
ledgers and ridge beams keep their own checks. Not graded here: posts, a hanger's own capacity,
the studs as columns, and the floor under them.
Oracles: houses/starter/notes/starter_basis.md section 5, houses/catlin/notes/center_beams.md,
spiral_column_load.md.
"""

from __future__ import annotations

import math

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
from typehaus.model.enums import ConnectorKind
from typehaus.model.floors import FloorSystem
from typehaus.model.structure import Beam, Connector
from typehaus.quantities import M_PER_FT as _FT
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.assembly_material import is_cast_beam
from typehaus.resolve.beam_bearings import BeamLine, beam_lines
from typehaus.resolve.beam_points import (
    flush_floors,
    post_load,
    post_seat_in2,
    posts_on,
    spirals_on,
)
from typehaus.resolve.beam_stairs import flights_on
from typehaus.resolve.beam_takedown import TOTAL_COMBOS, BeamTakedown
from typehaus.resolve.framing.load_studs import studs_under
from typehaus.resolve.framing.profiles import cross_section

from .published_line_load import graded_against_published_line_load

CID = "structural.floor_beam_span"
_CODE = "AWC NDS 2018 §3.10.2"
_DEFLECTION = "L/360"  # IRC Table R301.7, floors
_SEAT_IN = 0.125
_SILL_IN = 1.5
_HANGER_M = 6.0 * _IN  # a hanger this near the end of the beam is that end's
_TAIL_M = 6.0 * _IN  # past its last support by more is a cantilever, not "throughout"


def floor_beams(plan, model) -> list[Beam]:
    """Beams an interior floor's joists bear on (a bearing line, or an opening's edge), and flush
    beams in one that run with its joists where they carry a post, a spiral's column, a stair's
    heads or an authored row."""
    floors = [e for e in plan.all_elements()
              if isinstance(e, FloorSystem) and e.joists is not None and e.service != "deck"]
    refs = {ref for e in floors for ref in e.joists.bearing_refs}
    refs.update(ref for e in floors for tag in e.openings
                if (opening := plan.by_tag(tag)) is not None for ref in opening.bearing_refs)
    interior = {e.tag for e in floors}
    refs.update(line.beam.tag for line in beam_lines(plan, model)
                if (line.beam.published_span is not None or posts_on(plan, line.beam.tag)
                    or spirals_on(plan, model, line) or flights_on(model, line))
                and any(floor.tag in interior for floor, _ in flush_floors(model, line)))
    return [e for e in plan.all_elements()
            if isinstance(e, Beam) and e.tag in refs and e.ledger_on is None
            and not is_cast_beam(plan, e)]


@check(Tier.STRUCTURAL, CID)
def floor_beam_span(ctx: CheckContext) -> list[Finding]:
    """Each floor beam carries its derived load within its published row and its end bearing."""
    if ctx.plan is None:
        return []
    beams = floor_beams(ctx.plan, ctx.model)
    if not beams:
        return [not_applicable(CID, "no interior floor, post or stair bears on a floor beam")]
    lines = {line.beam.tag: line for line in beam_lines(ctx.plan, ctx.model)}
    takedown = BeamTakedown(ctx, lines)
    out: list[Finding] = []
    for beam in beams:
        line = lines.get(beam.tag)
        if line is None:
            out.append(unknown(CID, f"{beam.tag} has no readable level axis", (beam.tag,)))
        else:
            out.extend(_grade(ctx, line, takedown))
            out.extend(_post_seats(ctx, line, takedown))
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
        if loose := [_refs(b) for b in (span.left, span.right)
                     if b.kind == "trimmer" and not _hung(ctx, line, b)]:
            out.append(unknown(
                CID, f"{what}: no joist hanger is authored between it and {' or '.join(loose)}, "
                     "so nothing shown holds that end", tags,
                fix="author a JOIST_HANGER Connector at the end, naming the beam and the opening"))
            continue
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
            seats = [b.length_m / _IN for b in (span.left, span.right) if b.kind != "trimmer"
                     and not (b.kind == "beam" and _hung(ctx, line, b))]
            out.append(graded_against_published_line_load(
                CID, what, tags, feet, beam.published_span, beam.size, demand.total_plf,
                bearing_in=min(seats, default=None),
                bearing_on="its supports" if len(seats) == 2 else "the end not hung",
                deflection_limit=_DEFLECTION,
                live_plf=demand.live_plf, shear_lb=demand.shear_lb,
                points=bool(demand.points),
                load_basis=f"the uniform load of equal moment or deflection{points}"))
        if not isinstance(demand, str):
            for bearing, reaction, over in zip((span.left, span.right), demand.reactions_lb,
                                               demand.over, strict=True):
                if (finding := _end(ctx, line, bearing, reaction, over)) is not None:
                    out.append(finding)
    return out


def _post_seats(ctx: CheckContext, line: BeamLine, takedown: BeamTakedown) -> list[Finding]:
    """Each post's load across the beam's grain; one not walked is the span's UNKNOWN,
    or its own where the beam has no span."""
    out = []
    for post in posts_on(ctx.plan, line.beam.tag):
        parts, area = post_load(takedown, post), post_seat_in2(line, post)
        if isinstance(parts, str) or area <= 0.0:
            if not line.spans():
                why = parts if isinstance(parts, str) else "it does not stand on the beam"
                out.append(unknown(CID, f"{post.tag} names {line.beam.tag}: {why}",
                                   (line.beam.tag, post.tag), _CODE))
            continue
        load = max(sum(p * f for p, f in zip(parts, c, strict=True)) for c in TOTAL_COMBOS)
        psi, tags = load / area, (line.beam.tag, post.tag)
        text = (f"{post.tag} on {line.beam.tag}: {load:,.0f} lb on the {area:.1f} sq in of its end "
                f"over the beam, {psi:,.0f} psi across the grain (Fc-perp "
                f"{SAWN_FC_PERP_PSI:.0f} psi)")
        out.append(passed(CID, text, tags, _CODE) if psi <= SAWN_FC_PERP_PSI else
                   failed(CID, text, tags, _CODE, "move the post onto the beam or widen it"))
    return out


def _refs(bearing) -> str:
    return "/".join(bearing.refs) + ("'s trimmers" if bearing.kind == "trimmer" else "")


def _hung(ctx: CheckContext, line: BeamLine, bearing) -> bool:
    """A joist hanger naming the beam and what it hangs on stands at that end."""
    at = line.point((bearing.lo + bearing.hi) / 2)
    return any(isinstance(c, Connector) and c.kind is ConnectorKind.JOIST_HANGER
               and line.beam.tag in c.connects and set(bearing.refs) & set(c.connects)
               and math.dist(c.position.xy_m, at) <= _HANGER_M for c in ctx.plan.all_elements())


def _end(ctx: CheckContext, line: BeamLine, bearing, reaction_lb: float,
         over: tuple[str, ...]) -> Finding | None:
    """The reaction across the grain of the plate (or sill) under one end, and of that plate
    on its studs."""
    if bearing.kind != "wall":
        return None
    beam, on = line.beam, _refs(bearing)
    tags = (beam.tag, *bearing.refs, *over)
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
    stacked = f" with {' and '.join(over)} standing over it" if over else ""
    text = (f"{beam.tag} on {on}{stacked}: {reaction_lb:,.0f} lb needs {need:.1f}\" of its "
            f"{have:.1f}\" lap across the plate's grain ({width_in:.2f}\" wide, Fc-perp "
            f"{SAWN_FC_PERP_PSI:.0f} psi)")
    # One depth of the lap nearest the span, as the framer reads it (``BeamLine.landings``).
    lo, hi = next(((lo, hi) for b, lo, hi in line.landings() if b == bearing),
                  (bearing.lo, bearing.hi))
    # Whole stud ends: the plate courses spread the beam's width over the inch each side of it.
    studs = [cross_section(m.profile) for wall in walls for m in studs_under(line, wall, lo, hi)]
    area = sum(s.width_m * s.depth_m for s in studs) / _IN ** 2
    if studs:
        text += f"; {len(studs)} stud(s) under it, {reaction_lb / area:,.0f} psi on their ends"
    if need > have + 1e-6:
        return failed(CID, text, tags, _CODE,
                      "lengthen the lap, add a ply, or bear on a denser plate")
    if studs and reaction_lb > SAWN_FC_PERP_PSI * area + 1e-6:
        return failed(CID, text, tags, _CODE, "lengthen the lap or widen the pack of studs")
    return passed(CID, text, tags, _CODE)
