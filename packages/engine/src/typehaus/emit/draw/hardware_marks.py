"""One mark per structural connector for the whole set: S-602 schedules them, the framing plans
point at them. The letters say the family, so a mark reads without the schedule."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from typehaus.emit.draw.model_memo import memo
from typehaus.hardware import roles

if TYPE_CHECKING:
    from typehaus.joints.model import Joint
    from typehaus.resolve.model import ResolvedModel

HANGER, BASE, ANCHOR, TIE, FASTENER = "HG", "BC", "AN", "TS", "FS"
FAMILIES = ((HANGER, "HANGERS"), (BASE, "POST BASES, CAPS AND BEAM SEATS"),
            (ANCHOR, "ANCHORS AND HOLD-DOWNS IN CONCRETE"), (TIE, "TIES AND STRAPS"),
            (FASTENER, "SCREWS, NAILS AND BOLTS"))

_BASES = frozenset({roles.ROLE_POST_BASE, roles.ROLE_POST_CAP, roles.ROLE_BEARING_STANDOFF,
                    roles.ROLE_BEAM_HOLD_DOWN})
_ANCHORS = frozenset({roles.ROLE_MUDSILL_ANCHOR, roles.ROLE_SILL_ANCHOR_BOLT,
                      roles.ROLE_HOLDOWN_ANCHOR_BOLT, roles.ROLE_LEDGER_ANCHOR,
                      roles.ROLE_POST_BASE_ANCHOR, roles.ROLE_SLAB_PLATE_PIN,
                      roles.ROLE_EMBEDDED_STRAP_HOLDOWN, roles.ROLE_ANCHOR_ROD_HOLDOWN,
                      roles.ROLE_EMBEDDED_BEAM_ANCHOR})
_FASTENER = re.compile(r"(screw|nail|bolt|lag|rod|pin)$")

#: Take-off scopes that hold no part of the frame together, and where the set shows them.
NOT_STRUCTURAL: tuple[tuple[re.Pattern[str], str], ...] = tuple(
    (re.compile(pattern), what) for pattern, what in (
        (r"panel (field|sidelap)|concealed panel screws|trim fasteners", "cladding and trim"),
        (r"^door hardware|pocket door|doorway transition", "doors"),
        (r"carried-mount|snow-retention", "roof accessories"),
        (r"window", "windows")))
_NOT_STRUCTURAL_ROLES = frozenset({
    roles.ROLE_EQUIPMENT_PAD_ANCHOR, roles.ROLE_DECK_EQUIPMENT_ANCHOR,
    roles.ROLE_THROUGH_PANEL_PIPE_STRAP, roles.ROLE_PIPE_CLAMP, roles.ROLE_PV_SEAM_CLAMP,
    roles.ROLE_STANDING_SEAM_CLAMP, roles.ROLE_SNAP_LOCK_SEAM_CLAMP,
    roles.ROLE_NAIL_STRIP_SEAM_CLAMP, roles.ROLE_NAIL_STRIP_MINI_SEAM_CLAMP})


@dataclass
class HardwareItem:
    """One product, however many take-off lines call for it."""

    part: str
    name: str
    manufacturer: str
    unit: str
    family: str
    mark: str = ""
    count: int = 0
    rows: list[dict] = field(default_factory=list)

    @property
    def sizes(self) -> list[str]:
        return sorted({str(row["size"]) for row in self.rows if row["size"]})


def is_structural(row: Mapping) -> bool:
    return (row["role"] not in _NOT_STRUCTURAL_ROLES and not str(row["part_number"] or "").
            startswith("SS316-BOLT") and not any(pattern.search(row["scope"])
                                                 for pattern, _what in NOT_STRUCTURAL))


def _family(row: Mapping) -> str:
    role = row["role"] or ""
    if role in _ANCHORS:
        return ANCHOR
    if role in _BASES:
        return BASE
    if role.endswith("_hanger") or role == roles.ROLE_STAIR_STRINGER_CONNECTOR:
        return HANGER
    if role:
        return FASTENER if _FASTENER.search(role) else TIE
    return FASTENER if re.search(r"screw$|nail$", row["description"]) else TIE


#: A catalog name's words about one use of the part ("..., rafter to rafter over the ridge").
_USE = re.compile(r"\b(to|over|into|through)\b|blocking end")


def _name(part: str, description: str) -> str:
    """What the part is, without its number and without where one house uses it."""
    words = description.removeprefix(part).strip(" ,")
    head, *rest = words.split(", ")
    kept = [head, *(w for w in rest if re.search(r"\d", w) or not _USE.search(w))]
    name = re.sub(r" \([^)]*:[^)]*\)", "", ", ".join(kept))
    return name[:1].upper() + name[1:]


def _natural(text: str) -> list:
    return [(0, int(t), "") if t.isdigit() else (1, 0, t) for t in re.findall(r"\d+|\D+", text)]


def hardware_items(model: ResolvedModel) -> list[HardwareItem]:
    """Every structural product, marked, in schedule order."""
    return memo(model, "hardware_items", lambda: _items(model))


def drawn_joints(model: ResolvedModel) -> list[Joint]:
    """``derived_joints``, once a model: for drawing only, which never mutates it."""
    from typehaus.joints.derive import derived_joints

    return list(memo(model, "derived_joints", lambda: derived_joints(model)))


def _items(model: ResolvedModel) -> list[HardwareItem]:
    from typehaus.takeoff import hardware_takeoff

    found: dict[str, HardwareItem] = {}
    for row in hardware_takeoff(model):
        if not is_structural(row):
            continue
        part = str(row["part_number"] or row["description"])
        item = found.setdefault(part, HardwareItem(
            part, "", row["manufacturer"] or "", row["unit"], _family(row)))
        if not item.name or row["manufacturer"] and not item.manufacturer:
            item.name = _name(part, row["description"])
            item.manufacturer = row["manufacturer"] or ""
        item.count += int(row["count"] or 0)
        item.rows.append(row)
    out = []
    for family, _title in FAMILIES:
        mine = sorted((i for i in found.values() if i.family == family),
                      key=lambda i: _natural(i.part))
        for number, item in enumerate(mine, 1):
            item.mark = f"{family}{number}"
        out += mine
    return out


def part_marks(items: Iterable[HardwareItem]) -> dict[str, str]:
    """``part number -> mark`` of the connectors a plan can point at."""
    return {item.part: item.mark for item in items if item.family != FASTENER}


def mark_key(mark: str) -> tuple[int, int]:
    """Schedule order: the family, then the number."""
    letters = mark.rstrip("0123456789")
    order = [family for family, _title in FAMILIES]
    return (order.index(letters) if letters in order else len(order),
            int(mark[len(letters):] or 0))
