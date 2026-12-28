// Inspectors for *derived* geometry — the records the resolver computes rather than the
// designer authors: solids (slabs, footings, posts, beams, rails, gutters, flashings…), a
// footing's gravel bedding, a roof, and a framed floor. All four became selectable in 3D with
// B7, so each needs a panel that answers "what is this, what is it made of, how big is it, and
// where did it come from?" — none of them is editable in place; the edit lives on the element
// or rule that produced it, which `Provenance` points at.
import type {
  FootingBedding, Floor, LightRun, Model, Paneling, Roof, Solid, SolarPanel, Vec2,
} from "../model/types";
import { Fragment } from "react";
import { formatFtIn, M_PER_IN } from "../model/geometry";
import { formatSf } from "../model/format";
import { locateMember, type LocatedMember, type MemberOwnerKind } from "../model/memberIdentity";
import { RebarInspector, rebarHostSelectionKind } from "./RebarInspector";
import type { SelectionKind } from "../state/vocabulary";
import { solidLabel, solidMaterialRef } from "../model/solidLabels";
import { useStore } from "../state/store";
import { Provenance } from "./Provenance";
import { ProductRows } from "./ProductRows";
import { plantTypeFor, productFor, productForMaterial, railingProduct, trimProfileFor } from "../model/products";

// NB: construction returns (ConstructionRule laps) produce no solids — the resolver records
// them on `Model.construction_returns`, and nothing in 3D draws them, so there is no selection
// to inspect.

function ringSpan(points: readonly Vec2[]): [number, number] | null {
  if (points.length < 2) return null;
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  return [Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)];
}

function PlanExtent({ points }: { points: readonly Vec2[] }) {
  const span = ringSpan(points);
  return <span>{span ? `${formatFtIn(span[0])} × ${formatFtIn(span[1])}` : "—"}</span>;
}

// Shared trailer: derived geometry cannot be deleted or moved from the Inspector, so say what
// to edit instead rather than offering controls that would silently do nothing.
function DerivedNote({ source }: { source: string }) {
  return <p className="muted" style={{ fontSize: 11, marginTop: 8 }}>
    Derived geometry — resolved from {source}. Edit the source to change it.
  </p>;
}

export function SolidInspector({ solid }: { solid: Solid }) {
  const model = useStore((s) => s.model);
  const zoomToUid = useStore((s) => s.zoomToUid);
  const host = solid.host_ref && [
    ...model?.openings ?? [], ...model?.braces ?? [], ...model?.walls ?? [],
    ...model?.solids ?? [], ...model?.floors ?? [], ...model?.canvas_objects ?? [],
  ].find((item) => item.tag === solid.host_ref);
  // A solid that names no material of its own is not material-less: its assembly's face
  // layer is the sheet you are looking at (the breezeway glazing is one polycarbonate
  // layer and nothing else), and that is what the row and the product join want.
  const material = solidMaterialRef(solid, model?.catalog);
  // A grouped solid is one part (a gutter, a guard): report its pieces, and a railing's type.
  const siblings = solid.group ? (model?.solids ?? []).filter((one) => one.group === solid.group) : [];
  const railing = siblings.length > 1 && solid.host_ref ? railingProduct(model, solid.host_ref) : null;
  const profile = trimProfileFor(model?.catalog, solid.product);
  const plant = solid.category === "plant" ? plantTypeFor(model, solid.uid) : null;
  return <div>
    <h3>{railing ? `Railing · ${solid.host_ref}` : `${solidLabel(solid)} · ${solid.tag}`}</h3>
    <div className="kv">
      {/* Heading is the human name; the raw category stays on the row beneath it, because
          it is the key every palette, trade table and take-off is written against and a
          reader chasing one needs to see it spelled the way the code spells it. */}
      <span className="k">Category</span><span>{solid.category}</span>
      {plant && <>
        {plant.common_name && <><span className="k">Common name</span><span>{plant.common_name}</span></>}
        <span className="k">Species</span><span><i>{plant.botanical_name}</i></span>
        {plant.cultivar && <><span className="k">Cultivar</span><span>{plant.cultivar}</span></>}
      </>}
      {solid.host_ref && <><span className="k">Host</span><span>
        {host ? <button type="button" className="btn" onClick={() => zoomToUid(host.uid)}>
          {solid.host_ref}
        </button> : solid.host_ref}
      </span></>}
      <span className="k">Assembly</span><span>{solid.assembly ?? "—"}</span>
      {/* The trim-run family (gutters, fascia, soffits, ridge caps, edge cladding, railing
          parts) names a material DIRECTLY instead of an assembly — the resolver sets it and
          the viewer colours from it. Raw tag, matching MemberInspector: it is the key the
          palette, the trade table and the take-off are all written against. */}
      <span className="k">Material</span><span>{material ?? "—"}</span>
      {/* Hardware IS its part number: a connector marker box is unreadable without it, and
          the number here is the one the take-off bills. Only the solids that are a purchased
          part carry one, so the row stays off everything cut from stock. */}
      {profile ? <><span className="k">Profile</span>
        <span>{profile.maker} {profile.name}{profile.custom ? " (shop-made)" : ""}</span>
        {profile.part_numbers.length > 0 && <><span className="k">Part no.</span>
          <span className="prov">{profile.part_numbers.join(", ")}</span></>}</>
        : solid.product && <><span className="k">Part</span><span>{solid.product}</span></>}
      {siblings.length > 1 && <><span className="k">Part of</span>
        <span>{railing ? `${railing.type?.name ?? "railing"}` : "one part"} · {siblings.length} pieces
          ({solidLabel(solid)})</span></>}
      <ProductRows product={railing?.product ?? productFor(model?.catalog, solid.product) ?? productForMaterial(model, material)} />
      <span className="k">Plan extent</span><PlanExtent points={solid.outline} />
      <span className="k">{solid.body_mesh ? "Height" : "Thickness"}</span>
      <span>{formatFtIn(solid.z1_m - solid.z0_m)}</span>
      <span className="k">Elevation</span><span>{formatFtIn(solid.z0_m)} → {formatFtIn(solid.z1_m)}</span>
      <span className="k">Storey</span><span>{solid.storey}</span>
      <span className="k">Voids</span><span>{solid.voids?.length ?? 0}</span>
      <span className="k">uid</span><span className="prov">{solid.uid}</span>
    </div>
    <Provenance p={solid.provenance} />
    <DerivedNote source="its authored element or construction rule" />
  </div>;
}

export function SolarPanelInspector({ panel }: { panel: SolarPanel }) {
  const zs = panel.corners_bottom.map((corner) => corner[2]);
  return <div>
    <h3>Solar panel · {panel.tag}</h3>
    <div className="kv">
      <span className="k">Product</span><span>{panel.product || "—"}</span>
      <span className="k">Rating</span><span>{panel.watts.toFixed(0)} W</span>
      <span className="k">On roof</span><span>{panel.roof_ref}</span>
      <span className="k">Plan extent</span><PlanExtent points={panel.corners_bottom.map((c) => [c[0], c[1]])} />
      <span className="k">Elevation</span><span>{formatFtIn(Math.min(...zs))} → {formatFtIn(Math.max(...zs))}</span>
      <span className="k">Storey</span><span>{panel.storey}</span>
      <span className="k">uid</span><span className="prov">{panel.uid}</span>
    </div>
    <Provenance p={panel.provenance} />
    <DerivedNote source="its SolarPanel element and the roof plane it rides" />
  </div>;
}

export function LightRunInspector({ run }: { run: LightRun }) {
  return <div>
    <h3>Cove/LED run · {run.tag}</h3>
    <div className="kv">
      <span className="k">Type</span><span>{run.type}</span>
      <span className="k">Length</span><span>{formatFtIn(run.length_m)}</span>
      <span className="k">Mounted at</span><span>{formatFtIn(run.z_m)}</span>
      <span className="k">Room</span><span>{run.room ?? "—"}</span>
      <span className="k">Circuit</span><span>{run.circuit ?? "—"}</span>
      <span className="k">PSU</span><span>{run.psu_ref ?? "—"}</span>
      <span className="k">Controller</span><span>{run.controller_ref ?? "—"}</span>
      <span className="k">Channel</span><span>{run.channel ?? "—"}</span>
      {run.modules_m?.length ? <><span className="k">Modules</span>
        <span>{run.modules_m.map((m) => `${Math.round(m / M_PER_IN)}"`).join(" + ")}</span></> : null}
      {run.lead ? <>
        <span className="k">24 V lead</span>
        <span>{formatFtIn(run.lead.length_m)} from {run.lead.from}, {run.lead.awg != null
          ? `${run.lead.awg} AWG` : "no stocked cable"}, feed at {run.feed ?? "—"}</span>
        <span className="k">Lead drop</span>
        <span>{run.lead.drop_pct != null ? `${run.lead.drop_pct.toFixed(2)}%` : "—"}
          {" "}at {run.lead.current_a.toFixed(2)} A</span>
      </> : null}
      <span className="k">Controlled by</span><span>{run.controlled_by.join(", ") || "—"}</span>
      <span className="k">Storey</span><span>{run.storey}</span>
      <span className="k">uid</span><span className="prov">{run.uid}</span>
    </div>
    <Provenance p={run.provenance} />
    <DerivedNote source="its authored LightRun element" />
  </div>;
}

// One paneling uid resolves to a record per wall it covers, so the panel shows the band whole
// and then wall by wall. Area is net of openings; run is the gross stretch of each wall.
export function PanelingInspector({ bands }: { bands: readonly Paneling[] }) {
  const model = useStore((s) => s.model);
  const band = bands[0];
  const area = bands.reduce((total, one) => total + one.area_m2, 0);
  const run = bands.reduce((total, one) => total + one.run_m, 0);
  return <div>
    <h3>Wall paneling · {band.tag}</h3>
    <div className="kv">
      <span className="k">Material</span><span>{band.material_ref}</span>
      <ProductRows product={productForMaterial(model, band.material_ref)} />
      <span className="k">{band.room ? "Room" : "Layout line"}</span>
      <span>{band.room ?? band.layout_line ?? "—"}</span>
      <span className="k">Mode</span>
      <span>{band.replaces_wall_finish ? "replaces the wall finish" : "applied over the wall finish"}</span>
      {band.z0_m !== null && band.z1_m !== null && <>
        <span className="k">Band height</span><span>{formatFtIn(band.z1_m - band.z0_m)}</span>
        <span className="k">Elevation</span><span>{formatFtIn(band.z0_m)} → {formatFtIn(band.z1_m)}</span>
      </>}
      <span className="k">Thickness</span><span>{formatFtIn(band.thickness_m)}</span>
      <span className="k">Run</span><span>{formatFtIn(run)} on {bands.length} wall{bands.length === 1 ? "" : "s"}</span>
      <span className="k">Area (net)</span><span>{formatSf(area, 1)}</span>
      {bands.map((one) => (
        <Fragment key={one.wall_tag}>
          <span className="k">↳ {one.wall_tag}</span>
          <span>{formatFtIn(one.run_m)} · {formatSf(one.area_m2, 1)}</span>
        </Fragment>
      ))}
      <span className="k">Storey</span><span>{band.storey}</span>
      <span className="k">uid</span><span className="prov">{band.uid}</span>
    </div>
    <Provenance p={band.provenance ?? null} />
    <DerivedNote source="its authored WallPaneling element" />
  </div>;
}

export function FootingBeddingInspector({ bedding }: { bedding: FootingBedding }) {
  return <div>
    <h3>Footing bedding · {bedding.tag}</h3>
    <div className="kv">
      <span className="k">Under</span><span>{bedding.host}</span>
      <span className="k">Aggregate</span><span>{bedding.aggregate}</span>
      <span className="k">Geotextile</span><span>{bedding.geotextile ? "yes" : "no"}</span>
      <span className="k">Drain tile</span><span>{bedding.drain_tile ? "yes" : "no"}</span>
      <span className="k">Plan extent</span><PlanExtent points={bedding.outline} />
      <span className="k">Depth</span><span>{formatFtIn(bedding.z1_m - bedding.z0_m)}</span>
      <span className="k">Elevation</span><span>{formatFtIn(bedding.z0_m)} → {formatFtIn(bedding.z1_m)}</span>
      {bedding.stone_z0_m !== undefined && bedding.stone_z0_m < bedding.z0_m && <>
        <span className="k">Soakaway course</span>
        <span>{formatFtIn(bedding.z0_m - bedding.stone_z0_m)} below, to {formatFtIn(bedding.stone_z0_m)} (floods; not frost section)</span>
      </>}
      <span className="k">Storey</span><span>{bedding.storey}</span>
      <span className="k">uid</span><span className="prov">{bedding.uid}</span>
    </div>
    <Provenance p={bedding.provenance} />
    <DerivedNote source="its FootingBedding element" />
  </div>;
}

export function RoofInspector({ model, roof }: { model: Model; roof: Roof }) {
  const assembly = model.catalog?.assemblies.find((candidate) => candidate.tag === roof.assembly);
  const pitchRise = roof.ridge_z_m - roof.eave_z_m;
  return <div>
    <h3>Roof · {roof.tag}</h3>
    <div className="kv">
      <span className="k">Form</span><span>{roof.form}</span>
      <span className="k">Assembly</span><span>{roof.assembly}</span>
      <span className="k">Layers</span><span>{assembly?.layers.length ?? 0}</span>
      <span className="k">Ridge runs</span><span>{roof.ridge_direction}</span>
      <span className="k">Eave → ridge</span>
      <span>{formatFtIn(roof.eave_z_m)} → {formatFtIn(roof.ridge_z_m)} (rise {formatFtIn(pitchRise)})</span>
      <span className="k">Surface area</span><span>{formatSf(roof.surface_area_m2)}</span>
      <span className="k">Plan extent</span><PlanExtent points={roof.footprint} />
      <span className="k">Members</span><span>{roof.members.length}</span>
      <span className="k">Storey</span><span>{roof.storey}</span>
      <span className="k">uid</span><span className="prov">{roof.uid}</span>
    </div>
    <Provenance p={roof.provenance} />
    <DerivedNote source="its Roof element and bearing walls" />
  </div>;
}

// The i-joist section the engine pre-resolved, or the plain nominal one. Never re-parses
// `profile` — server/model_json.py already did that once for every consumer.
function sectionSummary(located: LocatedMember): string {
  const { member } = located;
  if (member.shape === "i_joist" && member.flange_width_m != null) {
    return `I-joist ${formatFtIn(member.flange_width_m)} flange × ${formatFtIn(member.z1_m - member.z0_m)}`;
  }
  if (member.shape === "floor_truss" && member.flange_thickness_m != null) {
    const opening = member.depth_m - 2 * member.flange_thickness_m;
    return `Floor truss ${formatFtIn(member.depth_m)} deep, ${formatFtIn(opening)} chord-to-chord opening`;
  }
  // One member per truss, so `depth_m` is its CHORD (1 1/2 x 3 1/2) and the heel-to-peak
  // height is the member's own z extent. Falling through to the nominal line below would
  // print a 24-foot truss as a 2x4.
  if (member.shape === "roof_truss") {
    const span = Math.hypot(member.p1[0] - member.p0[0], member.p1[1] - member.p0[1]);
    return `Roof truss ${formatFtIn(span)} span, ${formatFtIn(member.z1_m - member.z0_m)} plate to ridge`;
  }
  const plies = member.plies > 1 ? ` (${member.plies} ply)` : "";
  return `${formatFtIn(member.width_m)} × ${formatFtIn(member.depth_m)}${plies}`;
}

// One framing member, picked out of a shared instanced/merged draw call in 3D (→
// three/memberPicking.ts). It is the most derived thing the UI can select: the resolver frames
// it from the wall/roof/floor/stair's assembly, so there is nothing here to edit — the answer
// to "make this stud different" is always the parent's assembly or spacing rule.
// A member's owner kind is not always the kind its owner SELECTS as. A soffit's ladder
// framing hangs off the soffit's own uid, but the soffit itself is emitted as a solid — so
// "select the soffit" has to ask for the solid, or the click resolves to nothing.
const OWNER_SELECTION_KIND: Record<MemberOwnerKind, SelectionKind> = {
  wall: "wall", roof: "roof", floor: "floor", stair: "stair", soffit: "solid",
  brace: "brace", wedge: "wedge", strap: "brace", rebar: "solid",
};

/** A picked member uid, resolved against the model and the lazily loaded rebar pool. */
export function MemberUidInspector({ model, uid }: { model: Model; uid: string }) {
  const rebarSets = useStore((s) => s.rebarSets);
  const located = locateMember(model, uid, rebarSets);
  if (!located) return null;
  return located.bar
    ? <RebarInspector located={located} bar={located.bar} />
    : <MemberInspector located={located} />;
}

export function MemberInspector({ located }: { located: LocatedMember }) {
  const select = useStore((s) => s.select);
  const model = useStore((s) => s.model);
  const { member, ownerKind, ownerTag, ownerUid } = located;
  const raked = member.z0_end_m != null || member.z1_end_m != null;
  const sticks = located.group ?? [member];
  return <div>
    <h3>{member.category} · {member.group ?? member.key}</h3>
    <div className="kv">
      <span className="k">Category</span><span>{member.category}</span>
      <span className="k">Profile</span><span>{member.profile}</span>
      <span className="k">Section</span><span>{sectionSummary(located)}</span>
      {sticks.length > 1 && <><span className="k">Pieces</span>
        <span>{sticks.length} ({sticks.map((stick) => stick.key.slice(member.group!.length + 1)).join(", ")})</span></>}
      <span className="k">Length</span><span>{formatFtIn(Math.max(...sticks.map((stick) => stick.length_m)))}</span>
      <span className="k">Elevation</span>
      <span>{formatFtIn(member.z0_m)} → {formatFtIn(member.z1_m)}{raked ? " (raked)" : ""}</span>
      <span className="k">Stock</span><span>{member.stock ?? member.profile}</span>
      {member.material && <><span className="k">Material</span><span>{member.material}</span></>}
      <ProductRows product={productForMaterial(model, member.material)} />
      {/* Only shown when the resolver actually overrode the category default — otherwise the
          trade is whatever the category implies and repeating it here is noise. */}
      {member.trade && <><span className="k">Trade</span><span>{member.trade}</span></>}
      {member.connection && <><span className="k">Connection</span><span>{member.connection}</span></>}
      <span className="k">Framed for</span><span>{ownerKind} {ownerTag}</span>
      <span className="k">Storey</span><span>{located.storey ?? "—"}</span>
    </div>
    {/* A stair (and a roof's framing) is nothing but members, so a click in 3D can only land
        on a stick. This is how you get back up to the thing that is actually editable. */}
    <button className="btn" style={{ marginTop: 8 }} onClick={() => select(ownerKind === "rebar"
      ? rebarHostSelectionKind(model, ownerUid) : OWNER_SELECTION_KIND[ownerKind], ownerUid)}>
      Select the {ownerKind} ({ownerTag})
    </button>
    <DerivedNote source={`the ${ownerKind} ${ownerTag} it frames`} />
  </div>;
}

export function FloorInspector({ floor }: { floor: Floor }) {
  const points = floor.members.flatMap((member) => [member.p0, member.p1]);
  const depths = floor.members.map((member) => member.z1_m - member.z0_m);
  return <div>
    <h3>Floor · {floor.tag}</h3>
    <div className="kv">
      <span className="k">Joists run</span><span>{floor.direction}</span>
      <span className="k">Members</span><span>{floor.members.length}</span>
      <span className="k">Joist depth</span>
      <span>{depths.length ? formatFtIn(Math.max(...depths)) : "—"}</span>
      <span className="k">Subfloor</span>
      <span>{floor.subfloor ? `${floor.subfloor.material} · ${formatFtIn(floor.subfloor.thickness_m)}` : "none"}</span>
      <span className="k">Deck extent</span><PlanExtent points={points} />
      <span className="k">Openings</span><span>{floor.openings.length}</span>
      <span className="k">Storey</span><span>{floor.storey}</span>
      <span className="k">uid</span><span className="prov">{floor.uid}</span>
    </div>
    <Provenance p={floor.provenance} />
    <DerivedNote source="its FloorSystem / JoistSpec" />
  </div>;
}
