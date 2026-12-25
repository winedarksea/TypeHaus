"""The place the drawings are for: whose table, rules and forms a sheet prints."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.view_index import printed_index

if TYPE_CHECKING:
    from typehaus.jurisdictions import JurisdictionProfile
    from typehaus.preferences import Preferences
    from typehaus.resolve.model import ResolvedModel

#: The energy certificate and whole-house ventilation sheet: a state's own form.
CERTIFICATE_VIEW = "general.ventilation"


def drawn_place(model: ResolvedModel) -> JurisdictionProfile:
    """The place the set being printed was checked for; outside a print, the house's own."""
    index = printed_index()
    if index is not None and index.place is not None:
        return index.place
    from typehaus.preferences import resolve_profile

    return memo(model, "place", lambda: resolve_profile(house_preferences(model)))


def house_preferences(model: ResolvedModel) -> Preferences:
    """The house's own settings, or none where its print layout cannot be read."""
    from typehaus.preferences import Preferences, load_preferences
    from typehaus.preferences.print_layout import PrintLayoutError

    root = getattr(model.plan, "source_root", None)
    try:
        return load_preferences(Path(root)) if root else Preferences()
    except PrintLayoutError:
        return Preferences()


def by_rule(rule: str) -> str:
    """`` (rule)`` after a sentence the place's own book asks for, or nothing."""
    return f" ({rule})" if rule else ""
