"""The pieces every `haus` command shares: the Typer app, the console, and the two helpers
that turn a house argument and a findings list into output.

Commands live in per-topic ``cmd_*`` modules that register onto ``app`` here, rather than in
one 960-line ``app.py``. ``app`` and ``main`` stay importable from :mod:`typehaus.cli.app`
(the packaging entry point), so this split is invisible to installs.

Command bodies keep their imports *inside* the function: `haus --version` must not pay for
importing the resolver, the emitters, or ifcopenshell.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING

import typer
from rich.console import Console
from rich.markup import escape
from typer.core import TyperGroup

from typehaus._meta import (  # noqa: F401 - shared CLI export
    CLI_NAME,
    PROJECT_NAME,
    engine_version,
    generation_date,
)
from typehaus.findings import HouseInputError, Result, Severity

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel
    from typehaus.source.loader import LoadResult

console = Console()


class HausGroup(TyperGroup):
    """The root command: a refused house input is one line and exit 2, for every command."""

    def invoke(self, ctx: typer.Context) -> object:
        try:
            return super().invoke(ctx)
        except HouseInputError as exc:
            console.print(f"[red]{escape(str(exc))}[/red]", soft_wrap=True)
            raise typer.Exit(2) from None


app = typer.Typer(name=CLI_NAME, cls=HausGroup,
                  help=f"{PROJECT_NAME} — infrastructure as code for houses.",
                  no_args_is_help=True, add_completion=False)


def _version_flag(value: bool) -> None:
    if value:
        console.print(f"{PROJECT_NAME} engine {engine_version()}")
        raise typer.Exit(0)


@app.callback()
def _main(
    version: bool = typer.Option(
        False, "--version", callback=_version_flag, is_eager=True,
        help="Print the engine version and exit."),
) -> None:
    """`haus --version` — the packaging smoke every fresh install runs first."""


class TierName(StrEnum):
    """Typer-facing mirror of :class:`typehaus.checks.registry.Tier`.

    Duplicated rather than imported because importing the registry drags in the whole
    checks package (~180 ms), which every `haus --version` would then pay for. Parity is
    pinned by ``tests/test_cli_check_output.py``.
    """

    integrity = "integrity"
    code = "code"
    advisory = "advisory"
    structural = "structural"
    building_science = "building_science"


class ExitOn(StrEnum):
    """What makes `haus check` exit non-zero.

    ``fail`` is the default: an ERROR-only gate can't see advisory FAILs — the command would
    exit 0 while reporting failures, so no script could use it as a gate.
    """

    error = "error"
    fail = "fail"
    none = "none"


@contextmanager
def house_files() -> Iterator[None]:
    """Reading ``prices.toml``, ``tasks.toml`` and their like: a refused one is one line."""
    try:
        yield
    except ValueError as exc:
        raise HouseInputError(str(exc)) from exc


def _resolve_house(house: Path | None) -> Path:
    return (house or Path.cwd()).resolve()


def load_model(directory: Path) -> tuple[LoadResult, ResolvedModel]:
    """Load and resolve a house; a plan that does not load or resolve prints why and exits 1."""
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    loaded = load_plan(directory)
    if loaded.plan is None:
        _print_findings(loaded.findings)
        raise typer.Exit(1)
    model, findings = resolve(loaded.plan)
    if any(finding.severity is Severity.ERROR for finding in findings):
        _print_findings(findings)
        raise typer.Exit(1)
    return loaded, model


def _detail(el: object) -> str:
    for attr in ("assembly", "host", "occupancy", "type_ref"):
        v = getattr(el, attr, None)
        if v is not None:
            return f"{attr}={getattr(v, 'value', v)}"
    return ""


def _plain_by_default() -> bool:
    """True when findings should print as bare lines: NO_COLOR, or stdout is not a tty.

    rich sizes a non-tty console at 80 columns and hard-wraps mid-sentence, which turns
    `haus check | grep` into a lie — half of every long finding lands on a continuation
    line that matches nothing. Piped output is machine-facing, so it gets one physical
    line per finding and no markup.
    """
    return bool(os.environ.get("NO_COLOR")) or not sys.stdout.isatty()


def _print_findings(findings: list, plain: bool | None = None) -> None:
    if plain is None:
        plain = _plain_by_default()
    if plain:
        for f in findings:
            print(f.render())
        return
    for f in findings:
        color = "red" if f.severity is Severity.ERROR else (
            "yellow" if f.result in (Result.FAIL, Result.ADVISORY) else "dim")
        console.print(f"[{color}]{f.render()}[/{color}]", soft_wrap=True)
