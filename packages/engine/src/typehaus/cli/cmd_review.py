"""``haus review mark | changes`` — a coding session supplies the review pair.

``mark`` writes the same ``out/review/baseline.json`` the editor's "Mark reviewed" writes,
from a fresh build; ``changes`` compares a fresh build against it. Open the editor after the
work and its review panel reads the same baseline.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import typer
from rich.markup import escape

from typehaus.cli._shared import _print_findings, _resolve_house, app, console

review_app = typer.Typer(help="Mark a review baseline; list what changed since.",
                         no_args_is_help=True)
app.add_typer(review_app, name="review")

_NO_CHECKS_HELP = "skip the check tier (fast; finding deltas are withheld)"


def _build(house: Path, with_checks: bool):
    """(model, findings, checks_ran) from a fresh load + resolve (+ checks)."""
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    result = load_plan(house)
    if result.plan is None:
        _print_findings(result.findings)
        raise typer.Exit(1)
    model, resolve_findings = resolve(result.plan)
    findings = list(result.findings) + list(resolve_findings)
    if with_checks:
        from typehaus.checks import run_from_model

        findings = run_from_model(model, findings, house).findings
    return model, findings, with_checks


@review_app.command("mark")
def review_mark(
    house: Path | None = typer.Argument(None),
    label: str | None = typer.Option(None, "--label", help="short name for this baseline"),
    note: str | None = typer.Option(None, "--note"),
    no_checks: bool = typer.Option(False, "--no-checks", help=_NO_CHECKS_HELP),
) -> None:
    """Snapshot the current build as the review baseline ("mark reviewed")."""
    from typehaus.review.baseline import make_baseline, write_baseline
    from typehaus.review.identity import source_hash
    from typehaus.review.projection import project_model

    directory = _resolve_house(house)
    model, findings, complete = _build(directory, not no_checks)
    baseline = make_baseline(directory, model.plan.project.name or directory.name,
                             source_hash(directory), project_model(model), findings,
                             findings_complete=complete, label=label, note=note)
    path = write_baseline(directory, baseline)
    console.print(f"baseline {baseline['baseline_id']} — {len(baseline['elements'])} elements, "
                  f"{len(baseline['findings'])} open findings → {path}")


@review_app.command("changes")
def review_changes(
    house: Path | None = typer.Argument(None),
    as_json: bool = typer.Option(False, "--json"),
    no_checks: bool = typer.Option(False, "--no-checks", help=_NO_CHECKS_HELP),
) -> None:
    """What changed since the baseline: elements by kind and storey, new/resolved findings."""
    from typehaus.review.baseline import BaselineUnreadable, read_baseline
    from typehaus.review.changes import compute_changes
    from typehaus.review.identity import source_hash
    from typehaus.review.projection import project_model

    directory = _resolve_house(house)
    try:
        baseline = read_baseline(directory)
    except BaselineUnreadable as exc:
        console.print(str(exc), markup=False)
        raise typer.Exit(1) from exc
    if baseline is None:
        if as_json:
            print(json.dumps({"baseline": None}))
        else:
            console.print("no review baseline — run `haus review mark` first "
                          "(no baseline is not the same as no changes)")
        raise typer.Exit(1)
    model, findings, ran = _build(directory, not no_checks)
    payload = compute_changes(baseline, project_model(model), findings, not ran,
                              source_hash(directory))
    if not ran:  # the user opted out: say so rather than "pending"
        payload["findings"]["status"] = "not_run"
    if as_json:
        print(json.dumps(payload, indent=2))
        return
    _print_summary(payload)


def _print_summary(payload: dict) -> None:
    base = payload["baseline"]
    label = escape(base["label"] or "")
    console.print(f"since {base['baseline_id']} {label} ({base['created_at']}): "
                  f"source {'changed' if payload['source_changed'] else 'same'}, "
                  f"engine {'changed' if payload['engine_changed'] else 'same'}, "
                  f"output {'changed' if payload['output_changed'] else 'same'}",
                  soft_wrap=True)
    changes = payload["changes"]
    console.print(f"{len(changes)} element changes: {payload['counts']}", soft_wrap=True)
    for storey, n in payload["by_storey"].items():
        kinds = Counter(c["kind"] for c in changes if (c["storey"] or "") == storey)
        console.print(f"  {storey or '(no storey)'}: {n}  {dict(kinds)}", soft_wrap=True)
    for change in changes:
        was = f" (was {change['was_tag']})" if change["was_tag"] else ""
        console.print(f"    {change['kind']:<12} {change['tag']}{was}  {change['delta']}",
                      soft_wrap=True, markup=False)
    deltas = payload["findings"]
    if deltas["status"] != "ok":
        console.print(f"findings: withheld ({deltas['status']})")
        return
    console.print(f"findings: {len(deltas['new'])} new, {len(deltas['resolved'])} resolved, "
                  f"{len(deltas['changed'])} changed, {deltas['unchanged_count']} unchanged")
    for heading, rows in (("new", deltas["new"]), ("resolved", deltas["resolved"]),
                          ("changed", deltas["changed"])):
        for row in rows:
            console.print(f"  {heading:<9} {row['result']:<8} {row['check_id']} "
                          f"{','.join(row['element_tags'])}", soft_wrap=True, markup=False)
