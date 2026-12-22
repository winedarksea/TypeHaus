"""M-601: the ducts, air terminals and equipment by the marks the plans letter, then how the
ducts are built (#114).

Views of the house's ``DuctStandard`` and the take-off: nothing is summed here.
"""

from __future__ import annotations

import re
from dataclasses import replace

from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.trade_sheet import marks
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_DASH = marks.DASH


def has_mechanical_schedule(model: ResolvedModel) -> bool:
    return bool(model.ducts)


def _label(library, ref: str | None) -> str:
    from typehaus.takeoff.product_labels import product_label

    product = library.product(ref) if ref else None
    return product_label(product) if product is not None else (ref or _DASH)


def _inches(length) -> str:
    return f"{length.meters / M_PER_IN:g}\"" if length is not None else "size not stated"


#: ``4"``, ``4in``, ``4 in``, ``4 in.``; not the inches of 10'-6".
_INCH = re.compile(r"(?<![\d'./-])((?:\d+[ -])?[\d./]*\d)\s?(?:\"|in\b\.?)")


def _ports(text: str | None) -> str:
    """One way to write a size on this sheet: ``4 in.``"""
    return _INCH.sub(r"\1 in.", text or "")


def _sized(table: ScheduleTable) -> ScheduleTable:
    return replace(table, rows=tuple(tuple(_ports(cell) for cell in row) for row in table.rows))


def spec_rows(model: ResolvedModel) -> tuple[tuple[str, str, str], ...]:
    """(item, specification, code or standard) for the duct construction block."""
    from typehaus.resolve.duct_standard import duct_standard

    standard, _ = duct_standard(model.plan)
    library = model.plan.library
    rect = [(f"Rectangular duct, to {_inches(r.max_side)} side", f"{r.gauge} gauge "
             f"({r.thickness.meters / M_PER_IN:.3f}\")" if r.thickness else f"{r.gauge} gauge",
             marks.citation(r.source or ""))
            for r in sorted((r for r in library.duct_product_types if r.section == "rectangular"),
                            key=lambda r: r.max_side.meters)]
    if standard is None:
        return (("Duct standard", "Not selected: round gauge, sealing, supports and parts are "
                 "open", ""), *rect)
    rows: list[tuple[str, str, str]] = [
        ("Pressure class", f"{standard.pressure_class_in_wg:g} in. w.g. static",
         "; ".join(standard.citations))]
    rows += [(f"Round duct, {g.material}, to {_inches(g.max_diameter)}",
              f"{g.gauge} gauge ({g.thickness.meters / M_PER_IN:.3f}\"), {g.seam} seam",
              marks.citation(g.source or "")) for g in standard.round_gauges]
    rows += rect
    sealant = _label(library, standard.sealant_product_ref)
    rows.append(("Sealing, every joint and seam", f"{standard.seal_class}: {sealant}; "
                 f"{_label(library, standard.tape_product_ref)}", ""))
    rows += [(f"Supports, {s.section}, to {_inches(s.max_size)}, {s.hanger.replace('_', ' ')}",
              f"{s.spacing.meters / M_PER_IN / 12:g}' on center at most, and within "
              f"{standard.support_near_fitting.meters / M_PER_IN:g}\" of each fitting; "
              f"{_label(library, s.product_ref)}",
              marks.citation(s.source or "")) for s in standard.supports]
    types = {t.tag: t for t in library.equipment_types}
    rows += [(f"Connection to {(types[k.type_ref].name if k.type_ref in types else 'equipment')}"
              .split(",")[0].split(" with ")[0], ", ".join(x for x in (
                  k.transition_product_ref
                  and f"{_label(library, k.transition_product_ref)} transition",
                  k.flex_product_ref
                  and f"{_inches(k.flex_length)} of {_label(library, k.flex_product_ref)} flex")
                  if x), "") for k in standard.port_kits]
    rows += [(f"Insulation, {i.thickness.meters / M_PER_IN:g}\", R-{i.r_value:g}",
              _label(library, i.product_ref) if i.product_ref else i.spec,
              marks.citation(i.source or "")) for i in standard.insulations]
    return tuple(dict.fromkeys(rows))


def fitting_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    """The elbows and parts the standard allows, a row to each size."""
    from typehaus.resolve.duct_standard import duct_standard

    standard, _ = duct_standard(model.plan)
    if standard is None:
        return ()
    library = model.plan.library
    rows = [(f"Elbow, {e.kind}", _inches(e.diameter),
             f"{_label(library, e.product_ref)}, {'/'.join(f'{a:g}' for a in e.angles)} degree"
             + (f", {_inches(e.center_to_face)} center to face" if e.center_to_face else ""))
            for e in standard.elbows]
    for part in standard.parts:
        size = " x ".join(_ports(s) for s in (part.size, part.branch)
                          if s and s != "none") or "Any"
        what = ("Part of the terminal or plenum" if part.integral else "Shop fabricated"
                if part.fabricated and not part.product_ref else _label(library, part.product_ref))
        rows.append((part.kind.replace("_", " ").capitalize(), size, what))
    return tuple(dict.fromkeys(rows))


def duct_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    from typehaus.emit.draw.trade_sheet.duct_place import duct_place
    from typehaus.resolve.duct_sizing import rectangular_row
    from typehaus.resolve.duct_standard import duct_standard
    from typehaus.takeoff.hvac import duct_schedule

    standard, _ = duct_standard(model.plan)
    by_tag, named = {d.tag: d for d in model.ducts}, marks.duct_marks(model)
    rows = []
    for row in duct_schedule(model):
        duct = by_tag[str(row["tag"])]
        if duct.diameter_m is not None:
            gauge = standard.gauge_for(duct.diameter_m) if standard is not None else None
        else:
            gauge = rectangular_row(model.plan.library, duct.material, duct.width_m,
                                    duct.depth_m)
        cfm = row["design_cfm"]
        rows.append((named[duct.tag], marks.SYSTEM_WORDS.get(duct.system, duct.system),
                     marks.duct_size(duct), f"{cfm:g}" if cfm is not None else _DASH,
                     f"{row['length_ft']}",
                     f"{gauge.gauge} ga" if gauge is not None and gauge.gauge else _DASH,
                     str(row["material"] or _DASH).capitalize(), duct_place(model, duct),
                     marks.plain(str(row["insulation"] or _DASH), {})))
    return tuple(sorted(rows, key=lambda r: marks.mark_key(r[0])))


def terminal_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    from typehaus.takeoff.hvac import register_schedule

    library = model.plan.library
    types = {t.tag: t for t in library.register_types}
    boots = {p.other: p for p in model.duct_parts if p.kind == "boot"}
    cfm = {el.tag: el.design_cfm for el in model.plan.all_elements()
           if el.element_kind == "Register"}
    named, ducts = marks.terminal_marks(model), marks.duct_marks(model)
    rows = []
    for row in register_schedule(model):
        tag = str(row["tag"])
        rtype = types.get(row["type_ref"])
        boot = boots.get(row["tag"])
        boot_text = (_DASH if boot is None else "Part of the terminal" if boot.integral
                     else "Shop fabricated" if boot.product_ref is None and boot.fabricated
                     else _label(library, boot.product_ref) if boot.product_ref
                     else f"Open: {_ports(boot.size)} to {_ports(boot.branch)}")
        flow = cfm.get(row["tag"])
        neck = marks.plain(getattr(getattr(rtype, "neck", None), "part", None) or _DASH, {})
        rows.append((named[tag], marks.room_words(model, row["room"]),
                     str(row["kind"]).capitalize(), f"{flow:g}" if flow is not None else _DASH,
                     ducts.get(str(row["duct_ref"] or ""), _DASH),
                     _label(library, getattr(rtype, "product_ref", None)),
                     _ports(neck[:1].upper() + neck[1:]), boot_text))
    return tuple(sorted(rows, key=lambda r: marks.mark_key(r[0])))


def equipment_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    """Every machine and plenum: its mark, what it is, where, and what feeds it."""
    from typehaus.takeoff.hvac import hvac_units

    named, circuits = marks.equipment_marks(model), marks.circuit_marks(model)
    rows = []
    for unit in hvac_units(model):
        name = marks.plain(unit.name or unit.kind.replace("_", " ").capitalize(), {})
        partner = named.get(unit.outdoor_ref or "", _DASH)
        rows.append((named[unit.tag], name, marks.room_words(model, unit.room)
                     if unit.room else "Outdoors" if unit.kind == "heat_pump" else _DASH,
                     partner, circuits.get(unit.circuit or "", _DASH)))
    return tuple(sorted(rows, key=lambda r: marks.mark_key(r[0])))


def part_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    from typehaus.takeoff.duct_parts import duct_part_takeoff, duct_support_takeoff

    library = model.plan.library
    rows = [(str(r["kind"]).replace("_", " ").capitalize(), _ports(str(r["size"])),
             (_label(library, r["product"]) if r["product"] else str(r["source"]))
             .replace("shop-fabricated", "Shop fabricated"),
             f"{r['count']}") for r in duct_part_takeoff(model)]
    rows += [(f"Hanger, {r['hanger']}", _ports(str(r["size"])),
              _label(library, r["product"]) if r["product"] else _DASH, f"{r['count']}")
             for r in duct_support_takeoff(model)]
    return tuple((a, b, marks.plain(c, {}), d) for a, b, c, d in rows)


def mechanical_tables(model: ResolvedModel) -> list[ScheduleTable]:
    tables = [
        ScheduleTable("DUCT SCHEDULE", ("Mark", "Air", "Size", "CFM", "LF", "Gauge", "Material",
                                        "Location", "Insulation"), duct_rows(model),
                      notes=("Size is inside: diameter, or width x depth.",
                             "Location is where most of the run is. Open: in the room, "
                             "not enclosed.")),
        ScheduleTable("AIR TERMINAL SCHEDULE", ("Mark", "Room", "Kind", "CFM", "Duct", "Product",
                                                "Neck", "Boot"), terminal_rows(model)),
        ScheduleTable("EQUIPMENT SCHEDULE", ("Mark", "Equipment", "Location", "Outdoor unit",
                                             "Circuit"), equipment_rows(model)),
        ScheduleTable("DUCT CONSTRUCTION", ("Item", "Specification", "Code or standard"),
                      spec_rows(model)),
        ScheduleTable("ACCEPTED ELBOWS AND PARTS", ("Part", "Size", "Product"),
                      fitting_rows(model)),
        ScheduleTable("DUCT PARTS AND SUPPORTS", ("Part", "Size", "Product", "Qty"),
                      part_rows(model)),
    ]
    return [_sized(t) for t in tables if t.rows]


def write_mechanical_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                              page: int = 0) -> None:
    write_tables(pdf, model, number, name, mechanical_tables(model), page)
