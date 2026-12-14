// Plan overlays that used to float on the canvas as their own HUD controls (Services,
// Clearances, Sun). They are view-recipe choices, so they live with the rest of the recipe in
// the Views panel; the plan only reads them. In the store because the panel and the canvas
// are siblings, not parent and child.
import type { StateCreator } from "zustand";
import type { StoreState } from "./store";

export interface PlanOverlaysSlice {
  /** A service the plan isolates ("" = no isolation): everything else dims. */
  activeService: string;
  setActiveService: (service: string) => void;
  /** Draw fixture/appliance clearance zones on the plan. */
  showClearances: boolean;
  setShowClearances: (show: boolean) => void;
  /** The solar orientation card on the plan. */
  sunIndicatorOpen: boolean;
  setSunIndicatorOpen: (open: boolean) => void;
}

export const createPlanOverlaysSlice: StateCreator<StoreState, [], [], PlanOverlaysSlice> = (set) => ({
  activeService: "",
  setActiveService: (activeService) => set({ activeService }),
  showClearances: false,
  setShowClearances: (showClearances) => set({ showClearances }),
  sunIndicatorOpen: false,
  setSunIndicatorOpen: (sunIndicatorOpen) => set({ sunIndicatorOpen }),
});
