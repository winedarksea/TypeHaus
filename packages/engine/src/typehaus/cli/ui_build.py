"""The checkout's own editor bundle: is ``ui/dist`` current, and if not, rebuild it.

Only a checkout has a ``ui/`` to build. A pip install serves the copy staged in the wheel and
never reaches this module's npm call.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

_INPUTS = ("src", "index.html", "package.json", "package-lock.json", "vite.config.ts",
           "tsconfig.json")
_BUILD_INFO = "build-info.json"  # written by the plugin in ui/vite.config.ts
# landing/build-site.mjs builds the website's in-browser app into the same ui/dist.
_SITE_BUILD_ENV = ("VITE_PWA_STANDALONE", "VITE_PUBLIC_SITE", "HAUS_PUBLIC")
_ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_ERROR_LINES = 60


@dataclass(frozen=True)
class UiBundle:
    dist: Path | None
    error: str | None = None  # why it is missing or out of date


def find_checkout_ui() -> Path | None:
    """The ``ui/`` of the checkout around the cwd, else of the one this engine runs from."""
    for anchor in (Path.cwd(), Path(__file__).resolve().parent):
        for node in (anchor, *anchor.parents):
            if _is_editor(node / "ui"):
                return (node / "ui").resolve()
    return None


def _is_editor(ui: Path) -> bool:
    try:
        return json.loads((ui / "package.json").read_text())["name"] == "typehaus-ui"
    except (OSError, ValueError, KeyError, TypeError):
        return False


def is_stale(ui: Path) -> bool:
    """True when a source is newer than the bundle, or the bundle is the website's."""
    dist = ui / "dist"
    try:
        built = (dist / "index.html").stat().st_mtime
        if json.loads((dist / _BUILD_INFO).read_text())["standalone"]:
            return True
    except (OSError, ValueError, KeyError, TypeError):
        return True
    return any(_newest(ui / name) > built for name in _INPUTS)


def _newest(path: Path) -> float:
    """Folder times count too: deleting a file touches nothing else."""
    if not path.is_dir():
        return path.stat().st_mtime if path.exists() else 0.0
    times = [path.stat().st_mtime]
    for root, folders, files in os.walk(path):
        for name in (*folders, *files):
            try:
                times.append(os.stat(os.path.join(root, name)).st_mtime)
            except OSError:  # an editor's swap file, gone between the walk and the stat
                continue
    return max(times)


def missing_tooling(ui: Path) -> str | None:
    """What stops npm from running here, with the fix; ``None`` when nothing does."""
    if shutil.which("node") is None or shutil.which("npm") is None:
        return "Node.js is not installed. Install Node 20 or newer, then run `npm ci` in " + str(ui)
    if not (ui / "node_modules" / "vite" / "bin" / "vite.js").is_file():
        return f"The editor's packages are not installed. Run `npm ci` in {ui}"
    return None


def build(ui: Path) -> str | None:
    """Run ``npm run build``. Returns ``None``, or the end of its output when it failed."""
    missing = missing_tooling(ui)
    if missing is not None:
        return missing
    env = {k: v for k, v in os.environ.items() if k not in _SITE_BUILD_ENV}
    npm = shutil.which("npm") or "npm"  # the full path: Windows will not find npm.cmd by name
    done = subprocess.run(
        [npm, "run", "build"], cwd=ui, env={**env, "NO_COLOR": "1"}, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
        errors="replace")
    if done.returncode == 0:
        return None
    lines = _ANSI.sub("", done.stdout).strip().splitlines()
    return "\n".join(lines[-_ERROR_LINES:]) or f"npm run build exited {done.returncode}"


def current_bundle(ui: Path, *, allow_build: bool, announce=lambda _line: None) -> UiBundle:
    """The bundle to serve, rebuilt first if it is stale. A failed build keeps the old one and
    never falls back to the packaged UI, which may be months older than this checkout."""
    error = None
    if allow_build and is_stale(ui):
        announce("building the editor (ui/ changed since the last build)...")
        error = build(ui)
    dist = ui / "dist"
    if (dist / "index.html").is_file():
        return UiBundle(dist, error)
    return UiBundle(None, error or f"The editor is not built. Run `npm run build` in {ui}")
