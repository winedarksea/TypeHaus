import type { Constraint, Visit } from "../../model/scheduleTypes";
import { blockers, visitSheets } from "../../model/schedule";
import { useStore } from "../../state/store";
import { openSheetFromSite } from "../../state/siteReturn";

const SHOWN_TAGS = 12;

/** The inspection record a blocker names: an instance id, else the first of its spec. */
function inspectionFor(ref: string | null): string | null {
  const records = useStore.getState().inspections?.inspections ?? [];
  return (records.find((r) => r.id === ref) ?? records.find((r) => r.spec_id === ref))?.id ?? null;
}

/**
 * What someone standing at the work needs first: what is in the way, which sheets, which
 * elements, and how far the walk has got. Scheduling fields come after.
 */
export function OnSiteBlock({ visit, index, onLocate }: {
  visit: Visit;
  index: Map<string, string>;
  onLocate: (tag: string, from: Element) => void;
}) {
  const setSiteNav = useStore((s) => s.setSiteNav);
  const setSitePage = useStore((s) => s.setSitePage);
  const visits = useStore((s) => s.schedule?.visits);
  const open = blockers(visit);
  const sheets = visitSheets(visit);
  const ticked = visit.handoff.filter((item) => item.checked).length;
  const stops = visit.checkpoints.filter((point) => point.status === "done").length;

  const follow = (constraint: Constraint) => {
    if (constraint.kind === "inspection") {
      const id = inspectionFor(constraint.ref);
      setSiteNav({ siteOpenInspection: id,
                   siteInspectionFrom: { slug: visit.slug, label: visit.label } });
      setSitePage("inspections");
    } else if (constraint.kind === "visit" && visits?.some((v) => v.slug === constraint.ref)) {
      setSiteNav({ siteOpenVisit: constraint.ref, siteFocusItem: null });
    }
  };

  return (
    <section className="site-section site-on-site" aria-label="On site">
      <h3 className="site-section-head">On site</h3>
      {open.length === 0 ? (
        <p className="site-support">Nothing in the way.</p>
      ) : (
        <ul className="site-list">
          {open.map((constraint, i) => (
            <li key={`${constraint.kind}:${constraint.ref ?? i}`} className="site-list-item">
              <span className="site-dot site-dot-blocked" aria-hidden />
              <span className="site-list-text">
                <span className="site-list-title">{constraint.label}</span>
                <span className="site-list-support">{constraint.kind}</span>
              </span>
              {(constraint.kind === "inspection"
                || (constraint.kind === "visit" && visits?.some((v) => v.slug === constraint.ref))) && (
                <button className="site-assist-chip" onClick={() => follow(constraint)}>
                  {constraint.kind === "inspection" ? "Open inspection" : "Open visit"}
                </button>
              )}
            </li>
          ))}
        </ul>
      )}

      {sheets.length > 0 && (
        <div className="site-tag-row" role="group" aria-label="Sheets">
          {sheets.map((sheet) => (
            <button
              key={sheet} className="site-assist-chip"
              onClick={(e) => openSheetFromSite(sheet, visit.storey,
                { label: visit.label, from: e.currentTarget })}
            >
              {sheet}
            </button>
          ))}
        </div>
      )}

      {visit.element_tags.length > 0 && (
        <div className="site-tag-row" role="group" aria-label="Elements">
          {visit.element_tags.slice(0, SHOWN_TAGS).map((tag) => (
            <button
              key={tag} className="site-tag" disabled={!index.has(tag)}
              onClick={(e) => onLocate(tag, e.currentTarget)}
              title={index.has(tag) ? `Find ${tag} on the drawing` : tag}
            >
              {tag}
            </button>
          ))}
          {visit.element_tags.length > SHOWN_TAGS && (
            <span className="site-list-support">+{visit.element_tags.length - SHOWN_TAGS} more</span>
          )}
        </div>
      )}

      {(visit.handoff.length > 0 || visit.checkpoints.length > 0) && (
        <p className="site-support">
          {[visit.handoff.length ? `Checklist ${ticked} of ${visit.handoff.length}` : "",
            visit.checkpoints.length ? `stops ${stops} of ${visit.checkpoints.length}` : ""]
            .filter(Boolean).join(" · ")}
        </p>
      )}
    </section>
  );
}
