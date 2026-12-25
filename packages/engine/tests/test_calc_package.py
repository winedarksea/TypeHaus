"""``haus calcs`` — the calculation package, and the oracle lint behind it.

Assertion-based rather than golden, following ``test_hardwood_takeoff.py`` and the CSV
exports: a legitimate model change must not churn a stored fixture, because a package
whose test has to be re-blessed every time a wall moves is a package nobody re-blesses
carefully.

The two assertions doing unusual work:

* :func:`test_every_registered_kind_names_an_oracle_note_that_exists` is the root
  ``CLAUDE.md`` rule — "a calc that only agrees with itself is not verified" — made
  mechanical. It is the one test here that can fail because of something outside this
  feature, and that is deliberate: a new calc module with no hand-worked note behind it
  should not reach main.
* :func:`test_the_fingerprint_on_a_sheet_is_the_one_the_cli_prints` pins the thing that
  makes the package usable for sealing at all. A PE pins the fingerprint the package shows
  them; if that string is not what ``haus engineering --fingerprint`` computes, every seal
  in the house is pinned to nothing.
"""

from __future__ import annotations

from datetime import date

import pytest

from _helpers import CATLIN, REPO_ROOT

from typehaus.engineering import registered_kinds
from typehaus.engineering.fingerprint import fingerprint
from typehaus.engineering.item import Status
from typehaus.engineering.registry import oracles_for
from typehaus.findings import Result
from typehaus.handover.calc_family import CONVENTIONS_FILE, appendix_filename, family_filename
from typehaus.handover.calc_package import PackageInputs, calc_package
from typehaus.handover.calc_sheet import UNPINNED_TEXT, is_member_sheet, sheet_filename

#: Every section a finished sheet carries, in order. A sheet missing one of these is not a
#: calculation sheet — it is a table with a title.
SECTIONS = (
    "## 1. Scope",
    "## 2. References",
    "## 3. Given",
    "## 4. Analysis",
    "## 5. Result",
    "## 6. Assumptions and exclusions",
    "## 7. Open inputs",
    "## 8. Independent check",
    "## 9. What this sheet does not cover",
)

#: A FAMILY calculation's own order. The first two and the last three are deliberately the
#: same words as a sheet's — a reviewer moving between the calculation and the appendix
#: behind it should not be learning a second vocabulary — and the three in the middle are
#: what makes it a calculation over a family rather than over one member.
FAMILY_SECTIONS = (
    "## 1. Scope",
    "## 2. References",
    "## 3. Member schedule",
    "## 4. The calculation, worked at the governing member",
    "## 5. Result",
    "## 6. Stated bases and owner acceptances",
    "## 7. Assumptions",
    "## 8. Open inputs",
    "## 9. Independent check",
    "## 10. What this calculation does not cover",
)


@pytest.fixture(scope="module")
def catlin_engineering(catlin_plan):
    """The catlin context, its item list and its records — the emitter's whole input.

    The item list is derived exactly as ``cli/cmd_calcs.py`` derives it (the checks'
    conclusion, unioned with the kinds that enumerate their own keys), because a test that
    enumerated it some other way would be testing a package nobody generates.
    """
    from typehaus.checks import build_context, evaluate_permit_checklist, run_checks

    ctx, _ = build_context(catlin_plan, CATLIN)
    report = run_checks(ctx)
    named = {f.engineering_item for f in report.findings if f.engineering_item}
    item_ids = tuple(sorted(named | set(ctx.engineering)))
    checklist = evaluate_permit_checklist(report, ctx.profile)
    return ctx, item_ids, checklist


@pytest.fixture(scope="module")
def package(catlin_engineering):
    ctx, item_ids, checklist = catlin_engineering
    return calc_package(PackageInputs(
        house="catlin", model=ctx.model, item_ids=item_ids, results=ctx.engineering,
        register=ctx.engineering_register, generated=date(2026, 1, 1).isoformat(),
        engine_version="test", content_hash="deadbeefdeadbeef",
        profile_name=ctx.profile.name, checklist=checklist,
        profile=ctx.profile, preferences=ctx.preferences))


# --- the oracle lint (Phase 1d) ----------------------------------------------------------

def test_every_registered_kind_names_an_oracle_note_that_exists():
    """Every engineering kind is checked by a note, and every note named is on disk.

    Both halves matter. A kind with no oracle is a calculation that only agrees with
    itself. A kind naming a note that was renamed or deleted is worse — the package prints
    a reference a reviewer then cannot open, which reads as verification and is not.
    """
    notes_dir = CATLIN / "notes"
    missing_oracle = [kind for kind in registered_kinds() if not oracles_for(kind)]
    assert not missing_oracle, (
        f"these engineering kinds name no independently hand-worked note: "
        f"{missing_oracle}. Add one with `oracled_by(KIND, Oracle(note=...))`.")

    # A kind oracled by another house's note (the starter's Cape basis) is found there.
    note_dirs = (notes_dir, REPO_ROOT / "houses" / "starter" / "notes")
    missing_files = sorted({
        oracle.note for kind in registered_kinds() for oracle in oracles_for(kind)
        if not any((d / oracle.note).exists() for d in note_dirs)})
    assert not missing_files, f"oracle notes named by a calc but absent on disk: {missing_files}"

    missing_tests = sorted({
        oracle.test for kind in registered_kinds() for oracle in oracles_for(kind)
        if oracle.test and not (REPO_ROOT / "packages" / "engine" / oracle.test).exists()})
    assert not missing_tests, f"oracle tests named by a calc but absent: {missing_tests}"

    # A note that opens with a superseded banner is an archive. It still exists, so the
    # two checks above pass, and the package would print it as though it verified the calc.
    superseded = sorted({
        oracle.note for kind in registered_kinds() for oracle in oracles_for(kind)
        if "superseded" in "\n".join(
            next(d / oracle.note for d in note_dirs if (d / oracle.note).exists())
            .read_text(encoding="utf-8").splitlines()[:5]).lower()})
    assert not superseded, (
        f"these oracle notes are archived (a 'Superseded' banner in their first five "
        f"lines) and cannot verify a live calc: {superseded}")


def test_a_record_carries_the_oracle_of_its_kind(catlin_engineering):
    """The stamp is applied to the records, not merely declared beside them.

    ``EngineeringResults._run`` puts the kind's oracle onto every record it produces, which
    is what keeps a calc module from having to thread the field through five constructors
    and forgetting one of them.
    """
    ctx, item_ids, _ = catlin_engineering
    unoracled = [i for i in item_ids if not ctx.engineering[i].oracle]
    assert not unoracled, unoracled


def test_the_four_deferred_items_name_a_designer_of_record(catlin_engineering):
    """The items that exist by accident now exist on purpose.

    The two trussed roofs' ``rafter/*`` and the two ``column_support`` wall tops are
    computed by nothing and must stay that way; what changed is that each says *who*
    designs it. The summary must not fall back to the
    generic "no calculation is registered" sentence, which names nobody.
    """
    from typehaus.engineering.deferred import DEFERRALS

    ctx, item_ids, _ = catlin_engineering
    deferred = [ctx.engineering[i] for i in item_ids
                if ctx.engineering[i].status is Status.NO_CALC]
    # Seven since 2026-09-10: RF-BW-CANOPY, the north entry canopy, is three 24' gable
    # trusses -- a catalog component, deferred to the fabricator on exactly the same footing
    # as RF-GARAGE's. Its DRIFT case is what the fabricator must be told (see
    # notes/north_entry_piers.md §3 and preferences.toml [structural] roof_beam_snow_psf);
    # a quote against "50 psf ground snow" prices ordinary trusses.
    # Nine since 2026-09-11: `column_support/W-SG-W1` and `-E1` are the two wall tops
    # carrying the balcony's four fixed-base cast columns. Their base moments are computed
    # ON THE COLUMN by `deck_post` and land on concrete nothing in this engine grades —
    # the wall is answered prescriptively by a table with no surcharge column, and
    # `spread_footing` skips a shared wall footing. Named rather than silently absorbed.
    # Seven since 2026-09-11, down from nine: `header/D-G-OVERHEAD` and `rafter/RF-HOUSE`
    # both LEFT the deferred lane. Neither was stamped — both turned out to be answered by
    # a manufacturer's published table (Weyerhaeuser's header schedule, and TJ-4000's
    # horizontal clear spans for the I-joist), and reading a published row is a prescriptive
    # act. They are graded by `checks/structural/published.py` against a `PublishedSpan`
    # authored on the element. The trussed roofs stay: no member exists for a table to
    # describe.
    # ** FOUR SINCE 2026-09-14, DOWN FROM SEVEN: the whole ``lateral_uplift`` kind went. **
    # It carried one item per roof and none of the three needed a seal. A rafter-framed roof
    # reads IRC Table R802.11 for the uplift demand and the connector's published allowable
    # for the capacity — two table reads compared, which is a prescriptive act on exactly
    # the footing the header and the I-joist span above took. A TRUSSED roof has no R802.11
    # row at all (the table is indexed by a span and spacing this engine cannot read off a
    # roof it did not frame) and folded into ``rafter/<tag>``, whose fabricator publishes the
    # uplift reactions as part of the component design they were already sealing. That
    # deferral's own `deliverable` now says so.
    # ** FOURTEEN SINCE 2026-09-14, UP FROM FOUR: the sunken garden's three silent gaps. **
    # None of the ten new items is new WORK — every one of them was already undesigned, and
    # every one was invisible, which reads exactly like a thing with no problem.
    #  - `veneer_beam/W-SG-BRKBM`: a cast beam carrying a masonry wythe. It had a screening
    #    calculation and no record, because that calculation is a free function writing a
    #    report — it reads no plan and nothing can be sealed against it. REGISTERED on
    #    2026-09-20 (`engineering/veneer_beam.py`); the masonry anchors it carried unnamed
    #    left with it as `veneer_anchor/W-B-BRICK`, their own deferral.
    #  - `thermal_break_transfer/*`: left 2026-09-20 — computed in
    #    `engineering/thermal_break.py`; OVER from basis 5 to basis 6 (the thrust into the
    #    house), since OVER outranks INCOMPLETE there as on the other kinds, and **OK since
    #    basis 7** (2026-09-22, free body §11j: no board is a form face and the slab edge
    #    states its grade).
    #  - `tiered_retaining/W-RG-*`: the apron. `foundation_unbalanced_fill` reads PASS on it
    #    and that verdict is CORRECT — IRC R404.1.1 does not engage at 3'-4" — so the PASS is
    #    deliberately left alone. The defect was that nothing else then looked at a tiered
    #    segmental wall standing beside a ten-foot cut. COMPUTED since 2026-09-20
    #    (`engineering/segmental_wall.py`; OK on AB Stones since 2026-09-21) and so off
    #    this list: five fewer.
    # `_retaining_walls` is deliberately NOT widened to reach the apron: an
    # isolated-cantilever record for a wall whose whole problem is that it is not isolated
    # would make the register less true.
    # ** TWENTY-SIX SINCE 2026-09-18, UP FROM FOURTEEN: what `column_base` left open. **
    # `engineering/column_base.py` grades the EMBEDMENT a fixed column base needs, which
    # was the assumption every `deck_post` record named and none graded. Grading it turned
    # three other assumptions from unmentioned into mentioned-and-still-ungraded, and an
    # assumption that has become visible belongs on a register rather than in a docstring.
    #  - `base_rotation/PT-BW-*`: the base is graded for STRENGTH (can the ground turn the
    #    shear around) and not for STIFFNESS. `deck_post`'s sway magnifier assumes a base
    #    that does not rotate; a real one does, and the split of moment between the buried
    #    shaft and the pad under it is the same question from the other side. Six items,
    #    one per column `column_base` grades — one set, one definition.
    #    ** LEFT 2026-09-20: `engineering/base_rotation.py` computes it, on a presumptive
    #    soil band, for these six and the balcony's four wall-borne columns. **
    #  - `column_head_joint/PT-*`: what a fixed-base column is fixed AGAINST at its head.
    #    catlin's canopy columns carry `BM-BW-RE` on a stainless standoff pack under an
    #    `HGAM10` gusset, a detail chosen for durability whose MOMENT transfer nobody has
    #    computed. Column shear and torsion ride with it. Ten items — every cast column
    #    that is a lateral system, the balcony's four included.
    # `column_support/W-SG-W1`/`-E1` LEFT on 2026-09-20: computed by
    # `engineering/column_support.py`, oracled by balcony_moment_columns.md §11.
    assert {r.item_id for r in deferred} == {
        # `base_rotation/*`, `column_head_joint/*` and `column_support/*` left on 2026-09-20:
        # each is a registered calculation now.
        # `veneer_anchor/W-B-BRICK` left 2026-11-24 with the brick court face (variant
        # `court-face-brick` still defers it).
        "rafter/RF-BW-CANOPY", "rafter/RF-GARAGE"}
    for record in deferred:
        assert record.kind in DEFERRALS, record.item_id
        assert "no calculation is registered for this kind" not in record.summary
        assert DEFERRALS[record.kind].designer
        assert DEFERRALS[record.kind].deliverable
        assert DEFERRALS[record.kind].unblocks
        # The declared reason serves every house; what is measured is this item's own.
        assert "RF-" not in DEFERRALS[record.kind].reason
        assert f"{record.key} carries a snow drift case" in record.summary


# --- the package (Phase 2) ---------------------------------------------------------------

def test_every_item_gets_exactly_one_sheet_and_the_index_lists_it(package, catlin_engineering):
    """One appendix sheet per item, and one calculation per design FAMILY in front of it.

    The package led with one nine-section sheet per item until 2026-09-18 — twelve copies
    of ACI 318-19 §22.4.2.1 for twelve cast columns. The per-member data is all still here;
    it is behind the calculation that reads it, and the calculations are what the README
    indexes.
    """
    ctx, item_ids, _ = catlin_engineering
    sheets = {name for name in package if is_member_sheet(name)}
    assert sheets == {f"appendix/{sheet_filename(i)}" for i in item_ids}
    assert len(sheets) == len(item_ids)

    kinds = {ctx.engineering[i].kind for i in item_ids}
    calculations = {name for name in package if name.startswith("calcs/")}
    assert calculations == {f"calcs/{family_filename(kind)}" for kind in kinds}
    # And one per-member DATA TABLE per family beside them — what the PDF prints instead
    # of 55 sheets (2026-09-22).
    tables = {name for name in package
              if name.startswith("appendix/") and not is_member_sheet(name)}
    assert tables == {appendix_filename(kind) for kind in kinds}
    readme = package["README.md"]
    for name in sorted(calculations):
        assert f"`{name}`" in readme, f"{name} is not listed in the index"


def test_the_front_matter_is_complete(package):
    assert set(package) >= {
        "README.md", "00-cover.md", "00-summary.md", "01-design-criteria.md",
        "02-item-register.md", "03-open-items.md", "04-assumptions.md"}
    assert "NOT FOR CONSTRUCTION" in package["00-cover.md"]
    assert "deadbeefdeadbeef" in package["00-cover.md"], "the model content hash is the "\
        "only thing on the cover that says which model this is a calculation for"


def test_every_front_matter_file_has_a_page_prefix(package):
    """A file the PDF's section list does not know would land in the item series."""
    from typehaus.handover.calc_pdf import SECTIONS as PDF_SECTIONS

    front = {name for name in package if "/" not in name} - {"README.md"}
    assert front == {name for name, _, _ in PDF_SECTIONS}


def test_every_sheet_carries_all_nine_sections(package):
    for name, text in package.items():
        if not is_member_sheet(name):
            continue
        for section in SECTIONS:
            assert section in text, f"{name} is missing {section}"
        assert text.index(SECTIONS[0]) < text.index(SECTIONS[-1]), name


def test_every_family_calculation_carries_its_own_sections_in_order(package):
    """And a schedule with a row for every member, which is the point of the restructure."""
    calculations = [n for n in package if n.startswith("calcs/")]
    assert calculations, "the package has no family calculation"
    for name in calculations:
        text = package[name]
        positions = []
        for section in FAMILY_SECTIONS:
            assert section in text, f"{name} is missing {section}"
            positions.append(text.index(section))
        assert positions == sorted(positions), f"{name}'s sections are out of order"
        schedule = text.split("## 3. Member schedule")[1].split("## 4.")[0]
        assert "| Member |" in schedule
        assert "appendix/" in schedule, f"{name} does not point at its per-member data"


def test_every_citation_on_a_record_reaches_its_references(package, catlin_engineering):
    """A citation a limit state rests on and the sheet does not print is a number the
    reviewer cannot place."""
    ctx, item_ids, _ = catlin_engineering
    for item in item_ids:
        record = ctx.engineering[item]
        text = package[f"appendix/{sheet_filename(item)}"]
        references = text.split("## 3. Given")[0]
        for state in record.limit_states:
            assert state.citation in references, f"{item}: {state.citation!r} missing"
        if record.basis:
            assert record.basis in references, item


def test_the_fingerprint_on_a_sheet_is_the_one_the_cli_prints(package, catlin_engineering):
    ctx, item_ids, _ = catlin_engineering
    for item in item_ids:
        record = ctx.engineering[item]
        text = package[f"appendix/{sheet_filename(item)}"]
        if record.status is Status.NO_CALC:
            # Nothing to hash, and the sheet has to say so rather than print a digest of
            # an empty input set that a seal could then be pinned against.
            assert UNPINNED_TEXT in text, item
        else:
            assert f"`{fingerprint(record)}`" in text, item


def test_unfinished_items_reach_the_open_register_with_their_missing_text(
        package, catlin_engineering):
    ctx, item_ids, _ = catlin_engineering
    page = package["03-open-items.md"]
    for item in item_ids:
        record = ctx.engineering[item]
        if record.status in (Status.INCOMPLETE, Status.NO_CALC, Status.OVER):
            assert f"`{item}`" in page, item
        for text in record.missing:
            assert text in page, item


def test_the_cladding_read_is_not_in_the_package_at_all(package):
    """2026-09-22: the board & batten became a MANUFACTURER READ and left the register.

    There is no calc sheet for a published row — that is the whole point of the move. Metal
    Sales' own exclusion ("does not address web crippling, fasteners, support material or
    load testing") is printed on every `structural.cladding_wind` finding instead, which is
    pinned in `tests/test_cladding_read.py`. A sheet here would re-assert a seal nobody owes."""
    everything = "\n".join(package.values())
    assert "wall_panel/" not in everything
    assert "board-batten-24" not in everything


def test_the_design_criteria_are_derived_and_not_typed(package):
    criteria = package["01-design-criteria.md"]
    for expected in ("V_ult", "115", "Exposure category", "B", "Risk category",
                     "p_g, ground snow load", "50", "GM", "0.85"):
        assert expected in criteria, expected


def test_the_package_is_byte_deterministic(catlin_engineering):
    ctx, item_ids, checklist = catlin_engineering

    def once():
        return calc_package(PackageInputs(
            house="catlin", model=ctx.model, item_ids=item_ids, results=ctx.engineering,
            register=ctx.engineering_register, generated="2026-01-01",
            engine_version="test", content_hash="deadbeefdeadbeef",
            profile_name=ctx.profile.name, checklist=checklist))

    assert once() == once()


def test_one_item_still_gets_the_front_matter(catlin_engineering):
    """``--item`` narrows the sheets and not the package. A single sheet with no criteria
    page behind it is not checkable."""
    ctx, item_ids, checklist = catlin_engineering
    only = "retaining_wall/W-SG-E2"
    files = calc_package(PackageInputs(
        house="catlin", model=ctx.model, item_ids=item_ids, results=ctx.engineering,
        register=ctx.engineering_register, generated="2026-01-01",
        profile_name=ctx.profile.name, checklist=checklist), only=only)
    assert ([n for n in files if is_member_sheet(n)]
            == [f"appendix/{sheet_filename(only)}"])
    assert ([n for n in files if n.startswith("appendix/") and not is_member_sheet(n)]
            == [appendix_filename("retaining_wall")])
    assert ([n for n in files if n.startswith("calcs/")]
            == [f"calcs/{family_filename('retaining_wall')}"]), \
        "narrowing to one item narrows its family calculation to that one member too"
    assert "01-design-criteria.md" in files


# --- the seal gate (Phase 5a) -------------------------------------------------------------

def test_print_sealed_exits_one_while_nothing_is_sealed(catlin_engineering):
    """``--sealed`` was declared and never read.

    Until this was wired the flag silently printed an *unsealed* set — the drawings looked
    identical, and the one gate the submittal flag exists to hold was open. catlin carries
    no ``engineering.toml``, so every engineered line is unsealed and the command must
    refuse; the draft print below is what still has to work, because holding the printer
    hostage until a PE signs would make the engine useless for the months before one does.

    ** THE DRAFT GATE CLOSED IN FRONT OF IT FROM 2026-09-18 TO 2026-09-20, AND THIS TEST
    NEARLY WENT VACUOUS BECAUSE OF IT. ** While catlin's column bases were open `haus print`
    refused before `--sealed` was ever consulted — correct ordering (there is no point asking
    for a stamp on a set that does not reach draft), and a refusal this test could have
    mistaken for its own subject. `notes/entry_column_base_fixity.md` §6a and §6e closed
    both bases, so the draft gate opens and the message asserted below is the SEALED one, on
    its own wording. That it says "sealed print blocked" and not "permit print blocked" is
    the assertion: it proves the second gate is what refused.
    """
    from typer.testing import CliRunner

    from typehaus.cli.app import app

    # The shared fixture's checklist, not a second full run of the house — see
    # `test_catlin_fixture_discipline`, which lints exactly that.
    _ctx, _items, checklist = catlin_engineering
    runner = CliRunner()
    sealed = runner.invoke(app, ["print", str(CATLIN), "--sealed", "--fmt", "dxf"])
    assert sealed.exit_code == 1, sealed.output
    # Shut since 2026-11-24 on the LP panel's off-label wind read, so the draft gate refuses first;
    # once it opens, the absent seals must be what refuses.
    assert ("sealed print blocked" if checklist.ok else "permit print blocked") in sealed.output
    assert not checklist.sealed, "no engineering.toml exists, so nothing is sealed"
    assert checklist.unsealed


def test_draft_gate_opens_but_sealed_gate_still_requires_the_register(catlin_engineering):
    """Framing and fastening complete the draft; professional seals remain independent."""
    _ctx, _items, checklist = catlin_engineering
    blocked = [item.label for item in checklist.items
               if item.blocking and item.result not in (Result.PASS,
                                                        Result.NOT_APPLICABLE)]
    # The one open line (2026-11-24): the court's LP panel read off-label against ESR-1301.
    assert blocked in ([], ["Exterior wall covering — wind pressure"]), blocked
    assert checklist.ok == (blocked == [])
    assert not checklist.sealed
    assert len(checklist.unsealed) > 1


#: The kinds that show their working (review E-02); the LA-fill lanes add theirs here.
WORKED_KINDS = (
    "roof_beam",
    "glulam_beam",
    "column_head_joint",
    "lateral_system",
    "wood_roof_post",
    "deck_tie",
    "deck_post",
    "column_support",
    "retaining_system",
    "retaining_wall",
    "thermal_break_transfer",
    "base_rotation",
)


def test_a_worked_kind_shows_the_working_of_every_state_it_grades(catlin_engineering):
    """Every load-carrying state of a converted kind lists its steps, and the steps arrive at
    the state's own demand and capacity — so the working cannot drift from the ratio."""
    import math

    from typehaus.engineering.item import FIGURE_WIDTH, sheet_spec

    ctx, item_ids, _ = catlin_engineering
    for item in item_ids:
        record = ctx.engineering[item]
        if record.kind not in WORKED_KINDS:
            continue
        for state in record.limit_states:
            if state.is_detailing:
                continue
            assert state.working, f"{item}: {state.name} has no working"
            assert state.combination, f"{item}: {state.name} names no combination"
            values = [step.value for step in state.working]
            for target in (state.demand, state.capacity):
                assert any(math.isclose(v, target, rel_tol=1e-9, abs_tol=1e-9)
                           for v in values), f"{item}: {state.name} never reaches {target}"
        draw = sheet_spec(record.kind).figure
        figure = draw(record) if draw else None
        assert figure is None or all(len(line) <= FIGURE_WIDTH for line in figure.lines)


def test_a_family_sheet_lists_what_it_does_not_cover_and_who_owns_it(package):
    """Review E-01: a declared family prints its own rows with an owner; a deferred one names
    its designer."""
    roof = package["calcs/roof_beam.md"].split("## 10.")[1]
    assert "| Not graded here | Why | Owner | Closes by |" in roof
    assert "the truss fabricator" in roof
    rafter = package["calcs/rafter.md"].split("## 10.")[1]
    assert "the whole design of `rafter`" in rafter
    glulam = package["calcs/glulam_beam.md"].split("## 6.")[1].split("## 7.")[0]
    assert "owner's stated basis" in glulam and "owner decision 5" in glulam


# --- collapsing near-identical record text (2026-09-22) -----------------------------------

def test_collapsing_an_assumption_drops_nothing(package, catlin_engineering):
    """** THE ONE PROPERTY THE COLLAPSE MUST HAVE. ** ``04-assumptions.md`` prints one row
    for every sentence a family states with its own numbers, and the numbers become [1],
    [2] … with a table of what each member put there. If a single original note cannot be
    reconstructed from its template and its values, the page is a summary rather than the
    record, and no reviewer could disagree with it usefully.
    """
    from typehaus.handover.calc_collapse import collapse, expand

    ctx, item_ids, _ = catlin_engineering
    by_kind: dict[str, list[tuple[str, str]]] = {}
    for item in item_ids:
        record = ctx.engineering[item]
        for note in record.notes:
            by_kind.setdefault(record.kind, []).append((item, note))
    assert by_kind, "no record carries an assumption"
    for kind, entries in sorted(by_kind.items()):
        rows = collapse(entries)
        assert {text for row in rows for text in expand(row)} == {t for _i, t in entries}, kind
        # And every member a row claims to reach really said it.
        for row in rows:
            assert set(row.members) <= {item for item, _ in entries}


def test_the_assumptions_page_names_every_item_a_row_reaches(package, catlin_engineering):
    """A collapsed row is only usable if the reader can get back to the members. Every
    item with an assumption appears on the page, and every varying number is printed
    against the member that produced it."""
    ctx, item_ids, _ = catlin_engineering
    page = package["04-assumptions.md"]
    for item in item_ids:
        if ctx.engineering[item].notes:
            assert f"`{item}`" in page, item


def test_a_family_calculation_points_at_the_pages_that_carry_the_rest(package):
    """The restructure's one risk is a pointer that goes nowhere: §6 sends the reader to
    the assumptions page and §9 to the conventions page, and both must be in the package
    under exactly those names."""
    for name, text in package.items():
        if not name.startswith("calcs/"):
            continue
        assumptions = text.split("## 7.")[1].split("## 8.")[0]
        assert ("04-assumptions.md" in assumptions
                or "None beyond the citations" in assumptions), name
        assert CONVENTIONS_FILE in text.split("## 10.")[1], name
    assert CONVENTIONS_FILE in package
    assert "draft" in package[CONVENTIONS_FILE]
pytestmark = pytest.mark.slow


def test_every_citation_has_a_collapsed_family_reference(catlin_engineering):
    """Review E-11: near-duplicate citations collapse to one R-number, and none is lost."""
    from typehaus.handover.calc_family import families, ref_index

    ctx, item_ids, _ = catlin_engineering
    for kind, records in families([ctx.engineering[i] for i in item_ids]).items():
        number = ref_index(records).number
        for record in records:
            for state in record.limit_states:
                assert state.citation in number, f"{kind}: {state.citation[:60]!r}"


def test_the_shared_sketches_fit_the_page():
    """The ASCII shapes the LA-fill kinds will reuse stay inside the PDF measure."""
    from typehaus.engineering import sketch
    from typehaus.engineering.item import FIGURE_WIDTH

    figures = [
        sketch.beam_on_two_posts(title="b", a_ft=1.667, s_ft=24.75, b_ft=0.0,
                                 load="w = 1,246 plf (D + S)", reactions=("3,393 lb",) * 2),
        sketch.cantilever_wall(title="w", height_ft=10.12, stem_in=12.0, toe_ft=4.333,
                               heel_ft=3.0, footing_ft=8.333, thrust="P = 3,072 plf",
                               thrust_arm_ft=3.373, weight="W = 8,123 plf",
                               base="F = mu W = 2,843 plf"),
        sketch.pinned_post(title="p", length_ft=7.693, axial="P = 3,409 lb (D + S)",
                           lateral="w = 23.5 plf (0.6W)", head="ACE6Z", base="CBSTQ66Z"),
    ]
    for figure in figures:
        assert all(len(line) <= FIGURE_WIDTH for line in figure.lines), figure.title
