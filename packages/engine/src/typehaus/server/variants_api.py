"""Which house a read is about (``?variants=a,b``), and the saved price of each variant.

The picks travel on each request, never as a server-wide setting, so one tab or agent cannot
switch another's house.
"""

from __future__ import annotations

import asyncio
import contextlib
import sys
from typing import Any

from typehaus.server.engine_stamp import engine_stamp
from typehaus.server.events import EventBus
from typehaus.server.state import ProjectState
from typehaus.server.variant_views import (
    VariantBuildError,
    VariantRequestError,
    VariantViews,
)

_ERROR_LINES = 4


class ClientGone(Exception):
    """The request was abandoned while it waited its turn to build."""


def house_dependency(state: ProjectState, views: VariantViews) -> Any:
    """A FastAPI dependency: the base ``state``, or the view the request's picks name."""
    from fastapi import Depends, Request
    from starlette.concurrency import run_in_threadpool

    gate = asyncio.Lock()

    async def house(request, variants: str = "") -> Any:
        if not variants.strip(", "):
            views.prune()
            return state
        combined = await run_in_threadpool(views.select, variants)
        view = views.kept(combined.key)
        if view is not None:
            return view
        async with gate:  # queued here, not in a worker thread, so a gone client costs nothing
            if await request.is_disconnected():
                raise ClientGone
            return await run_in_threadpool(views.get, combined)

    house.__annotations__["request"] = Request  # the ForwardRef trap in server/app.py
    return Depends(house)


def register_variant_errors(app: Any) -> None:
    from fastapi.responses import JSONResponse, Response

    async def refused(_request: Any, exc: Exception) -> Any:
        return JSONResponse({"error": str(exc)}, status_code=400)

    async def broken(_request: Any, exc: Exception) -> Any:
        return JSONResponse({"error": str(exc)}, status_code=422)

    async def gone(_request: Any, _exc: Exception) -> Any:
        return Response(status_code=499)

    app.add_exception_handler(VariantRequestError, refused)
    app.add_exception_handler(VariantBuildError, broken)
    app.add_exception_handler(ClientGone, gone)


class VariantPricing:
    """At most one ``haus variants costs`` run, in its own process so editing stays quick."""

    def __init__(self, state: ProjectState, bus: EventBus) -> None:
        self._state, self._bus = state, bus
        self._task: asyncio.Task[None] | None = None
        self._error: str | None = None
        self.running = False

    def payload(self) -> dict[str, Any]:
        from typehaus.diff.variant_costs import saved_results

        saved = saved_results(self._state.house_dir, engine_stamp()["source_mtime"])
        return {"running": self.running, "error": self._error, "results": saved}

    def start(self) -> None:
        if not self.running:
            self.running, self._error = True, None
            self._task = asyncio.create_task(self._run())

    async def _run(self) -> None:
        from starlette.concurrency import run_in_threadpool

        process = None
        try:
            await run_in_threadpool(self._state._flush_writes)
            process = await asyncio.create_subprocess_exec(
                sys.executable, "-P", "-m", "typehaus.cli.app", "variants", "costs",
                str(self._state.house_dir),
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
            out, _err = await process.communicate()
            if process.returncode:
                lines = out.decode(errors="replace").strip().splitlines()
                self._error = "\n".join(lines[-_ERROR_LINES:]) or "pricing the options failed"
        except OSError as exc:
            self._error = str(exc)
        finally:
            if process is not None and process.returncode is None:
                process.kill()
            self.running = False  # before the event, which clients answer with a GET
        await self._bus.broadcast({"type": "variant-costs"})

    async def stop(self) -> None:
        if self._task is not None and not self._task.done():
            self._task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._task


def register_variant_routes(app: Any, pricing: VariantPricing) -> None:
    from fastapi.responses import JSONResponse

    @app.get("/variants/costs")
    def get_variant_costs() -> Any:
        return JSONResponse(pricing.payload())

    @app.post("/variants/costs")
    async def post_variant_costs() -> Any:
        pricing.start()
        return JSONResponse({"running": True}, status_code=202)


def checks_event(view: Any) -> dict[str, Any]:
    return {"type": "checks", "variants": view.key, "revision": view.revision(),
            "baseRevision": view.base_revision, "ok": view.ok,
            "findings": view.findings_json(), "notRun": view.not_run}


__all__ = ["ClientGone", "VariantPricing", "checks_event", "house_dependency",
           "register_variant_errors", "register_variant_routes"]
