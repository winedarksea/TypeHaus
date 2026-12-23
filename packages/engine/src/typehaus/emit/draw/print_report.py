"""What a printed set could not show as wanted: gathered while it is drawn, a record an issue.

A drawing says so where it happens, in a sentence for the log and a few words for the report::

    report(_LOG, "lost", text, "no clear paper", "no clear paper for %r", text)

Outside :func:`collect_issues` that is a log warning. Inside it, only what is printed counts:

* An issue found while a scene is built goes with the scene (:func:`built_scene`), which may be
  a trial or kept for later, and is recorded when that scene is drawn (:func:`report_scene`).
* Anything else is recorded on the sheet being drawn (:func:`on_sheet`). With none being drawn
  the set is only being measured, and the issue comes up again when its sheet is.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable, Iterator
from contextlib import AbstractContextManager, contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Literal

from typehaus.emit.draw.annotation_layout import LayoutDiagnostic

if TYPE_CHECKING:
    from typehaus.emit.draw.scene import Frame, Scene

Rect = tuple[float, float, float, float]
#: ``lost``: the reader does not get it. ``reference``: it names no sheet, or no drawing, of
#: this set. ``overlap``: printed across something else. ``moved``:
#: not where it was wanted. ``note``: nothing is missing, but the house may want to know.
Kind = Literal["lost", "reference", "overlap", "moved", "note"]
DimensionKind = Literal["overall", "opening", "setout", "foundation", "framing_layout", "other"]

KINDS: tuple[Kind, ...] = ("lost", "reference", "overlap", "moved", "note")   #: worst first
#: The dimensions a crew sets out from. A set that lost one is not issued (``cli.issue_gate``).
CONTROLLING: frozenset[DimensionKind] = frozenset(
    {"overall", "opening", "setout", "foundation", "framing_layout"})

_EDGE_IN = 0.02   #: lettering this little past its drawing's edge still reads


@dataclass(frozen=True)
class PrintIssue:
    sheet: str
    view: str                       #: the view id, "" for the sheet's own furniture
    kind: Kind
    what: str                       #: the words, mark or table concerned
    detail: str = ""                #: why, in a few words
    crop: Rect | None = None        #: where, composed paper inches from the lower left
    dimension_kind: DimensionKind | None = None

    @property
    def controlling(self) -> bool:
        return self.dimension_kind in CONTROLLING

    @property
    def blocks(self) -> bool:
        """A set with this issue is not issued."""
        return self.kind == "lost" and self.controlling

    def as_row(self) -> dict[str, Any]:
        """The manifest's record."""
        return {"sheet": self.sheet, "view": self.view, "kind": self.kind, "what": self.what,
                "detail": self.detail, "dimension_kind": self.dimension_kind,
                "crop": [round(v, 2) for v in self.crop] if self.crop else None}


@dataclass(frozen=True)
class Finding:
    """An issue as its drawing finds it: on no sheet yet, its place in model inches."""

    log: logging.Logger = field(repr=False)
    kind: Kind
    what: str
    detail: str
    message: str = ""               #: the log's sentence and its arguments
    args: tuple[Any, ...] = ()
    box: Rect | None = None
    dimension_kind: DimensionKind | None = None


_ISSUES: ContextVar[list[PrintIssue] | None] = ContextVar("_ISSUES", default=None)
_HELD: ContextVar[list[Finding] | None] = ContextVar("_HELD", default=None)
_PLACE: ContextVar[tuple[str, str] | None] = ContextVar("_PLACE", default=None)


@contextmanager
def _setting(var: ContextVar[Any], value: Any) -> Iterator[Any]:
    token = var.set(value)
    try:
        yield value
    finally:
        var.reset(token)


def collect_issues() -> AbstractContextManager[list[PrintIssue]]:
    """``with collect_issues() as issues``: the list every sheet drawn in the block adds to."""
    return _setting(_ISSUES, [])


def on_sheet(number: str, view: str = "") -> AbstractContextManager[object]:
    """The sheet being drawn, and its view where it has only one."""
    return _setting(_PLACE, (number, view))


def on_view(view: str) -> AbstractContextManager[object]:
    """The view being drawn on the current sheet."""
    here = _PLACE.get()
    return _setting(_PLACE, (here[0], view) if here is not None else None)


def report(log: logging.Logger, kind: Kind, what: str, detail: str, message: str = "",
           *args: Any, dimension_kind: DimensionKind | None = None, box: Rect | None = None,
           crop: Rect | None = None, sheet: str | None = None) -> None:
    """One issue. ``box`` is its place in the scene being built, model inches; ``crop`` its
    place on the sheet, paper inches. ``sheet`` records it whatever is being drawn."""
    emit(Finding(log, kind, what, detail, message, args, box, dimension_kind),
         crop=crop, sheet=sheet)


def emit(found: Finding, *, crop: Rect | None = None, sheet: str | None = None) -> None:
    issues = _ISSUES.get()
    if issues is None:
        found.log.warning(found.message or "%s: %s", *(
            found.args if found.message else (found.what, found.detail)))
        return
    held, here = _HELD.get(), _PLACE.get()
    if sheet is None and held is not None:
        held.append(found)
    elif sheet is not None or here is not None:
        number, view = here or ("", "")
        issues.append(PrintIssue(sheet or number, view, found.kind, found.what, found.detail,
                                 crop, found.dimension_kind))


# ------------------------------------------------------------------- issues that go with a scene
def hold_issues() -> AbstractContextManager[list[Finding]]:
    """``with hold_issues() as held``: what is found in the block, for :func:`with_issues`."""
    return _setting(_HELD, [])


def with_issues(scene: Scene, held: Iterable[Finding]) -> Scene:
    held = tuple(held)
    return scene.model_copy(update={"print_issues": (*scene.print_issues, *held)}
                            ) if held else scene


def built_scene(build: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """``build(...)``'s scene, or ``None``, carrying the issues found while building it."""
    with hold_issues() as held:
        scene = build(*args, **kwargs)
    return scene if scene is None else with_issues(scene, held)


def report_scene(log: logging.Logger, number: str, scene: Scene, frame: Frame | None, *,
                 placed: bool = True) -> None:
    """Record the issues ``scene`` carries as it is drawn on sheet ``number`` in ``frame``: not
    ``placed``, the frame is only the drawing's own and says nothing of the paper."""
    for found in scene.print_issues:
        assert isinstance(found, Finding)
        emit(found, crop=_crop(found.box, frame) if placed else None)
    for item in scene.annotation_diagnostics:
        assert isinstance(item, LayoutDiagnostic)
        kind, detail = _graded(item, frame)
        report(log, kind, " ".join((item.text or item.key).split()), detail,
               "%s annotation %s: %s (%s)", number, item.key, item.reason,
               ", ".join(item.conflicts),
               crop=_crop(item.box, frame) if placed else None)


def graded_labels(scene: Scene) -> list[Kind]:
    """How badly each label the layout could not place comes out on ``scene``'s own frame."""
    from typehaus.emit.draw.annotation_scene import resolve_scene_annotations

    if scene.annotation_requests and scene.frame is not None:
        scene = resolve_scene_annotations(scene, scene.frame)
    return [_graded(item, scene.frame)[0] for item in scene.annotation_diagnostics
            if isinstance(item, LayoutDiagnostic)]


def _graded(item: LayoutDiagnostic, frame: Frame | None) -> tuple[Kind, str]:
    """A label the layout could not place cleanly: cut off by its drawing's edge, else printed
    across something, else only pushed out of the drawing it was meant for."""
    crop = _crop(item.box, frame)
    if crop is not None and frame is not None:
        x, y, w, h = frame.viewport
        if (crop[0] < x - _EDGE_IN or crop[1] < y - _EDGE_IN
                or crop[2] > x + w + _EDGE_IN or crop[3] > y + h + _EDGE_IN):
            return "lost", "cut off at the drawing's edge"
    if "label overlap" in item.reason:
        return "overlap", "printed across other lettering"
    if "overlap" in item.reason:
        return "overlap", "printed across the drawing"
    return "moved", "no room where it belongs"


def _crop(box: Rect | None, frame: Frame | None) -> Rect | None:
    if box is None or frame is None:
        return None
    x, y, w, h = frame.viewport
    per = frame.scale / 12.0
    cx, cy = x + w / 2.0 - frame.center[0] * per, y + h / 2.0 - frame.center[1] * per
    return (cx + box[0] * per, cy + box[1] * per, cx + box[2] * per, cy + box[3] * per)


def worst_first(issues: Iterable[PrintIssue]) -> list[PrintIssue]:
    """A lost controlling dimension first, then by kind; the set's own order within each."""
    return sorted(issues, key=lambda i: (KINDS.index(i.kind), not i.controlling))
