"""The last thing ``haus print`` says: what the sheets could not show as wanted."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING, Any

from typehaus.cli._shared import console

if TYPE_CHECKING:
    from typehaus.emit.draw.print_report import PrintIssue

_HEADS = {"lost": "[red]not shown on the sheets[/red]",
          "reference": "[red]refers to a drawing this set does not have[/red]",
          "overlap": "[yellow]printed across something else[/yellow]",
          "moved": "[yellow]not where it was wanted[/yellow]", "note": "[dim]worth knowing[/dim]"}
_SHOWN = 6   #: of one drawing's, before the manifest is left to list the rest


def print_issues(issues: Sequence[PrintIssue], index: Iterable[Sequence[Any]] = (),
                 issue_id: str = "") -> None:
    """The print's issue ID, then worst first a line for each sheet and reason; the manifest
    lists every one. ``index`` rows start with a sheet's number and its title."""
    titles = {entry[0]: entry[1] for entry in index}
    if issue_id:
        console.print(f"issue ID {issue_id}, lettered on every sheet", highlight=False)
    from typehaus.emit.draw.print_report import worst_first

    if not issues:
        return
    count = Counter[str](found.kind for found in issues)
    groups: dict[str, dict[tuple[str, str, str], list[str]]] = {}
    for found in worst_first(issues):
        what = found.what + (f" ({found.dimension_kind} dimension)" if found.controlling else "")
        groups.setdefault(found.kind, {}).setdefault(
            (found.sheet, found.view, found.detail), []).append(what)
    for kind, lines in groups.items():
        console.print(f"{_HEADS[kind]}: {count[kind]}")
        for (sheet, view, detail), whats in lines.items():
            more = f", and {len(whats) - _SHOWN} more" if len(whats) > _SHOWN else ""
            where = " ".join(filter(None, (sheet, titles.get(sheet) or view)))
            console.print(f"  {where}: {detail}: {'; '.join(whats[:_SHOWN])}{more}",
                          markup=False, highlight=False, soft_wrap=True)
