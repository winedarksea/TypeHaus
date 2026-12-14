import { useStore } from "../../state/store";
import { syncAge, syncStamp } from "./syncAge";

/**
 * A cold offline launch that cannot name its house. One origin may have served several
 * houses, so no snapshot is shown until the owner picks one by name; it stays read-only.
 */
export function SnapshotChooser() {
  const snapshots = useStore((s) => s.siteSnapshots);
  const choose = useStore((s) => s.chooseSiteSnapshot);
  return (
    <section className="site-section">
      <h2 className="site-section-head">Which house?</h2>
      <p className="site-support">
        The engine is not reachable, so this device cannot tell which house it serves. Pick a
        saved board — it is read-only until the engine is back.
      </p>
      <ul className="site-list">
        {snapshots.map(({ house, at }) => (
          <li key={house.id} className="site-list-item">
            <button className="site-list-text" onClick={() => choose(house.id)}>
              <span className="site-list-title">{house.name}</span>
              <span className="site-list-support">
                last synced {syncStamp(at)} ({syncAge(at)})
              </span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
