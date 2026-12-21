"""Combustion-appliance facts on ``EquipmentType`` (decisions #165, #166).

How an appliance vents, its input and output, and the maker's own terminal clearance table.
Kept out of ``types.py`` like ``electrical_facts``. Every value is the datasheet's; an unset
one reads as UNKNOWN in ``mep.vent_termination_clearance`` and
``code.MN_1346_0501_makeup_air``, never as a default.
"""

from __future__ import annotations

from typing import Literal

from typehaus.model.base import HausModel
from typehaus.model.vent_piping import VentPiping
from typehaus.quantities import Length

#: IFGC 503.8 / MN 1346 Table 501.4.1 categories: direct vent (sealed, both pipes outdoors),
#: power vent (mechanical draft, room air), fan-assisted and natural-draft (atmospheric).
Venting = Literal["direct_vent", "power_vent", "fan_assisted", "natural_draft"]


class VentTerminalLimits(HausModel):
    """The maker's sidewall terminal clearances, as its installation manual prints them.

    An opening is a door, operable window or gravity inlet; ``opening_beside`` holds below
    and to the side, ``opening_above`` above it. ``forced_inlet_above`` holds above any
    mechanical air inlet within ``forced_inlet_within``. ``None`` is not published.
    """

    above_grade: Length | None = None
    opening_beside: Length | None = None
    opening_above: Length | None = None
    forced_inlet_above: Length | None = None
    forced_inlet_within: Length | None = None
    source: str


class CombustionFacts(HausModel):
    """Datasheet facts of a fuel-burning appliance (furnace, water heater)."""

    venting: Venting | None = None
    #: Rated input, Btu/h: IFGC Table 503.8 picks a direct-vent clearance by it.
    input_btuh: float | None = None
    #: Rated heating output, Btu/h: flat with outdoor temperature, so a furnace backing a
    #: heat pump carries the design hour on it (the dual-fuel path in ``takeoff/hvac``).
    heating_output_btuh: float | None = None
    vent_terminal_limits: VentTerminalLimits | None = None
    #: Pipe material, length table, slope and terminal pair (decision #179).
    vent_piping: VentPiping | None = None
