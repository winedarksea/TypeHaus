# Drawings, renders and print

Read before you change a view, a render or `haus print`. More: `docs/review-exports.md`, `docs/permit-prints.md`.

`--view section` draws the derived house-centre cut; **`--slice <TAG>` (or `--slice all`)
reaches a section the HOUSE authored**, and both come out annotated through the one
`build_annotated_section` that `haus print`'s A-301 series uses — datums, ground line, room
names, with the room names and detail callouts clipped to the slice's own crop. A DETAIL is
not reachable that way: it is its own view, cut with a joint plan and its own paper.

All three `haus render` formats share one **review-layer stack** (`emit/draw/review_layers.py`,
`docs/review-exports.md`): the SVG groups by it, the PSD is one raster layer per entry (for
markup in Procreate — open it from the **Gallery**, inserting flattens it), and the PNG is the
same picture flattened. Rasters size by `--long-edge` (default 4096) **or** `--dpi`, never both.
`haus print` is deliberately outside all of this — the review stack re-orders, and the submittal
deliverable does not get restacked as a side effect.

`haus check` exits 1 on any FAIL, not only on an ERROR — `--exit-on error` is the older,
looser gate, and `scripts/verify.sh` does **not** use it on catlin: the reference house is
held to a clean report, 0 FAIL. So is `houses/starter`; its one suppression is the placeholder
parcel's survey line (`--no-suppress` shows it), which a new house closes with its survey.
FAIL means something is wrong; ADVISORY means an owner may decline
(decision #211: author with `defect` / `recommendation`, and a CODE or STRUCTURAL check always
answers). A suppressed finding leaves its permit line open (#210).

A printed sheet is composed of **views with stable ids** (decision #183, `docs/permit-prints.md`):
cite `view_index(model).cite("schedule.doors")`, never a sheet number, and group sheets in
`[[print.sheets]]`. Sheets print builder's words: no model tag or check id. Views group onto sheets
by default, plans of a series share a scale and place, and a set that loses a controlling dimension
is not issued (decision #192); `--field` adds one-job task pages.

## The server

`haus serve` watches `houses/<name>/` only. After editing anything under
`packages/engine/`, **restart the server** or the viewer shows stale geometry: the page's
**Restart engine** button, or `curl -X POST <url>restart` (it refuses, and keeps the old server,
when the engine on disk does not import). A house that does not build is served as its errors
(`GET /model` without `storeys`), never a crash: `server/build_failure.py` catches whatever load,
resolve, preferences or checks raise.
