// Vinyl-lap closure bands: a gable triangle's siding is the wall's own cladding carried up past
// the top plate as skin members (raked boxes), which the vertex-coloured raked merge drew as a
// flat fill. These take the lap material with world-scaled UVs: u along the facade (skinUvSpanM),
// v up from the band's own base, which is the wall's top plate and so on its course phase.
import * as THREE from "three";
import type { Member } from "../model/types";
import { authoredAppearance, materialColor, type MaterialAppearance, type ResolvedNordicPalette } from "../nordic/palette";
import { lapSidingTileSizeM, createLapSidingMaterial, isLapSidingFinish } from "./lapSidingMaterial";
import { pushBoxIndices, rakedBoxVertices, TRIANGLES_PER_MEMBER_BOX } from "./memberBox";
import { memberUidsFor, tagMergedMemberIdentity } from "./memberPicking";
import type { PlanCenter } from "./planGeometry";
import { makeSurfaceMesh } from "./surfaces";

export const isLapMember = (m: Member, materials?: readonly MaterialAppearance[]): boolean =>
  m.category === "cladding" && isLapSidingFinish(authoredAppearance(m.material, materials)?.finish);

/** One mesh per material. `span(m)` is the band's [start, end] along its facade. */
export function buildLapMesh(group: THREE.Group, members: Member[], center: PlanCenter,
  mode: "nordic" | "schematic", palette: ResolvedNordicPalette, ownerUid: string,
  span: (m: Member) => [number, number], materials?: readonly MaterialAppearance[]): Member[] {
  const [tileU, tileV] = lapSidingTileSizeM();
  const byColor = new Map<string, Member[]>();
  for (const m of members) {
    const key = m.material ?? "";
    byColor.set(key, [...(byColor.get(key) ?? []), m]);
  }
  const unbuilt: Member[] = [];
  for (const bucket of byColor.values()) {
    const positions: number[] = [], uvs: number[] = [], indices: number[] = [];
    const drawn: Member[] = [], starts = [0];
    for (const m of bucket) {
      const verts = rakedBoxVertices(m, center);
      if (!verts) continue;
      const base = positions.length / 3;
      for (const v of verts) positions.push(v[0], v[1], v[2]);
      pushBoxIndices(indices, base);
      starts.push(starts[starts.length - 1] + TRIANGLES_PER_MEMBER_BOX);
      drawn.push(m);
      const [u0, u1] = span(m);
      verts.forEach((v, i) => {
        const atEnd = i === 1 || i === 2 || i === 5 || i === 6;
        uvs.push((atEnd ? u1 : u0) / tileU, (v[1] - m.z0_m) / tileV);
      });
    }
    const mat = drawn.length ? createLapSidingMaterial(mode, materialColor(bucket[0].material, palette, materials)) : null;
    if (!mat) { unbuilt.push(...bucket); continue; }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    const mesh = makeSurfaceMesh(geo, mat);
    tagMergedMemberIdentity(mesh, memberUidsFor(ownerUid, drawn), starts);
    group.add(mesh);
  }
  return unbuilt;
}
