"""A house's own settings: ``preferences.toml`` and the place it builds in.

A leaf below ``checks``: it imports ``jurisdictions`` and ``findings`` only, so the sheets, the
server, the bill and the command line read a setting without loading a rule.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace

from typehaus.jurisdictions import DEFAULT_PROFILE_NAME, JurisdictionProfile, get_profile
from typehaus.preferences.load import load_preferences
from typehaus.preferences.model import (
    FramingPreferences,
    HouseStandards,
    MepPreferences,
    PlumbingPreferences,
    Preferences,
    PrintPreferences,
    ReferenceUnderlay,
    StructuralPreferences,
)
from typehaus.preferences.settings_file import PreferencesError

__all__ = [
    "FramingPreferences", "HouseStandards", "MepPreferences", "PlumbingPreferences",
    "Preferences", "PreferencesError", "PrintPreferences", "ReferenceUnderlay",
    "StructuralPreferences", "load_preferences", "resolve_profile",
]


def resolve_profile(preferences: Preferences,
                    explicit: str | None = None) -> JurisdictionProfile:
    """The jurisdiction: an explicit flag, else the house's ``jurisdiction.toml``, else the
    place ``preferences.toml`` names, else the engine's default."""
    house = preferences.place
    if house is not None and explicit in (None, house.name):
        return _staged(house, preferences.staged)
    return _staged(get_profile(explicit or preferences.jurisdiction or DEFAULT_PROFILE_NAME),
                   preferences.staged)


def _staged(profile: JurisdictionProfile, reasons: Mapping[str, str]) -> JurisdictionProfile:
    """``profile`` with the checks a house stages off its lines and among its exclusions."""
    if not reasons:
        return profile
    if refused := sorted(set(reasons) - set(profile.stageable)):
        raise PreferencesError(
            f"preferences.toml [checks.staged]: {', '.join(refused)} cannot be staged. "
            f"{profile.name} lets a house stage: {', '.join(profile.stageable) or 'nothing'}")
    lines = (replace(line, check_ids=tuple(c for c in line.check_ids if c not in reasons))
             for line in profile.permit_items)
    return replace(profile, permit_items=tuple(line for line in lines if line.check_ids),
                   permit_exclusions=(*profile.permit_exclusions, *reasons.items()))
