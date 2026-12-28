"""The catalog showers' valve, head and spout: nominal stations, no product selected.

``fixtures.py`` takes each type's hot and cold ports from ``inlet_ports()``, so the drawn
valve and the point a supply run ends on cannot differ.
"""

from __future__ import annotations

from typehaus.model import ShowerAssemblySpec, ShowerComponent, ShowerValveDimensions, inch

_NOTE = ('Nominal valve inlets: the end wall is a house choice, +/-2" either side and '
         '1 3/4" into the wall (Delta DSP-B-R10000 envelope). Height: showers 48" (Moen '
         'INS2150D p.4: 45"-48" above the stall floor, arm 78"); tub 30", the reference '
         'houses\' setout (Moen draws 32" above the basin floor, spout 6"-11" below the '
         'valve), https://assets.moen.com/shared/docs/instruction-sheets/ins2150d.pdf.')


def _valve(x_in: float, y_in: float, z_in: float, out: int, *,
           spout: bool = False) -> ShowerAssemblySpec:
    """A valve on the end wall at ``x_in``; ``out`` = which end, -1 left or +1 right."""
    extra = ((ShowerComponent(name="spout", kind="spout", vertical_offset=inch(-10)),)
             if spout else ())
    return ShowerAssemblySpec(
        valve_face=(inch(x_in), inch(y_in), inch(z_in)), wall_direction=(out, 0), finish="chrome",
        valve_dimensions=ShowerValveDimensions(source=_NOTE),
        components=(ShowerComponent(name="control", kind="control"),
                    ShowerComponent(name="head", kind="head"), *extra),
    )


SHOWER_36_VALVE = _valve(18, 0, 48, 1)
SHOWER_60X32_VALVE = _valve(-30, 0, 48, -1)  # at its drain end
SHOWER_60X32_RIGHT_VALVE = _valve(30, 0, 48, 1)
TUB_SHOWER_VALVE = _valve(-30, 0.375, 30, -1, spout=True)
TUB_SHOWER_RIGHT_VALVE = _valve(30, 0.375, 30, 1, spout=True)  # on the drain's centreline
