"""Server session state — one resolved project + its mutation coordinator.

Holds the loaded plan, the resolved model, and the :class:`ProjectCoordinator` that owns
write safety + the undo journal.

Two mutation paths (→ responsiveness plan, Phase 2b):

* **Fast path** (``apply_edit`` when the ops apply cleanly in memory): apply ops to the
  in-memory :class:`PlanModel`, resolve, and return immediately — no disk, no re-import,
  no full source re-scan. The libcst source writeback is queued on a background worker and
  reconciled against a fresh source load afterwards (source stays the ground truth; the
  in-memory model is a cache of it, guarded by the ``test_inmemory_equivalence`` gate).
* **Slow path** (ops that can't be applied in memory, or a load failure): the classic
  writeback-then-``rebuild`` from source.

The client-facing *revision* is a monotonic token, so the push need not wait for the write to
land. The content hash is used only to detect *external* edits in the watcher.
"""

from __future__ import annotations

import contextlib
import dataclasses
import json
import logging
import queue
import threading
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from typehaus.edit.remap import MutationResult
from typehaus.findings import Finding, Severity
from typehaus.model.plan import PlanModel
from typehaus.preferences import Preferences, load_preferences
from typehaus.resolve import resolve, resolve_preview
from typehaus.resolve.model import ResolvedModel
from typehaus.server.build_failure import BUILD_ERRORS, failure_finding
from typehaus.server.model_json import load_variant_catalog, model_to_dict, preview_to_dict
from typehaus.server.model_payload import PayloadCache
from typehaus.server.state_helpers import (
    EditResult,
    Superseded,
    checks_held,
    checks_pause,
    debug_delay,
    plan_dump,
)
from typehaus.source import load_plan
from typehaus.source.coordinator import ProjectCoordinator
from typehaus.source.inmemory import InMemoryApplyError, apply_ops_to_plan, can_apply_in_memory
from typehaus.source.ops import PatchOp
from typehaus.source.provenance import Provenance

log = logging.getLogger("typehaus.server")


@dataclass
class ProjectState:
    house_dir: Path
    coordinator: ProjectCoordinator
    model: ResolvedModel | None = None
    plan: PlanModel | None = None
    provenance: Provenance = field(default_factory=Provenance)
    findings: list[Finding] = field(default_factory=list)
    set_aside: list[Finding] = field(default_factory=list)  # what [checks] suppress took out
    not_run: list[str] = field(default_factory=list)  # one line per book the place lacks
    left_out: tuple[tuple[str, str], ...] = ()  # the same as (check id, book), for readiness
    # Load-time findings from the last source load, for the fast path.
    _load_findings: list[Finding] = field(default_factory=list)
    _resolve_findings: list[Finding] = field(default_factory=list)
    ok: bool = False
    checks_pending: bool = False  # `findings`/`ok` hold only the resolver's while True
    _checks_crashed: bool = False
    # As of the last rebuild or edit, so a bad save never breaks a GET /model.
    preferences: Preferences = field(default_factory=Preferences)
    # Per-stage rebuild timings in milliseconds (Phase 0). Surfaced via model_json()["perf"].
    timings: dict[str, float] = field(default_factory=dict)
    # Hash of the house's on-disk plan source as of the last `rebuild()` — unlike `_revision`
    # (a fresh uuid per process start), this is stable across restarts as long as the source is
    # unchanged, so it is what `npm run shots` compares against a committed baseline.
    content_hash: str = ""
    # Client-facing monotonic revision token (Phase 2b): decoupled from the source content
    # hash so a fast push need not wait for the source writeback to land.
    _revision: str = field(default_factory=lambda: uuid.uuid4().hex[:16])
    # Optimistic undo/redo depths shown in the UI. Each fast edit adds one undo entry; the
    # authoritative journal is built by the background writeback and reconciled if it drifts.
    # Revisions that differ from ``_revision`` only in serialized provenance, not in plan:
    # a commit precondition naming one is still current. Cleared by any real plan change.
    _revision_aliases: set[str] = field(default_factory=set)
    _undo_depth: int = 0
    _redo_depth: int = 0
    _payload: PayloadCache = field(default_factory=PayloadCache)  # keyed on the revision
    _lock: threading.RLock = field(default_factory=threading.RLock)
    # Background source-writeback worker (lazily started): a single thread applies queued
    # writebacks in order, so disk source is a faithful, serialized replay of the fast edits.
    _write_q: queue.Queue[list[PatchOp] | None] = field(default_factory=queue.Queue)
    _worker: threading.Thread | None = None
    _idle: threading.Event = field(default_factory=threading.Event)
    # Tags added by a queued writeback not yet on disk: routing can't find them in source, so
    # an edit to one rides the add's own routing (it lands in the same file, in order).
    _unwritten_adds: set[str] = field(default_factory=set)
    # Its own lock: the worker must never wait on `_lock`, which `_flush_writes` callers hold.
    _adds_lock: threading.Lock = field(default_factory=threading.Lock)
    # Optional callback (app-provided) to notify clients when reconciliation adopts source
    # truth after a divergence — scheduled thread-safely onto the server event loop.
    _notify_diverged: Callable[[], None] | None = None
    # Optional callback (app-provided) reporting a *failed* async source writeback, whose
    # edit the following reconcile silently reverts. Takes the failure detail.
    _notify_writeback_failed: Callable[[str], None] | None = None
    # Optional callback (app-provided) fired once the source writeback has landed: the
    # queue drained and reconciled, or a slow-path apply rebuilt. Takes the revision.
    _notify_saved: Callable[[str], None] | None = None
    # Background checks worker (Phase 3): a single-slot request coalesces to the latest
    # resolve, so an edit landing mid-check supersedes the in-flight check job's result.
    _checks_cv: threading.Condition = field(default_factory=threading.Condition)
    _checks_request: tuple[str, PlanModel, ResolvedModel, list[Finding]] | None = None
    _checks_worker: threading.Thread | None = None
    _checks_idle: threading.Event = field(default_factory=threading.Event)
    checks_gate: threading.Event = field(default_factory=threading.Event)  # clear: checks wait
    # Set by the app: tells clients the checks landed.
    _notify_checks: Callable[[], None] | None = None

    @classmethod
    def open(cls, house_dir: Path) -> ProjectState:
        house_dir = house_dir.resolve()
        state = cls(house_dir=house_dir, coordinator=ProjectCoordinator(house_dir))
        state._idle.set()
        state._checks_idle.set()
        state.checks_gate.set()
        state.rebuild()
        return state

    # --- revision -----------------------------------------------------------
    def revision(self) -> str:
        return self._revision

    def _bump_revision(self) -> None:
        self._revision = uuid.uuid4().hex[:16]
        self._revision_aliases.clear()
        self._payload.invalidate()

    # --- full rebuild from source (open, undo/redo, watcher, build) ----------
    def rebuild(self) -> None:
        """Reload plan source, re-resolve, and refresh findings (the shared rebuild path)."""
        with self._lock, checks_held(self.checks_gate):
            self.timings = timings = {}
            findings: list[Finding] = []
            stage = "loading the plan"
            try:
                t0 = time.perf_counter()
                result = load_plan(self.house_dir)
                timings["load_plan"] = (time.perf_counter() - t0) * 1000.0
                timings.update({f"load_plan.{k}": v for k, v in result.timings.items()})
                self.content_hash = result.content_hash
                self.provenance = result.provenance
                findings = list(result.findings)
                if result.plan is None:
                    return self._set_broken(findings)
                stage = "reading preferences.toml"
                self.preferences = load_preferences(self.house_dir)
                stage = "resolving the plan"
                self._resolve_and_check(result.plan, timings, findings)
            except BUILD_ERRORS as exc:
                self._set_broken([*findings, failure_finding(self.house_dir, exc, stage)])

    def _set_broken(self, findings: list[Finding]) -> None:
        """No model: ``GET /model`` serves the findings alone until a rebuild succeeds."""
        self.model = self.plan = None
        self.findings = self._load_findings = findings
        self.ok = self.checks_pending = False
        self._bump_revision()

    @property
    def broken(self) -> bool:
        """True while any house file might hold the fix, so the watcher listens to them all."""
        return self.model is None or self._checks_crashed

    def _resolve_and_check(
        self, plan: PlanModel, timings: dict[str, float], base_findings: list[Finding]
    ) -> None:
        """Resolve ``plan`` synchronously and queue the (slower, tiered) checks to run on a
        background thread (→ Phase 3): the interactive path never waits on `run_from_model`.

        ``base_findings`` are the load-time (loader/dialect) findings this resolve sits on
        top of; they are carried through the whole pipeline so an ERROR like
        ``loader.uneditable_movable_element`` reaches ``GET /model`` instead of being
        overwritten here.

        Until the check job lands ``ok``/``findings`` are load+resolve alone."""
        t0 = time.perf_counter()
        with checks_held(self.checks_gate):
            model, rfindings = resolve(plan)
        timings["resolve"] = (time.perf_counter() - t0) * 1000.0
        timings.update({f"resolve.{k}": v for k, v in model.timings.items()})
        self._load_findings = list(base_findings)
        combined = base_findings + list(rfindings)
        self._resolve_findings = combined
        self.model = model
        self.plan = plan
        self.findings = combined
        self.ok = not any(f.severity is Severity.ERROR for f in combined)
        self.timings = timings
        self.checks_pending = True
        self._checks_crashed = False
        self._bump_revision()
        self._queue_checks(self._revision, plan, model, combined)

    # --- background checks worker (Phase 3) ---------------------------------
    def _queue_checks(
        self, revision: str, plan: PlanModel, model: ResolvedModel, rfindings: list[Finding]
    ) -> None:
        """Replace any pending check job: only the latest resolve matters."""
        with self._checks_cv:
            self._checks_request = (revision, plan, model, rfindings)
            self._checks_idle.clear()
            self._checks_cv.notify()
        if self._checks_worker is None:
            self._checks_worker = threading.Thread(
                target=self._checks_loop, name="haus-checks", daemon=True
            )
            self._checks_worker.start()

    def _checks_loop(self) -> None:
        from typehaus.checks import run_from_model

        while True:
            with self._checks_cv:
                while self._checks_request is None:
                    self._checks_cv.wait()
                revision, plan, model, rfindings = self._checks_request
                self._checks_request = None
            t0 = time.perf_counter()
            crashed, not_run, left_out = False, [], ()
            pause = checks_pause(self.checks_gate, lambda: self._checks_request is not None)
            try:
                report = run_from_model(model, rfindings, self.house_dir, pause=pause)
                findings, ok, set_aside = report.findings, report.ok, report.suppressed
                not_run, left_out = report.not_run_lines(), report.not_run
            except Superseded:
                continue  # the queued job answers instead
            except BUILD_ERRORS as exc:
                crashed, ok, set_aside = True, False, []
                findings = [*rfindings, failure_finding(self.house_dir, exc, "running the checks")]
            elapsed = (time.perf_counter() - t0) * 1000.0
            with self._lock:
                stale = revision != self._revision and revision not in self._revision_aliases
                if not stale:
                    self.findings, self.ok, self.set_aside = findings, ok, set_aside
                    self._checks_crashed, self.not_run, self.left_out = crashed, not_run, left_out
                    self.timings["run_checks"] = elapsed
                    self.checks_pending = False
                    self._payload.with_findings(revision, self.findings, self.ok, {
                        "perf": {**self.timings, **self._payload.timings},
                        "checksPending": False, "notRun": self.not_run})
            with self._checks_cv:
                if self._checks_request is None:
                    self._checks_idle.set()
            if not stale and self._notify_checks is not None:
                self._notify_checks()

    def _flush_checks(self) -> None:
        """Block until the queued check-tier job has landed (used by tests / before /checks)."""
        self._checks_idle.wait()

    # --- unified mutation entry ---------------------------------------------
    def apply_macro(self, body: dict[str, Any]) -> tuple[MutationResult, EditResult]:
        """Build a macro's ops against the live model and apply them under one lock hold, so
        the ops are built from exactly the plan they apply to. Blocking: call it off the
        event loop. Raises MacroRequestError plus everything :meth:`apply_edit` raises."""
        from typehaus.server.macros_api import MacroRequestError, build_macro_ops

        debug_delay()
        with self._lock:
            if self.model is None:
                raise MacroRequestError("model does not resolve")
            result = build_macro_ops(self.model.plan, body, model=self.model)
            return result, self.apply_edit(result.ops, body.get("revision"))

    def apply_edit(
        self, ops: list[PatchOp], expected_revision: str | None
    ) -> EditResult:
        """Apply ``ops`` (from PATCH /plan or a macro). Fast path when the ops apply cleanly
        in memory; otherwise the classic writeback-then-rebuild. Raises RevisionMismatch on a
        stale precondition, WritebackError/ExternalEdit on a bad op."""
        from typehaus.source.coordinator import RevisionMismatch

        with self._lock:
            if (expected_revision is not None and expected_revision != self._revision
                    and expected_revision not in self._revision_aliases):
                raise RevisionMismatch(
                    f"revision {expected_revision} != {self._revision}; reload and retry"
                )
            # Rehearse routing first: an op targeting a non-`# haus: editable` file can be
            # applied in memory but never written back, so without this the edit would 200,
            # render, and then silently snap back when the async writeback failed.
            with self._adds_lock:
                unwritten = set(self._unwritten_adds)
            self.coordinator.can_route(
                [op for op in ops if op.op == "add" or op.tag not in unwritten])
            if self.plan is not None and can_apply_in_memory(self.plan, ops):
                try:
                    return self._apply_fast(ops)
                except InMemoryApplyError as exc:
                    log.warning("fast apply failed (%s); falling back to source path", exc)
            return self._apply_slow(ops)

    def _apply_fast(self, ops: list[PatchOp]) -> EditResult:
        assert self.plan is not None
        new_plan, minted = apply_ops_to_plan(self.plan, ops)
        # Pin minted uids into the ops so the queued source writeback uses identical identity.
        pinned: list[PatchOp] = []
        for op in ops:
            if op.op == "add" and op.tag in minted and "uid" not in op.fields:
                pinned.append(dataclasses.replace(op, fields={**op.fields, "uid": minted[op.tag]}))
            else:
                pinned.append(op)
        timings: dict[str, float] = {}
        with contextlib.suppress(Exception):  # a bad file keeps the last good preferences;
            self.preferences = load_preferences(self.house_dir)  # the checks report it
        # The fast path doesn't reload source, so load-time findings still hold: carry the
        # prior ones forward rather than zeroing them (they'd reappear on the next rebuild).
        self._resolve_and_check(new_plan, timings, list(self._load_findings))  # bumps _revision
        self._undo_depth += 1
        self._redo_depth = 0
        self._enqueue_writeback(pinned)
        return EditResult(self._revision, minted, self._undo_depth, self._redo_depth, fast=True)

    def _apply_slow(self, ops: list[PatchOp]) -> EditResult:
        self._flush_writes()
        result = self.coordinator.apply_patch(ops, None)
        self.rebuild()
        self._undo_depth, self._redo_depth = result.undo_depth, result.redo_depth
        self._saved()
        return EditResult(self._revision, result.minted_uids,
                          self._undo_depth, self._redo_depth, fast=False)

    def _saved(self) -> None:
        if self._notify_saved is not None:
            self._notify_saved(self._revision)

    def rehearse(self, ops: list[PatchOp]) -> None:
        """Ask *before* the gesture whether ``ops`` could ever be written back, raising the
        same WritebackError/ExternalEdit :meth:`apply_edit` would raise at commit.

        This is the pre-emption half of the editable-writeback contract: apply_edit already
        fails synchronously (422) so an edit never silently snaps back, but by then the user
        has dragged an element across the canvas for nothing. A client calls this once at
        drag-*start* to refuse the gesture up front. It re-reads every editable file, so it is
        far too heavy to call per move — hence "once per gesture", not per preview frame."""
        self.coordinator.can_route(ops)

    # --- live drag preview (→ Phase 4) --------------------------------------
    def preview(self, ops: list[PatchOp]) -> dict[str, Any] | None:
        """A read-only, reduced-resolve preview of ``ops`` against the current plan: no
        revision bump, no writeback, no checks, no undo entry. Returns ``None`` if ``ops``
        can't be applied in memory (caller keeps showing the last-good preview/committed
        geometry). Safe to call at drag-move frequency — resolve_preview skips the pipeline's
        costlier stages a ghost overlay never renders (framing/floors/stacking/conditions)."""
        with self._lock:
            if self.plan is None or not can_apply_in_memory(self.plan, ops):
                return None
            try:
                new_plan, _minted = apply_ops_to_plan(self.plan, ops)
            except InMemoryApplyError:
                return None
        model = resolve_preview(new_plan)
        return preview_to_dict(model)

    # --- undo / redo (flush pending writes, then classic source replay) ------
    def history(self, undo: bool) -> EditResult:
        with self._lock:
            self._flush_writes()
            result = self.coordinator.undo() if undo else self.coordinator.redo()
            self.rebuild()
            self._undo_depth, self._redo_depth = result.undo_depth, result.redo_depth
            self._saved()
            return EditResult(self._revision, {}, self._undo_depth, self._redo_depth, fast=False)

    # --- background writeback worker ----------------------------------------
    def _ensure_worker(self) -> None:
        if self._worker is None:
            self._worker = threading.Thread(
                target=self._writeback_loop, name="haus-writeback", daemon=True
            )
            self._worker.start()

    def _enqueue_writeback(self, ops: list[PatchOp]) -> None:
        self._ensure_worker()
        self._idle.clear()
        with self._adds_lock:
            self._unwritten_adds.update(op.tag for op in ops if op.op == "add")
        self._write_q.put(ops)

    def _writeback_loop(self) -> None:
        while True:
            ops = self._write_q.get()
            if ops is None:
                self._write_q.task_done()
                return
            try:
                self.coordinator.apply_patch(ops, None)
            except Exception as exc:  # noqa: BLE001 - a failure must not kill the worker
                log.exception("source writeback failed; reconciling from source")
                # Backstop for anything can_route couldn't foresee (lint failure, external
                # edit): the reconcile below reverts the in-memory model, so the client must
                # be told *why* its edit vanished rather than seeing a silent hot-reload.
                if self._notify_writeback_failed is not None:
                    self._notify_writeback_failed(str(exc) or exc.__class__.__name__)
            finally:
                with self._adds_lock:
                    self._unwritten_adds.difference_update(op.tag for op in ops if op.op == "add")
                self._write_q.task_done()
            if self._write_q.empty():
                self._reconcile()
                self._idle.set()
                self._saved()

    def _flush_writes(self) -> None:
        """Block until all queued writebacks have landed on disk."""
        if self._worker is not None:
            self._write_q.join()

    def _reconcile(self) -> None:
        """Reload the source; if the plan diverged from it (an applicator bug), adopt it."""
        loaded_against = self.plan
        try:
            reloaded = load_plan(self.house_dir)
        except Exception:  # noqa: BLE001
            return log.exception("reconcile reload failed")
        while not self._lock.acquire(timeout=0.05):
            if not self._write_q.empty():  # its holder may be waiting for this thread
                return
        try:
            in_mem = self.plan
            if reloaded.plan is None or in_mem is None:
                return
            if in_mem is not loaded_against or not self._write_q.empty():
                # An edit, undo or rebuild landed while the source loaded; it reconciles itself.
                return
            if plan_dump(reloaded.plan) != plan_dump(in_mem):
                log.error(
                    "in-memory plan diverged from source after writeback; adopting source"
                )
                self.rebuild()  # never raises, so the writeback worker outlives it
                if self._notify_diverged is not None:
                    self._notify_diverged()
            else:
                # Refresh provenance (line numbers shifted by the writeback) for pick→source.
                gained = reloaded.provenance.tags() - self.provenance.tags()
                self.provenance = reloaded.provenance
                self._payload.invalidate()
                if gained:
                    # A freshly added element only now has a source location; a new revision
                    # makes clients refetch it, and the alias keeps their pending commits valid.
                    previous = {self._revision, *self._revision_aliases}
                    self._revision = uuid.uuid4().hex[:16]
                    self._revision_aliases = previous
        finally:
            self._lock.release()

    # --- serialization ------------------------------------------------------
    def model_json(self) -> dict[str, Any]:
        with self._lock:
            revision = self._revision
            if self.model is None:
                return {
                    "revision": revision,
                    "contentHash": self.content_hash, "units": "imperial",
                    "findings": [f.model_dump(mode="json") for f in self.findings],
                    "ok": False, "perf": dict(self.timings),
                    "checksPending": self.checks_pending,
                }
            return self._payload.get(revision, lambda: model_to_dict(
                self.model,
                revision=revision,
                content_hash=self.content_hash,
                provenance=self.provenance,
                findings=self.findings,
                preferences=self.preferences,
                # Graceful: a malformed variants.toml serves an empty catalog and its error.
                variants=load_variant_catalog(self.house_dir),
            ), {"ok": self.ok, "perf": dict(self.timings), "notRun": self.not_run,
                "checksPending": self.checks_pending})

    def model_json_bytes(self) -> bytes:
        """``model_json()`` encoded once per payload (→ server/model_payload.py). The encode
        runs outside the state lock; a payload swapped in meanwhile is simply newer."""
        payload = self.model_json()
        encoded = self._payload.encoded()
        # An unresolved model's stub payload is never cached.
        return encoded if encoded is not None else json.dumps(
            payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    def findings_json(self) -> list[dict[str, Any]]:
        with self._lock:
            return [f.model_dump(mode="json") for f in self.findings]
