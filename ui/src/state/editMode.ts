// Review-first: the app opens to inspect and measure, and editing is an explicit mode
// (the front-end design review §4). One flag gates every write path a gesture can reach —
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

type EngineInputs = Pick<StoreState, "offline" | "engineReady" | "buildFailure" | "variantPicks">;
type EditInputs = Pick<StoreState, "editing"> & EngineInputs;

/** The one wording for "you cannot edit here" (no local engine behind the page). */
export const EDIT_NEEDS_LOCAL = "Editing needs the local install: type-haus.com/#install";

/** Every write lands in the house as drawn, which is not what a picked option shows. */
export const EDIT_NEEDS_DRAWN = "Viewing a variant. Go back to the base house to edit.";

/**
 * Writes need the server (the in-browser engine's edit path is dormant: it would reach only the
 * tab's own files) and a house that builds: a broken one shows its last good model, which no longer matches the source.
 */
export function canEnterEdit(state: EngineInputs): boolean {
  return !state.offline && state.engineReady && !state.buildFailure && !state.variantPicks.length;
}

/** Why `canEnterEdit` is false, for a disabled control's hint. */
export function editBlockedReason(state: EngineInputs): string {
  if (state.offline) return EDIT_NEEDS_LOCAL;
  if (state.variantPicks.length) return EDIT_NEEDS_DRAWN;
  return state.buildFailure ? "Editing waits until the house builds" : "The engine is still starting";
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
        state.toast(editBlockedReason(state), state.offline ? "info" : "error");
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
