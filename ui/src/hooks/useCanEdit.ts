import { useEffect, useRef } from "react";
import { useStore } from "../state/store";
import { canEdit, canEnterEdit, EDIT_TOOLS } from "../state/editMode";

/**
 * True only in Edit mode with a live server engine. Every write affordance — form fields,
 * drag handles, delete/duplicate, undo — renders or enables off this, so review is the default.
 */
export function useCanEdit(): boolean {
  return useStore(canEdit);
}

/** The same predicate read at event time, for memoised shapes and global key handlers. */
export function canEditNow(): boolean {
  return canEdit(useStore.getState());
}

/**
 * Edit mode ends, not merely pauses, when the engine goes (disconnect, offline switch) or the
 * site surface takes over: coming back must not find the model silently writable. Losing it
 * also disarms an authoring tool. Mount once, above the surface switch.
 */
export function useEditToolGuard(): void {
  const allowed = useCanEdit();
  const tool = useStore((s) => s.tool);
  const editing = useStore((s) => s.editing);
  const available = useStore(canEnterEdit);
  const onSite = useStore((s) => s.surface === "site");
  const connected = useStore((s) => s.connected);
  // `connected` starts false until the socket first opens, so only a drop (true → false) ends Edit.
  const wasConnected = useRef(connected);
  useEffect(() => {
    const dropped = wasConnected.current && !connected;
    wasConnected.current = connected;
    if (editing && (!available || onSite || dropped)) useStore.getState().setEditing(false);
  }, [editing, available, onSite, connected]);
  useEffect(() => {
    if (!allowed && EDIT_TOOLS.has(tool)) useStore.getState().setTool("select");
  }, [allowed, tool]);
}
