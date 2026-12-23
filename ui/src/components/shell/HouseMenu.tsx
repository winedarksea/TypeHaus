import { Menu, type MenuSection } from "../ui/Menu";
import { Icon } from "../../icons/Icon";

export interface HouseChoice {
  id: string;
  label: string;
}

/**
 * The house name in the top bar, as the menu that changes it. Takes a plain list, so a server
 * offering several houses can use it as well as the PWA's bundled ones.
 */
export function HouseMenu({ name, houses, current, onSwitch, onOpenFolder }: {
  name: string;
  houses: readonly HouseChoice[];
  /** Null when the open house is not in the list (a picked folder). */
  current: string | null;
  onSwitch: (id: string) => void;
  /** Omitted where the browser cannot open a folder. */
  onOpenFolder?: () => void;
}) {
  const sections: MenuSection[] = [{
    id: "houses",
    items: houses.map(({ id, label }) => ({
      id,
      label,
      selected: id === current,
      trailing: id === current ? "✓" : undefined,
      onSelect: () => { if (id !== current) onSwitch(id); },
    })),
  }];
  if (onOpenFolder) {
    sections.push({
      id: "folder",
      items: [{ id: "open-folder", label: "Open house folder…", icon: "folder", onSelect: onOpenFolder }],
    });
  }
  return (
    <Menu
      label="House"
      title={`${name} — switch house`}
      align="start"
      triggerClassName="btn house-menu-trigger"
      triggerContent={<>
        <span className="crumb-current">{name}</span>
        <Icon name="chevron-down" size={16} className="menu-trigger-caret" />
      </>}
      sections={sections}
    />
  );
}
