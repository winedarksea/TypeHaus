"""The certificate's rim joist line, graded as the wall it is.

2012 IECC R202 (MN 1322.0202 leaves it as is; read 2026-12-23 in a Minnesota DLI worksheet)
counts the "peripheral edges of floors" as above-grade wall: the wood-frame wall row of
Table R402.1.1 asks the same of it."""

from __future__ import annotations

from dataclasses import dataclass, field

from typehaus.emit.draw.open_items import OpenItem, item_ref
from typehaus.emit.draw.place import drawn_place
from typehaus.emit.draw.schedules.component_words import join_words, material_name
from typehaus.emit.draw.schedules.energy_items import RIM_JOIST
from typehaus.emit.draw.structural_common import wall_length_m
from typehaus.emit.draw.typography import inches_fraction
from typehaus.emit.draw.view_titles import sentence, storey_name
from typehaus.jurisdictions import PrescriptiveEnvelope
from typehaus.quantities import M_PER_IN
from typehaus.resolve.construction_rim import RIM_BATT, RIM_FOAM
from typehaus.resolve.model import ResolvedModel

LABEL = "RIM JOIST"
#: How much of an edge a layer covers before it counts for that edge.
_ALL_ROUND = 0.95


@dataclass
class RimEdge:
    """The insulation all the way round one floor's edge."""

    storey: str
    inside: float = 0.0          #: R of the foam and batt in the rim, between the joists
    outside: float = 0.0         #: R of the wall's continuous layers run past it
    said: list[str] = field(default_factory=list)

    @property
    def r(self) -> str:
        from typehaus.checks.code.mn_energy_walls import pair_text

        return pair_text(self.inside, self.outside) if self.inside else \
            f"R-{self.outside:.0f}" if self.said else "no insulation stated"

    def enough(self, envelope: PrescriptiveEnvelope) -> bool:
        """By the table's R, or by its U on the outside layers alone: the layers between
        joists are not credited with a U nobody worked out."""
        from typehaus.checks.code.mn_energy_walls import meets_wood_wall_r

        return meets_wood_wall_r(envelope, self.inside, self.outside) \
            or self.outside * (envelope.wall_u_max or 0.0) >= 1.0


def rim_row(model: ResolvedModel, gaps: list[OpenItem], none: str) -> tuple[str, str, str]:
    """``none``: what the line prints with nothing stated at any edge."""
    from typehaus.checks.code.mn_energy_walls import required_r, required_u

    edges = rim_edges(model)
    if not edges:
        return LABEL, "None: no framed floor meets an outside wall", "Design"
    if not any(edge.said for edge in edges):
        gaps.append(OpenItem("Rim joist: the insulation is not stated.", "Designer",
                             key=RIM_JOIST))
        return LABEL, none, "Designer"
    alike: dict[tuple[str, str], list[str]] = {}
    for edge in edges:
        alike.setdefault((edge.r, ", ".join(edge.said)), []).append(edge.storey)
    value = ". ".join(
        f"{sentence(_floors(tags)) + ': ' if len(alike) > 1 else ''}{r}"
        + (f"{', ' if len(alike) > 1 else ': '}{said}" if said else "")
        for (r, said), tags in alike.items())
    short: dict[str, list[str]] = {}
    envelope = drawn_place(model).climate
    for edge in edges if envelope is not None else ():
        if not edge.enough(envelope):
            short.setdefault(edge.r, []).append(edge.storey)
    if not short or envelope is None:
        return LABEL, value, "Design"
    found = join_words(f"{r} at the {_floors(tags)}" for r, tags in short.items())
    gaps.append(OpenItem(
        f"Rim joist: {found}. A floor's edge counts as wall (MN 1322 R202), which needs "
        f"{required_r(envelope)}, or {required_u(envelope)}. Add insulation, or show the U-factor.",
        "Designer", key=RIM_JOIST))
    return LABEL, f"{value}. Not shown to be enough, {item_ref(RIM_JOIST)}", "Designer"


def _floors(tags: list[str]) -> str:
    return join_words(storey_name(tag).lower() for tag in tags)


def rim_edges(model: ResolvedModel) -> list[RimEdge]:
    """Each framed floor's edge: what the rules put inside it, and the outside wall's own continuous
    layers where they run past it."""
    from typehaus.resolve.envelope_geometry import envelope_geometry

    envelope = envelope_geometry(model)
    walls = [w for w in model.walls if not w.is_foundation and envelope.is_envelope_wall(w)]
    out = []
    for storey, low, high in _floor_edges(model, {wall.storey for wall in walls}):
        past: dict[tuple[str, float], float] = {}
        band = 0.0
        for wall in walls:
            if wall.z0_m < low + M_PER_IN and wall.z1_m > high - M_PER_IN:
                band += wall_length_m(wall)
            for layer in wall.layers:
                z0, z1 = (layer.z0_m if layer.z0_m is not None else wall.z0_m,
                          layer.z1_m if layer.z1_m is not None else wall.z1_m)
                if layer.function == "insulation" and not layer.is_cavity \
                        and z0 < low + M_PER_IN and z1 > high - M_PER_IN:
                    key = layer.material_ref, layer.thickness_m
                    past[key] = past.get(key, 0.0) + wall_length_m(wall)
        around = max(band, sum(wall_length_m(w) for w in walls if w.storey == storey))
        edge = RimEdge(storey)
        for ref, thick, inside, run in (
                *((ref, thick, True, run) for (ref, thick), run in _filled(model, storey).items()),
                *((ref, thick, False, run) for (ref, thick), run in past.items())):
            found = model.plan.library.material(ref)
            if run < _ALL_ROUND * around or found is None or found.r_per_inch is None:
                continue
            inches = thick / M_PER_IN
            if inside:
                edge.inside += found.r_per_inch * inches
            else:
                edge.outside += found.r_per_inch * inches
            edge.said.append(f"{inches_fraction(inches)} {material_name(model, ref)} "
                             f"{'in' if inside else 'outside'} the rim")
        out.append(edge)
    return out


def _filled(model: ResolvedModel, storey: str) -> dict[tuple[str, float], float]:
    """``(material, thickness) -> run`` of what the rules put in a storey's rim."""
    runs: dict[tuple, dict] = {}
    for ret in model.construction_returns:
        if ret.applies_to in (RIM_FOAM, RIM_BATT) and ret.storey == storey:
            runs.setdefault((ret.material_ref, ret.thickness_m), {})[tuple(ret.outline)] = \
                ret.length_m   # one per band
    return {key: sum(bands.values()) for key, bands in runs.items()}


def _floor_edges(model: ResolvedModel, storeys: set[str]) -> list[tuple[str, float, float]]:
    """``(storey, bottom, top)`` of the joists of each framed floor on an outside wall."""
    out: dict[str, tuple[float, float]] = {}
    for floor in model.floors:
        joists = [m for m in floor.members if m.category in ("joist", "rim")]
        if joists and floor.storey in storeys:
            out.setdefault(floor.storey, (min(m.z0_m for m in joists),
                                          max(m.z1_m for m in joists)))
    return sorted(((s, *z) for s, z in out.items()), key=lambda edge: edge[1])
