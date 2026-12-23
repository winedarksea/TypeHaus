"""``haus print --field``: the set, or any of its sheets, on 11x17 pages for the site."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from pathlib import Path

from typehaus.cli._shared import console
from typehaus.cli.print_summary import print_issues
from typehaus.emit.draw.sheet_spec import SheetSpec

FIELD_SUFFIX = "_field"


def write_field_print(model, house: Path, preferences, profile, report, checklist, *,
                      sets: str, sealed: bool, content_hash: str,
                      sheets: Sequence[SheetSpec] | None = None,
                      output: Path | None = None) -> Path:
    """Write the field pages of ``sheets`` (every sheet of ``sets`` by default) and their
    manifest. ``output`` defaults to the set's own name, ``permit_set_field.pdf``."""
    from typehaus._meta import engine_version
    from typehaus.cli.cmd_sheets import issue_status
    from typehaus.cli.issue_gate import held_name, issue_or_stop
    from typehaus.emit.draw.field.write import write_field_set
    from typehaus.emit.draw.issue_status import engineering_line
    from typehaus.emit.draw.paper import ARCH_D
    from typehaus.emit.draw.print_report import collect_issues, worst_first
    from typehaus.emit.draw.sheet_manifest import (
        issue_id,
        sheet_manifest,
        write_sheet_manifest,
    )
    from typehaus.emit.draw.sheets import build_sheet_index
    from typehaus.emit.draw.title_block import set_issue_id, set_issue_status

    # Drawn at the sheets' own scale, so the reduced set's DO NOT SCALE does not apply.
    issue = issue_status(preferences, ARCH_D, sealed=sealed)
    stem = "permit_set_full" if sets == "full" else "permit_set"
    output = output or house / "out" / f"{stem}{FIELD_SUFFIX}.pdf"
    with set_issue_status(issue, engineering_line(checklist, sealed_print=sealed)):
        if sheets is None:
            with collect_issues():   # the 24x36 sheets': these pages find their own
                sheets = build_sheet_index(model, preferences, profile, paper=ARCH_D,
                                           house_dir=house, sets=sets, report=report)
        set_id = issue_id(content_hash, sheets)
        with set_issue_id(set_id), collect_issues() as issues:
            path, index = write_field_set(
                model, held_name(output), sheets, preferences,
                title=f"{model.plan.project.name}, {issue.split(' · ')[0].lower()}, field pages")
    path = issue_or_stop(path, output, issues)
    console.print(f"wrote {path} ({len(index)} pages)")
    manifest = sheet_manifest(index, pdf_name=path.name, paper="ledger", issue=issue,
                              printed_at=date.today().isoformat(),
                              engine_version=engine_version(), content_hash=content_hash,
                              issues=worst_first(issues), issue_id=set_id)
    console.print(f"wrote {write_sheet_manifest(path.with_suffix('.json'), manifest)}")
    print_issues(issues, index, set_id)
    return path
