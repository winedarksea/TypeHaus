import { useStore } from "../../state/store";

/**
 * Arm or disarm the tape. It measures the plan's model geometry, so it brings the plan up
 * (closing a reader, leaving 3D-only) rather than arming a tool nobody can see. Needs only a
 * loaded model: the tape writes nothing, so it works offline and outside Edit.
 */
export function toggleMeasureTool(): void {
  const s = useStore.getState();
  if (!s.model) return;
  if (s.tool === "measure") {
    s.setTool("select");
    return;
  }
  if (s.detailView !== "none") s.setDetailView("none");
  if (s.viewMode === "3d") s.setViewMode("2d");
  s.setTool("measure");
}
