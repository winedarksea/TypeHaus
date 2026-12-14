// Every jump out of Site (a sheet, a tag on the drawing, the BOM) carries a return target
// named for the visit or inspection it left, whose restore lands on exactly that place.
import { useStore } from "./store";
import { openSheetFrom } from "./openSheet";
import type { ReaderReturn } from "./readerView";
import type { SiteNavState } from "./siteNav";

/** Where the jump was taken from: the item to re-focus and the element inside the detail. */
export interface SiteOrigin {
  label: string;
  item?: string | null;
  from?: Element | null;
}

/** The scroll offset of the nearest scrolling ancestor of `el` (the detail sheet body). */
export function scrollParent(el: Element | null): HTMLElement | null {
  for (let node = el?.parentElement ?? null; node; node = node.parentElement) {
    const { overflowY } = getComputedStyle(node);
    if ((overflowY === "auto" || overflowY === "scroll") && node.scrollHeight > node.clientHeight) {
      return node;
    }
  }
  return null;
}

export function siteReturnTarget(origin: SiteOrigin): ReaderReturn {
  const s = useStore.getState();
  const page = s.sitePage;
  const nav: Partial<SiteNavState> = {
    siteOpenVisit: s.siteOpenVisit, siteExpanded: s.siteExpanded,
    siteMilestoneFilter: s.siteMilestoneFilter, siteQuery: s.siteQuery,
    siteOpenInspection: s.siteOpenInspection, siteInspectionFrom: s.siteInspectionFrom,
    siteFocusItem: origin.item ?? s.siteFocusItem,
    siteRestoreScroll: scrollParent(origin.from ?? null)?.scrollTop ?? 0,
  };
  return {
    label: origin.label,
    restore: () => {
      const st = useStore.getState();
      // A visit or inspection that is gone (the house changed, the plan moved) is not reopened.
      const visitOk = st.schedule?.visits.some((v) => v.slug === nav.siteOpenVisit) ?? false;
      const inspectionOk = st.inspections?.inspections
        .some((r) => r.id === nav.siteOpenInspection) ?? false;
      st.setSiteNav({
        ...nav, siteReturn: null,
        siteOpenVisit: visitOk ? nav.siteOpenVisit : null,
        siteOpenInspection: inspectionOk ? nav.siteOpenInspection : null,
        siteInspectionFrom: inspectionOk ? nav.siteInspectionFrom : null,
      });
      st.setSitePage(page);
      st.setSurface("site");
    },
  };
}

/** Find an element on the drawing; a chip on the canvas leads back. */
export function locateFromSite(uid: string, origin: SiteOrigin): void {
  const target = siteReturnTarget(origin);
  const s = useStore.getState();
  s.setSurface("design");
  s.setSiteNav({ siteReturn: target });
  s.zoomToUid(uid);
}

export function openSheetFromSite(sheet: string, levelHint: string | null, origin: SiteOrigin): void {
  const { label, restore } = siteReturnTarget(origin);
  openSheetFrom(sheet, { label, restore, levelHint });
}

export function openBomFromSite(origin: SiteOrigin): void {
  const target = siteReturnTarget(origin);
  const s = useStore.getState();
  s.setSurface("design");
  // setDetailView clears any return target, so the BOM's Back is set after it.
  s.setDetailView("bom");
  s.setReaderReturn(target);
}
