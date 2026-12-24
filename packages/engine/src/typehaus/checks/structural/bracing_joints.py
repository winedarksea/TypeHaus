"""The horizontal joints of a braced line's sheathing, off the sheet layout (decision #146).

IRC R602.10.4.4 puts common blocking behind every horizontal joint of a braced wall panel.
Its exception 1 lets methods WSP and CS-WSP leave the blocking out for Table R602.10.3(2)
item 8's x2.00 length (``blocking``). No other sheathed method has that exception, so there a
bare joint is a failed panel (``unblocked_joints_in``), whatever length the line has.
"""

from __future__ import annotations

from typehaus.checks.structural.bracing_tables import NO_BLOCKING_FACTOR, TableRead
from typehaus.quantities import M_PER_IN
from typehaus.resolve.sheet_stock import sheet_label, wall_sheathing

#: Methods whose panels are laid in sheets and must have every horizontal joint blocked. Method
#: GB is out by exception 4; LIB and DWB lay no sheet.
JOINTS_BLOCKED_METHODS: tuple[str, ...] = (
    "SFB", "PBS", "PCP", "HPS", "BV-WSP", "ABW", "PFH", "PFG", "CS-SFB", "CS-G", "CS-PF")


def blocking(model, line, factors: list[TableRead], not_taken: list[str],
              gaps: list[str]) -> str:
    """Item 8: is every horizontal sheathing joint inside a panel on blocking?

    Read off the sheet layout (decision #146): a joint is unblocked where it is bare inside
    the wall's plate-to-plate height; a joint on the plates, or in a band strip below or
    above them, is outside the panel or already blocked.
    """
    unstated, jointed, whole, joints = [], [], [], set()
    for wall in model.walls:
        if wall.tag not in line.wall_tags:
            continue
        height = one_wall_height_in(wall)
        lo = _plate_zone(wall)[0]
        for name, length in wall_sheathing(model.plan, wall):
            if length is None:
                unstated.append(f"{wall.tag} ({name})")
                continue
            bare = [b for _lay, b in _bare(model, wall, name)]
            joints |= {round((b.at - lo) / M_PER_IN, 1) for b in bare}
            if bare:
                jointed.append(f"{wall.tag} ({sheet_label(length)}, unblocked joint at "
                               f"{bare[0].at / M_PER_IN:.1f} in)")
            else:
                whole.append(f"{sheet_label(length)} on {height:.1f} in")
    if unstated:
        gaps.append(f"Table R602.10.3(2) item 8 cannot be read: the sheathing on "
                    f"{', '.join(unstated)} states no sheet_length, so whether a panel has "
                    f"a horizontal joint to block is unknown")
        return ""
    if jointed:
        factors.append(TableRead(NO_BLOCKING_FACTOR, (
            f"Table R602.10.3(2) item 8, horizontal blocking omitted at the sheathing joint "
            f"on {', '.join(jointed)} (R602.10.4.4 exception 1): x{NO_BLOCKING_FACTOR:.2f}"),
            ("Joints not blocked",), 8, tuple(sorted(joints))))
        return "unblocked"
    if whole:
        not_taken.append(f"item 8 (x{NO_BLOCKING_FACTOR:.2f}, horizontal blocking omitted) is "
                         f"NOT taken: the sheet layout puts no unblocked horizontal joint "
                         f"inside a panel ({', '.join(sorted(set(whole)))})")
        return "blocked"
    not_taken.append(f"item 8 (x{NO_BLOCKING_FACTOR:.2f}) is NOT taken: no wall on this "
                     f"line carries a sheathing layer")
    return "no sheathing"


def _bare(model, wall, name: str) -> list[tuple]:
    """``(layout, joint)`` of each unblocked horizontal joint between ``wall``'s plates."""
    lo, hi = _plate_zone(wall)
    return [(lay, b) for lay in model.sheet_layouts if wall.tag in lay.wall_tags
            and (lay.layer_name == name or lay.layer_name.startswith(f"{name}-tee-"))
            for b in lay.horizontal_breaks if not b.backed and lo < b.at < hi
            and lay.wall_at((b.lo + b.hi) / 2.0) == wall.tag]


def unstated_sheets(model, panel) -> list[str]:
    """Walls under ``panel`` whose sheathing states no sheet length, so no joint is known."""
    return [f"{wall.tag} ({name})" for wall in model.walls if wall.tag in panel.wall_tags
            for name, length in wall_sheathing(model.plan, wall) if length is None]


def unblocked_joints_in(model, line, panel) -> list[float]:
    """Heights over the bottom plate, inches, of ``panel``'s own unblocked joints."""
    walls = {wall.tag: wall for wall in model.walls}
    found = set()
    for wall in (walls[tag] for tag in panel.wall_tags if tag in walls):
        for name, _length in wall_sheathing(model.plan, wall):
            for lay, b in _bare(model, wall, name):
                (ax, ay), (bx, by) = walls[lay.wall_tag].axis
                run = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
                for ends in b.unbacked_spans or ((b.lo, b.hi),):
                    lo, hi = sorted(line.station_m((ax + (bx - ax) * s / run,
                                                    ay + (by - ay) * s / run)) for s in ends)
                    if min(hi, panel.u1_m) - max(lo, panel.u0_m) > M_PER_IN / 16.0:
                        found.add(round((b.at - _plate_zone(wall)[0]) / M_PER_IN, 1))
    return sorted(found)


def _plate_zone(wall) -> tuple[float, float]:
    plates = [m for m in wall.members if m.category in ("plate", "raked_plate")]
    if not plates:
        return wall.z0_m, wall.z1_m
    return min(m.z0_m for m in plates), max(m.z1_m for m in plates)


def one_wall_height_in(wall) -> float:
    plates = [m for m in wall.members if m.category == "plate"]
    if plates:
        return (max(m.z1_m for m in plates) - min(m.z0_m for m in plates)) / M_PER_IN
    return (wall.z1_m - wall.z0_m) / M_PER_IN
