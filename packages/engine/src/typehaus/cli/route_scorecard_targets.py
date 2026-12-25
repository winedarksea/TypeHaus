"""The scorecard's fixed target list, read from the house (``route_scorecard.toml``).

A target is a mode and a tag; ``route_scorecard_modes`` says how each mode is proposed
(docs/routing.md). The tags are the house's own, so the engine ships none."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, fields
from pathlib import Path

FILE_NAME = "route_scorecard.toml"


@dataclass(frozen=True)
class ScoreTarget:
    name: str
    #: tree | fixture | run | group | lift | trunk | manifold | house
    mode: str
    #: a run/fixture/room/equipment tag; for ``house`` a label (the scope is below)
    tag: str
    level: str | None = None
    lift: tuple[str, ...] = ()  #: ``lift``: authored runs the tree re-lays
    storey: str | None = None  #: ``house``: --storey
    trades: tuple[str, ...] = ()  #: ``house``: --trades


def load_targets(directory: Path) -> tuple[ScoreTarget, ...]:
    """The house's ``[[target]]`` rows; empty where it declares none."""
    path = directory / FILE_NAME
    if not path.is_file():
        return ()
    known = {f.name for f in fields(ScoreTarget)}
    out: list[ScoreTarget] = []
    for row in tomllib.loads(path.read_text()).get("target", []):
        if unknown := set(row) - known:
            raise ValueError(f"{path}: unknown target key(s) {sorted(unknown)}")
        out.append(ScoreTarget(**{k: tuple(v) if isinstance(v, list) else v
                                  for k, v in row.items()}))
    return tuple(out)
