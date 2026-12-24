"""What ``haus serve`` tells the app about its own process, and ``POST /restart``.

A server embedded some other way (the test-suite) passes no :class:`ServeLaunch` and gets no
restart route, so it cannot replace itself.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from typehaus.server.engine_stamp import engine_stamp

_IMPORT_SECONDS = 120
_ERROR_LINES = 8

# Imports what this process imported, off disk. A module deleted since is not an error by
# itself: whatever still imports it is.
_IMPORT_SCRIPT = """
import importlib, importlib.util, json, sys
for name in json.load(sys.stdin):
    try:
        present = importlib.util.find_spec(name)
    except ModuleNotFoundError:
        present = None
    if present is not None:
        importlib.import_module(name)
"""


@dataclass
class ServeLaunch:
    url: str  # the page a person opens; under --dev that is Vite's, not this server's
    dev: bool
    ui_build_error: str | None = None
    request_restart: Callable[[], None] | None = None


def launch_fields(launch: ServeLaunch | None) -> dict[str, Any]:
    """The part of ``GET /project`` that is about the process rather than the house."""
    return {
        "pid": os.getpid(),
        "engine": engine_stamp(),
        "url": launch.url if launch else None,
        "dev": bool(launch and launch.dev),
        "ui_build_error": launch.ui_build_error if launch else None,
    }


def engine_import_error() -> str | None:
    """Why the engine on disk would not start, or ``None``."""
    modules = sorted(name for name in sys.modules if name.startswith("typehaus."))
    try:
        done = subprocess.run([sys.executable, "-P", "-c", _IMPORT_SCRIPT],
                              input=json.dumps(modules), capture_output=True, text=True,
                              timeout=_IMPORT_SECONDS)
    except subprocess.TimeoutExpired:
        return f"importing the engine took longer than {_IMPORT_SECONDS} s"
    if done.returncode == 0:
        return None
    # importlib's own frames say nothing about which engine line is wrong.
    lines = [line for line in done.stderr.strip().splitlines() if "<frozen " not in line]
    return "\n".join(lines[-_ERROR_LINES:]) or "the import failed"


def register_restart_route(app: Any, state: Any, launch: ServeLaunch | None) -> None:
    from fastapi.responses import JSONResponse
    from starlette.concurrency import run_in_threadpool

    if launch is None or launch.request_restart is None:
        return
    request_restart = launch.request_restart

    @app.post("/restart")
    async def post_restart() -> Any:
        error = await run_in_threadpool(engine_import_error)
        if error is not None:
            return JSONResponse({"error": error}, status_code=422)
        await run_in_threadpool(state._flush_writes)
        request_restart()
        return JSONResponse({"restarting": True}, status_code=202)
