"""Drawing proportions of the PVC drain parts on a downspout's riser (4 in. nominal and kin).

Representative socket-fitting sizes, not a maker's laying lengths: they shape the 3D model and
size nothing (``library/fittings.py`` records why no submittal dimension is claimed).
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.quantities import Length, inch


@dataclass(frozen=True)
class RiserDrainParts:
    """Proportions; ``*_dia`` fields are multiples of the pipe's nominal diameter."""

    socket_wall: Length = inch(0.3)      # a socket hub stands this far off the pipe
    collar_lip: Length = inch(0.2)       # the bead at a socket's mouth, off the hub
    collar_length: Length = inch(0.75)
    wye_below_dia: float = 0.75          # barrel below / above the branch's centre
    wye_above_dia: float = 1.75
    cap_adapter_length: Length = inch(1.0)   # female threaded adapter on the branch
    plug_thickness: Length = inch(0.5)
    plug_dia: float = 0.95
    nut_across: Length = inch(1.75)      # the plug's square wrench nut
    nut_height: Length = inch(0.75)
    elbow_radius_dia: float = 1.5        # long sweep from the riser into the buried run
    adapter_socket: Length = inch(1.75)  # rect-to-round leader adapter: sleeve over the pipe
    adapter_taper: Length = inch(2.5)    # and the transition up to the leader's section
    adapter_wall: Length = inch(0.15)


RISER_DRAIN_PARTS = RiserDrainParts()
