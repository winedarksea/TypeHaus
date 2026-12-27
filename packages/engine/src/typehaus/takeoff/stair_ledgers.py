"""Fasteners for the stair boards lying along walls (``joints/stair_ledger.py``)."""

from __future__ import annotations

from typehaus.joints.stair_ledger import stair_fastenings
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.hardware_row import hardware_row

_WORDS = {False: ("stair boards on studs", "per stud at every stud each board crosses"),
          True: ("stair boards on concrete",
                 "anchors into the concrete wall, spaced by the maker's row")}


def stair_ledger_rows(model: ResolvedModel) -> list:
    """One row a part and substrate; a board no maker's row covers bills nothing."""
    groups: dict = {}
    for record in stair_fastenings(model):
        if record.problem is None:
            groups.setdefault((record.concrete, record.item.tag), []).append(record)
    rows = []
    for (concrete, _tag), records in sorted(groups.items()):
        scope, how = _WORDS[concrete]
        each = "; ".join(
            f"{r.stair} {r.member.child_key} on {r.host}: "
            + (f"{r.count}" if concrete else f"{r.per_station} x {len(r.stations)} studs")
            for r in records)
        rows.append(hardware_row(
            records[0].item, scope=scope, count=sum(r.count for r in records),
            basis=f"{how} ({each})"))
    return rows
