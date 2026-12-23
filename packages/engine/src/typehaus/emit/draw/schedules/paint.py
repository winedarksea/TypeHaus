"""A-604 — the paint schedule: one row per specified paint system (decision #113).

Read off each coating ``Material.paint`` and its ``Product`` plus ``Product.equals``, so the
schedule names the same products the BOM and the paint RFQ print. A-603 cites the marks.
"""

from __future__ import annotations

import re

from typehaus.emit.draw.open_items import OpenItem, open_items_table
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.view_titles import sentence
from typehaus.resolve.model import ResolvedModel


def paint_mark(library, ref: str) -> str | None:
    """The schedule mark of the paint system ``ref`` names, or None."""
    material = library.material(ref) if ref else None
    spec = getattr(material, "paint", None)
    return spec.mark if spec is not None else None


def painted_materials(library) -> list:
    return sorted((m for m in library.materials if m.paint is not None),
                  key=lambda m: (m.paint.mark or "~", m.tag))


def has_paint_schedule(model: ResolvedModel) -> bool:
    return bool(painted_materials(model.plan.library))


def _product_text(library, tag: str | None) -> str:
    from typehaus.takeoff.product_labels import product_label

    product = library.product(tag) if tag else None
    return product_label(product) if product is not None else "—"


def paint_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """One row a system, each accepted product beside it, then what is still to be picked."""
    from typehaus.emit.draw.schedules.component_words import place_words, us_spelling

    library = model.plan.library
    materials = painted_materials(library)
    lines = max((len(getattr(library.product(m.product_ref or ""), "equals", ()) or ())
                 for m in materials), default=0)
    header = ("MARK", "USE", "SHEEN", "COATS", "COLOR", "PRIMER", "PRODUCT",
              *(f"OR EQUAL {i + 1}" for i in range(lines)))
    rows, items = [], []
    for material in materials:
        spec = material.paint
        product = library.product(material.product_ref or "")
        equals = tuple(getattr(product, "equals", ()) or ())
        mark = spec.mark or "—"
        color, _, rest = (spec.colour or "—").partition(";")
        if "tbd" in (spec.colour or "").lower():
            items.append(OpenItem(f"{mark}: the final color code is not chosen. "
                                  f"{_words(color)}.", "Owner, before the paint order"))
        rows.append((mark, us_spelling(place_words(model, spec.use or material.name)),
                     spec.sheen.capitalize(), str(spec.coats),
                     us_spelling(_words(color + ("" if "tbd" in rest.lower() or not rest
                                                 else f";{rest}"))),
                     paint_mark(library, spec.primer_ref or "") or "—",
                     _words(_product_text(library, material.product_ref)),
                     *(_words(_product_text(library, equals[i] if i < len(equals) else None))
                       for i in range(lines))))
    tables = [ScheduleTable("PAINT SCHEDULE", header, tuple(rows))]
    gaps = open_items_table(model, items)
    return [*tables, gaps] if gaps is not None else tables


def _words(text: str) -> str:
    """Catalog text less a screen color code and a cataloguer's aside."""
    return sentence(re.sub(r"\s*\((?:#[0-9a-fA-F]{3,8}|TDS[^)]*)\)", "", text).strip())


def write_paint_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                         page: int = 0) -> None:
    write_tables(pdf, model, number, name, paint_tables(model), page)
