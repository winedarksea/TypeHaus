"""Reviewable route source, structured geometry, and fitting disclosures.

Constructors use source.serialize.value_source for dialect legality. Coordinates snap to
1/16 inch before evaluation so printed and graded geometry agree. Pipe/duct elevations
are storey-relative; conduit elevations are absolute. See docs/routing.md for acceptance.

Plan prose records design intent, so accepting a proposal requires an explicit edit."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any

from typehaus.quantities import M_PER_IN, Length, Point2D, ft, inch

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel

#: The grid every printed coordinate lands on. A sixteenth is what this house authors to
#: and what a tape measures; printing a route to a millimetre would be claiming a precision
#: the framing does not have.
SNAP_IN = 1.0 / 16.0


def snap(metres: float) -> float:
    """One coordinate onto the 1/16" grid."""
    return round(metres / M_PER_IN * (1.0 / SNAP_IN)) * SNAP_IN * M_PER_IN


def length_source(metres: float) -> Length:
    """A ``Length`` whose authored unit is the one this house writes.

    ``ft(f, i)`` above zero, ``inch(x)`` below it — and the second half is not a style
    choice. ``ft(f, i)`` is ``f * 12 + i``, so a negative elevation cannot be written that
    way at all: ``ft(-7, 10)`` now raises and ``ft(-0, 8)`` is caught by
    ``dialect.mixed_sign_ft``. A basement invert is a negative number, and printing one as
    a feet-inches pair is how a proposal becomes an un-loadable file.
    """
    total_in = round(metres / M_PER_IN * (1.0 / SNAP_IN)) * SNAP_IN
    if total_in < 12:
        # Under a foot — a diameter, a jog, a negative invert — reads as inches and only
        # as inches. Below zero it is not a style question at all: see above.
        return inch(total_in)
    feet = int(total_in // 12)
    rem = round(total_in - feet * 12, 6)
    return ft(feet, rem) if rem else ft(feet)


@dataclass
class RouteProposal:
    """One proposed run: its polyline, its elevations, and where its cost went.

    ``terms`` is the cost breakdown in inches of equivalent travel — the whole content of
    ``--explain``, and the reason this class carries it rather than only the answer. A
    router that cannot say why it chose a line is one nobody will take a line from.
    """

    tag: str
    kind: str  # "pipe" | "duct" | "conduit"
    points: list[tuple[float, float, float]]
    diameter_m: float
    serves: tuple[str, ...] = ()
    system: str = "drain"
    cost: float = 0.0
    bends: int = 0
    terms: dict[str, float] = field(default_factory=dict)
    #: Rectangular duct section. Both zero for anything round, and a duct that carries both
    #: a diameter and a width would be an element ``integrity.duct_run_section`` refuses —
    #: so exactly one of the two is ever printed.
    width_m: float = 0.0
    depth_m: float = 0.0
    #: Where the winning legs actually rode, filled from ``Route.corridor_tags``. A duct
    #: claiming ``routing=JOIST_BAY`` and a ``floor_ref`` it never entered is the one kind
    #: of proposal that passes a plan reader and fails ``mep.duct_bay_occupancy``.
    routing: str | None = None
    floor_ref: str | None = None
    soffit_ref: str | None = None
    #: Extra constructor keywords to echo verbatim — a raceway's ``from_ref``/``to_ref``.
    echo: dict[str, Any] = field(default_factory=dict)
    #: Free-form lines the caller wants printed with the proposal — a legalisation notice,
    #: a head-budget shortfall, a firestop somebody has to detail. Never silent.
    notes: list[str] = field(default_factory=list)
    #: What pasting this obliges next, printed after the source whether or not ``--explain``.
    after: tuple[str, ...] = ()
    #: A raceway's pull boxes (interior ``points`` indices) and how they were assigned.
    pull_points: tuple[int, ...] = ()
    pull_assignment: Any = None  # trades.conduit.PullPointAssignment
    #: UPC 707.4 cleanouts placed on a drain (``routing/drive/route_cleanouts``), printed after it.
    cleanouts: tuple[ProposedCleanout, ...] = ()
    #: A fixture arm ending on a 908.2 wet vent (``drive/route_fixture_wet``): what it joins.
    wet_vent: dict | None = None
    #: Authored run tags this proposal stands in for. When set, ``drive/replaced.replaced_tags``
    #: replaces exactly these (plus nothing by ``serves``): a trunk serving what its service
    #: lateral serves must not delete the lateral, and a tree stands in for runs no tag names.
    replaces: tuple[str, ...] = ()
    #: The house's ``DuctStandard`` (decision #114), so a duct's corners name the elbow that
    #: is bought (``resolve/duct_standard.duct_elbow_key``) and not a pipe angle list.
    duct_standard: Any = field(default=None, repr=False, compare=False)

    def snapped(self) -> RouteProposal:
        """The same proposal on the 1/16" grid, with collinear vertices already collapsed.

        Snapping can make two vertices coincide; a repeated plan point carrying two
        elevations is a legal vertical leg and is kept, and a point repeated at the same
        elevation is dropped because two points at one place are one point.
        """
        points: list[tuple[float, float, float]] = []
        for x, y, z in self.points:
            candidate = (snap(x), snap(y), snap(z))
            if points and points[-1] == candidate:
                continue
            points.append(candidate)
        return replace(self, points=points, terms=dict(self.terms), notes=list(self.notes),
                       echo=dict(self.echo))

    def with_pull_points(self, boxes: tuple[tuple[float, float, float], ...]) -> RouteProposal:
        """A raceway keeping its authored boxes and gaining what 360 degrees needs.

        Run AFTER :meth:`snapped`: the indices are into the final points."""
        from typehaus.routing.trades.conduit import assign_pull_points

        found = assign_pull_points(self.points, boxes)
        return replace(self, points=list(found.points), pull_points=found.indices,
                       pull_assignment=found, notes=[*self.notes, found.disclosure()])

    def developed_ft(self) -> float:
        total = 0.0
        for a, b in zip(self.points, self.points[1:], strict=False):
            total += (sum((b[i] - a[i]) ** 2 for i in range(3))) ** 0.5
        return total / 0.3048

    def source(self, *, storey_datum_m: float = 0.0) -> str:
        """Dialect constructor with pipe/duct elevations relative to ``storey_datum_m``.

        The caller must supply the filing storey's datum. Conduit elevations remain absolute:
        a panel-to-attic raceway has no single storey frame."""
        if self.kind == "conduit":
            return self._conduit_source()
        from typehaus.source.serialize import value_source

        path = tuple(Point2D(length_source(x), length_source(y))
                     for x, y, _z in self.points)
        elevations = tuple(length_source(z - storey_datum_m)
                           for _x, _y, z in self.points)
        lines = [
            f'{_CONSTRUCTOR[self.kind]}(tag="{self.tag}", '
            f"system={_system_source(self.kind, self.system)},",
            *_wrapped("path", path),
        ]
        if self.width_m or self.depth_m:
            lines.append(f"        width={value_source(length_source(self.width_m))}, "
                         f"depth={value_source(length_source(self.depth_m))},")
        else:
            lines.append(
                f"        diameter={value_source(length_source(self.diameter_m))},")
        lines.extend(_wrapped("elevations", elevations))
        if self.routing:
            lines.append(f"        routing=DuctRouting.{self.routing.upper()},")
        for name, value in (("floor_ref", self.floor_ref),
                            ("soffit_ref", self.soffit_ref),
                            *sorted(self.echo.items())):
            if value is not None:
                lines.append(f"        {name}={value_source(value)},")
        if self.serves:
            lines.append(f"        serves={value_source(self.serves)},")
        lines[-1] = lines[-1].rstrip(",") + "),"
        return "\n".join(lines)

    def full_source(self, *, storey_datum_m: float = 0.0) -> str:
        """The run plus its cleanouts: everything pasting this proposal adds, and exactly what
        ``route_eval`` grades. Console, ``report.json`` and ``proposed.py`` all print this."""
        return "\n".join([self.source(storey_datum_m=storey_datum_m),
                          *(c.source(self.tag, storey_datum_m) for c in self.cleanouts)])

    def _conduit_source(self) -> str:
        """One ConduitRun with an absolute elevation at every vertex.

        Keep the entire multi-level route in one element so interference checks grade every leg;
        subtracting a storey datum would move the printed raceway."""
        from typehaus.source.serialize import value_source

        path = tuple(Point2D(length_source(x), length_source(y))
                     for x, y, _z in self.points)
        elevations = tuple(length_source(z) for _x, _y, z in self.points)
        lines = [f'ConduitRun(tag="{self.tag}",', *_wrapped("path", path),
                 f"        trade_size={value_source(length_source(self.diameter_m))},",
                 *_wrapped("elevations", elevations),
                 f"        service={_system_source('conduit', self.system)},"]
        if self.pull_points:
            lines.extend(_wrapped("pull_points", self.pull_points))
        for name, value in sorted(self.echo.items()):
            lines.append(f"        {name}={value_source(value)},")
        lines[-1] = lines[-1].rstrip(",") + "),"
        return "\n".join(lines)

    def as_dict(self, *, storey_datum_m: float = 0.0) -> dict:
        """Full proposal: absolute geometry, source (run + cleanouts), costs, gaps."""
        return {
            "tag": self.tag, "kind": self.kind, "system": self.system,
            "points_m": [list(p) for p in self.points],
            "diameter_m": self.diameter_m,
            "width_m": self.width_m, "depth_m": self.depth_m,
            "serves": list(self.serves),
            "routing": self.routing, "floor_ref": self.floor_ref,
            "soffit_ref": self.soffit_ref,
            "developed_ft": round(self.developed_ft(), 4),
            "bends": self.bends,
            "cost_in_equivalent": round(self.cost, 4),
            "terms_in": {k: round(v, 4) for k, v in sorted(self.terms.items())},
            "notes": list(self.notes),
            "after_paste": list(self.after),
            "cleanouts": [
                {"tag": c.tag, "reason": c.reason, "access": c.access, "wall_ref": c.wall_ref,
                 "point_m": list(c.point), "cap_m": list(c.cap), "clear_in": c.clear_in,
                 "concealed": c.concealed} for c in self.cleanouts],
            **({"wet_vent": self.wet_vent} if self.wet_vent is not None else {}),
            **({"pull_points": list(self.pull_points),
                "pull_point_assignment": self.pull_assignment.as_dict()}
               if self.pull_assignment is not None else {}),
            # Contract 2 names the parts as well as the line: an agent choosing between two
            # alternatives needs to know one of them needs a fitting nobody stocks.
            "fittings": [
                {"vertex": record.index, "angle_deg": round(record.angle_deg, 2),
                 "order_key": record.order_key,
                 "catalog": record.spec.tag if record.spec is not None else None,
                 "gap": record.gap}
                for record in self.fittings()],
            # The run AND its cleanouts: the one paste-ready text (see ``full_source``).
            "source": self.full_source(storey_datum_m=storey_datum_m),
        }

    def fittings(self) -> list:
        """Every fitting this lane's corners would take, as shared records.

        The same derivation that will bill the run once it is pasted
        (:mod:`typehaus.resolve.mep_fittings`), run on the proposal's own snapped polyline —
        so "this route needs three 1/4 bends and one turn nobody makes a part for" is
        answerable *before* the paste rather than at the next take-off. A route that costs
        two bends less and takes a fitting that does not exist is not the cheaper route.
        """
        from typehaus.resolve.mep_fittings import (
            FAMILY_DUCT,
            FAMILY_PIPE,
            FAMILY_RACEWAY,
            polyline_fittings,
        )

        if len(self.points) < 3:
            return []
        family = {"duct": FAMILY_DUCT, "conduit": FAMILY_RACEWAY}.get(self.kind, FAMILY_PIPE)
        rectangular = self.width_m > 0.0 or self.depth_m > 0.0
        size = max(self.width_m, self.depth_m) if rectangular else self.diameter_m
        if size <= 0.0:
            return []
        duct: dict[str, Any] = {}
        if family == FAMILY_DUCT and self.duct_standard is not None:
            from typehaus.model.ducts import duct_size_text

            duct = {"duct_standard": self.duct_standard, "order_size": duct_size_text(
                self.diameter_m or None, self.width_m, self.depth_m)}
            if rectangular:
                duct["section"] = (self.width_m, self.depth_m)
        return polyline_fittings(self.tag, family, self.system, self.points, size,
                                 rectangular=rectangular,
                                 material=self.echo.get("material"), **duct)

    def fitting_lines(self) -> list[str]:
        """What ``--explain`` and the proposal banner print about the parts.

        Silent when every corner names a catalogued pattern: a route that takes four 1/4
        bends takes four 1/4 bends, and saying so on every proposal trains the reader to
        skip the block that matters.
        """
        records = [record for record in self.fittings() if record.spec is None]
        return [f"FITTING at vertex {record.index} ({record.angle_deg:.1f}°): {record.gap}"
                for record in records]

    def explain(self) -> list[str]:
        """The cost breakdown, biggest term first, in one unit."""
        out = [f"{self.tag}: {self.developed_ft():.2f} ft developed, {self.bends} bend(s), "
               f'{self.cost:.0f}" equivalent']
        for key, value in sorted(self.terms.items(), key=lambda kv: -abs(kv[1])):
            out.append(f'    {key:16s} {value:+9.1f}"')
        out.extend(f"    NOTE {line}" for line in self.notes)
        out.extend(f"    {line}" for line in self.fitting_lines())
        return out


_CONSTRUCTOR = {"pipe": "PipeRun", "duct": "DuctRun", "conduit": "ConduitRun"}

#: The repo's line length. A proposal that has to be reflowed before it will pass `ruff` is
#: a proposal somebody edits before pasting, and an edited paste is where a typo enters.
_WIDTH = 96


@dataclass(frozen=True)
class ProposedCleanout:
    """One cleanout a proposed drain needs, at the station whose access ray is clear."""

    tag: str
    point: tuple[float, float, float]
    reason: str
    access: str  # wall | cabinet | ceiling | floor
    wall_ref: str | None
    clear_in: float
    concealed: bool
    #: The cap, on its access extension (integrity.drain_cleanout: at least 2" off).
    cap: tuple[float, float, float] = (0.0, 0.0, 0.0)

    def source(self, run_tag: str, storey_datum_m: float) -> str:
        from typehaus.source.serialize import value_source

        def at(p: tuple[float, float, float]) -> str:
            return value_source(Point2D(length_source(p[0]), length_source(p[1])))

        def z(p: tuple[float, float, float]) -> str:
            return value_source(length_source(p[2] - storey_datum_m))

        wall = f', wall_ref="{self.wall_ref}"' if self.wall_ref else ""
        return (f'DrainCleanout(tag="{self.tag}", pipe_ref="{run_tag}", '
                f"position={at(self.point)}, fitting_elevation={z(self.point)}, "
                f"cap_position={at(self.cap)}, cap_elevation={z(self.cap)}, "
                f'access="{self.access}"{wall}, '
                f"clear_width=inch({self.clear_in:g}), clear_depth=inch({self.clear_in:g})),"
                f"  # {self.reason}" + ("; concealed: an access panel (UPC 707.9)"
                                        if self.concealed else ""))


def _wrapped(name: str, values: Iterable[object]) -> list[str]:
    """``name=(a, b, c)`` over as many 8-space-indented lines as it takes.

    A 1-tuple keeps its trailing comma — ``value_source`` puts it there and this must not
    strip it. The editable dialect needs it and ``build --inspect`` is what says so.
    """
    from typehaus.source.serialize import value_source

    items = [value_source(v) for v in values]
    if len(items) == 1:
        items[0] += ","
    lines, current = [], f"        {name}=("
    for index, item in enumerate(items):
        piece = item + ("," if index < len(items) - 1 else "")
        if len(current) + len(piece) + 1 > _WIDTH and current.strip() != f"{name}=(":
            lines.append(current.rstrip())
            current = " " * (9 + len(name))
        current += piece + (" " if index < len(items) - 1 else "")
    lines.append(current.rstrip() + "),")
    return lines


def _system_source(kind: str, system: str) -> str:
    if kind == "conduit" and not system:
        return "None"  # a capped spare carries no service
    enum = {"pipe": "PipeSystem", "duct": "DuctSystem", "conduit": "Service"}[kind]
    return f"{enum}.{system.upper()}"


def render(proposals: Sequence[RouteProposal], *, storey_datum_m: float = 0.0,
           explain: bool = False) -> str:
    """Review banner followed by constructors; source remains unapplied."""
    lines = [
        "# --- PROPOSED, NOT WRITTEN " + "-" * 50,
        "# Nothing on disk changed. Paste what you accept into the house's own "
        "`# haus: editable`",
        "# file, then run `haus fmt` to mint uids. Coordinates are on the 1/16\" grid and "
        "the",
        "# feasibility above was checked AFTER snapping, so this is what was verified.",
        "",
    ]
    for proposal in proposals:
        if explain:
            lines.extend(f"# {line}" for line in proposal.explain())
        elif proposal.fitting_lines():
            # Printed even without ``--explain``: a corner no catalogued pattern makes is
            # not a cost breakdown, it is something the person pasting has to decide about.
            lines.extend(f"# {line}" for line in proposal.fitting_lines())
        lines.append(proposal.full_source(storey_datum_m=storey_datum_m))
        lines.extend(f"# AFTER PASTING: {line}" for line in proposal.after)
        lines.append("")
    return "\n".join(lines)


# --- what a proposal may CLAIM about where it is concealed ---------------------------
#
# Read back out of the corridors the winning legs actually rode, never asserted. These sat
# in ``cli/cmd_route`` and are routing knowledge: what a ``<floor>:bay@<station>`` tag means
# is this package's own spelling, and a second reader of it in the CLI is a second place for
# it to drift.
def concealment(model: ResolvedModel, corridor_tags: tuple[str, ...],
                points: Sequence[tuple[float, float, float]] = (), depth_m: float = 0.0
                ) -> tuple[str | None, str | None, str | None]:
    """``(routing, floor_ref, soffit_ref)`` from the lanes the winning legs actually rode.

    A bay corridor is tagged ``<floor>:bay@<station>`` and a soffit corridor is the
    soffit's own tag, so the claim a proposal makes about where it is concealed is read
    back out of the search rather than asserted. A route that rode neither says
    ``EXPOSED``, which is what it is; claiming ``JOIST_BAY`` with no bay under it is the
    one proposal that reads well and fails ``mep.duct_bay_occupancy``. ``points`` that leave
    the bay's own direction claim no bay either, unless ``depth_m`` passes an open web
    (``mep.duct_direction_hint``).
    """
    soffits = {s.tag for s in model.soffits}
    bay = next((t for t in corridor_tags if ":bay@" in t), None)
    if bay is not None and _keeps_the_bay(model, bay.split(":", 1)[0], points, depth_m):
        return ("joist_bay", bay.split(":", 1)[0], None)
    soffit = next((t for t in corridor_tags if t in soffits), None)
    if soffit is not None:
        return ("soffit", None, soffit)
    return ("exposed", None, None)


def _keeps_the_bay(model: ResolvedModel, floor_ref: str, points: Sequence, depth_m: float
                   ) -> bool:
    from typehaus.resolve.framing.profiles import cross_section, open_web_opening_m
    from typehaus.resolve.mep_queries import is_parallel_to_floor

    floor = next((f for f in model.floors if f.tag == floor_ref), None)
    if floor is None or is_parallel_to_floor([p[:2] for p in points], floor):
        return True
    joist = next((m for m in floor.members if m.category == "joist"), None)
    web = open_web_opening_m(cross_section(joist.profile)) if joist is not None else None
    return web is not None and depth_m <= web + 1e-9


def bay_note(model: ResolvedModel, corridor_tags: tuple[str, ...],
              radius_m: float) -> str | None:
    """``duct.bay_occupancy_note`` for the channel the route rode, if it is a tight one."""
    from typehaus.routing.corridors import floor_corridors, soffit_corridors
    from typehaus.routing.trades import duct as duct_trade

    by_tag: dict[str, list] = {}
    for c in (*floor_corridors(model), *soffit_corridors(model)):
        by_tag.setdefault(c.tag, []).append(c)  # a bay a short ply splits shares a tag
    for tag in corridor_tags:
        for corridor in sorted(by_tag.get(tag, ()), key=lambda c: c.clear_width_m):
            note = duct_trade.bay_occupancy_note(corridor, radius_m)
            if note:
                return note
    return None
