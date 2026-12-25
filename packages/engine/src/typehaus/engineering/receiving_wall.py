"""A wall line that receives a neighbour's lateral load: its surplus, its end tension, its rows.

Read by ``diaphragm_delivery``, one delivery at a time, and by ``diaphragm_walls``, which sums
every delivery into one wall."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from typehaus.engineering import delivery_working as DW
from typehaus.engineering import lateral_working as W
from typehaus.engineering.item import LimitState, Quantity

_M_PER_FT = 0.3048


@dataclass
class DeliveryRows:
    """What this module hands back to the ``lateral_system`` record."""

    states: list[LimitState] = field(default_factory=list)
    inputs: list[Quantity] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    element_tags: list[str] = field(default_factory=list)
    #: Each collector plate's own N-S share, by collector tag, from the band's row.
    collector_shares: dict[str, float] = field(default_factory=dict)
    #: The joint strap's installed axial rating, lb, read once from the catalog in ``_straps``.
    strap_capacity_lb: float | None = None
    #: The strap's published (uninstalled) axial allowable, lb, for the working.
    strap_rated_lb: float | None = None


def _surplus(ctx: Any, rows: DeliveryRows, wall_tag: str) -> tuple[str, float, float] | None:
    reader = getattr(ctx, "bracing", None)
    reading = reader(wall_tag) if callable(reader) else None
    if reading is None:
        rows.missing.append(
            f"the braced-wall reading of `{wall_tag}`'s line: the delivered load is graded "
            f"on the SURPLUS a prescriptive line provides beyond R602.10.3's own requirement, "
            f"and without it there is no length to grade against")
    return reading


def _overturning(ctx: Any, rows: DeliveryRows, wall: Any, force: float,
                 provided_ft: float, label: str = "delivered increment",
                 required: bool = True) -> None:
    """The delivered increment's end tension at the line's authored hold-down.

    ``label`` names the row; ``required=False`` skips a wall with no hold-down instead of
    reporting one missing (``diaphragm_walls`` sums onto walls that need none)."""
    from typehaus.hardware.catalog import allowable_for_model
    from typehaus.model.enums import ConnectorKind

    resolved = ctx.model.wall(wall.tag)
    if resolved is None or provided_ft <= 0.0:
        return
    height = (resolved.z1_m - resolved.z0_m) / _M_PER_FT
    tension = force / provided_ft * height
    devices = [c for c in ctx.plan.all_elements()
               if getattr(c, "kind", None) is ConnectorKind.HOLD_DOWN
               and wall.tag in (getattr(c, "connects", ()) or ())]
    if required:
        rows.inputs.append(Quantity(f"receiving_{wall.tag}_end_tension_lb", tension, "lb", 1.0))
    capacities = [(c, getattr(allowable_for_model(c.size or "", ctx.plan), "uplift_lb", None))
                  for c in devices]
    capacities = [(c, cap) for c, cap in capacities if cap]
    if not capacities and not required:
        return
    if not capacities:
        rows.missing.append(
            f"a hold-down on `{wall.tag}` for the delivered increment: "
            f"{force:,.1f} lb over {provided_ft:.3f}' x {height:.3f}' is {tension:,.1f} lb at "
            f"a panel end beside an opening, outside what the prescriptive line was designed "
            f"for, and no dead load is credited against it")
        return
    device, capacity = min(capacities, key=lambda row: row[1])
    rows.element_tags.append(device.tag)
    rows.states.append(LimitState(
        f"{wall.tag} overturning, {label}", tension, capacity, "lb",
        f"{device.size} ({device.tag}); v = {force:,.1f} / {provided_ft:.3f} = "
        f"{force / provided_ft:.2f} plf over h {height:.3f}', NO dead load credited. The "
        f"line's corner ends are R602.10.7 returns and take the same increment as detailing",
        **W.cw(W.WIND_NO_DEAD),
        working=DW.overturning(force, provided_ft, height, tension, capacity, device.size)))
