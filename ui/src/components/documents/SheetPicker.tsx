import { useEffect, useRef, useState } from "react";
import type { SheetEntry } from "../../engine/EngineClient";
import { Icon } from "../../icons/Icon";
import { SheetIndex, SheetRow, visibleSheets } from "./SheetIndex";

interface PickerProps {
  sheets: readonly SheetEntry[];
  current: string | null;
  /** Sheet numbers, most recent first. */
  recent: readonly string[];
  onPick: (number: string) => void;
  autoFocus?: boolean;
}

/** Search, recent sheets, then the whole index: the phone's way into a 60-sheet set. */
export function SheetPickerPanel({ sheets, current, recent, onPick, autoFocus }: PickerProps) {
  const [filter, setFilter] = useState("");
  const recentSheets = recent
    .map((number) => sheets.find((sheet) => sheet.number === number))
    .filter((sheet): sheet is SheetEntry => sheet !== undefined);
  return (
    <div className="doc-picker-panel">
      <label className="doc-picker-search">
        <Icon name="search" size={18} />
        <input
          type="search"
          value={filter}
          autoFocus={autoFocus}
          placeholder="Sheet number or title"
          aria-label="Search sheets"
          onChange={(event) => setFilter(event.target.value)}
          // Enter takes the first row shown, so "a102⏎" opens A-102.
          onKeyDown={(event) => {
            if (event.key !== "Enter" || !filter.trim()) return;
            const first = visibleSheets(sheets, filter)[0];
            if (first) onPick(first.number);
          }}
        />
      </label>
      {!filter.trim() && recentSheets.length > 0 && (
        <section aria-label="Recent sheets">
          <h4 className="doc-list-group-title">Recent</h4>
          {recentSheets.map((sheet) => (
            <SheetRow key={sheet.number} sheet={sheet} current={sheet.number === current}
              onPick={onPick} />
          ))}
        </section>
      )}
      <SheetIndex sheets={sheets} current={current} onPick={onPick} filter={filter}
        className="doc-list doc-picker-list" />
    </div>
  );
}

const FOCUSABLE = "button:not([disabled]), input:not([disabled]), [href], [tabindex]:not([tabindex='-1'])";

/** aria-modal promises focus stays inside: wrap Tab at the ends. */
function trapTab(event: KeyboardEvent, root: HTMLElement | null): void {
  const items = root ? [...root.querySelectorAll<HTMLElement>(FOCUSABLE)] : [];
  if (!items.length) return;
  const first = items[0];
  const last = items[items.length - 1];
  const at = document.activeElement;
  const inside = !!root && root.contains(at);
  if (event.shiftKey && (at === first || !inside || at === root)) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && (at === last || !inside)) {
    event.preventDefault();
    first.focus();
  }
}

/** The picker as a full-height sheet over the reader; Escape or the close button dismisses. */
export function SheetPickerDialog({ open, onClose, ...panel }: PickerProps & {
  open: boolean;
  onClose: () => void;
}) {
  const opener = useRef<Element | null>(null);
  const dialog = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    opener.current = document.activeElement;
    dialog.current?.focus();
    // Capture, and stop it: the app's own Escape would close the whole reader.
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.stopPropagation();
        onClose();
      } else if (event.key === "Tab") {
        trapTab(event, dialog.current);
      }
    };
    window.addEventListener("keydown", onKey, true);
    return () => {
      window.removeEventListener("keydown", onKey, true);
      // Hand focus back to the sheet button, not to the top of the document.
      (opener.current as HTMLElement | null)?.focus?.();
    };
  }, [open, onClose]);
  if (!open) return null;
  return (
    // Focus lands on the dialog, not the search box: a phone keyboard would cover the recents.
    <div className="doc-picker" role="dialog" aria-modal="true" aria-label="Choose a sheet"
      ref={dialog} tabIndex={-1}>
      <div className="doc-picker-head">
        <span className="workbench-title">Sheets</span>
        <span className="spacer" style={{ flex: 1 }} />
        <button className="btn icon-btn" onClick={onClose} aria-label="Close sheet picker">
          <Icon name="close" size={18} />
        </button>
      </div>
      <SheetPickerPanel {...panel}
        onPick={(number) => { panel.onPick(number); onClose(); }} />
    </div>
  );
}
