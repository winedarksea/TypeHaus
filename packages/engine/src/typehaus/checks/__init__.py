"""Checks framework — one registry, two invokers (pytest + `haus check`).

Importing this package imports every tier module, registering all checks.
"""

from __future__ import annotations

from typehaus.checks import (  # noqa: F401 - register
    advisory,
    building_science,
    integrity,
    mep,
    structural,
)
from typehaus.checks.code import (  # noqa: F401 - register
    mn_energy,
    mn_residential,
    site,
    site_utilities,
    unvented_roof,
)
from typehaus.checks.permit import PermitChecklist, PermitChecklistItem, evaluate_permit_checklist
from typehaus.checks.registry import (
    CheckContext,
    CheckReport,
    ResultTally,
    Tier,
    check,
    registered,
    run_checks,
)
from typehaus.checks.run import (
    build_context,
    build_context_from_model,
    run,
    run_from_model,
)

__all__ = [
    "run", "run_from_model", "build_context", "run_checks", "registered",
    "check", "build_context_from_model",
    "CheckContext", "CheckReport", "ResultTally", "Tier",
    "PermitChecklist", "PermitChecklistItem", "evaluate_permit_checklist",
]
