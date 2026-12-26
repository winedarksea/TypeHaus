"""The structural series as a set: its index, its determinism, DXF, and the hardware sheet."""

from __future__ import annotations

from pathlib import Path

import pytest

from typehaus.emit.draw.foundationplan import build_foundation_plan
from typehaus.emit.draw.framingplan import build_framing_plan
from typehaus.emit.draw.roofframingplan import build_roof_framing_plan

pytestmark = pytest.mark.slow


def test_sheet_index_keeps_one_structural_series(catlin_sheet_index):
    sheets = {sheet.number: sheet.title for sheet in catlin_sheet_index()}
    assert sheets["S-100"] == "Foundation plan"
    assert any(number.startswith("S-101") for number in sheets)
    assert sheets["S-102.1"].endswith("roof framing plan")
    assert sheets["S-601"] == "Framing schedule / bill of materials"


def test_structural_scenes_are_deterministic(catlin_model):
    for scene_a, scene_b in (
        (build_foundation_plan(catlin_model), build_foundation_plan(catlin_model)),
        (build_framing_plan(catlin_model, "second"),
         build_framing_plan(catlin_model, "second")),
        (build_roof_framing_plan(catlin_model, "RF-HOUSE"),
         build_roof_framing_plan(catlin_model, "RF-HOUSE")),
    ):
        assert scene_a.to_json() == scene_b.to_json()


def test_structural_sheets_round_trip_to_dxf(catlin_model, tmp_path: Path):
    import ezdxf

    from typehaus.emit.draw.dxf_writer import write_dxf

    for name, scene in (("s100", build_foundation_plan(catlin_model)),
                        ("s101", build_framing_plan(catlin_model, "second")),
                        ("s102", build_roof_framing_plan(catlin_model, "RF-HOUSE"))):
        document = ezdxf.readfile(write_dxf(scene, tmp_path / f"{name}.dxf"))
        assert document.units == 1
        assert "A-ANNO-TABL" in {layer.dxf.name for layer in document.layers}


def test_the_hardware_schedule_is_in_the_index(catlin_sheet_index):
    """S-602 must appear in the index, or the derived hardware counts reach no reader.

    ``hardware_takeoff`` produced screw, anchor and connector quantities that the lumber
    cut list on S-601 structurally cannot carry (a screw has no cut length), and they were
    reaching the CLI only.
    """
    sheets = {spec.number: spec for spec in catlin_sheet_index()}
    assert "S-602" in sheets
    assert "schedule.hardware" in [view.id for view in sheets["S-602"].views]
    # A schedule page composes tables directly rather than building a Scene.
    assert sheets["S-602"].page is not None and sheets["S-602"].scene is None


def test_hardware_schedule_renders_every_derived_row(catlin_model, tmp_path: Path):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.backends.backend_pdf import PdfPages

    from typehaus.emit.draw.schedules.hardware_schedule import hardware_tables
    from typehaus.emit.draw.schedules.paged_tables import write_tables
    from typehaus.takeoff import hardware_takeoff

    hardware = hardware_takeoff(catlin_model)
    assert hardware, "catlin must derive hardware for this sheet to mean anything"
    # Every row needs the rule behind it — a hardware count nobody can check is not a
    # schedule. The permit sheet no longer prints it (C7-E1); takeoff and bids still do.
    assert all(row["basis"] for row in hardware)

    out = tmp_path / "s104.pdf"
    with PdfPages(out) as pdf:
        write_tables(pdf, catlin_model, "S-602", "Connection hardware schedule",
                     hardware_tables(catlin_model))
    assert out.stat().st_size > 0


def test_a_complete_part_number_without_digits_is_not_an_open_size():
    from types import SimpleNamespace

    from typehaus.emit.draw.hardware_marks import HANGER, HardwareItem
    from typehaus.emit.draw.schedules.hardware_schedule import _open_items

    items = [HardwareItem(part=part, name=part, manufacturer="Simpson Strong-Tie", unit="each",
                          family=HANGER, mark=part, count=1) for part in ("LSCZ", "HUC", "LUS")]
    text = " ".join(item.text for item in _open_items(SimpleNamespace(plan=None), items))
    assert "(LSCZ)" not in text
    assert "(HUC)" in text and "(LUS)" in text
