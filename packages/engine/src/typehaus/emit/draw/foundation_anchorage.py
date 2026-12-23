"""S-100's sill anchor schedule: how the wood above is fastened to the concrete below."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any

from typehaus.emit.draw.braced_wall_portal_bolts import house_bolt_items
from typehaus.emit.draw.foundation_marks import foundation_marks, foundation_walls, mark_list
from typehaus.emit.draw.open_items import cited
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_common import M_TO_FT, feet_inches
from typehaus.hardware.config import FT_TO_M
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
        notes=("At least 2 anchors in every plate (IRC R403.1.6).",
               *(f"Portal frame panels also need anchor bolts{cited(item.key)}."
                 for item in house_bolt_items(model))),
    )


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
    """Strap anchors along the sill-plate construction returns.

    The per-run count repeats ``takeoff/anchors.mudsill_anchor_rows``'s rule rather than
    calling it: that function answers for the whole house, this table per condition.
    ``takeoff`` is the authority and the two must agree — asserted in
    ``test_foundation_sheet``.
    """
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.sills import anchored_sill_returns, mudsill_anchor_stations
    from typehaus.takeoff.anchors import mudsill_anchor_rows

    config = DEFAULT_HARDWARE_TAKEOFF_CONFIG
    rules = config.sill_plate_anchors
    returns = anchored_sill_returns(model, config.sill_plate_takeoff_category)
    if not returns:
        return []
    takeoff = mudsill_anchor_rows(model, rules, config.sill_plate_takeoff_category)
    from typehaus.hardware.catalog import hardware_for_role
    from typehaus.joints.sills import sill_anchor_role

    def part_of(ret) -> str:
        return hardware_for_role(sill_anchor_role(ret)).model if takeoff else ""
    foundation_tags = {wall.tag for wall in foundation_walls(model)}
    grouped: dict[tuple[str, str], list[Any]] = {}
    for ret in returns:
        host = ret.element_tags[0] if ret.element_tags else ""
        kind = ("FDN WALL" if host in foundation_tags
                else "SLAB" if host in {solid.tag for solid in model.solids}
                else "CONCRETE")
        grouped.setdefault((ret.storey, kind, part_of(ret)), []).append(ret)
    pitch_m = rules.mudsill_anchor_pitch_ft * FT_TO_M
    counts = {key: sum(max(rules.minimum_anchors_per_run,
                           int(math.floor(ret.length_m / pitch_m + 1e-9)) + 1) for ret in runs)
              for key, runs in grouped.items()}
    # The anchors ``joints/sills`` adds at wall-top block stations are on foundation walls.
    located = Counter((st.storey, hardware_for_role(st.role).model) for st in
                      mudsill_anchor_stations(model, rules, config.sill_plate_takeoff_category))
    for (storey, part), n in located.items():
        if (storey, "FDN WALL", part) in counts:
            counts[(storey, "FDN WALL", part)] += n - sum(
                c for (s, _k, q), c in counts.items() if (s, q) == (storey, part))
    marks = foundation_marks(model).concrete
    pitch = f"{feet_inches(rules.mudsill_anchor_pitch_ft / M_TO_FT)} O.C."
    rows: list[tuple[str, ...]] = []
    for key, runs in sorted(grouped.items()):
        _storey, kind, part = key
        hosts = mark_list({marks[ret.element_tags[0]] for ret in runs
                           if ret.element_tags and ret.element_tags[0] in marks})
        where = {"FDN WALL": "Top of wall", "SLAB": "Slab"}.get(kind, "Concrete")
        rows.append((f"{where} {hosts}".strip(), _part_text(part) if part else "—",
                     pitch, str(counts[key])))
    return rows
