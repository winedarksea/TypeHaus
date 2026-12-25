"""Minnesota: the state's residential code as adopted, as data."""

from __future__ import annotations

from typehaus.jurisdictions.minnesota.inspections import MN_INSPECTIONS
from typehaus.jurisdictions.minnesota.profile import MN_2020, MN_ZONE_6
from typehaus.jurisdictions.registry import register_profile

# "mn-2024" is a DEPRECATED ALIAS: the profile's name until 2026-09-10, for a code edition that
# does not exist. It keeps a house that still says it loading, and what prints is "mn-2020".
register_profile(MN_2020, "mn-2024")

__all__ = ["MN_2020", "MN_INSPECTIONS", "MN_ZONE_6"]
