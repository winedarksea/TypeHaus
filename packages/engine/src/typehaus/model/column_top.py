"""The decorative top of a cast ROUND post: its edge and a reveal ring below it.

Authored on ``Post.top``; ``resolve/column_top.py`` turns the post into a revolved mesh and
the ring's bead into its own ``column_bead`` solid, billed in ``[column_trim]``. Round
sections only: a square post's edge is a framing detail, and the resolver refuses one.
"""

from __future__ import annotations

from typing import Literal

from typehaus.model.base import HausModel
from typehaus.quantities import Length, inch


class ColumnReveal(HausModel):
    """A groove cast round the shaft (a strip taped inside the form), optionally carrying a
    half-round bead bedded in sealant: the astragal under a Tuscan capital."""

    #: From the column top down to the groove's centre.
    centre_below_top: Length
    #: Groove height and depth into the shaft.
    height: Length = inch(1.0)
    depth: Length = inch(0.25)
    #: Product tag of the bead (bills by the foot); ``None`` leaves a plain shadow line.
    bead_ref: str | None = None
    #: The half-round's flat face and its thickness; the flat face bears on the groove floor.
    bead_width: Length = inch(1.0)
    bead_thickness: Length = inch(0.5)
    #: Product tag of the sealant bed, billed by the cartridge at ``sealant_per_tube`` of bead.
    sealant_ref: str | None = None
    sealant_per_tube: Length = inch(90.0)


class ColumnTop(HausModel):
    """How a round post's top edge is finished, and the reveal ring below it."""

    edge: Literal["square", "radius", "chamfer"] = "square"
    #: Radius or chamfer leg; ignored for a square edge.
    edge_size: Length = inch(0.0)
    reveal: ColumnReveal | None = None
