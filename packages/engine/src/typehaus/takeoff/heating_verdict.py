"""Can a zone's equipment heat it at the design temperature? One answer for two readers:
``mep.heating_capacity`` turns these into findings, and the HVAC page shows the worst as a badge.

Dual fuel (decision #165): the heat pump runs down to the backup furnace's authored
``Equipment.switchover_temp`` and the furnace carries below it. No switchover declared is UNKNOWN;
a lockout warmer than it leaves a gap neither unit covers; and the heat pump alone must carry the
load at the switchover.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from typehaus.findings import Result
from typehaus.takeoff.heat_pump_capacity import capacity_at

if TYPE_CHECKING:
    from typehaus.takeoff.hvac import HvacZone

_WORST_FIRST = (Result.FAIL, Result.UNKNOWN, Result.PASS)


@dataclass(frozen=True)
class HeatingVerdict:
    result: Result
    label: str  #: a few words, for a badge
    message: str
    tags: tuple[str, ...]

    def as_dict(self) -> dict[str, str]:
        return {"result": self.result.value, "label": self.label, "message": self.message}


def zone_verdict(zone: HvacZone) -> HeatingVerdict:
    """The one that governs: a failure, else an unknown, else the pass at design."""
    found = heating_verdicts(zone)
    return next(v for result in _WORST_FIRST for v in reversed(found) if v.result is result)


def heating_verdicts(zone: HvacZone) -> list[HeatingVerdict]:
    """What is asked of the zone, in order, up to the first answer that ends the question."""
    unit, load = (zone.equipment_tag,), zone.heating_load_btu_per_hour
    if not zone.rooms:
        return [HeatingVerdict(
            Result.UNKNOWN, "no rooms named",
            f"{zone.equipment_tag}: no zone_rooms authored (and no indoor head names it), so "
            "there is no zone to size against", unit)]
    served = ", ".join(sorted(zone.rooms))
    out: list[HeatingVerdict] = []
    lockout = zone.min_operating_temp_f
    if zone.backup_tags:
        out, stop = _dual_fuel(zone)
        if stop:
            return out
    elif (lockout is not None and zone.design_temp_f is not None
            and lockout > zone.design_temp_f):
        # Before any margin arithmetic: the unit is off at the hour the load is sized for, so
        # whatever capacity it publishes is capacity the house does not have.
        return [HeatingVerdict(
            Result.FAIL, "off at design temperature",
            f"{zone.name}: {zone.type_tag or zone.equipment_tag} locks out below "
            f"{lockout:g} °F and the site designs at {zone.design_temp_f:g} °F — "
            f"the unit is OFF at the design hour, so the zone's {load:,.0f} Btu/h "
            f"load over {served} is carried by whatever else there is", unit)]
    return [*out, _at_design(zone, served)]


def _at_design(zone: HvacZone, served: str) -> HeatingVerdict:
    unit, load = (zone.equipment_tag,), zone.heating_load_btu_per_hour
    capacity, margin = zone.heating_capacity_at_design_btuh, zone.heating_margin_btuh
    if capacity is None or margin is None:
        if not zone.heating_ratings:
            reason = "has no heating_ratings table"
        elif zone.design_temp_f is None:
            reason = "cannot be read: the site states no heating design temperature"
        else:
            reason = (f"publishes no row spanning {zone.design_temp_f:g} °F, and capacity_at "
                      "refuses to extrapolate past either end of a table")
        return HeatingVerdict(
            Result.UNKNOWN, "no rating at design",
            f"{zone.name}: load {load:,.0f} Btu/h at design over {served}, but "
            f"{zone.type_tag or zone.equipment_tag} {reason}", unit)
    supplement = (f" + {zone.supplemental_btuh:,.0f} Btu/h supplemental "
                  f"({', '.join(zone.supplemental_tags)})" if zone.supplemental_tags else "")
    basis = f", {zone.capacity_basis}" if zone.capacity_basis else ""
    detail = (f"{zone.name}: block load {load:,.0f} Btu/h at design over {served} vs "
              f"{capacity:,.0f} Btu/h at-design capacity{basis}{supplement} "
              f"(margin {margin:+,.0f} Btu/h)")
    if zone.unknown_inputs:
        return HeatingVerdict(
            Result.UNKNOWN, "unknown inputs",
            f"{detail}; block-load inputs missing: {', '.join(zone.unknown_inputs)}", unit)
    if margin >= 0:
        return HeatingVerdict(Result.PASS, "covered at design", detail, unit)
    return HeatingVerdict(Result.FAIL, "undersized at design",
                          f"{detail} — undersized at design temp", unit)


def _dual_fuel(zone: HvacZone) -> tuple[list[HeatingVerdict], bool]:
    """``(verdicts, stop)``: stop where the zone cannot be graded further."""
    tags = (zone.equipment_tag, *zone.backup_tags)
    t, lockout = zone.switchover_f, zone.min_operating_temp_f
    if t is None:
        return [HeatingVerdict(
            Result.UNKNOWN, "no switchover stated",
            f"{zone.name}: dual fuel, but {'/'.join(zone.backup_tags)} declares no "
            "switchover_temp, so the heat pump's range is not graded", tags)], True
    if lockout is not None and lockout > t:
        return [HeatingVerdict(
            Result.FAIL, "gap above the switchover",
            f"{zone.name}: {zone.type_tag or zone.equipment_tag} locks out below {lockout:g} °F, "
            f"above the {t:g} °F switchover, so neither unit runs between them", tags)], True
    return [_heat_pump_at_switchover(zone, t)], False


def _heat_pump_at_switchover(zone: HvacZone, t: float) -> HeatingVerdict:
    unit = (zone.equipment_tag,)
    read = capacity_at(zone.heating_ratings, t) if zone.heating_ratings else None
    if read is None or zone.design_temp_f is None:
        return HeatingVerdict(
            Result.UNKNOWN, "no rating at the switchover",
            f"{zone.name}: the heat pump's table gives no row at the {t:g} °F switchover (or "
            "the site has no design temperature)", unit)
    cap = read.rated_btuh if read.rated_btuh is not None else read.maximum_btuh
    load = zone.heating_load_at_outdoor_f(t)
    detail = (f"{zone.name}: heat pump {cap or 0:,.0f} Btu/h vs {load:,.0f} Btu/h load at "
              f"the {t:g} °F switchover")
    if cap is None or zone.unknown_inputs:
        return HeatingVerdict(Result.UNKNOWN, "unknown inputs",
                              f"{detail}; capacity or block-load inputs missing", unit)
    if cap >= load:
        return HeatingVerdict(Result.PASS, "covered at the switchover", detail, unit)
    return HeatingVerdict(Result.FAIL, "short at the switchover",
                          f"{detail} — raise the switchover or upsize the heat pump", unit)
