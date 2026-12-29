// Restarting the engine from the page, and catching up after the event socket returns: a
// server that came back (this button, or a terminal) has new revisions and maybe new code.
import type { StateCreator } from "zustand";
import { EngineError } from "../engine/EngineClient";
import type { StoreState } from "./store";
import { drawnClient } from "./variants";

// A large house takes about 15 s to load, plus an editor rebuild. Past this, it is not coming back.
const RESTART_PATIENCE_MS = 120_000;

export interface EngineRestartSlice {
  restarting: boolean;
  restartError: string | null; // for the banner, with the engine's own import error
  restartEngine: () => Promise<void>;
  /** After a reconnect: refetch the project, and the model when its revision moved. */
  resync: () => Promise<void>;
}

export const createEngineRestartSlice: StateCreator<StoreState, [], [], EngineRestartSlice> = (
  set, get,
) => {
  let patience: ReturnType<typeof setTimeout> | null = null;
  const settle = (restartError: string | null) => {
    if (patience) clearTimeout(patience);
    patience = null;
    set({ restarting: false, restartError });
  };
  return {
    restarting: false,
    restartError: null,
    restartEngine: async () => {
      if (get().restarting) return;
      set({ restarting: true, restartError: null });
      patience = setTimeout(
        () => settle("The engine has not come back. Check the terminal running haus serve."),
        RESTART_PATIENCE_MS);
      try {
        await get().client.restartEngine();
      } catch (err) {
        const { message } = err as Error;
        settle(err instanceof EngineError && err.status === 422
          ? `The engine on disk does not start, so the old one is still running.\n${message}`
          : `The restart was not accepted: ${message}`);
      }
    },
    resync: async () => {
      const { client } = get();
      try {
        const project = await client.getProject();
        if (drawnClient(get().client) !== drawnClient(client)) return;
        const before = get().project?.house_dir;
        if (before && project.house_dir && before !== project.house_dir) {
          // `haus serve` came back on another house: nothing on this page belongs to it.
          window.location.replace(window.location.pathname);
          return;
        }
        set({ project });
        await get().reloadIfStale(project.revision);
      } catch {
        return; // it dropped again; the next reconnect resyncs
      }
      if (get().restarting) settle(null);
    },
  };
};
