// Find a visit without knowing its milestone: by name, element tag, sheet or checklist text.
import type { Visit } from "./scheduleTypes";

export interface VisitHit {
  visit: Visit;
  /** What matched, as the owner would read it ("sheet S-100", "checklist: 12 holdowns"). */
  why: string;
}

export function searchVisits(visits: Visit[], query: string): VisitHit[] {
  const q = query.trim().toLowerCase();
  if (!q) return [];
  const has = (text: string | null | undefined) => Boolean(text && text.toLowerCase().includes(q));
  const hits: VisitHit[] = [];
  for (const visit of visits) {
    const tag = [...visit.element_tags, ...visit.handoff.flatMap((item) => item.element_tags)]
      .find(has);
    const sheet = visit.handoff.find((item) => has(item.sheet_ref))?.sheet_ref;
    const item = visit.handoff.find((one) => has(one.label) || has(one.derived));
    const why = has(visit.label) ? visit.trade
      : tag ? `tag ${tag}`
        : sheet ? `sheet ${sheet}`
          : item ? `checklist: ${item.label}`
            : visit.constraints.find((c) => has(c.label))?.label ?? null;
    if (why !== null) hits.push({ visit, why });
  }
  return hits;
}
