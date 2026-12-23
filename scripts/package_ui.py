#!/usr/bin/env python3
"""Stage the built UI into the package so `pip install typehaus && haus serve` works.

`haus serve` delivers the compiled browser app; without this step a pip-installed engine
answers `/` with the "UI not built" 404 and the only way to get the editor is a checkout
plus node. Run it after `cd ui && npm run build` and before `python -m build packages/engine`
— the wheel's `artifacts` entry picks up whatever this leaves behind.

`houses/` holds the standalone PWA's bundled demo houses. `haus serve` never reads them, and a
local build's copy carries the houses' own prices, so the wheel leaves the folder out.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ui" / "dist"
TARGET = ROOT / "packages" / "engine" / "src" / "typehaus" / "server" / "static"

# The PWA's demo houses, not part of the engine.
EXCLUDE = {"houses"}


def main() -> int:
    if not (SOURCE / "index.html").is_file():
        print(f"no built UI at {SOURCE} — run `cd ui && npm run build` first", file=sys.stderr)
        return 1
    if TARGET.exists():
        shutil.rmtree(TARGET)
    shutil.copytree(SOURCE, TARGET, ignore=lambda _d, names: {n for n in names if n in EXCLUDE})
    size = sum(f.stat().st_size for f in TARGET.rglob("*") if f.is_file())
    print(f"staged {SOURCE} -> {TARGET} ({size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
