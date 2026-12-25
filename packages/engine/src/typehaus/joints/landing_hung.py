"""Where a stair landing's joists hang on its rims.

``resolve/stairs/landing_joists.py`` cuts a landing joist to its rim's near face, so that end is
hung: a concealed-flange hanger, which fits the end of a rim and a neighbour 4" away, or, for an
edge member deeper than the rim, a reinforcing angle in the corner (``authored.hanger_part``).
"""

from __future__ import annotations

import math

from typehaus.joints.model import axis_of
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.stairs.landing_joists import (
    half_width,
    landing_joists,
    landing_rims,
    rim_faced,
)


def landing_hung_connections(model: ResolvedModel) -> list:
    """One ``HungConnection`` per landing joist end standing on a rim's near face."""
    from typehaus.joints.hung import HungConnection

    found = []
    for stair in model.stairs:
        rims = landing_rims(stair.members)
        for joist in landing_joists(stair.members):
            for end, other in ((joist.p0, joist.p1), (joist.p1, joist.p0)):
                rim = rim_faced(joist, end, rims)
                if rim is None:
                    continue
                run = math.dist(end, other)
                found.append(HungConnection(
                    member_key=f"{joist.parent_uid}:{joist.child_key}",
                    member_profile=joist.profile,
                    carrier_tag=f"{rim.parent_uid}:{rim.child_key}", sloped=False,
                    carrier_category=rim.category, carrier_width_m=2.0 * half_width(rim),
                    station_m=math.dist(rim.p0, end), point_m=end, carrier_soffit_m=rim.z0_m,
                    member_depth_m=joist.z1_m - joist.z0_m, axis=axis_of(rim.p0, rim.p1),
                    member_category=joist.category,
                    outward_xy=((other[0] - end[0]) / run, (other[1] - end[1]) / run),
                    member_width_m=2.0 * half_width(joist), seat_z_m=joist.z0_m))
    return found
