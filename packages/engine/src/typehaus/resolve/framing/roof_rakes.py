"""Rake ladders for a rafter roof: the stick-framed twin of ``roof_gable``'s truss rakes.

Past a flush rake, the end rafter (on the gable wall) has its top set down by the outlooker
depth; outlookers bear on the first interior rafter, pass over it and cantilever to a
barge rafter at the rake edge, so the backspan is one rafter bay. Sawn rafters only: an
I-joist rake is detailed by its maker, not laddered.
"""

from __future__ import annotations

import math
import re
from dataclasses import replace

from typehaus.model.framing_standards import RoofFramingStandard
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.roof_gable import (
    _FLUSH_RAKE_TOLERANCE_M,
    roof_framing_stock,
)
from typehaus.resolve.model import FramedMember, ResolvedRoof
from typehaus.resolve.roof_geometry import roof_height_at

_SAWN = re.compile(r"^\d+x\d+$")


def laddered_rake(overhang_m: float) -> bool:
    """A rake overhang the ladder carries: past flush, inside 3 outlooker depths (18").

    One test for both the ladder and the gable wall's dropped top, so they agree; past it an
    end wall is no rake wall at all (an interior wall far inside the edge).
    """
    return _FLUSH_RAKE_TOLERANCE_M < overhang_m < 3 * _FLUSH_RAKE_TOLERANCE_M


def rafter_rakes(roof: ResolvedRoof, rafters: tuple[FramedMember, ...],
                 stock: RoofFramingStandard,
                 ) -> tuple[tuple[FramedMember, ...], tuple[FramedMember, ...]]:
    """(rafters with dropped end tops, outlookers + barge rafters) for a gable rafter roof."""
    if roof.form != "gable" or not rafters or not _SAWN.match(rafters[0].profile):
        return rafters, ()
    along = 0 if roof.ridge_direction == "x" else 1
    span = 1 - along
    stations = sorted({r.p0[along] for r in rafters if r.category == "rafter"})
    if len(stations) < 2:
        return rafters, ()
    edges = [p[along] for p in roof.footprint]
    feet = [p[span] for p in roof.footprint]
    foot_lo, foot_hi = min(feet), max(feet)
    lookout = cross_section(stock.outlooker_member)
    drop, lookout_w = lookout.depth_m, lookout.width_m
    spacing = stock.outlooker_spacing.meters
    width = cross_section(rafters[0].profile).width_m
    dropped: set[float] = set()
    extra: list[FramedMember] = []
    for end, rake, inboard, outward in ((stations[0], min(edges), stations[1], -1.0),
                                        (stations[-1], max(edges), stations[-2], 1.0)):
        if not laddered_rake(abs(rake - end)):
            continue
        dropped.add(end)
        side = "lo" if outward < 0 else "hi"
        back = inboard + outward * width / 2.0  # the first interior rafter's outboard face

        def pt(a, s):
            return (a, s) if along == 0 else (s, a)

        count = int((foot_hi - foot_lo) / spacing)
        steps = [foot_lo + i * spacing for i in range(count + 1)]
        if steps[-1] < foot_hi - 1e-9:
            steps.append(foot_hi)
        # The end outlookers sit inside the eave line, their outer faces on it.
        steps[0] += lookout_w / 2.0
        steps[-1] -= lookout_w / 2.0
        for i, s in enumerate(steps):
            top = roof_height_at(roof, pt(rake, s))
            extra.append(FramedMember(
                roof.uid, f"rake-{side}-outlooker-{i:03d}", "outlooker",
                stock.outlooker_member,
                pt(back, s), pt(rake, s), top - drop, top, abs(rake - back),
                connection="rake:outlooker-over-dropped-end-rafter"))
        barge = cross_section(stock.barge_member)
        depth = barge.depth_m
        edge = rake - outward * barge.width_m / 2.0  # outer face on the deck edge, under the deck
        mid = (foot_lo + foot_hi) / 2.0
        eave, ridge = roof_height_at(roof, pt(rake, foot_lo)), roof_height_at(roof, pt(rake, mid))
        for name, foot in (("lo", foot_lo), ("hi", foot_hi)):
            extra.append(FramedMember(
                roof.uid, f"rake-{side}-barge-{name}", "barge_rafter", stock.barge_member,
                pt(edge, foot), pt(edge, mid), eave - depth, eave,
                math.hypot(mid - foot, ridge - eave),
                z0_end_m=ridge - depth, z1_end_m=ridge))
    out = tuple(_drop_top(r, drop) if r.category == "rafter" and r.p0[along] in dropped else r
                for r in rafters)
    return out, tuple(extra)


def _drop_top(rafter: FramedMember, drop: float) -> FramedMember:
    end = rafter.z1_end_m - drop if rafter.z1_end_m is not None else None
    return replace(rafter, z1_m=rafter.z1_m - drop, z1_end_m=end)


def rake_plate_drop_m(model, roof: ResolvedRoof, wall) -> float:
    """How far a raked wall's framing stops under a sawn-rafter roof's deck plane.

    Under an end rafter it stops at the rafter's underside. Beside one, a laddered gable's
    framing stops under the outlookers that pass over it. A poured or laid wall has no plates.
    """
    from typehaus.resolve.framing.solver import frames_as_members, structure_layer
    from typehaus.resolve.roof_geometry import (
        roof_structure_framing,
        roof_structure_plumb_depth_m,
    )

    spec = roof_structure_framing(model, roof)
    if spec is None or spec.roof_frame == "truss" or not _SAWN.match(spec.member or ""):
        return 0.0
    if not frames_as_members(structure_layer(model.plan, wall.assembly)):
        return 0.0
    along = 0 if roof.ridge_direction == "x" else 1
    (a, b) = wall.axis
    if abs(a[along] - b[along]) > 1e-6:
        return 0.0
    if _under_end_rafter(model, roof, wall, along, cross_section(spec.member).width_m):
        return roof_structure_plumb_depth_m(model, roof)
    return rake_ladder_m(model, roof, wall)


def rake_ladder_m(model, roof: ResolvedRoof, wall) -> float:
    """The depth of the outlookers that pass over ``wall`` to a rake; 0 where none do."""
    from typehaus.resolve.roof_geometry import roof_structure_framing

    spec = roof_structure_framing(model, roof)
    along = 0 if roof.ridge_direction == "x" else 1
    (a, b) = wall.axis
    if (spec is None or spec.roof_frame == "truss" or not _SAWN.match(spec.member or "")
            or roof.form != "gable" or abs(a[along] - b[along]) > 1e-6):
        return 0.0
    edges = [p[along] for p in roof.footprint]
    overhang = min(abs(a[along] - min(edges)), abs(max(edges) - a[along]))
    if not laddered_rake(overhang):
        return 0.0
    return cross_section(roof_framing_stock(model.plan).outlooker_member).depth_m


def _under_end_rafter(model, roof: ResolvedRoof, wall, along: int, width_m: float) -> bool:
    """Do the wall's studs share plan with an end rafter (inset inside the bearings' ends)?"""
    from typehaus.resolve.roof_geometry import roof_bearing_footprint

    bearing = roof_bearing_footprint(model, roof)
    studs = [p[along] for layer in wall.layers if layer.function == "structure"
             for p in layer.polygon]
    if bearing is None or not studs:
        return False
    lo, hi = min(p[along] for p in bearing), max(p[along] for p in bearing)
    return any(min(max(studs), end) - max(min(studs), start) > 1e-6
               for start, end in ((lo, lo + width_m), (hi - width_m, hi)))
