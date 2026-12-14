"""What changed since the review baseline: element changes and finding deltas (JSON-ready).

Element changes reuse ``diff.report.build_report`` (the matcher ``haus diff``/``compare``
use); each is enriched with uid, storey, room and the old/new plan footprint so a viewer can
draw the old outline dashed and the new one solid. Measured differences only: nothing here
infers why an element moved.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from typehaus.diff.report import ChangeKind, _size_delta, build_report
from typehaus.findings import Finding
from typehaus.review.baseline import identity, open_findings
from typehaus.review.identity import engine_fingerprint, output_hash
from typehaus.review.projection import diff_elem

_SIZE_TOL_M = 0.01  # diff.report's resize tolerance


def compute_changes(baseline: dict[str, Any], current_elements: list[dict[str, Any]],
                    current_findings: list[Finding], checks_pending: bool,
                    current_source_hash: str) -> dict[str, Any]:
    current = {"source_hash": current_source_hash, "engine_fingerprint": engine_fingerprint(),
               "output_hash": output_hash(current_elements)}
    changes = element_changes(baseline["elements"], current_elements,
                              same_output=baseline["output_hash"] == current["output_hash"])
    return {
        "baseline": identity(baseline),
        "current": current,
        "source_changed": baseline["source_hash"] != current["source_hash"],
        "engine_changed": baseline["engine_fingerprint"] != current["engine_fingerprint"],
        "output_changed": baseline["output_hash"] != current["output_hash"],
        "checks_pending": checks_pending,
        "counts": dict(sorted(Counter(c["kind"] for c in changes).items())),
        "by_storey": dict(sorted(Counter(c["storey"] or "" for c in changes).items())),
        "changes": changes,
        "findings": finding_deltas(baseline, current_findings, checks_pending),
    }


def element_changes(before: list[dict[str, Any]], after: list[dict[str, Any]],
                    same_output: bool = False) -> list[dict[str, Any]]:
    if same_output:
        return []
    old_by_tag = {item["tag"]: item for item in before}
    new_by_tag = {item["tag"]: item for item in after}
    report = build_report([diff_elem(i) for i in before], [diff_elem(i) for i in after])
    rows = []
    for change in report.substantive():
        delta = change.delta
        deleted = change.kind is ChangeKind.DELETED
        old = old_by_tag.get(change.was_tag or change.tag)
        new = None if deleted else new_by_tag.get(change.tag)
        if change.kind is ChangeKind.ADDED:
            old = None
        anchor = new or old or {}
        if change.kind is ChangeKind.MOVED and old and new:
            # build_report names only the move; a stretched wall also moves its centroid.
            before_elem, after_elem = diff_elem(old), diff_elem(new)
            if before_elem.bbox_distance(after_elem) > _SIZE_TOL_M:
                delta = f"{delta}; {_size_delta(before_elem, after_elem)}"
        rows.append({
            "kind": change.kind.value, "tag": change.tag, "was_tag": change.was_tag,
            "ifc_class": change.ifc_class, "uid": anchor.get("uid"),
            "storey": anchor.get("storey"), "room": anchor.get("room"),
            "delta": delta, "confidence": round(change.confidence, 3),
            "old": old and old["footprint"], "new": new and new["footprint"],
        })
    rows.sort(key=lambda row: (row["storey"] or "", row["room"] or "", row["tag"]))
    return rows


def finding_deltas(baseline: dict[str, Any], current_findings: list[Finding],
                   checks_pending: bool) -> dict[str, Any]:
    """New / resolved / changed open findings, keyed by check_id + sorted element_tags.

    Withheld (``status`` says why) while the current check tier is still running, or when the
    baseline was taken without it: either side would read every check finding as resolved
    or new.
    """
    if checks_pending or not baseline.get("findings_complete", False):
        return {"status": "checks_pending" if checks_pending else "baseline_incomplete",
                "new": [], "resolved": [], "changed": [], "unchanged_count": None}
    old = {_key(row): row for row in baseline["findings"]}
    new = {_key(row): row for row in open_findings(current_findings)}
    changed = [new[key] | {"was_result": old[key]["result"],
                           "was_count": old[key].get("count", 1)}
               for key in sorted(old.keys() & new)
               if old[key]["result"] != new[key]["result"]
               or old[key].get("count", 1) != new[key]["count"]]
    return {
        "status": "ok",
        "new": [new[key] for key in sorted(new.keys() - old.keys())],
        "resolved": [old[key] for key in sorted(old.keys() - new.keys())],
        "changed": changed,
        "unchanged_count": len(old.keys() & new.keys()) - len(changed),
    }


def _key(row: dict[str, Any]) -> tuple[str, tuple[str, ...]]:
    return row["check_id"], tuple(row["element_tags"])
