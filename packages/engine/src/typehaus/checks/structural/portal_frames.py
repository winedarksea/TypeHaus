"""Method CS-PF portal frames: what stands beside each opening, and the bolts in its plate.

IRC Figure R602.10.6.4 sets each portal panel on concrete with two anchor bolts. They go in
before the pour, so a counted panel whose plate the model gives fewer is UNKNOWN here and an
open item on the braced wall and foundation sheets, off the one read.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from typing import Any, NamedTuple

from shapely.geometry import Polygon

from typehaus.findings import Finding, unknown
from typehaus.hardware.catalog import (
    ROLE_SILL_ANCHOR_BOLT,
    hardware_by_model,
    hardware_for_role,
)
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.model.enums import ConnectorKind
from typehaus.quantities import M_PER_IN
from typehaus.resolve.braced_walls import BracedWallLine, ResolvedPanel, line_openings
from typehaus.resolve.model import ResolvedModel

PORTAL = "CS-PF"
FIGURE = "IRC Figure R602.10.6.4"
ASKS = 'two 1/2" anchor bolts with 2" x 2" x 3/16" plate washers'
_BOLTS = 2
_NEAR_M = 0.15                #: this near the line, and its wall's foot, is in the panel's plate
_BESIDE_M = 6.0 * M_PER_IN    #: a panel this near an opening frames it
_REACH_M = 4.0 * M_PER_IN     #: a header this near a panel's far edge runs over it


class PortalFrame(NamedTuple):
    line: BracedWallLine
    opening: str
    panels: tuple[ResolvedPanel, ...]
    wall: Any
    header: Any
    over: bool                #: the header runs over every panel beside the opening


class FootedPanel(NamedTuple):
    """A portal panel that stands on concrete or masonry."""

    line: BracedWallLine
    panel: ResolvedPanel
    under: tuple[str, ...]    #: the foundation walls and slabs under its wall
    drawn: Counter            #: product -> how many the model sets in its plate

    @property
    def bolted(self) -> bool:
        return sum(n for part, n in self.drawn.items() if getattr(
            hardware_by_model(part), "role", None) == ROLE_SILL_ANCHOR_BOLT) >= _BOLTS


class PlateFacts(NamedTuple):
    """What the whole model offers a plate: ``pours`` under it, ``anchors`` in it."""

    pours: tuple[tuple[str, Any, float], ...]     #: tag, shape, top z
    anchors: tuple[tuple[str, Any, float, str | None], ...]  #: part, xy, z, axis


def portal_frames(model: ResolvedModel, line: BracedWallLine,
                  panels: Sequence[ResolvedPanel]) -> list[PortalFrame]:
    walls = {wall.tag: wall for wall in model.walls}
    out = []
    beside = [p for p in panels if p.method == PORTAL]
    for opening in line_openings(model, line) if beside else ():
        mine = tuple(p for p in beside if min(
            abs(p.u1_m - opening.u0_m), abs(p.u0_m - opening.u1_m)) <= _BESIDE_M)
        mid = (opening.u0_m + opening.u1_m) / 2.0
        for wall, member in ((walls[tag], m) for tag in line.wall_tags if tag in walls
                             for m in walls[tag].members if m.category == "header"):
            lo, hi = sorted((line.station_m(member.p0), line.station_m(member.p1)))
            if mine and lo <= mid <= hi:
                over = all(lo <= p.u0_m + _REACH_M if p.u1_m <= mid
                           else hi >= p.u1_m - _REACH_M for p in mine)
                out.append(PortalFrame(line, opening.tag, mine, wall, member, over))
    return out


def plate_facts(model: ResolvedModel) -> PlateFacts:
    from typehaus.emit.draw.foundation_geometry import concrete_polygon
    from typehaus.emit.draw.foundation_marks import foundation_walls
    from typehaus.joints.sills import mudsill_anchor_stations
    from typehaus.resolve.ground_slabs import slabs_on_grade

    config = DEFAULT_HARDWARE_TAKEOFF_CONFIG
    anchors = [(hardware_for_role(s.role, plan=model.plan).model, s.point_m, s.z_m, s.axis)
               for s in mudsill_anchor_stations(model, config.sill_plate_anchors,
                                                config.sill_plate_takeoff_category)]
    return PlateFacts(
        (*((wall.tag, concrete_polygon(wall), wall.z1_m) for wall in foundation_walls(model)),
         *((slab.tag, Polygon(slab.outline), slab.z1_m) for slab in slabs_on_grade(model))),
        tuple(anchors))


def footed_panels(model: ResolvedModel, frames: Sequence[PortalFrame],
                  facts: PlateFacts) -> list[FootedPanel]:
    out: dict[tuple[str, ...], FootedPanel] = {}
    for frame in frames:
        for panel in frame.panels:
            if under := _under(frame, panel, facts):
                out[panel.tags] = FootedPanel(frame.line, panel, under,
                                              _drawn(model, frame, panel, facts))
    return list(out.values())


def _under(frame: PortalFrame, panel: ResolvedPanel, facts: PlateFacts) -> tuple[str, ...]:
    """The concrete or masonry its bottom plate stands on; none for a wood floor."""
    line = frame.line
    across = 1 if line.direction == "x" else 0
    middle, found = line.p0[across], []
    for tag, shape, top in facts.pours:
        x0, y0, x1, y1 = shape.bounds
        lo, hi = sorted((line.station_m((x0, y0)), line.station_m((x1, y1))))
        side = (y0, y1) if across else (x0, x1)
        held = min(hi, panel.u1_m) - max(lo, panel.u0_m)
        if (side[0] - _NEAR_M <= middle <= side[1] + _NEAR_M
                and held > (panel.u1_m - panel.u0_m) / 2.0
                and abs(top - frame.wall.base_ref_z_m) <= _NEAR_M):
            found.append(tag)
    return tuple(found)


def _drawn(model: ResolvedModel, frame: PortalFrame, panel: ResolvedPanel,
           facts: PlateFacts) -> Counter:
    """The plate's own anchors within the panel: derived ones, and bolts the house places."""
    line, base = frame.line, frame.wall.base_ref_z_m
    across = 1 if line.direction == "x" else 0
    spots = [(part, at) for part, at, z, axis in facts.anchors
             if axis == line.direction and abs(z - base) <= _NEAR_M]
    spots += [(bolt.size, bolt.position.xy_m) for bolt in model.plan.elements_of_kind("Connector")
              if bolt.kind is ConnectorKind.ANCHOR_BOLT and bolt.size and bolt.position is not None]
    # Not on a corner's other wall.
    return Counter(part for part, at in spots if abs(at[across] - line.p0[across]) <= _NEAR_M
                   and panel.u0_m <= line.station_m(at) <= panel.u1_m)


def portal_bolt_findings(cid: str, model: ResolvedModel, storey: str, line: BracedWallLine,
                         counted: Sequence[ResolvedPanel]) -> list[Finding]:
    """One UNKNOWN per counted portal panel on concrete whose plate draws too few bolts."""
    frames = portal_frames(model, line, counted)
    if not frames:
        return []
    return [unknown(
        cid, f"{storey}: portal frame panel {'/'.join(row.panel.tags)} on {', '.join(row.under)} "
             f"draws {_words(row.drawn)} in its plate; {FIGURE} asks for {ASKS}",
        (*row.panel.tags, *row.under), code=FIGURE,
        fix="place the bolts as ANCHOR_BOLT connectors before the pour, or settle another design")
        for row in footed_panels(model, frames, plate_facts(model)) if not row.bolted]


def _words(drawn: Counter) -> str:
    return ", ".join(f"{n} {part}" for part, n in sorted(drawn.items())) or "no anchor"
