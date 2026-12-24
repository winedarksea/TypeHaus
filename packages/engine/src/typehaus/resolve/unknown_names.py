"""The one ERROR for an authored reference that names nothing."""

from __future__ import annotations

from collections.abc import Iterable
from difflib import get_close_matches
from typing import Any

from typehaus.findings import Finding, failed


def unknown_name(check_id: str, element: Any, storey: str | None, what: str, name: object,
                 known: Iterable[str], effect: str) -> Finding:
    """``element`` names a ``what`` that does not exist; ``effect`` is what the build did."""
    words = sorted({word for word in known if word})
    near = get_close_matches(str(name), words, n=1, cutoff=0.0)
    kind = getattr(element, "element_kind", type(element).__name__)
    where = f" on storey {storey}" if storey else ""
    return failed(check_id, f"{kind} {element.tag}{where} names {what} {name!r}, which does not "
                            f"exist: {effect}", (element.tag,),
                  fix=(f"the nearest {what} is {near[0]!r}" if near else f"no {what} is defined"))
