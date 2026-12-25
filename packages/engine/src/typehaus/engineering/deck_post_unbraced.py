"""A cast column nothing in the model is shown to hold up sideways — a ``deck_post`` record.

A leaning column takes k = 1.0 (ACI 318-19 §6.2.5, non-sway) because something else holds its
head. Where the model shows no such thing, k is not known: the record grades the cage and says
what is missing, and never assumes a k. A brace that exists only in a sentence passed a lone
column at half its slenderness.

Oracle: ``houses/catlin/notes/sunken_garden_piers.md`` §4h.
"""

from __future__ import annotations

from typehaus.engineering.column_cage import _Cage
from typehaus.engineering.deck_post_basis import (
    BASIS,
    BASIS_VERSION,
    KIND,
    _detailing_states,
    _inputs,
)
from typehaus.engineering.item import EngineeringRecord, Status, item_id
from typehaus.engineering.pier_basis import _Pier
from typehaus.engineering.round_column_flexure import (
    CANTILEVER_EFFECTIVE_LENGTH_FACTOR,
    SWAY_SLENDERNESS_LIMIT,
    column_sway,
)


def unbraced(pier: _Pier, area: float, ratio: float, shape: str, minimum_steel: float,
              cage: _Cage, common: tuple[str, ...]) -> EngineeringRecord:
    """Nothing in the model is shown to hold this column up sideways: k is not known, so the
    axial and eccentricity states, which both read it, are not published."""
    states = _detailing_states(pier, area, minimum_steel, cage)[:-1]
    free = column_sway(pier, pier.factored_lb)
    missing = [pier.lateral_gap or (
        f"what holds the head of {pier.tag} against sway: no wall of the building, no "
        f"beam, floor or roof reaching one, no deck tied to one and no knee braces in both plan "
        f"directions. Author the brace, "
        f"or have the engineer of record state the effective length and the base moment")]
    if pier.unmodelled_load:
        missing.append(f"the axial demand: {', '.join(pier.unmodelled_load)} bear(s) on it with "
                       f"no Roof or FloorSystem over them to take a tributary area from")
    return EngineeringRecord(
        item_id=item_id(KIND, pier.tag), kind=KIND, key=pier.tag,
        basis_version=BASIS_VERSION, basis=BASIS,
        status=Status.OVER if any(not s.ok for s in states) else Status.INCOMPLETE,
        summary=(f"{pier.tag}: a {pier.diameter_in:.0f}\" {shape} tied COLUMN (h/d {ratio:.1f}); "
                 f"its lateral case is not stated, so its strength is not graded"),
        inputs=_inputs(pier, area, cage.area_in2, cage), limit_states=states,
        missing=tuple(missing),
        notes=common + (
            f"SLENDERNESS: a head held against sway takes k 1.0. Standing free this is a "
            f"cantilever, k {CANTILEVER_EFFECTIVE_LENGTH_FACTOR:g}, k*lu/r "
            f"{free.slenderness:.1f} against §6.2.5's sway limit of "
            f"{SWAY_SLENDERNESS_LIMIT:.0f}, with a base moment. Neither is assumed here.",),
        element_tags=(pier.tag,))
