"""``--variant NAMES`` for ``haus check`` and ``haus render``: the house with variants picked."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.source.loader import LoadResult

HELP = ("Build variants declared in variants.toml instead of the plan as authored: a name, or "
        "several from different areas, a,b.")


def load_selected(directory: Path, names: str | None) -> LoadResult:
    """``load_plan``, with the overrides of the named variants applied."""
    from typehaus.diff.variant_combine import load_combined, select_variants
    from typehaus.source import load_plan

    if names is None:
        return load_plan(directory)
    combined = select_variants(directory, names)
    for note in combined.notes:  # stderr, so --json stays JSON
        print(f"note: {note}", file=sys.stderr)
    return load_combined(directory, combined)


def out_dir(directory: Path, names: str | None) -> Path:
    """``out/``, or ``out/variants/<a+b>/`` so a variant never overwrites the base house."""
    if names is None:
        return directory / "out"
    from typehaus.diff.variant_combine import select_variants

    return directory / "out" / "variants" / select_variants(directory, names).directory_name
