import { useEffect, useState } from "react";
import type { Finding, Model, Stair } from "../model/types";
import { formatFtIn } from "../model/geometry";
import { useStore } from "../state/store";
import { findingsFor } from "../state/locate";
import { pickStair, rememberAppliedStair } from "../model/stairSelection";
import { EDIT_NEEDS_LOCAL } from "../state/editMode";

// The engine solves and grades a stair; this component writes its inputs and shows the
// engine's answer. It blocks nothing on a rule of its own: apply, then read the findings.
// When `focus` is passed (the inspector selected a specific stair on the canvas) the picker is
// hidden and the editor is pinned to that stair, so selecting a stair opens its own designer.
export function StairDesigner({ model, focus }: { model: Model; focus?: Stair }) {
  const stairs = model.stairs ?? [];
  const applyOps = useStore((state) => state.applyOps);
  const select = useStore((state) => state.select);
  const offline = useStore((state) => state.offline);
  const [selectedTag, setSelectedTag] = useState<string | null>(focus?.tag ?? null);
  const picked = focus ? null : pickStair(model, selectedTag);
  const stair = focus ?? picked?.stair;
  const [width, setWidth] = useState("");
  const [runDirection, setRunDirection] = useState<"x" | "y">("x");
  const [runReversed, setRunReversed] = useState(false);
  const [layout, setLayout] = useState<Stair["layout"]>("straight");
  const [turnDirection, setTurnDirection] = useState<"left" | "right">("left");
  const [winderCount, setWinderCount] = useState(0);
  const [landingDepth, setLandingDepth] = useState("");

  useEffect(() => {
    if (!stair) return;
    setSelectedTag(stair.tag);
    setWidth(formatFtIn(stair.width_m));
    setRunDirection(stair.run_direction);
    setRunReversed(stair.run_reversed);
    setLayout(stair.layout ?? "straight");
    setTurnDirection(stair.turn_direction ?? "left");
    setWinderCount(stair.winder_count);
    setLandingDepth(formatFtIn(stair.landing_depth_m ?? stair.width_m));
  }, [stair?.uid, stair?.width_m, stair?.run_direction, stair?.run_reversed, stair?.layout, stair?.turn_direction, stair?.winder_count, stair?.landing_depth_m]);

  const picker = (value: string) => <>
    <h3>Stair designer</h3>
    <select value={value} onChange={(event) => setSelectedTag(event.target.value)}>
      {!stairs.some((item) => item.tag === value) && <option value={value}>{value}</option>}
      {stairs.map((item) => <option key={item.tag} value={item.tag}>{item.tag} · {item.storey} → {item.to_storey}</option>)}
    </select>
  </>;
  if (picked?.unbuilt !== undefined) return <div style={{ marginTop: 16 }}>
    {picker(picked.unbuilt)}
    <UnbuiltStair model={model} tag={picked.unbuilt} />
  </div>;
  if (!stair) return null;
  const spiral = stair.layout === "spiral";
  const findings = findingsFor(model, stair.uid);

  const save = async () => {
    if (spiral) return;
    const ok = await applyOps([{
      op: "update", type: "Stair", tag: stair.tag,
      fields: { width, run_direction: runDirection, run_reversed: runReversed, layout,
        turn_direction: layout === "right_angle_winder" || layout.startsWith("u_")
          ? turnDirection : null,
        winder_count: layout === "right_angle_winder" ? winderCount : 0,
        landing_depth: layout.startsWith("u_") ? landingDepth : null },
    }]);
    if (!ok) return;
    rememberAppliedStair(stair);
    select("stair", stair.uid);
  };

  return <div style={{ marginTop: focus ? 0 : 16 }}>
    {!focus && picker(stair.tag)}
    {spiral ? <SpiralSummary stair={stair} /> : <>
    <div className="kv" style={{ marginTop: 6 }}>
      <span className="k">Floor-to-floor rise</span><span>{formatFtIn(stair.riser_count * stair.riser_height_m)}</span>
      <span className="k">Solve</span><span>{stair.riser_count} risers @ {formatFtIn(stair.riser_height_m)} · {formatFtIn(stair.going_depth_m)} tread</span>
    </div>
    <label style={{ display: "block", marginTop: 5 }}>Clear width <input value={width}
      onChange={(event) => setWidth(event.target.value)} /></label>
    <label style={{ display: "block", marginTop: 5 }}>Run direction <select value={runDirection}
      onChange={(event) => setRunDirection(event.target.value as "x" | "y")}>
      <option value="x">along X</option><option value="y">along Y</option>
    </select></label>
    <label style={{ display: "block", marginTop: 5 }}>Climb toward <select value={runReversed ? "reverse" : "forward"}
      onChange={(event) => setRunReversed(event.target.value === "reverse")}>
      <option value="forward">{runDirection === "x" ? "+X" : "+Y"}</option>
      <option value="reverse">{runDirection === "x" ? "−X" : "−Y"}</option>
    </select></label>
    <label style={{ display: "block", marginTop: 5 }}>Layout <select value={layout}
      onChange={(event) => setLayout(event.target.value as Stair["layout"])}>
      <option value="straight">straight</option><option value="u_split_landing">U · two landings + one step</option>
      <option value="u_level_landing">U · level turning landing</option>
      <option value="right_angle_winder">right angle · winders</option>
    </select></label>
    {layout.startsWith("u_") && <label style={{ display: "block", marginTop: 5 }}>Landing depth <input value={landingDepth}
      onChange={(event) => setLandingDepth(event.target.value)} /></label>}
    {(layout === "right_angle_winder" || layout.startsWith("u_")) && <label style={{ display: "block", marginTop: 5 }}>Turn <select value={turnDirection}
      onChange={(event) => setTurnDirection(event.target.value as "left" | "right")}><option value="left">left</option><option value="right">right</option>
    </select></label>}
    {layout === "right_angle_winder" && <label style={{ display: "block", marginTop: 5 }}>Winders <select value={winderCount}
      onChange={(event) => setWinderCount(Number(event.target.value))}>
      <option value={3}>three</option><option value={4}>four</option>
    </select></label>}
    <button className="btn" disabled={offline} style={{ marginTop: 7 }}
      title={offline ? EDIT_NEEDS_LOCAL : "Write the Stair inputs; the engine grades the result"}
      onClick={() => void save()}>{offline ? "Local install required" : "Apply stair"}</button>
    {model.checksPending && <div className="muted" style={{ marginTop: 6 }}>Checking…</div>}
    <StairFindings findings={findings} />
    <div className="muted" style={{ fontSize: 12, marginTop: 5 }}>
      Rise is derived from storey elevations. Applying re-resolves the stringers and treads in 2D and 3D.
    </div>
    </>}
  </div>;
}

/** An applied stair the engine could not build: what it said, and no other stair's numbers. */
export function UnbuiltStair({ model, tag }: { model: Model; tag: string }) {
  const picked = pickStair(model, tag);
  if (!picked || picked.stair) return null;
  return <>
    <div className="finding error" style={{ marginTop: 6 }}>
      {tag} could not be built from these inputs. Undo, or change them in the plan source.
    </div>
    {model.checksPending && <div className="muted" style={{ marginTop: 6 }}>Checking…</div>}
    <StairFindings findings={picked.findings} />
  </>;
}

function StairFindings({ findings }: { findings: Finding[] }) {
  return <>{findings.map((finding) => <div key={finding.key}
    style={{ marginTop: 5, padding: "4px 6px" }}
    className={`finding ${finding.tier}`}>{finding.message}</div>)}</>;
}

// A spiral is a bought kit: its tread count, centre and platform are one SpiralSpec in the
// plan source, so the straight-flight fields and rules above do not apply to it.
function SpiralSummary({ stair }: { stair: Stair }) {
  return <>
    <div className="kv" style={{ marginTop: 6 }}>
      <span className="k">Spiral kit</span>
      <span>{stair.riser_count} risers @ {formatFtIn(stair.riser_height_m)}</span>
      <span className="k">Clear width</span><span>{formatFtIn(stair.width_m)}</span>
      <span className="k">Tread at the walkline</span><span>{formatFtIn(stair.going_depth_m)}</span>
    </div>
    <div className="muted" style={{ fontSize: 12, marginTop: 5 }}>
      Edit the kit's SpiralSpec in the plan source. R311.7.10.1 is graded by the engine.
    </div>
  </>;
}
