import { useStore, type StoreState } from "./store";
import type { Opening } from "../model/types";

/** The selected opening, when it has a hinge jamb to flip. */
export function flippableOpening(s: Pick<StoreState, "model" | "selection">): Opening | null {
  if (s.selection.kind !== "opening") return null;
  const opening = s.model?.openings.find((o) => o.uid === s.selection.uid);
  return opening?.hand?.hinge_opposite ? opening : null;
}

let busy = false;

/** `F` and the palette: hang the selected door or window on its other jamb. */
export async function flipSelectedHinge(): Promise<void> {
  const { applyOps, toast } = useStore.getState();
  const opening = flippableOpening(useStore.getState());
  // A second press before the first lands would write the same word again.
  if (!opening || busy) return;
  busy = true;
  try {
    const hinge = opening.hand!.hinge_opposite!;
    const ok = await applyOps([{ op: "update", type: opening.is_door ? "Door" : "Window",
      tag: opening.tag, fields: { hinge } }]);
    if (ok) toast(`${opening.tag} hinge: ${hinge}`);
  } finally {
    busy = false;
  }
}
