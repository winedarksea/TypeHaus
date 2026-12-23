"""What lifts with the viewer's "Roof" level (decision #188).

``roof_level_uids`` names everything a roof carries: the roofs and their panels, the fills and
ceilings hung from them, ties, gutters and roof-mounted hardware, a dormer standing on the deck,
and the wall skin run up over a truss with the trim that caps it. Told by uid or recorded
host, never by tag prefix. A display filter only: nothing here is a storey, a trade or an element.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from typehaus.model.structure import Connector
from typehaus.resolve.ownership import parent_uid
from typehaus.resolve.roof_intersection import deck_walls

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel


_EPS_M = 1e-6


def roof_of_member_key(model: ResolvedModel) -> dict[str, str]:
    """``<parent uid>:<child key>`` (a joint's member name) -> the tag of the roof holding it."""
    return {f"{member.parent_uid}:{member.child_key}": roof.tag
            for roof in model.roofs for member in roof.members}


def roof_level_uids(model: ResolvedModel) -> tuple[str, ...]:
    """Every uid that hides with the roof, sorted. A wall's skin above its plate is named as
    its member ids (``<wall uid>::<child key>``); the wall itself stays."""
    roofs = {roof.tag for roof in model.roofs}
    on_deck = deck_walls(model.plan)
    openings = [o for o in model.openings if o.host_wall in on_deck]
    connectors = [e for e in model.plan.all_elements()
                  if isinstance(e, Connector) and roofs.intersection(e.connects)]
    ceilings = {ceiling.uid: ceiling.storey for ceiling in model.ceilings}
    skinned = {ext.wall_uid for ext in model.wall_skin_extensions}
    skin_foot = {wall.tag: wall.z1_m for wall in model.walls if wall.uid in skinned}
    standing = {wall.uid for wall in model.walls if wall.tag not in on_deck}
    eaves = {roof.tag: roof.eave_z_m for roof in model.roofs}

    records = ({roof.uid for roof in model.roofs}
               | {panel.uid for panel in model.solar_panels}
               | {wall.uid for wall in model.walls if wall.tag in on_deck}
               | {opening.uid for opening in openings})
    # Drawn only as solids, which carry the uid or a child of it.
    owners = (records | {connector.uid for connector in connectors}
              | {access.uid for access in model.attic_accesses if access.roof_ref is not None})
    hosts = (roofs | on_deck | {opening.tag for opening in openings}
             | {connector.tag for connector in connectors})

    def lifts(solid) -> bool:
        parent = parent_uid(solid.uid)
        if parent in standing and solid.z0_m < eaves.get(solid.host_ref, -math.inf) - _EPS_M:
            return False  # the wall's own trim, running down past the roof it stops at
        if solid.z1_m > skin_foot.get(solid.host_ref, math.inf) + _EPS_M:
            return True  # trim capping the skin above the wall
        if solid.host_ref in hosts or solid.uid in owners or parent in owners:
            return True
        # Filed on its own room's storey, a flat ceiling hangs from the roof (resolve/ceilings.py).
        board = solid.uid.partition("-insulation-")[0]
        return solid.category in ("ceiling", "insulation") and ceilings.get(board) == solid.storey

    lifted = {solid.uid for solid in model.solids if lifts(solid)}
    skins = {f"{ext.wall_uid}::{ext.member.child_key}" for ext in model.wall_skin_extensions}
    return tuple(sorted(records | lifted | skins))
