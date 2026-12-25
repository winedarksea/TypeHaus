"""The library collections whose types stand in the house as objects, listed once."""

from __future__ import annotations

PLACEABLE_CATALOGS = ("furniture_types", "fixture_types", "appliance_types",
                      "equipment_types", "register_types", "electrical_device_types")


def placeable_types(library: object) -> dict[str, object]:
    """Every placeable type by tag."""
    return {t.tag: t for name in PLACEABLE_CATALOGS for t in getattr(library, name, ())}
