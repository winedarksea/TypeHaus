import { formatChange, picksSummary } from "./variantPrice";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

export function runVariantPriceTests() {
  assert(formatChange({ low: 1900.4, high: 1200 }) === "+$1,200 to +$1,900", "sorted and signed");
  assert(formatChange({ low: -300, high: -900 }) === "−$900 to −$300", "a saving");
  assert(formatChange({ low: -0.2, high: 0.3 }) === "no change", "nothing moves");
  assert(formatChange({ low: 500, high: 500 }) === "+$500", "one figure prints once");
  assert(picksSummary(["Brick face", "Nickel"]) === "Brick face + 1", "pill text");
}
