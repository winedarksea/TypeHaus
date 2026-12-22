"""S-601: the framing take-off in a lumber yard's words. Every count is the takeoff's own; rows
that read alike once their sizes are in fractions are added together."""

from __future__ import annotations

import re
from collections import Counter

from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.component_words import NONE, material_name
from typehaus.emit.draw.schedules.specifications import inch_words
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import sentence
from typehaus.resolve.model import ResolvedModel

_SHEET_METAL_IN = 0.09   #: thinner than this is formed sheet, not a stick
_TYPES = {"airgap": "Air space strip", "attic_access_block": "Attic hatch blocking",
          "corner": "Corner stud", "cripple": "Cripple stud", "jack": "Jack stud",
          "king": "King stud", "partition": "Stud at a partition", "raked_plate": "Sloped plate",
          "riser": "Stair riser", "roof_panel_hem": "Roof panel hem", "tread": "Stair tread",
          "stringer": "Stair stringer", "sill": "Sill or rough sill", "truss_block":
          "Truss blocking", "insulation": "Foam closure", "cladding": "Cladding closure"}


def framing_bom_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """By size to order, with the backing in the walls, then by member to cut."""
    from typehaus.emit.draw.schedules.backing_schedule import backing_table
    from typehaus.takeoff import framing_bom_by_size, framing_takeoff

    by_size = framing_bom_by_size(model)
    notes = view_index(model).cite("notes.structural")
    return [
        ScheduleTable("SAWN AND ENGINEERED LUMBER BY SIZE",
                      ("SIZE", "MATERIAL", "PIECES", "ORDERED LF", "BOARD FEET"),
                      _size_rows(model, [r for r in by_size if r["board_feet"]], True)),
        backing_table(model),
        ScheduleTable("I-JOISTS, TRUSSES, PANELS AND METAL TRIM BY SIZE",
                      ("SIZE", "MATERIAL", "PIECES", "ORDERED LF"),
                      _size_rows(model, [r for r in by_size if not r["board_feet"]], False)),
        ScheduleTable("CUT LIST BY SIZE AND USE",
                      ("SIZE", "USE", "MATERIAL", "PIECES", "CUT LF", "STOCK TO ORDER"),
                      _cut_rows(model, framing_takeoff(model)),
                      ("PET: a stud the yard sells already cut to length.",
                       "A dash: framing lumber of the species and grade in the structural notes"
                       + (f", {notes}." if notes else "."))),
    ]


def size_words(profile: str) -> tuple[str, str]:
    """``(size, what it is)``: ``2-1.75x9.5 LVL`` -> ``(2) 1 3/4 x 9 1/2``, ``LVL``."""
    size, _, treated = profile.partition(":")
    size = size.replace(" rim", " rim board")
    plies, dash, rest = size.partition("-")
    plied = bool(dash) and plies.isdigit()
    sticks = f"({plies}) " if plied else ""
    first, _, kind = (rest if plied else size).partition(" ")
    if first == "deck":
        first, kind = kind, "stair decking"
    if re.fullmatch(r"\dx\d+", first) and kind != "panel":
        return f"{sticks}{first}", " ".join(filter(None, (kind, treated)))
    if not re.fullmatch(r"[\d.]+(x[\d.]+)?", first):
        return sentence(profile), ""
    if "roof truss" in kind:
        return f"{first} ft", kind
    if kind.startswith("ga."):
        return f"{first} ga.", kind.removeprefix("ga.").strip()
    parts = [float(v) for v in first.split("x")]
    if kind == "panel":
        kind = ""
        if min(parts) < _SHEET_METAL_IN:
            return f'{_sixteenths(max(parts))} wide', "sheet metal"
    return sticks + " x ".join(_sixteenths(v) for v in parts), \
        " ".join(filter(None, (kind, treated)))


def _sixteenths(value_in: float) -> str:
    return inch_words(round(value_in * 16) / 16)


def _material(model: ResolvedModel, ref: str | None, kind: str) -> str:
    """The row's material, or what its size already says it is."""
    if ref:
        return sentence(material_name(model, ref))
    if model.plan.library.material(kind) is not None:
        return sentence(material_name(model, kind))
    return sentence(kind) or NONE


def _size_rows(model: ResolvedModel, rows: list[dict], board_feet: bool,
               ) -> tuple[tuple[str, ...], ...]:
    found: dict[tuple[str, str], list[float]] = {}
    for row in rows:
        size, kind = size_words(str(row["profile"]))
        into = found.setdefault((size, _material(model, row["material"], kind)), [0, 0.0, 0.0])
        for i, key in enumerate(("pieces", "order_length_ft", "board_feet")):
            into[i] += float(row[key] or 0.0)
    out = [(*key, f"{pieces:,.0f}", f"{feet:,.0f}", *((f"{bf:,.0f}",) if board_feet else ()))
           for key, (pieces, feet, bf) in found.items()]
    total = [sum(v[i] for v in found.values()) for i in range(3)]
    return (*out, ("TOTAL", "", *(f"{v:,.0f}" for v in total[:3 if board_feet else 2])))


def _cut_rows(model: ResolvedModel, rows: list[dict]) -> tuple[tuple[str, ...], ...]:
    found: dict[tuple[str, str, str], tuple[list[float], Counter]] = {}
    for row in rows:
        size, kind = size_words(str(row["profile"]))
        category = str(row["category"])
        use = _TYPES.get(category) or sentence(category.replace("_", " "))
        sums, stock = found.setdefault((size, use, _material(model, row["material"], kind)),
                                       ([0.0, 0.0], Counter()))
        sums[0] += float(row["pieces"])
        sums[1] += float(row["cut_length_ft"])
        for bucket in row["stock"]:
            stock[str(bucket["label"])] += int(bucket["count"])
    return tuple((*key, f"{sums[0]:,.0f}",
                  f"{sums[1]:,.0f}" if sums[1] >= 1.0 else f"{max(sums[1], 0.1):.1f}",
                  ", ".join(f"({n}) {label}" for label, n in stock.items()))
                 for key, (sums, stock) in found.items())
