"""The class each drawing symbol stands for: the default where a type states none.

The one table. A house's own tub or vanity states ``fixture_class`` and needs no row here.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from typehaus.model.fixture_class import FixtureClass

SYMBOL_CLASSES: dict[str, FixtureClass] = {
    **dict.fromkeys(("toilet", "toilet-wall-hung", "toto-ap-duofit"),
                    FixtureClass.WATER_CLOSET),
    **dict.fromkeys(("lavatory", "lavatory-wall-hung", "vanity", "solid-surface-vanity",
                     "sektion-vanity", "sektion-vanity-indy", "drawer-vanity",
                     "drawer-vanity-indy", "door-drawer-vanity", "havback-vanity",
                     "havback-vanity-indy"), FixtureClass.LAVATORY),
    **dict.fromkeys(("tub", "kohler-underscore-6032", "kohler-underscore-6036"),
                    FixtureClass.BATHTUB),
    "tub-shower": FixtureClass.TUB_SHOWER,
    # A neo-angle pan's cut corner is a plan outline, not a drainage fact.
    **dict.fromkeys(("shower", "shower-neo-angle", "swanstone-flex-3636"),
                    FixtureClass.SHOWER),
    **dict.fromkeys(("kitchen-sink", "kitchen-sink-undermount-single",
                     "kitchen-sink-drop-in-single"), FixtureClass.KITCHEN_SINK),
    "sunnersta-sink": FixtureClass.BAR_SINK,
    "laundry-sink": FixtureClass.LAUNDRY_SINK,
    "floor-drain": FixtureClass.FLOOR_DRAIN,
    "hydrant": FixtureClass.HOSE_BIBB,
    "woodford-y34ss": FixtureClass.YARD_HYDRANT,
    "roman-tub-filler": FixtureClass.TUB_FILLER,
    "washer": FixtureClass.CLOTHES_WASHER,
    "dryer": FixtureClass.CLOTHES_DRYER,
    "washer-dryer-stacked": FixtureClass.LAUNDRY_TOWER,
    **dict.fromkeys(("dishwasher", "dishwasher-bar-handle"), FixtureClass.DISHWASHER),
    **dict.fromkeys(("range", "front-control-range"), FixtureClass.RANGE),
    **dict.fromkeys(("microwave", "countertop-microwave"), FixtureClass.MICROWAVE),
    **dict.fromkeys(("refrigerator", "top-freezer-refrigerator"), FixtureClass.REFRIGERATOR),
    **dict.fromkeys(("hood", "under-cabinet-hood", "broan-bwp1304ss-recirculating"),
                    FixtureClass.RANGE_HOOD),
    "liftmaster-87504-267-7ft": FixtureClass.GARAGE_DOOR_OPENER,
}


def fixture_class(product: Any) -> FixtureClass | None:
    """What this type is: as it states, else as its plan (then its 3D) symbol is classed.

    ``None`` where neither says, which a rule reports as UNKNOWN."""
    stated = getattr(product, "fixture_class", None)
    if stated is not None:
        return stated
    representation = getattr(product, "model_representation", None)
    return (SYMBOL_CLASSES.get(getattr(product, "plan_symbol", None) or "")
            or SYMBOL_CLASSES.get(getattr(representation, "symbol", None) or ""))


def types_classed(library: Any, classes: Iterable[FixtureClass]) -> frozenset[str]:
    """Tags of the fixture and appliance types that are one of ``classes``."""
    return frozenset(t.tag for t in (*library.fixture_types, *library.appliance_types)
                     if fixture_class(t) in classes)


def classes_by_tag(plan: Any) -> dict[str, FixtureClass | None]:
    """Every placed fixture's and appliance's class, by its own tag."""
    types = {t.tag: fixture_class(t)
             for t in (*plan.library.fixture_types, *plan.library.appliance_types)}
    return {e.tag: types.get(e.type_ref) for e in plan.all_elements()
            if e.element_kind in ("Fixture", "Appliance")}
