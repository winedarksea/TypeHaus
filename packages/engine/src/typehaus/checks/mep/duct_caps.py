"""A run's declared cap (``DuctRun.end_capped``), graded for ``mep.duct_connectivity``."""

from __future__ import annotations

from typehaus.checks._authoring import failed, passed
from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding

_CID = "mep.duct_connectivity"


def capped_end(ctx: CheckContext, tag: str, landed: str | None) -> Finding:
    """PASS for a free capped end; FAIL where the model contradicts the cap."""
    named = sorted(el.tag for el in ctx.plan.elements_of_kind("Register") if el.duct_ref == tag)
    if named:
        return failed(_CID, f"duct {tag} states end_capped, yet {', '.join(named)} names it: "
                            "a capped run serves no register", (tag, *named),
                      fix="drop end_capped, or take duct_ref off the register")
    if landed is not None:
        return failed(_CID, f"duct {tag} states end_capped, yet its end lands on {landed}",
                      (tag, landed), fix="drop end_capped, or pull the end clear")
    return passed(_CID, f"duct {tag} end is capped for a future extension (end_capped)", (tag,))
