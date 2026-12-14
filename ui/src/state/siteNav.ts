// Where the owner was on the site surface: which visit is open, which milestone, the
// search, and the checklist item last touched. Held in the store rather than component
// state because every jump to the drawing unmounts Site, and the trip back has to land on
// the same visit, the same filter and the same scroll.
import type { StateCreator } from "zustand";
import type { ReaderReturn } from "./readerView";

export interface SiteNavState {
  siteOpenVisit: string | null;
  /** The milestone explicitly expanded; "" = all collapsed, null = the current one. */
  siteExpanded: string | null;
  siteMilestoneFilter: string | null;
  /** Board search across milestones: visit names, tags, sheets, checklist text. */
  siteQuery: string;
  siteOpenInspection: string | null;
  /** The visit an inspection was opened from, so its detail can offer the way back. */
  siteInspectionFrom: { slug: string; label: string } | null;
  /** The checklist item last acted on; re-focused after a return trip. */
  siteFocusItem: string | null;
  /** A detail scroll to restore on the next mount, then cleared. */
  siteRestoreScroll: number | null;
  /** Set while a Locate jump has left Site for the canvas: the chip that brings it back. */
  siteReturn: ReaderReturn | null;
}

export interface SiteNavSlice extends SiteNavState {
  setSiteNav: (patch: Partial<SiteNavState>) => void;
}

/** Nowhere: the state of a fresh Site, and of one whose house just changed under it. */
export const SITE_NAV_RESET: SiteNavState = {
  siteOpenVisit: null,
  siteExpanded: null,
  siteMilestoneFilter: null,
  siteQuery: "",
  siteOpenInspection: null,
  siteInspectionFrom: null,
  siteFocusItem: null,
  siteRestoreScroll: null,
  siteReturn: null,
};

export const createSiteNavSlice: StateCreator<SiteNavSlice, [], [], SiteNavSlice> = (set) => ({
  ...SITE_NAV_RESET,
  setSiteNav: (patch) => set(patch),
});
