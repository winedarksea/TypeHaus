"""The file watcher: an outside edit to the house rebuilds it and tells every client (< 2 s)."""

from __future__ import annotations

import logging
from pathlib import Path

from typehaus.server.events import EventBus
from typehaus.server.state import ProjectState

log = logging.getLogger("typehaus.server")

# What a broken house may be waiting on: any source or settings file, wherever it sits.
_ANY_SOURCE = frozenset({".py", ".toml", ".json"})


# Files outside plan/ that a build reads: preferences and suppressions, the place, the declared
# variants, and the imported furniture catalog.
_SETTINGS = frozenset({"preferences.toml", "jurisdiction.toml", "variants.toml",
                       "furniture/imports.json"})


async def watch_house(state: ProjectState, bus: EventBus) -> None:
    """Watch the house; on an external edit, seal the journal, rebuild, and notify."""
    from starlette.concurrency import run_in_threadpool  # deferred: the `serve` extra
    from watchfiles import awatch

    # Watch the stable house root rather than only an already-existing assets directory.
    # The filter below excludes `out/` and other runtime byproducts, while allowing
    # the very first confirmed catalog import to create assets/placeables.json after serve.
    async for changes in awatch(state.house_dir):
        paths = [Path(path) for _kind, path in changes]
        if not any(is_project_source_change(state.house_dir, path, broken=state.broken)
                   for path in paths):
            continue
        try:
            # The coordinator hashes plan/ and the placeables catalog, which is how our own
            # writeback is told from an outside edit. Of the other files the server writes
            # only preferences.toml (an underlay calibration), which costs a second rebuild.
            edited = await run_in_threadpool(state.coordinator.check_external_edit)
            if not edited and not any(
                    _outside_the_hash(state.house_dir, path, state.broken) for path in paths):
                continue
            await run_in_threadpool(state.rebuild)
        except Exception:  # noqa: BLE001 - a file vanishing mid-read must not end the watcher
            log.exception("reloading after a file change failed; waiting for the next one")
            continue
        await bus.broadcast({"type": "file-changed",
                             "revision": state.revision(),
                             "ok": state.ok, "origin": "external"})


def is_project_source_change(house_dir: Path, path: Path, *, broken: bool = False) -> bool:
    top = _parts(house_dir, path)[:1]
    return top in (("plan",), ("assets",)) or _outside_the_hash(house_dir, path, broken)


def _outside_the_hash(house_dir: Path, path: Path, broken: bool) -> bool:
    parts = _parts(house_dir, path)
    if not parts or parts[0] in ("plan", "assets", "out"):
        return False
    return (parts[0] == "params" or "/".join(parts) in _SETTINGS
            or (broken and path.suffix in _ANY_SOURCE))


def _parts(house_dir: Path, path: Path) -> tuple[str, ...]:
    """``path`` from the house directory down; empty outside it."""
    try:
        return path.resolve().relative_to(house_dir.resolve()).parts
    except ValueError:
        return ()
