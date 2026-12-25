"""Framing, the modeled frame and escape clearance are separate dimensions."""

import re
from dataclasses import replace

import pytest

from typehaus.checks.code.mn_residential.egress import _meets_r310_2_1
from typehaus.emit.draw.schedules.window_schedule import _frame_size_text
from typehaus.model.types import WindowType
from typehaus.quantities import inch
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.geometry_openings import opening_parts
from typehaus.resolve.model import ResolvedOpening
from typehaus.resolve.model_window_seat import WindowSeat, window_frame_dimensions


def test_escape_formula_tracks_installation_clearances_and_sill_rise():
    opening = ResolvedOpening(
        "window", "WIN", "W", "WT", inch(27).meters, inch(48).meters,
        inch(30).meters, 1, "window", False,
        window_seat=WindowSeat(inch(.645).meters, inch(.55).meters,
                               inch(.645).meters, 0))
    product = WindowType(
        tag="WT", width=inch(27), height=inch(48), operation="casement",
        net_clear_width_deduction=inch(5.81), net_clear_height_deduction=inch(4.85))
    assert not _meets_r310_2_1(opening, grade_floor=False, window_type=product)
    # A different installation that actually clears 20 inches can pass. No cached
    # RO-minus-half-inch clear opening may survive a seat edit.
    wider = replace(opening, window_seat=replace(opening.window_seat,
                                                jamb_inset_m=inch(.59).meters))
    assert _meets_r310_2_1(wider, grade_floor=False, window_type=product)
    assert not _meets_r310_2_1(replace(wider, sill_m=inch(44).meters),
                              grade_floor=False, window_type=product)
    assert not _meets_r310_2_1(replace(wider, window_seat=None),
                              grade_floor=False, window_type=product)


def test_schedule_frame_dimensions_match_the_rendered_frame(catlin_model_ro):
    windows = [o for o in catlin_model_ro.openings if o.kind == "window"]
    assert len(windows) == 40
    unresolved = []
    for opening in windows:
        dimensions = window_frame_dimensions(opening)
        if dimensions is None:
            unresolved.append(opening.tag)
            assert _frame_size_text(dimensions) == "Not resolved"
            continue
        width, height, sill = dimensions
        wall = catlin_model_ro.wall(opening.host_wall)
        _origin, tangent, _normal, _run = wall_frame(wall)
        frame = next(p for p in opening_parts(wall, opening, None) if p.key == "frame")
        stations = [x * tangent[0] + y * tangent[1]
                    for solid in frame.solids for x, y in solid.ring]
        assert max(stations) - min(stations) == pytest.approx(width), opening.tag
        assert max(s.z1_m for s in frame.solids) - min(s.z0_m for s in frame.solids) \
            == pytest.approx(height), opening.tag
        assert min(s.z0_m for s in frame.solids) == pytest.approx(wall.base_ref_z_m + sill)
        assert width < opening.width_m and height < opening.height_m
    assert unresolved == []


def test_ifc_window_sizes_follow_frames_and_keep_voids_at_rough_openings(
    catlin_model_ro, catlin_ifc_path,
):
    import ifcopenshell
    import ifcopenshell.util.element

    file = ifcopenshell.open(str(catlin_ifc_path))
    windows = {o.tag: o for o in catlin_model_ro.openings if o.kind == "window"}
    for window in file.by_type("IfcWindow"):
        opening = windows[window.Name]
        dimensions = window_frame_dimensions(opening)
        properties = ifcopenshell.util.element.get_psets(window)["TypeHaus_WindowDimensions"]
        assert properties["RoughOpeningWidth"] == pytest.approx(opening.width_m)
        assert properties["RoughOpeningHeight"] == pytest.approx(opening.height_m)
        if dimensions is None:
            assert window.OverallWidth is None and window.OverallHeight is None
            assert properties["FrameSizeResolved"] is False
            continue
        assert properties["FrameSizeResolved"] is True
        assert window.OverallWidth == pytest.approx(dimensions[0])
        assert window.OverallHeight == pytest.approx(dimensions[1])
        body = window.Representation.Representations[0].Items[0]
        assert body.Depth == pytest.approx(dimensions[1])
        void = window.FillsVoids[0].RelatingOpeningElement
        assert void.Representation.Representations[0].Items[0].Depth \
            == pytest.approx(opening.height_m)


def test_schedule_gives_rough_and_frame_sizes_and_the_openings_with_no_unit(catlin_model_ro):
    from typehaus.emit.draw.schedule_block import ScheduleTable
    from typehaus.emit.draw.schedules.openings import opening_tables

    tables = {t.title: t for t in opening_tables(catlin_model_ro, "window")
              if isinstance(t, ScheduleTable)}
    units, types = tables["WINDOW SCHEDULE"], tables["WINDOW TYPES"]
    assert all(len(row) == len(t.columns) for t in tables.values() for row in t.rows)
    count = units.columns.index("QTY")
    assert sum(int(row[count]) for row in units.rows) == 40
    assert "STAIR to GYM" in {row[0] for row in tables["WALL OPENINGS WITH NO WINDOW OR DOOR"].rows}
    room, rough = units.columns.index("ROOM"), units.columns.index("ROUGH OPENING")
    by_room = {row[room]: row for row in units.rows}
    assert by_room["BED 1"][rough] == "2'-3 1/2\" × 4'-0\""
    # A size's own spaces are no-break ones, so it never wraps inside a figure.
    frame = {row[0]: row[types.columns.index("FRAME SIZE")].replace("\u00a0", " ")
             for row in types.rows}
    assert frame[by_room["BED 1"][0]] == "2'-2 3/16\" × 3'-10 13/16\""
    # The house's own frame on the LP court face, not a buck through the foam.
    assert frame[by_room["SAUNA"][0]] == "1'-0 11/16\" × 1'-10 13/16\""


def test_starter_escape_windows_open_far_enough_and_a_short_one_would_say_so(starter_dir):
    from typehaus.emit.draw.schedules.openings import opening_tables
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    def escape_reads(model):
        tables = {t.title: t for t in opening_tables(model, "window")}
        units = tables["WINDOW SCHEDULE"]
        escape, clear = units.columns.index("ESCAPE"), units.columns.index("NET CLEAR")
        said = {(row[escape].partition(";")[0], row[clear].startswith("About "))
                for row in units.rows if row[escape] != "—"}
        open_items = tables.get("OPEN ITEMS ON THIS SHEET")   # none left, no table
        items = [row[1] for row in open_items.rows] if open_items else []
        return units, said, [text for text in items if "Escape windows too small" in text]

    model, _ = resolve(load_plan(starter_dir).plan)
    units, said, items = escape_reads(model)
    assert said == {("Yes", False)} and items == []
    # A column with nothing in it, and a dormer over a ceiling named for the room under it.
    assert not {"HEAD", "SILL"} & set(units.columns)
    assert "Attic above STUDY" in {row[units.columns.index("ROOM")] for row in units.rows}

    # No product chosen and one sister window with a published size: the estimate runs short.
    unchosen = {"product_ref": None, "net_clear_width_deduction": None,
                "net_clear_height_deduction": None}
    sized = {"net_clear_width": inch(21.6875), "net_clear_height": inch(41.8125)}
    library = model.plan.library
    library = library.model_copy(update={"window_types": tuple(
        t.model_copy(update={**unchosen, **(sized if t.tag == "WT-3048" else {})})
        if t.tag in ("WT-2748", "WT-3048") else t for t in library.window_types)})
    short = replace(model, plan=model.plan.model_copy(update={"library": library}))
    _units, said, items = escape_reads(short)
    assert said == {("Too small, open item", True), ("Yes", False)}
    assert len(items) == 1


def test_every_door_gap_prints_as_a_plain_hold(catlin_model_ro):
    """No resolver gap is lost from A-601, and none prints in the resolver's own words."""
    from typehaus.emit.draw.schedules.door_open_items import _HOLDS, said
    from typehaus.emit.draw.schedules.openings import opening_tables

    gaps = {message for o in catlin_model_ro.openings if o.is_door and o.doorway
            for message in o.doorway.unknown}
    asks = {said(catlin_model_ro, gap)[1] for gap in gaps}
    assert all(any(re.search(pattern, gap) for pattern, _w, _h in _HOLDS) for gap in gaps)
    tables = {t.title: t for t in opening_tables(catlin_model_ro, "door")}
    printed = " ".join(row[1] for row in tables["OPEN ITEMS ON THIS SHEET"].rows)
    assert all(ask in printed for ask in asks) and len(printed) < 900
    assert not re.search("XXXXW|supplier hold|await|evidence|datum", printed)


def test_a_building_elevation_window_takes_the_type_elevation_symbol():
    from typehaus.emit.draw.opening_symbols import window_operation
    from typehaus.model.enums import WindowOperation

    unstated = window_operation(WindowOperation.TILT_TURN, None, 0, 0, 2, 4)
    assert [line.points[1] for line in unstated] == [(1, 0)]  # hung at the sill only
    left = window_operation(WindowOperation.CASEMENT, "left", 0, 0, 2, 4)
    assert [line.points[1] for line in left] == [(0, 2)]


def test_orderable_size_rounds_down_and_never_past_the_envelope():
    from typehaus.resolve.model_window_seat import orderable_size

    step = inch(0.125)
    assert orderable_size(inch(26.125).meters, step) == pytest.approx(inch(26.125).meters)
    assert orderable_size(inch(26.125).meters - 1e-6, step) == pytest.approx(inch(26).meters)
    assert orderable_size(inch(26.21).meters, step) <= inch(26.21).meters
    assert orderable_size(inch(26.21).meters, None) == inch(26.21).meters


def _seat(width_in, height_in, product=None):
    from typehaus.resolve.flashing_config import FLASHING
    from typehaus.resolve.opening_flashing import OpeningFlashingFrame, window_seat

    # Mount at the back dam: a level pan, so the sill rise is buck + membrane alone.
    frame = OpeningFlashingFrame((0.0, 0.0), (1.0, 0.0), (0.0, 1.0), 0.0, 0.1,
                                 FLASHING.back_dam_strip_m, 0.2, True, inch(0.375).meters)
    opening = ResolvedOpening("window", "WIN", "W", "WT", inch(width_in).meters,
                              inch(height_in).meters, inch(30).meters, 1, "window", False)
    return replace(opening, window_seat=window_seat(opening, frame, FLASHING, product))


def test_seat_sizes_an_orderable_unit_inside_the_flashed_opening():
    product = WindowType(tag="WT", width=inch(27.5), height=inch(48), operation="casement",
                         frame_size_increment=inch(0.125),
                         minimum_rough_opening_allowance=inch(0.5))
    sized = _seat(27.5, 48, product)
    width, height, bottom = window_frame_dimensions(sized)
    # 48 - (3/8 buck + 0.060 pan membrane) - (3/8 + 0.020 head) - 1/2 = 46.67 -> 46 5/8.
    assert (width / .0254, height / .0254) == pytest.approx((26.125, 46.625))
    # Centred between the jambs; it still bears on the pan, so the head takes the slack.
    seat = sized.window_seat
    unsized = _seat(27.5, 48).window_seat
    assert seat.sill_rise_m == unsized.sill_rise_m
    assert 2 * seat.jamb_inset_m + width == pytest.approx(sized.width_m)
    assert seat.head_drop_m > unsized.head_drop_m
    assert bottom == pytest.approx(sized.sill_m + seat.sill_rise_m)


def test_the_larger_of_the_gaps_and_the_maker_allowance_governs_each_axis():
    def unit(allowance_in):
        product = WindowType(tag="WT", width=inch(27.5), height=inch(48),
                             minimum_rough_opening_allowance=inch(allowance_in))
        return window_frame_dimensions(_seat(27.5, 48, product))[:2]

    plain = window_frame_dimensions(_seat(27.5, 48))[:2]
    # 1/4" shims at both jambs already make 1/2" across; the head has only one 1/4" shim.
    assert unit(0.5)[0] == pytest.approx(plain[0])
    assert unit(0.5)[1] == pytest.approx(plain[1] - inch(0.25).meters)
    assert unit(1.0)[0] == pytest.approx(plain[0] - inch(0.5).meters)
    assert unit(0)[0] == pytest.approx(plain[0])


@pytest.mark.parametrize("update", [
    {"frame_size_increment": inch(0)},
    {"minimum_rough_opening_allowance": inch(-0.5)},
])
def test_orderable_size_fields_reject_nonsense(update):
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        WindowType(tag="WT", width=inch(27), height=inch(48), **update)


def test_profiled_metal_windows_have_four_terminated_sides(catlin_model_ro):
    # PBR ribs take the catalog jamb; BBD75 and corrugated keep the site-brake one.
    jambs = {"pbr-panel-24": "PBR_WINDOW_JAMB", "board-batten-24": "WINDOW_JAMB_CUSTOM",
             "corrugated-panel-24": "WINDOW_JAMB_CUSTOM"}
    windows = [opening for opening in catlin_model_ro.openings
               if opening.kind == "window" and opening.window_seat
               and opening.window_seat.metal_trim]
    assert len(windows) == 39
    for opening in windows:
        pieces = [solid for solid in catlin_model_ro.solids
                  if solid.category == "cladding_trim" and solid.host_ref == opening.tag]
        wall = catlin_model_ro.wall(opening.host_wall)
        (jamb,) = {jambs[layer.material_ref] for layer in wall.layers
                   if layer.function == "cladding"}
        # A rainscreen cavity over the head takes the K6 cap (the garage has none).
        from typehaus.resolve.rainscreen_closures import rainscreen_band

        cap = ["OPENING_HEAD_CAP"] if rainscreen_band(wall.layers) is not None else []
        assert sorted(solid.product for solid in pieces) == sorted([
            "OPENING_HEAD", *cap, jamb, jamb, "WINDOW_SILL_CUSTOM"])
        assert all(solid.body_mesh and solid.body_mesh.positions for solid in pieces)
