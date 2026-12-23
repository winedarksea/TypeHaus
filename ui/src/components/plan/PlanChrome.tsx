// Plan chrome: the things drawn *around* the model rather than from it — the background grid,
// the level selector, the current tool's hint line — plus the small graph predicates the editor
// asks about the wall network it just drew.
//
// Split out of components/Canvas2D.tsx with the rest of the presentational layer.
import { useMemo } from "react";
import { useStore } from "../../state/store";
import type { Model, PlanNode, Vec2, Wall } from "../../model/types";
import { deriveNodes, type Node as GeoNode } from "../../model/geometry";
import { activeLevelKey, levelsOf, ROOF_LEVEL_KEY, type Level } from "../../model/levels";
import { useIsCompact } from "../../hooks/useBreakpoint";

// The tape has its own card (MeasureCard.tsx); this covers the authoring tools.
export function ToolHint({ tool, draft, assembly, assemblies, onAssembly, onSplit }: {
  tool: string;
  draft: boolean;
  assembly: string | null;
  assemblies: string[];
  onAssembly: (tag: string) => void;
  onSplit: (() => void) | null;
}) {
  const hints: Record<string, string> = {
    wall: draft ? "Tap the next corner · Shift = ortho · type a length for exact · Esc ends" : "Tap to start a wall (snaps to nodes / grid)",
    opening: "Tap a wall to place a window or door",
    room: "Tap inside an enclosed area to claim a room",
    stair: "Tap on a floor to add a stair up to the next level",
    dimension: "Tap a wall, then type its new length",
  };
  const titles: Record<string, string> = { dimension: "Resize wall" };
  return (
    <div>
      <div style={{ fontWeight: 600, textTransform: "capitalize", marginBottom: 4 }}>{titles[tool] ?? `${tool} tool`}</div>
      <div className="muted">{hints[tool]}</div>
      {tool === "wall" && assembly != null && (
        <label style={{ display: "block", marginTop: 6, fontSize: 12 }}>Assembly{" "}
          <select value={assembly} onChange={(e) => onAssembly(e.target.value)}>
            {assemblies.map((a) => <option key={a} value={a}>{a}</option>)}
          </select>
        </label>
      )}
      {tool === "dimension" && onSplit && (
        <button className="btn" style={{ marginTop: 6 }} onClick={onSplit}>Split at midpoint</button>
      )}
    </div>
  );
}

// A draggable wall endpoint. Captures the pointer so the drag survives leaving the circle.
/** The plan's zoom range, px/m. */
export const PLAN_SCALE_MIN = 8;
export const PLAN_SCALE_MAX = 2000;

export function clampScale(s: number): number {
  return Math.min(PLAN_SCALE_MAX, Math.max(PLAN_SCALE_MIN, s));
}

export function BackgroundGrid({ view }: { view: { scale: number; tx: number; ty: number } }) {
  const ftPx = view.scale * 0.3048;
  if (ftPx < 6) return <rect width="100%" height="100%" fill="none" />;
  const size = ftPx;
  const id = "grid";
  return (
    <>
      <defs>
        <pattern id={id} width={size} height={size} patternUnits="userSpaceOnUse"
          patternTransform={`translate(${view.tx % size},${view.ty % size})`}>
          <path d={`M ${size} 0 L 0 0 0 ${size}`} fill="none" stroke="var(--canvas-grid)" strokeWidth={1} />
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill={`url(#${id})`} />
    </>
  );
}

// The one level selector (the Views panel, rail, context bar and extents card no longer each
// state the level). One choice per LEVEL, never per storey: catlin's fourteen storeys are four
// floors, and the extra tags are the same floor of another structure — the garage, the porch,
// the north entry — which a plan wants drawn WITH the house, not beside it (→ model/levels.ts).
// Tabs where there is width; on a phone one large, named native select, whose OS picker is
// the most reachable list a thumb gets.
export function LevelSelector({ model }: { model: Model }) {
  const activeStorey = useStore((s) => s.activeStorey);
  const setActiveStorey = useStore((s) => s.setActiveStorey);
  const isCompact = useIsCompact();
  const levels = useMemo(() => levelsOf(model), [model]);
  const active = activeLevelKey(model, activeStorey);
  if (levels.length <= 1) return null;
  const alsoDrawn = (l: Level) => l.storeys.length > 1
    ? `Also drawn here: ${l.storeys.filter((t) => t !== l.key).join(", ")}` : undefined;
  if (isCompact) {
    return (
      <label className="level-select">
        <span className="level-select-caption">Level</span>
        <select value={active ?? ""} onChange={(e) => setActiveStorey(e.target.value || null)}>
          {levels.map((l) => <option key={l.key} value={l.key}>{levelName(l.key)}</option>)}
        </select>
      </label>
    );
  }
  return (
    <div className="seg-group level-tabs" role="group" aria-label="Level">
      {levels.map((l) => (
        <button key={l.key} className={`seg-btn${active === l.key ? " active" : ""}`}
          aria-pressed={active === l.key} onClick={() => setActiveStorey(l.key)} title={alsoDrawn(l)}>
          {levelName(l.key)}
        </button>
      ))}
    </div>
  );
}

/** A level's display name: its key, capitalised ("main" → "Main"). */
export function levelName(key: string): string {
  if (key === ROOF_LEVEL_KEY) return "Roof";
  return key ? key[0].toUpperCase() + key.slice(1) : key;
}

export function openEndKeys(walls: Wall[]): Set<string> {
  const nodes = deriveNodes(walls);
  const open = new Set<string>();
  for (const n of nodes.values()) if (n.walls.length < 2) open.add(n.id);
  return open;
}

// Whether the two walls meeting at a derived node are (near-)collinear — a healable joint.
export function collinearAt(n: GeoNode, model: Model): boolean {
  if (n.walls.length !== 2) return false;
  const dirs: Vec2[] = [];
  for (const uid of n.walls) {
    const w = model.walls.find((x) => x.uid === uid);
    if (!w) return false;
    const [a, b] = w.axis;
    const far: Vec2 = Math.hypot(a[0] - n.p[0], a[1] - n.p[1]) < 1e-4 ? b : a;
    const dx = far[0] - n.p[0];
    const dy = far[1] - n.p[1];
    const len = Math.hypot(dx, dy) || 1;
    dirs.push([dx / len, dy / len]);
  }
  const cross = dirs[0][0] * dirs[1][1] - dirs[0][1] * dirs[1][0];
  return Math.abs(cross) < 0.02;
}

export function nodeTagMatches(tag: string, world: Vec2, nodes: PlanNode[]): boolean {
  const n = nodes.find((x) => x.tag === tag);
  return n ? Math.hypot(n.x_m - world[0], n.y_m - world[1]) < 1e-4 : false;
}
