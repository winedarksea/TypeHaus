import { useLayoutEffect, useMemo, useRef, useState } from "react";
import { useStore } from "../state/store";
import { visibleFindings } from "../state/locate";
import { variantLabel } from "../state/variants";
import type { Finding, Severity } from "../model/types";
import { formatFinding } from "../model/findings";
import { Icon } from "../icons/Icon";
import { IssueRow } from "./IssueRow";
import {
  dispositionOf, readDispositions, withDisposition, writeDispositions, type Dispositions, type IssueState,
} from "../model/issueStates";
import { browserStore, houseIdentity } from "../state/siteCache";

const SEVERITY_ORDER: Severity[] = ["error", "warn", "info"];
const SEVERITY_LABEL: Record<Severity, string> = { error: "Errors", warn: "Warnings", info: "Advisories" };

export function IssuesDrawer() {
  const open = useStore((s) => s.activePanel === "issues");
  const setActivePanel = useStore((s) => s.setActivePanel);
  // Set when another surface opened this drawer *about* a severity (the load-error banner).
  // Always visible and always clearable — a filter you can't see is a drawer that looks empty.
  const severityFilter = useStore((s) => s.issuesSeverityFilter);
  const openIssues = useStore((s) => s.openIssues);
  const model = useStore((s) => s.model);
  const toast = useStore((s) => s.toast);
  const picks = useStore((s) => s.variantPicks);
  // Dispositions are UI metadata over the engine's findings, kept per house (model/issueStates).
  const project = useStore((s) => s.project);
  const houseId = houseIdentity(model, project)?.id ?? null;
  const [edited, setEdited] = useState<{ houseId: string | null; value: Dispositions } | null>(null);
  const stored = useMemo(() => readDispositions(browserStore(), houseId), [houseId]);
  const states = edited?.houseId === houseId ? edited.value : stored;
  const bodyRef = useRef<HTMLDivElement>(null);

  // A jump on a phone closes this sheet and Back reopens it: land where the reader left off.
  // In a sheet the sheet body scrolls, not the list, so follow whichever one does.
  useLayoutEffect(() => {
    const body = bodyRef.current;
    if (!open || !body) return;
    const host = body.closest<HTMLElement>(".sheet-body") ?? body;
    host.scrollTop = useStore.getState().issuesScrollTop;
    const save = () => useStore.getState().setIssuesScrollTop(host.scrollTop);
    host.addEventListener("scroll", save, { passive: true });
    return () => host.removeEventListener("scroll", save);
  }, [open]);

  if (!open) return null;

  const pending = !!model?.checksPending;
  const findings = model ? visibleFindings(model.findings) : [];
  const stateOf = (f: Finding): IssueState => dispositionOf(states, f);
  const setState = (f: Finding, next: IssueState) => {
    const updated = withDisposition(states, f, next);
    setEdited({ houseId, value: updated });
    writeDispositions(browserStore(), houseId, updated);
  };

  const grouped = SEVERITY_ORDER.filter((sev) => !severityFilter || sev === severityFilter)
    .map((sev) => ({ sev, items: findings.filter((f) => f.tier === sev) }))
    .filter((g) => g.items.length > 0);
  const displayedFindings = grouped.flatMap((group) => group.items);

  const copyFindings = async (items: Finding[], label: string) => {
    const header = pending ? `Checking · ${findings.length} findings so far — this list is partial.\n\n` : "";
    try {
      await navigator.clipboard.writeText(header + items.map(formatFinding).join("\n\n"));
      toast(`${label} copied`);
    } catch (err) {
      const reason = err instanceof Error ? err.message : "clipboard unavailable";
      toast(`Could not copy ${label.toLowerCase()}: ${reason}`, "error");
    }
  };

  // "No outstanding findings" is a verdict, so only a completed run may say it.
  const empty = !model ? "No model loaded."
    : pending ? "Checking…"
      : severityFilter ? `No ${SEVERITY_LABEL[severityFilter].toLowerCase()}.` : "No outstanding findings.";

  return (
    <div className="issues-drawer" role="region" aria-label="Issues">
      <div className="issues-header">
        <h3 style={{ margin: 0 }} aria-live="polite">
          Issues · {pending ? `Checking · ${findings.length} so far` : findings.length}
        </h3>
        <div className="issues-header-actions">
          {displayedFindings.length > 0 && (
            <button className="btn" onClick={() => void copyFindings(displayedFindings, "Issues")}>
              Copy all
            </button>
          )}
          <button className="btn" onClick={() => setActivePanel(null)} title="Collapse issues">
            <Icon name="close" />
          </button>
        </div>
      </div>
      {severityFilter && (
        <div className="issues-filter">
          Showing {SEVERITY_LABEL[severityFilter].toLowerCase()} only
          <button className="btn" onClick={() => openIssues(null)}>Show all</button>
        </div>
      )}
      <div className="issues-body" ref={bodyRef}>
        {picks.length > 0 && (
          <div className="muted issues-pending">
            Findings are for the variants shown: {picks.map((p) => variantLabel(model, p)).join(", ")}.
          </div>
        )}
        {grouped.length === 0 && <div className="muted" style={{ padding: 12 }}>{empty}</div>}
        {grouped.length > 0 && pending && (
          <div className="muted issues-pending" role="status">Checking · more findings may arrive</div>
        )}
        {model?.notRun?.map((line) => <div key={line} className="muted issues-pending">Checks {line}</div>)}
        {grouped.map((g) => (
          <div key={g.sev} className="issues-group">
            <div className={`issues-group-head sev-${g.sev}`}>
              <span>{SEVERITY_LABEL[g.sev]} · {g.items.length}</span>
              <button
                className="btn issues-group-copy"
                onClick={() => void copyFindings(g.items, SEVERITY_LABEL[g.sev])}
                aria-label={`Copy all ${SEVERITY_LABEL[g.sev].toLowerCase()}`}
              >
                Copy
              </button>
            </div>
            {g.items.map((f, i) => (
              <IssueRow key={`${f.key}-${i}`} finding={f} state={stateOf(f)}
                onState={(next) => setState(f, next)} onCopy={() => void copyFindings([f], "Issue")} />
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}
