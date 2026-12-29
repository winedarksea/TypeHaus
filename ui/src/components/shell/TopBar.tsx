import { useStore } from "../../state/store";
import { hasOptions } from "../../state/variants";
import { optionsCount } from "../../model/variantPrice";
import { useIsCompact } from "../../hooks/useBreakpoint";
import { useCanEdit } from "../../hooks/useCanEdit";
import { Icon } from "../../icons/Icon";
import { OverflowMenu } from "./OverflowMenu";
import { HouseMenu } from "./HouseMenu";
import { EditToggle } from "./EditToggle";
import { IssuesStatusButton } from "./IssuesStatusButton";
import { REPORTS, VIEW_MODES } from "./navigationConfig";
import type { PwaState } from "../../pwa/register";
import type { ViewMode } from "../../state/vocabulary";
import { fsAccessSupported } from "../../engine/openHouse";
import { BUNDLED_HOUSES } from "../../engine/bundledHouses.mjs";
import { PWA_STANDALONE } from "../../state/houseUrl";

/**
 * The top app bar: identity and location on the left, a visible Find in the middle, the view
 * switch and the explicit Edit action on the right. Undo/redo appear only while editing —
 * review is the default, and a reviewer has nothing to undo.
 */
export function TopBar({ pwa }: { pwa: PwaState }) {
  const model = useStore((s) => s.model);
  const offline = useStore((s) => s.offline);
  const offlineHouse = useStore((s) => s.offlineHouse);
  const bundledHouse = useStore((s) => s.bundledHouse);
  const switchHouse = useStore((s) => s.switchHouse);
  const openOfflineHouse = useStore((s) => s.openOfflineHouse);
  const setCommandPaletteOpen = useStore((s) => s.setCommandPaletteOpen);
  const detailView = useStore((s) => s.detailView);
  const setDetailView = useStore((s) => s.setDetailView);
  const viewMode = useStore((s) => s.viewMode);
  const setViewMode = useStore((s) => s.setViewMode);
  const isCompact = useIsCompact();
  const canEdit = useCanEdit();
  const undo = useStore((s) => s.undo);
  const redo = useStore((s) => s.redo);
  const options = useStore(hasOptions);
  const picked = useStore((s) => s.variantPicks.length);
  const optionsOpen = useStore((s) => s.activePanel === "options");
  const setActivePanel = useStore((s) => s.setActivePanel);

  const activeReport = REPORTS.find((r) => r.id === detailView);

  return (
    <header className="topbar">
      {/* On a phone the wordmark yields to the breadcrumb: which storey you are on is
          navigational, the app's own name is not. */}
      {!isCompact && <span className="title">Type:Haus</span>}

      {/* Project name only. The active storey is already stated on the canvas and in Views. */}
      <nav className="breadcrumb" aria-label="Project">
        {PWA_STANDALONE ? (
          <HouseMenu
            name={model?.project.name ?? offlineHouse ?? "—"}
            houses={BUNDLED_HOUSES}
            current={bundledHouse}
            onSwitch={switchHouse}
            onOpenFolder={fsAccessSupported() ? () => void openOfflineHouse() : undefined}
          />
        ) : (
          <span className="crumb-current">{model?.project.name ?? "—"}</span>
        )}
      </nav>

      {/* A phone reaches this through More; the canvas pill says what is showing. */}
      {!isCompact && options && (
        <button className={`btn options-trigger${picked || optionsOpen ? " active" : ""}`}
          onClick={() => setActivePanel("options")} aria-expanded={optionsOpen}
          title="Choose options for this house">
          {optionsCount(picked)}
        </button>
      )}

      {/* The standalone app always runs here, so on a phone the house name takes the room. */}
      {offline && !(PWA_STANDALONE && isCompact) && (
        <span className="badge-local" title={bundledHouse
          ? "Running in this browser tab. Nothing is uploaded. Editing needs the local install."
          : "Running in this browser tab. Your folder is read from your computer and is not changed or uploaded. Editing needs the local install."}>
          In your browser
        </span>
      )}

      <div className="spacer" />

      {/* A field that looks like one, not a magnifier: rooms, tags, sheets and notes are
          found here (the palette is its dropdown). On a phone Find is a bottom-bar slot. */}
      {!isCompact && (
        <button className="find-field" onClick={() => setCommandPaletteOpen(true)}
          title="Find rooms, tags, products, sheets, notes and commands (⌘K)">
          <Icon name="search" size={16} />
          <span className="find-field-placeholder">Find room, tag, sheet…</span>
          <kbd className="find-field-kbd">⌘K</kbd>
        </button>
      )}

      <div className="spacer" />

      {isCompact && <IssuesStatusButton />}

      {/* The readers live in the Documents hub; the bar keeps only the readout of which one
          is open, since the hub's own Back is offscreen while one is. */}
      {!isCompact && activeReport && (
        <button
          className="btn reports-trigger active"
          onClick={() => setDetailView("none")}
          title={`${activeReport.label} — back to the canvas`}
        >
          <Icon name={activeReport.icon} size={18} />
          {activeReport.label}
        </button>
      )}

      <div className="seg-group" role="group" aria-label="View mode">
        {VIEW_MODES.filter((mode) => !(isCompact && mode.id === "split")).map((mode) => (
          <button
            key={mode.id}
            className={`seg-btn${viewMode === mode.id ? " active" : ""}`}
            onClick={() => setViewMode(mode.id as ViewMode)}
            aria-pressed={viewMode === mode.id}
            title={mode.hint}
          >
            <Icon name={mode.icon} size={18} />
            {!isCompact && <span className="seg-btn-label">{mode.label}</span>}
          </button>
        ))}
      </div>

      {!isCompact && <EditToggle />}
      {!isCompact && canEdit && (
        <>
          <button className="btn icon-btn" onClick={() => void undo()} title="Undo (⌘Z)">
            <Icon name="undo" />
          </button>
          <button className="btn icon-btn" onClick={() => void redo()} title="Redo (⇧⌘Z)">
            <Icon name="redo" />
          </button>
        </>
      )}

      <OverflowMenu pwa={pwa} compact={isCompact} />
    </header>
  );
}
