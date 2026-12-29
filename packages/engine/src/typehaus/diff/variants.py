"""Named house variants — declared overrides on one base plan (WP2.14).

A variant is *not* a second copy of the house. It is a name plus the short list of overrides
that make it different, declared in the house's ``variants.toml`` next to ``preferences.toml``:

```toml
[[variant]]
name = "2x4-ci"
description = "thinner studs, the insulation moved outboard"
assembly_swaps = { EXT_2X6 = "CATLIN_EXT_2X4" }

[[variant]]
name = "thicker-ci"
description = "3in exterior polyiso instead of 2in"

  [[variant.layer_thickness]]
  assembly = "EXT_2X6"
  layer = "polyiso"
  thickness_in = 3.0
```

An ``area`` puts a variant in the app's Variants panel, one pick per area; picks from different
areas build together (→ :mod:`typehaus.diff.variant_combine`). Without one it is CLI-only.

Every variant resolves from the same authored source, so nothing drifts: building one is
"load the plan, apply these overrides, resolve". An override that names an assembly or layer
the plan does not have is an error, never a silent no-op — a mistyped variant must not quietly
compare a house against itself.
"""

from __future__ import annotations

import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

from typehaus.findings import HouseInputError
from typehaus.quantities import inch

if TYPE_CHECKING:
    from typehaus.diff.compare import VariantSelection
    from typehaus.model.plan import PlanModel

VARIANTS_FILENAME = "variants.toml"
#: ``[study]`` belongs to ``cli/retaining_court_costs``, which reads it itself.
_TABLES = ("area", "variant", "combine", "study")
_OVERRIDE_KEYS = ("assembly_swaps", "layer_thickness", "parameters")
_AREA_KEYS = ("name", "label", "as_drawn")
_VARIANT_KEYS = ("name", "area", "label", "description", *_OVERRIDE_KEYS)
_COMBINE_KEYS = ("of", *_OVERRIDE_KEYS)
_THICKNESS_KEYS = ("assembly", "layer", "thickness_in")


@dataclass(frozen=True)
class LayerThicknessOverride:
    """Retune one layer of one assembly — the CI-thickness sweep, as a declaration."""

    assembly: str
    layer: str
    thickness_in: float

    def label(self) -> str:
        return f"{self.assembly}.{self.layer}={self.thickness_in}in"


@dataclass(frozen=True)
class VariantSpec:
    """One named member of this house's variant set."""

    name: str
    description: str = ""
    assembly_swaps: dict[str, str] = field(default_factory=dict)
    layer_thickness: tuple[LayerThicknessOverride, ...] = ()
    parameter_overrides: dict[str, bool | int | float | str] = field(default_factory=dict)
    area: str | None = None
    label: str = ""

    def selection(self, house: Path) -> VariantSelection:
        from typehaus.diff.compare import VariantSelection

        return VariantSelection(house=Path(house), swaps=dict(self.assembly_swaps),
                                layer_thickness=self.layer_thickness,
                                parameter_overrides=dict(self.parameter_overrides),
                                label=self.name)

    def as_dict(self) -> dict:
        return {
            "name": self.name,
            "area": self.area,
            "label": self.label or self.name,
            "description": self.description,
            "assembly_swaps": dict(self.assembly_swaps),
            "layer_thickness": [
                {"assembly": item.assembly, "layer": item.layer,
                 "thickness_in": item.thickness_in}
                for item in self.layer_thickness
            ],
            "parameter_overrides": dict(self.parameter_overrides),
        }

    @property
    def override_count(self) -> int:
        return (len(self.assembly_swaps) + len(self.layer_thickness)
                + len(self.parameter_overrides))


@dataclass(frozen=True)
class VariantArea:
    """One part of the house the picker offers a choice for."""

    name: str
    label: str
    as_drawn: str = ""

    def as_dict(self) -> dict:
        return {"name": self.name, "label": self.label, "as_drawn": self.as_drawn}


@dataclass(frozen=True)
class CombineRule:
    """``[[combine]]``: the settings that decide when every variant in ``of`` is picked."""

    of: frozenset[str]
    overrides: VariantSpec


@dataclass(frozen=True)
class VariantCatalog:
    """Everything one ``variants.toml`` declares."""

    variants: tuple[VariantSpec, ...] = ()
    areas: tuple[VariantArea, ...] = ()
    combines: tuple[CombineRule, ...] = ()


def load_variants(house_dir: Path) -> tuple[VariantSpec, ...]:
    """The declared variants. A house without the file simply declares none."""
    return load_catalog(house_dir).variants


def load_catalog(house_dir: Path) -> VariantCatalog:
    """Read ``variants.toml``, areas and combine rules included."""
    path = Path(house_dir) / VARIANTS_FILENAME
    if not path.exists():
        return VariantCatalog()
    data = tomllib.loads(path.read_text())
    _known(data, _TABLES, str(path))
    for table in ("area", "variant", "combine"):
        entries = data.get(table, [])
        if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
            raise HouseInputError(f"{path}: write each {table} as a [[{table}]] table")
    areas = tuple(_area(entry, path) for entry in data.get("area", ()))
    specs = tuple(_variant(entry, path) for entry in data.get("variant", ()))
    _unique([area.name for area in areas], f"{path}: duplicate area name(s)")
    _unique([spec.name for spec in specs], f"{path}: duplicate variant name(s)")
    known = {area.name for area in areas}
    for spec in specs:
        if spec.area is not None and spec.area not in known:
            raise HouseInputError(
                f"{path}: variant {spec.name!r} names unknown area {spec.area!r}; "
                f"declared: {', '.join(sorted(known)) or '(none)'}")
    combines = tuple(_combine(entry, specs, path) for entry in data.get("combine", ()))
    return VariantCatalog(specs, areas, combines)


def _unique(names: list[str], problem: str) -> None:
    if duplicates := sorted({name for name in names if names.count(name) > 1}):
        raise HouseInputError(f"{problem} {duplicates}")


def _area(entry: Mapping[str, object], path: Path) -> VariantArea:
    name = entry.get("name")
    if not name:
        raise HouseInputError(f"{path}: every [[area]] needs a name")
    _known(entry, _AREA_KEYS, f"{path}: area {name!r}")
    return VariantArea(str(name), str(entry.get("label") or name),
                       str(entry.get("as_drawn", "")))


def _variant(entry: Mapping[str, Any], path: Path) -> VariantSpec:
    name = entry.get("name")
    if not name:
        raise HouseInputError(f"{path}: every [[variant]] needs a name")
    where = f"{path}: variant {name!r}"
    _known(entry, _VARIANT_KEYS, where)
    if set(str(name)) & set(",/\\") or str(name).startswith("."):  # it names a folder in out/
        raise HouseInputError(f"{where}: a name cannot hold a comma or slash, or start with a dot")
    area = entry.get("area")
    return VariantSpec(
        name=str(name), description=str(entry.get("description", "")),
        area=str(area) if area else None, label=str(entry.get("label", "")),
        **_overrides(entry, path, where))


def _combine(entry: Mapping[str, Any], specs: tuple[VariantSpec, ...],
             path: Path) -> CombineRule:
    names = [str(name) for name in entry.get("of", ())]
    where = f"{path}: [[combine]] of {names}"
    _known(entry, _COMBINE_KEYS, where)
    by_name = {spec.name: spec for spec in specs}
    if unknown := sorted(set(names) - set(by_name)):
        raise HouseInputError(f"{where}: unknown variant(s) {', '.join(unknown)}")
    areas = [by_name[name].area for name in names if by_name[name].area]
    if len(set(names)) < 2 or len(set(areas)) < len(areas):
        raise HouseInputError(f"{where}: needs two or more variants from different areas")
    return CombineRule(frozenset(names),
                       VariantSpec(name="+".join(names), **_overrides(entry, path, where)))


def _overrides(entry: Mapping[str, Any], path: Path, where: str) -> dict[str, Any]:
    """The three override tables a variant and a combine rule share."""
    for item in entry.get("layer_thickness", ()):
        at = f"{where} layer_thickness"
        _known(item, _THICKNESS_KEYS, at)
        if missing := [key for key in _THICKNESS_KEYS if key not in item]:
            raise HouseInputError(f"{at}: missing {', '.join(missing)}")
    return {
        "assembly_swaps": {str(k): str(v)
                           for k, v in (entry.get("assembly_swaps") or {}).items()},
        "layer_thickness": tuple(
            LayerThicknessOverride(assembly=str(item["assembly"]), layer=str(item["layer"]),
                                   thickness_in=float(item["thickness_in"]))
            for item in entry.get("layer_thickness", ())),
        "parameter_overrides": {str(k): _parameter_value(v, path, str(k))
                                for k, v in (entry.get("parameters") or {}).items()},
    }


def _known(table: Mapping[str, object], keys: tuple[str, ...], where: str) -> None:
    if unknown := sorted(set(table) - set(keys)):
        raise HouseInputError(f"{where}: unknown key(s) {', '.join(unknown)}; "
                              f"known: {', '.join(keys)}")


def _parameter_value(value: object, path: Path, name: str) -> bool | int | float | str:
    if isinstance(value, (bool, int, float, str)):
        return value
    raise HouseInputError(
        f"{path}: parameter {name!r} must be a scalar boolean, number, or string")


def find_variant(specs: tuple[VariantSpec, ...], name: str) -> VariantSpec:
    spec = next((item for item in specs if item.name == name), None)
    if spec is None:
        raise ValueError(f"no variant named {name!r}; declared: "
                         f"{', '.join(item.name for item in specs) or '(none)'}")
    return spec


def apply_layer_thickness(plan: PlanModel,
                          overrides: tuple[LayerThicknessOverride, ...]) -> PlanModel:
    """Return a copy of ``plan`` whose library carries the retuned layer thicknesses.

    The rewrite lands on the authored assembly (both its core ``layers`` and its
    ``default_lining``), so every wall referencing it — and every variant resolving against
    it — reflows from the same edit, exactly as an authored thickness change would.
    """
    if not overrides:
        return plan
    library = plan.library
    assemblies = list(library.assemblies)
    for override in overrides:
        index = next((i for i, item in enumerate(assemblies)
                      if item.tag == override.assembly), None)
        if index is None:
            raise ValueError(f"variant override names unknown assembly "
                             f"{override.assembly!r}")
        assembly = assemblies[index]
        updated, hit = {}, False
        for attribute in ("layers", "default_lining"):
            rebuilt = []
            for layer in getattr(assembly, attribute):
                if layer.name == override.layer:
                    rebuilt.append(layer.model_copy(
                        update={"thickness": inch(override.thickness_in)}))
                    hit = True
                else:
                    rebuilt.append(layer)
            updated[attribute] = tuple(rebuilt)
        if not hit:
            raise ValueError(f"assembly {override.assembly!r} has no layer "
                             f"{override.layer!r}")
        assemblies[index] = assembly.model_copy(update=updated)
    return plan.model_copy(update={
        "library": library.model_copy(update={"assemblies": tuple(assemblies)}),
    })
