"""``--variant NAME`` for ``haus check`` and ``haus render``: one declared variant of a house."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import typer

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.source.loader import LoadResult

HELP = "Build a variant declared in variants.toml instead of the plan as authored."


def load_selected(directory: Path, name: str | None) -> LoadResult:
    """``load_plan``, with a variant's overrides applied when one is named."""
    from typehaus.source import load_plan

    if name is None:
        return load_plan(directory)
    from typehaus.diff.compare import apply_assembly_swaps
    from typehaus.diff.variants import apply_layer_thickness, find_variant, load_variants
    from typehaus.findings import HouseInputError

    try:
        spec = find_variant(load_variants(directory), name)
        loaded = load_plan(directory, parameter_overrides=spec.parameter_overrides)
        if loaded.plan is None:
            return loaded
        plan = apply_assembly_swaps(loaded.plan, spec.assembly_swaps)
        return replace(loaded, plan=apply_layer_thickness(plan, spec.layer_thickness))
    except ValueError as exc:
        raise HouseInputError(str(exc)) from exc


def out_dir(directory: Path, name: str | None) -> Path:
    """``out/``, or ``out/variants/<name>/`` so a variant never overwrites the base house."""
    if name is None:
        return directory / "out"
    if Path(name).name != name or name in (".", ".."):
        raise typer.BadParameter(f"variant name {name!r} cannot name a directory")
    return directory / "out" / "variants" / name
