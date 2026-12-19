"""A dormer: a small roof standing on walls that rise through a host roof (decision #160).

The dormer's own ``Roof`` bears on its two ``cheek_walls``; its ``front_wall`` is the gable
under it. Nothing about the junction is authored: ``resolve/roof_intersection.py`` cuts the
host roof's plane where the dormer stands, clips the dormer's planes behind its valleys, and
derives the valley, step-flashing and apron lines from plane and wall geometry.
"""

from __future__ import annotations

from typehaus.model.base import Element
from typehaus.model.registry import register_constructor, register_element


class Dormer(Element):
    """``host_roof`` and ``roof`` are Roof tags; the walls are Wall tags on the host's storey.

    ``front_wall`` is the gable under the dormer's roof, split at its ridge like every raked
    gable (a ``ToRoof`` top rakes linearly), so it names one wall per half.
    """

    host_roof: str
    roof: str
    front_wall: tuple[str, ...]
    cheek_walls: tuple[str, ...]


register_element(Dormer)
register_constructor("Dormer", Dormer)
