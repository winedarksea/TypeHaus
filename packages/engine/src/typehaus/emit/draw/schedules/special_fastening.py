"""S-001's special fastening table (decision #147).

Code-standard nailing folds into one note; every other authored spec gets a row: what is
fastened, the fastener, its finish and spacing. Empty when the house authors none.
"""

from __future__ import annotations

import re

from typehaus.emit.draw.hardware_marks import hardware_items
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.hardware_schedule import inch_marks
from typehaus.emit.draw.section_keys import _words
from typehaus.emit.draw.view_titles import roof_name, sentence
from typehaus.hardware.catalog import hardware_by_model
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.fastening_specs import fastening_specs

_FINISH = {"hdg": "Hot-dip galvanized", "bright": "Bright", "ss304": "Type 304 stainless",
           "ss316": "Type 316 stainless"}
#: A source a reader can open; a house note is the model's own working and stays off the sheet.
_CITED = re.compile(r"^(?!.*\.md\b)(?=.*(?:\b(?:ESR|ER|IRC|IBC|FORTIFIED|SDPWS|TJ|guide)\b))")


def special_fastening_table(model: ResolvedModel) -> ScheduleTable | None:
    specs = fastening_specs(model)
    codes = sorted({spec.code_row for spec in specs if spec.code_row})
    listed = {item.part: item for item in hardware_items(model)}
    rows = []
    for spec in specs:
        if spec.code_row:
            continue
        item = listed.get(spec.part) or hardware_by_model(spec.part, model.plan)
        name = inch_marks(item.name) if item is not None else ""
        number = spec.part if not spec.part[:1].islower() else ""  # a generic nail has none
        mark = listed[spec.part].mark if spec.part in listed else ""
        part = f"{mark} {number}".strip() or "—"
        rows.append((_use(model, spec.use), part, name.split(" (")[0] or "—",
                     _FINISH.get(spec.finish, spec.finish) or "By maker", sentence(spec.spacing),
                     _source(spec.source)))
    if not rows and not codes:
        return None
    note = (f"Nail all other sheathing and subfloor to {' and '.join(codes)}.",) if codes else ()
    return ScheduleTable("SPECIAL FASTENING",
                         ("WHAT IS FASTENED", "PART", "FASTENER", "FINISH", "SPACING", "SOURCE"),
                         tuple(rows), notes=note)


def _source(source: str) -> str:
    for stop in (";", ":", " ("):
        source = source.split(stop)[0]
    return source if _CITED.match(source) else "—"


def _use(model: ResolvedModel, use: str) -> str:
    """The hosts in words: an assembly by what is built of it, a material by its own name."""
    out: dict[str, None] = {}
    for host in use.split(", "):
        ref, _, what = host.partition(" ")
        if model.plan.library.resolve_assembly(ref) is not None:
            out.update(dict.fromkeys(f"{place} {what.partition('-')[0]}"
                                     for place in _places(model, ref)))
        elif model.plan.library.material(ref) is not None:
            name = _words(model, ref)
            out[inch_marks(name if name.endswith(what) else f"{name} {what}")] = None
        else:
            out[host] = None
    return sentence("; ".join(out))


def _places(model: ResolvedModel, ref: str) -> list[str]:
    from typehaus.emit.draw.schedules.wood_framing import wall_place

    found: dict[str, None] = {}
    for element in model.plan.all_elements():
        if getattr(element, "assembly", None) != ref:
            continue
        wall = model.wall(element.tag)
        if element.element_kind == "Roof":
            found[roof_name(model, element.tag)] = None
        elif wall is not None:
            found[f"{wall_place(model, wall)} wall"] = None
    return list(found) or ["Wall"]
