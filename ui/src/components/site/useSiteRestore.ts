import { useLayoutEffect, type RefObject } from "react";
import { useStore } from "../../state/store";
import { scrollParent } from "../../state/siteReturn";

/**
 * After a return trip, put the detail back where it was: its scroll, and focus on the
 * checklist item the jump was taken from (`data-site-item`). Runs once per mount.
 */
export function useSiteRestore(root: RefObject<HTMLElement | null>): void {
  useLayoutEffect(() => {
    const { siteRestoreScroll, siteFocusItem, setSiteNav } = useStore.getState();
    if (siteRestoreScroll === null || !root.current) return;
    const scroller = scrollParent(root.current);
    if (scroller) scroller.scrollTop = siteRestoreScroll;
    if (siteFocusItem) {
      root.current.querySelector<HTMLElement>(`[data-site-item="${CSS.escape(siteFocusItem)}"]`)
        ?.focus({ preventScroll: true });
    }
    setSiteNav({ siteRestoreScroll: null });
  }, [root]);
}
