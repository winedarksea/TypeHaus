"""One house holding one of each element kind no reference house authors.

Each must survive resolve, check, takeoff and ``haus render --view plan``, and reach an
output a person reads. ``test_every_element_kind_is_authored_somewhere`` keeps the list whole.
"""

from __future__ import annotations

import inspect
import json
import re
from functools import cache

import pytest
from _box_plan import box_library, box_plan, box_roof, resolved
from _helpers import CATLIN, REPO_ROOT, STARTER

import typehaus.library as catalog
import typehaus.model
from typehaus.checks import run_from_model
from typehaus.findings import Result
from typehaus.library.assemblies import ALL_ASSEMBLIES
from typehaus.library.decking import TREX_ENHANCE_BASICS_PRODUCT
from typehaus.library.transitions import GENERIC_TRANSITIONS
from typehaus.model import (
    Circuit,
    DetailAnnotation,
    Dowel,
    EaveSoffit,
    GlazingPanel,
    GlazingTrim,
    GridAxis,
    KneeBrace,
    LoadManagement,
    Post,
    RoofFramingStandard,
    SlatScreen,
    StairFramingStandard,
    StrapBrace,
    Wedge,
    ft,
    inch,
    pt,
)
from typehaus.model.base import Element
from typehaus.takeoff.bom import bill_of_materials

_ROOF, _WALL = "HOUSE_ROOF_TRUSS_VENTED", "HOUSE_WALL_2X6_WITH_ZIPR"
_EAVE = f"wall_roof:{_ROOF}|{_WALL}"


def _uid(prefix: str, n: int = 1) -> str:
    return f"{prefix}{n:0{10 - len(prefix)}d}"


def _rect(x, y, w, h):
    return tuple(pt(ft(a), ft(b)) for a, b in ((x, y), (x + w, y), (x + w, y + h), (x, y + h)))


def _line(y, x0, x1):
    return pt(ft(x0), ft(y)), pt(ft(x1), ft(y))


def _elements() -> tuple:
    post = Post(uid=_uid("PT"), tag="PT-1", position=pt(ft(26), ft(0)), height=ft(9, 3),
                assembly="POST_KDAT")
    return (
        post,
        GridAxis(uid=_uid("GA"), tag="GA-1", position=pt(ft(0), ft(0)), direction="y",
                 label="ZQ7"),
        KneeBrace(uid=_uid("KB"), tag="KB-1", position=post.position, soffit_elevation=ft(8, 5),
                  leg=ft(2), axis="x", member="2x6", post_size="6x6", connector="KBS1Z",
                  connects=("PT-1",)),
        StrapBrace(uid=_uid("SB"), tag="SB-1", start=pt(ft(0), ft(0)), start_elevation=ft(1),
                   end=pt(ft(8), ft(0)), end_elevation=ft(8), product="CS16",
                   width=inch(1.25), gauge=16, fasteners_each_end=8),
        SlatScreen(uid=_uid("SS"), tag="SS-1", start=pt(ft(26), ft(4)), end=pt(ft(34), ft(4)),
                   base_elevation=ft(0), height=ft(6), slat_face=inch(1.5),
                   slat_depth=inch(3.5), clear_gap=inch(3.5), assembly="POST_KDAT",
                   supported_by="W-1"),
        GlazingPanel(uid=_uid("GP"), tag="GP-1", outline=_rect(26, 8, 6, 4),
                     thickness=inch(0.63), top_elevation=ft(9),
                     assembly="GLAZED_WALL_MULTIWALL_16MM"),
        GlazingTrim(uid=_uid("GT"), tag="GT-1", path=_line(8, 26, 32), top_elevation=ft(9),
                    depth=inch(1), thickness=inch(1), material="aluminum", host_ref="GP-1"),
        EaveSoffit(uid=_uid("ES"), tag="ES-1", path=_line(-0.5, -1, 21), top_elevation=ft(9),
                   depth=inch(0.5), thickness=inch(12), material="PVC", host_ref="RF",
                   vented=True, net_free_area_in2_per_ft=9.0),
        Wedge(uid=_uid("WG"), tag="WG-1", position=pt(ft(26), ft(16)), base_elevation=ft(9),
              run=ft(3), rise=inch(1.5)),
        Dowel(uid=_uid("DW"), tag="DW-1", position=pt(ft(30), ft(16)), length=inch(18),
              diameter=inch(0.625), elevation=ft(-1), count=3, spacing=inch(12),
              foam_thickness=inch(2), foam_height=inch(8), foam_length=ft(3)),
        RoofFramingStandard(uid=_uid("RS"), tag="STD-ROOF", outlooker_member="2x6"),
        DetailAnnotation(uid=_uid("DA"), tag="DA-1", condition_key=_EAVE, kind="note",
                         anchor_uid="W000000001", anchor_face="stud:ext",
                         offset=pt(inch(2), inch(2)), text="ZQNOTE"),
    )


#: Authored in the library rather than on a storey.
def _load_management() -> LoadManagement:
    return LoadManagement(uid=_uid("LM"), tag="LM-1", managed_circuits=("C-1", "C-2"),
                          max_simultaneous_va=5000, strategy="noncoincident",
                          source="interlock")


@cache
def _model():
    circuits = tuple(Circuit(uid=_uid("CK", i), tag=f"C-{i}", panel_ref="ED-P", breaker_amps=30,
                             poles=2, load_va=5000, description="dryer") for i in (1, 2))
    library = box_library(materials=catalog.ALL_MATERIALS, assemblies=ALL_ASSEMBLIES,
                          products=(TREX_ENHANCE_BASICS_PRODUCT,), circuits=circuits,
                          load_managements=(_load_management(),),
                          transitions=GENERIC_TRANSITIONS)
    return resolved(box_plan(box_roof(assembly=_ROOF), *_elements(), library=library,
                             assembly=_WALL))


@cache
def _bom():
    return bill_of_materials(_model())


@cache
def _report():
    return run_from_model(_model(), [])


def _sections(tag: str) -> set[str]:
    return {name for name, rows in _bom().items() if tag in json.dumps(rows, default=str)}


def test_the_sink_checks_takes_off_and_renders_a_plan(tmp_path) -> None:
    from typehaus.emit.draw import render_views

    assert _report().findings and _bom()["framing"]
    [plan] = render_views(_model(), tmp_path, view="plan", fmt="svg")
    assert plan.stat().st_size


@pytest.mark.parametrize("tag, section", [
    ("PT-1", "structural_solids"), ("KB-1", "hardware"), ("SB-1", "hardware"),
    ("SS-1", "structural_solids"), ("GP-1", "glazing_panels"), ("GT-1", "glazing_trim"),
    ("ES-1", "edge_trim"), ("DW-1", "structural_solids"),
])
def test_the_element_is_billed(tag: str, section: str) -> None:
    assert section in _sections(tag)


def test_a_wedge_is_cut_from_its_stock() -> None:
    [brace] = [b for b in _model().braces if b.tag == "WG-1"]
    assert [m.profile for m in brace.members] == ["2x4"]
    assert any(r["category"] == "blocking" and r["profile"] == "2x4" for r in _bom()["framing"])


def test_a_grid_axis_loads() -> None:
    assert _model().plan.by_tag("GA-1").label == "ZQ7"


@pytest.mark.xfail(strict=True, reason="GridAxis is drawn by nothing: no resolve, emit, "
                   "takeoff or check module reads it")
def test_a_grid_axis_is_drawn(tmp_path) -> None:
    from typehaus.emit.draw import render_views

    [plan] = render_views(_model(), tmp_path, view="plan", fmt="svg")
    assert "ZQ7" in plan.read_text()


def test_a_roof_framing_standard_picks_the_outlooker_stock() -> None:
    (roof,) = _model().roofs
    assert {m.profile for m in roof.members if m.category == "outlooker"} == {"2x6"}


def test_a_detail_annotation_prints_on_its_detail() -> None:
    from typehaus.emit.draw.details import build_detail, derive_detail_slices

    [eave] = [d for d in derive_detail_slices(_model()) if d.key == _EAVE]
    scene, _ = build_detail(_model(), eave)
    assert any("ZQNOTE" in str(getattr(n, "content", "")) for n in scene.nodes)


def test_a_load_management_is_credited_in_the_service_load() -> None:
    assert any(f.result is Result.PASS and "LM-1" in f.message and "5000 VA" in f.message
               for f in _report().findings)


def test_a_stair_framing_standard_picks_the_landing_stock() -> None:
    from _stair_house import stair_of, stair_plan

    standard = StairFramingStandard(uid=_uid("SF"), tag="STD-STAIR", landing_member="2x10")
    model = resolved(stair_plan(standard))
    profiles = {m.profile for m in stair_of(model, "ST-LEVEL").members}
    assert "2x10" in profiles and "2x8" not in profiles
    assert any(r["profile"] == "2x10" for r in bill_of_materials(model)["framing"])


def test_every_element_kind_is_authored_somewhere() -> None:
    """A new element kind that no house writes goes in the sink above."""
    kinds = {name for name, cls in vars(typehaus.model).items()
             if inspect.isclass(cls) and issubclass(cls, Element) and cls is not Element}
    sources = (CATLIN / "plan", CATLIN / "params", STARTER / "plan",
               REPO_ROOT / "packages/engine/src/typehaus/library")
    written = {name for root in sources for path in root.rglob("*.py")
               for name in re.findall(r"\b(\w+)\(", path.read_text())}
    sink = {type(e).__name__ for e in (*_elements(), _load_management())}
    assert kinds - written - sink == {"StairFramingStandard"}  # has its own test above
