// The palette's destinations: the model's rooms and elements now, the sheet manifest and the
// notes list fetched the first time Find opens for an engine client (both are reads the
// Documents hub makes anyway; a house with no printed set simply has no sheet entries).
import { useEffect, useMemo, useRef, useState } from "react";
import { useStore } from "../../state/store";
import type { NoteEntry, SheetEntry } from "../../engine/EngineClient";
import {
  modelFindEntries, noteFindEntries, sheetFindEntries, type FindEntry, type FindTarget,
} from "../../model/findIndex";

export function useFindIndex(open: boolean): FindEntry[] {
  const model = useStore((s) => s.model);
  const client = useStore((s) => s.client);
  // Each list records the client it came from, so another house's entries never show while
  // (or because) this house's fetch fails.
  const [sheets, setSheets] = useState<{ client: unknown; list: SheetEntry[] }>({ client: null, list: [] });
  const [notes, setNotes] = useState<{ client: unknown; list: NoteEntry[] }>({ client: null, list: [] });
  // A ref, not state: marking the fetch must not re-run (and so cancel) the effect itself.
  // Keyed on the model too, so a rebuild (new sheets, appended notes) refetches on next open.
  const loadedFor = useRef<{ client: unknown; model: unknown } | null>(null);
  const latest = useRef<unknown>(null); // only the newest fetch may land, never an older model's

  useEffect(() => {
    if (!open || (loadedFor.current?.client === client && loadedFor.current.model === model)) return;
    const key = { client, model };
    loadedFor.current = key;
    latest.current = key;
    const current = () => latest.current === key;
    // A failed fetch (no printed set yet, server busy) is retried on the next open.
    const retryLater = () => { if (loadedFor.current === key) loadedFor.current = null; };
    client.getSheets().then((m) => { if (current()) setSheets({ client, list: m.sheets }); }, retryLater);
    client.getNotes().then((n) => { if (current()) setNotes({ client, list: n }); }, retryLater);
  }, [open, client, model]);

  const elements = useMemo(() => (model ? modelFindEntries(model) : []), [model]);
  return useMemo(() => [
    ...elements,
    ...(sheets.client === client ? sheetFindEntries(sheets.list) : []),
    ...(notes.client === client ? noteFindEntries(notes.list) : []),
  ], [elements, sheets, notes, client]);
}

/** Go to a found destination: an element is zoomed to, a sheet or note opens in Documents. */
export function goToFindTarget(target: FindTarget): void {
  const s = useStore.getState();
  if (target.kind === "element") {
    if (s.detailView !== "none") s.setDetailView("none");
    s.zoomToUid(target.uid);
  } else if (target.kind === "sheet") {
    s.openDocuments("drawings", { sheet: target.number });
  } else if (target.kind === "note") {
    s.openDocuments("notes", { note: target.path });
  }
}
