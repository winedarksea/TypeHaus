"""S-603: what needs an engineer, where it is, what limits it, and that nobody has sealed it.

The set carries a reference to a sealed document and never a seal graphic: drawing a stamp
would be forging one.
"""

from __future__ import annotations

import re
from typing import Any

from typehaus.emit.draw.braced_wall_marks import shear_wall_words
from typehaus.emit.draw.element_places import element_places, where_words
from typehaus.emit.draw.issue_status import deferral_words
from typehaus.emit.draw.roof_framing_level import roof_sheet
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.truss_criteria import ordered_floor_trusses
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import roof_name
from typehaus.jurisdictions.plain_words import LATERAL
from typehaus.resolve.model import ResolvedModel

SUPPLIER_KIND = "rafter"
#: Each kind of calculation in the words of the part it is about.
_KINDS = {
    "base_rotation": "Column fixed at its base: stiffness and sway",
    "column_base": "Column bolted to its footing",
    "column_head_joint": "Connection at the head of a concrete column",
    "column_support": "Columns standing on a foundation wall",
    "deck_post": "Concrete deck column and its footing",
    "deck_tie": "Deck tied to the building beside it",
    "girder_footing": "Footing under a wall that carries a beam",
    "glulam_beam": "Glulam deck beam",
    "lateral_system": LATERAL,
    "post_bearing": "Post bearing on framing",
    SUPPLIER_KIND: "Roof trusses",
    "retaining_system": "Retaining walls acting together: sliding and tipping",
    "retaining_wall": "Retaining wall and its footing",
    "ridge_post": "Post under the ridge",
    "roof_beam": "Roof beam",
    "spread_footing": "Spread footing",
    "steel_post": "Steel post",
    "thermal_break_transfer": "Isolation joint between separate foundations",
    "veneer_beam": "Laminated veneer beam",
    "wood_roof_post": "Treated wood roof post, cap and base",
}
#: Kinds one record of which is about several marked parts at once.
_SEVERAL = frozenset({"retaining_system", "thermal_break_transfer"})
_TAG = re.compile(r"\b([A-Z]{1,3}(?:-[A-Z0-9]+)+):? ?")
_ASIDE = re.compile(r"\s*\([^()]*\)")


def engineering_register_blocks(model: ResolvedModel, house_dir=None,
                                report=None, profile=None) -> list[ScheduleBlock]:
    """One row for each part or group of like parts. ``report`` is a check run for this model,
    where one is in hand."""
    from typehaus.checks import run_from_model
    from typehaus.engineering import load_register

    report = report or run_from_model(model, [], house_dir)
    register = load_register(house_dir)
    cited = {x.engineering_item for x in report.findings if x.engineering_item}
    records = {key: report.engineering[key] for key in sorted({*cited, *report.engineering})}
    places = element_places(model)
    groups: dict[tuple, list[Any]] = {}
    for record in records.values():
        groups.setdefault((record.kind, _where(model, places, [record]), _limits(model, record)[0],
                           _status(register, record)), []).append(record)
    merged: dict[tuple, list[Any]] = {}  # like parts under different marks share a row
    for (kind, _place, limit, status), found in groups.items():
        found.sort(key=lambda r: -(r.ratio or 0.0))
        merged.setdefault((kind, limit, f"{found[0].ratio or 0.0:.2f}", status), []).extend(found)
    order = {kind: number for number, kind in enumerate(_KINDS)}
    rows = []
    for (kind, limit, _ratio, status), found in sorted(
            merged.items(), key=lambda item: (order.get(item[0][0], len(order)), item[0])):
        rows.append((str(len(rows) + 1), _KINDS.get(kind, kind.replace("_", " ").capitalize()),
                     _where(model, places, found), str(len(found)), limit,
                     *_limits(model, max(found, key=lambda r: r.ratio or 0.0))[1:],
                     _basis(found[0]), status))
    return [ScheduleTable("PARTS THAT NEED AN ENGINEER",
                          ("NO.", "PART", "WHERE", "QTY", "WHAT LIMITS IT", "DEMAND", "CAPACITY",
                           "RATIO", "WORKED TO", "STATUS"), tuple(rows)),
            NoteBlock("SEALED DOCUMENTS ON FILE", _sealed(register), numbered=False),
            NoteBlock("HOW TO READ THIS TABLE", tuple(_notes(
                model, any(r.kind == SUPPLIER_KIND for r in records.values()),
                any(r.governing is not None and r.governing.is_safety_factor
                    for r in records.values()), profile)), numbered=True)]


def _limits(model: ResolvedModel, record) -> tuple[str, str, str, str]:
    governing = record.governing
    if governing is None:
        if record.kind == SUPPLIER_KIND:
            return ("Snow with drift, wind uplift", "—", "—", "—")
        return ("Not worked out", "—", "—", "—")
    name = _plain(model, governing.name)
    unit = f" {governing.unit}" if governing.unit else ""
    if governing.is_safety_factor:
        return (name, f"{governing.demand:g} required", f"{governing.capacity:.2f} found",
                f"{governing.ratio:.2f}")
    if not governing.unit and abs(governing.capacity - 1.0) < 1e-9:
        return (name, "Combined", "1.0", f"{governing.ratio:.2f}")
    return (name, f"{_number(governing.demand)}{unit}", f"{_number(governing.capacity)}{unit}",
            f"{governing.ratio:.2f}")


def _number(value: float) -> str:
    return f"{value:,.0f}" if abs(value) >= 100 else f"{value:.2f}" if abs(value) < 10 \
        else f"{value:.1f}"


def _plain(model: ResolvedModel, text: str) -> str:
    """A calculation's own name for a limit, without an element tag."""
    text = _TAG.sub(lambda m: "" if model.plan.by_tag(m.group(1)) else m.group(0), text)
    text = text.replace("H/2", "half height").strip()
    return text[:1].upper() + text[1:]


def _basis(record) -> str:
    """The first standards a calculation follows; the rest are in the calculations."""
    parts = [p.strip() for p in _ASIDE.sub("", record.basis).split(";") if p.strip()]
    said = "; ".join(parts[:2]).replace("authored ", "")
    said = said[:1].upper() + said[1:]
    return said or ("Supplier's sealed design" if record.kind == SUPPLIER_KIND else "—")


def _where(model: ResolvedModel, places: dict, records: list) -> str:
    keys = [r.key for r in records]
    roofs = {roof.tag for roof in model.roofs}
    if set(keys) <= roofs:
        sheets = dict.fromkeys(roof_sheet(model, k) for k in keys)
        names = " and ".join(roof_name(model, k) if i == 0 else roof_name(model, k).lower()
                             for i, k in enumerate(keys))
        on = ", ".join(s for s in sheets if s)
        walls = shear_wall_words(model, keys) if records[0].kind == "lateral_system" else ""
        return names + (f", {on}" if on else "") + (f"; {walls}" if walls else "")
    if records[0].kind in _SEVERAL:
        keys = [t for r in records for t in (r.key, *r.element_tags)]
    return (where_words(places, keys)
            or where_words(places, [t for r in records for t in r.element_tags]) or "—")


def _status(register, record) -> str:
    """How far along the item is. Never says sealed unless a register entry matches."""
    from typehaus.engineering import Freshness, Status

    state, signoff = register.freshness(record)
    if signoff is not None and state is Freshness.STALE:
        return "Seal out of date: does not cover this design"
    if signoff is not None and state not in (Freshness.UNPINNED, Freshness.UNPINNABLE,
                                             Freshness.UNSEALED):
        return f"Sealed: {signoff.credit()}"
    if record.kind == SUPPLIER_KIND:
        return "Supplier's sealed design not received"
    return {Status.OK: "Calculated by the designer, not sealed",
            Status.OVER: "Over its capacity, not sealed",
            Status.INCOMPLETE: "Calculation not finished, not sealed",
            Status.NO_CALC: "No calculation yet, not sealed"}[record.status]


def _sealed(register) -> tuple[str, ...]:
    if not register.signoffs:
        return ("None. No licensed engineer has signed or sealed any part of this set.",)
    out = []
    for signoff in register.signoffs:
        words = [signoff.credit(), signoff.scope, signoff.document or "", signoff.note or ""]
        out.append(". ".join(w.rstrip(".") for w in words if w) + ".")
    return tuple(out)


def _notes(model: ResolvedModel, trussed: bool, factors: bool, profile) -> list[str]:
    notes = ['"Calculated by the designer" means the numbers were worked out for this set and '
             "the part passes them. It is not an engineer's review and not a seal.",
             "Ratio is demand over capacity. At 1.00 a part is fully used; over 1.00 it fails. "
             "Where QTY is more than one, the numbers are the worst part's."]
    if factors:
        notes.append("Where demand reads as required, the numbers are safety factors and the "
                     "ratio is required over found.")
    notes.append('"Combined" means two forces are checked together; the ratio is their sum.')
    if trussed:
        where = view_index(model).cite("notes.structural")
        kinds = "Roof and floor trusses" if ordered_floor_trusses(model) else "Roof trusses"
        notes.append(f"{kinds} are designed and sealed by the truss supplier's engineer"
                     + (f", to the loads on {where}" if where else "") + ". Sending those "
                     "drawings after the permit needs the building official's approval first"
                     f"{deferral_words(profile)}.")
    notes.append("The calculation package, a separate document, holds each part's full "
                 "calculation and every limit checked.")
    notes.append("Soil strengths are assumed from the code tables unless the foundation plan "
                 "cites a soils report.")
    return notes
