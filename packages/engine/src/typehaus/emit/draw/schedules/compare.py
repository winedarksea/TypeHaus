"""The variant-compare study sheet.

Deliberately outside the permit-set index: this compares two design variants and is not a
permit deliverable, so it composes its own figure and carries no title block.
"""

from __future__ import annotations

from pathlib import Path

from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.tables import draw_rows, head_height, lay
from typehaus.emit.draw.sheet_style import BODY, SHEET_TITLE, text_kw

_WIDTH_IN, _MARGIN_IN, _GAP_IN = 11.0, 0.5, 0.35


def write_compare_sheet(report: object, output: Path) -> Path:
    """Render a one-page variant-compare sheet: element changes + quantity deltas.

    ``report`` is a ``typehaus.diff.CompareReport``. Kept off the permit-set index — this is a
    study sheet for comparing two design variants, not a permit deliverable.
    """
    import matplotlib.pyplot as plt

    counts = ", ".join(f"{kind} {n}" for kind, n in sorted(report.diff.counts().items())) or "none"
    tables = [
        ScheduleTable("ELEMENT CHANGES (A -> B)", ("Change", "Tag", "Class", "Delta"),
                      [(c.kind.value, c.tag + (f" (was {c.was_tag})" if c.was_tag else ""),
                        c.ifc_class, c.delta) for c in report.diff.substantive()]
                      or [("—", "no element changes", "", "")]),
        ScheduleTable("FRAMING QUANTITY DELTAS (A -> B)", ("Size", "Metric", "A", "B", "Δ"),
                      [(q.profile, q.metric, f"{q.baseline:,.1f}", f"{q.variant:,.1f}",
                        f"{q.delta:+,.1f}") for q in report.quantity_deltas]
                      or [("—", "no quantity change", "", "", "")]),
    ]
    laid = [lay(table, _WIDTH_IN - 2 * _MARGIN_IN) for table in tables]
    heights = [head_height(item) + sum(row.height for row in item.rows) for item in laid]
    lines = [("VARIANT COMPARE", SHEET_TITLE), (f"A: {report.label_a}", BODY),
             (f"B: {report.label_b}", BODY), (f"Element changes: {counts}", BODY)]
    height = 2 * _MARGIN_IN + 1.2 + sum(heights) + _GAP_IN * len(laid)

    output.parent.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(_WIDTH_IN, height))
    y = height - _MARGIN_IN
    for text, role in lines:
        fig.text(_MARGIN_IN / _WIDTH_IN, y / height, text, va="top", **text_kw(role))
        y -= role.pt * 1.5 / 72.0
    y -= _GAP_IN
    for item, deep in zip(laid, heights, strict=True):
        draw_rows(fig, item, 0, len(item.rows), _MARGIN_IN, y)
        y -= deep + _GAP_IN
    fig.savefig(output, dpi=110)
    plt.close(fig)
    return output
