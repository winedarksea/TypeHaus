import type { ReactNode } from "react";
import { sourceLabel, type BuildFailure } from "../model/buildFailure";
import { useStore } from "../state/store";

// The house's own source does not build. With no model yet this is the whole pane; with one,
// the last good model stays up under a banner. Both clear on the next save that builds.

function ErrorList({ failure }: { failure: BuildFailure }) {
  return (
    <ul className="build-errors">
      {failure.errors.map((error, index) => (
        <li key={index}>
          {error.source_loc && <code>{sourceLabel(error.source_loc)}</code>}
          <pre>{error.message}</pre>
          {error.fix_hint && <div className="muted">{error.fix_hint}</div>}
        </li>
      ))}
    </ul>
  );
}

export function BuildFailurePane({ failure }: { failure: BuildFailure }) {
  return (
    <div className="build-failure" role="alert">
      <h2>This house does not build</h2>
      <p className="muted">Fix the source and save. The model opens here as soon as it builds.</p>
      <ErrorList failure={failure} />
    </div>
  );
}

export function BuildFailureBanner() {
  const failure = useStore((s) => s.buildFailure);
  const hasModel = useStore((s) => s.model !== null);
  if (!failure || !hasModel) return null;
  const first = failure.errors[0];
  const more = failure.errors.length - 1;
  return (
    <Notice text={
      <>
        ⚠ The house no longer builds{first?.source_loc ? <>: <code>{sourceLabel(first.source_loc)}</code></> : null}
        {more > 0 ? ` and ${more} more` : ""}. You are looking at the last good model, and editing is paused.
      </>
    }>
      <ErrorList failure={failure} />
    </Notice>
  );
}

/** The page itself is an old build: `npm run build` failed when `haus serve` started. */
export function UiBuildBanner() {
  const output = useStore((s) => s.project?.ui_build_error);
  if (!output) return null;
  return (
    <Notice text="⚠ The editor did not build, so this page is the previous version of it.">
      <pre>{output}</pre>
    </Notice>
  );
}

function Notice({ text, children }: { text: ReactNode; children: ReactNode }) {
  return (
    <div className="banner banner-notice" role="alert">
      <span>{text}</span>
      <details>
        <summary>Details</summary>
        {children}
      </details>
    </div>
  );
}
