"""One owner parameter, ``energy.solar_battery``: the PV array, inverter, battery and closet.

Off is the house as drawn: rough-in only. variants.toml's ``solar-battery`` turns it on
(plan/energy.py composes the two; notes/backup_power.md).
"""

from typehaus.source.parameter_overrides import parameter

SOLAR_BATTERY = parameter("energy.solar_battery", False)
