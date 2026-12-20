"""Starter luminaire types: library classes, no product (a house picks its own).

NOT ``# haus: editable``: type data, not geometry. The placed lights are in
``plan/electrical.py`` and ``plan/electrical_upper.py``.

- 6" wafer in the finished rooms, on a grid where a room has a lux target (kitchen,
  study); the wet-listed 4" can in the baths (NEC 410.10(D)).
- 36" linear bar pendant over the dining table.
- 4' shop lights in the unfinished basement, between the hung ducts; a keyless lampholder
  at its stair and at the attic hatch.
- Full-cutoff wet sconce at the exterior doors.
"""

from __future__ import annotations

from library.lighting import luminaire_class

LUMINAIRE_TYPES = tuple(luminaire_class(tag) for tag in (
    "ED-T-LT-CAN6", "ED-T-LT-CAN4-WET", "ED-T-LT-PENDANT-BAR", "ED-T-LT-SHOP4",
    "ED-T-LT-KEYLESS", "ED-T-LT-SCONCE-EXT"))
