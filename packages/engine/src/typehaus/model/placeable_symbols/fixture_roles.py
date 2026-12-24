"""What a plumbing fixture is to a person using it, by the plan symbol its type is drawn with.

One table for the electrical rules that ask it: 210.52(D)'s lavatory, 210.8(A)'s sink and
bathing place, and the tub-or-shower zones. A new symbol takes one row here.
"""

from __future__ import annotations

from enum import Enum


class FixtureRole(Enum):
    LAVATORY = "lavatory"
    SINK = "sink"  # any sink that is not a lavatory
    TUB = "tub"
    TUB_SHOWER = "tub_shower"
    SHOWER = "shower"
    OTHER = "other"


BATHING_ROLES = frozenset({FixtureRole.TUB, FixtureRole.TUB_SHOWER, FixtureRole.SHOWER})

FIXTURE_ROLES: dict[str, FixtureRole] = {
    **dict.fromkeys(("lavatory", "lavatory-wall-hung", "vanity", "solid-surface-vanity",
                     "sektion-vanity", "sektion-vanity-indy", "drawer-vanity",
                     "drawer-vanity-indy", "door-drawer-vanity", "havback-vanity",
                     "havback-vanity-indy"), FixtureRole.LAVATORY),
    **dict.fromkeys(("kitchen-sink", "kitchen-sink-undermount-single",
                     "kitchen-sink-drop-in-single", "laundry-sink", "sunnersta-sink"),
                    FixtureRole.SINK),
    **dict.fromkeys(("tub", "kohler-underscore-6032", "kohler-underscore-6036"), FixtureRole.TUB),
    "tub-shower": FixtureRole.TUB_SHOWER,
    **dict.fromkeys(("shower", "shower-neo-angle", "swanstone-flex-3636"), FixtureRole.SHOWER),
    # A filler is the tub's trim, not a second tub.
    **dict.fromkeys(("toilet", "toilet-wall-hung", "toto-ap-duofit", "bidet", "urinal",
                     "floor-drain", "hydrant", "woodford-y34ss", "roman-tub-filler",
                     "sauna-heater", "water-heater"), FixtureRole.OTHER),
}


def fixture_role(fixture_type) -> FixtureRole | None:
    """The type's role, or ``None`` where it draws no symbol the table knows."""
    return FIXTURE_ROLES.get(getattr(fixture_type, "plan_symbol", None) or "")
