"""A search's terminals, section and source metadata, as every mode hands them on.

``kind`` is carried because conduit elevations are absolute, unlike pipes and ducts."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.drive.route_ports import PortLead
    from typehaus.routing.waypoints import WayPoint


@dataclass(frozen=True)
class Endpoints:
    """Search terminals, section, permitted contacts, and source metadata."""

    origin: tuple[float, float, float]
    root: tuple[float, float, float]
    radius_m: float
    kind: str  # "pipe" | "duct" | "conduit"
    system: str
    storey: str
    #: Round section, or the pipe's own outside diameter, or a raceway's trade size.
    diameter_m: float = 0.0
    #: Half what a wall cavity must hold — a DWV hub; 0 means ``radius_m``.
    cavity_radius_m: float = 0.0
    #: A bendable tube's minimum bend radius (``trades.pipe.bend_radius_m``); 0 if fitted.
    bend_radius_m: float = 0.0
    #: ``--fixture``: the fixture whose trap arm this drain starts (Phase 4's arm search).
    fixture: str | None = None
    #: Rectangular duct only; both zero for everything round.
    width_m: float = 0.0
    depth_m: float = 0.0
    serves: tuple[str, ...] = ()
    #: Existing runs this proposal may occupy — the one it replaces, the one it ties into.
    touch: frozenset[str] = frozenset()
    #: Whole plan polylines the tie may land ANYWHERE along, rather than at one nominated
    #: vertex. A falling run's carry the line's invert at every point (``drain_line``); empty,
    #: its root is one elevation at one point. A vent has no such constraint — two branch
    #: vents joining a common vent is ordinary IRC P3104 work — and with a single root
    #: vertex the router structurally could not propose the merge even where the two lines
    #: pass within an inch of each other.
    root_paths: tuple[tuple[tuple[float, ...], ...], ...] = ()
    #: True when the tie is the run's ORIGIN rather than its far end — the supply case. The
    #: search runs riser -> trunk because the fixture end is the fixed one; the run is
    #: authored trunk -> riser. Reversing the found polyline is the whole of the difference,
    #: and it is safe to do literally because no gravity profile is involved.
    tie_is_the_goal: bool = False
    #: Extra constructor keywords to echo, e.g. a raceway's ``from_ref``/``to_ref``.
    echo: dict[str, Any] = field(default_factory=dict)
    #: True when a gravity profile applies. Not ``system == "drain"`` at the call site,
    #: because a DuctSystem is also a string and "exhaust" does not fall.
    falls: bool = False
    #: Lines ``--explain`` prints about the terminals themselves — the derived duct size
    #: against the authored one, a terminal snapped to an exact port. Advice, never a
    #: change: an authored size wins, and saying why it is arguable is the whole service.
    advice: tuple[str, ...] = ()
    #: What pasting obliges next — the children to re-route once this run moves.
    after_paste: tuple[str, ...] = ()
    held: tuple[tuple[float, float, float], ...] = ()  #: kept ahead of origin, --hold-upstream
    #: A raceway's authored pull boxes, as 3D points: the re-route keeps those it still passes.
    pull_boxes: tuple[tuple[float, float, float], ...] = ()
    #: An exact, directed equipment port at an end: that end is moved to the lead's stub tip.
    origin_lead: PortLead | None = None
    root_lead: PortLead | None = None
    #: ``--fixture``: the trap's weir where it is not the port — a floor outlet's trap hangs
    #: under the floor (``resolve/mep_trap_arm.under_floor_weir_m``). None: the origin.
    weir_m: float | None = None
    #: A drain search's label budget; 0 is ``GravityProblem``'s own.
    max_labels: int = 0
    #: ``--fixture``: bathroom-group drains the arm may end on as a 908.2 wet vent.
    wet_candidates: tuple[str, ...] = ()
    #: ``--via``: points the route passes, in order from ``origin``, elevations absolute.
    via: tuple[WayPoint, ...] = ()
    #: A duct's way out of its first end and into its last where a register fixes it ("+z").
    headings: tuple[str, str] = ("", "")
    #: Where branches and side grilles (``joined_by``) meet a re-routed duct between its ends.
    pins: tuple[WayPoint, ...] = ()
    joined_by: tuple[str, ...] = ()
    #: The runs that end on a re-routed pipe and where; None for a tee found some other way.
    joins: tuple[tuple[str, tuple[float, float, float] | None], ...] = ()
    #: ``--avoid``, for the lattices built inside a search (a fixture's vent).
    avoid: frozenset[Any] = frozenset()

    @property
    def weir(self) -> float:
        """Where a falling run's profile starts: the trap weir, else the origin."""
        return self.origin[2] if self.weir_m is None else self.weir_m

    @property
    def lowest_tie(self) -> float:
        """The lowest a falling run may arrive: its root, or anywhere along ``root_paths``."""
        return min([self.root[2], *(p[2] for path in self.root_paths for p in path)])
