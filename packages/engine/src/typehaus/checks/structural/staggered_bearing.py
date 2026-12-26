"""A STAGGERED bearing wall read as one row of studs: IRC Table R602.3(5).

The table knows nothing of staggering, so the read is conservative: ONE face's row alone, at
its own spacing, must be a legal bearing wall for the derived load, and the two rows must
share a double top plate as deep as the whole wall (R602.3.2). The other row is then extra.
Table text: MN Residential Code (IRC 2018) R602.3(5), up.codes, read 2026-12-21.
"""

from __future__ import annotations

from typehaus.model.enums import LayerFunction
from typehaus.quantities import M_PER_FT as _FT
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section

CODE = "IRC Table R602.3(5), R602.3.2"
_DEFAULT_SPACING_IN = 16.0
#: Bearing columns: unsupported height ft, then the largest o.c. inches under (roof only,
#: one floor + roof, two floors + roof, one floor only). None is the table's dash.
_STUDS: dict[str, tuple[float, float, float, float | None, float]] = {
    "2x4": (10.0, 24.0, 16.0, None, 24.0),
    "3x4": (10.0, 24.0, 24.0, 16.0, 24.0),
    "2x5": (10.0, 24.0, 24.0, None, 24.0),
    "2x6": (10.0, 24.0, 24.0, 16.0, 24.0),
}


def allowed_spacing_in(member: str, floors: int, roof: bool) -> float | None:
    """The row's maximum spacing; None is a size or load the table has no spacing for."""
    row = _STUDS.get(member)
    if row is None or floors > 2:
        return None
    _height, roof_only, one_and_roof, two, one_only = row
    if floors == 2:
        return two  # no column for two floors without a roof: read the heavier one
    if floors == 1:
        return one_and_roof if roof else one_only
    return roof_only


def staggered_bearing_read(wall, assembly, spec, condition) -> tuple[bool | None, str]:
    """(passes, or None for no derivable load; the reading or failing term) for one wall."""
    layers = list(assembly.layers)
    at = next(i for i, layer in enumerate(layers) if layer.function is LayerFunction.STRUCTURE)
    load = condition.describe()
    if not spec.double_top_plate or spec.advanced_framing:
        return False, "it has a single top plate, and only a double one ties the two rows"
    plate_in = cross_section(spec.plate_member or spec.member).depth_m / M_PER_IN
    wall_in = layers[at].thickness.inches
    if plate_in < wall_in - 0.01:
        return False, (f"its {plate_in:g}\" top plate is narrower than the {wall_in:g}\" the "
                       "two rows stand in (R602.3.2)")
    if condition.strips:
        return False, (f"{', '.join(condition.strips)}'s ledger hangs on its face, where only "
                       "one row of studs reaches")
    row = _STUDS.get(spec.member)
    if row is None:
        return False, f"the table has no {spec.member} bearing row"
    boards = {LayerFunction.FINISH, LayerFunction.SHEATHING}
    if not all(any(layer.function in boards and layer.thickness.inches > 0.1 for layer in side)
               for side in (layers[:at], layers[at + 1:])):
        return False, "a row has no board on its own face to brace it (footnote a)"
    height_ft = max((m.z1_m - m.z0_m for m in wall.members if m.category == "stud"),
                    default=wall.z1_m - wall.z0_m) / _FT
    if height_ft > row[0] + 1e-6:
        return False, f"its studs stand {height_ft:.1f}', past the table's {row[0]:g}'"
    if not (condition.floors or condition.has_roof):
        return None, f"no floor or roof load is derivable on it ({load})"
    floors, roof = len(condition.floors), condition.has_roof
    what = (f"{floors} floor{'' if floors == 1 else 's'}{' plus a roof' if roof else ''}"
            if floors else "a roof")
    allowed = allowed_spacing_in(spec.member, floors, roof)
    spacing = spec.spacing.inches if spec.spacing is not None else _DEFAULT_SPACING_IN
    if allowed is None:
        return False, f"the table gives a {spec.member} no spacing under {what} ({load})"
    if spacing > allowed + 1e-6:
        return False, (f"one row's {spec.member} @ {spacing:g}\" is past the {allowed:g}\" "
                       f"allowed under {what} ({load})")
    points = (f"; point loads {', '.join(condition.point_loads)} are "
              "structural.point_load_on_plate's") if condition.point_loads else ""
    return True, (f"one row alone, {spec.member} @ {spacing:g}\" and {height_ft:.1f}' tall, "
                  f"carries {what} within the table's {allowed:g}\" and {row[0]:g}' ({load}), "
                  f"under a double {plate_in:g}\" top plate over both rows{points}")
