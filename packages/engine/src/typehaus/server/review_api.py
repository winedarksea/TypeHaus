"""``/review/baseline`` and ``/review/changes`` — the review loop for out-of-browser edits.

The baseline is a file (``review/baseline.py``), so it survives restarts and is never
advanced by a save or reload; only ``POST`` moves it. Contract: ``docs/review-baseline-format.md``.
"""

from __future__ import annotations

import threading
from typing import Any

# POST waits this long for an in-flight check tier, so a mark records complete findings.
_CHECKS_WAIT_SECONDS = 180.0


class ReviewCache:
    """The live projection per server revision, and the changes per (baseline, revision)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.mark_lock = threading.Lock()  # one mark at a time (UI double-click, CLI + UI)
        self.compute_lock = threading.Lock()  # overlapping GETs share one changes compute
        self._projection: tuple[str, list[dict[str, Any]]] | None = None
        self._changes: tuple[tuple[str, str, bool], dict[str, Any]] | None = None

    def projection(self, revision: str, model: Any) -> list[dict[str, Any]]:
        from typehaus.review.projection import project_model

        with self._lock:
            if self._projection is not None and self._projection[0] == revision:
                return self._projection[1]
        elements = project_model(model)
        with self._lock:
            self._projection = (revision, elements)
        return elements

    def changes(self, key: tuple[str, str, bool]) -> dict[str, Any] | None:
        with self._lock:
            return self._changes[1] if self._changes and self._changes[0] == key else None

    def store_changes(self, key: tuple[str, str, bool], payload: dict[str, Any]) -> None:
        with self._lock:
            self._changes = (key, payload)


def _live(state: Any) -> tuple[Any, str, list[Any], bool]:
    with state._lock:
        return state.model, state.revision(), list(state.findings), state.checks_pending


def mark_baseline(state: Any, cache: ReviewCache, body: dict[str, Any]) -> dict[str, Any] | None:
    """Snapshot the live model as the baseline. Blocking; None when the model does not load."""
    from typehaus.review.baseline import identity, make_baseline, write_baseline
    from typehaus.review.identity import source_hash
    # _idle is set only after writeback AND reconcile, so the live model matches disk.
    state._idle.wait(_CHECKS_WAIT_SECONDS)
    state._checks_idle.wait(_CHECKS_WAIT_SECONDS)
    with cache.mark_lock:
        model, revision, findings, pending = _live(state)
        if model is None:
            return None
        # Hash the disk, as /review/changes does: a fast edit's writeback never refreshes
        # state.content_hash, so it would read as a source change right after marking.
        source = source_hash(state.house_dir)
        baseline = make_baseline(
            state.house_dir, model.plan.project.name or state.house_dir.name, source,
            cache.projection(revision, model), findings, findings_complete=not pending,
            label=body.get("label"), note=body.get("note"))
        write_baseline(state.house_dir, baseline)
    return identity(baseline)


def current_changes(state: Any, cache: ReviewCache) -> dict[str, Any] | None:
    """The changes JSON, or None with no baseline. Raises LookupError if the model is down."""
    from typehaus.review.baseline import read_baseline
    from typehaus.review.changes import compute_changes
    from typehaus.review.identity import source_hash
    from typehaus.server.engine_stamp import engine_stamp

    baseline = read_baseline(state.house_dir)
    if baseline is None:
        return None
    model, revision, findings, pending = _live(state)
    if model is None:
        raise LookupError("model does not load; fix it to compare against the baseline")
    key = (baseline["baseline_id"], revision, pending)
    payload = cache.changes(key)
    if payload is None:
        with cache.compute_lock:
            payload = cache.changes(key)
            if payload is None:
                payload = compute_changes(baseline, cache.projection(revision, model),
                                          findings, pending, source_hash(state.house_dir))
                cache.store_changes(key, payload)
    # Re-read per request: a fast edit's writeback lands after its revision is issued.
    current_source = source_hash(state.house_dir)
    return payload | {
        "current": payload["current"] | {"source_hash": current_source, "revision": revision,
                                         "engine_stale": engine_stamp()["stale"]},
        "source_changed": baseline["source_hash"] != current_source,
    }


def register_review_routes(app: Any, state: Any, bus: Any) -> None:
    """Register before the SPA catch-all (see ``register_documents_routes``)."""
    from fastapi.responses import JSONResponse
    from starlette.concurrency import run_in_threadpool

    from typehaus.review.baseline import (
        BaselineUnreadable,
        delete_baseline,
        identity,
        read_baseline,
    )
    from typehaus.review.identity import engine_fingerprint

    # Fingerprint the engine now, while it still names the code this process imported.
    threading.Thread(target=engine_fingerprint, name="haus-engine-fp", daemon=True).start()
    cache = ReviewCache()

    @app.get("/review/baseline")
    def get_review_baseline() -> Any:
        try:
            baseline = read_baseline(state.house_dir)
        except BaselineUnreadable as exc:
            return JSONResponse({"error": str(exc)}, status_code=409)
        return JSONResponse({"baseline": identity(baseline) if baseline else None})

    @app.post("/review/baseline")
    async def post_review_baseline(body: dict[str, Any] | None = None) -> Any:
        head = await run_in_threadpool(mark_baseline, state, cache, body or {})
        if head is None:
            return JSONResponse({"error": "model does not load; nothing to mark"},
                                status_code=503)
        await bus.broadcast({"type": "review-baseline", "baseline_id": head["baseline_id"]})
        return JSONResponse({"baseline": head})

    @app.delete("/review/baseline")
    async def delete_review_baseline() -> Any:
        deleted = delete_baseline(state.house_dir)
        await bus.broadcast({"type": "review-baseline", "baseline_id": None})
        return JSONResponse({"deleted": deleted})

    @app.get("/review/changes")
    async def get_review_changes() -> Any:
        try:
            payload = await run_in_threadpool(current_changes, state, cache)
        except BaselineUnreadable as exc:  # 409: the file is the conflict; delete and mark again
            return JSONResponse({"error": str(exc)}, status_code=409)
        except LookupError as exc:  # 503: the model is down; the baseline is fine
            return JSONResponse({"error": str(exc)}, status_code=503)
        return JSONResponse({"baseline": None} if payload is None else payload)
