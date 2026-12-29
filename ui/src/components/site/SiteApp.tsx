import { useEffect } from "react";
import { useStore } from "../../state/store";
import { BuildBoard } from "./BuildBoard";
import { AsDrawnNote } from "../VariantNotes";
import { InspectionsList } from "./InspectionsList";
import { SiteAppBar } from "./SiteAppBar";
import { SiteNav } from "./SiteNav";
import { SnapshotChooser } from "./SnapshotChooser";
import { syncAge } from "./syncAge";

const TITLES = { board: "Build board", inspections: "Inspections" } as const;

/**
 * The whole site surface. Mounted INSTEAD of the design workbench, never over it.
 *
 * That is the design decision the rest of this folder rests on. The readers render as a
 * dialog over a dimmed canvas with Canvas2D and Panel3D still mounted behind them; this is
 * a second top-level surface, so a phone standing in a basement runs no WebGL, fetches no
 * three.js chunk, and holds no plan geometry in memory.
 */
export function SiteApp() {
  const sitePage = useStore((s) => s.sitePage);
  const stale = useStore((s) => s.siteStale);
  const cachedAt = useStore((s) => s.siteCachedAt);
  const error = useStore((s) => s.siteError);
  const dismiss = useStore((s) => s.dismissSiteError);
  const choosing = useStore((s) => s.schedule === null && s.inspections === null
    && s.siteSnapshots.length > 0);
  const setSiteNav = useStore((s) => s.setSiteNav);
  // Both banners ride on BOTH pages. `checks_pending` was shipped end to end and rendered
  // by nothing: a board built between a rebuild and the check job shows every
  // finding-derived blocker as absent, which is the one wrong answer this surface must not
  // give quietly.
  const checksPending = useStore(
    (s) => Boolean(s.schedule?.checks_pending || s.inspections?.checks_pending));
  const errors = useStore(
    (s) => (sitePage === "board" ? s.schedule?.errors : s.inspections?.errors) ?? []);

  // No load here: setSurface("site") already started one (route sync goes through it too).
  // Back in Site by any route: the canvas chip has nothing left to do, and a scroll the
  // detail did not consume (it runs its layout effect first) must not fire later.
  useEffect(() => { setSiteNav({ siteReturn: null, siteRestoreScroll: null }); }, [setSiteNav]);

  return (
    <div className="site-app">
      <SiteAppBar title={TITLES[sitePage]} />
      <AsDrawnNote className="site-banner" />
      {stale && (
        <p className="site-banner" role="status">
          Offline snapshot from {syncAge(cachedAt)} — nothing can be recorded until the engine
          is back. {error ?? "The engine is not reachable."}
        </p>
      )}
      {checksPending && (
        <p className="site-banner" role="status">
          The checks have not run against this model yet, so nothing below is blocked by a
          finding. Wait for the check job before trusting a green line.
        </p>
      )}
      {errors.length > 0 && (
        <div className="site-banner site-banner-error" role="alert">
          The site-state files do not describe a buildable sequence. This is the last valid
          state:
          <ul className="site-list">
            {errors.map((line) => (
              <li key={line} className="site-list-item">
                <span className="site-list-text">
                  <span className="site-list-title">{line}</span>
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
      {error && !stale && (
        <p className="site-banner site-banner-error" role="alert">
          {error}
          <button className="site-assist-chip" onClick={dismiss}>Dismiss</button>
        </p>
      )}
      <main className="site-main">
        {choosing ? <SnapshotChooser /> : sitePage === "board" ? <BuildBoard /> : <InspectionsList />}
      </main>
      <SiteNav />
    </div>
  );
}
