// How readers are shown: full-size or as the centred card, the Estimate reader's grouping
// and sort (lifted here so `?egroup=` / `?esort=` deep links can name them), and where a
// reader's Back goes when something other than the canvas opened it.
import type { StateCreator } from "zustand";
import type { GroupKey, SortKey } from "../model/estimateGroups";
import type { StoreState } from "./store";

export interface EstimateViewState {
  group: GroupKey;
  sort: SortKey;
}

export const DEFAULT_ESTIMATE_VIEW: EstimateViewState = { group: "trade", sort: "cost" };

/**
 * Where Back goes from a reader opened by another surface (a Site visit's sheet link). Held
 * as a callback, not a route: the opener owns how its own state is restored. Null = canvas.
 */
export interface ReaderReturn {
  /** Read as "Back to <label>". */
  label: string;
  restore: () => void;
}

/** A storey tag ("main") that picks one sheet out of `ref`, an ambiguous series request. Tied to
 *  the ref it came with, so a later request from elsewhere never inherits an opener's level. */
export interface SheetLevelHint {
  ref: string;
  hint: string;
}

export interface ReaderViewSlice {
  /** True: readers fill the workspace. False: the centred card. Remembered per viewer. */
  readerFull: boolean;
  setReaderFull: (full: boolean) => void;
  estimateView: EstimateViewState;
  setEstimateView: (next: Partial<EstimateViewState>) => void;
  readerReturn: ReaderReturn | null;
  sheetLevelHint: SheetLevelHint | null;
  setReaderReturn: (target: ReaderReturn | null, levelHint?: SheetLevelHint | null) => void;
  setSheetLevelHint: (hint: SheetLevelHint | null) => void;
}

const FULL_KEY = "typehaus.readerFull";

// A per-viewer convenience: storage may be absent or throw (private window, previews).
function readFull(): boolean {
  try {
    return globalThis.localStorage?.getItem(FULL_KEY) !== "0";
  } catch {
    return true;
  }
}

function writeFull(full: boolean): void {
  try {
    globalThis.localStorage?.setItem(FULL_KEY, full ? "1" : "0");
  } catch {
    // Not remembered; the toggle still works for this session.
  }
}

export const createReaderViewSlice: StateCreator<StoreState, [], [], ReaderViewSlice> = (set) => ({
  readerFull: readFull(),
  setReaderFull: (readerFull) => {
    writeFull(readerFull);
    set({ readerFull });
  },
  estimateView: DEFAULT_ESTIMATE_VIEW,
  setEstimateView: (next) => set((s) => ({ estimateView: { ...s.estimateView, ...next } })),
  readerReturn: null,
  sheetLevelHint: null,
  setReaderReturn: (readerReturn, levelHint = null) =>
    set({ readerReturn, sheetLevelHint: levelHint }),
  setSheetLevelHint: (sheetLevelHint) => set({ sheetLevelHint }),
});

/** The Back label a reader shows: the hub for a reader opened from it, else the opener. */
export function readerBackLabel(s: Pick<StoreState, "detailView" | "readerOrigin" | "readerReturn">): string {
  if (s.detailView !== "documents" && s.readerOrigin === "documents") return "Documents";
  return s.readerReturn?.label ?? "canvas";
}
