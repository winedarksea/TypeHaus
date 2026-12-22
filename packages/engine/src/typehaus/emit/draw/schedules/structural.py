"""The S-series take-off pages: the framing bill of materials and the hardware schedule.

Both are pure views of ``typehaus.takeoff`` — nothing on either sheet is summed here.
"""

from __future__ import annotations

from typehaus.emit.draw.schedules.paged_tables import (
    PagedTable,
    continuation_number,
    draw_page,
)
from typehaus.emit.draw.schedules.tables import _add_table
from typehaus.emit.draw.sheet_writer import schedule_sheet, section
from typehaus.emit.draw.table_page import fraction_page
from typehaus.emit.draw.view_index import view_index
from typehaus.resolve.model import ResolvedModel


def framing_bom_tables(model: ResolvedModel) -> list[PagedTable]:
    """S-601's tables: rollups by size (sawn lumber, then the stock with no board feet:
    engineered, panel and trim), the grouped-by-size-type-and-material cut list with its
    per-stock-length buckets (→ takeoff.framing_takeoff — one row per resolved member,
    nothing dropped), then the wall backing grouped by use.

    MATERIAL is the takeoff's own key: a red-oak 2x6 and an SPF 2x6 are two purchases. "—"
    is a member whose material the model leaves to its assembly (S-001: species and grade
    are not modelled).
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
        PagedTable("SUMMARY BY LUMBER SIZE",
                   ("Size", "Material", "Pieces", "Ordered LF", "Board ft"),
                   _size_rows(lumber, board_feet=True)),
        PagedTable("SUMMARY — ENGINEERED, PANEL AND TRIM STOCK",
                   ("Size", "Material", "Pieces", "Ordered LF"),
                   _size_rows(other, board_feet=False)),
        PagedTable("CUT LIST — BY SIZE, MEMBER TYPE AND MATERIAL",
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


def hardware_tables(model: ResolvedModel) -> list[PagedTable]:
    """Connection hardware and structural solids — the parts of the take-off the lumber cut
    list cannot represent (a screw has no cut length; concrete is billed by volume).

    The basis-of-quantity sentences are NOT printed: a plan checker grades the part and the
    count, and 120 derivation paragraphs were most of what overprinted this sheet. They stay
    on every row of ``hardware_takeoff`` for the takeoff, bid and CLI outputs.
    """
    from typehaus.takeoff import hardware_takeoff, structural_solids_takeoff

    hardware_rows = tuple(
        (f"{index}", row["scope"], row["part_number"] or "—", row["size"] or "—",
         f"{row['count']:,}" if row["count"] is not None else "—", row["unit"],
         row["manufacturer"] or "—")
        for index, row in enumerate(hardware_takeoff(model), start=1))
    solid_rows = tuple(
        (row["category"], row["assembly"] or "—", f"{row['count']:,}",
         f"{row['plan_area_sqft']:,.1f}", f"{row['volume_cubic_yards']:,.2f}")
        for row in structural_solids_takeoff(model))
    return [
        PagedTable("CONNECTION HARDWARE",
                   ("#", "Scope", "Part", "Size", "Qty", "Unit", "Manufacturer"), hardware_rows),
        railing_hardware_table(model),
        stiffener_table(model),
        PagedTable("STRUCTURAL SOLIDS — BY CATEGORY",
                   ("Category", "Assembly", "Count", "Plan sf", "Cu yd"), solid_rows),
    ]


def railing_hardware_table(model: ResolvedModel) -> PagedTable:
    """Guard and handrail mounts and their fasteners (S3-107), off the drawn parts; the
    detail is the guard sheet."""
    from typehaus.takeoff.railing_hardware import railing_hardware_rows

    rows = tuple((row["type"].removeprefix("RAILING-"), row["part"], row["product"],
                  row["size"], f"{row['count']:,}", f"{len(row['railings'])}")
                 for row in railing_hardware_rows(model))
    where = view_index(model).cite("detail.guards")
    return PagedTable("GUARD AND HANDRAIL HARDWARE"
                      + (f" (RAILINGS PER TYPE: {where})" if where else ""),
                      ("Railing type", "Part", "Product", "Size", "Qty", "Railings"), rows)


def stiffener_table(model: ResolvedModel) -> PagedTable:
    """I-joist bearing stiffener pairs, by roof, end and rafter: the pieces a hung ridge's
    hanger and an eave birdsmouth require (``resolve/framing/roof_stiffeners.py``). They bill
    as sheet goods, so neither the cut list nor the hardware table above names them."""
    from collections import Counter

    counts: Counter = Counter()
    for roof in model.roofs:
        rafters = {m.child_key: m.profile for m in roof.members}
        for member in roof.members:
            if member.category != "bearing_stiffener":
                continue
            end, _, kind = (member.connection or ":").partition(":")
            rafter = member.child_key.removesuffix(f"-{end}-stiffener")
            counts[(roof.tag, end.upper(), rafters.get(rafter, "—"),
                    member.profile.removesuffix(" panel"), member.material or "—",
                    kind.removesuffix("-web-stiffener").replace("-", " "))] += 1
    rows = tuple((*key, f"{count:,}") for key, count in sorted(counts.items()))
    return PagedTable("I-JOIST BEARING STIFFENERS (PAIRS)",
                      ("Roof", "End", "Rafter", "Pair", "Material", "Cut", "Qty"), rows)


def _write_paged(pdf, model: ResolvedModel, number: str, name: str,
                 tables: list[PagedTable], page: int) -> None:
    """One sheet of a paged schedule; ``number`` is this page's own (``S-602.1``)."""
    base = number if page == 0 else number.rsplit(".", 1)[0]
    with schedule_sheet(pdf, model, number, name) as fig:
        size = tuple(fig.get_size_inches())
        draw_page(fig, tables, size, page, continuation_number(base, page + 1))


def _write_framing_bom(pdf, model: ResolvedModel, number: str, name: str, *,
                       page: int = 0) -> None:
    """S-601 (and its continuations): the framing bill of materials."""
    _write_paged(pdf, model, number, name, framing_bom_tables(model), page)


def _write_hardware_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                             page: int = 0) -> None:
    """S-602 (and its continuations): connection hardware, then structural solids."""
    _write_paged(pdf, model, number, name, hardware_tables(model), page)


def _write_engineering_register(pdf, model: ResolvedModel, number: str, name: str, *,
                                house_dir=None) -> None:
    """S-603 — the engineered requirements, what governs each, and who sealed it.

    The model carries a *reference* to a sealed document and never a seal graphic. Drawing
    a stamp would be forging one; naming the engineer, the licence, the date and the
    document is what a set is actually for.

    Emitted only when the house has engineering items at all, so a house answered entirely
    by prescriptive tables gets no empty page (``build_sheet_index``).
    """
    from typehaus.checks import run_from_model
    from typehaus.engineering import Freshness, load_register

    with schedule_sheet(pdf, model, number, name) as fig:
        fig = fraction_page(fig)
        report = run_from_model(model, [], house_dir)
        register = load_register(house_dir)
        item_ids = sorted({x.engineering_item for x in report.findings
                           if x.engineering_item})
        rows = []
        for item_id in item_ids:
            record = report.engineering[item_id]
            state, signoff = register.freshness(record)
            governing = record.governing
            rows.append((
                item_id,
                ", ".join(record.element_tags) or record.key,
                record.basis or "—",
                governing.name if governing else "—",
                f"{governing.ratio:.2f}" if governing else "—",
                _LOCAL_LABEL[record.status],
                signoff.id if signoff else "—",
                state.value.upper() if state is Freshness.STALE else state.value,
                # The hand-worked note that independently reproduces this item's
                # arithmetic. Without it the drawing set states a result and gives a
                # reviewer no route to the check behind it — which was true of this sheet
                # until the calculation package existed.
                ", ".join(oracle.note for oracle in record.oracle) or "—",
            ))
        section(fig, 0.04, 0.90, "ENGINEERED REQUIREMENTS")
        _add_table(fig, rows,
                   ("Item", "Elements", "Basis", "Governing", "d/c", "Local", "Signoff",
                    "Seal", "Checked against"),
                   # One full-width run down the page (D1-101): split in two, ids clipped
                   # and "Checked against" ran into the right-hand run.
                   bbox=(0.04, 0.33, 0.92, 0.55), truncate=(1, 2, 3, 8))

        section(fig, 0.04, 0.30, "SIGNOFFS")
        line = 0.28
        if not register.signoffs:
            fig.text(0.04, line, "None recorded. Every item above rests on this engine's "
                                 "own calculation, or on none — this sheet carries no "
                                 "professional seal.",
                     fontsize=6, family="monospace")
        for signoff in register.signoffs:
            fig.text(0.04, line, f"{signoff.id} — {signoff.scope}",
                     fontsize=6, family="monospace")
            fig.text(0.06, line - 0.016, f"{signoff.credit()}"
                     + (f"  ·  {signoff.document}" if signoff.document else ""),
                     fontsize=5.5, family="monospace")
            if signoff.note:
                fig.text(0.06, line - 0.030, signoff.note, fontsize=5.5,
                         family="monospace")
            line -= 0.055

        section(fig, 0.04, 0.225, "WHAT THIS PAGE DOES AND DOES NOT SAY")
        for offset, text in enumerate((
            "\"draft\" means this engine computed the item from first principles and it "
            "checks out. It is NOT a professional seal.",
            "\"sealed\" means the named engineer stamped the referenced document AND the "
            "pinned inputs still match this model.",
            "\"STALE\" means the model or the calculation changed after the seal was "
            "made: the stamp no longer describes what is drawn.",
            "This set encodes a declared subset of the code. Verify local amendments "
            "with the authority having jurisdiction.",
            "The CALCULATIONS behind this table are `out/calcs/` — one sheet per item, "
            "term by term. Regenerate with `haus calcs`.",
            "\"Checked against\" names the hand-worked note in `houses/<house>/notes/` "
            "that independently reproduces the item; `out/calcs/` prints both together.",
        )):
            # Ends above the title block (F6-108).
            fig.text(0.04, 0.205 - offset * 0.016, f"\u2022 {text}", fontsize=5.5,
                     family="monospace")


#: How each local status letters on the sheet. Deliberately the same four words the CLI
#: prints, so a reader moving between `haus engineering` and S-603 sees one vocabulary.
_LOCAL_LABEL = {}


def _init_labels() -> None:
    from typehaus.engineering import Status

    _LOCAL_LABEL.update({
        Status.OK: "draft",
        Status.OVER: "OVER",
        Status.INCOMPLETE: "incomplete",
        Status.NO_CALC: "no local calc",
    })


_init_labels()
