import { useSyncExternalStore } from "react";

// The documents reader's phone layout follows documents.css's 599px query, which is narrower
// than useIsCompact's 680px: a small tablet keeps the side index.
const PHONE_QUERY = "(max-width: 599px)";
const query = typeof window === "undefined" ? null : window.matchMedia(PHONE_QUERY);

function subscribe(onChange: () => void): () => void {
  query?.addEventListener("change", onChange);
  return () => query?.removeEventListener("change", onChange);
}

export function useIsPhone(): boolean {
  return useSyncExternalStore(subscribe, () => query?.matches ?? false, () => false);
}
