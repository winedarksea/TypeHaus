// Words for the Variants panel: price changes against the house as drawn. Pure.
import type { VersusBase } from "./types";

const money = (v: number) =>
  `${v > 0 ? "+" : v < 0 ? "−" : ""}$${Math.abs(v).toLocaleString("en-US")}`;

/** "+$1,200 to +$1,900" in whole dollars; the engine's low and high may come either way round. */
export function formatChange(range: VersusBase["bid_total"]): string {
  const [low, high] = [range.low, range.high].map((v) => Math.round(v) || 0).sort((a, b) => a - b);
  if (!low && !high) return "no change";
  return low === high ? money(low) : `${money(low)} to ${money(high)}`;
}

export function unpricedWarning(count: number): string {
  return `${count} ${count === 1 ? "item has" : "items have"} no price, so this may read low`;
}

/** "Brick face + 1". */
export function picksSummary(labels: string[]): string {
  return labels.length > 1 ? `${labels[0]} + ${labels.length - 1}` : labels[0] ?? "";
}

export function optionsCount(count: number): string {
  return count === 0 ? "Variants" : count === 1 ? "1 variant" : `${count} variants`;
}
