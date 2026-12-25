"""What a lateral pass hands on: one column base's demand, and one roof frame's shared load.

``deck_moment`` and ``roof_moment`` build them; ``pier_basis``, ``torsion``, ``lateral_system`` and
its collectors read them."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from typehaus.engineering.diaphragm_basis import Distribution


@dataclass(frozen=True)
class BaseCase:
    """What one fixed-base column's base has to resist, from a deck or from a roof (ASD)."""

    wind_lb_ft: float
    guard_lb_ft: float
    basis: str
    #: ``(shear lb, arm above the column base ft)`` the larger moment was built from. A moment
    #: alone cannot answer IBC 1807.3.2.1, which takes a FORCE and the height it acts at, and
    #: ``P x h`` has infinitely many factorisations: this is the demand's own.
    shear: tuple[float, float] | None = None
    #: The same pair for every wind on this column, a deck's and a roof's. A buried shaft
    #: comes off the arm, so the pair with the smaller moment may need the deeper embedment.
    wind_shears: tuple[tuple[float, float], ...] = ()
    #: The plan axis the governing moment acts ALONG, so ``column_base`` grades a rectangular
    #: pad on the dimension that resists it; ``None`` takes its least one.
    axis: str | None = None
    #: The plan axis the wind moment above was built on, a deck's or a roof's.
    wind_axis: str | None = None
    #: How many cast columns that wind was divided among in full; ``None`` where other lines
    #: share it or the case states no count.
    shear_takers: int | None = None
    #: ``pier_basis._Pier`` fields: the base demand on each axis, and a deck's wind by band.
    parts: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class FrameCase:
    """What a roof's lateral system was asked to carry on one axis, and how it was shared.

    ``pier_basis`` asks for the base moments; the diaphragm and the panels it shared the load
    with are ``engineering/lateral_system.py``'s question.
    """

    roof_tag: str
    axis: str
    #: Shear delivered AT the diaphragm — the roof and headers, plus the head reactions of
    #: every column whose drag the diaphragm now props.
    diaphragm_shear_lb: float
    span_ft: float
    depth_ft: float
    #: The split used for the COLUMNS' own demands: gross column sections, which is the end
    #: of ACI 318-19 §6.6.3.1.1's band that hands them the most shear.
    columns_governing: Distribution
    #: The split used for the PANELS' demands: cracked columns, which sheds shear onto them.
    panels_governing: Distribution
    panel_tags: tuple[str, ...]
    column_tags: tuple[str, ...]
    #: The shear the ROOF and its headers deliver, before the columns' propped heads join it.
    top_shear_lb: float = 0.0
    #: ``column tag -> head reaction the propped shaft hands the deck``, lb. Torsion needs
    #: WHERE the deck's load is applied, and a prop is applied at its own column's station.
    head_reactions: dict[str, float] = field(default_factory=dict)
    #: ``column tag -> lb`` at the roof plane: the rigidity share PLUS the torsional increment
    #: (``torsion.column_forces_lb``). ``k/Σk`` alone is not in moment equilibrium, so this,
    #: not ``columns_governing.shares``, is what every column reader grades.
    column_forces_lb: dict[str, float] = field(default_factory=dict)
    #: Receiving walls of a neighbouring structure stationed as lines of THIS deck — the
    #: ones on its boundary that its ``delivers_to`` names (``lateral_lines.receiving_lines``).
    receiving_tags: tuple[str, ...] = ()
