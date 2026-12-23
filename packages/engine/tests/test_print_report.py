"""The print report: what a set could not show as wanted, counted once and only if printed."""

from __future__ import annotations

import logging

import matplotlib

from typehaus.emit.draw.annotation_layout import LayoutDiagnostic
from typehaus.emit.draw.detail_clipped import report_clipped
from typehaus.emit.draw.floor_sheet.canvas import Canvas
from typehaus.emit.draw.print_report import (
    built_scene,
    collect_issues,
    on_sheet,
    on_view,
    report,
    worst_first,
)
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.view_sheet import draw_cell

LOG = logging.getLogger("test_print_report")
SIZE = (36.0, 24.0)


def _scene() -> Scene:
    canvas = Canvas(0.25)
    canvas.line([(0.0, 0.0), (96.0, 96.0)], "A-WALL")
    canvas.lose("3'-6\"", (0.0, 0.0, 48.0, 48.0), dimension_kind="setout")
    return Scene(name="plan", nodes=tuple(canvas.finished()), annotation_diagnostics=(
        LayoutDiagnostic("run-1", "label overlap", text="FW7", box=(0.0, 0.0, 24.0, 12.0)),
        LayoutDiagnostic("run-2", "outside viewport", text="F4", box=(90.0, 0.0, 120.0, 12.0))))


def test_a_scenes_issues_are_recorded_where_it_is_drawn_and_a_trials_are_not():
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    frame = Frame(paper=SIZE, viewport=(0.0, 0.0, 2.0, 2.0), center=(48.0, 48.0), scale=0.25,
                  scale_label="1/4\" = 1'-0\"")
    fig = plt.figure(figsize=SIZE)
    with collect_issues() as issues:
        report(LOG, "note", "measured", "while the set is planned")
        kept = built_scene(_scene)       # built before its sheet is drawn, as a cached one is
        with on_sheet("A-101"):
            built_scene(_scene)          # a trial at another scale
            with on_view("floor.main"):
                draw_cell(fig, kept, frame, (10.0, 5.0, 2.0, 2.0), SIZE, "A-101")
    plt.close(fig)
    assert {(i.sheet, i.view) for i in issues} == {("A-101", "floor.main")}
    assert [(i.kind, i.what) for i in worst_first(issues)] == [
        ("lost", "3'-6\""), ("lost", "F4"), ("overlap", "FW7")]
    assert issues[0].controlling and issues[0].crop == (10.0, 5.0, 11.0, 6.0)


def test_outside_a_print_an_issue_is_a_log_warning(caplog):
    built_scene(_scene)
    report(LOG, "lost", "K1", "no clear paper", "no clear paper for %s", "K1")
    assert [record.getMessage() for record in caplog.records] == [
        "plan: no clear paper for '3\\'-6\"'", "no clear paper for K1"]


def test_lettering_the_views_own_frame_cuts_is_lost():
    canvas = Canvas(0.25)
    canvas.text((48.0, 48.0), "WHOLE")
    canvas.text((94.0, 20.0), "CUT AT THE EDGE")
    canvas.text((400.0, 20.0), "ANOTHER VIEW'S")
    scene = Scene(name="plan", nodes=tuple(canvas.finished()))
    frame = Frame(paper=SIZE, viewport=(0.0, 0.0, 2.0, 2.0), center=(48.0, 48.0), scale=0.25,
                  scale_label="1/4\" = 1'-0\"")
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=SIZE)
    with collect_issues() as issues, on_sheet("A-101"):
        draw_cell(fig, scene, frame, (10.0, 5.0, 2.0, 2.0), SIZE, "A-101")
        report_clipped(fig, scene)
    plt.close(fig)
    assert [(i.kind, i.what) for i in issues] == [("lost", "CUT AT THE EDGE")]
