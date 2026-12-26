"""Printing and the ``--watch`` loop of ``haus check --about``."""

from __future__ import annotations

import contextlib
import json
import time
from collections import Counter
from pathlib import Path

from typehaus.cli._shared import _print_findings, console
from typehaus.cli.about import CHANGED, Look, Options, head_shapes, look
from typehaus.findings import Finding, Result

_POLL_S = 0.5


def _say(text: str) -> None:
    console.print(text, soft_wrap=True, highlight=False, markup=False)


def _subset_line(options: Options, seen: Look) -> str:
    what = (f"{seen.ran} checks that read {', '.join(seen.tags)}" if seen.tags
            else "no checks were run")
    return (f"A SUBSET: {what}; other findings are not shown. "
            f"The whole house: haus check {options.house}")


def _header(options: Options, seen: Look, plain: bool | None) -> None:
    if seen.problems:
        _print_findings(seen.problems, plain=plain)
    if not seen.loaded:
        _say(f"{options.house} does not load; nothing was graded")
        return
    for tag in seen.missing:
        _say(f"--about: no element is tagged {tag}")
    if seen.removed:
        _say(f"removed since the comparison: {', '.join(seen.removed)} (not graded)")
    if not seen.tags and CHANGED in options.about:
        _say("no run, register, cleanout, sleeve or fixture differs")


def _shown(findings: list[Finding], keep: frozenset[Result] | None) -> list[Finding]:
    return findings if keep is None else [f for f in findings if f.result in keep]


def _tally(findings: list[Finding], seen: Look) -> str:
    counts = Counter(f.result for f in findings)
    return (f"{counts[Result.FAIL]} fail, {counts[Result.UNKNOWN]} not evaluable, "
            f"{counts[Result.ADVISORY]} advisory, {counts[Result.PASS]} pass "
            f"({seen.seconds:.1f} s)")


def _baseline(options: Options) -> dict | None:
    if CHANGED not in options.about:
        return None
    head = head_shapes(options.house)
    if isinstance(head, str):
        _say(f"--about changed: cannot compare with git HEAD ({head}); name the tags, or edit "
             "while --watch runs")
        return {}
    return head


def check_about(options: Options, keep: frozenset[Result] | None, *, as_json: bool,
                plain: bool | None) -> int:
    """One look. Returns the exit code, as ``haus check`` would."""
    seen = look(options, options.about, _baseline(options))
    if as_json:
        console.print_json(json.dumps({
            "subset": True, "about": list(seen.tags), "checks": seen.ran,
            "missing": list(seen.missing), "full_command": f"haus check {options.house}",
            "findings": [f.model_dump(mode="json") for f in (*seen.problems, *seen.findings)]}))
    else:
        _header(options, seen, plain)
        if seen.loaded:
            _print_findings(_shown(seen.findings, keep), plain=plain)
            _say(f"\n{_tally(seen.findings, seen)}")
            _say(_subset_line(options, seen))
    return 1 if seen.failed else 0


def _key(finding: Finding) -> tuple:
    return (finding.check_id, finding.result, finding.element_tags, finding.message)


def report_change(before: list[Finding], after: list[Finding], plain: bool | None) -> None:
    """New, cleared and still-there counts, with the first two listed."""
    old, new = {_key(f) for f in before}, {_key(f) for f in after}
    appeared = [f for f in after if _key(f) not in old]
    cleared = [f for f in before if _key(f) not in new]
    for title, found in (("new", appeared), ("cleared", cleared)):
        if found:
            _say(f"-- {title} ({len(found)})")
            _print_findings(found, plain=plain)
    _say(f"{len(appeared)} new, {len(cleared)} cleared, "
         f"{len(after) - len(appeared)} still there")


def _stamps(house: Path) -> dict[Path, int]:
    from typehaus.server.watch import is_project_source_change

    out: dict[Path, int] = {}
    for path in house.rglob("*"):
        if (path.suffix in (".py", ".toml", ".json") and "__pycache__" not in path.parts
                and is_project_source_change(house, path)):
            with contextlib.suppress(OSError):
                out[path] = path.stat().st_mtime_ns
    return out


def watch_about(options: Options, keep: frozenset[Result] | None, *,
                plain: bool | None) -> None:
    """Grade, then grade again after every saved change, until interrupted."""
    baseline = _baseline(options)
    stamps = _stamps(options.house)
    last = look(options, options.about, baseline)
    _header(options, last, plain)
    if last.loaded:
        _print_findings(_shown(last.findings, keep), plain=plain)
        _say(f"\n{_tally(last.findings, last)}")
        _say(_subset_line(options, last))
    _say("watching for saved changes; Ctrl-C stops")
    findings, followed = _shown(last.findings, keep), last.tags
    with contextlib.suppress(KeyboardInterrupt):
        while True:
            time.sleep(_POLL_S)
            now = _stamps(options.house)
            if now == stamps:
                continue
            stamps = now
            if CHANGED in options.about and last.shapes:
                baseline = last.shapes
            try:
                seen = look(options, options.about, baseline, followed)
            except Exception as exc:  # noqa: BLE001 - a half-saved file must not end the watch
                _say(f"\ncould not grade: {exc}")
                continue
            _say("")
            _header(options, seen, plain)
            if not seen.loaded:
                continue  # keep the last graded findings to compare the fix against
            report_change(findings, _shown(seen.findings, keep), plain)
            _say(_tally(seen.findings, seen))
            _say(_subset_line(options, seen))
            findings, followed, last = _shown(seen.findings, keep), seen.tags, seen
