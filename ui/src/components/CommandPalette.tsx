import { useEffect, useMemo, useRef, useState } from "react";
import { useStore } from "../state/store";
import { rankFind, type FindEntry } from "../model/findIndex";
import { loadFindRecents, pushFindRecent, type FindRecent } from "../state/findRecents";
import { goToFindTarget, useFindIndex } from "./find/useFindIndex";
import { usePaletteCommands, type PaletteCommand } from "./find/usePaletteCommands";

// Find (⌘K): rooms, element tags, products, sheets and notes first, commands after
// (model/findIndex.ts ranks them). Recent destinations are kept per house; recent commands
// per session.
const commandEntry = (c: PaletteCommand): FindEntry => ({
  id: `cmd:${c.id}`, title: c.title, group: c.group, keys: [], text: "",
  target: { kind: "command", id: c.id }, disabled: c.disabled,
});

export function CommandPalette() {
  const open = useStore((s) => s.commandPaletteOpen);
  const setOpen = useStore((s) => s.setCommandPaletteOpen);
  const recentCommands = useStore((s) => s.recentCommands);
  const pushRecentCommand = useStore((s) => s.pushRecentCommand);
  const house = useStore((s) => s.model?.project.name ?? null);

  const commands = usePaletteCommands();
  const destinations = useFindIndex(open);
  const [recents, setRecents] = useState<FindRecent[]>([]);
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  const commandById = useMemo(() => new Map(commands.map((c) => [c.id, c])), [commands]);
  const commandEntries = useMemo(() => commands.map(commandEntry), [commands]);

  // `recentCount` is how many leading rows are recents, so the header counts what is shown.
  const { results, recentCount } = useMemo(() => {
    if (query.trim()) return { results: rankFind(query, [...destinations, ...commandEntries]), recentCount: 0 };
    // Empty query: where you went last in this house, then recent commands, then every command.
    const live = new Set(destinations.map((d) => d.id));
    const places: FindEntry[] = recents
      .filter((r) => r.target.kind !== "element" || live.has(r.id))
      .map((r) => ({ ...r, keys: [], text: "" }));
    const recentCmds = recentCommands.map((id) => commandById.get(id)).filter((c): c is PaletteCommand => !!c);
    const rest = commands.filter((c) => !recentCommands.includes(c.id));
    return {
      results: [...places, ...[...recentCmds, ...rest].map(commandEntry)] as FindEntry[],
      recentCount: places.length + recentCmds.length,
    };
  }, [query, destinations, commandEntries, recents, recentCommands, commandById, commands]);

  useEffect(() => {
    if (open) {
      setQuery("");
      setActive(0);
      setRecents(house ? loadFindRecents(house) : []);
      // Focus after the modal paints.
      requestAnimationFrame(() => inputRef.current?.focus());
    }
  }, [open, house]);

  useEffect(() => setActive(0), [query]);

  if (!open) return null;

  const choose = (entry: FindEntry | undefined) => {
    if (!entry || entry.disabled) return;
    setOpen(false);
    if (entry.target.kind === "command") {
      pushRecentCommand(entry.target.id);
      commandById.get(entry.target.id)?.run();
      return;
    }
    if (house) setRecents(pushFindRecent(house, entry));
    goToFindTarget(entry.target);
  };

  return (
    <div className="cmdk-backdrop" onClick={() => setOpen(false)}>
      <div className="cmdk" onClick={(e) => e.stopPropagation()} role="dialog" aria-label="Find">
        <input
          ref={inputRef}
          className="cmdk-input"
          placeholder="Find a room, tag, product, sheet or note — or a command…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "ArrowDown") {
              e.preventDefault();
              setActive((a) => Math.min(results.length - 1, a + 1));
            } else if (e.key === "ArrowUp") {
              e.preventDefault();
              setActive((a) => Math.max(0, a - 1));
            } else if (e.key === "Enter") {
              e.preventDefault();
              choose(results[active]);
            } else if (e.key === "Escape") {
              e.preventDefault();
              setOpen(false);
            }
          }}
        />
        <div className="cmdk-list">
          {results.length === 0 && <div className="cmdk-empty muted">Nothing matches</div>}
          {recentCount > 0 && <div className="cmdk-section">Recent</div>}
          {results.map((entry, i) => (
            <button
              key={entry.id}
              className={`cmdk-item${i === active ? " active" : ""}${entry.disabled ? " disabled" : ""}`}
              onMouseEnter={() => setActive(i)}
              onClick={() => choose(entry)}
              disabled={entry.disabled}
            >
              <span className="cmdk-group">{entry.group}</span>
              <span className="cmdk-title">{entry.title}</span>
              {entry.target.kind === "command" && commandById.get(entry.target.id)?.shortcut &&
                <span className="cmdk-shortcut">{commandById.get(entry.target.id)!.shortcut}</span>}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
