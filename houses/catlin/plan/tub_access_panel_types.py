"""The two flush panels over FX-M-BATH2-TUB's service holes (AO-M-TUB-HEAD, AO-M-TUB-FOOT)."""

from typehaus.model import (
    FurnitureType,
    ModelRepresentation,
    Mount,
    MountKind,
    inch,
)

# Site-built, not a stock door (owner's flush preference, 2026-12-26): no stock size gives Kohler's
# 20 x 15 in. in the hall hole, and a stock flange fouls the corner and the base at both.
_SOURCE = (
    "Site-built: 1/2 in. moisture-resistant MDF, primed and painted all six faces with the wall. "
    "Hold the wallboard back from the framed hole so the panel lies flush with it and lands on the "
    "framing, 1/2 in. at the top and sides; its bottom edge stands on the base. Foam gasket on the "
    "landing; four trim screws with finish washers. No hinge, flange or frame, so the whole framed hole is "
    "clear when it is off. "
)


def _panel(tag, name, width, height, note):
    return FurnitureType(
        tag=tag, name=name, access_opening=True,
        footprint=(inch(width), inch(0.625)), height=inch(height),  # 1/2" panel + screw heads
        plan_symbol=None, model_representation=ModelRepresentation(symbol="access-panel-flush"),
        mount=Mount(kind=MountKind.WALL), source=_SOURCE + note,
    )


TUB_ACCESS_PANEL_HALL = _panel(
    "FT-TUB-ACCESS-FLUSH-HALL", 'Flush painted access panel, 21 1/8" x 15 7/8"', 21.125, 15.875,
    "Clear opening 20 1/4 x 15 1/4 in., over Kohler's 20 x 15 in. minimum (K-1130-W1).")
TUB_ACCESS_PANEL_CLOSET = _panel(
    "FT-TUB-ACCESS-FLUSH-CLOSET", 'Flush painted access panel, 14 5/8" x 14 7/8"', 14.625, 14.875,
    "The hole's north edge is the closet's corner: there the panel lands on a 1/2 in. stop inside "
    "the hole, leaving 13 3/4 x 14 1/4 in. clear.")
