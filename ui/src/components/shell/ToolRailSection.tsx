import { useStore } from "../../state/store";
import { useCanEdit } from "../../hooks/useCanEdit";
import { Icon } from "../../icons/Icon";
import { Menu } from "../ui/Menu";
import { EDIT_TOOL_GROUPS, GROUP_OF_TOOL, type ToolGroupSpec } from "./navigationConfig";

/**
 * The authoring tools, as the rail's Edit-mode zone. The parent mounts it only in Edit mode
 * and scrolls it on its own, so the reading destinations above never scroll out at 1024×768.
 *
 * Multi-tool groups open through the shared Menu rather than a bespoke `.tool-flyout`: the
 * zone scrolls, so anything positioned inside it would clip on both axes (see Menu.place's
 * note). Menu positions in viewport coordinates and cannot be clipped by an ancestor.
 */
export function ToolRailSection() {
  const tool = useStore((s) => s.tool);
  const setTool = useStore((s) => s.setTool);
  const selection = useStore((s) => s.selection);
  const deleteSelection = useStore((s) => s.deleteSelection);
  const duplicateSelection = useStore((s) => s.duplicateSelection);
  const canEdit = useCanEdit();
  const canDuplicate = selection.kind === "opening" || selection.kind === "canvas_object";

  const activeGroup = GROUP_OF_TOOL[tool];

  const renderGroup = (group: ToolGroupSpec) => {
    const active = activeGroup === group.id;
    if (group.tools.length === 1) {
      return (
        <button
          key={group.id}
          className={`rail-item${active ? " active" : ""}`}
          title={group.tools[0].hint}
          disabled={!canEdit}
          aria-pressed={active}
          onClick={() => setTool(group.tools[0].id)}
        >
          <span className="rail-indicator"><Icon name={group.icon} size={22} /></span>
          <span className="rail-label">{group.label}</span>
        </button>
      );
    }

    return (
      <Menu
        key={group.id}
        label={group.label}
        title={group.label}
        placement="side"
        triggerClassName={`rail-item rail-menu-trigger${active ? " active" : ""}`}
        triggerContent={
          <>
            <span className="rail-indicator"><Icon name={group.icon} size={22} /></span>
            <span className="rail-label">{group.label}</span>
          </>
        }
        items={group.tools.map((t) => ({
          id: t.id,
          label: t.label,
          icon: t.icon,
          hint: t.hint,
          selected: tool === t.id,
          disabled: !canEdit,
          onSelect: () => setTool(t.id),
        }))}
      />
    );
  };

  return (
    <div className="rail-edit-section" role="group" aria-label="Edit tools">
      {EDIT_TOOL_GROUPS.map(renderGroup)}

      {selection.uid && canEdit && canDuplicate && (
        <button
          className="rail-item"
          title="Duplicate selected opening or placeable (⌘/Ctrl+D)"
          onClick={() => void duplicateSelection()}
        >
          <span className="rail-indicator"><Icon name="duplicate" size={22} /></span>
          <span className="rail-label">Copy</span>
        </button>
      )}
      {selection.uid && canEdit && (
        <button className="rail-item" title="Delete selected (Del)" onClick={() => void deleteSelection()}>
          <span className="rail-indicator"><Icon name="delete" size={22} /></span>
          <span className="rail-label">Delete</span>
        </button>
      )}
    </div>
  );
}
