// A house that stops building must not take the last good model off the screen, and must not
// read as "Cannot reach engine".
import { EngineError } from "../engine/EngineClient";
import type { Model } from "../model/types";
import { canEnterEdit } from "./editMode";
import { useStore } from "./store";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

const good = (revision: string) => ({
  revision, project: { name: "H", uuid: "u" }, storeys: [{ tag: "main" }], findings: [], walls: [], openings: [], rooms: [],
}) as unknown as Model;
const broken = (revision: string) => ({
  revision, ok: false, findings: [
    { severity: "warn", check_id: "x", message: "aside" },
    { severity: "error", check_id: "loader.syntax_error", message: "'[' was never closed",
      source_loc: { file: "plan/main.py", line: 4 } },
  ],
}) as unknown as Model;

export async function runBuildFailureTests(): Promise<void> {
  const before = useStore.getState();
  let payload = broken("b0");
  let fetches = 0;
  let restart: () => Promise<void> = () => Promise.resolve();
  useStore.setState({ client: {
    ...before.client,
    getModel: async () => { fetches++; return payload; },
    getProject: async () => ({ revision: payload.revision, capabilities: ["restart"] }),
    restartEngine: () => restart(),
  } as never, model: null, engineReady: false, error: null });
  const s = () => useStore.getState();

  await s().reload();
  assert(s().model === null && s().error === null && !s().loading, "broken at open: no model, no engine error");
  assert(s().buildFailure?.errors.length === 1, "only the errors are listed");

  payload = good("g1");
  await s().reloadIfStale("g1");
  assert(s().model?.revision === "g1" && s().buildFailure === null, "a good save clears the failure");
  assert(canEnterEdit(s()), "and editing is available");

  payload = broken("b2");
  await s().reloadIfStale("b2");
  assert(s().model?.revision === "g1", "the last good model stays on screen");
  assert(!canEnterEdit(s()), "editing pauses while the source does not match it");
  const seen = fetches;
  await s().reloadIfStale("b2");
  assert(fetches === seen, "the failure's own revision is not refetched");

  // A refused restart says why; an accepted one settles when the socket is back.
  restart = () => Promise.reject(new EngineError("SyntaxError", 422));
  await s().restartEngine();
  assert(!s().restarting && s().restartError?.endsWith("SyntaxError"), "the import error is shown");
  restart = () => Promise.resolve();
  await s().restartEngine();
  assert(s().restarting && s().restartError === null, "restarting until the socket returns");
  payload = good("g3");
  await s().resync();
  assert(!s().restarting && s().model?.revision === "g3" && s().buildFailure === null,
    "the reconnect reloads the model");

  useStore.setState(before, true);
  console.log("Build failure tests passed.");
}
