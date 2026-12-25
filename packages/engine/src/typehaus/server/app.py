"""FastAPI server — ``haus serve``.

Endpoints: ``GET /model``, ``GET /model.ifc``, ``GET /checks``, ``PATCH /plan``,
``POST /build|/undo|/redo``, ``WS /events``. ``watchfiles`` watches plan source so edits
by VSCode/Claude hot-reload the UI — the two-screen workflow is symmetric by design. Every
mutation flows through the :class:`ProjectCoordinator` (revision precondition + undo journal).
"""

from __future__ import annotations

import asyncio
import contextlib
import threading
from pathlib import Path
from typing import Any

from typehaus.server.documents_api import register_documents_routes
from typehaus.server.engineering_api import register_engineering_routes
from typehaus.server.events import EventBus
from typehaus.server.model_response import ModelResponse
from typehaus.server.restart_api import ServeLaunch, register_restart_route
from typehaus.server.review_api import register_review_routes
from typehaus.server.state import ProjectState
from typehaus.server.storeys_api import register_storeys_routes
from typehaus.server.watch import watch_house
from typehaus.source.coordinator import ExternalEdit, RevisionMismatch
from typehaus.source.ops import PatchOp
from typehaus.source.writeback import WritebackError


def create_app(house_dir: Path, ui_dist: Path | None = None, *,
               warm_payload: bool = False, launch: ServeLaunch | None = None) -> Any:
    """Build the FastAPI app.

    ``ui_dist`` — when given a built UI directory (``ui/dist`` holding ``index.html``) the
    compiled single-page app is served at ``/`` alongside the API, so a user on another
    machine runs one ``haus serve`` command and opens the app in a browser (V6). The API
    routes are registered first and always win; a trailing SPA catch-all serves real static
    files and falls back to ``index.html`` for client-side routes. Omit it (the default) to
    keep the historical API-only server used by the test-suite. ``launch`` is what ``haus
    serve`` knows about its own process; without it there is no ``POST /restart``.
    """
    from contextlib import asynccontextmanager

    from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
    from fastapi.responses import FileResponse, JSONResponse, Response

    state = ProjectState.open(house_dir)
    if warm_payload:  # the first GET /model is then a cache hit
        threading.Thread(target=state.model_json_bytes, name="haus-warm", daemon=True).start()
    model_response = ModelResponse()
    bus = EventBus()

    @asynccontextmanager
    async def lifespan(app: Any):  # watchfiles reloader lives for the server's lifetime
        loop = asyncio.get_running_loop()

        def _notify_diverged() -> None:
            async def _broadcast() -> None:
                await bus.broadcast({"type": "file-changed", "revision": state.revision(),
                                     "ok": state.ok, "origin": "writeback"})
            loop.call_soon_threadsafe(lambda: asyncio.create_task(_broadcast()))

        state._notify_diverged = _notify_diverged

        def _notify_checks() -> None:
            async def _broadcast() -> None:
                await bus.broadcast({"type": "checks", "revision": state.revision(),
                                     "ok": state.ok, "findings": state.findings_json(),
                                     "notRun": state.not_run})
            loop.call_soon_threadsafe(lambda: asyncio.create_task(_broadcast()))

        state._notify_checks = _notify_checks

        def _notify_writeback_failed(detail: str) -> None:
            async def _broadcast() -> None:
                await bus.broadcast({"type": "writeback-failed", "detail": detail,
                                     "revision": state.revision()})
            loop.call_soon_threadsafe(lambda: asyncio.create_task(_broadcast()))

        state._notify_writeback_failed = _notify_writeback_failed

        def _notify_saved(revision: str) -> None:
            async def _broadcast() -> None:
                await bus.broadcast({"type": "saved", "revision": revision})
            loop.call_soon_threadsafe(lambda: asyncio.create_task(_broadcast()))

        state._notify_saved = _notify_saved
        task = asyncio.create_task(watch_house(state, bus))
        try:
            yield
        finally:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
            # The background checks/writeback workers are daemon threads that outlive the
            # loop; unhook their notify callbacks so a job finishing after shutdown doesn't
            # call `loop.call_soon_threadsafe` on an already-closed loop.
            state._notify_diverged = None
            state._notify_checks = None
            state._notify_writeback_failed = None
            state._notify_saved = None

    app = FastAPI(title="Type:Haus serve", lifespan=lifespan)
    app.state.project = state
    app.state.bus = bus

    def get_model(request) -> Any:
        body, headers = model_response.body(
            state.model_json_bytes(), request.headers.get("accept-encoding", ""),
            request.client.host if request.client else None)
        return Response(body, media_type="application/json", headers=headers)

    # The deferred-import ForwardRef trap `events` below explains: bind the class itself.
    get_model.__annotations__["request"] = Request
    app.get("/model")(get_model)

    @app.get("/model/rebar")
    def get_model_rebar() -> Any:
        """Every laid-out bar (decision #75), fetched lazily — see server/model_json_rebar."""
        from typehaus.server.model_json_rebar import rebar_bars_json

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        return JSONResponse(rebar_bars_json(state.model, state.provenance))

    @app.get("/checks")
    def get_checks() -> Any:
        return JSONResponse({"findings": state.findings_json(), "notRun": state.not_run})

    @app.get("/details")
    def get_details() -> Any:
        from typehaus.emit.draw.details import detail_index

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        return JSONResponse({"details": detail_index(state.model)})

    @app.get("/bom")
    def get_bom() -> Any:
        """The bill of materials as ``bill_of_materials`` builds it, less its private row marks.

        Served raw rather than remapped: the browser used to keep a second, partial BOM
        implementation of its own (``ui/src/model/bom.ts``) that billed some families the
        engine did not and missed others, with nothing testing that the two agreed. This
        endpoint is what retires it — one implementation, one set of numbers.
        """
        from typehaus.takeoff.bom import bill_of_materials
        from typehaus.takeoff.solid_sections import exported

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        bom = bill_of_materials(state.model, preferences=state.preferences)
        return JSONResponse(exported(bom))

    @app.get("/costs")
    def get_costs() -> Any:
        """The cost-tracking payload: BOM join, price estimate, entries, extras, staleness.

        Re-read per request (prices.toml/costs.toml are hand-editable) and deliberately
        outside the PatchOp/undo journal — paying a bill is not a plan edit.
        """
        from typehaus.server.costs_api import CostsRequestError, build_costs_payload

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        try:
            return JSONResponse(build_costs_payload(state.model, state.house_dir))
        except CostsRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)

    @app.put("/costs")
    def put_costs(body: dict[str, Any]) -> Any:
        """Fold ``{"ops": [...]}`` over costs.toml, write it, return the fresh payload."""
        from typehaus.server.costs_api import (
            CostsRequestError,
            apply_costs_ops,
            build_costs_payload,
        )

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        try:
            apply_costs_ops(state.house_dir, body.get("ops"))
            return JSONResponse(build_costs_payload(state.model, state.house_dir))
        except CostsRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)

    @app.get("/tasks")
    def get_tasks() -> Any:
        """Work packages at (trade x storey) with their persisted status.

        Same shape and same rules as ``/costs``: re-read per request (tasks.toml is
        hand-editable) and outside the undo journal — closing out a package is not a plan
        edit. Task ids are stable GlobalIds, so a client may key on them across rebuilds.
        """
        from typehaus.server.tasks_api import TasksRequestError, build_tasks_payload

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        try:
            return JSONResponse(build_tasks_payload(state.model, state.house_dir))
        except TasksRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)

    @app.put("/tasks")
    def put_tasks(body: dict[str, Any]) -> Any:
        """Fold ``{"ops": [...]}`` over tasks.toml, write it, return the fresh payload."""
        from typehaus.server.tasks_api import (
            TasksRequestError,
            apply_task_ops,
            build_tasks_payload,
        )

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        from typehaus.server.schedule_api import (
            ScheduleConflict,
            ScheduleRequestError,
            apply_site_ops,
        )

        try:
            if any(str(op.get("op")) != "set_task" for op in (body.get("ops") or ())
                   if isinstance(op, dict)):
                apply_site_ops(state.house_dir, body, state.model)
            else:
                apply_task_ops(state.house_dir, body.get("ops"))
            return JSONResponse(build_tasks_payload(state.model, state.house_dir))
        except ScheduleConflict as exc:
            return JSONResponse({"error": str(exc)}
                                | build_tasks_payload(state.model, state.house_dir),
                                status_code=409)
        except (TasksRequestError, ScheduleRequestError) as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)

    @app.get("/schedule")
    def get_schedule() -> Any:
        """The build board: milestones, visits, readiness, handoff lists, proposals.

        Re-read per request like ``/tasks`` and ``/costs`` — ``tasks.toml`` and
        ``inspections.toml`` are hand-editable and a cached board would show yesterday's
        site beside today's plan.
        """
        from typehaus.server.schedule_api import (
            ScheduleRequestError,
            build_schedule_payload,
        )

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        try:
            return JSONResponse(build_schedule_payload(
                state.model, state.house_dir, state.findings, state.checks_pending,
                state.set_aside))
        except ScheduleRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)

    @app.get("/inspections")
    def get_inspections() -> Any:
        """Every inspection the profile requires, plus the house's own extras."""
        from typehaus.server.schedule_api import (
            ScheduleRequestError,
            build_inspections_payload,
        )

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        try:
            return JSONResponse(build_inspections_payload(
                state.model, state.house_dir, state.findings, state.checks_pending,
                state.set_aside))
        except ScheduleRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)

    @app.put("/inspections")
    def put_inspections(body: dict[str, Any]) -> Any:
        """Fold ``{"ops": [...]}`` through the one write path and return the fresh payload.

        ``if_revision`` is optional and, when sent, is the content hash the client's own
        ``GET`` echoed: a mismatch returns 409 **with the fresh payload**, so the client
        re-applies against what is actually on disk rather than overwriting it.
        """
        from typehaus.server.schedule_api import (
            ScheduleConflict,
            ScheduleRequestError,
            apply_site_ops,
            build_inspections_payload,
        )

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        fresh = lambda: build_inspections_payload(  # noqa: E731 - one expression, used twice
            state.model, state.house_dir, state.findings, state.checks_pending, state.set_aside)
        try:
            apply_site_ops(state.house_dir, body, state.model)
            return JSONResponse(fresh())
        except ScheduleConflict as exc:
            return JSONResponse({"error": str(exc)} | fresh(), status_code=409)
        except ScheduleRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)

    @app.put("/schedule")
    def put_schedule(body: dict[str, Any]) -> Any:
        """The visit half of the same vocabulary. Same ops, same rules, same conflict."""
        from typehaus.server.schedule_api import (
            ScheduleConflict,
            ScheduleRequestError,
            apply_site_ops,
            build_schedule_payload,
        )

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        fresh = lambda: build_schedule_payload(  # noqa: E731
            state.model, state.house_dir, state.findings, state.checks_pending, state.set_aside)
        try:
            apply_site_ops(state.house_dir, body, state.model)
            return JSONResponse(fresh())
        except ScheduleConflict as exc:
            return JSONResponse({"error": str(exc)} | fresh(), status_code=409)
        except ScheduleRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)

    @app.get("/detail")
    def get_detail(key: str) -> Any:  # key carries '|'/':' — a query param, not a path seg
        from typehaus.emit.draw.details import detail_payload

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        payload = detail_payload(state.model, key)
        if payload is None:
            return JSONResponse({"error": f"no detail {key!r}"}, status_code=404)
        return JSONResponse(payload)

    @app.post("/detail/notes")
    def append_detail_note(body: dict[str, Any]) -> Any:
        """Append a construction note to the detail's ``Transition.notes`` markdown.

        Markdown notes are house-authored prose, not plan elements, so the ``# haus:
        editable`` dialect guard does not apply. The write is gated instead by
        provenance: the target is the file the detail's own Transition references —
        never a client-supplied path — and must still resolve under the house's
        ``notes/`` directory (same sandbox philosophy as ``/underlay``).
        """
        from typehaus.emit.draw.details import derive_detail_slices

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        key = body.get("key")
        # Collapse all whitespace (incl. newlines) so a note cannot smuggle in extra
        # markdown structure — one note, one bullet.
        text = " ".join(str(body.get("text", "")).split())
        if not key or not text:
            return JSONResponse({"error": "key and text are required"}, status_code=400)
        derived = next((d for d in derive_detail_slices(state.model) if d.key == key), None)
        tr = derived.transition if derived is not None else None
        rel = getattr(tr, "notes", None) if tr is not None else None
        if not rel:
            return JSONResponse({"error": f"detail {key!r} has no notes file"},
                                status_code=404)
        notes_root = (state.house_dir / "notes").resolve()
        target = (state.house_dir / rel).resolve()
        if notes_root not in target.parents or target.suffix != ".md":
            return JSONResponse({"error": "notes path escapes the house notes directory"},
                                status_code=403)
        existing = target.read_text(encoding="utf-8") if target.exists() else ""
        sep = "" if not existing or existing.endswith("\n") else "\n"
        target.write_text(f"{existing}{sep}- {text}\n", encoding="utf-8")
        return JSONResponse({"ok": True,
                             "notes_markdown": target.read_text(encoding="utf-8")})

    @app.get("/model.ifc")
    def get_ifc() -> Any:
        out = state.house_dir / "out" / "model.ifc"
        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        try:
            from typehaus.emit.ifc import emit_ifc

            emit_ifc(state.model, out, lod="core")
        except RuntimeError as exc:  # ifcopenshell absent
            return JSONResponse({"error": str(exc)}, status_code=503)
        return FileResponse(out, media_type="application/x-step")

    @app.patch("/plan")
    async def patch_plan(body: dict[str, Any]) -> Any:
        try:
            ops = [PatchOp.from_json(o) for o in body.get("ops", [])]
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        try:
            result = await _offload(state.apply_edit, ops, body.get("revision"))
        except RevisionMismatch as exc:
            return JSONResponse({"error": str(exc)}, status_code=409)
        except (WritebackError, ExternalEdit) as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        await bus.broadcast({"type": "patched", "revision": result.revision,
                             "minted": result.minted_uids,
                             "undo": result.undo_depth, "redo": result.redo_depth})
        return JSONResponse({"revision": result.revision, "minted": result.minted_uids,
                             "undo": result.undo_depth, "redo": result.redo_depth})

    @app.post("/preview")
    def post_preview(body: dict[str, Any]) -> Any:
        """→ Phase 4: a live drag preview. Read-only reduced-resolve geometry for ``ops``
        against the current plan — no revision bump, no writeback, no checks. The client
        polls this while the mouse is down and commits with the real PATCH /plan on mouseup.

        ``"rehearse": true`` additionally pre-checks writeback routing (422 when the ops could
        never be written back). Clients send it on a gesture's *first* preview only — it
        re-reads every editable file, so it is too heavy for per-move frames."""
        try:
            ops = [PatchOp.from_json(o) for o in body.get("ops", [])]
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        if body.get("rehearse"):
            try:
                state.rehearse(ops)
            except (WritebackError, ExternalEdit) as exc:
                return JSONResponse({"error": str(exc)}, status_code=422)
        preview = state.preview(ops)
        if preview is None:
            return JSONResponse({"error": "ops cannot be previewed in memory"}, status_code=422)
        return JSONResponse(preview)

    @app.post("/macro/preview")
    def post_macro_preview(body: dict[str, Any]) -> Any:
        """→ Phase 4: the macro-request form of ``/preview`` — builds the same ops
        ``/macro`` would (e.g. move_nodes' dx/dy → per-node PatchOps) but only previews them,
        so a client dragging a node can reuse the macro request shape it already sends on
        mouseup instead of hand-building dialect PatchOps for a live overlay.

        Honours the same ``"rehearse": true`` writeback pre-check as ``/preview``."""
        from typehaus.server.macros_api import MacroRequestError, build_macro_ops

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        try:
            result = build_macro_ops(state.model.plan, body, model=state.model)
        except MacroRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        if body.get("rehearse"):
            try:
                state.rehearse(result.ops)
            except (WritebackError, ExternalEdit) as exc:
                return JSONResponse({"error": str(exc)}, status_code=422)
        preview = state.preview(result.ops)
        if preview is None:
            return JSONResponse({"error": "macro ops cannot be previewed in memory"},
                                status_code=422)
        # The impacts ride along so a destructive macro can be *shown* before it is run:
        # ``delete_wall`` reports what it is about to leave dangling rather than refusing,
        # and the editor asks before committing. Geometry-only callers ignore the key.
        return JSONResponse({**preview,
                             "impacts": [impact.to_json() for impact in result.impacts],
                             "deleted": list(result.deleted_tags)})

    @app.post("/macro")
    async def post_macro(body: dict[str, Any]) -> Any:
        from typehaus.server.macros_api import MacroRequestError

        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        # Off the event loop: a resolve here would otherwise freeze every other request and
        # the WS broadcast for its whole duration.
        try:
            result, patch = await _offload(state.apply_macro, body)
        except MacroRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        except RevisionMismatch as exc:
            return JSONResponse({"error": str(exc)}, status_code=409)
        except (WritebackError, ExternalEdit) as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        await bus.broadcast({"type": "patched", "revision": patch.revision,
                             "minted": patch.minted_uids,
                             "undo": patch.undo_depth, "redo": patch.redo_depth})
        return JSONResponse({
            "revision": patch.revision, "minted": patch.minted_uids,
            "undo": patch.undo_depth, "redo": patch.redo_depth,
            "remap": {"renamed": result.remap.renamed,
                      "deleted": sorted(result.remap.deleted),
                      "rehost": result.remap.rehost},
            "deleted": list(result.deleted_tags),
            "warnings": list(result.warnings),
            "impacts": [impact.to_json() for impact in result.impacts],
        })

    # Revision the glb sitting in out/model.glb was emitted from, so a repeat request for an
    # unchanged model serves the file instead of re-running the whole emitter. Same key GET
    # /model caches on (``ProjectState._payload``); kept here rather than on ProjectState
    # because the artifact lives on disk, not in the payload the state object serializes.
    emitted_glb_revision: str | None = None

    @app.get("/model.glb")
    def get_glb() -> Any:
        nonlocal emitted_glb_revision
        out = state.house_dir / "out" / "model.glb"
        if state.model is None:
            return JSONResponse({"error": "model does not resolve"}, status_code=409)
        from typehaus.emit.gltf import emit_glb

        revision = state.revision()
        # is_file() as well as the revision: `haus build` and hand-cleaning out/ both remove
        # the artifact without touching the revision.
        if emitted_glb_revision != revision or not out.is_file():
            emit_glb(state.model, out)
            emitted_glb_revision = revision
        return FileResponse(out, media_type="model/gltf-binary")

    @app.get("/underlay/{asset_path:path}")
    def get_underlay(asset_path: str) -> Any:
        """Serve only configured project-reference files, never arbitrary local paths."""
        candidate = (state.house_dir / asset_path).resolve()
        configured = {item.path for item in state.preferences.underlays}
        if (asset_path not in configured
                or _reference_root(state.house_dir) not in candidate.parents):
            return JSONResponse({"error": "not an underlay this project configures"},
                                status_code=403)
        if not candidate.is_file():
            return JSONResponse({"error": "underlay file not found"}, status_code=404)
        return FileResponse(candidate)

    @app.get("/asset/{asset_path:path}")
    def get_placeable_asset(asset_path: str) -> Any:
        """Serve only project-local imported visual assets, never arbitrary house files."""
        roots = ((state.house_dir / "assets" / "placeables").resolve(),
                 (state.house_dir / "furniture" / "meshes").resolve())
        candidate = (state.house_dir / asset_path).resolve()
        if not any(root in candidate.parents for root in roots) or not candidate.is_file():
            return JSONResponse({"error": "asset not found"}, status_code=404)
        return FileResponse(candidate)

    @app.put("/underlays/calibrate")
    async def calibrate_underlay(body: dict[str, Any]) -> Any:
        """Persist a view-only underlay transform without touching authored plan geometry."""
        try:
            _write_underlay_calibration(state.house_dir / "preferences.toml", body)
        except (KeyError, TypeError, ValueError) as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        await _offload(state.rebuild)
        await bus.broadcast({"type": "file-changed", "revision": state.revision(),
                             "ok": state.ok, "origin": "request"})
        return JSONResponse({"ok": state.ok})

    @app.post("/build")
    async def post_build() -> Any:
        await _offload(state.rebuild)
        await bus.broadcast({"type": "build", "revision": state.revision()})
        return JSONResponse({"ok": state.ok, "revision": state.revision()})

    @app.post("/undo")
    async def post_undo() -> Any:
        return await _history(state, bus, undo=True)

    @app.post("/redo")
    async def post_redo() -> Any:
        return await _history(state, bus, undo=False)

    async def events(ws) -> None:
        await bus.connect(ws)
        try:
            while True:
                await ws.receive_text()  # keep-alive; server is push-only
        except WebSocketDisconnect:
            bus.disconnect(ws)

    # `from __future__ import annotations` stores the parameter annotation as the *string*
    # "WebSocket", and FastAPI resolves it against this module's globals — where the deferred
    # `fastapi` import above is invisible. Recent FastAPI leaves such a name as an unresolved
    # ForwardRef instead of raising, so an annotated `ws: WebSocket` silently degrades into a
    # required `ws` query parameter and every handshake is closed unaccepted (uvicorn: 403).
    # Binding the class object itself keeps the deferred import and the endpoint contract.
    events.__annotations__["ws"] = WebSocket
    app.websocket("/events")(events)

    # The contractor reference — `/sheets`, `/notes` — lives in its own module: read-only,
    # sharing nothing with the editing loop, and this file is at its size limit.
    register_documents_routes(app, state)
    register_engineering_routes(app, state)
    register_storeys_routes(app, state, bus, launch)
    register_restart_route(app, state, launch)
    register_review_routes(app, state, bus)

    # V6 — serve the compiled SPA (must be registered LAST so every API route above wins the
    # match; this GET catch-all only fires for paths no API route claimed).
    if ui_dist is not None:
        _mount_spa(app, ui_dist)
    elif launch is not None and launch.ui_build_error:
        _mount_build_error(app, launch.ui_build_error)

    return app


def _mount_build_error(app: Any, output: str) -> None:
    """No editor to serve at all: say why at the address the user was given."""
    from html import escape

    from fastapi.responses import HTMLResponse

    @app.get("/")
    def ui_build_error() -> Any:
        return HTMLResponse(
            "<!doctype html><meta charset=utf-8><title>Type:Haus: the editor did not build"
            "</title><h1>The editor did not build</h1><p>The engine is running. Fix this, then "
            f"run <code>haus serve</code> again.</p><pre>{escape(output)}</pre>",
            status_code=503)


def _mount_spa(app: Any, ui_dist: Path) -> None:
    """Serve the compiled UI at ``/`` with a single-page-app fallback (V6).

    Real files under ``ui_dist`` (``index.html``, hashed ``assets/*``, the PWA tarballs, the
    service worker) are returned directly; an extensionless GET path falls back to
    ``index.html`` so client-side routes deep-link. A missing FILE (``assets/*`` or a dotted
    name) 404s: answering a stale chunk with 200 + HTML let the service worker cache the page
    under the chunk's URL. Paths that escape ``ui_dist`` (``..`` traversal) 404.
    """
    from fastapi.responses import FileResponse, JSONResponse

    root = ui_dist.resolve()
    index = root / "index.html"

    @app.get("/{full_path:path}")
    def spa(full_path: str) -> Any:
        if full_path:
            candidate = (root / full_path).resolve()
            if candidate.is_file() and (candidate == root or root in candidate.parents):
                return FileResponse(candidate)
            if full_path.startswith("assets/") or "." in full_path.rsplit("/", 1)[-1]:
                return JSONResponse({"error": f"not found: {full_path}"}, status_code=404)
        if index.is_file():
            # Revalidated every time, so an open tab's next navigation gets current chunk names.
            return FileResponse(index, media_type="text/html",
                                headers={"Cache-Control": "no-cache"})
        return JSONResponse(
            {"error": "UI not built — run `npm run build` in ui/ to produce ui/dist"},
            status_code=404,
        )


def _reference_root(house_dir: Path) -> Path:
    """A checkout may keep reference drawings beside ``houses/``; standalone houses stay local."""
    return house_dir.parent.parent if house_dir.parent.name == "houses" else house_dir


def _write_underlay_calibration(preferences_path: Path, body: dict[str, Any]) -> None:
    """Replace one repeated TOML underlay table while preserving unrelated preferences.

    Underlays are a deliberately small, schema-owned TOML surface.  Rewriting just the matched
    table avoids introducing a general-purpose TOML formatter into the source-writeback path.
    """
    path = str(body["path"])
    storey = str(body["storey"])
    numeric_keys = ("origin_x_m", "origin_y_m", "width_m", "height_m", "rotation_deg", "opacity")
    values = {key: float(body[key]) for key in numeric_keys}
    if values["width_m"] <= 0 or values["height_m"] <= 0 or not 0 < values["opacity"] <= 1:
        raise ValueError("underlay width/height must be positive and opacity must be in (0, 1]")
    lines = preferences_path.read_text().splitlines(keepends=True)
    starts = [index for index, line in enumerate(lines) if line.strip() == "[[underlay]]"]
    for start in starts:
        end = next((index for index in range(start + 1, len(lines))
                    if lines[index].lstrip().startswith("[")), len(lines))
        fields = {}
        for line in lines[start + 1:end]:
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            fields[key.strip()] = value.strip().strip('"')
        if fields.get("path") != path or fields.get("storey") != storey:
            continue
        replacement = ["[[underlay]]\n", f'path = "{path}"\n', f'storey = "{storey}"\n']
        replacement.extend(f"{key} = {values[key]:.8g}\n" for key in numeric_keys)
        lines[start:end] = replacement
        preferences_path.write_text("".join(lines))
        return
    raise ValueError(f"configured underlay not found for {storey}: {path}")


async def _history(state: ProjectState, bus: EventBus, undo: bool) -> Any:
    from fastapi.responses import JSONResponse

    try:
        result = await _offload(state.history, undo)
    except RuntimeError as exc:
        return JSONResponse({"error": str(exc)}, status_code=409)
    await bus.broadcast({"type": "undo" if undo else "redo", "revision": result.revision,
                         "undo": result.undo_depth, "redo": result.redo_depth})
    return JSONResponse({"revision": result.revision,
                         "undo": result.undo_depth, "redo": result.redo_depth})


async def _offload(fn: Any, *args: Any) -> Any:
    """Run a blocking resolve/load off the event loop (deferred import: the `serve` extra)."""
    from starlette.concurrency import run_in_threadpool

    return await run_in_threadpool(fn, *args)
