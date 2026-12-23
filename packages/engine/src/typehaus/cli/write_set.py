"""Writing the issued set: composed, bookmarked, and divided for a city that wants that."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from typehaus.cli._shared import console

if TYPE_CHECKING:
    from typehaus.emit.draw.print_report import PrintIssue


def write_issued_set(model, output: Path, preferences, profile, size, report, checklist, *,
                     house_dir: Path, sets: str, issue: str, sealed: bool,
                     content_hash: str = "",
                     ) -> tuple[Path, list[tuple[str, str]], list[str], list[PrintIssue], str]:
    """Compose one set under its issue and engineering status, then bookmark and link it.
    Returns its path, index, what it leaves out, its issues and its id. A set that lost a
    controlling dimension stops the print and leaves ``output`` as it was."""
    from typehaus.cli.issue_gate import held_name, issue_or_stop
    from typehaus.emit.draw import write_permit_set
    from typehaus.emit.draw.issue_status import engineering_line
    from typehaus.emit.draw.paper import composed_paper
    from typehaus.emit.draw.pdf_navigation import add_navigation, collect_links
    from typehaus.emit.draw.sheet_writer import set_issue_status

    with (collect_links() as links,
          set_issue_status(issue, engineering_line(checklist, sealed_print=sealed))):
        path, composed = write_permit_set(model, held_name(output), preferences, profile=profile,
                                          sets=sets, paper=size, house_dir=house_dir,
                                          report=report, content_hash=content_hash)
    index: list[tuple[str, str]] = composed["index"]  # type: ignore[assignment]
    add_navigation(path, index, links, composed_paper(size),
                   title=f"{model.plan.project.name}, {issue.split(' · ')[0].lower()}",
                   route=composed["route"])  # type: ignore[arg-type]
    path = issue_or_stop(path, output, composed["issues"])  # type: ignore[arg-type]
    return (path, index, composed["left_out"], composed["issues"],  # type: ignore[return-value]
            composed["issue_id"])


def write_split(path: Path, index: list[tuple[str, str]]) -> None:
    from typehaus.emit.draw.pdf_split import SPLIT_DIR, split_set

    result = split_set(path, index, path.parent / SPLIT_DIR / path.stem)
    console.print(f"wrote {len(result.names)} sheet files to {result.folder}")
    for old, new in result.renamed:
        console.print(f"[yellow]file name changed since the last export:[/yellow] "
                      f"{old} -> {new}", soft_wrap=True)
    for name in result.gone:
        console.print(f"[yellow]no longer in the set, file removed:[/yellow] {name}",
                      soft_wrap=True)
    if result.unlisted:
        console.print(f"[yellow]in the folder but not from this export; do not submit unless "
                      f"meant:[/yellow] {', '.join(result.unlisted)}", soft_wrap=True)
