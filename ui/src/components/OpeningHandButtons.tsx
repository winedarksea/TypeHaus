import type { DoorOperation, Opening, WindowOperation } from "../model/types";

// The one hinge and swing control, for doors and windows alike. The engine serves the side in
// use, whether the plan states it, and the word that flips it (resolve/opening_hand.py), so
// nothing here works out a side. A side the operation does not have gets no button.
export function OpeningHandButtons({ opening, operation, disabled, update }: {
  opening: Opening;
  operation: DoorOperation | WindowOperation | undefined;
  disabled?: boolean;
  update: (fields: { hinge?: string; swing?: string; passive_leaf?: string }, label: string) => void;
}) {
  const hand = opening.hand;
  if (opening.kind === "window" && operation === "fixed") {
    return <div className="muted" style={{ marginBottom: 6, fontSize: 12 }}>No hinge (fixed)</div>;
  }
  if (!hand?.hinge && !hand?.swing && !hand?.passive_leaf_next) return null;
  // A pocket leaf and a sliding sash have no hinge: the same word is the jamb they park at.
  const hingeName = operation === "pocket" || operation === "slider" ? "Parks" : "Hinge";
  const text = (name: string, side: string, stated: boolean) =>
    `${name}: ${side}${stated ? "" : " (default)"} ⇄`;
  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: 4, marginBottom: 6 }}>
      {hand.hinge && hand.hinge_opposite && (
        <button className="btn" disabled={disabled} style={{ flex: 1 }} data-testid="flip-hinge"
          title={`Move to the ${hand.hinge_opposite} jamb (F)`}
          onClick={() => update({ hinge: hand.hinge_opposite! }, "hinge side")}>
          {text(hingeName, hand.hinge, hand.hinge_stated)}
        </button>
      )}
      {hand.swing && hand.swing_opposite && (
        <button className="btn" disabled={disabled} style={{ flex: 1 }} data-testid="flip-swing"
          title={`Work toward the ${hand.swing_opposite}`}
          onClick={() => update({ swing: hand.swing_opposite! }, "swing side")}>
          {text("Swing", hand.swing, hand.swing_stated)}
        </button>
      )}
      {hand.passive_leaf_next && (
        <button className="btn" disabled={disabled} style={{ flexBasis: "100%" }} data-testid="flip-passive-leaf"
          title={`Bolt the ${hand.passive_leaf_next} leaf`}
          onClick={() => update({ passive_leaf: hand.passive_leaf_next! }, "bolted side")}>
          Bolted side: {hand.passive_leaf ?? "not stated"} ⇄
        </button>
      )}
    </div>
  );
}
