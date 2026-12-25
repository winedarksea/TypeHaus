"""G-004, the energy compliance summary; G-005 is ``ventilation.py``.

G-004 says which path the house takes, the prescriptive table line by line, the glazing ratio
and the blower-door target. Every number is read from the pure summaries the checks grade
(``mn_energy``, ``wwr``), so the sheet cannot disagree with a finding. What the model does not
carry is an open item, never a default.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.checks.code.mn_energy_walls import UNSTATED
from typehaus.emit.draw.open_items import OpenItem, open_cell, open_items_table
from typehaus.emit.draw.place import CERTIFICATE_VIEW, drawn_place
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.certificate import _equipment_rows  # noqa: F401 — re-exported
from typehaus.emit.draw.schedules.component_words import (
    assembly_name,
    insulation_words,
    roofs_where,
    slab_words,
    wall_marks,
    walls_where,
)
from typehaus.emit.draw.schedules.energy_items import AIR_LEAKAGE, INSULATION, REQUIREMENT
from typehaus.emit.draw.schedules.opening_facts import NONE, join_marks
from typehaus.emit.draw.schedules.ventilation import (  # noqa: F401 — re-exported
    air_and_load_items,
    air_and_load_tables,
    ventilation_blocks,
)
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import SF_PER_M2
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:  # pragma: no cover — annotations only
    from typehaus.jurisdictions import JurisdictionProfile
    from typehaus.preferences import Preferences


_RESULTS = {"pass": "Meets", "fail": "DOES NOT MEET", "unknown": "Open",
            "n/a": "Not required"}
_LEAKAGE = {"pass": "Meets the limit", "fail": "DOES NOT MEET"}

ENVELOPE_COLUMNS = ("COMPONENT", "WHERE", "INSULATION, INSIDE FIRST", "REQUIRED", "PROVIDED",
                    "RESULT")


def _path(place: JurisdictionProfile) -> str:
    climate = place.climate
    if climate is None:
        return ("PRESCRIPTIVE. Each part of the envelope is checked against its own line of the "
                "energy code's table, which is not stated for this place.")
    zone = f" for climate zone {climate.zone}" if climate.zone else ""
    return ("PRESCRIPTIVE. Each part of the envelope is checked against its own line of the "
            f"{climate.table.removeprefix('the ')}{zone}. No trade-off "
            "between parts and no energy model is claimed.")


def _table_title(place: JurisdictionProfile) -> str:
    climate = place.climate
    named = [] if climate is None else [
        climate.code, f"CLIMATE ZONE {climate.zone}" if climate.zone else ""]
    return " — ".join(filter(None, ("PRESCRIPTIVE ENVELOPE", ", ".join(filter(None, named)))))


def _provided(row) -> str:
    return open_cell(INSULATION) if row.provided.startswith("UNKNOWN") else \
        row.provided[:1].upper() + row.provided[1:]


def _required(row) -> str:
    return open_cell(REQUIREMENT) if row.required == UNSTATED else row.required


def _table_rows(model: ResolvedModel) -> list[tuple[str, ...]]:
    """Solid parts one row each; windows and doors one row to a U-factor, by plan mark."""
    from typehaus.checks.code.mn_energy import evaluate_envelope
    from typehaus.emit.draw.plan_marks import opening_type_marks

    marks = opening_type_marks(model)
    rows: list[tuple[str, ...]] = []
    units: dict[tuple, set] = {}
    for row in evaluate_envelope(model, model.plan, drawn_place(model).climate):
        ref, result = row.component, _RESULTS.get(row.verdict, row.verdict)
        if row.role in ("window", "door"):
            units.setdefault((row.role, _required(row), _provided(row), result), set()).update(
                marks.get(o.tag) for o in model.openings if o.type_ref == ref)
            continue
        if row.role == "slab":
            name, mark, assembly = slab_words(model, ref)
            made, where = insulation_words(model, assembly), f"Mark {mark}" if mark else NONE
        elif row.role == "roof":
            name, made, where = (f"Roof, {assembly_name(model, ref)}",
                                 insulation_words(model, ref), roofs_where(model, ref))
        else:
            name, made, where = (assembly_name(model, ref), insulation_words(model, ref),
                                 walls_where(model, ref))
            if mark := wall_marks(model, ref):
                name = f"{name}, {mark}"
        rows.append((name, where, made, _required(row), _provided(row), result))
    for (role, required, provided, result), found in sorted(
            units.items(), key=lambda item: (item[0][0] != "window", item[0][2])):
        rows.append((f"{role.capitalize()}s", join_marks(found) or NONE, NONE, required,
                     provided, result))
    return list(dict.fromkeys(rows))   # two assemblies may read alike


def energy_blocks(model: ResolvedModel,
                  preferences: Preferences | None = None) -> list[ScheduleBlock]:
    """G-004 — compliance path, the prescriptive envelope, glazing and air leakage."""
    from typehaus.checks.building_science.wwr import wwr_summary
    from typehaus.checks.code.mn_energy import air_leakage_summary
    from typehaus.preferences import Preferences

    prefs = preferences if preferences is not None else Preferences()
    place = drawn_place(model)
    rows = _table_rows(model)
    leakage = air_leakage_summary(prefs, place.climate)
    index = view_index(model)
    schedules = index.cite("schedule.doors", "schedule.windows")
    foundation = index.series("foundation.plan")
    marks = [(f"FW and S marks: {foundation}.", foundation),
             (f"W and D marks: {schedules}.", schedules)]
    blocks: list[ScheduleBlock] = [
        ScheduleTable(_table_title(place), ENVELOPE_COLUMNS, rows,
                      notes=("R is the insulation alone, as the code table counts it: R-20+3 "
                             "is R-20 between the studs and R-3 over them. The heat loss table "
                             "counts the framing, concrete and air films as well.",
                             *(text for text, cited in marks if cited))),
        NoteBlock("COMPLIANCE PATH", (_path(place),), numbered=False),
        ScheduleTable("GLAZING RATIO — ABOVE-GRADE THERMAL ENVELOPE",
                      ("FACADE", "GLAZING", "ENVELOPE WALL", "GLAZING / WALL"),
                      _glazing_rows(wwr_summary(model)), notes=_GLAZING_NOTES),
        ScheduleTable("ENVELOPE AIR LEAKAGE — N1102.4.1.2", ("ITEM", "VALUE"),
                      _air_leakage_rows(leakage), notes=(_air_leakage_note(model),)),
    ]
    items = []
    if any(row[3] == open_cell(REQUIREMENT) for row in rows) or leakage.max_ach50 is None:
        items.append(OpenItem("The energy code's own limits are not all stated for this place: "
                              "the insulation and glass table, and the air leakage limit.",
                              "Designer", key=REQUIREMENT))
    if unknown := [f"{row[0]}{'' if row[1] == NONE else f', {row[1].lower()}'}"
                   for row in rows if row[4] == open_cell(INSULATION)]:
        items.append(OpenItem(f"{'; '.join(unknown)}: the insulation or glass value is not "
                              "stated.", "Designer", key=INSULATION))
    if leakage.ach50 is None:
        items.append(OpenItem("Envelope air leakage: no design value is stated.", "Designer",
                              key=AIR_LEAKAGE))
    if CERTIFICATE_VIEW not in place.forms:   # no ventilation sheet of its own to hold them
        blocks += air_and_load_tables(model, prefs)
        items = air_and_load_items(model, prefs, items)
    gaps = open_items_table(model, items)
    return [*blocks, gaps] if gaps is not None else blocks


_GLAZING_NOTES = (
    "Envelope wall: gross area above grade of the exterior walls around heated space, openings "
    "included. Walls around rooms that are not heated, and buried foundation, are not counted.",
    "Glazing: windows and glazed doors at full unit size.")


_FACES = {"N": "North", "E": "East", "S": "South", "W": "West"}


def _glazing_rows(wwr) -> list[tuple[str, str, str, str]]:
    rows = [(_FACES.get(str(item.facade), str(item.facade)), item.glazing_area_m2,
             item.gross_wall_area_m2, item.ratio) for item in wwr["per_facade"]]
    rows.append(("Whole house", sum(r[1] for r in rows), sum(r[2] for r in rows),
                 wwr["overall"]))
    return [(name, f"{glass * SF_PER_M2:,.0f} SF", f"{wall * SF_PER_M2:,.0f} SF",
             f"{ratio:.1%}") for name, glass, wall, ratio in rows]


def _air_leakage_note(model: ResolvedModel) -> str:
    """The test is a field act: who does it and where the result goes."""
    where = view_index(model).cite("general.ventilation")
    return ("A blower-door test is required. A certified third party tests the house at rough-in "
            "or at final, and the report goes to the building official before the final "
            "inspection."
            + (" The tested result is entered on the certificate"
               + (f" on {where}." if where else ".")
               if CERTIFICATE_VIEW in drawn_place(model).forms else ""))


def _air_leakage_rows(leakage) -> list[tuple[str, str]]:
    rows = [("Most allowed", open_cell(REQUIREMENT) if leakage.max_ach50 is None
             else f"{leakage.max_ach50:g} ACH50 at 50 Pa"),
            ("Design value", f"{leakage.ach50:g} ACH50" if leakage.ach50 is not None
             else open_cell(AIR_LEAKAGE))]
    if leakage.cfm50 is not None:
        rows.append(("Design leakage", f"{leakage.cfm50:g} CFM at 50 Pa"))
    return [*rows, ("Design result", _LEAKAGE.get(leakage.result.value) or open_cell(AIR_LEAKAGE)),
            ("Tested result", "____________ ACH50, by the testing contractor")]
