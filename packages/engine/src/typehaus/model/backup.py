"""The house's backup switching gear, declared once (takeoff/electrical.backup_component_rows).

Which relay, contactor, power supply and UPS go in the enclosure is a product choice, not a
derivation: a house that states none is billed none.
"""

from __future__ import annotations

from typehaus.model.base import Element, HausModel
from typehaus.model.registry import register_constructor, register_element


class BackupRelay(HausModel):
    """The relay that switches surplus-tier circuits, and the contactor it drives.

    A 1-pole circuit breakered at or under ``channel_amps`` takes one of its channels; a
    larger or 2-pole circuit takes a ``contactor``.
    """

    component: str
    channels: int
    channel_amps: float
    contactor: str
    source: str | None = None


class BackupSupply(HausModel):
    """One fixed part of the enclosure, billed once, with why it is there."""

    component: str
    basis: str


@register_element
class BackupStandard(Element):
    """The backup gear this house buys. One per plan."""

    relay: BackupRelay | None = None
    supplies: tuple[BackupSupply, ...] = ()


for _name, _obj in (("BackupRelay", BackupRelay), ("BackupSupply", BackupSupply),
                    ("BackupStandard", BackupStandard)):
    register_constructor(_name, _obj)
