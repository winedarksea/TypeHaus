// The palette's commands, built from live store actions so each stays wired to real behaviour.
// Authoring commands are disabled outside Edit mode, the same boundary the rail and keys keep.
import { useMemo } from "react";
import { useStore } from "../../state/store";
import { useCanEdit } from "../../hooks/useCanEdit";
import { canEnterEdit } from "../../state/editMode";
import { flippableOpening, flipSelectedHinge } from "../../state/flipHinge";
import {
  ALL_VISIBILITY_KEYS, groupState, TRADE_GROUPS, visibilityKeyLabel, visibilityKeysOf,
} from "../../model/tradeVisibility";
import { HIDDEN_REPORTS } from "../../state/public";
import { toggleMeasureTool } from "../shell/measureAction";

export interface PaletteCommand {
  id: string;
  title: string;
  group: string;
  shortcut?: string;
  disabled?: boolean;
  run: () => void;
}

export function usePaletteCommands(): PaletteCommand[] {
  const s = useStore.getState();
  const canEdit = useCanEdit();
  const editing = useStore((st) => st.editing);
  const editAvailable = useStore(canEnterEdit);
  const engineReady = useStore((st) => st.engineReady);
  const hasModel = useStore((st) => !!st.model);
  const visibleTrades = useStore((st) => st.visibleTrades);
  const canFlipHinge = useStore((st) => flippableOpening(st) !== null);

  return useMemo<PaletteCommand[]>(() => {
    const noEdit = !canEdit;
    const list: PaletteCommand[] = [
      { id: "edit-mode", title: editing ? "Done editing (back to review)" : "Edit the model",
        group: "Edit", shortcut: "E", disabled: !editing && !editAvailable, run: () => s.setEditing(!editing) },
      { id: "undo", title: "Undo", group: "Edit", shortcut: "⌘Z", disabled: noEdit, run: () => void s.undo() },
      { id: "redo", title: "Redo", group: "Edit", shortcut: "⇧⌘Z", disabled: noEdit, run: () => void s.redo() },
      { id: "flip-hinge", title: "Flip hinge of the selected door or window", group: "Edit", shortcut: "F",
        disabled: noEdit || !canFlipHinge, run: () => void flipSelectedHinge() },
      { id: "tool-measure", title: "Measure (two-point tape)", group: "Tools", disabled: !hasModel, run: toggleMeasureTool },
      { id: "tool-select", title: "Tool: Select", group: "Tools", run: () => s.setTool("select") },
      { id: "tool-wall", title: "Tool: Draw Wall", group: "Tools", disabled: noEdit, run: () => s.setTool("wall") },
      { id: "tool-opening", title: "Tool: Place Opening", group: "Tools", disabled: noEdit, run: () => s.setTool("opening") },
      { id: "tool-room", title: "Tool: Claim Room", group: "Tools", disabled: noEdit, run: () => s.setTool("room") },
      { id: "tool-stair", title: "Tool: Draw Stair", group: "Tools", disabled: noEdit, run: () => s.setTool("stair") },
      { id: "tool-placeable", title: "Tool: Place Component", group: "Tools", disabled: noEdit, run: () => s.setTool("placeable") },
      { id: "tool-dimension", title: "Tool: Resize wall", group: "Tools", disabled: noEdit, run: () => s.setTool("dimension") },
      { id: "view-2d", title: "View: 2D plan", group: "View", run: () => s.setViewMode("2d") },
      { id: "view-split", title: "View: Split 2D / 3D", group: "View", run: () => s.setViewMode("split") },
      { id: "view-3d", title: "View: 3D", group: "View", run: () => s.setViewMode("3d") },
      { id: "three-nordic", title: "3D: Nordic shading", group: "View", run: () => s.setThreeMode("nordic") },
      { id: "three-schematic", title: "3D: Schematic shading", group: "View", run: () => s.setThreeMode("schematic") },
      { id: "drawer-project", title: "Open Project drawer", group: "Panels", run: () => s.setActivePanel("project") },
      { id: "panel-views", title: "Open Views panel", group: "Panels", run: () => s.setActivePanel("views") },
      { id: "panel-issues", title: "Open Issues", group: "Panels", run: () => s.openIssues(null) },
      { id: "ws-design", title: "Workspace: Design", group: "Workspace", run: () => s.setActiveWorkspace("design") },
      { id: "ws-analyze", title: "Workspace: Analyze", group: "Workspace", run: () => s.setActiveWorkspace("analyze") },
      { id: "ws-document", title: "Workspace: Document", group: "Workspace", run: () => s.setActiveWorkspace("document") },
      { id: "lens-none", title: "Lens: Normal", group: "Lens", run: () => s.setActiveLens("none") },
      { id: "lens-air", title: "Lens: Air", group: "Lens", run: () => s.setActiveLens("air") },
      { id: "lens-water", title: "Lens: Water", group: "Lens", run: () => s.setActiveLens("water") },
      { id: "lens-thermal", title: "Lens: Thermal", group: "Lens", run: () => s.setActiveLens("thermal") },
      { id: "lens-vapor", title: "Lens: Vapour (permeance)", group: "Lens", run: () => s.setActiveLens("vapor") },
      { id: "run-checks", title: "Run checks (reload model)", group: "Model", disabled: !engineReady, run: () => void s.reload() },
      { id: "reader-engineering", disabled: !engineReady, title: "Engineering calculations", group: "Model", run: () => s.setDetailView("engineering") },
      { id: "reader-building-science", disabled: !engineReady, title: "Building science (energy, glazing, condensation)", group: "Model", run: () => s.setDetailView("building-science") },
      { id: "reader-space", disabled: !engineReady, title: "Space & dimensions", group: "Model", run: () => s.setDetailView("space") },
      { id: "reader-assembly", disabled: !engineReady, title: "Assembly details (transitions)", group: "Model", run: () => s.setDetailView("assembly") },
      { id: "reader-bom", disabled: !engineReady, title: "Bill of materials", group: "Model", run: () => s.setDetailView("bom") },
      { id: "reader-circuits", disabled: !engineReady, title: "Circuits (panel schedule)", group: "Model", run: () => s.setDetailView("circuits") },
      { id: "reader-lighting", disabled: !engineReady, title: "Lighting (luminaire schedule)", group: "Model", run: () => s.setDetailView("lighting") },
      { id: "reader-plumbing", disabled: !engineReady, title: "Plumbing (riser, fixture units)", group: "Model", run: () => s.setDetailView("plumbing") },
      { id: "reader-data", disabled: !engineReady, title: "Data (low-voltage schedule)", group: "Model", run: () => s.setDetailView("data") },
      { id: "reader-estimate", disabled: !engineReady, title: "Estimate (priced rows, bid ladder)", group: "Model", run: () => s.setDetailView("estimate") },
      { id: "documents-drawings", title: "Drawings (the permit set)", group: "Model", run: () => s.openDocuments("drawings") },
      { id: "documents-notes", disabled: !engineReady, title: "Notes (design and product notes)", group: "Model", run: () => s.openDocuments("notes") },
      { id: "documents-reports", title: "Reports (engineering, building science, space, trades…)", group: "Model", run: () => s.openDocuments("reports") },
      { id: "show-everything", title: "Show everything (clear visibility filters)", group: "Isolate", run: s.showEverything },
      // The site surface replaces the whole workbench rather than opening over it.
      { id: "site-board", title: "Open site board (visits, what is ready)", group: "Site", disabled: !engineReady,
        run: () => { s.setSitePage("board"); s.setSurface("site"); } },
      { id: "site-inspections", title: "Open inspections", group: "Site", disabled: !engineReady,
        run: () => { s.setSitePage("inspections"); s.setSurface("site"); } },
    ]
      // The published build does not offer every reader (state/public.ts): a palette entry for
      // a page that is not there is a dead end you can still type your way into.
      .filter((command) => !command.id.startsWith("reader-")
        || !HIDDEN_REPORTS.has(command.id.slice("reader-".length)));
    // A group toggle flips every trade in it (a mixed group turns fully on).
    for (const group of TRADE_GROUPS) {
      list.push({
        id: `group-${group.id}`, title: `Toggle ${group.label} visibility`, group: "Isolate",
        run: () => s.setTradesVisible(group.trades.flatMap(visibilityKeysOf),
          groupState(group.id, visibleTrades) !== "on"),
      });
    }
    // Keys, not trades: `framing` splits into the sticks and the sheathing.
    for (const key of ALL_VISIBILITY_KEYS) {
      list.push({
        id: `trade-${key}`, title: `Toggle ${visibilityKeyLabel(key).toLowerCase()} visibility`,
        group: "Isolate", run: () => s.setTradeVisible(key, !visibleTrades[key]),
      });
    }
    return list;
    // `s` is read for its actions, which are stable; the flags below are what the list reads.
  }, [canEdit, editing, editAvailable, engineReady, hasModel, visibleTrades, canFlipHinge]);
}
