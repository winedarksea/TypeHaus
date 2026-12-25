"""R314 smoke alarms and R315 carbon monoxide alarms.

Split out of ``rules.py``. Between them the two rules here covered sleeping storeys and the
garage; R314.3's actual requirement — an alarm on *each* storey of the dwelling, basements
included — had no rule at all, which is why a basement with zero alarms passed the gate.
"""

from __future__ import annotations

from typehaus.checks.code.residential._common import (
    _fail,
    _na,
    _pass,
    _unknown,
    no_such_room,
)
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import (
    SLEEPING_OCCUPANCIES,
    AlarmKind,
    EquipmentKind,
    Occupancy,
    Service,
)
from typehaus.model.fixture_class import GAS_OR_ELECTRIC
from typehaus.model.placeable_symbols.symbol_classes import fixture_class
from typehaus.quantities import ft
from typehaus.resolve.garage_separation import storeys_beside
from typehaus.resolve.model import ResolvedRoom

_SMOKE_KINDS = (AlarmKind.SMOKE, AlarmKind.COMBO)
_CO_KINDS = (AlarmKind.CO, AlarmKind.COMBO)
_FUEL_EQUIPMENT = frozenset({EquipmentKind.FURNACE, EquipmentKind.WATER_HEATER})
# Storeys made only of these need no smoke alarm of their own: a detached garage is not a
# storey of the dwelling, and R314.3 counts dwelling storeys.
_NON_DWELLING_OCCUPANCIES = frozenset({Occupancy.GARAGE, Occupancy.UNCONDITIONED})


@check(Tier.CODE, "code.R314_R315_alarms")
def smoke_and_co_alarm_placement(ctx: CheckContext) -> list[Finding]:
    """Require a bedroom alarm and one alarm outside sleeping areas on each sleeping storey."""
    out: list[Finding] = []
    for storey in ctx.plan.storeys:
        elements = ctx.plan.storey_elements(storey.tag)
        bedrooms = [element for element in elements
                    if element.element_kind == "Room" and element.occupancy in SLEEPING_OCCUPANCIES]
        if not bedrooms:
            continue
        alarms = [element for element in elements if element.element_kind == "Alarm"]
        for bedroom in bedrooms:
            alarm = next((item for item in alarms if item.room == bedroom.tag
                          and item.kind in _SMOKE_KINDS), None)
            if alarm is None:
                out.append(_fail("code.R314_R315_alarms",
                                 f"bedroom {bedroom.tag} has no smoke alarm", (bedroom.tag,),
                                 "R314.3"))
            else:
                out.append(_pass("code.R314_R315_alarms",
                                 f"{bedroom.tag} has bedroom smoke alarm {alarm.tag}", "R314.3"))
        non_sleeping_rooms = [element for element in elements if element.element_kind == "Room"
                              and element.tag not in {bedroom.tag for bedroom in bedrooms}]
        shared = next((item for item in alarms
                       if item.kind in _SMOKE_KINDS
                       and item.room in {room.tag for room in non_sleeping_rooms}), None)
        if not non_sleeping_rooms:
            out.append(_unknown("code.R314_R315_alarms",
                                f"no modeled area outside sleeping rooms on storey {storey.tag}",
                                tuple(bedroom.tag for bedroom in bedrooms), "R314.3"))
            continue
        if shared is None:
            out.append(_fail("code.R314_R315_alarms",
                             f"storey {storey.tag} has no smoke alarm outside sleeping areas",
                             tuple(bedroom.tag for bedroom in bedrooms), "R314.3"))
        else:
            out.append(_pass("code.R314_R315_alarms",
                             f"{storey.tag} has outside-sleeping smoke alarm {shared.tag}",
                             "R314.3"))
    return out or [no_such_room(ctx, "code.R314_R315_alarms", "for sleeping", "R314.3")]


@check(Tier.CODE, "code.R314_alarm_every_storey")
def alarm_on_every_storey(ctx: CheckContext) -> list[Finding]:
    """R314.3 — a smoke alarm on each storey of the dwelling, basements included.

    ``code.R314_R315_alarms`` walks *sleeping* storeys only: a storey with no bedroom on it
    was never visited, so a finished basement with zero alarms passed the permit gate. That
    is the single most common alarm write-up an inspector makes, and it is exactly the
    storey the fire starts on.

    R314.4's interconnection and primary-power requirement is measured through the one datum
    the model carries for it: an alarm that names no ``circuit`` is not hardwired, and a
    battery-only alarm cannot be interconnected.
    """
    from typehaus.resolve.foundation_storeys import foundation_only_storeys

    cid, code = "code.R314_alarm_every_storey", "R314.3"
    buried = foundation_only_storeys(ctx.model)
    out: list[Finding] = []
    for storey in ctx.plan.storeys:
        elements = ctx.plan.storey_elements(storey.tag)
        rooms = [e for e in elements if e.element_kind == "Room"]
        # R314.3's subject is "each storey of the DWELLING UNIT". Which building a storey
        # belongs to answers that directly, and it is authored — so a level of the detached
        # garage, the sunken-garden court or the heat-pump pads is positive evidence of
        # absence, not a gap. Before the building axis existed this could only be guessed
        # from the rooms on the storey, and a storey with no rooms had to report UNKNOWN:
        # eight of catlin's thirteen levels hold no room at all, and not one of them is a
        # storey of the dwelling.
        #
        # Ordered before the room test on purpose. It is the stronger statement of the two —
        # a declared non-dwelling building outranks whatever rooms happen to be filed on it.
        building = ctx.plan.building(ctx.plan.building_of(storey.tag))
        if building is not None and building.kind != "dwelling":
            out.append(_pass(cid, f"storey {storey.tag} belongs to {building.tag} "
                             f"({building.kind}), not the dwelling unit — R314.3 does not "
                             "reach it", code))
            continue
        if storey.tag in buried:
            out.append(_pass(cid, f"storey {storey.tag} holds only foundation walls and "
                             "footings: no storey of the dwelling, so R314.3 does not reach "
                             "it", code))
            continue
        if not rooms:
            out.append(_unknown(cid, f"storey {storey.tag} resolves no rooms, so whether it "
                                "is a storey of the dwelling cannot be decided",
                                (storey.tag,), code))
            continue
        if all(room.occupancy in _NON_DWELLING_OCCUPANCIES for room in rooms):
            out.append(_pass(cid, f"storey {storey.tag} holds no dwelling space "
                             "(garage/unconditioned only) — R314.3 does not reach it", code))
            continue
        alarms = [e for e in elements
                  if e.element_kind == "Alarm" and e.kind in _SMOKE_KINDS]
        if not alarms:
            out.append(_fail(cid, f"storey {storey.tag} has no smoke alarm; R314.3 requires "
                             "one on each storey of the dwelling including basements",
                             (storey.tag,), code))
            continue
        unpowered = [alarm.tag for alarm in alarms if not alarm.circuit]
        if unpowered:
            out.append(_fail(cid, f"storey {storey.tag}: alarm(s) "
                             f"{', '.join(sorted(unpowered))} name no circuit — R314.4 "
                             "requires primary power from the building wiring, and an "
                             "unwired alarm cannot be interconnected",
                             (storey.tag, *sorted(unpowered)), code))
        else:
            out.append(_pass(cid, f"storey {storey.tag} has {len(alarms)} hardwired smoke "
                             f"alarm(s) ({alarms[0].tag})", code))
    return out


def _fuel_burning(ctx: CheckContext) -> tuple[bool, tuple[str, ...]]:
    """Whether something placed burns fuel, and the furnaces, water heaters, ranges, ovens,
    cooktops and dryers whose fuel nobody states: each of those is made both ways."""
    from typehaus.checks.code.residential.makeup_air import COMBUSTION

    library = ctx.plan.library
    types = {(kind, t.tag): t for kind, rows in (
        ("Equipment", library.equipment_types), ("Appliance", library.appliance_types))
        for t in rows}
    burns, unstated = False, []
    for item in ctx.plan.all_elements():
        if item.element_kind not in ("Equipment", "Appliance"):
            continue
        product = types.get((item.element_kind, item.type_ref))
        fuel = getattr(product, "fuel", None)
        if fuel in COMBUSTION or (fuel is None and Service.GAS in getattr(product, "needs", ())):
            burns = True
        elif fuel is None and (
                item.kind in _FUEL_EQUIPMENT if item.element_kind == "Equipment"
                else product is None or getattr(product, "cooking", False)
                or fixture_class(product) in GAS_OR_ELECTRIC):
            unstated.append(item.tag)
    return burns, tuple(sorted(unstated))


def _rooms_beside_garage(ctx: CheckContext) -> list[ResolvedRoom]:
    """The rooms within reach of a garage. Adjacency is measured between the resolved room
    faces, so a breezeway-connected garage counts the same as a shared-wall one, and by storey
    band: a garage beside the main floor is not adjacent to the basement."""
    from shapely.geometry import Polygon

    garages = [r for r in ctx.model.rooms if r.occupancy == Occupancy.GARAGE.value]
    near = [(Polygon(g.clear_face).buffer(_GARAGE_ADJACENCY.meters), g.storey)
            for g in garages if len(g.clear_face) >= 3]
    return [room for room in ctx.model.rooms
            if room.occupancy != Occupancy.GARAGE.value and len(room.clear_face) >= 3
            and any(zone.intersects(Polygon(room.clear_face))
                    and storeys_beside(ctx.model, storey, room.storey)
                    for zone, storey in near)]


@check(Tier.CODE, "code.R315_co_every_sleeping_area")
def co_alarm_outside_sleeping_areas(ctx: CheckContext) -> list[Finding]:
    """R315.3 — a CO alarm outside each separate sleeping area.

    The IRC triggers R315.2.1 on a fuel-fired appliance or an attached garage
    (``EquipmentType.fuel``). A place may ask for one in every dwelling
    (``LocalRules.co_alarm``), and there an all-electric house is graded, never N/A. Located by
    sleeping area — the immediate vicinity of the bedrooms — not by storey.
    """
    cid, always = "code.R315_co_every_sleeping_area", ctx.profile.rules.co_alarm
    code = f"R315.3; {always}" if always else "R315.3"
    if not always and not _rooms_beside_garage(ctx):
        burns, unstated = _fuel_burning(ctx)
        if not burns and unstated:
            return [_unknown(cid, f"{', '.join(unstated)}: the type states no fuel, so whether "
                                  "R315.2.1 asks for a CO alarm cannot be read", unstated, code)]
        if not burns:
            return [_na(cid, "nothing placed burns fuel and no garage adjoins a room, so "
                             "R315.2.1 asks for no CO alarm", (), code)]
    out: list[Finding] = []
    for storey in ctx.plan.storeys:
        elements = ctx.plan.storey_elements(storey.tag)
        bedrooms = [e for e in elements
                    if e.element_kind == "Room" and e.occupancy in SLEEPING_OCCUPANCIES]
        if not bedrooms:
            continue
        alarms = [e for e in elements if e.element_kind == "Alarm" and e.kind in _CO_KINDS]
        bedroom_tags = {room.tag for room in bedrooms}
        outside = [a for a in alarms if a.room not in bedroom_tags]
        if outside:
            out.append(_pass(cid, f"storey {storey.tag} sleeping area is covered by CO "
                             f"alarm {outside[0].tag}", code))
        elif alarms:
            out.append(_fail(cid, f"storey {storey.tag}: CO alarm(s) "
                             f"{', '.join(sorted(a.tag for a in alarms))} are inside "
                             "bedrooms; R315.3 locates one outside each separate sleeping "
                             "area", (storey.tag, *sorted(bedroom_tags)), code))
        else:
            out.append(_fail(cid, f"storey {storey.tag} has bedrooms "
                             f"({', '.join(sorted(bedroom_tags))}) and no CO alarm outside "
                             "the sleeping area", (storey.tag, *sorted(bedroom_tags)), code))
    return out or [no_such_room(ctx, cid, "for sleeping", code)]


# How close a habitable room has to be to a garage before R315.2.1's garage CO trigger is
# graded. R315.2.1 names an attached garage with an opening into the dwelling; this house's is
# freestanding, 4' north, joined door-to-door by an enclosed breezeway, which is the same
# exposure path, so the rule reaches it. Beyond this band the garage is genuinely detached
# and the rule reports UNKNOWN rather than passing on a technicality.
_GARAGE_ADJACENCY = ft(12)
_GARAGE_CO = "R315.2.1"


@check(Tier.CODE, "code.R315_garage_alarms")
def garage_heat_and_co_alarms(ctx: CheckContext) -> list[Finding]:
    """The dwelling beside a garage wants CO coverage (R315.2.1).

    ``code.R314_R315_alarms`` filters on (SMOKE, COMBO) and only looks at storeys with
    bedrooms on them, so the garage was invisible to it. The garage heat detector this rule
    once demanded under "R315.2.2" (that section is alterations and repairs) is no code line:
    it is the owner's standard, ``advisory.garage_heat_alarm``.
    """
    cid = "code.R315_garage_alarms"
    out: list[Finding] = []
    alarms = [element for element in ctx.plan.all_elements()
              if element.element_kind == "Alarm"]
    garages = [room for room in ctx.model.rooms if room.occupancy == Occupancy.GARAGE.value]
    if not garages:
        return [_no_garage(ctx, cid)]

    # CO coverage on the dwelling side.
    garage_tags = {room.tag for room in garages}
    neighbours = _rooms_beside_garage(ctx)
    if not neighbours:
        out.append(_unknown(cid, "no habitable room within "
                                 f"{_GARAGE_ADJACENCY.feet:g}' of a garage — detached, so the "
                                 "garage-adjacency CO rule does not apply",
                            tuple(sorted(garage_tags)), _GARAGE_CO))
        return out
    covered = [item for item in alarms
               if item.kind in _CO_KINDS
               and item.room in {room.tag for room in neighbours}]
    if not covered:
        out.append(_fail(cid, "no CO alarm in any room adjacent to the garage",
                         tuple(sorted(room.tag for room in neighbours)), _GARAGE_CO))
    else:
        out.append(_pass(cid, f"{len(covered)} CO alarm(s) cover the rooms adjacent to the "
                              f"garage ({covered[0].tag})", _GARAGE_CO))
    return out


def _no_garage(ctx: CheckContext, cid: str) -> Finding:
    """N/A from positive absence: rooms are resolved, none is a GARAGE, and no accessory
    building (which may be a garage drawn without rooms) stands on the site."""
    accessory = sorted(b.tag for b in ctx.plan.buildings() if b.kind == "accessory")
    if not ctx.model.rooms or accessory:
        why = (f"accessory building(s) {', '.join(accessory)} resolve no GARAGE room"
               if accessory else "no rooms resolve, so a garage cannot be ruled out")
        return _unknown(cid, why, tuple(accessory), _GARAGE_CO)
    return _na(cid, f"none of the {len(ctx.model.rooms)} rooms is a GARAGE and no accessory "
                    "building stands on the site, so R315.2.1 has no garage to reach",
               (), _GARAGE_CO)
