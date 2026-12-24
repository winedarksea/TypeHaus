"""A check that raised is one blocking finding; the rest of the report survives it."""

from __future__ import annotations

import os

from typehaus.findings import Finding, engine_location, failed

#: The test suite sets this (``tests/conftest.py``) so a crash there is a crash.
RAISE_ENV = "TYPEHAUS_RAISE_CHECK_CRASHES"


def crash_finding(check_id: str, exc: Exception) -> Finding:
    """ERROR and FAIL, so the permit gate stays shut: the rule was not evaluated."""
    if os.environ.get(RAISE_ENV):
        raise exc
    return failed(
        check_id,
        f"this check crashed and graded nothing: {type(exc).__name__}: {exc} "
        f"(raised at {engine_location(exc) or 'an unknown engine line'})",
        fix=f"an engine bug, or a model it does not expect; {RAISE_ENV}=1 gives the traceback")
