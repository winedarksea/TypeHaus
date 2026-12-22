"""A wall's weather skin carried up past its plate to the roof (decision #184).

On a trussed roof the wall stops at its plates; the gable triangle and the raised-heel strip
are only its skin run up over the truss. ``resolve/roof_edge.py`` derives one record per layer
and roof plane. It belongs to the WALL: never in ``ResolvedRoof.members`` or
``all_members()``, so no reader takes it for a stick.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

from typehaus.resolve.geometry import polygon_area

if TYPE_CHECKING:
    from typehaus.resolve.model import FramedMember


@dataclass(frozen=True)
class WallSkinExtension:
    """One layer over one roof plane. ``member`` carries its shape (raked ends, a scribed
    ``section_ring``) and pick key; it is a sheet, not a piece of framing."""

    wall_uid: str
    wall_tag: str
    roof_tag: str
    storey: str
    layer_name: str
    function: str
    material_ref: str
    thickness_m: float
    segment: int  # 0, or 1 past the ridge
    kind: Literal["gable", "eave"]
    member: FramedMember

    @property
    def run_m(self) -> float:
        return math.dist(self.member.p0, self.member.p1)

    @property
    def area_m2(self) -> float:
        """The face area of the member as drawn, a scribed top at its mean height."""
        m = self.member
        if m.section_ring is not None:
            us = [u for u, _z in m.section_ring]
            return self.run_m * abs(polygon_area(list(m.section_ring))) / (max(us) - min(us))
        z0_end = m.z0_m if m.z0_end_m is None else m.z0_end_m
        z1_end = m.z1_m if m.z1_end_m is None else m.z1_end_m
        return self.run_m * ((m.z1_m - m.z0_m) + (z1_end - z0_end)) / 2.0

    def z_at(self, x: float, y: float) -> tuple[float, float]:
        """``(bottom, top)`` on the member's axis abreast of a plan point."""
        m = self.member
        dx, dy = m.p1[0] - m.p0[0], m.p1[1] - m.p0[1]
        t = ((x - m.p0[0]) * dx + (y - m.p0[1]) * dy) / max(dx * dx + dy * dy, 1e-12)
        t = min(1.0, max(0.0, t))
        z0_end = m.z0_m if m.z0_end_m is None else m.z0_end_m
        z1_end = m.z1_m if m.z1_end_m is None else m.z1_end_m
        return m.z0_m + (z0_end - m.z0_m) * t, m.z1_m + (z1_end - m.z1_m) * t


def wall_skin_uid(wall) -> str:
    """The geometry-IR element that carries ``wall``'s skin above its plate."""
    return f"{wall.uid}::skin"


def host_layer(wall, ext: WallSkinExtension):
    """The wall layer ``ext`` continues; a cut wall holds it as ``<layer>-abut-<i>`` pieces."""
    return next((ly for ly in wall.layers if ly.name == ext.layer_name),
                next((ly for ly in wall.layers if ly.source_layer_name == ext.layer_name), None))


def skin_of(model, wall) -> tuple[WallSkinExtension, ...]:
    """``wall``'s skin above its plate: the one lookup every reader uses."""
    return tuple(ext for ext in getattr(model, "wall_skin_extensions", ())
                 if ext.wall_uid == wall.uid)
