"""What an eave carries past its trim: the ice barrier under the shingles, and in a truss
attic the vent baffle the blown fill stops against, with the air path over it.

The baffle stands where IRC R806.3 holds the fill off the deck (``baffle_gap_m``), which is
where ``resolve/attic_insulation.py`` tapers it.
"""

from __future__ import annotations

from typehaus.emit.draw.detail_components.config import ICE, LAYER
from typehaus.emit.draw.detail_components.eave_labels import Anchor
from typehaus.emit.draw.detail_components.stack_dimensions import dim
from typehaus.emit.draw.lineweights import CUT_HEAVY, PROFILE
from typehaus.emit.draw.plan_labels import inches_fraction
from typehaus.emit.draw.scene import IRNode, Polyline
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.roof_gable import ROOF_TRUSS_CATEGORY
from typehaus.resolve.ice_barrier import ice_barrier_of, ice_barrier_run
from typehaus.resolve.roof_geometry import roof_height_at, roof_slope_factor
from typehaus.resolve.roof_vent_paths import attic_fill_depth_m, baffle_gap_m

Entry = tuple[Anchor, str]
_PAST_FILL_IN = 6.0     #: how far a baffle runs up past the fill's level top
_AT_LEAST_IN = 3.0
_TICK_IN = 1.2
_STRING_IN = 4.0       #: the string's height over the roof where the barrier ends
BAFFLE = "detail-line:vent-baffle"


def climbs(roof, direction: str) -> bool:
    """Whether the roof rises along the cut: an eave, not a rake."""
    return roof.form == "hip" or roof.ridge_direction != direction


def ice_barrier(model, roof, direction: str, station: float, crop,
                out_sign: float) -> tuple[list[IRNode], list[Entry]]:
    """The membrane from the deck edge to its upper end, a tick there, how far that is inside
    the wall line, and its label."""
    run = ice_barrier_run(model, roof, 0 if direction == "x" else 1, out_sign)
    if run is None:
        return [], []
    edge, line, end = run
    a, b = (min(max(u, crop[0][0]), crop[1][0]) for u in (edge, end))
    if abs(b - a) < _AT_LEAST_IN * M_PER_IN:
        return [], []
    deck = _deck_top(model, roof) * roof_slope_factor(roof)

    def on(u: float) -> Anchor:
        z = roof_height_at(roof, _xy(direction, station, u)) + deck
        return (u / M_PER_IN, z / M_PER_IN)

    nodes: list[IRNode] = [Polyline(points=(on(a), on(b)), layer=LAYER, lineweight=CUT_HEAVY,
                                    tag=ICE)]
    if abs(b - end) < 1e-6:
        (u, z), wall = on(end), line / M_PER_IN
        nodes += [Polyline(points=((u, z - _TICK_IN), (u, z + _TICK_IN)), layer=LAYER,
                           lineweight=PROFILE, tag=ICE),
                  dim((min(u, wall), z + _STRING_IN), (max(u, wall), z + _STRING_IN), 0.0,
                      f"{feet_inches_8th(abs(wall - u))} inside wall line")]
    reach = ice_barrier_of(model, roof) or 0.0
    words = f"ice barrier, {feet_inches_8th(reach / M_PER_IN)} up the slope"
    return nodes, [(on(a + (b - a) * 0.35), words)]


def vent_baffle(model, roof, direction: str, station: float, crop, clad_out: float,
                out_sign: float) -> tuple[list[IRNode], list[Entry]]:
    """The baffle from the wall's outer face up to past the fill, in a truss attic whose
    soffit is vented; nothing where the attic holds no fill."""
    from typehaus.emit.draw.schedules.component_words import material_name

    trim = getattr(model.plan.by_tag(roof.tag), "eave_trim", None)
    base = min((m.z0_m for m in roof.members if m.category == ROOF_TRUSS_CATEGORY
                and m.truss is not None), default=None)
    fill = attic_fill_depth_m(model.plan, roof)
    if base is None or fill is None or trim is None or not trim.soffit_vented:
        return [], []
    gap = baffle_gap_m(model.plan)
    drop = gap * roof_slope_factor(roof)

    def under(u: float) -> float:
        return roof_height_at(roof, _xy(direction, station, u)) - drop

    start = clad_out * M_PER_IN - out_sign * M_PER_IN
    step, u = 0.5 * M_PER_IN, start
    while crop[0][0] < u < crop[1][0] and under(u) < base + fill:
        u -= out_sign * step
    end = min(max(u - out_sign * _PAST_FILL_IN * M_PER_IN, crop[0][0]), crop[1][0])
    points = tuple((v / M_PER_IN, under(v) / M_PER_IN) for v in (start, end))
    standard = _standard(model)
    rating = getattr(standard, "baffle_nfa_in2_per_bay", None)
    chosen = getattr(standard, "baffle_material", "")
    each = {1: "one"}.get(count := getattr(standard, "baffles_per_bay", 1), str(count))
    words = ((f"{material_name(model, chosen)}, {each} in" if chosen else "vent baffle in")
             + f" each truss bay, soffit to attic: {inches_fraction(gap / M_PER_IN)} "
             "clear under the deck, fill below it"
             + (f", {rating:g} sq in of airway a bay" if rating else "")
             + ("" if chosen else ", product not chosen"))
    middle = start + (end - start) * 0.25
    return ([Polyline(points=points, layer=LAYER, lineweight=PROFILE, tag=BAFFLE)],
            [((middle / M_PER_IN, under(middle) / M_PER_IN), words)])


def attic_labels(model, frame, crop, direction: str, station: float) -> list[IRNode]:
    """The barrier and the baffle over an authored section, labelled where they stand."""
    from typehaus.emit.draw.detail_components.eave_labels import eave_labels

    roof, clad_out, junction_z, out_sign, _slope = frame
    if not climbs(roof, direction):
        return []
    barrier, named = ice_barrier(model, roof, direction, station, crop, out_sign)
    baffle, more = vent_baffle(model, roof, direction, station, crop, clad_out, out_sign)
    drawn = [n for n in (*barrier, *baffle) if isinstance(n, Polyline)]
    return [*drawn, *eave_labels([*named, *more], clad_out, junction_z, out_sign)]


def _standard(model):
    from typehaus.resolve.roof_vent_paths import roofing_standard

    return roofing_standard(model.plan)


def _xy(direction: str, station: float, u: float) -> tuple[float, float]:
    return (station, u) if direction == "y" else (u, station)


def _layers(model, roof):
    return getattr(model.plan.library.resolve_assembly(roof.assembly), "layers", ())


def _deck_top(model, roof) -> float:
    return sum(la.thickness.meters for la in _layers(model, roof)
               if la.function.value == "sheathing")
