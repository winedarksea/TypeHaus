"""E-604 — grounding electrode and bonding conductor schedules, with the install notes (#123).

Views of ``model.grounding`` (``resolve/grounding.py``): nothing is summed here, and every
length is the resolved one. A straight-line length is an estimate and is marked ``~``.
"""

from __future__ import annotations

from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.trade_sheet.marks import (
    DASH,
    ground_marks,
    mark_key,
    names_by_tag,
    plain,
)
from typehaus.model.nec import NEC, cite
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_FT = 12.0 * M_PER_IN
_KIND = {"rod": "Driven rod", "concrete_encased": "Concrete-encased", "ring": "Ground ring"}
_COATING = {"hdg-a767": "galvanized", "epoxy": "epoxy-coated", "black": ""}


def has_grounding_schedule(model: ResolvedModel) -> bool:
    g = getattr(model, "grounding", None)
    return g is not None and bool(g.electrodes or g.bonds)


def _ft_in(metres: float) -> str:
    inches = round(metres / M_PER_IN)
    return f"{inches // 12}'-{inches % 12}\""


def electrode_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    marks = ground_marks(model)
    rows = []
    for el in sorted(model.grounding.electrodes, key=lambda e: mark_key(marks[e.tag])):
        use = "Lightning protection" if el.use == "lps_terminal" else "Grounding electrode"
        if el.kind == "concrete_encased":
            bar = f"#{el.bar} {_COATING.get(el.coating or '', el.coating or '')}".strip()
            length = f"{_ft_in(el.length_m)} of {bar} bar" if el.length_m and el.bar \
                else "no qualifying bar"
            basis = [f"In {len(el.footings)} footing" + ("s" if len(el.footings) != 1 else "")
                     if el.footings else ""]
            if el.earth_contact == "ahj":
                basis.append(f"earth contact: {el.earth_reason}")
            elif el.earth_contact == "no":
                basis.append(f"NO earth contact: {el.earth_reason}")
            if el.excluded:
                basis.append("not qualifying: " + "; ".join(el.excluded))
            where = plain(". ".join(p[:1].upper() + p[1:] for p in basis if p),
                          names_by_tag(model))
        else:
            length = _ft_in(el.length_m) if el.length_m else DASH
            where = f"Top at elevation {el.z_top_m / _FT:.1f}'"
        rows.append((marks[el.tag], _KIND.get(el.kind, el.kind), use, length, where))
    return tuple(rows)


def bond_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    names = names_by_tag(model)
    rows = []
    for bond in sorted(model.grounding.bonds, key=lambda b: (b.role, b.tag)):
        lf = (DASH if bond.length_basis == "unlocated"
              else f"{'~' if bond.length_basis == 'straight_line' else ''}"
                   f"{bond.length_m / _FT:.1f}")
        rows.append((names[bond.tag], names.get(bond.from_ref, bond.from_ref),
                     names.get(bond.to_ref, bond.to_ref), f"#{bond.size}",
                     "Al" if bond.material == "aluminum" else "Cu",
                     "bare" if bond.bare else "insulated", lf))
    return tuple(rows)


def grounding_notes(model: ResolvedModel) -> tuple[str, ...]:
    standard = model.grounding.standard
    spacing = getattr(getattr(standard, "min_rod_spacing", None), "meters", None)
    notes = [
        "THE CONCRETE-ENCASED ELECTRODE MUST BE TIED AND ITS STUB BROUGHT UP BEFORE THE "
        f"FOOTING POUR ({cite(NEC.CONCRETE_ENCASED)}); IT CANNOT BE ADDED AFTERWARD.",
        "ALL GROUNDING ELECTRODES AND SYSTEMS ARE BONDED TOGETHER SOLID "
        f"({cite(NEC.LIGHTNING_BOND)}): NO RESISTORS, DIODES, CAPACITORS OR OTHER DEVICES "
        "BETWEEN GROUNDING SYSTEMS.",
        "ELECTRODE SYSTEM AND RODS: " + cite(NEC.ELECTRODE_SYSTEM, NEC.ROD_INSTALLATION)
        + (f"; RODS AT LEAST {_ft_in(spacing)} APART." if spacing else "."),
        "GEC SIZE AND INSTALLATION, INTERSYSTEM BONDING TERMINATION, WATER PIPE BOND: "
        + cite(NEC.GEC_SIZE, NEC.GEC_INSTALLATION, NEC.INTERSYSTEM_BONDING, NEC.WATER_PIPE_BOND)
        + ".",
        "CONDUCTOR LENGTHS ARE PLAN LENGTHS WITH NO SLACK; ~ MARKS A STRAIGHT-LINE ESTIMATE "
        "BETWEEN ENDPOINTS.",
    ]
    return tuple(notes)


def grounding_tables(model: ResolvedModel) -> list[ScheduleBlock]:
    tables = []
    if model.grounding.electrodes:
        tables.append(ScheduleTable(
            "GROUNDING ELECTRODE SCHEDULE",
            ("Mark", "Kind", "Use", "Length", "Location"),
            electrode_rows(model)))
    if model.grounding.bonds:
        tables.append(ScheduleTable(
            "BONDING CONDUCTOR SCHEDULE",
            ("Conductor", "From", "To", "Size", "Metal", "Covering", "LF"),
            bond_rows(model)))
    tables.append(NoteBlock("GROUNDING NOTES", grounding_notes(model)))
    return tables


def write_grounding_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                             page: int = 0) -> None:
    write_tables(pdf, model, number, name, grounding_tables(model), page)
