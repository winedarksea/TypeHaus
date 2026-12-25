"""R302.5 garage/dwelling separation and R302.13 floor-assembly protection.

Two of the most-written residential corrections, and neither had a rule. The garage rule in
particular fails in a specific way an inspector sees constantly: the gypsum goes up, and
then a supply register or a door into a bedroom undoes it.

Scope matters as much as the measurement here. A *detached* garage is not a deficiency, it
is a different building — so a garage sharing no separating element with the dwelling gets a
PASS naming that fact, not an UNKNOWN. An UNKNOWN would block this house's permit gate
forever over a garage the code does not reach.
"""

from __future__ import annotations

from typehaus.checks.code.mn_residential._common import _fail, _na, _pass, _unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import SLEEPING_OCCUPANCIES, DuctSystem, Occupancy
from typehaus.quantities import inch
from typehaus.resolve.garage_separation import (
    garage_side_gypsum,
    gypsum_grade,
    lining_walls,
    separating_walls,
)

_MIN_GARAGE_MEMBRANE = inch(0.5)  # R302.6: 1/2" gypsum on the garage side
_MIN_TYPE_X_MEMBRANE = inch(0.625)  # R302.6: 5/8" Type X on the ceiling under a habitable room
_MIN_DOOR_FIRE_RATING = 20  # R302.5.1: a 20-minute rated door assembly
_MIN_CEILING_COVER = 0.95  # of the part under a room: a hatch or a wall line is no gap


def _habitable_above(ctx: CheckContext, garage) -> set[str]:
    """Tags of habitable rooms whose plan footprint sits over this garage on a storey above.

    R302.6 asks 5/8" Type X of the garage's CEILING exactly when this is non-empty: it is
    then the underside of a floor somebody is standing on. The walls stay at 1/2".
    """
    from shapely.geometry import Polygon

    storeys = {s.tag: s.elevation.meters for s in ctx.plan.storeys}
    garage_z = storeys.get(garage.storey)
    if garage_z is None:
        return set()
    footprint = Polygon(garage.clear_face)
    out = set()
    for room in ctx.model.rooms:
        z = storeys.get(room.storey)
        if z is None or z <= garage_z + 1e-6 or len(room.clear_face) < 3:
            continue
        if room.occupancy in (Occupancy.GARAGE.value, Occupancy.UNCONDITIONED.value):
            continue
        if Polygon(room.clear_face).intersection(footprint).area > 1e-6:
            out.add(room.tag)
    return out


def garage_dwelling_doors(ctx: CheckContext) -> dict[str, str]:
    """Door tag -> the garage it opens into, for every door R302.5.1 grades."""
    out: dict[str, str] = {}
    for garage in ctx.model.rooms:
        if garage.occupancy != Occupancy.GARAGE.value or len(garage.clear_face) < 3:
            continue
        walls = {w.tag for w, _ in separating_walls(ctx.model, garage)}
        out.update({o.tag: garage.tag for o in ctx.model.openings
                    if o.is_door and o.host_wall in walls})
    return out


def _hatch_lids(ctx: CheckContext, garage, type_x: bool, cid: str) -> list[Finding]:
    """R302.6: an attic hatch in an attached garage's ceiling keeps the membrane's grade."""
    out: list[Finding] = []
    need = "5/8\" Type X" if type_x else "1/2\" gypsum"
    for record in ctx.model.attic_accesses:
        if record.room_ref != garage.tag:
            continue
        ref = getattr(ctx.plan.by_tag(record.tag), "lid_material_ref", None)
        if ref is None:
            out.append(_unknown(cid, f"{record.tag} in {garage.tag}'s ceiling states no lid "
                                f"material; R302.6 asks its lid carry {need}",
                                (record.tag,), "R302.6"))
            continue
        material = next((m for m in ctx.plan.library.materials if m.tag == ref), None)
        grade = getattr(material, "gypsum_type", None)
        if grade is None or (type_x and grade != "type-x"):
            out.append(_fail(cid, f"{record.tag}'s lid is {ref}; R302.6 asks {need} on the "
                             f"garage side of {garage.tag}'s ceiling",
                             (record.tag, garage.tag), "R302.6"))
        else:
            out.append(_pass(cid, f"{record.tag}'s lid carries {ref} ({grade}), the garage "
                             "ceiling's membrane", "R302.6"))
    return out


def _ceiling_membrane(ctx: CheckContext, garage, overhead: set[str], cid: str) -> list[Finding]:
    """R302.6: 5/8" Type X on the garage ceiling, over the part habitable rooms stand on."""
    from shapely.geometry import Polygon

    from typehaus.resolve.overlay import union_all

    rooms = ", ".join(sorted(overhead))
    above = union_all([Polygon(r.clear_face) for r in ctx.model.rooms if r.tag in overhead])
    under = Polygon(garage.clear_face).intersection(above)
    boards = [(c, Polygon(c.outline)) for c in ctx.model.ceilings
              if c.room_ref == garage.tag and len(c.outline) >= 3]
    boards = [(c, face) for c, face in boards if face.intersection(under).area > 1e-6]
    covered = union_all([face for _, face in boards]).intersection(under).area if boards else 0.0
    out: list[Finding] = []
    if covered < _MIN_CEILING_COVER * under.area:
        out.append(_unknown(cid, f"{garage.tag} stands under {rooms} and no ceiling is modeled "
                            "over all of that part; R302.6 requires 5/8\" Type X there",
                            (garage.tag,), "R302.6"))
    for ceiling, _face in boards:
        type_x = sum(layer.thickness.meters for layer in ceiling.layers
                     if layer.thickness is not None and gypsum_grade(ctx.model, layer) == "type-x")
        carries = f"{ceiling.tag} carries {type_x / .0254:.2f}\" of Type X gypsum under {rooms}"
        if type_x + 1e-9 < _MIN_TYPE_X_MEMBRANE.meters:
            out.append(_fail(cid, f"{carries}; R302.6 requires 5/8\" on {garage.tag}'s ceiling",
                             (ceiling.tag, garage.tag), "R302.6"))
        else:
            out.append(_pass(cid, carries, "R302.6"))
    return out


@check(Tier.CODE, "code.R302_5_garage_separation")
def garage_separation(ctx: CheckContext) -> list[Finding]:
    """R302.5.1 / R302.6 — the garage is separated from the dwelling.

    Four sub-rules, all measured:

    * the separating wall's garage-side lining includes at least 1/2" of gypsum, and the
      ceiling 5/8" Type X wherever habitable space sits over the garage (R302.6);
    * no door opens from the garage into a *sleeping room* — a flat prohibition, and the
      one part of R302.5.1 that needs no fire data at all;
    * the door that does open into the dwelling is solid core or 20-minute rated;
    * no supply or return duct opens into the garage (R302.5.2).

    The two membrane grades and the door rating are read off ``Material.gypsum_type`` and
    ``DoorType.core``/``fire_rating_minutes``. A type that states neither reports UNKNOWN
    rather than being assumed compliant: "we did not ask" and "it is fine" are different
    answers, and the second one is the one that gets built.
    """
    cid, code = "code.R302_5_garage_separation", "R302.5"
    garages = [room for room in ctx.model.rooms
               if room.occupancy == Occupancy.GARAGE.value and len(room.clear_face) >= 3]
    if not garages:
        # Earned only where every room names its use: an unnamed room could be the garage.
        if ctx.model.rooms and all(room.occupancy for room in ctx.model.rooms):
            return [_na(cid, f"no room in this plan is a garage (all {len(ctx.model.rooms)} "
                             "rooms name their occupancy)", (), code)]
        return [_unknown(cid, "no garage modeled, so no separation requirement applies",
                         (), code)]
    # ** ON THE GARAGE'S OWN STOREY, AND THAT IS NOT A SHORTCUT. ** `separating_walls` is a
    # PLAN distance test, so an unstoreyed room list lets it pair a garage-storey wall with a
    # room twelve feet below it. Catlin's detached garage did exactly that the moment a wall
    # was authored on the garage storey reaching south over the house footprint: the report
    # read "W-BW-SCREEN separates RM-GARAGE from RM-B-FURNACE", a basement room, across four
    # feet of outdoor air. R302.6 governs the wall BETWEEN the garage and the dwelling, and
    # that wall bounds both — so both rooms are on its storey by construction. Habitable
    # space ABOVE a garage is a different sub-rule and `_habitable_above` still answers it.
    # A garage on a ``level`` storey of its own (decision 171) pairs with the floor beside
    # it by storey BAND, never across a floor: the basement below stays out.
    doors = [e for e in ctx.plan.all_elements() if e.element_kind == "Door"]
    sleeping = {room.tag for room in ctx.model.rooms
                if room.occupancy in {o.value for o in SLEEPING_OCCUPANCIES}}

    out: list[Finding] = []
    for garage in garages:
        shared = separating_walls(ctx.model, garage)
        if not shared:
            out.append(_pass(cid, f"{garage.tag} shares no wall with a dwelling room — a "
                             "detached garage, which R302.5/R302.6 do not reach", code))
            continue

        # 1. the membrane on the garage side, read off the resolved layers. A wall lined by
        # another (a ``lining`` skin over the house wall's garage face) takes its board.
        by_wall = {wall.tag: garage_side_gypsum(ctx.model, wall, garage) for wall, _ in shared}
        for wall, neighbour in shared:
            gypsum, via = by_wall[wall.tag], wall.tag
            for lining in lining_walls(ctx.model, wall):
                if by_wall.get(lining.tag, 0.0) > gypsum:
                    gypsum, via = by_wall[lining.tag], lining.tag
            if gypsum + 1e-9 < _MIN_GARAGE_MEMBRANE.meters:
                out.append(_fail(cid, f"{wall.tag} separates {garage.tag} from "
                                 f"{neighbour.tag} with {gypsum / .0254:.2f}\" of gypsum on "
                                 "its garage face; R302.6 requires 1/2\"",
                                 (wall.tag, garage.tag), "R302.6"))
            else:
                lined = f" (lined by {via})" if via != wall.tag else ""
                out.append(_pass(cid, f"{wall.tag} carries {gypsum / .0254:.2f}\" gypsum on "
                                 f"its garage face{lined}, separating {garage.tag} from "
                                 f"{neighbour.tag}", "R302.6"))

        # 2. Type X on the ceiling where habitable space sits over the garage.
        overhead = _habitable_above(ctx, garage)
        if overhead:
            out.extend(_ceiling_membrane(ctx, garage, overhead, cid))

        # 3. the door between garage and dwelling: prohibited into a sleeping room, and
        # otherwise 1-3/8" solid core or a 20-minute rated assembly.
        separating_tags = {wall.tag for wall, _ in shared}
        for door in doors:
            opening = next((o for o in ctx.model.openings if o.tag == door.tag), None)
            if opening is None or opening.host_wall not in separating_tags:
                continue
            neighbour = next((room for wall, room in shared
                              if wall.tag == opening.host_wall), None)
            if neighbour is not None and neighbour.tag in sleeping:
                out.append(_fail(cid, f"door {door.tag} opens from {garage.tag} into "
                                 f"sleeping room {neighbour.tag}; R302.5.1 prohibits it "
                                 "outright", (door.tag, garage.tag, neighbour.tag),
                                 "R302.5.1"))
                continue
            door_type = next((t for t in ctx.plan.library.door_types
                              if t.tag == door.type_ref), None)
            if door_type is None:
                out.append(_unknown(cid, f"door {door.tag} separates {garage.tag} from the "
                                    "dwelling but resolves no type", (door.tag,), "R302.5.1"))
                continue
            rating = door_type.fire_rating_minutes
            if rating is not None and rating >= _MIN_DOOR_FIRE_RATING:
                out.append(_pass(cid, f"door {door.tag} into {garage.tag} is "
                                 f"{rating}-minute rated", "R302.5.1"))
            elif door_type.core == "solid":
                # Leaf *thickness* is not modeled, so the 1-3/8" half of R302.5.1 goes
                # unmeasured and the message says so rather than implying it was checked.
                out.append(_pass(cid, f"door {door.tag} into {garage.tag} is solid core "
                                 "(leaf thickness unmodeled)", "R302.5.1"))
            elif door_type.core is None and rating is None:
                out.append(_unknown(cid, f"door {door.tag} separates {garage.tag} from the "
                                    "dwelling but its type states neither a core nor a fire "
                                    "rating", (door.tag,), "R302.5.1"))
            else:
                out.append(_fail(cid, f"door {door.tag} into {garage.tag} is a "
                                 f"{door_type.core or 'unrated'} leaf; R302.5.1 requires "
                                 "1-3/8\" solid wood or steel, or a 20-minute rating",
                                 (door.tag, garage.tag), "R302.5.1"))

        out.extend(_hatch_lids(ctx, garage, bool(overhead), cid))

        # 3. no supply/return duct, and no passive transfer louver, opening into the garage.
        # TRANSFER is in the tuple for the same reason SUPPLY and RETURN are, and with less
        # room for argument: a ducted register at least reaches the garage through sheet
        # metal, where a transfer grille is a bare hole through the very wall R302.5.1 asks
        # for. EXHAUST is left out — pulling garage air out of the garage is what a garage
        # exhaust fan is, and it is not an opening between the garage and the dwelling.
        registers = [r for r in ctx.plan.all_elements()
                     if r.element_kind == "Register" and r.room == garage.tag
                     and r.kind in (DuctSystem.SUPPLY, DuctSystem.RETURN,
                                    DuctSystem.TRANSFER)]
        if registers:
            names = sorted(r.tag for r in registers)
            out.append(_fail(cid, f"{garage.tag} has supply/return/transfer opening(s) "
                             f"{', '.join(names)}; R302.5.2 forbids a duct or air opening "
                             "into a garage", (garage.tag, *names), "R302.5.2"))
        else:
            out.append(_pass(cid, f"no supply, return or transfer opening connects "
                             f"{garage.tag} to the dwelling", "R302.5.2"))
    return out


@check(Tier.CODE, "code.R302_13_floor_protection")
def floor_assembly_protection(ctx: CheckContext) -> list[Finding]:
    """R302.13 — engineered floor framing over a basement needs a membrane below it.

    An I-joist or open-web truss floor burns through far faster than sawn lumber, so the
    code asks for 1/2" gypsum or 5/8" wood structural panel on the underside unless the
    space below is sprinklered or is itself unusable.

    Reports UNKNOWN where no floor system resolves over the below-grade storey — which is
    this house today. Failing it would be asserting a deficiency in an assembly that is not
    modeled, and the whole point of the tri-state is that those are different answers.
    """
    from typehaus.model.floors import FloorSystem, Slab

    cid, code = "code.R302_13_floor_protection", "R302.13"
    from typehaus.checks.code.mn_residential._common import _storey_is_below_grade

    below = [storey for storey in ctx.plan.storeys
             if _storey_is_below_grade(ctx, storey) is True]
    if not below:
        if any(_storey_is_below_grade(ctx, s) is None for s in ctx.plan.storeys):
            return [_unknown(cid, "the site states no average-grade datum, so no storey can "
                             "be classified as a basement", (), code)]
        return [_na(cid, "no below-grade storey, so R302.13 has no floor over a basement to "
                    "protect", (), code)]
    # The floor *over* a basement is the floor system of the storey above it — a
    # FloorSystem belongs to the storey it decks, and carries no storey field of its own, so
    # the storey comes from the resolved floor.
    # ** THE STOREY ABOVE IS WITHIN THE SAME BUILDING. ** A flat sort over every storey on
    # the site answers "what is the next plane up", which is not the question: the floor over
    # the house's basement is the house's main deck, and a garage level one foot under it is
    # not a floor over anything of the house's. On catlin the flat sort really did pick
    # `garage` over `basement` and report `SL-G-FLOOR` — the detached garage's slab, four feet
    # of outdoor air away — as "the floor over the basement", which this function's own
    # comment below says should be `SL-M-DECK`. It passed, for the wrong subject.
    #
    # Scoping to the building is also what keeps the verdict stable as storeys are minted: the
    # court, the garage foundation and the yard all have a level at the basement datum, and in
    # a flat sort each of them would nominate a "storey above" from whichever building
    # happened to sort next.
    above_tags = set()
    for storey in below:
        building = ctx.plan.building_of(storey.tag)
        # A datum drawn with another floor (``Storey.level``: an attached garage's frost-wall
        # top) is not the floor over the basement.
        higher = sorted(
            (s for s in ctx.plan.storeys_of(building)
             if s.elevation.meters > storey.elevation.meters and not s.level),
            key=lambda s: s.elevation.meters)
        if higher:
            above_tags.add(higher[0].tag)
    floor_storeys = {floor.tag: floor.storey for floor in ctx.model.floors}
    systems = [fs for fs in ctx.plan.all_elements()
               if isinstance(fs, FloorSystem) and fs.service == "floor"]
    over = [fs for fs in systems if floor_storeys.get(fs.tag) in above_tags]
    if not over:
        # A concrete deck is a floor over the basement too, and R302.13's subject is the
        # "floor framing member" a membrane is fastened to. There is none in a 9" cast slab,
        # and nothing in it burns — so a slab decking the storey above answers the rule
        # rather than leaving it unevaluated. This was the whole of the Catlin UNKNOWN: the
        # main floor is SL-M-DECK, not a joist system, and looking only for FloorSystem
        # reported an unmodeled assembly for a floor that is modeled and exempt.
        decks = [slab for tag in sorted(above_tags)
                 for slab in ctx.plan.storey_elements(tag) if isinstance(slab, Slab)]
        if decks:
            return [_pass(cid, f"the floor over {', '.join(sorted(s.tag for s in below))} is "
                          f"cast concrete ({', '.join(sorted(d.tag for d in decks))}) — "
                          "R302.13 protects floor framing members, of which a slab has none",
                          code)]
        return [_unknown(cid, f"no floor system resolves over below-grade storey(s) "
                         f"{', '.join(sorted(s.tag for s in below))}, so the assembly "
                         "R302.13 protects is not modeled",
                         tuple(sorted(s.tag for s in below)), code)]
    out: list[Finding] = []
    for fs in over:
        member = str(getattr(fs.joists, "member", "") or "").lower()
        engineered = any(hint in member for hint in ("i-joist", "ijoist", "tji", "truss",
                                                     "open-web", "lvl"))
        if not engineered:
            out.append(_pass(cid, f"{fs.tag} frames with {member or 'sawn lumber'} — "
                             "R302.13 applies to engineered floor framing", code))
            continue
        ceiling = getattr(fs, "ceiling_below", None)
        if not ceiling:
            out.append(_fail(cid, f"{fs.tag} uses engineered framing ({member}) over a "
                             "basement with no ceiling membrane below; R302.13 requires "
                             "1/2\" gypsum or 5/8\" wood structural panel",
                             (fs.tag,), code))
        else:
            out.append(_pass(cid, f"{fs.tag} carries a ceiling membrane below its "
                             f"{member} framing", code))
    return out
