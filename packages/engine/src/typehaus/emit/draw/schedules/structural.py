"""The S-6xx pages: the framing bill of materials, the hardware schedule, the engineering
register. All are views of the take-off or the check report; nothing is summed here.
"""

from __future__ import annotations

from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.engineering_schedule import engineering_register_blocks
from typehaus.emit.draw.schedules.hardware_schedule import hardware_tables
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.resolve.model import ResolvedModel


def framing_bom_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """S-601's tables: rollups by size (sawn lumber, then the stock with no board feet:
    engineered, panel and trim), the grouped-by-size-type-and-material cut list with its
    per-stock-length buckets (→ takeoff.framing_takeoff — one row per resolved member,
    nothing dropped), then the wall backing grouped by use.

    MATERIAL is the takeoff's own key: a red-oak 2x6 and an SPF 2x6 are two purchases. "—"
    is a member whose material the model leaves to its assembly.
    """
    from typehaus.emit.draw.schedules.backing_schedule import backing_table
    from typehaus.takeoff import framing_bom_by_size, framing_takeoff

    by_size = framing_bom_by_size(model)
    lumber = [row for row in by_size if row["board_feet"]]
    other = [row for row in by_size if not row["board_feet"]]
    bom_rows = [
        (row["profile"], row["category"], row["material"] or "—", f"{row['pieces']:,}",
         f"{row['cut_length_ft']:,.0f}",
         ", ".join(f"{b['count']}×{b['label']}" for b in row["stock"]))
        for row in framing_takeoff(model)
    ]
    return [
        ScheduleTable("SUMMARY BY LUMBER SIZE",
                      ("Size", "Material", "Pieces", "Ordered LF", "Board ft"),
                      _size_rows(lumber, board_feet=True)),
        ScheduleTable("SUMMARY — ENGINEERED, PANEL AND TRIM STOCK",
                      ("Size", "Material", "Pieces", "Ordered LF"),
                      _size_rows(other, board_feet=False)),
        ScheduleTable("CUT LIST — BY SIZE, MEMBER TYPE AND MATERIAL",
                      ("Size", "Type", "Material", "Pieces", "Cut LF", "Stock lengths"),
                      tuple(bom_rows)),
        backing_table(model),
    ]


def _size_rows(rows: list[dict], *, board_feet: bool) -> tuple[tuple[str, ...], ...]:
    out = [(row["profile"], row["material"] or "—", f"{row['pieces']:,}",
            f"{row['order_length_ft']:,}",
            *((f"{row['board_feet']:,.0f}",) if board_feet else ()))
           for row in rows]
    out.append(("TOTAL", "", f"{sum(int(r['pieces']) for r in rows):,}",
                f"{round(sum(float(r['order_length_ft']) for r in rows)):,}",
                *((f"{round(sum(float(r['board_feet']) for r in rows)):,}",)
                  if board_feet else ())))
    return tuple(out)


def _write_framing_bom(pdf, model: ResolvedModel, number: str, name: str, *,
                       page: int = 0) -> None:
    """S-601 (and its continuations): the framing bill of materials."""
    write_tables(pdf, model, number, name, framing_bom_tables(model), page)


def _write_hardware_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                             page: int = 0) -> None:
    """S-602 (and its continuations): connectors and fasteners by mark."""
    write_tables(pdf, model, number, name, hardware_tables(model), page)


def _write_engineering_register(pdf, model: ResolvedModel, number: str, name: str, *,
                                house_dir=None, report=None, page: int = 0) -> None:
    """S-603. Emitted only when the house has engineering items (``build_sheet_index``)."""
    write_tables(pdf, model, number, name,
                 engineering_register_blocks(model, house_dir, report), page)
