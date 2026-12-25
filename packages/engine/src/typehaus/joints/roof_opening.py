"""The hangers under a roof-opening header (IRC R802.9: a header past 6 ft hangs).

``resolve/framing/roof_opening.py`` frames a cut-in dormer's header between its trimmers as
plies of one pack, so each end takes ONE hanger, sized for the pack, on that side's
trimmers. A header at or under the rule's span is nailed and derives none.
"""

from __future__ import annotations

from typehaus.hardware.config import HangerDetectionRules
from typehaus.joints.model import axis_of
from typehaus.quantities import M_PER_FT
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedModel


def roof_opening_hung_connections(model: ResolvedModel, rules: HangerDetectionRules) -> list:
    """One ``HungConnection`` per end of every header pack long enough to need a hanger."""
    from typehaus.joints.hung import HungConnection

    found = []
    roofs = {roof.tag: roof for roof in model.roofs}
    for record in model.roof_openings:
        roof = roofs.get(record.host_roof)
        prefix = f"opening-{record.dormer}-"
        parts = [m for m in (roof.members if roof is not None else ())
                 if m.child_key.startswith(prefix)]
        plies = [m for m in parts if m.child_key.startswith(f"{prefix}header-")]
        if not plies or max(m.length_m for m in plies) <= (
                rules.sawn_header_hanger_over_ft * M_PER_FT + 1e-9):
            continue
        header = plies[0]
        profile = header.profile if len(plies) == 1 else f"{len(plies)}-{header.profile}"
        run = header.length_m
        for side, near, far in (("lo", 0, 1), ("hi", 1, 0)):
            trimmers = [m for m in parts if m.child_key.startswith(f"{prefix}trimmer-{side}-")]
            if not trimmers:
                continue
            ends = [((m.p0, m.p1)[near], (m.p0, m.p1)[far]) for m in plies]
            point = tuple(sum(end[0][i] for end in ends) / len(ends) for i in (0, 1))
            into = tuple((ends[0][1][i] - ends[0][0][i]) / run for i in (0, 1))
            carrier = trimmers[0]
            seat = min(m.z0_m for m in plies)
            found.append(HungConnection(
                member_key=f"{roof.uid}:{header.child_key}", member_profile=profile,
                carrier_tag=f"{roof.uid}:{carrier.child_key}", sloped=False,
                carrier_category=carrier.category, point_m=point, carrier_soffit_m=seat,
                member_depth_m=header.z1_m - header.z0_m,
                axis=axis_of(carrier.p0, carrier.p1), member_category=header.category,
                outward_xy=into, seat_z_m=seat,
                member_width_m=len(plies) * cross_section(header.profile).width_m))
    return found
