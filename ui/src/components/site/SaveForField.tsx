import { useEffect, useState } from "react";
import type { Visit } from "../../model/scheduleTypes";
import { useStore } from "../../state/store";
import { houseIdentity } from "../../state/siteCache";
import { readFieldRecord, saveForField, type FieldRecord } from "../../state/fieldCache";
import { syncStamp } from "./syncAge";

/**
 * Keep this visit's sheets and the board on the device. The list below is the receipt:
 * every item says whether it was kept and when, and a failure says why, here where the
 * action was taken rather than in a toast that is gone before the owner reaches the basement.
 */
export function SaveForField({ visit, sheets }: { visit: Visit; sheets: string[] }) {
  const client = useStore((s) => s.client);
  const writable = useStore((s) => s.writable);
  // The board's own house first: that is whose snapshot is kept. Primitives only — a fresh
  // object from a selector would re-render forever.
  const siteHouse = useStore((s) => s.siteHouse);
  const liveId = useStore((s) => houseIdentity(s.model, s.project)?.id ?? null);
  const liveName = useStore((s) => houseIdentity(s.model, s.project)?.name ?? "");
  const house = siteHouse ?? (liveId ? { id: liveId, name: liveName } : null);
  const houseId = house?.id ?? null;
  const [record, setRecord] = useState<FieldRecord | null>(null);
  // Re-read when the house is named or changes: the receipt is per house and visit.
  useEffect(() => setRecord(houseId ? readFieldRecord(houseId, visit.slug) : null),
    [houseId, visit.slug]);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  const save = async () => {
    if (!house) return;
    setSaving(true);
    setNotice(null);
    // Same generation and same house as at the click, or the save is abandoned.
    const gen = useStore.getState().siteGeneration();
    const isCurrent = () => {
      const s = useStore.getState();
      const id = s.siteHouse?.id ?? houseIdentity(s.model, s.project)?.id ?? null;
      return s.siteGeneration() === gen && id === house.id;
    };
    try {
      const saved = await saveForField(client, house, visit, sheets, isCurrent);
      if (saved && isCurrent()) setRecord(saved);
      else setNotice(`House changed, not saved — ${house.name || "the old house"} was no longer open.`);
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="site-section">
      <h3 className="site-section-head">Save for field</h3>
      <button
        className="site-button" disabled={!house || !writable || saving} onClick={() => void save()}
        title={!house ? "The house is not known yet" : !writable ? "Reconnect to the engine to save" : ""}
      >
        {saving ? "Saving…" : record ? "Save again" : "Save for field"}
      </button>
      {notice && <p className="site-support" role="status">{notice}</p>}
      {record && (
        <ul className="site-list" aria-label={`Saved ${syncStamp(record.at)}`}>
          {record.items.map((item) => (
            <li key={item.label} className="site-list-item">
              <span className={`site-dot ${item.ok ? "site-dot-done" : "site-dot-blocked"}`} aria-hidden />
              <span className="site-list-text">
                <span className="site-list-title">
                  {item.label} — {item.ok ? "saved" : "not available offline"}
                </span>
                <span className="site-list-support">
                  {item.at ? `${syncStamp(item.at)} · ` : ""}{item.detail}
                </span>
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
