"""Anything that stops a house from building becomes an ERROR finding the app can show.

``haus serve`` must outlive a broken house: an exception that escaped a rebuild used to end
the server at start, or the file watcher later, so fixing the file brought nothing back.
"""

from __future__ import annotations

import logging
import re
import traceback
from pathlib import Path

import typehaus
from typehaus.findings import Finding, Severity, SourceLoc
from typehaus.source.load_errors import house_location

log = logging.getLogger("typehaus.server")

# What a rebuild must survive. A plan or engine module may call ``sys.exit``; Ctrl-C still stops.
BUILD_ERRORS = (Exception, SystemExit)

_ENGINE_ROOT = Path(typehaus.__file__).resolve().parent
_TOML_LINE = re.compile(r"at line (\d+)")


def failure_finding(house_dir: Path, exc: BaseException, stage: str) -> Finding:
    """``stage`` reads as "<stage> failed"."""
    log.error("%s failed", stage, exc_info=exc)
    location = house_location(house_dir, exc)
    if location is None and _raised_in(exc, "load_preferences"):
        line = _TOML_LINE.search(str(exc))
        location = SourceLoc(file="preferences.toml", line=int(line.group(1)) if line else 1)
    return Finding(
        severity=Severity.ERROR,
        check_id="engine.build_failed",
        message=f"{stage} failed: {type(exc).__name__}: {exc}",
        source_loc=location,
        fix_hint=_engine_hint(exc) if location is None else None,
    )


def _raised_in(exc: BaseException, function: str) -> bool:
    return any(f.name == function for f in traceback.extract_tb(exc.__traceback__))


def _engine_hint(exc: BaseException) -> str:
    """No house file is to blame by name, so point at the engine line that raised."""
    frames = [f for f in traceback.extract_tb(exc.__traceback__)
              if Path(f.filename).is_relative_to(_ENGINE_ROOT)]
    where = (f"raised at typehaus/{Path(frames[-1].filename).relative_to(_ENGINE_ROOT).as_posix()}"
             f":{frames[-1].lineno}; " if frames else "")
    return f"{where}the full traceback is in the terminal running haus serve"
