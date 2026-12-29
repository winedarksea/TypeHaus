"""What a picked variant does to the estimate, and the saved price of each one on its own.

Every figure comes from the same bill and price book ``haus takeoff`` uses. A variant that
leaves something unpriced names it: a missing price would otherwise read as a saving.
"""

from __future__ import annotations

import hashlib
import json
import tomllib
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel

RESULTS_FILENAME = "variant-costs.json"

#: Records of the build itself: none of them moves a price.
_NOT_PRICES = frozenset({"costs.toml", "tasks.toml", "inspections.toml", "engineering.toml"})
_SKIPPED_DIRS = frozenset({"out", "notes", "tests", "__pycache__"})


def house_estimate(model: ResolvedModel, house_dir: Path) -> dict[str, Any] | None:
    """The priced estimate of ``model``; ``None`` for a house with no price book."""
    from typehaus.pricing.price_file import load_prices
    from typehaus.pricing.priced import priced_estimate
    from typehaus.takeoff.bom import house_bill

    prices = load_prices(house_dir)
    return None if prices is None else priced_estimate(
        house_bill(model, house_dir), model, prices)


def versus_base(base: dict[str, Any] | None,
                variant: dict[str, Any] | None) -> dict[str, Any] | None:
    """The change in bid total, each end on its own, and what only the variant leaves unpriced."""
    if base is None or variant is None:
        return None
    before, after = base["bid"]["total"], variant["bid"]["total"]
    known = {_row_name(row) for row in base["unpriced"]}
    return {
        "bid_total": {end: round(after[end] - before[end], 2) for end in ("low", "high")},
        "unpriced": [name for name in dict.fromkeys(_row_name(r) for r in variant["unpriced"])
                     if name not in known],
    }


def _row_name(row: dict[str, Any]) -> str:
    return f"{row['section']}: {row['key']}"


def pricing_key(house_dir: Path) -> str:
    """Changes when anything a price depends on does: plan, params, settings, price sheets."""
    digest = hashlib.sha256()
    for path in sorted(_pricing_files(Path(house_dir))):
        digest.update(str(path).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def _pricing_files(house_dir: Path) -> set[Path]:
    found = {path for path in house_dir.rglob("*")
             if path.suffix in (".py", ".toml", ".json") and path.name not in _NOT_PRICES
             and path.is_file()
             and not any(part in _SKIPPED_DIRS or part.startswith(".")
                         for part in path.relative_to(house_dir).parts)}
    try:
        book = tomllib.loads((house_dir / "prices.toml").read_text()).get("book") or {}
    except (OSError, ValueError):
        return found
    for folder in book.get("use") or ():
        found |= set((house_dir / Path(folder).expanduser()).resolve().glob("*.toml"))
    return found


def price_picker_variants(house_dir: Path, engine: float,
                          progress: Callable[[str], None] = lambda _name: None) -> dict[str, Any]:
    """Each variant the picker offers, priced alone against the house as drawn."""
    from typehaus.diff.variant_combine import combine_variants, load_combined
    from typehaus.diff.variants import load_catalog
    from typehaus.findings import HouseInputError
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    key = pricing_key(house_dir)  # before the work, so an edit during it reads as stale
    catalog = load_catalog(house_dir)

    def estimate(loaded: Any) -> dict[str, Any] | None:
        if loaded.plan is None:
            raise HouseInputError("; ".join(f.message for f in loaded.findings))
        return house_estimate(resolve(loaded.plan)[0], house_dir)

    base = estimate(load_plan(house_dir))
    rows: dict[str, Any] = {}
    for spec in catalog.variants:
        if spec.area is None:
            continue
        progress(spec.name)
        try:
            rows[spec.name] = versus_base(
                base, estimate(load_combined(house_dir, combine_variants(catalog, [spec.name]))))
        except Exception as exc:  # noqa: BLE001 - one broken variant must not lose the rest
            rows[spec.name] = {"error": str(exc) or type(exc).__name__}
    return {"key": key, "engine": engine, "priced": base is not None, "variants": rows}


def results_path(house_dir: Path) -> Path:
    return Path(house_dir) / "out" / RESULTS_FILENAME


def saved_results(house_dir: Path, engine: float) -> dict[str, Any] | None:
    """The last run's results with a ``stale`` flag, or ``None`` if there is none to read."""
    try:
        results = json.loads(results_path(house_dir).read_text())
        stale = results["key"] != pricing_key(house_dir) or results["engine"] != engine
    except (OSError, ValueError, KeyError):
        return None
    return {**results, "stale": stale}
