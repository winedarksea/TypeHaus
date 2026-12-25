"""S-100's sill anchor schedule: how the wood above is fastened to the concrete below."""

from __future__ import annotations

from typing import Any

from typehaus.emit.draw.braced_wall_portal_bolts import house_bolt_items
from typehaus.emit.draw.foundation_marks import foundation_marks, mark_list
from typehaus.emit.draw.open_items import cited
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.typography import inches_16th_m, made_ft_in_m
from typehaus.joints.sill_ends import PlateAnchors, plate_anchors
from typehaus.quantities import FT_PER_M, M_PER_IN
from typehaus.resolve.foundation_walls import foundation_walls
from typehaus.resolve.model import ResolvedModel


def anchorage_schedule(model: ResolvedModel) -> ScheduleTable:
    """Each anchor by what it sits on: part, pitch, end distance, count and marks.

    Authored cast-in bolts when the house has them; otherwise the anchors
    ``takeoff/anchors`` derives along the sill-plate returns.
    """
    return ScheduleTable(
        title="SILL ANCHOR SCHEDULE",
        columns=("CAST INTO", "ANCHOR", "MAX SPACING", "FROM PLATE ENDS", "QTY"),
        rows=tuple(_anchor_bolt_rows(model) or _mudsill_anchor_schedule_rows(model)),
        notes=(_least_note(model), *_end_notes(model),
               *(f"Portal frame panels also need anchor bolts{cited(item.key)}."
                 for item in house_bolt_items(model))),
    )


def _least_note(model: ResolvedModel) -> str:
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as config
    from typehaus.joints.sill_spots import LEAST_TWO_ANCHOR_M, joined_pieces
    from typehaus.joints.sills import anchored_sill_returns

    note = "At least 2 anchors in every plate (IRC R403.1.6)"
    if joined_pieces(model, anchored_sill_returns(model, config.sill_plate_takeoff_category)):
        note += (f". Do not cut a plate piece under {made_ft_in_m(LEAST_TWO_ANCHOR_M)} long: run "
                 "the plate beside it on over it as one board")
    return note + "."


def _plates(model: ResolvedModel) -> list[PlateAnchors]:
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as config

    return plate_anchors(model, config.sill_plate_anchors, config.sill_plate_takeoff_category)


def _end_notes(model: ResolvedModel) -> list[str]:
    from typehaus.joints.sill_spots import LEAST_END_M, MOST_END_M

    if _anchor_bolt_rows(model) or not _plates(model):
        return []
    return [f"From plate ends: as drawn, from each end of every plate piece. Keep an end anchor "
            f"{inches_16th_m(LEAST_END_M)} to {inches_16th_m(MOST_END_M)} from the end (IRC "
            "R403.1.6: at most 12\", at least 7 bolt diameters)."]


def _end_text(plates: list[PlateAnchors]) -> str:
    """The end anchors' distances as laid: one figure, or the least to the most."""
    ends = [round(end / M_PER_IN * 8.0) / 8.0 for p in plates if not p.single for end in p.ends_m]
    if not ends:
        return "Middle of the plate"
    least, most = (made_ft_in_m(v * M_PER_IN) for v in (min(ends), max(ends)))
    return least if least == most else f"{least} to {most}"


def _part_text(part: str, plan) -> str:
    from typehaus.hardware.catalog import hardware_by_model

    item = hardware_by_model(part, plan)
    return f"{item.manufacturer} {part}, {item.name}" if item is not None else part


def _anchor_bolt_rows(model: ResolvedModel) -> list[tuple[str, ...]]:
    """Authored cast-in bolts by product. ``Connector`` holds no diameter or embedment.

    A bolt that fastens a deck LEDGER (``Beam.ledger_on``) or a stair's is not sill
    anchorage and is left out: ``structural.deck_ledger`` / ``stair_stringer`` own it. One let in
    would also displace every derived mudsill anchor below. A hold-down's anchor (an SSTB
    under an HTT) is the hold-down's, not the plate's, and is left out for the same reason.
    """
    from typehaus.hardware.catalog import ROLE_HOLDOWN_ANCHOR_BOLT, hardware_by_model
    from typehaus.model.enums import ConnectorKind
    from typehaus.model.spatial import Stair
    from typehaus.model.structure import is_ledger

    bolts = [e for e in model.plan.all_elements()
             if e.element_kind == "Connector"
             and getattr(e, "kind", None) is ConnectorKind.ANCHOR_BOLT
             and getattr(hardware_by_model(str(getattr(e, "size", "") or ""), model.plan), "role",
                         None) != ROLE_HOLDOWN_ANCHOR_BOLT
             and not any(is_ledger(host) or isinstance(host, Stair)
                         for host in map(model.plan.by_tag, getattr(e, "connects", ())))]
    grouped: dict[str, list[Any]] = {}
    for bolt in sorted(bolts, key=lambda e: e.tag):
        grouped.setdefault(str(getattr(bolt, "size", "") or ""), []).append(bolt)
    rows: list[tuple[str, ...]] = []
    marks = foundation_marks(model).concrete
    for size, items in sorted(grouped.items()):
        hosts = {marks[tag] for bolt in items for tag in getattr(bolt, "connects", ())
                 if tag in marks}
        rows.append((mark_list(hosts) or "Concrete", _part_text(size, model.plan) if size else "—",
                     "As placed on plan", "As placed on plan", str(len(items))))
    return rows


def _mudsill_anchor_schedule_rows(model: ResolvedModel) -> list[tuple[str, ...]]:
    """Strap anchors along the sill plates, each counted under the concrete it is cast in, so
    the table, the drawing and the take-off are one count."""
    from typehaus.hardware.catalog import hardware_for_role
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.sills import mudsill_anchor_stations

    config = DEFAULT_HARDWARE_TAKEOFF_CONFIG
    rules = config.sill_plate_anchors
    foundation_tags = {wall.tag for wall in foundation_walls(model)}
    solid_tags = {solid.tag for solid in model.solids}

    def place(pour: str) -> str:
        return ("Top of wall" if pour in foundation_tags
                else "Slab" if pour in solid_tags else "Concrete")

    grouped: dict[tuple[str, str, str], list[str]] = {}
    for spot in mudsill_anchor_stations(model, rules, config.sill_plate_takeoff_category):
        grouped.setdefault((spot.storey, place(spot.pour_tag),
                            hardware_for_role(spot.role, plan=model.plan).model),
                           []).append(spot.pour_tag)
    plates: dict[tuple[str, str, str], list[PlateAnchors]] = {}
    for plate in _plates(model):
        part = hardware_for_role(plate.role, plan=model.plan).model
        plates.setdefault((plate.storey, place(plate.pour_tag), part), []).append(plate)
    marks = foundation_marks(model).concrete
    pitch = f"{made_ft_in_m(rules.mudsill_anchor_pitch_ft / FT_PER_M)} O.C."
    return [(f"{where} {mark_list({marks[tag] for tag in pours if tag in marks})}".strip(),
             _part_text(part, model.plan), pitch, _end_text(plates.get((storey, where, part), [])),
             str(len(pours)))
            for (storey, where, part), pours in sorted(grouped.items())]
