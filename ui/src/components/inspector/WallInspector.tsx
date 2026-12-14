import { useStore } from "../../state/store";
import type { Model, Wall } from "../../model/types";
import { formatFtIn, wallLength } from "../../model/geometry";
import { CondensationPlot, SectionCard } from "../SectionCard";
import { Provenance } from "../Provenance";
import { WallPinControls } from "./WallPinControls";
import { EditFields } from "./EditFields";

// Read first, edit second: what the wall is and what it connects to (size, section, junctions,
// hosted openings), then the controls that change it, then the Glaser plot. Only the controls
// lock (review mode, params-generated wall): following a junction or an opening is navigation.
export function WallInspector({ model, w, onShowDetails }: {
  model: Model; w: Wall; onShowDetails: (key: string) => void;
}) {
  const select = useStore((s) => s.select);
  const setHover = useStore((s) => s.setHover);
  const applyOps = useStore((s) => s.applyOps);
  const toast = useStore((s) => s.toast);
  const setWorkbench = useStore((s) => s.setWorkbench);
  // Which derived boundary conditions this wall participates in (→ 11b transition details).
  // Deduped by key, because that is the granularity the engine draws at: a wall meeting the
  // same roof at two openings is one detail, not two. Each key gets its own button so the
  // viewer opens on *that* junction rather than the first one in the index.
  const conditions = [...new Map((model.conditions ?? [])
    .filter((c) => c.elements.includes(w.tag))
    .map((c) => [c.key, c] as const)).values()];
  const hosted = model.openings.filter((o) => o.host === w.tag);
  const confirmed = w.assembly && w.assembly !== "UNCONFIGURED";
  const assemblies = model.catalog?.assemblies ?? [];
  const thickness = w.layers.reduce((sum, layer) => sum + layer.thickness_m, 0);
  const condensation = model.building_science?.condensation.find((item) => item.assembly === w.assembly);
  const assignAssembly = async (tag: string) => {
    const ok = await applyOps([
      { op: "update", type: w.kind ?? "Wall", tag: w.tag, fields: { assembly: tag } },
    ]);
    if (ok) toast(`${w.tag} → ${tag}`);
  };

  return (
    <div>
      <h3>Wall · {w.tag}</h3>
      <div className="kv">
        <span className="k">Length</span>
        <span>{formatFtIn(wallLength(w))}</span>
        <span className="k">Height</span>
        <span>{formatFtIn(w.z1_m - w.z0_m)}</span>
        <span className="k">Thickness</span>
        <span>{formatFtIn(thickness)}</span>
        <span className="k">Assembly</span>
        <span>{w.assembly || "—"} {!confirmed && <span className="badge confirm">confirm</span>}</span>
        <span className="k">Storey</span>
        <span>{w.storey}</span>
        <span className="k">Members</span>
        <span>{w.members.length}</span>
      </div>
      <div style={{ height: 8 }} />
      <SectionCard layers={w.layers} title={w.assembly || "Assembly"} />
      {conditions.length > 0 && (
        <div style={{ marginTop: 6, display: "flex", flexWrap: "wrap", gap: 4 }}>
          {conditions.map((c) => (
            <button key={c.key} className="btn" onClick={() => onShowDetails(c.key)} title={c.key}>
              {conditions.length === 1 ? "View junction detail…" : `Detail · ${c.kind}`}
            </button>
          ))}
        </div>
      )}
      <div style={{ marginTop: 8 }}>
        <span className="muted">Openings hosted: </span>
        {hosted.length === 0 ? <span className="muted">none</span> : hosted.map((o) => (
          <button key={o.uid} className="badge" onClick={() => select("opening", o.uid)}
            onMouseEnter={() => setHover(o.uid)} onMouseLeave={() => setHover(null)}
            style={{ marginRight: 4, cursor: "pointer" }}>
            {o.tag}
          </button>
        ))}
      </div>
      <Provenance p={w.provenance} />

      {/* Opens the assembly workbench, which gates its own writes: navigation, so never locked. */}
      <div style={{ margin: "12px 0 6px" }}>
        <button className="btn" onClick={() => setWorkbench("assembly")}>Edit assembly…</button>
      </div>
      <EditFields>
        {/* The picker gets a labelled field of its own: a <select> cannot shrink below its
            widest option, and inside a kv grid cell that starved the key column to 0px. */}
        {assemblies.length > 0 && (
          <label className="field-label">
            <span className="field-label-head">Change assembly</span>
            <span>
              <select value={w.assembly || ""} onChange={(e) => void assignAssembly(e.target.value)}>
                {!w.assembly && <option value="">—</option>}
                {assemblies.map((a) => <option key={a.tag} value={a.tag}>{a.tag}</option>)}
              </select>
            </span>
          </label>
        )}
        <WallPinControls model={model} w={w} />
      </EditFields>
      {condensation && <CondensationPlot profile={condensation} />}
    </div>
  );
}
