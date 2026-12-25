"""The library's ready-made standards: opt-in, usable as listed, and silent about ratings."""

from __future__ import annotations

from _box_plan import box_library, box_plan, box_roof
from _helpers import check_context

from typehaus import library as lib
from typehaus.checks.code.mn_residential.roofing import ice_barrier
from typehaus.findings import Result
from typehaus.model import WindowWell
from typehaus.resolve import resolve


def _plan(*extra):
    library = box_library(materials=lib.ALL_MATERIALS, assemblies=(
        lib.HOUSE_WALL_2X6_WITH_ZIPR, lib.HOUSE_ROOF_TRUSS_VENTED))
    return box_plan(box_roof(assembly="HOUSE_ROOF_TRUSS_VENTED"), *extra, library=library,
                    assembly="HOUSE_WALL_2X6_WITH_ZIPR")


def test_a_shingle_roof_reads_the_preset_only_when_it_is_listed() -> None:
    assert ice_barrier(check_context(_plan()))[0].result is Result.UNKNOWN
    listed = _plan(lib.ROOFING_ASPHALT_SHINGLE, lib.TRIM_PAINTED_1X4)
    assert ice_barrier(check_context(listed))[0].result is Result.PASS


def test_the_presets_name_library_stock_and_carry_a_uid() -> None:
    """The loader refuses an element with no uid, and a preset is listed as it is."""
    stock = {m.tag for m in lib.ALL_MATERIALS}
    refs = {v for k, v in lib.ROOFING_ASPHALT_SHINGLE.model_dump().items()
            if k.endswith("_material") and v}
    assert refs | {lib.TRIM_PAINTED_1X4.material_ref} <= stock
    assert all(s.uid for s in (lib.ROOFING_ASPHALT_SHINGLE, lib.TRIM_PAINTED_1X4,
                               lib.BLOCK_WELL_STANDARD, lib.VENEER_TIE_HB_213_2X))


def test_a_well_with_no_standard_is_told_of_the_library_one() -> None:
    well = WindowWell(uid="WW00000001", tag="WW-1", serves_opening="WN-1")
    _model, findings = resolve(_plan(well))
    found = next(f for f in findings if f.check_id == "integrity.window_well")
    assert "no WindowWellStandard" in found.message
    assert "BLOCK_WELL_STANDARD" in found.fix_hint
