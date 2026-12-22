// Canvas2D's keyboard, lifted out of the component: Esc cancels the in-flight gesture, a digit
// or Enter mid-wall opens the exact-length keypad, Delete and ⌘D act on the selection, F flips an opening's hinge. The
// writes are Edit-mode only (state/editMode.ts); leaving Edit cancels every edit draft once.
import { useEffect, useRef, type MutableRefObject } from "react";
import { formatFtIn } from "../../model/geometry";
import type { Vec2 } from "../../model/types";
import { flipSelectedHinge } from "../../state/flipHinge";
import { useStore } from "../../state/store";
import { canEditNow, useCanEdit } from "../../hooks/useCanEdit";
import type { LengthEntry, WallDraft } from "./canvasTypes";

function isTyping(target: EventTarget | null): boolean {
  const element = target as HTMLElement | null;
  return !!element && (element.tagName === "INPUT" || element.tagName === "SELECT"
    || element.tagName === "TEXTAREA" || element.isContentEditable);
}

export function useCanvasKeys({ draftRef, rubberRef, lengthEntryOpen, setLengthEntry, cancelEditDrafts, clearReadOnly }: {
  draftRef: MutableRefObject<WallDraft | null>;
  rubberRef: MutableRefObject<{ end: Vec2; len: number } | null>;
  lengthEntryOpen: MutableRefObject<boolean>;
  setLengthEntry: (entry: LengthEntry | null) => void;
  /** Every authoring draft and keypad: wall chain, room corner, placement, dim/opening keypads. */
  cancelEditDrafts: () => void;
  /** The read-only transients Esc also clears: the tape and the marker/wall popovers. */
  clearReadOnly: () => void;
}): void {
  // Refs, so the window listener is bound once and still calls the latest closures.
  const cancelRef = useRef(cancelEditDrafts);
  const clearRef = useRef(clearReadOnly);
  cancelRef.current = cancelEditDrafts;
  clearRef.current = clearReadOnly;

  const allowed = useCanEdit();
  useEffect(() => { if (!allowed) cancelRef.current(); }, [allowed]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (isTyping(e.target)) return;
      if (e.key === "Escape") {
        cancelRef.current();
        clearRef.current();
        return;
      }
      if (!canEditNow()) return;
      const { selection, deleteSelection, duplicateSelection } = useStore.getState();
      if ((e.key === "Enter" || /^[0-9]$/.test(e.key)) && draftRef.current && !lengthEntryOpen.current) {
        // Precise segment: type a length to place the next corner at an exact distance along the
        // current rubber-band direction (falls back to +x when the pointer sits on the start).
        const d = draftRef.current;
        const r = rubberRef.current;
        let dir: Vec2 = [1, 0];
        if (r && r.len > 1e-4) dir = [(r.end[0] - d.start[0]) / r.len, (r.end[1] - d.start[1]) / r.len];
        e.preventDefault();
        setLengthEntry({ start: d.start, dir, initial: /^[0-9]$/.test(e.key) ? e.key : formatFtIn(r?.len ?? 0) });
      } else if ((e.key === "Delete" || e.key === "Backspace") && selection.uid) {
        e.preventDefault();
        void deleteSelection();
      } else if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "d" && selection.uid
          && (selection.kind === "opening" || selection.kind === "canvas_object")) {
        e.preventDefault();
        void duplicateSelection();
      } else if (e.key.toLowerCase() === "f" && !e.repeat && !e.metaKey && !e.ctrlKey && !e.altKey
          && selection.kind === "opening") {
        void flipSelectedHinge();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [draftRef, rubberRef, lengthEntryOpen, setLengthEntry]);
}
