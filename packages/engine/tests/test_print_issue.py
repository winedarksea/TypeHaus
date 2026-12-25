"""What a printed set says about its seals, and how a reader moves through its PDF."""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.checks.permit import PermitChecklist, PermitChecklistItem
from typehaus.emit.draw.issue_status import engineering_line, open_items
from typehaus.emit.draw.pdf_navigation import add_link, add_navigation, collect_links
from typehaus.emit.draw.pdf_reduce import reduce_pdf
from typehaus.emit.draw.pdf_split import split_set
from typehaus.engineering.fingerprint import Freshness
from typehaus.findings import Authority, Result, failed, passed

INDEX = [("G-001", "Cover sheet"), ("A-101", "Main floor plan"), ("A-601", "Doors / windows")]


def _item(label: str, item: str, seal: Freshness, result: Result = Result.PASS, plain: str = ""):
    return PermitChecklistItem(label, result, "", ("x",), True, Authority.ENGINEERED,
                               (item,), seal, plain=plain)


def test_the_engineering_line_claims_a_seal_only_past_both_gates():
    wall = _item("Retaining walls outside the prescriptive path", "retaining_wall/W-1",
                 Freshness.UNSEALED, plain="Retaining walls")
    truss = _item("Uplift connection capacity", "rafter/RF-1", Freshness.UNSEALED)
    draft = PermitChecklist("p", (wall, truss))
    assert engineering_line(draft, sealed_print=True) == (
        "ENGINEERING NOT SEALED - 2 ITEMS TO SEAL, SEE G-001")
    items = open_items(draft)
    assert items.to_seal == ("Retaining walls",) and len(items.maker) == 1

    sealed = PermitChecklist("p", (_item("w", "retaining_wall/W-1", Freshness.FRESH),))
    assert engineering_line(sealed, sealed_print=True) == "ENGINEERING SEALED - SEE G-001"
    assert "NOT ON THIS PRINT" in engineering_line(sealed)
    stale = PermitChecklist("p", (_item("w", "retaining_wall/W-1", Freshness.STALE),))
    assert "OUT OF DATE" in engineering_line(stale, sealed_print=True)
    failing = PermitChecklist("p", (_item("w", "retaining_wall/W-1", Freshness.FRESH,
                                          Result.FAIL),))
    assert "NOT COMPLETE - 1 CODE ITEM " in engineering_line(failing, sealed_print=True)


def test_a_stale_seal_shows_beside_an_unsealed_item():
    from types import SimpleNamespace

    from typehaus.checks.permit import _seal_state

    states = {"a/1": Freshness.UNSEALED, "a/2": Freshness.STALE}
    report = SimpleNamespace(engineering={key: key for key in states}, engineering_register=(
        SimpleNamespace(freshness=lambda key: (states[key], None))))
    seal, _signoff, seen = _seal_state(tuple(states), report)
    assert seal is Freshness.UNSEALED
    mixed = PermitChecklist("p", (PermitChecklistItem(
        "Walls", Result.PASS, "", ("x",), True, Authority.ENGINEERED, tuple(states), seal,
        None, seen),))
    assert not mixed.sealed and "OUT OF DATE" in engineering_line(mixed)
    items = open_items(mixed)
    assert items.to_seal == ("Walls (seal out of date)",)
    assert "given before the design changed" in items.seal_note
    assert "No licensed engineer" not in items.seal_note


def _checklist(findings, suppressed=(), **line):
    from typehaus.checks import evaluate_permit_checklist
    from typehaus.checks.registry import CheckReport
    from typehaus.jurisdictions import DEFAULT_PROFILE_NAME, PermitItemSpec, get_profile

    profile = replace(get_profile(DEFAULT_PROFILE_NAME),
                      permit_items=(PermitItemSpec("Stairs", ("code.stair",), **line),))
    return evaluate_permit_checklist(
        CheckReport(list(findings), suppressed=list(suppressed)), profile)


def test_a_suppressed_finding_leaves_its_line_open_and_not_gating():
    ok, bad = passed("code.stair", "fine", ("A",)), failed("code.stair", "steep", ("B",))
    checklist = _checklist([ok], [bad])
    line = checklist.items[0]
    assert (line.result, line.blocking, line.set_aside) == (Result.UNKNOWN, False, 1)
    assert line.detail.startswith("1 finding set aside by the house") and checklist.ok
    items = open_items(checklist)
    assert items.other == items.set_aside == ("Stairs: 1 result set aside",)
    # An engineered one is listed once, with the items to seal, sealed or not.
    for seal in (Freshness.UNSEALED, Freshness.FRESH):
        wall = PermitChecklist("p", (replace(
            _item("Walls", "retaining_wall/W-1", seal, Result.UNKNOWN), blocking=False,
            set_aside=1),))
        items = open_items(wall)
        assert items.to_seal == items.set_aside == ("Walls: 1 result set aside",)
        assert not items.other and not items.unresolved
        assert "1 ITEM TO SEAL" in engineering_line(wall)
    # What is still open beside it gates as before, and a suppressed PASS sets nothing aside.
    assert not _checklist([bad], [bad]).ok
    assert _checklist([ok], [ok]).items[0].result is Result.PASS


def test_a_line_prints_in_the_words_and_names_the_closer_its_place_gives_it():
    from typehaus.emit.draw.open_item_checks import _line

    bad = failed("code.stair", "steep", ("B",))
    items = open_items(_checklist([bad], plain="The stairs", closed_by="Stair maker, by May"))
    assert items.unresolved == ("The stairs",)
    row = _line("The stairs", items)
    assert (row.text, row.who) == ("The stairs. Not settled yet.", "Stair maker, by May")
    assert _line("Stairs", open_items(_checklist([bad]))).who == "Designer"


def test_a_line_for_a_thing_the_house_lacks_is_not_listed():
    from typehaus.checks import evaluate_permit_checklist
    from typehaus.checks.registry import CheckReport
    from typehaus.jurisdictions import DEFAULT_PROFILE_NAME, get_profile

    def listed(**report) -> bool:
        checklist = evaluate_permit_checklist(
            CheckReport(**{"findings": [], **report}), get_profile(DEFAULT_PROFILE_NAME))
        return "Spa or hot tub" in [item.label for item in checklist.items]

    ran = ("code.NEC_680_spa",)
    assert not listed(ran=ran)
    assert listed()   # nobody looked: an open question, not an absent spa
    assert listed(ran=ran, findings=[passed("code.NEC_680_spa", "on a GFCI")])


def test_the_catch_all_line_names_every_check_with_an_error():
    errors = [failed("integrity.beam", "floats"), failed("electrical.standby", "short"),
              failed("electrical.standby", "short again")]
    line = _checklist([passed("code.stair", "fine"), *errors]).items[-1]
    assert line.result is Result.FAIL and line.blocking
    assert line.detail == "electrical.standby, integrity.beam: floats (and 2 more)"
    aside = _checklist([passed("code.stair", "fine")], errors).items[-1]
    assert (aside.result, aside.blocking, aside.set_aside) == (Result.UNKNOWN, False, 3)


def test_the_cover_repeats_the_title_blocks_engineering_line(catlin_model_ro, monkeypatch):
    import matplotlib.pyplot as plt

    from typehaus.checks.registry import Preferences
    from typehaus.emit.draw.cover_sheets import plan_cover
    from typehaus.emit.draw.schedules.cover import _status_block
    from typehaus.emit.draw.title_block import set_issue_status
    from typehaus.preferences import resolve_profile

    sealed = PermitChecklist("p", (_item("w", "retaining_wall/W-1", Freshness.FRESH),))
    monkeypatch.setattr("typehaus.checks.evaluate_permit_checklist", lambda *_: sealed)
    with set_issue_status("ISSUED FOR PERMIT · SEALED",
                          engineering_line(sealed, sealed_print=True)):
        plan = plan_cover(catlin_model_ro, resolve_profile(Preferences()), None, (36.0, 24.0),
                          [("A-101", "Main floor plan")])
        fig, ax = plt.subplots()
        _status_block(ax, (0.0, 0.0, 8.0, 3.0), plan.items, plan)
        said = [text.get_text() for text in ax.texts]
        plt.close(fig)
    assert said[:2] == ["ISSUED FOR PERMIT", "ENGINEERING SEALED"]
    assert not any("NOT ON THIS PRINT" in text for text in said)


@pytest.fixture
def blank_set() -> bytes:
    from io import BytesIO

    from pypdf import PdfWriter

    writer = PdfWriter()
    for _ in INDEX:
        writer.add_blank_page(36 * 72, 24 * 72)
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


def test_navigation_follows_the_sheets_onto_reduced_paper(blank_set, tmp_path):
    from pypdf import PdfReader

    path = reduce_pdf(blank_set, (17.0, 11.0), tmp_path / "set.pdf")
    with collect_links() as links:
        add_link("G-001", (1.0, 2.0, 3.0, 4.0), "A-601")
        add_link("G-001", (1.0, 2.0, 3.0, 4.0), "E-999")
    add_navigation(path, INDEX, links, (36.0, 24.0))
    reader = PdfReader(path)
    assert reader.page_labels == [number for number, _ in INDEX]
    assert [item.title for item in reader.outline if not isinstance(item, list)] == [
        "General", "Architectural"]
    (note,) = (ref.get_object() for ref in reader.pages[0]["/Annots"])
    k = 11.0 / 24.0
    inset = (17.0 - 36.0 * k) / 2.0
    assert [float(v) / 72.0 for v in note["/Rect"]] == pytest.approx(
        [inset + k, 2 * k, inset + 3 * k, 4 * k], abs=1e-3)


def test_split_reports_strays_and_refuses_a_repeated_number(blank_set, tmp_path):
    path = tmp_path / "set.pdf"
    path.write_bytes(blank_set)
    folder = tmp_path / "set"
    split_set(path, INDEX, folder)
    folder.with_name("set.json").write_text("{broken")
    again = split_set(path, [*INDEX[:2], ("A-601", "Door schedule")], folder)
    assert again.unlisted == ("A-601 Doors - windows.pdf",)
    assert (folder / again.unlisted[0]).exists()
    with pytest.raises(ValueError, match="A-101"):
        split_set(path, [*INDEX[:2], INDEX[1]], folder)


def test_split_names_are_safe_and_a_moved_one_is_reported(blank_set, tmp_path):
    path = tmp_path / "set.pdf"
    path.write_bytes(blank_set)
    folder = tmp_path / "sheets-pdf" / "set"
    first = split_set(path, INDEX, folder)
    assert first.names["A-601"] == "A-601 Doors - windows.pdf" and not first.renamed
    (folder / "mine.pdf").write_bytes(b"kept")
    again = split_set(path, [*INDEX[:2], ("A-601", "Door schedule")], folder)
    assert again.renamed == (("A-601 Doors - windows.pdf", "A-601 Door schedule.pdf"),)
    assert sorted(f.name for f in folder.iterdir()) == [
        "A-101 Main floor plan.pdf", "A-601 Door schedule.pdf", "G-001 Cover sheet.pdf",
        "mine.pdf"]
