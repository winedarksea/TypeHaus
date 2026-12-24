import { useEffect, useRef } from "react";
import { useStore } from "../state/store";

// Stale-source detection surfaces as a canvas banner with reload as the only mutation
// path (#30, → 21 §Conflict banner). A 409 from PATCH /plan populates store.conflict.
export function ConflictBanner() {
  const conflict = useStore((s) => s.conflict);
  const reload = useStore((s) => s.reload);
  const dismiss = useStore((s) => s.dismissConflict);
  const writebackFailure = useStore((s) => s.writebackFailure);
  const dismissWriteback = useStore((s) => s.dismissWritebackFailure);
  // A failed writeback is the same class of event — the edit is gone and only a reload
  // reconciles — so it reuses this banner rather than a dismissable toast.
  if (writebackFailure && !conflict) {
    return (
      <div className="banner">
        <span>
          ⚠ Your edit could not be written to the plan source and was reverted:{" "}
          {writebackFailure}
        </span>
        <button
          className="btn"
          onClick={async () => {
            await reload();
            dismissWriteback();
          }}
        >
          Reload
        </button>
      </div>
    );
  }
  if (!conflict) return null;
  return (
    <div className="banner">
      <span>
        ⚠ The plan source changed on disk. Your edit was rejected to avoid clobbering it.
        {conflict.changed?.length ? ` Changed: ${conflict.changed.join(", ")}.` : ""}
      </span>
      <button
        className="btn"
        onClick={async () => {
          await reload();
          dismiss();
        }}
      >
        Reload
      </button>
    </div>
  );
}

// Error-severity findings are the loader saying part of the plan did not resolve — the model
// on screen is *incomplete*, not merely imperfect. That deserves the same weight as a
// conflict: a persistent banner, not a line buried in a collapsed drawer the user may never
// open. Errors are dismissed by fixing the plan, so there is no dismiss button; the banner
// clears itself when the next revision resolves clean.
export function LoadErrorBanner() {
  const model = useStore((s) => s.model);
  const openIssues = useStore((s) => s.openIssues);
  const toast = useStore((s) => s.toast);
  // A toast per render would be a strobe light — one per revision is the honest cadence:
  // it fires when the errors are *new*, and stays quiet while they persist unchanged.
  const toasted = useRef<string | null>(null);

  const errors = (model?.findings ?? []).filter((f) => f.severity === "error");
  // Keyed on the errors themselves, not the revision: every edit bumps the revision, and a
  // house mid-authoring carries the same code reds through dozens of them.
  const signature = errors.map((f) => `${f.check_id}|${f.message}`).sort().join("\n");

  useEffect(() => {
    if (errors.length === 0 || toasted.current === signature) return;
    toasted.current = signature;
    toast(`${errors.length} error${errors.length === 1 ? "" : "s"} loading the plan`, "error");
  }, [signature, errors.length, toast]);

  if (errors.length === 0) return null;
  return (
    <div className="banner">
      <span>
        ⚠ {errors.length} error{errors.length === 1 ? "" : "s"} while loading the plan — parts of
        the model may be missing or unresolved.
      </span>
      <button className="btn" onClick={() => openIssues("error")}>Show errors</button>
    </div>
  );
}

// `haus serve` imports the engine once and never reloads it; its watcher only watches the
// house directory. So an edit under packages/engine/ changes nothing on screen and reports
// nothing anywhere — the classic symptom is a correct fix that "did not work". The server
// stamps the engine tree's mtime into GET /model (server/engine_stamp.py); when it has moved
// past the mtime the process imported, say so. A reload would refetch the same stale geometry,
// so the button replaces the server process (server/restart_api.py).
export function EngineStaleBanner() {
  const stale = useStore((s) => s.buildFailure?.engineStale ?? s.model?.engine?.stale ?? false);
  const canRestart = useStore((s) => s.project?.capabilities.includes("restart") ?? false);
  const restarting = useStore((s) => s.restarting);
  const restartError = useStore((s) => s.restartError);
  const restartEngine = useStore((s) => s.restartEngine);
  if (!stale && !restarting && !restartError) return null;
  return (
    <div className="banner banner-notice" role="status">
      <span>
        ⚠ The engine source on disk is newer than the code this server is running.{" "}
        {canRestart
          ? "Restarting loads it and clears the undo history."
          : <>Geometry and checks come from the old modules: restart <code>haus serve</code>.</>}
      </span>
      {canRestart && (
        <button className="btn" disabled={restarting} onClick={() => void restartEngine()}>
          {restarting ? "Restarting…" : "Restart engine"}
        </button>
      )}
      {restartError && (
        <div className="banner-output"><pre>{restartError}</pre></div>
      )}
    </div>
  );
}
