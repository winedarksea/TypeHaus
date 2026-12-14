// The locator's 3D jump (state/locator.ts `frame3DRequest`), consumed by Panel3D.
import { useCallback, useEffect, useState, type RefObject } from "react";
import * as THREE from "three";
import { useStore } from "../../state/store";

export type FrameOutcome = "framed" | "pending" | "missing";

/** The bounds of every pickable mesh carrying one of `uids`; empty when none has a 3D body. */
export function boxOfUids(picks: readonly THREE.Mesh[], uids: readonly string[]): THREE.Box3 {
  const box = new THREE.Box3();
  for (const mesh of picks) if (uids.includes(mesh.userData.uid)) box.expandByObject(mesh);
  return box;
}

/**
 * Frames the pending request through `api`. Kept pending through a build and retried when the
 * returned callback marks one complete, then consumed once, so a later remount (2D → 3D) does
 * not replay an old jump.
 */
export function useFrameRequest(
  api: RefObject<{ frameUids: (uids: readonly string[]) => FrameOutcome } | null>,
): () => void {
  // Bumped per completed build, so a jump that arrived mid-build is retried once it lands.
  const [sceneEpoch, setSceneEpoch] = useState(0);
  const frame3DRequest = useStore((s) => s.frame3DRequest);
  useEffect(() => {
    if (!frame3DRequest || !api.current) return;
    const outcome = api.current.frameUids(frame3DRequest.uids);
    if (outcome === "pending") return;
    useStore.setState({ frame3DRequest: null });
    // In split the plan still shows it; only 3D-only mode has nothing else to say.
    if (outcome === "missing" && useStore.getState().viewMode === "3d") {
      useStore.getState().toast("Selected, but it has no 3D body to frame — switch to 2D to see it");
    }
  }, [api, frame3DRequest, sceneEpoch]);
  return useCallback(() => setSceneEpoch((epoch) => epoch + 1), []);
}
