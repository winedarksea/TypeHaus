import type { StoreState } from "../../state/store";
import { canEdit, canEnterEdit, EDIT_NEEDS_LOCAL } from "../../state/editMode";
import type { IconName } from "../../icons/names";
import type { MenuSection } from "../ui/Menu";
import { EDIT_TOOL_GROUPS } from "./navigationConfig";
import { hasBaseline } from "../../state/review";
import { countUnreviewed } from "../../model/reviewDecisions";

const unreviewedCount = (s: StoreState) =>
  hasBaseline(s.reviewChanges) ? countUnreviewed(s.reviewChanges.changes, s.reviewDecisions) : 0;

/**
 * The phone's More menu, ahead of the preferences: Project and the Edit mode the five-slot
 * bottom bar has no room for. The tools only appear once Edit is on, mirroring the rail.
 */
export function compactMoreSections(s: StoreState): MenuSection[] {
  const editable = canEdit(s);
  const sections: MenuSection[] = [
    {
      id: "project",
      label: "Project",
      items: [{
        id: "panel-project", label: "Project", icon: "folder" as IconName,
        hint: "House setup, hierarchy, assemblies, roof, details",
        selected: s.activePanel === "project", onSelect: () => s.setActivePanel("project"),
      }, ...(s.offline ? [] : [{
        // The review loop's Changes panel: the five-slot bottom bar has no room for it.
        id: "panel-changes", label: "Changes", icon: "checklist" as IconName,
        hint: "What changed since the last reviewed model",
        trailing: unreviewedCount(s) || undefined,
        selected: s.activePanel === "changes", onSelect: () => s.setActivePanel("changes"),
      }])],
    },
    {
      id: "edit",
      label: "Edit",
      items: [
        {
          id: "edit-toggle", label: editable ? "Done editing" : "Edit the model",
          icon: "edit" as IconName, selected: editable, // Offline stays tappable: setEditing explains.
          disabled: !canEnterEdit(s) && !s.offline,
          hint: canEnterEdit(s) ? undefined : s.offline ? EDIT_NEEDS_LOCAL : "The engine is still starting",
          onSelect: () => s.setEditing(!s.editing),
        },
        ...(editable ? [
          { id: "undo", label: "Undo", icon: "undo" as IconName, onSelect: () => { void s.undo(); } },
          { id: "redo", label: "Redo", icon: "redo" as IconName, onSelect: () => { void s.redo(); } },
        ] : []),
      ],
    },
  ];
  if (!editable) return sections;
  return [...sections, ...EDIT_TOOL_GROUPS.map((group) => ({
    id: `tools-${group.id}`,
    label: group.label,
    items: group.tools.map((t) => ({
      id: t.id, label: t.label, icon: t.icon, hint: t.hint,
      selected: s.tool === t.id, onSelect: () => s.setTool(t.id),
    })),
  }))];
}
