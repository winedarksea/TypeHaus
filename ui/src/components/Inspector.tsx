import { Fragment, useEffect, useRef, useState } from "react";
import { useStore } from "../state/store";
import type { DoorTypeSpec, Model, Opening, Stair } from "../model/types";
import { formatFtIn, openingHostWall, openingStartFromCenter } from "../model/geometry";
import { DetailViewer } from "./DetailViewer";
import { StairDesigner, UnbuiltStair } from "./StairDesigner";
import { appliedStairTag } from "../model/stairSelection";
import { Provenance } from "./Provenance";
import { ProductRows } from "./ProductRows";
import { DoorFactsRows } from "./DoorFactsRows";
import { OpeningHandButtons } from "./OpeningHandButtons";
import { pieceProduct, productFor } from "../model/products";
import { FloorInspector, FootingBeddingInspector, LightRunInspector, MemberUidInspector, PanelingInspector, RoofInspector, SolarPanelInspector, SolidInspector } from "./DerivedInspectors";
import { locateUid } from "../state/locate";
import { useIsCompact } from "../hooks/useBreakpoint";
import { CompactInspector } from "./inspector/CompactInspector";
import { WallInspector } from "./inspector/WallInspector";
import { SelectionFindings } from "./inspector/SelectionFindings";
import { EditFields, EditLockContext } from "./inspector/EditFields";
import { useCanEdit } from "../hooks/useCanEdit";
import { AlarmInspector } from "./inspector/AlarmInspector";
import { CanvasObjectInspector } from "./inspector/CanvasObjectInspector";

// Strict contextual inspector (Phase 3): answers only "what can I change about the selected
// thing?" — hidden when nothing is selected. Extracted from the retired Sidebar; the
// dashboards + pickers now live in the ProjectDrawer. Resizable 320–400px.
const INSPECTOR_WIDTH_KEY = "typehaus.inspector-width";
const MIN_W = 320;
const MAX_W = 400;
/** Gutter between the panel and the shell's right edge — mirrors --gutter. */
const GUTTER_PX = 12;
/** The drawing must never be squeezed to a strip, whatever the viewport. */
const MIN_CANVAS_PX = 320;

function savedWidth(): number {
  try {
    const v = Number(window.localStorage.getItem(INSPECTOR_WIDTH_KEY));
    return Number.isFinite(v) && v >= MIN_W && v <= MAX_W ? v : MIN_W;
  } catch {
    return MIN_W;
  }
}

export function Inspector() {
  const model = useStore((s) => s.model);
  const selection = useStore((s) => s.selection);
  const setHover = useStore((s) => s.setHover);
  // The condition key the detail viewer should open at — the junction of the *selected* wall,
  // not whatever sorts first in the index. `null` = closed.
  const [detailKey, setDetailKey] = useState<string | null>(null);
  const [width, setWidth] = useState(savedWidth);
  const asideRef = useRef<HTMLElement>(null);
  const isCompact = useIsCompact();
  const select = useStore((s) => s.select);
  const canEdit = useCanEdit();
  const [dragging, setDragging] = useState(false);
  const widthRef = useRef(width);
  widthRef.current = width;

  useEffect(() => {
    if (!dragging) return;
    const onMove = (e: PointerEvent) => {
      // Measure the shell, not the window: the gutter varies per breakpoint, so a fixed offset
      // from the window edge would drift. Also cap against the canvas so a drag can never
      // squeeze the drawing away entirely.
      const shell = asideRef.current?.offsetParent?.getBoundingClientRect();
      const shellRight = shell?.right ?? window.innerWidth;
      const shellWidth = shell?.width ?? window.innerWidth;
      const maxWidth = Math.min(MAX_W, Math.max(MIN_W, shellWidth - MIN_CANVAS_PX));
      setWidth(Math.min(maxWidth, Math.max(MIN_W, shellRight - e.clientX - GUTTER_PX)));
    };
    const onUp = () => {
      setDragging(false);
      try {
        window.localStorage.setItem(INSPECTOR_WIDTH_KEY, String(widthRef.current));
      } catch {
        /* private browsing */
      }
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
    return () => {
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
    };
  }, [dragging]);

  const visible = model !== null && selection.uid !== null;

  // Publish the live width so chrome that must clear this panel can position off it — anything
  // anchored to the right edge reads --inspector-w rather than hardcoding the panel's minimum.
  //
  // Reverts to the token default while the panel is hidden: the reserved gutter is only
  // honest about a panel that is actually on screen.
  // `data-inspector-open` lets the issues drawer stop short of the docked panel (locator.css).
  useEffect(() => {
    const root = document.documentElement;
    if (!visible || isCompact) return;
    root.style.setProperty("--inspector-w", `${width}px`);
    root.dataset.inspectorOpen = "";
    return () => { root.style.removeProperty("--inspector-w"); delete root.dataset.inspectorOpen; };
  }, [width, visible, isCompact]);

  // Strict: no selection → no panel.
  if (!model || !selection.uid) return null;

  // A params-generated element has no writeback destination: every field edit and macro in
  // this panel would 422 on commit. Say so and disable the controls, rather than offering
  // affordances that can only fail. `editable === null` (no provenance captured) is unknown,
  // not forbidden — those panels stay live and fail at commit as before.
  const located = locateUid(model, selection.uid);
  const readOnly = located?.editable === false;

  const body = (
    <SelectionInspector
      model={model}
      kind={selection.kind}
      uid={selection.uid}
      onShowDetails={setDetailKey}
    />
  );
  // Each sub-inspector wraps only its write controls in <EditFields>, which reads this lock,
  // so navigation (junctions, hosted openings, schedule badges) works in review mode too.
  const guarded = (
    <EditLockContext.Provider value={readOnly || !canEdit}>
      <SelectionFindings model={model} uid={selection.uid} />
      {readOnly && <p className="inspector-readonly" role="note">
        Params-generated — edit {located?.source ?? "its source"} to change this.
      </p>}
      {body}
    </EditLockContext.Provider>
  );

  if (isCompact) {
    const title = located ? `${located.kind.replace(/_/g, " ")} · ${located.tag}` : "Selection";
    return (
      <>
        <CompactInspector uid={selection.uid} title={title[0].toUpperCase() + title.slice(1)}
          onClear={() => select(null, null)}>{guarded}</CompactInspector>
        {detailKey !== null && <DetailViewer initialKey={detailKey} onClose={() => setDetailKey(null)} />}
      </>
    );
  }

  return (
    <aside
      ref={asideRef}
      className="inspector"
      style={{ width }}
      onMouseEnter={() => setHover(selection.uid)}
      onMouseLeave={() => setHover(null)}
    >
      <div
        className="inspector-resizer"
        onPointerDown={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        title="Drag to resize"
      />
      {guarded}
      {detailKey !== null && <DetailViewer initialKey={detailKey} onClose={() => setDetailKey(null)} />}
    </aside>
  );
}

function SelectionInspector({
  model,
  kind,
  uid,
  onShowDetails,
}: {
  model: Model;
  kind: string | null;
  uid: string;
  onShowDetails: (conditionKey: string) => void;
}) {
  if (kind === "wall") {
    const w = model.walls.find((x) => x.uid === uid);
    if (!w) return null;
    return <WallInspector model={model} w={w} onShowDetails={onShowDetails} />;
  }
  if (kind === "opening") {
    const o = model.openings.find((x) => x.uid === uid);
    if (!o) return null;
    return <OpeningInspector key={o.uid} model={model} opening={o} />;
  }
  if (kind === "room") {
    const r = model.rooms.find((x) => x.uid === uid);
    if (!r) return null;
    const sf = (r.area_m2 * 10.7639).toFixed(0);
    // A room's floor is not always one finish. Zones cut their own area out of the field, so
    // the field row reads NET of them — otherwise the panel says "lvp" over a room where 411
    // of 766 sf is polished concrete. `source_ref` names the slab a derived zone came from,
    // which is the answer to "why is this band different".
    const zones = r.finish_zones ?? [];
    const zoneSf = zones.reduce((total, zone) => total + zone.area_m2, 0) * 10.7639;
    const fieldSf = Math.max(r.area_m2 * 10.7639 - zoneSf, 0);
    return (
      <div>
        <h3>Room · {r.tag}</h3>
        <div className="kv">
          <span className="k">Occupancy</span>
          <span>{r.occupancy}</span>
          <span className="k">Area</span>
          <span>{sf} sf</span>
          {/* A raked room is two areas: the floor that gets built, and the part of it with
              5'-0" over it. Only shown where a roof actually takes some away. */}
          {r.head_limited_area_m2 != null && r.area_m2 - r.head_limited_area_m2 > 0.5 && (
            <>
              <span className="k">Over 5'-0" head</span>
              <span>{(r.head_limited_area_m2 * 10.7639).toFixed(0)} sf</span>
            </>
          )}
          <span className="k">Conditioned</span>
          <span>{r.conditioned ? "yes" : "no"}</span>
          <span className="k">Floor</span>
          <span>
            {r.floor_finish ?? "—"}
            {zones.length > 0 && r.floor_finish ? ` · ${fieldSf.toFixed(0)} sf field` : ""}
          </span>
          {zones.map((zone, index) => (
            <Fragment key={`${zone.material_ref}-${index}`}>
              <span className="k">↳ zone</span>
              <span>
                {zone.material_ref} · {(zone.area_m2 * 10.7639).toFixed(0)} sf
                {zone.source_ref ? ` · from ${zone.source_ref}` : ""}
              </span>
            </Fragment>
          ))}
        </div>
        <Provenance p={r.provenance} />
      </div>
    );
  }
  if (kind === "alarm") {
    const alarm = (model.alarms ?? []).find((item) => item.uid === uid);
    return alarm ? <AlarmInspector alarm={alarm} /> : null;
  }
  if (kind === "stair") {
    const stair = (model.stairs ?? []).find((item) => item.uid === uid);
    if (!stair) {
      const tag = appliedStairTag(uid);
      return tag ? <UnbuiltStair model={model} tag={tag} /> : null;
    }
    return <StairInspector model={model} stair={stair} />;
  }
  if (kind === "canvas_object") {
    const item = (model.canvas_objects ?? []).find((object) => object.uid === uid);
    if (!item) return null;
    return <CanvasObjectInspector key={item.uid} model={model} item={item} />;
  }
  // Derived geometry, selectable in 3D since B7 (→ components/DerivedInspectors.tsx).
  if (kind === "solid") {
    const solid = (model.solids ?? []).find((item) => item.uid === uid);
    if (solid) return <SolidInspector solid={solid} />;
    // Solar panels and light runs register their picks as "solid" derived geometry but
    // live in their own model.json families.
    const panel = (model.solar_panels ?? []).find((item) => item.uid === uid);
    if (panel) return <SolarPanelInspector panel={panel} />;
    const run = (model.light_runs ?? []).find((item) => item.uid === uid);
    return run ? <LightRunInspector run={run} /> : null;
  }
  if (kind === "footing_bedding") {
    const bedding = (model.footing_beddings ?? []).find((item) => item.uid === uid);
    return bedding ? <FootingBeddingInspector bedding={bedding} /> : null;
  }
  if (kind === "roof") {
    const roof = (model.roofs ?? []).find((item) => item.uid === uid);
    return roof ? <RoofInspector model={model} roof={roof} /> : null;
  }
  if (kind === "floor") {
    const floor = (model.floors ?? []).find((item) => item.uid === uid);
    return floor ? <FloorInspector floor={floor} /> : null;
  }
  if (kind === "member") {
    return <MemberUidInspector model={model} uid={uid} />;
  }
  if (kind === "paneling") {
    const bands = (model.panelings ?? []).filter((item) => item.uid === uid);
    return bands.length ? <PanelingInspector bands={bands} /> : null;
  }
  return null;
}

function OpeningInspector({ model, opening }: { model: Model; opening: Opening }) {
  const applyOps = useStore((state) => state.applyOps);
  const runMacro = useStore((state) => state.runMacro);
  const toast = useStore((state) => state.toast);
  const piece = useStore((state) => state.selection.piece);
  const select = useStore((state) => state.select);
  const picked = piece ? pieceProduct(model, opening, piece) : null;
  const host = openingHostWall(model.walls, opening);
  const rough = opening.kind === "rough_opening";
  const types = rough ? [] : opening.is_door ? model.catalog?.door_types ?? [] : model.catalog?.window_types ?? [];
  const [along, setAlong] = useState(() => formatFtIn(
    openingStartFromCenter(opening.center_along_m, opening.width_m),
  ));
  const [sill, setSill] = useState(() => formatFtIn(opening.sill_m));
  const [targetHost, setTargetHost] = useState(opening.host);
  // `types` is already the right catalog for this opening's family, so the unit's own
  // entry — and the product it names — comes out of it rather than a second lookup.
  const openingType = types.find((candidate) => candidate.tag === opening.type_ref);

  const update = async (fields: Record<string, unknown>) => {
    const ok = await applyOps([{
      op: "update", type: rough ? "RoughOpening" : opening.is_door ? "Door" : "Window", tag: opening.tag, fields,
    }]);
    if (ok) toast(`${opening.tag} updated`);
  };
  const move = async () => {
    if (!host) return;
    const result = await runMacro({ macro: "move_opening", storey: host.storey, tag: opening.tag, along });
    if (result) toast(`${opening.tag} position updated`);
  };
  const remove = async () => {
    const ok = await applyOps([{ op: "delete", type: rough ? "RoughOpening" : opening.is_door ? "Door" : "Window", tag: opening.tag }]);
    if (ok) toast(`${opening.tag} deleted`);
  };
  const rehost = async () => {
    if (!host) return;
    const result = await runMacro({ macro: "rehost_opening", storey: host.storey, tag: opening.tag,
      host: targetHost, along });
    if (result) toast(`${opening.tag} rehosted to ${targetHost}`);
  };

  return <div>
    <h3>{rough ? "Rough opening" : opening.is_door ? "Door" : "Window"} · {opening.tag}</h3>
    <div className="kv">
      <span className="k">Host wall</span><span>{host?.tag ?? opening.host}</span>
      <span className="k">Width</span><span>{formatFtIn(opening.width_m)}</span>
      <span className="k">Height</span><span>{formatFtIn(opening.height_m)}</span>
      <ProductRows product={productFor(model.catalog, openingType?.product_ref)} />
      {opening.is_door && <DoorFactsRows type={openingType as DoorTypeSpec | undefined}
        sizing={opening.sizing} catalog={model.catalog} />}
    </div>
    {picked && <div className="kv" data-testid="piece-block">
      <span className="k">Piece</span><span>{picked.label}</span>
      {picked.detail && <><span className="k">Made of</span><span>{picked.detail}</span></>}
      <ProductRows product={picked.product} />
      <span className="k" />
      <span><button className="btn" onClick={() => select("opening", opening.uid)}>
        Select whole {opening.is_door ? "door" : "window"}
      </button></span>
    </div>}
    <EditFields>
    <label className="field-label">Start-jamb station along wall
      <span><input value={along} onChange={(event) => setAlong(event.target.value)} />
        <button className="btn" onClick={() => void move()} disabled={!host}>Move</button></span>
    </label>
    <label className="field-label">Host wall
      <span><select value={targetHost} onChange={(event) => setTargetHost(event.target.value)}>
        {model.walls.filter((wall) => wall.storey === host?.storey).map((wall) => <option key={wall.uid} value={wall.tag}>{wall.tag}</option>)}</select>
        <button className="btn" onClick={() => void rehost()} disabled={!host || targetHost === opening.host}>Rehost</button></span>
    </label>
    <label className="field-label">{opening.is_door ? "Threshold" : "Sill height"}
      <span><input value={sill} onChange={(event) => setSill(event.target.value)} />
        <button className="btn" onClick={() => void update({ sill_height: sill })}>Apply</button></span>
    </label>
    {!rough && <label className="field-label">Product type
      <select value={opening.type_ref ?? ""} onChange={(event) => void update({ type_ref: event.target.value })}>
        {types.map((type) => <option key={type.tag} value={type.tag}>{type.tag} · {formatFtIn(type.width_m)}×{formatFtIn(type.height_m)}</option>)}
      </select>
    </label>}
    {!rough && <div style={{ marginTop: 8 }}>
      <OpeningHandButtons opening={opening} operation={openingType?.operation}
        update={(fields) => void update(fields)} />
    </div>}
    {/* The delete action owns its row: <Provenance> is an inline span, so a bare button
        before it left the source path sitting alongside "Delete door". */}
    <div style={{ marginTop: 8 }}>
      <button className="btn" style={{ color: "var(--error)" }} onClick={() => void remove()}>
        Delete {rough ? "rough opening" : opening.is_door ? "door" : "window"}
      </button>
    </div>
    </EditFields>
    <Provenance p={opening.provenance} />
  </div>;
}

function StairInspector({ model, stair }: { model: Model; stair: Stair }) {
  return <div>
    <h3>Stair · {stair.tag}</h3>
    <EditFields><StairDesigner model={model} focus={stair} /></EditFields>
    <Provenance p={stair.provenance} />
  </div>;
}

export function storeyRise(model: Model, stair: Stair): number {
  const from = model.storeys.find((storey) => storey.tag === stair.storey);
  const to = model.storeys.find((storey) => storey.tag === stair.to_storey);
  return from && to ? to.elevation_m - from.elevation_m : 0;
}
