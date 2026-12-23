"""Species shapes: one builder per ``PlantType.habit``, looked up before the form's own.

A builder draws in INCHES at the plant's real mature size, root at the origin, z up;
``build_prototype`` normalises it to unit space and each plant scales it back, so honest
proportions here are honest proportions in the scene. Roles carry the type's four colours:
``fruit`` is a seed head or a coneflower's dark centre. Budgets count back faces and are
asserted, with the bounds and determinism, by ``tests/test_plant_models.py``.
"""

from __future__ import annotations

from collections.abc import Callable

from typehaus.resolve.plant_habits import grasses, heads, shrubs, spires
from typehaus.resolve.plant_models import MeshBuilder

HABIT_BUILDERS: dict[str, Callable[[MeshBuilder], None]] = {
    **grasses.BUILDERS, **spires.BUILDERS, **heads.BUILDERS, **shrubs.BUILDERS}

#: Sedges are a bed's most numerous plants; shrubs are few and large.
_BUDGET = {"oval-sedge": 240, "palm-sedge": 240, "sprengel-sedge": 240,
           "redtwig-dogwood": 500, "mound-chokeberry": 500}
HABIT_TRIANGLE_BUDGET = {habit: _BUDGET.get(habit, 420) for habit in HABIT_BUILDERS}
