"""A horizontal panel joint's detail, read off the cladding material's own trim kit.

The kit's ``TrimCondition.HORIZONTAL_JOINT`` profile states its section and how far each panel
stands off its seat. A cladding whose kit names none has no detail: its panels run unbroken,
and ``integrity.cladding_trim_coverage`` says the joint is undetailed.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.model.cladding_trim import TrimCondition
from typehaus.quantities import M_PER_IN

#: The band girt backs this much of the lower panel's top, for the screw through its head
#: under the trim (BBD75 p. 40). The course rises from there one board face, so it also
#: takes the trim's back leg (owner, 2026-11-01).
BAND_PANEL_BACKING_IN = 1.0


@dataclass(frozen=True)
class BandJoint:
    product: str
    profile: object

    @property
    def gap_below_m(self) -> float:
        return self.profile.panel_gap_below_in * M_PER_IN

    @property
    def gap_above_m(self) -> float:
        return self.profile.panel_gap_above_in * M_PER_IN

    def panel_top(self, joint_m: float) -> float:
        """The lower panel's top: the outlet slot below the joint."""
        return joint_m - self.gap_below_m

    def girt_bottom(self, joint_m: float) -> float:
        """The bottom of the girt course this joint derives."""
        return self.panel_top(joint_m) - BAND_PANEL_BACKING_IN * M_PER_IN


def band_joint(plan, material_ref: str | None) -> BandJoint | None:
    """The joint detail ``material_ref``'s kit states, or None."""
    from typehaus.library.trim.catalog import kit_part, trim_profiles

    material = next((m for m in plan.library.materials if m.tag == material_ref), None)
    product = kit_part(material, TrimCondition.HORIZONTAL_JOINT, plan)
    profile = trim_profiles(plan).get(product or "")
    if (profile is None or not profile.section_in or profile.panel_gap_below_in is None
            or profile.panel_gap_above_in is None):
        return None
    return BandJoint(product, profile)


def wall_band_joint(plan, wall) -> BandJoint | None:
    """The detail of ``wall``'s first cladding layer that has one."""
    return next((joint for layer in wall.layers if layer.function == "cladding"
                 and (joint := band_joint(plan, layer.material_ref)) is not None), None)


def authored_joints_m(plan, wall, layer) -> tuple[float, ...]:
    """The joint heights the assembly authors inside ``layer``'s own band."""
    assembly = plan.library.resolve_assembly(wall.assembly) if wall.assembly else None
    spec = next((ly for ly in (assembly.layers if assembly else ()) if ly.name == layer.name),
                None)
    z0, z1 = layer.band(wall)
    return tuple(sorted({j.meters for j in (spec.panel_joint_elevations if spec else ())
                         if z0 < j.meters < z1}))
