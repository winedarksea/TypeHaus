"""Several picked variants as one: merge their overrides, then build the house once.

Picks merge in the file's area order. Different settings simply both apply, before resolve, so
each is rebuilt from the combined house. Where two picks set one setting differently, a matching
``[[combine]]`` rule decides; without one the later area wins and a note says so.
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any

from typehaus.diff.variants import (
    LayerThicknessOverride,
    VariantCatalog,
    VariantSpec,
    apply_layer_thickness,
    find_variant,
    load_catalog,
)
from typehaus.findings import HouseInputError

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.source.loader import LoadResult


@dataclass(frozen=True)
class CombinedVariant:
    """One buildable house made of ``picks``, with a line per overlap nobody decided."""

    spec: VariantSpec
    picks: tuple[str, ...]
    notes: tuple[str, ...] = ()

    @property
    def key(self) -> str:
        """The canonical ``a,b``: the same picks in any order name the same house."""
        return ",".join(self.picks)

    @property
    def directory_name(self) -> str:
        return "+".join(self.picks)


def split_names(names: str) -> tuple[str, ...]:
    """``"a, b"`` as ``("a", "b")``."""
    return tuple(dict.fromkeys(part.strip() for part in names.split(",") if part.strip()))


def combine_variants(catalog: VariantCatalog, names: Iterable[str]) -> CombinedVariant:
    """One merged spec for ``names``. Raises on an unknown name or two picks from one area."""
    order = {area.name: index for index, area in enumerate(catalog.areas)}
    declared = {spec.name: index for index, spec in enumerate(catalog.variants)}
    specs = [find_variant(catalog.variants, name) for name in dict.fromkeys(names)]
    if not specs:
        raise ValueError("no variant named")
    specs.sort(key=lambda s: (order[s.area] if s.area else len(order), declared[s.name]))
    taken: dict[str, str] = {}
    for spec in specs:
        if spec.area and spec.area in taken:
            raise ValueError(f"{taken[spec.area]!r} and {spec.name!r} are both choices for "
                             f"area {spec.area!r}; pick one")
        if spec.area:
            taken[spec.area] = spec.name
    picks = tuple(spec.name for spec in specs)
    if len(specs) == 1:
        return CombinedVariant(specs[0], picks)

    merged: dict[Hashable, Any] = {}
    setter: dict[Hashable, VariantSpec] = {}
    overlaps: dict[Hashable, list[VariantSpec]] = {}
    for spec in specs:
        for setting, value in _settings(spec).items():
            if setting in merged and merged[setting] != value:
                overlaps.setdefault(setting, []).append(setter[setting])
            merged[setting], setter[setting] = value, spec
    decided: dict[Hashable, Any] = {}
    for rule in catalog.combines:
        if rule.of <= set(picks):
            decided.update(_settings(rule.overrides))
    notes = tuple(_note(setting, losers, setter[setting])
                  for setting, losers in overlaps.items() if setting not in decided)
    return CombinedVariant(_spec("+".join(picks), {**merged, **decided}), picks, notes)


def _settings(spec: VariantSpec) -> dict[Hashable, Any]:
    """Every override of ``spec`` under one key per thing it sets."""
    return {
        **{("swap", tag): new for tag, new in spec.assembly_swaps.items()},
        **{("layer", item.assembly, item.layer): item.thickness_in
           for item in spec.layer_thickness},
        **{("parameter", name): value for name, value in spec.parameter_overrides.items()},
    }


def _spec(name: str, settings: dict[Any, Any]) -> VariantSpec:
    return VariantSpec(
        name=name,
        assembly_swaps={key[1]: value for key, value in settings.items() if key[0] == "swap"},
        layer_thickness=tuple(LayerThicknessOverride(key[1], key[2], value)
                              for key, value in settings.items() if key[0] == "layer"),
        parameter_overrides={key[1]: value for key, value in settings.items()
                             if key[0] == "parameter"})


def _note(setting: Any, losers: list[VariantSpec], winner: VariantSpec) -> str:
    what = {"swap": "the assembly in place of", "layer": "the thickness of",
            "parameter": "the setting"}[setting[0]]
    names = dict.fromkeys(_label(spec) for spec in losers if spec is not winner)
    return (f"{', '.join(names)} and {_label(winner)} both change {what} "
            f"{'.'.join(setting[1:])}. {_label(winner)} wins.")


def _label(spec: VariantSpec) -> str:
    return spec.label or spec.name


def select_variants(directory: Path, names: str) -> CombinedVariant:
    """The house's variants called ``names`` (``"a"`` or ``"a,b"``), combined."""
    try:
        return combine_variants(load_catalog(directory), split_names(names))
    except ValueError as exc:
        raise HouseInputError(str(exc)) from exc


def load_combined(directory: Path, combined: CombinedVariant) -> LoadResult:
    """``load_plan`` with the combined overrides applied."""
    from typehaus.diff.compare import apply_assembly_swaps
    from typehaus.source import load_plan

    spec = combined.spec
    try:
        loaded = load_plan(directory, parameter_overrides=spec.parameter_overrides)
        if loaded.plan is None:
            return loaded
        plan = apply_assembly_swaps(loaded.plan, spec.assembly_swaps)
        return replace(loaded, plan=apply_layer_thickness(plan, spec.layer_thickness))
    except ValueError as exc:
        raise HouseInputError(str(exc)) from exc
