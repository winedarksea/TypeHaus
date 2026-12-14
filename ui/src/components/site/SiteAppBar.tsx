import { Icon } from "../../icons/Icon";
import { useStore } from "../../state/store";
import { houseIdentity } from "../../state/siteCache";
import { syncAge } from "./syncAge";

/**
 * MD3 small top app bar, centre-aligned on compact.
 *
 * The leading action is "Design", not a generic back arrow: this is a surface switch, not a
 * step in a history, and an arrow that promised the browser's back behaviour would be
 * lying about what it does.
 */
export function SiteAppBar({ title }: { title: string }) {
  const setSurface = useStore((s) => s.setSurface);
  const loadSite = useStore((s) => s.loadSite);
  const loading = useStore((s) => s.siteLoading);
  // Whose board this is, and how fresh: one origin can serve several houses.
  const house = useStore((s) => s.siteHouse?.name ?? houseIdentity(s.model, s.project)?.name ?? null);
  const syncedAt = useStore((s) => s.siteCachedAt);
  const live = useStore((s) => s.writable && !s.siteStale);

  return (
    <header className="site-appbar">
      <button
        className="site-appbar-action"
        onClick={() => setSurface("design")}
        title="Back to the drawing"
      >
        <Icon name="arrow-left" size={22} />
        <span className="site-appbar-action-label">Design</span>
      </button>
      <div className="site-appbar-heading">
        <h1 className="site-appbar-title">{title}</h1>
        {(house || syncedAt > 0) && (
          <span className="site-appbar-sub">
            {[house, syncedAt ? `${live ? "synced" : "last synced"} ${syncAge(syncedAt)}` : ""]
              .filter(Boolean).join(" · ")}
          </span>
        )}
      </div>
      <button
        className="site-appbar-action site-appbar-trailing"
        onClick={() => void loadSite()}
        title="Refresh from the engine"
        aria-label="Refresh"
        disabled={loading}
      >
        <Icon name={loading ? "search" : "redo"} size={22} />
      </button>
    </header>
  );
}
