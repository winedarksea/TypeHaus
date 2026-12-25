"""The list of places, and the one door into it."""

from __future__ import annotations

from importlib import import_module

from typehaus.findings import HouseInputError
from typehaus.jurisdictions.books import IRC, TITLES
from typehaus.jurisdictions.books import NEC as NEC_BOOK
from typehaus.jurisdictions.profile import JurisdictionProfile
from typehaus.model.nec import NEC

#: The one edition of each code the rules, tables and calculations here are read from. A
#: profile states its own in the fields of these names, and one that differs is refused.
APPLIED_EDITIONS: dict[str, object] = {
    "irc_year": 2018, "nec_edition": NEC.EDITION, "asce7_edition": "7-16"}

#: The jurisdiction used when neither a flag nor the house names one.
DEFAULT_PROFILE_NAME = "mn-2020"

#: The model codes alone: what a house outside every shipped place extends.
MODEL_PROFILE_NAME = "model-2018"

#: Shipped places, each a module here that calls :func:`register_profile`. A place comes
#: after the one it extends.
_PLACES = ("model_2018", "minnesota")

_PROFILES: dict[str, JurisdictionProfile] = {}


class UnknownProfile(HouseInputError):
    """A profile name no jurisdiction in this build defines."""


class UnsupportedEdition(HouseInputError):
    """A profile adopts an edition of a code that no rule here is read from."""


def register_profile(profile: JurisdictionProfile, *aliases: str) -> JurisdictionProfile:
    """Add a place under its own name and ``aliases``; a name already taken is refused."""
    refuse_other_editions(profile)
    for name in (profile.name, *aliases):
        if _PROFILES.setdefault(name, profile) is not profile:
            raise ValueError(f"jurisdiction profile {name!r} is already registered")
    return profile


def refuse_other_editions(profile: JurisdictionProfile) -> None:
    """A label may not claim a code whose rules did not run. A code the profile does not
    name is not a claim."""
    wrong = [f"{name} = {getattr(profile, name)!r} (this engine applies {applied!r})"
             for name, applied in APPLIED_EDITIONS.items()
             if getattr(profile, name) not in (None, "", applied)]
    wrong += [f"books = {book!r} (this engine has {', '.join(TITLES)})"
              for book in profile.books if book not in TITLES]
    wrong += [f"{name} is stated and books does not list {book!r}"
              for name, book in (("irc_year", IRC), ("nec_edition", NEC_BOOK))
              if getattr(profile, name) and book not in profile.books]
    if wrong:
        raise UnsupportedEdition(
            f"jurisdiction profile {profile.name!r} adopts a code edition this engine does "
            f"not apply: {'; '.join(wrong)}")


def profiles() -> tuple[JurisdictionProfile, ...]:
    """Every place, once, by name."""
    return tuple(sorted({id(p): p for p in _loaded().values()}.values(), key=lambda p: p.name))


def get_profile(name: str) -> JurisdictionProfile:
    """Look up a profile by name, refusing names this build does not define.

    A silent fallback would let ``--profile wi-2024`` evaluate a Wisconsin house against
    Minnesota's code with nothing in the output saying so.
    """
    found = _loaded()
    try:
        return found[name]
    except KeyError:
        raise UnknownProfile(
            f"unknown jurisdiction profile {name!r}; this build defines: "
            f"{', '.join(place.name for place in profiles())}. A house anywhere else writes its "
            f"own jurisdiction.toml with extends = \"{MODEL_PROFILE_NAME}\", the model codes "
            "alone, and states its place's values (docs/jurisdiction-toml-format.md)"
        ) from None


def _loaded() -> dict[str, JurisdictionProfile]:
    """The list, with the shipped places in it. They load on the first lookup, because their
    engineered permit lines import every calculation."""
    for place in _PLACES:
        import_module(f"typehaus.jurisdictions.{place}")
    return _PROFILES
