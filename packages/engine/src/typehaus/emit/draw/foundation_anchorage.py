"""S-100's sill anchor schedule: how the wood above is fastened to the concrete below."""

from __future__ import annotations

from typing import Any

from typehaus.emit.draw.braced_wall_portal_bolts import house_bolt_items
from typehaus.emit.draw.foundation_marks import foundation_marks, foundation_walls, mark_list
from typehaus.emit.draw.open_items import cited
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_common import M_TO_FT, feet_inches
from typehaus.resolve.model import ResolvedModel


def anchorage_schedule(model: ResolvedModel) -> ScheduleTable:
    """Each anchor by what it sits on: part, pitch, count, and the marks that carry it.

    Authored cast-in bolts when the house has them; otherwise the anchors
    ``takeoff/anchors`` derives along the sill-plate returns.
    """
    return ScheduleTable(
        title="SILL ANCHOR SCHEDULE",
        columns=("CAST INTO", "ANCHOR", "MAX SPACING", "QTY"),
        rows=tuple(_anchor_bolt_rows(model) or _mudsill_anchor_schedule_rows(model)),
        notes=(_least_note(model),
               *(f"Portal frame panels also need anchor bolts{cited(item.key)}."
                 for item in house_bolt_items(model))),
    )


def _least_note(model: ResolvedModel) -> str:
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as config
    from typehaus.joints.sill_spots import LEAST_TWO_ANCHOR_M, one_anchor_pieces
    from typehaus.joints.sills import anchored_sill_returns

    note = "At least 2 anchors in every plate (IRC R403.1.6)"
    if one_anchor_pieces(model, anchored_sill_returns(model, config.sill_plate_takeoff_category)):
        note += f"; 1 at the middle of a plate under {feet_inches(LEAST_TWO_ANCHOR_M)} long"
    return note + "."


def _part_text(part: str) -> str:
    from typehaus.hardware.catalog import hardware_by_model

    item = hardware_by_model(part)
    return f"{item.manufacturer} {part}, {item.name}" if item is not None else part


def _anchor_bolt_rows(model: ResolvedModel) -> list[tuple[str, ...]]:
    """Authored cast-in bolts by product. ``Connector`` holds no diameter or embedment.

    A bolt that fastens a deck LEDGER (``Beam.ledger_on``) is not sill anchorage and is left
    out: it is the deck's attachment, graded by ``structural.deck_ledger``. Letting one in
    would also displace every derived mudsill anchor below. A hold-down's anchor (an SSTB
    under an HTT) is the hold-down's, not the plate's, and is left out for the same reason.
    """
    from typehaus.hardware.catalog import ROLE_HOLDOWN_ANCHOR_BOLT, hardware_by_model
    from typehaus.model.enums import ConnectorKind
    from typehaus.model.structure import is_ledger

    bolts = [e for e in model.plan.all_elements()
             if e.element_kind == "Connector"
             and getattr(e, "kind", None) is ConnectorKind.ANCHOR_BOLT
             and getattr(hardware_by_model(str(getattr(e, "size", "") or "")), "role",
                         None) != ROLE_HOLDOWN_ANCHOR_BOLT
             and not any(is_ledger(model.plan.by_tag(tag))
                         for tag in getattr(e, "connects", ()))]
    grouped: dict[str, list[Any]] = {}
    for bolt in sorted(bolts, key=lambda e: e.tag):
        grouped.setdefault(str(getattr(bolt, "size", "") or ""), []).append(bolt)
    rows: list[tuple[str, ...]] = []
    marks = foundation_marks(model).concrete
    for size, items in sorted(grouped.items()):
        hosts = {marks[tag] for bolt in items for tag in getattr(bolt, "connects", ())
                 if tag in marks}
        rows.append((mark_list(hosts) or "Concrete", _part_text(size) if size else "—",
                     "As placed on plan", str(len(items))))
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
    grouped: dict[tuple[str, str, str], list[str]] = {}
    for spot in mudsill_anchor_stations(model, rules, config.sill_plate_takeoff_category):
        where = ("Top of wall" if spot.pour_tag in foundation_tags
                 else "Slab" if spot.pour_tag in solid_tags else "Concrete")
        grouped.setdefault((spot.storey, where, hardware_for_role(spot.role).model),
                           []).append(spot.pour_tag)
    marks = foundation_marks(model).concrete
    pitch = f"{feet_inches(rules.mudsill_anchor_pitch_ft / M_TO_FT)} O.C."
    return [(f"{where} {mark_list({marks[tag] for tag in pours if tag in marks})}".strip(),
             _part_text(part), pitch, str(len(pours)))
            for (_storey, where, part), pours in sorted(grouped.items())]
