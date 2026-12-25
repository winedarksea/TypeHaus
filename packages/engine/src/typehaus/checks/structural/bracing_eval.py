"""One reading of R602.10 for one braced wall line — required, provided, and every row read.

The check (``braced_wall.py``, ``braced_wall_panels.py``) and the S-103 sheet
(``emit/draw/bracedwallplan.py``) both read this, so the drawing and the verdict cannot
disagree about what the line needs.

**Where the numbers come from, measured, never authored.** The story location is derived
(how many braced stories stand above this one in the same building); the wall height is the
line's own plates; the eave-to-ridge height is the ridge above the roof's eave-bearing
plate, or above the TOP OF THE TOPMOST BRACED STORY'S WALL where that is lower, because
everything between that plate and the ridge is wind area the top story's bracing carries
(decision #79 — catlin's habitable attic is not a story, and its gable walls ride this
factor); a raked gable plate is never the datum; the line spacing is the distance to
the parallel lines beside it; the number of lines is counted per plan direction.

**A factor not taken is printed with its reason.** The 0.80 hold-down credit is an
intermittent-method credit and a continuously sheathed line cannot have it; the 1.40 gypsum
penalty IS taken where the panels on a line carry no gypsum inside;
the 2.00 no-blocking penalty applies only where the sheathing has a horizontal joint to
block, read off each sheathing layer's own ``sheet_length`` against its wall's plates. An
unstated sheet length is UNKNOWN naming the wall: it is the premise, not a detail.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from typehaus.checks.registry import shared
from typehaus.checks.structural._r602_sheathing_nailing import panel_nailing
from typehaus.checks.structural.bracing_joints import (
    JOINTS_BLOCKED_METHODS,
    one_wall_height_in,
    unstated_sheets,
)
from typehaus.checks.structural.bracing_joints import blocking as read_blocking
from typehaus.checks.structural.bracing_tables import (
    GYPSUM_OMITTED_FACTOR,
    GYPSUM_OMITTED_METHODS,
    HOLD_DOWN_FACTOR,
    HOLD_DOWN_FACTOR_METHODS,
    NO_BLOCKING_METHODS,
    STORY_FIRST_OF_THREE,
    STORY_FIRST_OF_TWO,
    STORY_TOP,
    TableRead,
    eave_to_ridge_factor,
    exposure_factor,
    line_count_factor,
    min_panel_length_in,
    required_bracing_length_ft,
    wall_height_factor,
)
from typehaus.checks.structural.habitable_attic import (
    attic_reading,
    habitable_attic_storeys,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.braced_walls import (
    KIND_BRACED,
    BracedWallLine,
    ResolvedPanel,
    braced_wall_lines,
    resolved_braced_wall_panels,
)
from typehaus.wind import wind_basis

#: Seismic categories whose bracing is sized on wind alone (IRC R602.10.3). Tables
#: R602.10.3(3) and (4), which size the others, are not transcribed (decision #79).
WIND_ONLY_CATEGORIES = ("A", "B")

#: The text to read before grading one more category, by category.
_UNREAD = {"C": "the text exempting a detached house in category C from the seismic tables is "
                "not in the code notes"}


def seismic_gap(category: str | None) -> str | None:
    """Why wind alone does not size bracing in this category, or ``None`` where it does."""
    if category in WIND_ONLY_CATEGORIES:
        return None
    where = (f"the seismic design category is {category}" if category
             else "no seismic design category is stated")
    unread = _UNREAD.get(category or "", "Tables R602.10.3(3) and (4) are not transcribed")
    return (f"{where}, and wall bracing is graded here on wind alone, for categories "
            f"{' and '.join(WIND_ONLY_CATEGORIES)}: {unread}")


@dataclass(frozen=True)
class PanelGrade:
    """One merged panel, against R602.10.5's minimum length."""

    panel: ResolvedPanel
    minimum: TableRead | None
    contributes_in: float
    reason: str = ""


@dataclass(frozen=True)
class LineEvaluation:
    """What R602.10.3 asks of one line, what stands on it, and every row read."""

    line: BracedWallLine
    story_location: str
    base: TableRead | None
    factors: tuple[TableRead, ...]
    not_taken: tuple[str, ...]
    panels: tuple[PanelGrade, ...]
    gaps: tuple[str, ...]
    #: The storeys that count as stories in this line's stack, low to high.
    stories: tuple[str, ...] = ()
    #: How item 8 was read: "" not reached, "method", "no sheathing", "blocked", "unblocked".
    blocking: str = ""
    #: On a line short for wind: why its seismic requirement is not graded beside it.
    seismic: str = ""

    def at_category(self, category: str | None) -> LineEvaluation:
        """This reading where the seismic category is ``category``: a gap wind cannot fill.

        A line short for wind stays short: no seismic row could make it pass."""
        gap = seismic_gap(category)
        if gap is None:
            return self
        if self.panels and self.required_ft is not None and not self.ok:
            return replace(self, seismic=gap)
        return replace(self, gaps=(*self.gaps, gap))

    @property
    def required_ft(self) -> float | None:
        if self.base is None or self.gaps:
            return None
        value = self.base.value
        for factor in self.factors:
            value *= factor.value
        return value

    @property
    def provided_ft(self) -> float:
        return sum(g.contributes_in for g in self.panels) / 12.0

    @property
    def ok(self) -> bool:
        required = self.required_ft
        return required is not None and self.provided_ft >= required - 1e-6

    def describe(self) -> str:
        required = self.required_ft
        if required is None:
            return "required length not determined: " + "; ".join(self.gaps)
        return (f"{self.provided_ft:.2f} ft provided against {required:.2f} ft required "
                f"({len(self.panels)} panel(s))"
                + (f" for wind alone; {self.seismic}" if self.seismic else ""))


def braced_lines(model, storey: str) -> list[BracedWallLine]:
    """``braced_wall_lines``, derived once per storey per check run: every storey count
    asks it again."""
    return list(shared(model, f"braced_lines:{storey}",
                       lambda: braced_wall_lines(model, storey)))


# --- story location ---------------------------------------------------------------------

def braced_storeys(model, building: str) -> list[str]:
    """The storeys of one building that owe R602.10 a braced wall length, low to high.

    This is the STORY COUNT the tables are indexed on, and it is derived: a concrete
    basement box and a rafter-plate attic drop out because they carry no ``braced`` line.
    A habitable attic drops out only where IRC R325.6's four conditions are shown
    (``habitable_attic.py``); one that fails any of them counts as the top story.
    """
    out = _line_storeys(model, building)
    for attic in habitable_attic_storeys(model, building, out[-1] if out else None):
        if attic_reading(model, attic).is_story:
            out.append(attic)
    return out


def _line_storeys(model, building: str) -> list[str]:
    """Storeys carrying a ``braced`` line, low to high. A ``level`` storey (an attached
    garage drawn beside its floor) stacks on nothing and carries nothing: it is a story
    of its own (``_stack_for``)."""
    storeys = sorted((s for s in model.plan.storeys
                      if s.building == building and not s.level),
                     key=lambda s: s.elevation.meters)
    return [s.tag for s in storeys
            if any(line.kind == KIND_BRACED for line in braced_lines(model, s.tag))]


def _stack_for(model, storey: str) -> list[str]:
    """The story stack one storey's lines are read in: a ``level`` storey is its own."""
    here = model.plan.storey(storey)
    if here is not None and here.level:
        return [storey]
    return braced_storeys(model, here.building) if here is not None else []


def story_location(model, storey: str) -> tuple[str | None, str]:
    """``(the R602.10.3(1) row, the sentence that derives it)`` for one storey."""
    here = model.plan.storey(storey)
    if here is None:
        return None, f"{storey} is not a storey of this plan"
    stack = _stack_for(model, storey)
    if storey not in stack:
        return None, f"{storey} carries no braced wall line"
    above = len(stack) - stack.index(storey) - 1
    row = {0: STORY_TOP, 1: STORY_FIRST_OF_TWO, 2: STORY_FIRST_OF_THREE}.get(above)
    words = (f"building '{here.building}' is {len(stack)} story/stories for R602.10 "
             f"({', '.join(stack)}); {storey} carries {above} braced story/stories above it")
    if row is None:
        return None, words + " — past Table R602.10.3(1)'s three story rows"
    return row, words


_SUPPORTS = {STORY_TOP: "roof_only", STORY_FIRST_OF_TWO: "roof_plus_1_floor",
             STORY_FIRST_OF_THREE: "roof_plus_2_floors"}


# --- the evaluation ---------------------------------------------------------------------

def evaluate_storey(model, storey: str) -> list[LineEvaluation]:
    lines = braced_lines(model, storey)
    panels, _unplaced = resolved_braced_wall_panels(model, storey, lines)
    return [evaluate_line(model, line, lines, panels) for line in lines
            if line.kind == KIND_BRACED]


def evaluate_line(model, line: BracedWallLine, lines: list[BracedWallLine],
                  panels: list[ResolvedPanel]) -> LineEvaluation:
    mine = [p for p in panels if p.line_tag == line.tag]
    row, story_words = story_location(model, line.storey)
    gaps: list[str] = []
    basis = wind_basis(model.plan.project.site)
    if unstated := sorted({name for p in mine if p.method in JOINTS_BLOCKED_METHODS
                           for name in unstated_sheets(model, p)}):
        gaps.append(f"the sheathing on {', '.join(unstated)} states no sheet_length, so whether "
                    f"a panel has a horizontal joint to block (R602.10.4.4) is unknown")
    if basis is None:
        gaps.append("the site carries no design wind speed and exposure")
    if row is None:
        gaps.append(story_words)
    method = mine[0].method if mine else "CS-WSP"
    wall_height_in = _wall_height_in(model, line)
    if not any(o.direction == line.direction and o.kind == KIND_BRACED and o.tag != line.tag
               for o in lines):
        lines = [*lines, *_beside(model, line)]
    spacing = _line_spacing_ft(line, lines)
    if spacing is None:
        gaps.append(f"{line.tag} has no parallel braced wall line to be spaced from")
    count = len([o for o in lines if o.direction == line.direction
                 and o.kind == KIND_BRACED])
    eave = _eave_to_ridge_ft(model, line.storey)
    if eave is None:
        gaps.append("no roof over this storey's building, so the eave-to-ridge height "
                    "cannot be measured")
    base = None
    factors: list[TableRead] = []
    not_taken: list[str] = []
    blocking = ""
    if not gaps:
        assert basis is not None and row is not None and spacing is not None
        base = required_bracing_length_ft(row, spacing, basis.speed_mph, method)
        if base is None:
            gaps.append(f"Table R602.10.3(1) publishes no cell for {method} at "
                        f"{basis.speed_mph:.0f} mph and {spacing:.1f} ft spacing")
        else:
            factors, blocking = _factors(model, line, mine, basis, row, eave or 0.0,
                                         wall_height_in, count, method, not_taken, gaps)
    not_taken.extend(_attic_notes(model, line.storey))
    graded = tuple(_grade_panel(p, wall_height_in, _framing_factor(model, p)) for p in mine)
    return LineEvaluation(line=line, story_location=row or "", base=base,
                          factors=tuple(factors), not_taken=tuple(not_taken),
                          panels=graded, gaps=tuple(gaps),
                          stories=tuple(_stack_for(model, line.storey)), blocking=blocking)


def _attic_notes(model, storey: str) -> list[str]:
    """The R325.6 reading behind the story count, printed on every line that rides on it."""
    building = model.plan.storey(storey).building
    out = []
    lines = _line_storeys(model, building)
    for attic in habitable_attic_storeys(model, building, lines[-1] if lines else None):
        reading = attic_reading(model, attic)
        out.append(("the attic IS counted as a story: " if reading.is_story
                    else "counting the attic as a story is NOT taken: ") + reading.describe())
    return out


def _factors(model, line, panels, basis, row, eave_ft, wall_height_in, count, method,
             not_taken: list[str], gaps: list[str]) -> tuple[list[TableRead], str]:
    factors: list[TableRead] = []
    stories = len(_stack_for(model, line.storey))
    for read, what in (
        (exposure_factor(basis.exposure, stories), f"exposure {basis.exposure}"),
        (eave_to_ridge_factor(eave_ft, _SUPPORTS[row]), "eave-to-ridge height"),
        (wall_height_factor(wall_height_in / 12.0), "wall height"),
        (line_count_factor(count), "braced wall line count"),
    ):
        if read is None:
            gaps.append(f"Table R602.10.3(2) has no {what} row for this line")
        else:
            factors.append(read)
    if method in GYPSUM_OMITTED_METHODS:
        bare = _panels_without_gypsum(model, line, panels)
        if bare:
            factors.append(TableRead(GYPSUM_OMITTED_FACTOR, (
                f"Table R602.10.3(2) item 6, interior gypsum board omitted from the inside "
                f"face of {', '.join(bare)}: x{GYPSUM_OMITTED_FACTOR:.2f}"),
                ("No gypsum inside",), 6, tuple(bare)))
        else:
            not_taken.append("item 6 (x1.40, gypsum omitted) is NOT taken: every panel on "
                             "this line carries gypsum board on its inside face")
    blocking = "method"
    if method in NO_BLOCKING_METHODS:
        blocking = read_blocking(model, line, factors, not_taken, gaps)
    if method in HOLD_DOWN_FACTOR_METHODS:
        not_taken.append(f"item 5 (x{HOLD_DOWN_FACTOR:.2f}, an additional 800-lb hold-down "
                         f"at each panel end) is NOT taken: it is a top-story credit and "
                         f"this model does not claim a device at every panel end")
    else:
        not_taken.append(f"item 5 (x{HOLD_DOWN_FACTOR:.2f}, an additional 800-lb hold-down "
                         f"at each panel end) does not reach method {method}: it is "
                         f"published for the intermittent methods only")
    return factors, blocking


def _panels_without_gypsum(model, line, panels) -> list[str]:
    walls = {w.tag: w for w in model.walls if w.storey == line.storey}
    bare = []
    for panel in panels:
        for tag in panel.wall_tags:
            wall = walls.get(tag)
            if wall is None:
                continue
            # Any board stating a gypsum grade counts — AR, MR, Type X and C included.
            if not any(getattr(model.plan.library.material(layer.material_ref),
                               "gypsum_type", None) is not None
                       for layer in wall.layers if layer.function == "finish"):
                bare.append(tag)
    return sorted(set(bare))


def _framing_factor(model, panel: ResolvedPanel) -> float:
    """What the nailing row leaves of a foam-backed panel's length on this wood."""
    read = [panel_nailing(model, wall, panel.method) for wall in model.walls
            if wall.tag in panel.wall_tags]
    return min((n.framing_factor for n in read if n is not None), default=1.0)


def _grade_panel(panel: ResolvedPanel, wall_height_in: float,
                 framing_factor: float = 1.0) -> PanelGrade:
    minimum = min_panel_length_in(panel.method, wall_height_in / 12.0,
                                  panel.adjacent_opening_height_in)
    if minimum is None:
        return PanelGrade(panel, None, 0.0,
                          f"Table R602.10.5 publishes no minimum length for "
                          f"{panel.method} at this wall height and opening height")
    if panel.length_in + 1e-6 < minimum.value:
        return PanelGrade(panel, minimum, 0.0,
                          f"{panel.length_in:.1f} in is under the {minimum.value:.0f} in "
                          f"minimum, so it contributes 0 ft")
    if framing_factor < 1.0:
        return PanelGrade(panel, minimum, panel.length_in * framing_factor,
                          f"counts x{framing_factor:.2f} of its {panel.length_in:.1f} in, foam-"
                          f"backed on framing lighter than Douglas fir-larch (ICC-ES ESR-3373 "
                          f"Table 2 note 3, this engine's reading)")
    return PanelGrade(panel, minimum, panel.length_in)


def _wall_height_in(model, line: BracedWallLine) -> float:
    """The line's wall height: top of top plate to bottom of bottom plate, tallest wall."""
    heights = [one_wall_height_in(w) for w in model.walls if w.tag in line.wall_tags]
    return max(heights) if heights else 0.0


def _beside(model, line: BracedWallLine) -> list[BracedWallLine]:
    """The nearest parallel braced line of the storey a ``level`` one stands beside: the house
    wall an attached garage dies into is what its lone far gable is spaced from."""
    here = model.plan.storey(line.storey)
    if here is None or not here.level:
        return []
    found = [o for o in braced_lines(model, here.level)
             if o.direction == line.direction and o.kind == KIND_BRACED]
    return sorted(found, key=lambda o: abs(_offset(o) - _offset(line)))[:1]


def _line_spacing_ft(line: BracedWallLine, lines: list[BracedWallLine]) -> float | None:
    """The larger of the distances to the parallel braced wall lines either side of it."""
    parallel = [o for o in lines if o.direction == line.direction
                and o.kind == KIND_BRACED and o.tag != line.tag]
    if not parallel:
        return None
    here = _offset(line)
    gaps = [abs(_offset(o) - here) for o in parallel]
    before = [g for g, o in zip(gaps, parallel, strict=True) if _offset(o) < here]
    after = [g for g, o in zip(gaps, parallel, strict=True) if _offset(o) > here]
    neighbours = [min(side) for side in (before, after) if side]
    return max(neighbours) / M_PER_IN / 12.0 if neighbours else None


def _offset(line: BracedWallLine) -> float:
    """Where the line sits ACROSS its own direction — a line running in x is located by y."""
    return line.p0[1] if line.direction == "x" else line.p0[0]


def _eave_to_ridge_ft(model, storey: str) -> float | None:
    """Ridge above the LOWER of the eave-bearing plate and the topmost braced storey's wall.

    Item 2 reads "roof eave-to-ridge height", so the datum is the plate the roof's eave
    bears on (``Roof.bearing_refs``). Never higher than the top braced storey's wall: at
    catlin the habitable attic stands 10 ft of gable wall above the second storey's plate,
    and all of it is wind area that storey's bracing carries (decision #79). Never the
    highest plate on that storey either: a Cape's raked gable plate climbs to the ridge.
    """
    here = model.plan.storey(storey)
    if here is None:
        return None
    building = here.building
    storey_tags = {s.tag for s in model.plan.storeys
                   if s.building == building and bool(s.level) == bool(here.level)}
    if here.level:
        storey_tags = {storey}
    roofs = [roof for roof in model.roofs if roof.storey in storey_tags]
    if not roofs:
        return None
    roof = max(roofs, key=lambda r: r.ridge_z_m)
    stack = _stack_for(model, storey)
    top_storey = stack[-1] if stack else storey
    tops = [_plate_top(wall) for wall in model.walls if wall.storey == top_storey]
    tops = [t for t in tops if t is not None]
    if not tops:
        return None
    datum = max(tops)
    authored = model.plan.by_tag(roof.tag)
    bearing = set(getattr(authored, "bearing_refs", ()) or ())
    eaves = [_plate_top(wall) for wall in model.walls if wall.tag in bearing]
    eaves = [t for t in eaves if t is not None]
    if eaves:
        datum = min(datum, min(eaves))
    return (roof.ridge_z_m - datum) / M_PER_IN / 12.0


def _plate_top(wall) -> float | None:
    plates = [m for m in wall.members if m.category == "plate"]
    return max(m.z1_m for m in plates) if plates else None
