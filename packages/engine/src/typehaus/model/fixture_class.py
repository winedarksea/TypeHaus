"""What a fixture or an appliance IS to the codes and the bill, apart from how it is drawn.

``FixtureType.fixture_class`` / ``ApplianceType.fixture_class`` state it; a type that states
nothing takes the class of the symbol it draws
(``model/placeable_symbols/symbol_classes.fixture_class``). Rules read the class, never
``plan_symbol``.
"""

from __future__ import annotations

from enum import Enum


class FixtureClass(Enum):
    WATER_CLOSET = "water_closet"
    BIDET = "bidet"
    URINAL = "urinal"
    LAVATORY = "lavatory"
    BATHTUB = "bathtub"
    TUB_SHOWER = "tub_shower"
    SHOWER = "shower"
    KITCHEN_SINK = "kitchen_sink"
    BAR_SINK = "bar_sink"
    LAUNDRY_SINK = "laundry_sink"
    FLOOR_DRAIN = "floor_drain"
    HOSE_BIBB = "hose_bibb"  # a wall hydrant too
    YARD_HYDRANT = "yard_hydrant"
    TUB_FILLER = "tub_filler"  # trim: its bath carries the load
    CLOTHES_WASHER = "clothes_washer"
    CLOTHES_DRYER = "clothes_dryer"
    LAUNDRY_TOWER = "laundry_tower"  # one body, a washer with a dryer over it
    DISHWASHER = "dishwasher"
    RANGE = "range"
    WALL_OVEN = "wall_oven"
    COOKTOP = "cooktop"
    MICROWAVE = "microwave"
    REFRIGERATOR = "refrigerator"
    RANGE_HOOD = "range_hood"
    GARAGE_DOOR_OPENER = "garage_door_opener"


SHOWERS = frozenset({FixtureClass.SHOWER, FixtureClass.TUB_SHOWER})
BATHING = SHOWERS | {FixtureClass.BATHTUB}
#: Any sink that is not a lavatory.
SINKS = frozenset({FixtureClass.KITCHEN_SINK, FixtureClass.BAR_SINK, FixtureClass.LAUNDRY_SINK})
HYDRANTS = frozenset({FixtureClass.HOSE_BIBB, FixtureClass.YARD_HYDRANT})
DRYERS = frozenset({FixtureClass.CLOTHES_DRYER, FixtureClass.LAUNDRY_TOWER})
WASHERS = frozenset({FixtureClass.CLOTHES_WASHER, FixtureClass.LAUNDRY_TOWER})
LAUNDRY_MACHINES = DRYERS | WASHERS
#: Appliances made in gas and in electric versions: the class alone does not say which.
GAS_OR_ELECTRIC = DRYERS | {FixtureClass.RANGE, FixtureClass.WALL_OVEN, FixtureClass.COOKTOP}
