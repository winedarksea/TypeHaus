"""The places a house can be built in, as data: one module per place, no rules.

A leaf below ``checks``: it may import ``findings``, ``model`` and ``engineering`` (which
says whether an engineered permit line has a calculation to gate on). Checks, sheets and the
schedule read a :class:`JurisdictionProfile`; none of them names a place.
"""

from __future__ import annotations

from typehaus.jurisdictions.local_rules import LocalRules, LocateRule
from typehaus.jurisdictions.profile import (
    InspectionSpec,
    JurisdictionProfile,
    PermitItemSpec,
    PrescriptiveEnvelope,
)
from typehaus.jurisdictions.registry import (
    APPLIED_EDITIONS,
    DEFAULT_PROFILE_NAME,
    MODEL_PROFILE_NAME,
    UnknownProfile,
    UnsupportedEdition,
    get_profile,
    profiles,
    register_profile,
)

__all__ = [
    "APPLIED_EDITIONS", "DEFAULT_PROFILE_NAME", "InspectionSpec", "JurisdictionProfile",
    "LocalRules", "LocateRule", "MODEL_PROFILE_NAME", "PermitItemSpec",
    "PrescriptiveEnvelope", "UnknownProfile", "UnsupportedEdition",
    "get_profile", "profiles", "register_profile",
]
