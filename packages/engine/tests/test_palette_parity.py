"""Member-colour parity between the glTF emitter and the three.js viewer.

``_PALETTE`` (``emit/gltf/palette.py``) used to be mirrored by a second, hand-authored table
in TypeScript — ``CATEGORY_COLOR`` in ``ui/src/three/members.ts`` — linked only by a test that
read the TypeScript as text. That drifted: ``rafter``/``blocking``/``outlooker``/
``barge_rafter`` were missing from *both* (the "garage truss should visualize as wood" report)
and the truss keys existed engine-side only. That was ~470 framing members rendering as the
neutral grey fallback.

The second table is gone. ``members.ts`` now imports ``ui/src/generated/vocabulary.json`` —
generated from ``_PALETTE`` by ``emit/vocabulary_manifest.py`` — directly, so a TypeScript
table with its own typo or its own stale entry is no longer a thing that can exist. What is
still possible is the checked-in JSON going stale (``test_vocabulary_manifest.py``); here,
every emitted member category has a colour.
"""

from __future__ import annotations

import pytest

from typehaus.emit.gltf.emitter import _PALETTE


@pytest.fixture(scope="module")
def catlin_member_categories(catlin_model_ro) -> set[str]:
    model = catlin_model_ro
    categories: set[str] = set()
    for host in (*model.walls, *model.floors, *model.roofs, *model.stairs):
        for member in host.members:
            categories.add(member.category.lower())
    return categories


def test_every_emitted_member_category_has_an_engine_color(catlin_member_categories) -> None:
    missing = sorted(c for c in catlin_member_categories
                     if c not in _PALETTE)
    assert not missing, f"_PALETTE (emit/gltf/palette.py) has no entry for: {missing}"
