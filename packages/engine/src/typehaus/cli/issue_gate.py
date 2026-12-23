"""The last gate: a set that lost a dimension a crew sets out from is not issued.

What a sheet could not show is known only once it is drawn, so a set is drawn under a name of
its own and takes its real one when it passes. A blocked print replaces nothing, and leaves
its pages where they can be looked at.
"""

from __future__ import annotations

import os
from collections.abc import Iterable
from pathlib import Path

import typer

from typehaus.cli._shared import console
from typehaus.cli.print_summary import print_issues
from typehaus.emit.draw.print_report import PrintIssue

NOT_ISSUED = "_not_issued"


def held_name(final: Path) -> Path:
    """Where a set waits for the gate, and stays when it is blocked."""
    return final.with_stem(final.stem + NOT_ISSUED)


def passes(drawn: Path, final: Path, issues: Iterable[PrintIssue]) -> bool:
    """Give ``drawn`` its ``final`` name, or its held one if its ``issues`` block it."""
    held = held_name(final)
    if any(found.blocks for found in issues):
        os.replace(drawn, held)
        return False
    os.replace(drawn, final)
    held.unlink(missing_ok=True)
    return True


def stop(held: Iterable[Path], issues: Iterable[PrintIssue]) -> None:
    """Say what blocked the print and where the pages are, and leave."""
    issues = list(issues)
    print_issues(issues)
    lost = [found for found in issues if found.blocks]
    sheets = ", ".join(dict.fromkeys(found.sheet for found in lost))
    console.print(f"[red]print blocked:[/red] {len(lost)} dimension(s) a crew sets out from "
                  f"are not shown, on {sheets}. The set is not issued", soft_wrap=True)
    for path in held:
        console.print(f"  drawn to look at: {path}", markup=False, soft_wrap=True)
    raise typer.Exit(1)


def issue_or_stop(drawn: Path, final: Path, issues: Iterable[PrintIssue]) -> Path:
    """:func:`passes`, for a print that is one file."""
    issues = list(issues)
    if not passes(drawn, final, issues):
        stop([held_name(final)], issues)
    return final
