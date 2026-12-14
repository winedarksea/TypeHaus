# Review baseline format

A **review baseline** is a fixed "last reviewed" snapshot of one house. Changes made outside
the browser (a coding agent, a hand edit, an engine change) are listed against it until a
reviewer explicitly advances it. Saves, reloads and server restarts never move it.

Code: `typehaus/review/` (projection, baseline file, changes), `server/review_api.py`,
`cli/cmd_review.py`. All field names are snake_case and stable.

## File

`houses/<name>/out/review/baseline.json` (gitignored; the reviewer's state, not the house's).
Written atomically. A file with an unknown `format` reads as no baseline.

```jsonc
{
  "format": 1,
  "baseline_id": "f8e5411e5e10",          // new per mark
  "created_at": "2026-12-14T05:21:52+00:00",
  "label": "before stair rework", "note": null,
  "house": "Catlin House",
  "source_hash": "…16 hex",               // plan source; same as GET /model contentHash
  "engine_fingerprint": "…16 hex",        // sha256 of the typehaus package's .py sources
  "output_hash": "…16 hex",               // sha256 of `elements`
  "findings_complete": true,              // false: marked before the check tier finished
  "elements": [ /* review element, below */ ],
  "findings": [ /* open finding, below */ ]
}
```

**Review element**: one per reviewable element, sorted by tag.

```jsonc
{
  "uid": "W102AAAAAA", "tag": "W-102", "ifc_class": "IfcWall", "storey": "main",
  "room": "RM-Main",                       // owning room (axis cell) at the centroid, or null
  "global_id": "…", "centroid": [x, y, z], "bbox": [dx, dy, dz], "axis_dir": [ux, uy],
  "attrs": {"assembly": "…"},
  "footprint": {
    "bbox": [min_x, min_y, max_x, max_y],  // plan, metres
    "ring": [[x, y], …] | null,            // closed outline
    "line": [[x, y], …] | null             // polyline for runs (pipe/duct/conduit/light)
  }
}
```

Coverage: walls, openings (ring = host wall depth by opening width), placeables, device
boxes, light runs (from `diff.ifc_adapter.baseline_elems`), plus rooms (`IfcSpace`,
attrs include `floor_finish`), pipe/duct/conduit runs (`run:<kind>`) and authored solids
(`solid:<category>`: slabs, footings, columns, beams…). Not covered: floors, roofs, stairs,
framing members, wall finishes and derived pieces. An engine change that moves only those
shows as `engine_changed` with no element rows.

**Open finding**: FAIL, UNKNOWN and ADVISORY only, one row per `check_id` + sorted
`element_tags` (worst result kept; `count` = findings sharing the key, so a second untagged
instance reads as `changed`):
`{"check_id", "element_tags": [..], "severity": "error|warn", "result", "message", "count"}`.
An unreadable baseline file is a 409 naming it (delete and mark again), never a silent null.

## Endpoints

| Method | Path | Returns |
|---|---|---|
| GET | `/review/baseline` | `{"baseline": <identity> \| null}` |
| POST | `/review/baseline` | body `{label?, note?}`; snapshots the **live** model; `{"baseline": <identity>}`, 503 if the model does not load |
| DELETE | `/review/baseline` | `{"deleted": bool}` |
| GET | `/review/changes` | changes JSON, or `{"baseline": null}` with no baseline; 503 if the model does not load, 409 if the baseline file is unreadable |

`<identity>` is the file without `elements`/`findings`, plus `element_count` and
`open_finding_count`. POST waits (up to 180 s each) for pending source writes to land and for an
in-flight check tier, then snapshots; concurrent marks are serialized.

POST and DELETE broadcast on `WS /events`: `{"type": "review-baseline", "baseline_id": "…" | null}`.
`file-changed` carries `origin`: `external` (the file watcher), `request` (this server's own
POST/PUT, e.g. adding a floor) or `writeback` (an edit reconciled to source). The browser announces
"Model updated · Review changes" only for `external` (or a missing origin, from an older server).

Changes are cached per (baseline_id, server revision, checks_pending); the revision is the
concurrency token. `current.source_hash` is re-read on every request.

## Changes JSON

```jsonc
{
  "baseline": { /* identity */ },
  "current": {"source_hash": "…", "engine_fingerprint": "…", "output_hash": "…",
              "revision": "…", "engine_stale": false},   // revision/engine_stale: server only
  "source_changed": true, "engine_changed": false, "output_changed": true,
  "checks_pending": false,
  "counts": {"moved": 3, "deleted": 1},      // by kind
  "by_storey": {"main": 4},
  "changes": [{
    "kind": "moved",   // added|deleted|replaced|moved|rotated|rehosted|resized|attr-changed
    "tag": "W-102", "was_tag": null, "ifc_class": "IfcWall",
    "uid": "W102AAAAAA",                     // current uid; the baseline's for `deleted`
    "storey": "main", "room": "RM-Main",
    "delta": "moved 1'-0\" east; width changed to 26'-6\"",   // measured, never a cause
    "confidence": 1.0,
    "old": {"bbox": […], "ring": […], "line": null},          // null for `added`
    "new": {"bbox": […], "ring": […], "line": null}           // null for `deleted`
  }],
  "findings": {
    "status": "ok",          // | "checks_pending" | "baseline_incomplete" | "not_run" (CLI --no-checks)
    "new": [/* open finding */], "resolved": [/* open finding */],
    "changed": [/* open finding + "was_result", "was_count" (result or count moved) */],
    "unchanged_count": 155                   // null unless status is "ok"
  }
}
```

When `findings.status` is not `ok` the lists are empty: either side would read every
check-tier finding as resolved or new. A finding whose `element_tags` change appears as one
`resolved` and one `new`.

## CLI

```
haus review mark houses/<name> [--label TEXT] [--note TEXT] [--no-checks]
haus review changes houses/<name> [--json] [--no-checks]
```

Both build fresh (load, resolve, checks: ~40 s on catlin; `--no-checks` ~10 s and withholds
finding deltas). `changes` with no baseline exits 1 (`{"baseline": null}` with `--json`).
