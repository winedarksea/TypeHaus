"""``ui/src/generated/vocabulary.json`` is what the viewer imports; it must not go stale.

The UI has no second table of its own, so the one drift left is a checked-in copy nobody
regenerated after editing an engine table.
"""

from __future__ import annotations

import json

from _helpers import REPO_ROOT

from typehaus.emit.vocabulary_manifest import build_vocabulary_manifest

VOCABULARY_JSON = REPO_ROOT / "ui" / "src" / "generated" / "vocabulary.json"


def test_the_checked_in_manifest_matches_a_fresh_build() -> None:
    fresh = build_vocabulary_manifest()
    checked_in = json.loads(VOCABULARY_JSON.read_text())
    stale = sorted(key for key in fresh.keys() | checked_in.keys()
                   if fresh.get(key) != checked_in.get(key))
    assert not stale, (
        f"vocabulary.json is stale in {stale}: regenerate it with "
        "typehaus.emit.vocabulary_manifest.write_vocabulary_manifest")
