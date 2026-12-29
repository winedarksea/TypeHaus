"""Read-only views of the house with variants picked, beside the one editable base house.

Nothing is pre-built: ten areas can make a thousand houses. A view is built when a request asks
for it, the most recent few are kept, and all of them go when the base plan's revision moves.
:class:`~typehaus.server.state.ProjectState` stays the only owner of edits, undo and writeback;
a :class:`VariantView` answers the same read questions it does, so a route can take either.
"""

from __future__ import annotations

import logging
import threading
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from typehaus.diff.variant_combine import CombinedVariant, load_combined, select_variants
from typehaus.diff.variants import VariantCatalog, load_catalog
from typehaus.findings import Finding, HouseInputError, Severity
from typehaus.preferences import Preferences, load_preferences
from typehaus.resolve import resolve
from typehaus.resolve.model import ResolvedModel
from typehaus.server.build_failure import BUILD_ERRORS, failure_finding
from typehaus.server.model_json import model_to_dict
from typehaus.server.model_json_catalog import variants_json
from typehaus.server.model_payload import PayloadCache
from typehaus.server.state import ProjectState
from typehaus.source.provenance import Provenance

log = logging.getLogger("typehaus.server")

#: Some hundreds of MB each on Catlin.
KEPT_VIEWS = 3


class VariantRequestError(ValueError):
    """The picks name no house this server can offer (400)."""


class VariantBuildError(ValueError):
    """The picks are fine but the house they make does not build (422)."""


@dataclass(eq=False)
class VariantView:
    house_dir: Path
    combined: CombinedVariant
    catalog: VariantCatalog
    base_revision: str
    model: ResolvedModel
    provenance: Provenance
    preferences: Preferences
    content_hash: str
    _resolve_findings: list[Finding]
    findings: list[Finding]
    ok: bool
    not_run: list[str] = field(default_factory=list)
    checks_pending: bool = True
    _payload: PayloadCache = field(default_factory=PayloadCache)
    _final: bytes | None = None  # the encoded payload once the checks are in it
    _lock: threading.RLock = field(default_factory=threading.RLock)

    @property
    def key(self) -> str:
        return self.combined.key

    @property
    def out_dir(self) -> Path:
        return self.house_dir / "out" / "variants" / self.combined.directory_name

    def revision(self) -> str:
        """The same picks on the same base house are the same revision, rebuilt or not."""
        return f"{self.base_revision}:{self.key}"

    def findings_json(self) -> list[dict[str, Any]]:
        with self._lock:
            return [f.model_dump(mode="json") for f in self.findings]

    def model_json_bytes(self) -> bytes:
        with self._lock:
            if self._final is not None:
                return self._final
            self._payload.get(self.revision(), lambda: {
                **model_to_dict(
                    self.model, revision=self.revision(), content_hash=self.content_hash,
                    provenance=self.provenance, findings=self.findings,
                    preferences=self.preferences,
                    variants=variants_json(self.catalog, self.combined)),
                "baseRevision": self.base_revision,
            }, {"ok": self.ok, "perf": {}, "notRun": self.not_run,
                "checksPending": self.checks_pending})
            encoded = self._payload.encoded()
            assert encoded is not None  # built just above, under the lock
            if not self.checks_pending:  # nothing changes it now: keep the bytes alone
                self._final = encoded
                self._payload.invalidate()
            return encoded

    def adopt_checks(self, findings: list[Finding], ok: bool, not_run: list[str]) -> None:
        with self._lock:
            self.findings, self.ok, self.not_run = findings, ok, not_run
            self.checks_pending = False
            self._payload.with_findings(self.revision(), findings, ok,
                                        {"checksPending": False, "notRun": not_run})
            self.model_json_bytes()


class VariantViews:
    """The kept views, newest last, and the one worker that checks them."""

    def __init__(self, state: ProjectState) -> None:
        self._state = state
        self._kept: OrderedDict[str, VariantView] = OrderedDict()
        self._build_lock = threading.Lock()
        # Guards `_kept` and wakes the checks worker. Never held while building or checking.
        self._cv = threading.Condition()
        self._worker: threading.Thread | None = None
        #: Set by the app: a view's checks landed. Called on the worker thread.
        self.notify_checks: Callable[[VariantView], None] | None = None

    # --- picking ------------------------------------------------------------
    def select(self, names: str) -> CombinedVariant:
        """``"a,b"`` as one buildable variant, refusing what the picker does not offer."""
        try:
            combined = select_variants(self._state.house_dir, names)
            offered = {s.name for s in load_catalog(self._state.house_dir).variants if s.area}
        except ValueError as exc:
            raise VariantRequestError(str(exc)) from exc
        if hidden := sorted(set(combined.picks) - offered):
            raise VariantRequestError(
                f"{', '.join(hidden)} has no area in variants.toml, so only the command line "
                "builds it")
        return combined

    def kept(self, key: str) -> VariantView | None:
        """The view for ``key`` if it is still of the current base house."""
        with self._cv:
            self._drop_stale()
            view = self._kept.get(key)
            if view is not None:
                self._kept.move_to_end(key)
            return view

    def prune(self) -> None:
        """Let go of the views of a base house that has moved on."""
        with self._cv:
            self._drop_stale()

    def _drop_stale(self) -> None:
        revision = self._state.revision()
        for key in [k for k, v in self._kept.items() if v.base_revision != revision]:
            del self._kept[key]

    # --- building -----------------------------------------------------------
    def get(self, combined: CombinedVariant) -> VariantView:
        """The view, built if it is not kept. Blocking, one build at a time."""
        with self._build_lock:
            if (view := self.kept(combined.key)) is not None:
                return view
            self._state.checks_gate.clear()  # someone is waiting for this; nobody is for checks
            try:
                view = self._build(combined)
                view.model_json_bytes()
            finally:
                self._state.checks_gate.set()
            with self._cv:
                self._kept[view.key] = view
                while len(self._kept) > KEPT_VIEWS:
                    # The oldest, but sooner one whose checks no tab is still waiting for.
                    older = list(self._kept.values())[:-1]
                    gone = next((v for v in older if not v.checks_pending), older[0])
                    del self._kept[gone.key]
                if self._worker is None:
                    self._worker = threading.Thread(
                        target=self._checks_loop, name="haus-variant-checks", daemon=True)
                    self._worker.start()
                self._cv.notify()
            return view

    def _build(self, combined: CombinedVariant) -> VariantView:
        house = self._state.house_dir
        base_revision = self._settled_revision()
        try:
            loaded = load_combined(house, combined)
            if loaded.plan is None:
                errors = [f.message for f in loaded.findings if f.severity is Severity.ERROR]
                raise HouseInputError("; ".join(errors[:3]) or "the plan does not load")
            preferences = load_preferences(house)
            model, resolved = resolve(loaded.plan)
            catalog = load_catalog(house)
        except BUILD_ERRORS as exc:
            log.warning("variant %s does not build", combined.key, exc_info=exc)
            raise VariantBuildError(str(exc) or type(exc).__name__) from exc
        findings = [*loaded.findings, *resolved]
        return VariantView(
            house_dir=house, combined=combined, catalog=catalog, base_revision=base_revision,
            model=model, provenance=loaded.provenance, preferences=preferences,
            content_hash=loaded.content_hash, _resolve_findings=findings, findings=findings,
            ok=not any(f.severity is Severity.ERROR for f in findings))

    def _settled_revision(self) -> str:
        """The base revision at a moment when disk, which a variant loads from, holds it."""
        while True:
            self._state._flush_writes()
            self._state._idle.wait()
            with self._state._lock:  # an edit moves the revision and queues its write under this
                if self._state._idle.is_set() and not self._state._write_q.unfinished_tasks:
                    return self._state.revision()

    # --- checks -------------------------------------------------------------
    def _next_unchecked(self) -> VariantView | None:
        """The newest kept view whose checks have not run; an evicted one is never checked."""
        return next((v for v in reversed(self._kept.values()) if v.checks_pending), None)

    def _checks_loop(self) -> None:
        from typehaus.checks import run_from_model

        while True:
            with self._cv:
                while (view := self._next_unchecked()) is None:
                    self._cv.wait()
            try:
                report = run_from_model(view.model, view._resolve_findings, view.house_dir,
                                        pause=self._state.checks_gate.wait)
                view.adopt_checks(report.findings, report.ok, report.not_run_lines())
            except BUILD_ERRORS as exc:
                view.adopt_checks([*view._resolve_findings, failure_finding(
                    view.house_dir, exc, "running the checks")], False, [])
            notify = self.notify_checks
            if notify is not None:
                notify(view)
            del view  # do not hold an evicted house while waiting
