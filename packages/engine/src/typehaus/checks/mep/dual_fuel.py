"""Dual fuel in ``mep.heating_capacity`` (decision #165): the heat pump runs down to the backup
furnace's authored ``Equipment.switchover_temp`` and the furnace carries below it.

No switchover declared is UNKNOWN; a lockout warmer than it leaves a gap neither unit
covers; and the heat pump alone must carry the load at the switchover.
"""

from __future__ import annotations

from typehaus.checks._authoring import advisory, passed, unknown
from typehaus.findings import Finding, Result


def dual_fuel_findings(cid: str, zone) -> tuple[list[Finding], bool]:
    """``(findings, stop)``: stop where the zone cannot be graded further."""
    tags = (zone.equipment_tag, *zone.backup_tags)
    t = zone.switchover_f
    if t is None:
        return [unknown(cid, f"{zone.name}: dual fuel, but {'/'.join(zone.backup_tags)} "
                             "declares no switchover_temp, so the heat pump's range is not "
                             "graded", tags)], True
    lockout = zone.min_operating_temp_f
    if lockout is not None and lockout > t:
        return [advisory(cid, f"{zone.name}: {zone.type_tag or zone.equipment_tag} locks out "
                              f"below {lockout:g} °F, above the {t:g} °F switchover, so "
                              "neither unit runs between them", tags, Result.FAIL)], True
    return [_heat_pump_at_switchover(cid, zone)], False


def _heat_pump_at_switchover(cid: str, zone) -> Finding:
    from typehaus.takeoff.hvac import capacity_at

    t = zone.switchover_f
    read = capacity_at(zone.heating_ratings, t) if zone.heating_ratings else None
    if read is None or zone.design_temp_f is None:
        return unknown(cid, f"{zone.name}: the heat pump's table gives no row at the {t:g} °F "
                            "switchover (or the site has no design temperature)",
                       (zone.equipment_tag,))
    cap = read.rated_btuh if read.rated_btuh is not None else read.maximum_btuh
    load = zone.heating_load_at_outdoor_f(t)
    detail = (f"{zone.name}: heat pump {cap or 0:,.0f} Btu/h vs {load:,.0f} Btu/h load at "
              f"the {t:g} °F switchover")
    if cap is None or zone.unknown_inputs:
        return unknown(cid, detail + "; capacity or block-load inputs missing",
                       (zone.equipment_tag,))
    if cap >= load:
        return passed(cid, detail, (zone.equipment_tag,))
    return advisory(cid, detail + " — raise the switchover or upsize the heat pump",
                    (zone.equipment_tag,), Result.FAIL)
