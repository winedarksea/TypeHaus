import type { Ref } from "react";
import type { SheetEntry } from "../../engine/EngineClient";
import { groupSheets } from "../../model/sheets";

/** Sheets whose number, title or a view's title contains `filter` (case-insensitive); all when it is blank. */
export function matchSheets(sheets: readonly SheetEntry[], filter: string): SheetEntry[] {
  const needle = filter.trim().toLowerCase();
  if (!needle) return [...sheets];
  return sheets.filter((sheet) =>
    sheet.number.toLowerCase().includes(needle) || sheet.title.toLowerCase().includes(needle)
    || (sheet.views ?? []).some((view) => view.title.toLowerCase().includes(needle)));
}

/** The matching sheets in the order the index shows them (NCS groups, then page). */
export function visibleSheets(sheets: readonly SheetEntry[], filter: string): SheetEntry[] {
  return groupSheets(matchSheets(sheets, filter)).flatMap((group) => group.sheets);
}

export function SheetRow({ sheet, current, onPick }: {
  sheet: SheetEntry;
  current: boolean;
  onPick: (number: string) => void;
}) {
  return (
    <button
      className={`doc-list-item${current ? " active" : ""}`}
      aria-current={current ? "true" : undefined}
      onClick={() => onPick(sheet.number)}
    >
      <span className="doc-list-item-number">{sheet.number}</span>
      {sheet.title}
      {current && <span className="doc-list-item-current">Current</span>}
    </button>
  );
}

/** The set grouped by NCS series, the current sheet marked. */
export function SheetIndex({ sheets, current, onPick, filter = "", listRef, className = "doc-list" }: {
  sheets: readonly SheetEntry[];
  current: string | null;
  onPick: (number: string) => void;
  filter?: string;
  listRef?: Ref<HTMLElement>;
  className?: string;
}) {
  const groups = groupSheets(matchSheets(sheets, filter));
  return (
    <nav className={className} aria-label="Sheet index" ref={listRef}>
      {groups.length === 0 && <p className="muted">No sheet matches “{filter.trim()}”.</p>}
      {groups.map((group) => (
        <div key={group.series}>
          <h4 className="doc-list-group-title">{group.label}</h4>
          {group.sheets.map((sheet) => (
            <SheetRow key={sheet.number} sheet={sheet} current={current === sheet.number}
              onPick={onPick} />
          ))}
        </div>
      ))}
    </nav>
  );
}
