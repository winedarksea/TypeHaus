// Review-first: the app opens to inspect and measure, and editing is an explicit mode
// (plans/frontend-design-review.md §4). One flag gates every write path a gesture can reach —
// draw tools, drag handles, delete/duplicate/nudge keys, undo, context-menu edits — so a tap
// on a phone in the field never moves a wall.
import type { StateCreator } from "zustand";
import type { StoreState } from "./store";
import type { Tool } from "./vocabulary";

/** Tools that author geometry; everything else (select, measure) is a read. */
export const EDIT_TOOLS: ReadonlySet<Tool> = new Set<Tool>([
  "wall", "opening", "placeable", "room", "stair", "dimension",
]);

export interface EditModeSlice {
  /** The user's explicit choice; `canEdit` also needs a live server engine. */
  editing: boolean;
  setEditing: (editing: boolean) => void;
}

type EditInputs = Pick<StoreState, "editing" | "offline" | "engineReady">;

/** The one wording for "you cannot edit here" (no local engine behind the page). */
export const EDIT_NEEDS_LOCAL = "Editing needs the local install: type-haus.com/#install";

/** Writes need the server: the in-browser engine journals nothing back to source. */
export function canEnterEdit(state: Pick<StoreState, "offline" | "engineReady">): boolean {
  return !state.offline && state.engineReady;
}

/** The one predicate every edit affordance reads (hook form: hooks/useCanEdit.ts). */
export function canEdit(state: EditInputs): boolean {
  return state.editing && canEnterEdit(state);
}

export const createEditModeSlice: StateCreator<StoreState, [], [], EditModeSlice> = (set, get) => ({
  editing: false,
  setEditing: (editing) => {
    const state = get();
    if (editing) {
      if (!canEnterEdit(state)) {
        if (state.offline) state.toast(EDIT_NEEDS_LOCAL, "info");
        else state.toast("The engine is still starting", "error");
        return;
      }
      set({ editing: true });
      return;
    }
    // Exit drops every draft predictably but keeps the selection: the user was looking at it.
    // Canvas2D clears its own local drafts off the same flag (wall chain, keypads, popovers).
    set({
      editing: false,
      tool: EDIT_TOOLS.has(state.tool) ? "select" : state.tool,
      subOperation: false,
      placementCatalogOpen: false,
    });
  },
});
