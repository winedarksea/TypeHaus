"""The review baseline file: ``houses/<name>/out/review/baseline.json``.

Written only by an explicit "mark reviewed" (``POST /review/baseline`` or ``haus review
mark``); a save, reload or restart never advances it. ``out/`` is gitignored, so it is the
reviewer's state, not the house's.
"""

from __future__ import annotations

import json
import os
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from typehaus.findings import Finding, Result
from typehaus.review.identity import baseline_path, engine_fingerprint, output_hash

FORMAT_VERSION = 1
# A review tracks what still needs attention: PASS and N/A rows would be thousands of lines
# of noise and say nothing a reviewer acts on.
_OPEN_RESULTS = (Result.FAIL, Result.UNKNOWN, Result.ADVISORY)
_RESULT_RANK = {Result.FAIL.value: 0, Result.UNKNOWN.value: 1, Result.ADVISORY.value: 2}


class BaselineUnreadable(ValueError):
    """The baseline file exists but cannot be parsed: delete it and mark again."""


def open_findings(findings: list[Finding]) -> list[dict[str, Any]]:
    """One row per (check_id, sorted element_tags), the worst result kept.

    ``count`` holds how many findings share the key, so a second instance of an untagged
    check reads as changed rather than unchanged.
    """
    rows: dict[tuple[str, tuple[str, ...]], dict[str, Any]] = {}
    for finding in findings:
        if finding.result not in _OPEN_RESULTS:
            continue
        tags = tuple(sorted(finding.element_tags))
        row = {"check_id": finding.check_id, "element_tags": list(tags),
               "severity": finding.severity.value, "result": finding.result.value,
               "message": finding.message}
        held = rows.get((finding.check_id, tags))
        count = 1 if held is None else held["count"] + 1
        if held is None or _RESULT_RANK[row["result"]] < _RESULT_RANK[held["result"]]:
            held = row
        rows[(finding.check_id, tags)] = held | {"count": count}
    return [rows[key] for key in sorted(rows)]


def make_baseline(house_dir: Path, house_name: str, source_hash: str,
                  elements: list[dict[str, Any]], findings: list[Finding],
                  findings_complete: bool, label: str | None = None,
                  note: str | None = None) -> dict[str, Any]:
    return {
        "format": FORMAT_VERSION,
        "baseline_id": uuid.uuid4().hex[:12],
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "label": label, "note": note, "house": house_name,
        "source_hash": source_hash, "engine_fingerprint": engine_fingerprint(),
        "output_hash": output_hash(elements),
        "findings_complete": findings_complete,
        "elements": elements,
        "findings": open_findings(findings),
    }


def identity(baseline: dict[str, Any]) -> dict[str, Any]:
    """The baseline without its element and finding bodies (``GET /review/baseline``)."""
    head = {k: v for k, v in baseline.items() if k not in ("elements", "findings")}
    return head | {"element_count": len(baseline["elements"]),
                   "open_finding_count": len(baseline["findings"])}


def write_baseline(house_dir: Path, baseline: dict[str, Any]) -> Path:
    path = baseline_path(house_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    # A per-writer temp file: two concurrent marks must not interleave into one inode.
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".baseline-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(json.dumps(baseline, separators=(",", ":")))
        os.replace(tmp, path)  # a reader never sees half a baseline
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return path


def read_baseline(house_dir: Path) -> dict[str, Any] | None:
    path = baseline_path(house_dir)
    try:
        baseline = json.loads(path.read_text())
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as exc:
        raise BaselineUnreadable(f"{path} is unreadable ({exc}); delete it and mark again") from exc
    if not isinstance(baseline, dict):
        raise BaselineUnreadable(f"{path} is not a baseline; delete it and mark again")
    return baseline if baseline.get("format") == FORMAT_VERSION else None


def delete_baseline(house_dir: Path) -> bool:
    try:
        baseline_path(house_dir).unlink()
    except FileNotFoundError:
        return False
    return True
