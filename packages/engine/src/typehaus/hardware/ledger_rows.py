"""A maker's published row for a board fastened flat along a wall (``joints/stair_ledger``)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class LedgerTable:
    """What one station carries: a stud under ``by_ledger``, or an anchor under the
    ``spacing_in`` x ``line_lb_per_ft`` pair a concrete letter states."""

    source: str
    #: ``{ledger nominal: (screws per stud, lb per stud)}``, C_D 1.0, S-P-F/HF.
    by_ledger: dict = field(default_factory=dict)
    #: Board face to stud face: the gypsum or OSB the row allows between them.
    max_gap_in: float = 0.0
    #: Board end distance for the full value, and for half of it; nearer takes no fastener.
    end_full_in: float = 6.0
    end_half_in: float = 2.0
    #: Concrete: widest spacing, the line load it is published at, and end distances.
    spacing_in: float | None = None
    line_lb_per_ft: float | None = None
    end_min_in: float = 4.0
    end_max_in: float = 8.0
    min_wall_in: float | None = None
    min_ledger_depth_in: float = 7.25
