"""ADVISORY — a heat alarm in the garage: a house standard, not a code line, graded where the
house asks for it (``preferences.toml`` ``[standards] garage_heat_alarm``).

Minnesota's residential code (Minn. R. 1309, the 2018 IRC as amended, read on UpCodes
2026-11-14) asks for no heat alarm anywhere: R314 is smoke alarms, R315 carbon monoxide, and
neither names a garage heat detector. Washington's amendment to R314 adds one in a new
attached garage. So it is graded here without a code citation, like the ESS closet's.
"""

from __future__ import annotations

from typehaus.checks._authoring import defect
from typehaus.checks._authoring import not_applicable as _na
from typehaus.checks._authoring import passed as _pass
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.jurisdictions.books import MINNESOTA
from typehaus.model.enums import AlarmKind, Occupancy

_CID = "advisory.garage_heat_alarm"


@check(Tier.ADVISORY, _CID)
def garage_heat_alarm(ctx: CheckContext) -> list[Finding]:
    """Each garage carries a heat alarm (owner standard)."""
    if not ctx.preferences.standards.garage_heat_alarm:
        return [_na(_CID, "the house does not ask for one ([standards] garage_heat_alarm)")]
    garages = [room for room in ctx.model.rooms if room.occupancy == Occupancy.GARAGE.value]
    if not garages:
        return [_na(_CID, "no room is a garage")]
    heat = {element.room: element.tag for element in ctx.plan.all_elements()
            if element.element_kind == "Alarm" and element.kind is AlarmKind.HEAT}
    # Only Minnesota's text was read for this; another place's may ask for one.
    read = " (beyond Minn. R. 1309 R314/R315)" if ctx.profile.adopts(MINNESOTA) else ""
    out: list[Finding] = []
    for garage in garages:
        if garage.tag in heat:
            out.append(_pass(_CID, f"{garage.tag} has heat detector {heat[garage.tag]} (owner "
                                   f"standard{read and '; no MN code line asks for one'})",
                             (garage.tag,)))
        else:
            out.append(defect(_CID, f"garage {garage.tag} has no heat detector; the "
                                    f"owner's standard keeps one{read}", (garage.tag,)))
    return out
