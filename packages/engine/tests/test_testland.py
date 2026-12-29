"""A house moved to a place that adopts the model codes alone says nothing of Minnesota.

Read: findings, checklist, permit set, calculations, handoff bundle, bill, one bid package,
schedule and inspections. Not read: the drawing packets and field pages, the other bid
packages and their summaries, priced estimates, the PDF, IFC and GLB of the bundle, the
bundle's drawings, `haus route`, millwork, countertop and order lists, and the viewer's
model payload beyond its findings.
"""

from __future__ import annotations

import json
import re
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
from fixtures.testland import ELSEWHERE, TESTLAND, as_testland
from typer.testing import CliRunner

from typehaus.checks import evaluate_permit_checklist
from typehaus.checks.code.residential.alarms import co_alarm_outside_sleeping_areas
from typehaus.checks.registry import CheckReport, book_of, run_checks
from typehaus.checks.run import build_context_from_model
from typehaus.cli.bid_render import package_markdown
from typehaus.emit.draw.view_index import ViewIndex
from typehaus.findings import Result
from typehaus.jurisdictions.books import MINNESOTA
from typehaus.jurisdictions.minnesota import MN_2020
from typehaus.model import ApplianceType
from typehaus.model.enums import Occupancy, Service
from typehaus.model.fixture_class import FixtureClass
from typehaus.preferences import load_preferences, resolve_profile
from typehaus.quantities import ft
from typehaus.resolve import resolve
from typehaus.schedule.locates import locate_dates
from typehaus.server.schedule_api import build_inspections_payload, build_schedule_payload
from typehaus.source import load_plan
from typehaus.takeoff.bid_package import build_bid_packages
from typehaus.takeoff.bom import bill_of_materials
from typehaus.takeoff.visit_state import VisitConstraint

#: What the starter's own plan says of the state it was drawn for.
_OWN_WORDS = (
    ("preferences.toml", '"mn-2020"', ""),
    ("plan/circuits.py", " (MN 1303.2402 subp. 6)", ""),
    ("plan/ducts.py", " (Minn. R. 1346)", ""),
    ("plan/window_wells.py", "; Minn. R. 1309.0404 Table R404.1.1(6)", ""),
)


def _elsewhere(text: str) -> list[str]:
    """The lines naming another place. A check's id is a name, not a citation."""
    return [line for line in text.splitlines()
            if ELSEWHERE.search(re.sub(r"\b[a-z_]+\.MN_\w+", "", line))]


def _renamed(house: Path, place: str) -> None:
    """The starter's copy at ``place``, without what its plan says of Minnesota."""
    for name, was, now in _OWN_WORDS:
        path = house / name
        text = path.read_text()
        assert was in text, name
        path.write_text(text.replace(was, place if name == "preferences.toml" else now))


@pytest.mark.slow
def test_a_house_file_alone_takes_the_house_to_a_place_the_engine_does_not_ship(
        starter_copy, tmp_path) -> None:
    """``jurisdiction.toml`` over ``model-2018``: 18 in of frost, 25 psf of ground snow."""
    import pypdf

    from typehaus.emit.draw import write_permit_set

    _renamed(starter_copy, '"piedmont"')
    (starter_copy / "jurisdiction.toml").write_text(
        'extends = "model-2018"\nname = "piedmont"\n\n[values]\nfrost_depth_in = 18\n')
    site = starter_copy / "plan/site.py"
    text = site.read_text()
    assert "ground_snow_load_psf=50.0" in text
    site.write_text(text.replace("ground_snow_load_psf=50.0", "ground_snow_load_psf=25.0"))

    model, found = resolve(load_plan(starter_copy).plan)
    preferences = load_preferences(starter_copy)
    report = run_checks(build_context_from_model(model, found, starter_copy, None, preferences))
    assert not _elsewhere("\n".join(
        f"{f.check_id}: {f.message} | {f.code_ref} | {f.fix_hint}"
        for f in (*report.findings, *report.suppressed)))
    assert not _elsewhere("\n".join(report.not_run_lines()))
    rafters = [f for f in report.findings if f.check_id == "structural.rafter_span"
               and f.authority.value == "prescriptive"]
    assert rafters and all(f.result is Result.PASS for f in rafters)
    assert any("read for the site's 25 psf" in f.message for f in rafters)
    assert any("18" in f.message and f.result is Result.PASS for f in report.findings
               if f.check_id == "structural.frost_depth")

    pdf = tmp_path / "set.pdf"
    write_permit_set(model, pdf, preferences=preferences, house_dir=starter_copy,
                     sets="full", report=report)
    sheets = "\n".join(page.extract_text() for page in pypdf.PdfReader(pdf).pages)
    assert "piedmont" in sheets and not _elsewhere(sheets)
    said = re.sub(r"\s+", " ", sheets)
    assert "(not graded here: piedmont does not adopt another state's own rules)" in said


@pytest.mark.slow
def test_no_finding_sheet_calculation_or_checklist_line_names_another_place(
        starter_copy, tmp_path) -> None:
    import pypdf

    from typehaus.cli.app import app
    from typehaus.emit.draw import write_permit_set

    _renamed(starter_copy, f'"{TESTLAND.name}"')
    with as_testland():
        loaded = load_plan(starter_copy)
        model, found = resolve(loaded.plan)
        preferences = load_preferences(starter_copy)
        report = run_checks(build_context_from_model(
            model, found, starter_copy, None, preferences))
        assert not _elsewhere("\n".join(
            f"{f.check_id}: {f.message} | {f.code_ref} | {f.fix_hint}"
            for f in (*report.findings, *report.suppressed)))
        assert not _elsewhere("\n".join(report.not_run_lines()))

        profile = resolve_profile(preferences)
        assert profile.name == TESTLAND.name
        lines = {item.label: item for item in evaluate_permit_checklist(report, profile).items}
        assert not _elsewhere("\n".join(f"{i.label}: {i.detail}" for i in lines.values()))
        # A rule of a book the place does not adopt never passes for it.
        for spec in profile.permit_items:
            if any(book_of(check) == MINNESOTA for check in spec.check_ids):
                assert lines[spec.label].result is Result.UNKNOWN, spec.label
        radon = lines["Passive radon control system"]
        assert radon.left_out and not radon.blocking
        assert radon.detail.startswith(f"not graded here: {TESTLAND.name} does not adopt")

        pdf = tmp_path / "set.pdf"
        write_permit_set(model, pdf, preferences=preferences, house_dir=starter_copy,
                         sets="full", report=report)
        sheets = "\n".join(page.extract_text() for page in pypdf.PdfReader(pdf).pages)
        assert not _elsewhere(sheets)
        assert TESTLAND.climate.table in sheets and "R-43" in sheets

        bundle = tmp_path / "bundle"
        ran = CliRunner().invoke(app, ["handoff", str(starter_copy), "--out", str(bundle),
                                       "--no-pdf", "--no-models", "--no-drawings"])
        assert ran.exit_code == 0, ran.output
        # The house's own notes speak of the state it was drawn for.
        sums = "\n".join(p.read_text() for p in sorted(bundle.rglob("*"))
                         if p.is_file() and "notes" not in p.parts)
        assert "seismic" in sums.lower() and not _elsewhere(sums)
        assert report.not_run_lines()[0] in (
            bundle / "calcs" / "05-scope-of-review.md").read_text()

        bom = bill_of_materials(model, preferences=preferences)
        assert not _elsewhere(json.dumps(bom, default=str, indent=0))
        package = build_bid_packages(model, bom, views=ViewIndex(refs={}))["framing"]
        assert not _elsewhere(package_markdown(package, loaded, False, None))
        for build in (build_schedule_payload, build_inspections_payload):
            payload = build(model, starter_copy, report.findings,
                            set_aside=report.suppressed)
            assert not _elsewhere(json.dumps(payload, default=str, indent=0))


@pytest.mark.parametrize(("rows", "result", "says"), [
    ({"fuel": "electric"}, Result.NOT_APPLICABLE, "nothing placed burns fuel"),
    ({"fuel": "propane"}, Result.FAIL, "no CO alarm"),
    ({"needs": frozenset({Service.GAS})}, Result.FAIL, "no CO alarm"),
    ({}, Result.UNKNOWN, "AP-1: the type states no fuel"),
])
@pytest.mark.parametrize("kind", [FixtureClass.RANGE, FixtureClass.CLOTHES_DRYER])
def test_an_appliance_that_may_burn_gas_is_never_read_as_electric(kind, rows, result, says):
    product = ApplianceType(tag="T", name="An appliance", footprint=(ft(2), ft(2)),
                            height=ft(3), fixture_class=kind, **rows)
    items = [SimpleNamespace(element_kind="Room", tag="RM-1", occupancy=Occupancy.BEDROOM),
             SimpleNamespace(element_kind="Appliance", tag="AP-1", type_ref="T")]
    ctx = SimpleNamespace(profile=TESTLAND, model=SimpleNamespace(rooms=[]), plan=SimpleNamespace(
        storeys=[SimpleNamespace(tag="main")], storey_elements=lambda _tag: items,
        all_elements=lambda: items,
        library=SimpleNamespace(equipment_types=(), appliance_types=(product,))))
    finding, = co_alarm_outside_sleeping_areas(ctx)
    assert finding.result is result and says in finding.message


def test_a_book_not_adopted_is_said_once_with_every_rule_it_left_out() -> None:
    line, = CheckReport(findings=[], not_run=[("code.a", MINNESOTA), ("code.b", MINNESOTA)]
                        ).not_run_lines()
    assert "code.a" in line and "code.b" in line and not _elsewhere(line)


def test_a_place_with_no_locate_law_dates_no_ticket() -> None:
    hold = VisitConstraint(label="locate", kind="locate", start="2026-05-04")
    assert TESTLAND.locate is None
    assert locate_dates(hold, TESTLAND.locate)[:2] == (None, None)
    assert all(locate_dates(hold, MN_2020.locate)[:2])


def test_citations_are_the_place_s_own() -> None:
    assert MN_2020.cite("UPC 402.5: 15 in") == "UPC 402.5 (Minn. R. 4714.0050): 15 in"
    assert TESTLAND.cite("UPC 402.5: 15 in") == "UPC 402.5: 15 in"
    assert replace(TESTLAND, citations=(("UPC", "Code"),)).cite("UPC 402.5") == "Code 402.5"
