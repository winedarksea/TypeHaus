import { useStore } from "../../state/store";
import { Icon } from "../../icons/Icon";

/**
 * "Back to <visit>" on the design canvas after a Site Locate jump. The canvas is not a
 * reader, so it has no Back of its own; a reader open over it shows its own Back instead.
 * Cleared on return to Site by any route (SiteApp), or dismissed here.
 */
export function SiteReturnChip() {
  const target = useStore((s) => s.siteReturn);
  const readerOpen = useStore((s) => s.detailView !== "none");
  const setSiteNav = useStore((s) => s.setSiteNav);
  if (!target || readerOpen) return null;
  return (
    <div className="site-return-chip" role="navigation" aria-label="Return to Site">
      <button className="btn site-return-back" onClick={target.restore}>
        <Icon name="arrow-left" size={18} />
        Back to {target.label}
      </button>
      <button
        className="btn icon-btn" aria-label="Dismiss"
        onClick={() => setSiteNav({ siteReturn: null })}
      >
        <Icon name="close" size={16} />
      </button>
    </div>
  );
}
