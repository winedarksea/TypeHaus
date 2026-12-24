"""A house declares each kind of ``*Standard`` once: a second is an ERROR, never a silent winner.

``PlanModel.standard`` reads the one and gives None for two, so no reader has a precedence rule.
"""

from __future__ import annotations

import re

from typehaus.findings import Finding, Result, Severity
from typehaus.model.plan import PlanModel

#: Kinds whose declarations add up (``checks/mep/pipe_insulation.py`` merges their rows).
ADDITIVE_KINDS = frozenset({"PipeInsulationStandard"})


def duplicate_standard_findings(plan: PlanModel) -> list[Finding]:
    """One ``integrity.<kind>`` ERROR per kind of standard declared more than once."""
    tags: dict[str, list[str]] = {}
    for el in plan.all_elements():
        if el.element_kind.endswith("Standard") and el.element_kind not in ADDITIVE_KINDS:
            tags.setdefault(el.element_kind, []).append(el.tag)
    return [Finding(
        severity=Severity.ERROR, result=Result.FAIL, element_tags=tuple(sorted(found)),
        check_id="integrity." + re.sub(r"(?<!^)(?=[A-Z])", "_", kind).lower(),
        message=f"a house declares at most one {kind}; found {len(found)}: "
                f"{', '.join(sorted(found))}")
        for kind, found in sorted(tags.items()) if len(found) > 1]
