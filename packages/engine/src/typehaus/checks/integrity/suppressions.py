"""A ``[checks] suppress`` entry must name an id something can emit."""

from __future__ import annotations

from difflib import get_close_matches

from typehaus.checks.registry import CheckContext, Tier, check, registered
from typehaus.checks.unregistered_ids import UNREGISTERED_IDS
from typehaus.findings import Finding, advisory_fail


@check(Tier.INTEGRITY, "integrity.unknown_suppression")
def unknown_suppression(ctx: CheckContext) -> list[Finding]:
    """Silent when every entry is good; a misspelled one would hide nothing and say nothing."""
    known = {check_id for check_id, _fn in registered()} | UNREGISTERED_IDS
    findings = []
    for entry in sorted(ctx.preferences.suppressed):
        check_id = entry.partition(":")[0]
        if check_id in known:
            continue
        close = get_close_matches(check_id, known, n=1)
        findings.append(advisory_fail(
            "integrity.unknown_suppression",
            f"preferences.toml [checks] suppress names {entry!r}, and no check has that id, "
            "so it hides nothing",
            fix=f"did you mean {close[0]}?" if close else "delete the entry"))
    return findings
