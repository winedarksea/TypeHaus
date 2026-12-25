"""What the two shell meshers share: the SI factors and the station rule."""

from __future__ import annotations

import math

FT_TO_M = 0.3048
IN_TO_M = 0.0254
PSF_TO_PA = 47.88025898033584
#: pci (lb/in³, a pressure per inch of settlement) -> N/m per square metre of contact.
PCI_TO_N_M3 = 27144790.0


def stations(start: float, end: float, maximum_step: float) -> tuple[float, ...]:
    """Equal steps from ``start`` to ``end``, none longer than ``maximum_step``."""
    count = max(1, math.ceil(abs(end - start) / maximum_step))
    return tuple(start + (end - start) * index / count for index in range(count + 1))
