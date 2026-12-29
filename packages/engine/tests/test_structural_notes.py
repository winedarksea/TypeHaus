"""S-001 — general structural notes.

The sheet replaces S-002, whose gate was "any specification section exists". On catlin
that printed one bullet; on a house with nothing authored it printed no sheet at all —
precisely the house that most needs one saying what is and is not known. So the first
thing these tests assert is that it is unconditional.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pytest
from _helpers import CATLIN

from typehaus.emit.draw.open_items import NOT_STATED
from typehaus.emit.draw.schedule_block import NoteBlock
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.schedules.structural_criteria import design_criteria_table
from typehaus.emit.draw.schedules.structural_materials import (
    concrete_table,
    footing_dowel_notes,
    spacing_table,
)
from typehaus.emit.draw.schedules.structural_notes import (
    structural_note_blocks,
    structural_specifications,
)
from typehaus.emit.draw.schedules.wood_framing import wood_table
from typehaus.emit.draw.sheets import build_sheet_index
from typehaus.jurisdictions import get_profile


@pytest.fixture(scope="module")
def profile():
    return get_profile("mn-2020")


def test_s001_is_in_the_set_unconditionally(catlin_sheet_index):
    sheets = {s.number: s.title for s in catlin_sheet_index()}
    assert sheets["S-001"] == "General structural notes"


def test_the_starter_house_gets_the_sheet_too(starter_dir):
    """The gate S-002 had is the bug: a bare house needs the sheet MORE, not less."""
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    model, _ = resolve(load_plan(starter_dir).plan)
    assert "S-001" in {s.number for s in build_sheet_index(model)}


def _lines(blocks) -> list[str]:
    return [line for b in blocks for line in (
        b.notes if isinstance(b, NoteBlock) else
        [*(r if isinstance(r, str) else " | ".join(r) for r in b.rows), *b.notes])]


def test_the_sheet_reads_as_drawing_notes(catlin_model_ro, profile):
    """No element or assembly tag, file name, check id or engine word prints."""
    import re

    from typehaus.preferences import load_preferences

    text = "\n".join(_lines(structural_note_blocks(catlin_model_ro, profile,
                                                   load_preferences(CATLIN))))
    for word in (".md", ".toml", "out/", "haus ", "PREFERENCES", "SOLVER", "this engine", "more)"):
        assert word not in text, word
    assert not re.findall(r"\b(?:RF|BM|PT|FT|SL|W|CN|FS)-[A-Z]+[-A-Z0-9]*\b", text)
    assert not re.findall(r"\b[A-Z0-9]+_[A-Z0-9_]+\b", text)


def test_the_criteria_print_the_wind_basis_the_calcs_used(catlin_model_ro, profile):
    """Through ``wind.wind_basis``, not off the site directly."""
    rows = dict(design_criteria_table(catlin_model_ro, profile).rows)
    assert rows["Wind"].startswith("115 mph ultimate, 3-second gust; Exposure B; Risk Category II")
    assert rows["Ground snow"] == "50 psf" and rows["Frost depth"] == '42"'


def test_only_the_jurisdictions_own_columns_print(catlin_model_ro, profile):
    """Weathering and ice barrier are the profile's; what nothing states is an open item."""
    from dataclasses import replace

    from typehaus.emit.draw.schedules.structural_notes import structural_open_items

    rows = dict(design_criteria_table(catlin_model_ro, profile).rows)
    assert rows["Concrete weathering"].startswith("Severe")
    bare = dict(design_criteria_table(catlin_model_ro, replace(
        profile, weathering="", ice_barrier="")).rows)
    assert not {"Concrete weathering", "Ice barrier under roofing"} & set(bare)
    items = " ".join(item.text for item in structural_open_items(catlin_model_ro, profile))
    assert "termite risk, flood hazard" in items
    assert "building official's approval first (Minn. R. 1300.0130, subp. 9.B)" in items


def test_the_air_freezing_index_prints_what_the_site_states(catlin_model_ro, profile):
    from dataclasses import replace

    from typehaus.emit.draw.schedules.structural_criteria import criteria_open_items

    plan = catlin_model_ro.plan
    site = plan.project.site.model_copy(update={"air_freezing_index_f_days": None})
    bare = replace(catlin_model_ro, plan=plan.model_copy(update={
        "project": plan.project.model_copy(update={"site": site})}))
    for model, cell, asked in ((catlin_model_ro, "3,000 °F-days", False),
                               (bare, "To be confirmed", True)):
        assert dict(design_criteria_table(model, profile).rows)["Air-freezing index"] == cell
        items = " ".join(item.text for item in criteria_open_items(model, profile))
        assert ("air-freezing index" in items) is asked


def test_a_late_truss_submittal_cites_the_house_s_own_rule(catlin_model_ro, profile):
    from dataclasses import replace

    from typehaus.emit.draw.roof_framing_level import roof_frame
    from typehaus.emit.draw.roof_framing_notes import roof_open_items
    from typehaus.emit.draw.schedules.engineering_schedule import _notes
    from typehaus.emit.draw.schedules.structural_notes import structural_open_items

    frame = roof_frame(catlin_model_ro, ["RF-GARAGE"])
    for place, said in ((replace(profile, deferral_rule="TEST-RULE"), "first (TEST-RULE)."),
                        (None, "approval first.")):
        printed = [" ".join(item.text for item in structural_open_items(catlin_model_ro, place)),
                   " ".join(item.text for item in roof_open_items(catlin_model_ro, frame, place)),
                   " ".join(_notes(catlin_model_ro, True, False, place))]
        assert all(said in text and "1300.0130" not in text for text in printed)


def test_flat_roof_snow_reads_ct_per_roof(catlin_model_ro, profile):
    """The unheated garage and open canopy are 42 psf at C_t 1.2, the house 35 at 1.0."""
    from typehaus.emit.draw.roof_framing_level import roof_frame
    from typehaus.emit.draw.roof_framing_notes import roof_framing_notes
    from typehaus.emit.draw.roof_framing_schedule import truss_schedule
    from typehaus.emit.draw.roofframingplan import build_roof_framing_plan
    from typehaus.emit.draw.structural_common import roof_snow_drift
    from typehaus.preferences import load_preferences

    prefs = load_preferences(CATLIN)
    rows = dict(design_criteria_table(catlin_model_ro, profile, prefs).rows)
    assert rows["Flat-roof snow, house roof"].startswith("35 psf")
    assert rows["Flat-roof snow, canopy roof and garage roof"].startswith("42 psf")
    frame = roof_frame(catlin_model_ro, ["RF-GARAGE"], prefs)
    garage = " ".join(roof_framing_notes(catlin_model_ro, frame, prefs))
    assert "Flat-roof 42 psf on the garage roof (Ct 1.2, unheated)" in garage
    assert "73.7" not in garage, "the canopy beams' average is not a truss load"
    # The drift reaches S-102 the way truss_reactions reads it (C5 #3).
    design = [row[-1] for row in truss_schedule(catlin_model_ro, frame).rows]
    # Gable truss at y 43.318 ft: 42 + 31.7 + 50.3 / 9.8 x (40.219 - 43.318) = 57.8
    # (notes/canopy_truss_criteria.md §1).
    assert design == ["57.8", "48.0", "42.0", "42.0"]
    roofs = {roof.tag: roof for roof in catlin_model_ro.roofs}
    assert roof_snow_drift(catlin_model_ro, roofs["RF-HOUSE"], prefs) is None
    # ...and one plan of both roofs marks where the drift ends.
    scene = build_roof_framing_plan(catlin_model_ro, ("RF-GARAGE", "RF-BW-CANOPY"),
                                    preferences=prefs)
    words = " ".join(getattr(n, "text", None) or getattr(n, "content", "") for n in scene.nodes)
    assert "SNOW DRIFT" in words


def test_a_silent_model_prints_not_stated_and_never_a_default(catlin_model, profile):
    """Decision #32. A missing value is a missing value, not zero and not a guess."""
    # ``Site``/``Project``/``PlanModel`` are pydantic (``model_copy``); ``ResolvedModel``
    # is a plain dataclass (``dataclasses.replace``). Getting that backwards raises.
    from dataclasses import replace

    site = catlin_model.plan.project.site
    bare = site.model_copy(update={"ground_snow_load_psf": None,
                                   "design_wind_speed_mph": None})
    project = catlin_model.plan.project.model_copy(update={"site": bare})
    plan = catlin_model.plan.model_copy(update={"project": project})
    rows = dict(design_criteria_table(replace(catlin_model, plan=plan), profile).rows)
    assert rows["Ground snow"] == rows["Wind"] == NOT_STATED
    assert not any("roof snow" in name for name in rows)


def test_the_concrete_table_groups_on_the_mix_not_the_assembly(catlin_model_ro):
    """Nineteen concrete assemblies, three mixes, each naming its pours by plan mark."""
    rows = concrete_table(catlin_model_ro).rows
    assert len(rows) == 3
    assert [row[1] for row in rows] == ["5,000 psi", "5,000 psi", "4,000 psi"]
    assert rows[0][7] == "Galvanized, ASTM A767", "the house's bar coating"
    assert "S8 to S10 on S-100; " in rows[0][-1], "each pour on the sheet that draws it"
    assert rows[0][-1].endswith("S2 to S7 on S-100.1; Driveway; Walks")


def test_the_unfooted_basement_verticals_say_why_there_is_no_dowel(catlin_model_ro, profile):
    """C3-E22: the verticals stop over a plain strip; the slab holds the base at SDC A."""
    [line] = footing_dowel_notes(catlin_model_ro, profile)
    assert line.startswith("Foundation wall FW2: no dowels into the footing.")
    assert line.endswith("Seismic Design Categories D0 to D2 only; this site is A.")


def test_the_framing_table_states_lumber_and_the_spacing_it_was_framed_at(catlin_model_ro):
    table = wood_table(catlin_model_ro)
    assert all(row[1][:2] in ("EW", "IW") for row in table.rows if "walls" in row[0])
    rows = [(row[0], *row[2:]) for row in table.rows]
    assert ("Exterior bearing walls", "2x6", '16" o.c.', "Double top",
            "SPF No. 2 or better") in rows
    assert all('" o.c.' in row[2] or row[2] == "—" for row in rows)
    assert ("Freestanding walls", "2x4", '16" o.c.', "Double top",
            "Treated southern yellow pine No. 2") in rows


def test_the_spacing_table_states_the_rule_and_leaves_the_parts_on_s602(catlin_model_ro):
    table = spacing_table(catlin_model_ro)
    assert any(row[1:4] == ("MASAZ", "Sill plate to concrete", "4' o.c.") for row in table.rows)
    assert table.notes == ("S-602 gives each part's fasteners.",)


def test_divisions_03_and_05_are_on_s001_and_not_on_a002(catlin_model_ro):
    """Say it once. A-002 takes the remainder rather than a second allow-list, so the
    two sheets still partition the sections between them."""
    from typehaus.emit.draw.schedules.architectural import specification_sections

    on_s001 = [title for title, _lines in structural_specifications(catlin_model_ro)]
    numbers = {number for number, _title, _lines in specification_sections(catlin_model_ro)}
    structural = {n for n in numbers if n[:2] in ("03", "05")}
    assert structural, "catlin authors at least one 03/05 section"
    assert {title[:8] for title in on_s001} == structural


def test_every_word_is_placed_and_no_line_overruns_its_column(catlin_model_ro, profile):
    from typehaus.emit.draw.paper import LEDGER
    from typehaus.emit.draw.schedules.paged_tables import paginate
    from typehaus.emit.draw.sheet_style import text_width

    blocks = structural_note_blocks(catlin_model_ro, profile)
    pieces = [p for page in paginate(blocks, LEDGER) for p in page]
    glyphs = [(p, g) for p in pieces for row in p.laid.rows[p.start:p.stop]
              for g in row.glyphs]
    for piece, glyph in glyphs:
        wide = text_width(glyph.text, glyph.role, piece.laid.pt)
        right = glyph.x + (wide if glyph.align == "left" else 0.0)
        assert right <= piece.laid.width + 0.01, glyph.text
    printed = "".join(g.text for _p, g in glyphs).replace(" ", "")
    for line in _lines(blocks):
        for word in line.replace("|", " ").split():
            assert word in printed, word


def test_the_sheet_composes_with_nothing_dropped(catlin_model_ro, profile, tmp_path):
    from matplotlib.backends.backend_pdf import PdfPages

    out = tmp_path / "s001.pdf"
    with PdfPages(out) as pdf:
        write_tables(pdf, catlin_model_ro, "S-001", "General structural notes",
                     structural_note_blocks(catlin_model_ro, profile))
    assert out.stat().st_size > 0
    plt.close("all")


def test_a_foundation_wall_is_named_for_what_it_is_laid_or_poured_in():
    """A house's own block, under a tag that names no material, is a block wall everywhere."""
    from types import SimpleNamespace as NS

    from typehaus.checks.advisory.energy_storage import _is_mass_noncombustible
    from typehaus.emit.draw.structural_words import support_words
    from typehaus.library.assemblies import FOUNDATION_WALL_8_INT, FOUNDATION_WALL_CMU_8
    from typehaus.library.materials import ALL_MATERIALS
    from typehaus.model.plan import Library

    block = next(m for m in ALL_MATERIALS if m.tag == "cmu")
    own = FOUNDATION_WALL_CMU_8.model_copy(update={"tag": "OWN", "layers": tuple(
        la.model_copy(update={"material_ref": "split-face-8"}) if la.material_ref == "cmu" else la
        for la in FOUNDATION_WALL_CMU_8.layers)})
    plan = NS(library=Library(
        materials=(*ALL_MATERIALS, block.model_copy(update={"tag": "split-face-8"})),
        assemblies=(own, FOUNDATION_WALL_CMU_8, FOUNDATION_WALL_8_INT)))
    said = [support_words(NS(plan=plan, wall=lambda _tag, a=a: NS(
        is_foundation=True, assembly=a.tag)), "W", {}) for a in plan.library.assemblies]
    assert said == ["Block wall", "Block wall", "Concrete wall"]
    assert any(_is_mass_noncombustible(plan, layer) for layer in own.layers)
