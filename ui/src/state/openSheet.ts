// Open one sheet of the permit set from another surface, with Back returning there.
import { useStore } from "./store";
import type { ReaderReturn } from "./readerView";

export interface SheetOpener extends ReaderReturn {
  /** A storey tag ("main") to choose within a series reference such as "S-103". */
  levelHint?: string | null;
}

export function openSheetFrom(sheetRef: string, opener: SheetOpener): void {
  const state = useStore.getState();
  // The reader lives on the design surface; the opener's restore brings its own back.
  state.setSurface("design");
  state.setReaderReturn({ label: opener.label, restore: opener.restore },
    opener.levelHint ? { ref: sheetRef, hint: opener.levelHint } : null);
  state.openDocuments("drawings", { sheet: sheetRef });
}
