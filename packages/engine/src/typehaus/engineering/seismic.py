"""The seismic case no lateral calculation here runs, named where the site owes one."""

from __future__ import annotations

from dataclasses import replace

from typehaus.engineering.item import EngineeringRecord, Status

#: ASCE 7-16 §11.7 designs this category to §1.4's minimum lateral force alone.
EXEMPT_CATEGORY = "A"

#: The kinds that grade a lateral load path, for wind and guard loads only.
LATERAL_KINDS = frozenset({
    "lateral_system", "column_base", "base_rotation", "column_head_joint", "column_support",
    "deck_tie"})

#: The ``deck_post`` row only a column that is its deck's lateral system carries.
_SWAY_ROW = "magnified moment (sway)"


def with_seismic_case(record: EngineeringRecord, category: str | None) -> EngineeringRecord:
    """``record``, INCOMPLETE where a lateral design would pass without its seismic case.

    One already over on wind stays OVER: a seismic case could not make it pass."""
    lateral = record.kind in LATERAL_KINDS or (
        record.kind == "deck_post" and any(s.name == _SWAY_ROW for s in record.limit_states))
    if (not lateral or category == EXEMPT_CATEGORY
            or record.status not in (Status.OK, Status.INCOMPLETE)):
        return record
    where = (f"the site's seismic design category is {category}" if category
             else "no seismic design category is stated")
    return replace(record, status=Status.INCOMPLETE, missing=(
        *record.missing, f"the seismic case: {where}, and this calculation runs wind and guard "
                         f"loads only (ASCE 7-16 §11.7 exempts category {EXEMPT_CATEGORY})"))
