"""Snapshot identity: plan source, engine build and resolved output, kept apart.

Plan source alone misses an engine edit that moves geometry under identical house files, so
the engine build is fingerprinted too, and the projection itself is hashed as the output.
"""

from __future__ import annotations

import functools
import hashlib
import json
from pathlib import Path
from typing import Any

import typehaus

_PACKAGE_ROOT = Path(typehaus.__file__).resolve().parent
_HASH_CHARS = 16


@functools.cache
def engine_fingerprint() -> str:
    """sha256 over the ``typehaus`` package's ``.py`` sources (~75 ms, once per process).

    Sampled on first call, so a server calls it at startup to name the code it imported.
    """
    digest = hashlib.sha256()
    for path in sorted(_PACKAGE_ROOT.rglob("*.py")):
        digest.update(path.relative_to(_PACKAGE_ROOT).as_posix().encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()[:_HASH_CHARS]


def source_hash(house_dir: Path) -> str:
    """The loader's plan-source hash — the same ``contentHash`` ``GET /model`` reports."""
    from typehaus.source.loader import _content_hash

    return _content_hash(house_dir)


def output_hash(elements: list[dict[str, Any]]) -> str:
    """Hash of the review projection: equal hashes mean no element change to report."""
    payload = json.dumps(elements, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()[:_HASH_CHARS]


def baseline_path(house_dir: Path) -> Path:
    return Path(house_dir) / "out" / "review" / "baseline.json"
