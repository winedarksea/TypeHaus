"""A house's own settings: ``preferences.toml`` and the place it builds in.

A leaf below ``checks``: it imports ``jurisdictions`` and ``findings`` only, so the sheets, the
server, the bill and the command line read a setting without loading a rule.
"""

from __future__ import annotations

from typehaus.jurisdictions import DEFAULT_PROFILE_NAME, JurisdictionProfile, get_profile
from typehaus.preferences.load import load_preferences
from typehaus.preferences.model import (
    FramingPreferences,
    MepPreferences,
    PlumbingPreferences,
    Preferences,
    PrintPreferences,
    ReferenceUnderlay,
    StructuralPreferences,
)
from typehaus.preferences.settings_file import PreferencesError

__all__ = [
    "FramingPreferences", "MepPreferences", "PlumbingPreferences", "Preferences",
    "PreferencesError", "PrintPreferences", "ReferenceUnderlay", "StructuralPreferences",
    "load_preferences", "resolve_profile",
]


def resolve_profile(preferences: Preferences,
                    explicit: str | None = None) -> JurisdictionProfile:
    """The jurisdiction: an explicit flag, else the house's ``jurisdiction.toml``, else the
    place ``preferences.toml`` names, else the engine's default."""
    house = preferences.place
    if house is not None and explicit in (None, house.name):
        return house
    return get_profile(explicit or preferences.jurisdiction or DEFAULT_PROFILE_NAME)
