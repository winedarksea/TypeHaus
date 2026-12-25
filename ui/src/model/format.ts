// Unit conversion and number formatting shared by the inspectors and readers.
import { M_PER_FT } from "./geometry";

export const SF_PER_M2 = 10.763910416709722;

/** What a reader prints for a value the engine did not author. */
export const DASH = "—";

export function num(value: number | null | undefined, suffix = "", digits = 0): string {
  return value === null || value === undefined ? DASH : `${value.toLocaleString(undefined, {
    minimumFractionDigits: digits, maximumFractionDigits: digits,
  })}${suffix}`;
}

export function formatSf(m2: number, digits = 0): string {
  return `${(m2 * SF_PER_M2).toFixed(digits)} sf`;
}

/** Decimal feet: `12.5'` by default. */
export function formatFeet(meters: number, unit = "'"): string {
  return `${(meters / M_PER_FT).toFixed(1)}${unit}`;
}
