"""``Roof.extra_lines``: rafter stations off the module (cf. ``resolve/floor_lines.py``)."""

from __future__ import annotations

from typehaus.findings import Finding, Result, Severity
from typehaus.model.enums import RoofForm
from typehaus.model.spatial import Roof
from typehaus.quantities import inch

#: The child key of an extra line's rafters: off the module, so no spacing is read off it.
EXTRA_RAFTER_KEY = "rafter-x"
#: Closer than this, two rafters would share one derived tie (``joints/bearing.py``).
_MIN_GAP_M = inch(6).meters


def extra_rafter_lines(element: Roof | None, positions: list[float], *,
                       trussed: bool = False) -> tuple[list[float], list[Finding]]:
    """The extra stations that can be laid among ``positions``, and why any could not."""
    kept: list[float] = []
    findings: list[Finding] = []
    for length in element.extra_lines if element is not None else ():
        at = length.meters
        nearest = min((abs(at - p) for p in (*positions, *kept)), default=0.0)
        why = ("a truss roof takes whole trusses, not a loose rafter" if trussed
               else "only a gable rafter roof takes one" if element.form is not RoofForm.GABLE
               else "the roof resolves no rafter field to lay it in" if not positions
               else "it lies outside the rafter field"
               if not min(positions) < at < max(positions)
               else f"it is {nearest / .0254:.2f}\" from another rafter line, under the 6\" "
                    "that keeps its own tie" if nearest < _MIN_GAP_M - 1e-9 else None)
        if why is None:
            kept.append(at)
            continue
        findings.append(Finding(
            severity=Severity.ERROR, check_id="integrity.roof_extra_line",
            message=f"roof {element.tag}: extra rafter line at {at / .0254:.2f}\" is not laid; "
                    f"{why}", element_tags=(element.tag,), result=Result.FAIL))
    return sorted(kept), findings
