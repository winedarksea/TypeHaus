"""``SheetView`` — one drawing or table — and ``SheetSpec``, the page that carries it.

A view's id outlives its sheet: a house may move ``elevation.north`` to another number or put
it beside another view (``house_layout``), and references follow it (``view_index``).
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.sheet_sets import BOTH_SETS, PERMIT_SET
from typehaus.emit.draw.sheet_writer import LEDGER, paper_for
from typehaus.emit.draw.view_index import DEFAULT_SHEETS
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.checks.registry import CheckReport

SceneFn = Callable[[ResolvedModel], Scene]
PageFn = Callable[["object", ResolvedModel, str, str], None]  # pdf: PdfPages
BlocksFn = Callable[[ResolvedModel], Sequence[ScheduleBlock]]


@dataclass(frozen=True)
class SheetView:
    """One captioned drawing. Its crop, frame and notes are its scene's own."""

    id: str
    title: str
    #: ``None`` for tables.
    scene: SceneFn | None = None
    #: A table view's tables, in order. With neither these nor a ``scene`` (the cover) a view
    #: is a page of its own and shares it with nothing.
    blocks: BlocksFn | None = None
    #: Tables of about that size, to measure with where making ``blocks`` runs the checks.
    sized: BlocksFn | None = None
    #: Whether its tables spread across the page rather than stack down each column.
    level: bool = True
    #: The number in its caption, kept when a set leaves out a neighbour.
    bubble: str = "1"
    #: A scale label the house asked for; ``None`` takes the one its own sheet would.
    scale: str | None = None
    north_arrow: bool = False
    #: Text the scene letters as its own title, dropped where the caption says it.
    scene_titles: tuple[str, ...] = ()
    #: The derived detail this is, framed to a cell rather than a sheet.
    detail: Any = None
    sets: frozenset[str] = BOTH_SETS


@dataclass(frozen=True)
class SheetSpec:
    number: str                # "S-100"
    title: str                 # "Foundation plan"
    scene: SceneFn | None = None       # a sheet of one drawing
    page: PageFn | None = None         # tables, the cover, a sheet of several views
    # The paper the whole *set* is on, landscape (w, h) in inches — ``build_sheet_index``
    # stamps every spec with the one it was asked for, so a set cannot be half 11x17.
    paper: tuple[float, float] = LEDGER
    # A rotation of ``paper``, not a second preset (``size``). No sheet of the set uses it.
    portrait: bool = False
    north_arrow: bool = False          # stamp a north arrow in the viewport (plan sheets)
    # "full" is everything this engine can draw; "permit" is what a plan checker is asked to
    # review: no separate E or P drawings, no BOM, only the starred derived details.
    sets: frozenset[str] = BOTH_SETS
    # What this sheet is ABOUT, for a caller that needs to find one without parsing its
    # title — ``{"storey": "main"}`` on the plan sheets.
    keywords: Mapping[str, str] = field(default_factory=dict)
    views: tuple[SheetView, ...] = ()
    #: The engine's own grouping (``sheet_groups``): the smallest scale its drawings may take
    #: where they turn out not to fit at the one their views say; ``""`` for that one only.
    steps_down: str = ""
    #: How many pages ``page`` runs to where no ``blocks`` say; asked once its number is settled.
    pages: Callable[[], int] | None = None
    #: The tables of this page, or its parts of them, once the sheet is paged (``sheet_bind``).
    prints: tuple[Any, ...] = field(default=(), compare=False, repr=False)

    @property
    def primary(self) -> bool:
        """Deprecated alias for permit-set membership. Kept for one release."""
        return PERMIT_SET in self.sets

    @property
    def size(self) -> tuple[float, float]:
        """The figure size this sheet composes at — ``paper``, turned if it is portrait."""
        return paper_for(self.paper, self.portrait)


def drawing_sheet(number: str, title: str, view_id: str, scene: SceneFn, *,
                  north_arrow: bool = False, scene_titles: tuple[str, ...] = (),
                  **spec: Any) -> SheetSpec:
    """A drawing on a sheet of its own."""
    view = SheetView(view_id, title, scene, north_arrow=north_arrow, scene_titles=scene_titles,
                     sets=spec.get("sets", BOTH_SETS))
    return SheetSpec(number, title, scene=scene, north_arrow=north_arrow, views=(view,), **spec)


def table_sheet(view_id: str, title: str, blocks: BlocksFn | None = None, *,
                page: PageFn | None = None,
                pages: Callable[[], int] | None = None, level: bool = True,
                sized: BlocksFn | None = None, **spec: Any) -> SheetSpec:
    """A table page and its continuation sheets: ``blocks``, or a ``page`` that draws its own."""
    view = SheetView(view_id, title, blocks=blocks, level=level, sized=sized,
                     sets=spec.get("sets", BOTH_SETS))
    return SheetSpec(DEFAULT_SHEETS[view_id], title, page=page, pages=pages, views=(view,),
                     **spec)


def _storey_elevation(model: ResolvedModel, storey_tag: str) -> float:
    storey = next((s for s in model.plan.storeys if s.tag == storey_tag), None)
    return storey.elevation.meters if storey is not None else 0.0


def _has_engineered_items(model: ResolvedModel, house_dir: Path | None,
                          report: CheckReport | None = None) -> bool:
    """Whether any check in this house delegates to the engineering register.

    Read off a registry run, not an enumeration of the suite: which requirements a house puts
    outside the prescriptive path is a conclusion the checks reach. ``report`` is that run when
    the caller already has it for THIS model, house and jurisdiction (~19 s on catlin).
    """
    if report is not None:
        return any(finding.engineering_item for finding in report.findings)

    from typehaus.checks import run_from_model

    fresh = run_from_model(model, [], house_dir)
    return any(finding.engineering_item for finding in fresh.findings)
