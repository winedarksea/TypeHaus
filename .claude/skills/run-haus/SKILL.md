---
name: run-haus
description: Start, reuse or restart the Type:Haus app (engine + editor) on a house, to look at a change in the browser. Use when asked to run, open or screenshot the app, or to check a UI, engine or plan change in it.
---

# Run the app

```bash
.venv/bin/haus serve houses/starter          # use the app, or check a plan or engine change
.venv/bin/haus serve houses/starter --dev    # while editing ui/src: hot reload
```

Run it in the background from the repo root. It is up when it prints:

```
HAUS_READY url=http://127.0.0.1:8765/ house=houses/starter model=ok
```

Open that `url`; the port moves when 8765 is busy. The starter loads in about 5 s, catlin in
about 15 s, plus about 6 s when the editor has to be rebuilt.

- `model=error`: the house does not build. The page and `GET <url>model` name the file and line.
  Fix the source and save; there is no need to restart.
- Exits 0 with "already serving this house at ...": use that address.
- Exits 1 with "from old engine code": restart that server, as below. It may be the person's own,
  and a restart clears its undo history, so ask before restarting one you did not start.
- `--port N` (or `PORT`) is used or refused, never moved.

## After an edit

| Edited | Do |
|---|---|
| `houses/<name>/plan`, `params` | nothing: it reloads |
| `houses/<name>/preferences.toml` | `curl -X POST <url>build` |
| `packages/engine/` | `curl -X POST <url>restart`, then wait for the next `HAUS_READY` |
| `ui/` | with `--dev` nothing; otherwise stop it and run it again |

A refused restart answers 422 with the import error and leaves the old server running.

Try edits on a copy of a house, not on `houses/`: the editor writes to the plan source.
To drive the page from a script, use `ui/scripts/lib/cdp.mjs` and `ui/scripts/lib/liveHouse.mjs`.
