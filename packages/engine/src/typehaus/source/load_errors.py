"""Turn an exception raised by a house's own source into a finding at its file and line.

Free of libcst at import time: the in-browser engine reaches this through ``loader``.
"""

from __future__ import annotations

import ast
import enum
import traceback
from pathlib import Path

from pydantic import ValidationError

from typehaus.findings import Finding, Severity, SourceLoc


def syntax_finding(rel: str, line: int, message: str) -> Finding:
    return Finding(
        severity=Severity.ERROR,
        check_id="loader.syntax_error",
        message=f"syntax error: {message}",
        source_loc=SourceLoc(file=rel, line=max(line, 1)),
    )


def source_syntax_finding(rel: str, source: str, line: int, message: str) -> Finding:
    """Prefer Python's own words ("'(' was never closed") and line to libcst's token list."""
    try:
        ast.parse(source)
    except SyntaxError as exc:
        return syntax_finding(rel, exc.lineno or line, exc.msg)
    return syntax_finding(rel, line, message)


def house_location(house_dir: Path, exc: BaseException) -> SourceLoc | None:
    """Where in the house ``exc`` came from: a SyntaxError's own position, else the innermost
    traceback frame inside the house. ``None`` when no house file was involved."""
    if isinstance(exc, SyntaxError) and exc.filename:
        rel = _relative(house_dir, exc.filename)
        if rel is not None:
            return SourceLoc(file=rel, line=max(exc.lineno or 1, 1))
    for frame in reversed(traceback.extract_tb(exc.__traceback__)):
        rel = _relative(house_dir, frame.filename)
        if rel is not None:
            return SourceLoc(file=rel, line=max(frame.lineno or 1, 1))
    return None


def _relative(house_dir: Path, filename: str) -> str | None:
    path = Path(filename)
    if not path.is_absolute():
        return None
    path, root = path.resolve(), house_dir.resolve()
    return path.relative_to(root).as_posix() if path.is_relative_to(root) else None


def import_error_finding(house_dir: Path, exc: BaseException) -> Finding:
    location = house_location(house_dir, exc) or SourceLoc(file="plan/manifest.py", line=1)
    if isinstance(exc, SyntaxError):
        return syntax_finding(location.file, location.line, exc.msg)
    detail = f"the plan called sys.exit({exc.code!r})" if isinstance(exc, SystemExit) else (
        _enum_miss(exc) or _field_errors(exc) or exc)
    return Finding(
        severity=Severity.ERROR,
        check_id="loader.import_error",
        message=f"error importing plan: {detail}",
        source_loc=location,
        fix_hint=_import_error_hint(exc),
    )


def _enum_miss(exc: BaseException) -> str | None:
    """``Occupancy.HALL``: Python says only "HALL", so name the enum and list its members."""
    owner = getattr(exc, "obj", None)
    if not (isinstance(exc, AttributeError) and isinstance(owner, enum.EnumMeta)):
        return None
    return (f"{owner.__name__} has no member {exc.name}; its members are "
            f"{', '.join(owner.__members__)}")


def _field_errors(exc: BaseException) -> str | None:
    """``VentRun(tag="VT-1")``: pydantic puts each field on a line of its own under a count, so
    say in one line which element lacks which fields. ``None`` for a bare element in a tuple,
    whose rows ``_import_error_hint`` explains."""
    if not isinstance(exc, ValidationError):
        return None
    rows = exc.errors()
    if all(row["type"] == "model_type" for row in rows):
        return None
    named = {kind: [".".join(map(str, row["loc"])) for row in rows if row["type"] == kind]
             for kind in ("missing", "extra_forbidden")}
    said = []
    if named["missing"]:
        said.append(f"is missing {', '.join(named['missing'])}")
    if named["extra_forbidden"]:
        said.append(f"has no field {', '.join(named['extra_forbidden'])}")
    for row in rows:
        if row["type"] not in named:
            where = ".".join(map(str, row["loc"]))
            words = row["msg"].removeprefix("Value error, ")
            said.append(f"{where}: {words}, got {row['input']!r:.60}" if where else words)
    tag = next((row["input"].get("tag") for row in rows if len(row["loc"]) == 1
                and row["type"] == "missing" and isinstance(row["input"], dict)), None)
    return f"{exc.title}{f' {tag}' if tag else ''} {'; '.join(said)}"


def _import_error_hint(exc: BaseException) -> str | None:
    """Name the plan-source cause behind pydantic failures whose message hides it.

    The one that matters: a tuple-typed field handed a bare element instead of a 1-tuple.
    pydantic iterates the model looking for members, so **every field of that element**
    comes back as its own ``model_type`` error with an ``('a', 1)`` input value, and the
    actual cause — a single missing trailing comma — appears nowhere in the N-error wall of
    text. The editable dialect cannot catch it (it does not know field types), so the hint
    lands here, where the exception is.
    """
    errors = getattr(exc, "errors", None)
    if not callable(errors):
        return None
    try:
        rows = list(errors())
    except Exception:  # noqa: BLE001 - a hint is never worth raising over
        return None
    if len(rows) < 2 or any(r.get("type") != "model_type" for r in rows):
        return None
    locs = {r["loc"][0] for r in rows if len(r.get("loc", ())) >= 2}
    indices = {r["loc"][1] for r in rows if len(r.get("loc", ())) >= 2}
    if len(locs) != 1 or not all(isinstance(i, int) for i in indices):
        return None
    field = next(iter(locs))
    return (f"'{field}' is a tuple-typed field given one bare element — a 1-tuple needs its "
            f"trailing comma: {field}=(X(...),). The {len(rows)} errors above are its "
            f"fields, not {len(rows)} separate problems.")
