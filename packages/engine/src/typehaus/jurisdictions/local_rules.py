"""What a place's own books add to the model codes, as a rule reads or cites it."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LocateRule:
    """The place's one-call law: when a locate ticket may be dug on, and for how long."""

    name: str
    #: The law, and the section of it that sets the times.
    law: str
    statute: str
    #: Notice before digging, weekends and legal holidays left out.
    arming_hours: int
    #: The ticket's life in calendar days, and with a written refresh agreement.
    ticket_days: int
    refresh_days: int
    #: How far a line may stand to either side of its mark.
    tolerance_ft: float


@dataclass(frozen=True)
class LocalRules:
    """Where the place's own book rules on each subject; ``""`` where it states nothing, and
    then nothing here cites it."""

    #: A CO alarm by every sleeping room, whatever the house burns.
    co_alarm: str = ""
    #: How high a ventilation intake stands above grade.
    intake_height: str = ""
    #: Waterproofing in place of IRC R406's dampproofing.
    waterproofing: str = ""
    #: The floor's tie to the top of a concrete wall, by its own Table R404.1(1).
    wall_top: str = ""
    #: A horizontal wet vent takes its size over its whole length.
    wet_vent: str = ""
    #: Passive radon control in every new house.
    radon: str = ""
    #: The mechanical code's local chapter.
    mechanical: str = ""
    #: The authority states its inspection notice times at permit issue.
    notice_times: str = ""
