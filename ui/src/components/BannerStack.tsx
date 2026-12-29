import type { ReactNode } from "react";
import { useStore } from "../state/store";
import { BuildFailureBanner, UiBuildBanner } from "./BuildFailure";
import { ConflictBanner, EngineStaleBanner, LoadErrorBanner } from "./ConflictBanner";
import { VariantPill } from "./VariantPill";

// Mounted once over the whole stage rather than inside the plan pane: a stale engine, an
// incomplete model or a lost edit is just as true in 3D-only mode, and in split it must not
// show twice.
export function BannerStack({ children }: { children?: ReactNode }) {
  return (
    <div className="banner-stack">
      <ConflictBanner />
      <EngineStaleBanner />
      <UiBuildBanner />
      <BuildFailureBanner />
      <LoadErrorBanner />
      <VariantPill />
      {children}
      <LocatorBackChip />
    </div>
  );
}

// After a jump, the way back to where the user was (storey, view, selection, open panel).
function LocatorBackChip() {
  const previous = useStore((s) => s.viewHistory[s.viewHistory.length - 1]);
  const goBack = useStore((s) => s.goBack);
  const clear = useStore((s) => s.clearViewHistory);
  if (!previous) return null;
  const toIssues = previous.closedPanel === "issues";
  return (
    <div className="locator-back" role="group" aria-label="Return from jump">
      <button className="btn" onClick={goBack} title="Restore the view, floor and selection before the jump">
        ← {toIssues ? "Back to Issues" : "Back"}
      </button>
      <button className="btn" onClick={clear} aria-label="Dismiss Back">×</button>
    </div>
  );
}
