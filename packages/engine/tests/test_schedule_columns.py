"""A plan's schedules: the viewer's scene stack reflows, and print never pays for them in scale."""

from __future__ import annotations

from typehaus.emit.draw.paper import ARCH_D
from typehaus.emit.draw.scene import Polyline, SceneBuilder, Text
from typehaus.emit.draw.schedule_block import (
    CHARACTER_WIDTH_RATIO,
    NoteBlock,
    ScheduleTable,
    block_extent,
    emit_block,
    emit_block_columns,
    metrics_for,
)
from typehaus.emit.draw.schedule_plan_sheet import lay_out

_TABLE = ScheduleTable(
    title="FOOTING / PAD SCHEDULE",
    columns=("MARK", "TYPE", "SIZE"),
    rows=(("F1", "CONT. STRIP FTG.", '10" W x 5" D'),
          ("F2", "SPREAD FTG.", '30" W x 12" D'),
          ("P1", "PAD", "2'-0\" x 2'-0\" x 12\" THK")),
)
_NOTES = NoteBlock(
    title="FOUNDATION NOTES",
    notes=("ALL FOOTINGS TO BEAR 42\" MIN BELOW THE LOWEST ADJACENT FINISHED GRADE PER "
           "IRC R403.1.4.1, WHICH IS LONG ENOUGH TO WRAP ONTO A SECOND LINE AND THEN SOME "
           "SO THAT THE WRAPPED HEIGHT IS ACTUALLY EXERCISED HERE.",
           "FOOTINGS BEAR AT 6 ELEVATIONS."),
)


def _metrics():
    return metrics_for([(0.0, 0.0), (452.0, 1184.8)])


# --- the measurement mirrors the emitters -------------------------------------


def test_block_extent_height_is_what_the_emitter_draws():
    metrics = _metrics()
    for block in (_TABLE, _NOTES):
        b = SceneBuilder(name="t", units="in")
        bottom = emit_block(b, block, (0.0, 0.0), metrics)
        assert abs(-bottom - block_extent(block, metrics)[1]) < 1e-9, block.title


def test_block_extent_width_covers_every_line_the_emitter_draws():
    metrics = _metrics()
    for block in (_TABLE, _NOTES):
        b = SceneBuilder(name="t", units="in")
        emit_block(b, block, (0.0, 0.0), metrics)
        drawn = max(len(line) * node.height * CHARACTER_WIDTH_RATIO
                    for node in b.build().nodes if isinstance(node, Text)
                    for line in node.content.splitlines())
        assert block_extent(block, metrics)[0] >= drawn - 1e-9, block.title


def test_an_empty_block_takes_no_room_and_draws_nothing():
    metrics = _metrics()
    empty_table = ScheduleTable(title="X", columns=("A",), rows=())
    empty_notes = NoteBlock(title="Y", notes=())
    for block in (empty_table, empty_notes):
        b = SceneBuilder(name="t", units="in")
        assert emit_block(b, block, (0.0, 0.0), metrics) == 0.0
        assert not b.build().nodes
        assert block_extent(block, metrics) == (0.0, 0.0)


# --- the reflow ----------------------------------------------------------------


def _title_anchors(scene, titles) -> dict[str, tuple[float, float]]:
    return {node.content: node.anchor for node in scene.nodes
            if isinstance(node, Text) and node.content in titles}


def test_reflow_columns_read_top_to_bottom_then_left_to_right():
    """Six blocks, deliberately taller than the plan they sit beside."""
    metrics = _metrics()
    blocks = [ScheduleTable(title=f"TABLE {i}", columns=("MARK", "SIZE"),
                            rows=tuple((f"M{r}", "10\" W") for r in range(8)))
              for i in range(6)]
    plan = [(0.0, 0.0), (452.0, 1184.8)]
    b = SceneBuilder(name="t", units="in")
    emit_block_columns(b, blocks, plan, metrics)
    scene = b.build()
    anchors = _title_anchors(scene, {block.title for block in blocks})
    assert len(anchors) == len(blocks)
    order = [anchors[block.title] for block in blocks]
    assert len({x for x, _y in order}) > 1, "a stack this tall must reflow into columns"
    # Reading order: x never goes backwards, and inside one column y only descends.
    for (x0, y0), (x1, y1) in zip(order, order[1:], strict=False):
        assert x1 >= x0
        if x1 == x0:
            assert y1 < y0


def test_a_table_is_never_split_across_columns():
    """Every row of one table shares its table's column — the whole point of a *block*."""
    metrics = _metrics()
    b = SceneBuilder(name="t", units="in")
    emit_block_columns(b, [_TABLE, _NOTES, _TABLE, _NOTES], [(0.0, 0.0), (452.0, 600.0)],
                       metrics)
    xs = sorted({round(node.anchor[0], 6) for node in b.build().nodes
                 if isinstance(node, Text)})
    # One x per column, not one per row: rows are drawn as whole padded strings.
    assert 1 <= len(xs) <= 4


def test_a_longer_schedule_never_costs_the_plan_a_scale_step():
    """What the plan leaves no room for continues on a companion sheet, whole."""

    def sheet(rows: int):
        table = ScheduleTable("SLABS", ("MARK", "SIZE"),
                              tuple((f"M{r}", "10 in") for r in range(rows)))

        def build(_scale):
            b = SceneBuilder(name="t", units="in")
            b.add(Polyline(points=((0.0, 0.0), (480.0, 0.0), (480.0, 720.0), (0.0, 720.0)),
                           layer="S-GRID", closed=True))
            return b.build(), [table]

        return lay_out(build, ARCH_D)

    short, short_pages = sheet(3)
    long, long_pages = sheet(900)
    assert long.frame.scale_label == short.frame.scale_label
    assert len(short_pages) == 1 and len(long_pages) > 1
    runs = [(p.start, p.stop) for page in long_pages for p in page]
    assert runs[0][0] == 0 and runs[-1][1] == 900
    assert all(a[1] == b[0] for a, b in zip(runs, runs[1:], strict=False))


def test_the_paginator_loses_nothing_and_says_where_it_goes(catlin_model_ro):
    from matplotlib.figure import Figure

    from typehaus.emit.draw.schedules.paged_tables import draw_pieces, paginate, table_area
    from typehaus.emit.draw.sheet_spec import SheetSpec
    from typehaus.emit.draw.sheet_writer import compose_sheet

    words = [f"w{i:04d}" for i in range(9000)]
    pages = paginate([ScheduleTable("TALL", ("MARK", "TEXT"), (("A", " ".join(words)),)),
                      ScheduleTable("NONE HERE", ("MARK",), (), notes=("Still printed.",)),
                      ScheduleTable("NOTHING", ("MARK",), ())], ARCH_D)
    area, printed = table_area(ARCH_D), []
    for page in pages:
        fig = Figure(figsize=ARCH_D)
        draw_pieces(fig, page)
        printed += [t.get_text() for t in fig.texts]
        assert all(t.get_position()[1] * ARCH_D[1] >= area.y0 - 1e-6 for t in fig.texts)
        assert all(piece.bottom >= area.y0 - 1e-6 for piece in page)
    text = " ".join(printed)
    assert len(pages) > 1
    assert [w for w in text.split() if w.startswith("w0") or w.startswith("w8")] == [
        w for w in words if w[1] in "08"]
    assert "Still printed." in text and "NOTHING" not in text

    # A drawing with no extent still sends its schedules to the sheets after it.
    empty = SceneBuilder(name="t", units="in").build()
    scene, sheets = lay_out(lambda _s: (empty, [_TABLE]), ARCH_D)
    assert not sheets[0] and sheets[1]
    fig = compose_sheet(scene, SheetSpec("S-100", "T"), catlin_model_ro, size=ARCH_D)
    assert "Schedules continue on S-100.1" in {t.get_text() for t in fig.texts}
