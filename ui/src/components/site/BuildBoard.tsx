import { useCallback, useMemo } from "react";
import { currentMilestone, firstBlockerLabel, groupByMilestone }
  from "../../model/schedule";
import { searchVisits } from "../../model/siteSearch";
import { useStore } from "../../state/store";
import { ActionList } from "./ActionList";
import { DetailHost } from "./DetailHost";
import { VisitDetail } from "./VisitDetail";

const DOT: Record<string, string> = {
  ready: "site-dot-ready", blocked: "site-dot-blocked", in_progress: "site-dot-progress",
  done: "site-dot-done", verified: "site-dot-done",
};

/**
 * The build board: what is ready now, what is blocked and on what, grouped by milestone.
 *
 * The current milestone is expanded and the rest are collapsed, because the question an
 * owner-builder asks this screen is "what do I do today", not "show me the whole job".
 */
export function BuildBoard() {
  const schedule = useStore((s) => s.schedule);
  // In the store (→ state/siteNav.ts), so a trip to the drawing comes back to this view.
  const openSlug = useStore((s) => s.siteOpenVisit);
  const expanded = useStore((s) => s.siteExpanded);
  const milestoneFilter = useStore((s) => s.siteMilestoneFilter);
  const query = useStore((s) => s.siteQuery);
  const setSiteNav = useStore((s) => s.setSiteNav);
  const setOpenSlug = (slug: string | null) =>
    setSiteNav({ siteOpenVisit: slug, siteFocusItem: null });
  // Stable, so a board re-render does not re-run the sheet's effects.
  const closeVisit = useCallback(
    () => setSiteNav({ siteOpenVisit: null, siteFocusItem: null }), [setSiteNav]);
  const setExpanded = (id: string) => setSiteNav({ siteExpanded: id });
  const setMilestoneFilter = (id: string | null) => setSiteNav({ siteMilestoneFilter: id });

  const groups = useMemo(() => groupByMilestone(schedule), [schedule]);
  const hits = useMemo(() => searchVisits(schedule?.visits ?? [], query), [schedule, query]);
  const milestoneLabel = (id: string) =>
    schedule?.milestones.find((milestone) => milestone.id === id)?.label ?? id;
  const current = currentMilestone(schedule);
  const openVisit = schedule?.visits.find((visit) => visit.slug === openSlug) ?? null;

  if (!schedule) {
    return <p className="site-support">No board yet. Start the engine with `haus serve`.</p>;
  }

  return (
    <div className="site-page">
      <ActionList onOpen={setOpenSlug} />

      <input
        type="search" className="site-input site-search" value={query}
        placeholder="Find a visit, tag, sheet or checklist item"
        aria-label="Search every milestone"
        onChange={(e) => setSiteNav({ siteQuery: e.target.value })}
      />
      {query.trim() !== "" && (
        <section className="site-section">
          <h2 className="site-section-head">
            {hits.length} match{hits.length === 1 ? "" : "es"} across milestones
          </h2>
          <ul className="site-list">
            {hits.map(({ visit, why }) => (
              <li key={visit.slug} className="site-list-item">
                <span className={`site-dot ${DOT[visit.readiness] ?? ""}`} aria-hidden />
                <button className="site-list-text" onClick={() => setOpenSlug(visit.slug)}>
                  <span className="site-list-title">{visit.label}</span>
                  <span className="site-list-support">
                    {milestoneLabel(visit.milestone)} · {why}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}

      {query.trim() === "" && <>
      <div className="site-chip-row" role="group" aria-label="Filter by milestone">
        <button
          className={`site-filter-chip${milestoneFilter === null ? " active" : ""}`}
          aria-pressed={milestoneFilter === null}
          onClick={() => setMilestoneFilter(null)}
        >
          All
        </button>
        {groups.map(({ milestone }) => (
          <button
            key={milestone.id}
            className={`site-filter-chip${milestoneFilter === milestone.id ? " active" : ""}`}
            aria-pressed={milestoneFilter === milestone.id}
            onClick={() => setMilestoneFilter(
              milestoneFilter === milestone.id ? null : milestone.id)}
          >
            {milestone.label}
          </button>
        ))}
      </div>

      {groups
        .filter(({ milestone }) => milestoneFilter === null || milestone.id === milestoneFilter)
        .map(({ milestone, ready, blocked, done }) => {
          const isOpen = expanded === null
            ? milestone.id === current || milestoneFilter === milestone.id
            : expanded === milestone.id;
          return (
            <section key={milestone.id} className="site-section">
              <button
                className="site-section-head site-section-toggle"
                aria-expanded={isOpen}
                onClick={() => setExpanded(isOpen ? "" : milestone.id)}
              >
                {milestone.label}
                <span className="site-list-support">
                  {milestone.state.replace("_", " ")} · {ready.length} ready ·{" "}
                  {blocked.length} blocked · {done.length} done
                </span>
              </button>

              {isOpen && (
                <>
                  {ready.length > 0 && (
                    <ul className="site-list">
                      {ready.map((visit) => (
                        <li key={visit.slug} className="site-list-item">
                          <span className={`site-dot ${DOT[visit.readiness]}`} aria-hidden />
                          <button className="site-list-text" onClick={() => setOpenSlug(visit.slug)}>
                            <span className="site-list-title">{visit.label}</span>
                            <span className="site-list-support">
                              {[visit.assignee, visit.scheduled].filter(Boolean).join(" · ")
                                || "Ready — nobody booked yet"}
                            </span>
                          </button>
                        </li>
                      ))}
                    </ul>
                  )}

                  {blocked.length > 0 && (
                    <ul className="site-list">
                      {blocked.map((visit) => (
                        <li key={visit.slug} className="site-list-item">
                          <span className="site-dot site-dot-blocked" aria-hidden />
                          <button className="site-list-text" onClick={() => setOpenSlug(visit.slug)}>
                            <span className="site-list-title">{visit.label}</span>
                            <span className="site-list-support">
                              {firstBlockerLabel(visit) ?? "blocked"}
                            </span>
                          </button>
                        </li>
                      ))}
                    </ul>
                  )}

                  {done.length > 0 && (
                    <details className="site-collapsed">
                      <summary>{done.length} done</summary>
                      <ul className="site-list">
                        {done.map((visit) => (
                          <li key={visit.slug} className="site-list-item">
                            <span className={`site-dot ${DOT[visit.readiness]}`} aria-hidden />
                            <button className="site-list-text" onClick={() => setOpenSlug(visit.slug)}>
                              <span className="site-list-title">{visit.label}</span>
                              <span className="site-list-support">{visit.readiness}</span>
                            </button>
                          </li>
                        ))}
                      </ul>
                    </details>
                  )}
                </>
              )}
            </section>
          );
        })}
      </>}

      {schedule.dropped_gates.length > 0 && (
        <details className="site-collapsed">
          <summary>{schedule.dropped_gates.length} inspection gate(s) not implied</summary>
          <ul className="site-list">
            {schedule.dropped_gates.map((gate) => (
              <li key={`${gate.trade}:${gate.inspection}`} className="site-list-item">
                <span className="site-list-text">
                  <span className="site-list-title">
                    {gate.inspection} does not gate the whole {gate.trade} package
                  </span>
                  <span className="site-list-support">
                    It follows another gate on the same trade, so applying both would be a
                    loop. Split the package and author the dependency where it belongs.
                  </span>
                </span>
              </li>
            ))}
          </ul>
        </details>
      )}

      {schedule.stale.length > 0 && (
        <p className="site-support site-stale-footer">
          Authored but no longer derived from the model: {schedule.stale.join(", ")}
        </p>
      )}

      {openVisit && (
        <DetailHost title={openVisit.label} onClose={closeVisit} key={openVisit.slug}>
          <VisitDetail visit={openVisit} />
        </DetailHost>
      )}
    </div>
  );
}
