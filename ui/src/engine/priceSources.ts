// Where prices came from, as `/costs` sends it (pricing/price_file.py, pricing/price_provenance.py).
// All of it is absent for a house with no price sheets.

import type { EnginePriceRange } from "./EngineClient";

export interface EnginePriceSource {
  sheet: string;
  file: string;
  // retail | list | guide | quote | paid | guess. Absent on a row typed into prices.toml.
  kind?: string;
  seller?: string;
  date?: string;
  place?: string;
  url?: string;
  valid_until?: string;
  ref?: string;
  tax_included?: boolean;
  note?: string;
  // Set when the row's material and labour came from different sheets.
  part?: "material" | "labour";
}

export interface EnginePriceTally extends EnginePriceRange {
  rows: number;
}

export interface EngineProvenance {
  as_of: string | null;
  place: string | null;
  sheets: number;
  notices: string[];
  by_kind: Record<string, EnginePriceTally>;
  by_age: Record<string, EnginePriceTally>;
  material_only: Record<string, EnginePriceTally>;
  undated: { section: string; key: string }[];
  expired: { section: string; key: string; file: string; seller: string | null; valid_until: string }[];
  ties: { section: string; key: string; files: string[] }[];
}
