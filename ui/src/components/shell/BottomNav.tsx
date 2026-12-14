import { useStore } from "../../state/store";
import { Icon } from "../../icons/Icon";
import { PANELS } from "../../state/panels";
import type { IconName } from "../../icons/names";
import { PanelRailItem } from "./PanelRailItem";
import { toggleMeasureTool } from "./measureAction";
import { DOCUMENTS_DESTINATION, MEASURE_TOOL, SITE_DESTINATION } from "./navigationConfig";

/**
 * The phone-class replacement for the navigation rail: five reading destinations,
 * Find · Views · Measure · Docs · Site. The phone case is reading a drawing in the field, so
 * Issues rides in the header as a status button and Project and Edit sit in More.
 *
 * Separate component rather than a restyled rail: different DOM, different orientation,
 * different focus order. Rendering both and hiding one would duplicate ids and leave a
 * hidden nav in the tab order.
 */
export function BottomNav() {
  const model = useStore((s) => s.model);
  const tool = useStore((s) => s.tool);
  const engineReady = useStore((s) => s.engineReady);
  const detailView = useStore((s) => s.detailView);
  const openDocuments = useStore((s) => s.openDocuments);
  const paletteOpen = useStore((s) => s.commandPaletteOpen);
  const setCommandPaletteOpen = useStore((s) => s.setCommandPaletteOpen);
  const documentsOpen = detailView === "documents";
  const views = PANELS.find((p) => p.id === "views")!;

  return (
    <nav className="bottom-nav" aria-label="Destinations">
      <NavButton icon="search" label="Find" hint="Find rooms, tags, sheets and notes"
        active={paletteOpen} onClick={() => setCommandPaletteOpen(!paletteOpen)} />
      <PanelRailItem panel={views} badge={0} badgeIsError={false} />
      <NavButton icon={MEASURE_TOOL.icon} label={MEASURE_TOOL.label} hint={MEASURE_TOOL.hint}
        active={tool === "measure"} disabled={!model} onClick={toggleMeasureTool} />
      <NavButton icon={DOCUMENTS_DESTINATION.icon} label="Docs" hint={DOCUMENTS_DESTINATION.hint}
        active={documentsOpen}
        onClick={() => (documentsOpen ? useStore.getState().closeReader() : openDocuments())} />
      <NavButton icon={SITE_DESTINATION.icon} label={SITE_DESTINATION.label} hint={SITE_DESTINATION.hint}
        disabled={!engineReady} onClick={() => useStore.getState().setSurface("site")} />
    </nav>
  );
}

function NavButton({ icon, label, hint, active = false, disabled = false, onClick }: {
  icon: IconName;
  label: string;
  hint: string;
  active?: boolean;
  disabled?: boolean;
  onClick: () => void;
}) {
  return (
    <button className={`rail-item${active ? " active" : ""}`} aria-pressed={active}
      title={hint} disabled={disabled} onClick={onClick}>
      <span className="rail-indicator"><Icon name={icon} size={22} /></span>
      <span className="rail-label">{label}</span>
    </button>
  );
}
