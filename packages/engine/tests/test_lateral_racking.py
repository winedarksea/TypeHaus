"""``structural.lateral_racking`` — the first check in this model that computes a wind load.

Two kinds of test here and they answer different questions.

The synthetic fixtures below follow ``test_foundation_unbalanced.py``'s pattern: a minimal
plan, one variable moved at a time, asserting the *contract* — silent site to UNKNOWN,
unrated connector to UNKNOWN naming the report, authored ``engineering_spec`` to PASS.

The catlin fixtures at the foot pin the **landed verdicts on all eight real braces**, because
a check that computes a load can regress silently in a way a coverage check cannot: pick the
wrong ``Railing`` out of thirteen and the appurtenance height drops from 23' to 12.8', q_h
falls 12 %, and every finding still reads perfectly. That bug happened during development and
the height assertion here is what would have caught it.
"""

import copy
from dataclasses import replace
from types import SimpleNamespace

import pytest
from _box_plan import box_roof

from typehaus.checks import run_from_model
from typehaus.checks.structural.lateral_racking import (
    _brace_axial_per_unit_shear,
    lateral_racking,
)
from typehaus.findings import Result
from typehaus.model.elements import Node
from typehaus.model.enums import TrimKind
from typehaus.model.floors import FloorSystem, JoistSpec
from typehaus.model.structure import Beam, KneeBrace, Post
from typehaus.model.trim import Fascia
from typehaus.quantities import ft, inch, pt

_SILENT_SITE = SimpleNamespace(design_wind_speed_mph=None, wind_exposure=None,
                               risk_category=None, grade=ft(-2, -10), spot_elevations=())
_CATLIN_SITE = SimpleNamespace(design_wind_speed_mph=115.0, wind_exposure="B",
                               risk_category="II", grade=ft(-9, -4), spot_elevations=())


def _brace(tag="KB-T-1", axis="y", connector="KBS1Z", spec=None) -> KneeBrace:
    return KneeBrace(uid=f"TSTKB{tag[-1]}AAAA", tag=tag, position=pt(ft(8), ft(-2.5)),
                     soffit_elevation=ft(8, 5.5), leg=ft(3), axis=axis, member="2x6",
                     post_size="6x6", connector=connector, connects=("PT-T-1", "BM-T-1"),
                     engineering_spec=spec)


def _post() -> Post:
    return Post(uid="TSTPT01AAAA", tag="PT-T-1", position=pt(ft(8), ft(-2.5)),
                size="6x6", height=ft(9, 3))


def _fascia() -> Fascia:
    return Fascia(uid="TSTFC01AAAA", tag="TR-T-FASCIA", kind=TrimKind.FASCIA,
                  path=(pt(ft(7.5), ft(-0.83)), pt(ft(7.5), ft(-10.5)),
                        pt(ft(28.5), ft(-10.5)), pt(ft(28.5), ft(-0.83))),
                  top_elevation=ft(10), depth=inch(9), thickness=inch(1),
                  material="PVC", host_ref="FS-T-DECK")


def _deck(tag="FS-T-DECK", x0=7.5, post="PT-T-1") -> FloorSystem:
    ring = tuple(pt(ft(x), ft(y)) for x, y in (
        (x0, -10.5), (x0 + 21, -10.5), (x0 + 21, -0.83), (x0, -0.83)))
    return FloorSystem(uid=f"TSTFS{int(x0):02d}AAA", tag=tag, service="deck", outline=ring,
                       top_elevation=ft(10), joists=JoistSpec(
                           member="2x8", direction="y", bearing_refs=(post,)))


def _ctx(elements, site=_CATLIN_SITE) -> SimpleNamespace:
    by_tag = {e.tag: e for e in elements}
    plan = SimpleNamespace(project=SimpleNamespace(site=site),
                           all_elements=lambda: iter(elements), by_tag=by_tag.get)
    return SimpleNamespace(plan=plan, model=SimpleNamespace(
        plan=plan, solids=(), rooms=(), floors=[SimpleNamespace(
            tag=e.tag, deck_outline=[p.xy_m for p in e.outline], deck_z1_m=ft(10).meters)
            for e in elements if isinstance(e, FloorSystem)]))


def _of(findings, tag):
    return [f for f in findings if tag in f.element_tags]


# --- the free body -----------------------------------------------------------------------


def test_the_brace_carries_more_than_the_shear_it_resists():
    """P = V·h·sqrt(2)/(h-a). Always > sqrt(2), because the brace is short of the load point.

    Worth its own test because the intuition runs the other way: a brace is often imagined as
    "taking its share", and it in fact amplifies. On catlin's 9.23' post with a 3' leg the
    factor is 2.10 — the connector sees more than double the storey shear delivered above it.
    """
    assert _brace_axial_per_unit_shear(9.23, 3.0) == pytest.approx(2.098, abs=0.01)
    assert _brace_axial_per_unit_shear(9.06, 3.0) == pytest.approx(2.114, abs=0.01)


def test_a_longer_leg_on_the_same_post_costs_capacity_not_buys_it():
    """The lever shortens as the brace grows, so a bigger brace is a worse one, structurally."""
    short = _brace_axial_per_unit_shear(9.0, 2.0)
    long_ = _brace_axial_per_unit_shear(9.0, 5.0)
    assert long_ > short


def test_a_brace_as_long_as_its_post_is_not_gradeable():
    """No lever, no finite force. Returning a huge number instead would look like an answer."""
    assert _brace_axial_per_unit_shear(3.0, 3.0) is None
    assert _brace_axial_per_unit_shear(3.0, 4.0) is None


# --- the contract ------------------------------------------------------------------------


def test_a_plan_with_no_knee_braces_says_nothing():
    """This check is about a specific lateral system. Silence, not a finding, where none is."""
    assert lateral_racking(_ctx([_post(), _fascia(), _deck()])) == []


def test_a_silent_site_yields_one_unknown_naming_the_missing_field():
    findings = lateral_racking(_ctx([_brace(), _post(), _fascia(), _deck()], site=_SILENT_SITE))
    assert len(findings) == 1
    assert findings[0].result is Result.UNKNOWN
    assert "no complete design wind basis" in findings[0].message
    assert "design_wind_speed_mph" in (findings[0].fix_hint or "")


def test_an_unrated_connector_is_unknown_and_quotes_the_report():
    """The APVKB case: a demand is computable, a ratio is not, and the message must say why."""
    findings = _of(lateral_racking(_ctx([_brace(connector="APVKB45-6"), _post(), _fascia(), _deck()])),
                   "KB-T-1")
    assert len(findings) == 1
    assert findings[0].result is Result.UNKNOWN
    assert "no published lateral capacity" in findings[0].message
    assert "ER-280" in findings[0].message
    assert "KBS1Z" in (findings[0].fix_hint or "")


def test_a_rated_connector_reports_a_critical_force_coefficient():
    findings = _of(lateral_racking(_ctx([_brace(), _post(), _fascia(), _deck()])), "KB-T-1")
    assert len(findings) == 1
    assert findings[0].result is Result.UNKNOWN
    assert "540 lbf" in findings[0].message
    assert "C_f" in findings[0].message


def test_two_braced_decks_are_two_structures():
    """Each is pushed on its own fascia by its own braces, and says which it is."""
    east = pt(ft(68), ft(-2.5))
    other = [
        _brace(tag="KB-T-2").model_copy(update={
            "position": east, "connects": ("PT-T-2", "BM-T-2")}),
        _post().model_copy(update={"tag": "PT-T-2", "position": east}),
        _fascia().model_copy(update={"tag": "TR-T-FASCIA-2", "depth": inch(18), "path": tuple(
            pt(p.x + ft(60), p.y) for p in _fascia().path)}),
        _deck("FS-T-DECK-2", 67.5, "PT-T-2")]
    alone = _of(lateral_racking(_ctx([_brace(), _post(), _fascia(), _deck()])), "KB-T-1")
    findings = lateral_racking(_ctx([_brace(), _post(), _fascia(), _deck(), *other]))
    assert [f.message for f in _of(findings, "KB-T-1")] == [f.message for f in alone]
    (second,) = _of(findings, "KB-T-2")
    assert "wind on FS-T-DECK-2" in second.message
    assert "TR-T-FASCIA-2" in second.message and "by 1 brace(s)" in second.message


def test_a_braced_frame_with_no_floor_keeps_its_fascia_and_names_its_roof():
    """A pergola wears its fascia at its beams; a porch roof's wind is not this check's."""
    nodes = [Node(uid=f"TSTND{i:0>5}", tag=f"N-T-{i}", position=pt(ft(x), ft(y)))
             for i, (x, y) in enumerate(((7.5, -0.83), (7.5, -10.5), (28.5, -0.83), (28.5, -10.5)))]
    beams = [Beam(uid=f"TSTBM{i:0>5}", tag=f"BM-T-{i}", start_node=f"N-T-{2 * i - 2}",
                  end_node=f"N-T-{2 * i - 1}", size="2x10", top_elevation=ft(10),
                  bearing_refs=("PT-T-1",)) for i in (1, 2)]
    frame = [_brace(), _post(), _fascia(), *nodes, *beams]
    (pergola,) = _of(lateral_racking(_ctx(frame)), "KB-T-1")
    assert "TR-T-FASCIA" in pergola.message and "19.3' above the ground" in pergola.message
    porch = box_roof(bearing_refs=("BM-T-1", "BM-T-2"))
    (roofed,) = _of(lateral_racking(_ctx([*frame, porch])), "KB-T-1")
    assert roofed.result is Result.UNKNOWN
    assert "the wind on RF is not in this check's storey shear" in roofed.message


def test_an_authored_engineering_spec_is_the_one_thing_that_passes():
    """Verbatim ``FoundationWall.engineering_spec``'s contract, and the only route to PASS."""
    spec = "Lateral design by J. Doe PE, MN #12345, sheet S2.1, 2026-09-15"
    findings = _of(lateral_racking(
        _ctx([_brace(spec=spec), _post(), _fascia(), _deck()])), "KB-T-1")
    assert len(findings) == 1
    assert findings[0].result is Result.PASS
    assert spec in findings[0].message


def test_the_check_never_returns_a_fail():
    """verify.sh holds catlin to zero FAIL, and a screening calc has no standing to break it.

    Every branch, including the worst one this fixture can produce, must stay off FAIL.
    """
    for connector in ("KBS1Z", "APVKB45-6", "NOT-A-PART"):
        findings = lateral_racking(_ctx([_brace(connector=connector), _post(), _fascia(), _deck()]))
        assert all(f.result is not Result.FAIL for f in findings), connector


def test_a_brace_naming_no_resolvable_post_is_unknown_not_silent():
    brace = _brace().model_copy(update={"connects": ("PT-T-1", "FS-T-DECK")})
    findings = _of(lateral_racking(_ctx([brace, _fascia(), _deck()])), "KB-T-1")
    assert len(findings) == 1
    assert findings[0].result is Result.UNKNOWN
    assert "names no Post" in findings[0].message


# --- the real house ----------------------------------------------------------------------


@pytest.fixture(scope="module")
def catlin_findings(catlin_model):
    return _findings_for(catlin_model)


@pytest.fixture(scope="module")
def catlin_base_findings(catlin_model):
    """``structural.column_base`` on the same house — the GROUND's half of the same columns.

    A second fixture and not a filter on the first, because the two are two checks since
    2026-09-20 and a test that could not tell them apart is the test that let the blocking
    permit line go red on the advisory question for two days.
    """
    return _base_findings_for(catlin_model)


def _catlin_preferences():
    from _helpers import CATLIN

    from typehaus.preferences import load_preferences

    return load_preferences(CATLIN)


def _catlin_profile():
    from typehaus.jurisdictions.minnesota import MN_2020

    return MN_2020


@pytest.mark.catlin
def test_catlin_has_no_knee_brace_left_and_the_check_does_not_go_silent(catlin_findings):
    """The regression this file most needed guarding against, and it very nearly happened.

    catlin's balcony traded eight knee braces for four 12" cast concrete columns fixed at
    their bases on 2026-09-03 (``houses/catlin/notes/balcony_moment_columns.md``). The
    brace-shaped code at the top of ``lateral_racking`` returned ``[]`` for a plan with no
    ``KneeBrace`` in it — so the one check that exists because this deck has no shear walls
    would have gone completely quiet on the day its entire lateral system changed.

    It now names each corner column and delegates to ``deck_post/<tag>``: one design, one
    stamp, two checks, the same pattern ``structural.frost_depth`` shares with
    ``structural.foundation_unbalanced_fill`` on a retaining wall.

    ** AND SINCE 2026-09-18 A COLUMN ON ITS OWN SPREAD BASE GETS A SECOND ITEM. **
    ``deck_post/<tag>`` asks whether the SECTION carries the base moment;
    ``column_base/<tag>`` asks whether the GROUND does — IBC 1807.3.2.1 embedment. Two
    designs, two failure modes, and very possibly two fixes: a richer cage answers the first
    and nothing at all about the second. The four balcony pillars get only the first,
    because they are doweled into ``W-SG-W1``/``-E1`` and ``column_support/<wall>`` already
    owns that joint.
    """
    from typehaus.model.structure import KneeBrace

    assert not [f for f in catlin_findings
                if any(t.startswith("KB-SG-") for t in f.element_tags)]
    assert catlin_findings, "the check went silent on a braceless freestanding deck"
    columns = {t for f in catlin_findings for t in f.element_tags if t.startswith("PT-SG-B")}
    assert columns == {"PT-SG-BR1", "PT-SG-BR3", "PT-SG-BF1", "PT-SG-BF3"}
    # ** AND SINCE 2026-09-20 THE SECOND ITEM LEFT THIS CHECK ID. ** A permit item matches
    # its findings by `check_id` alone, so while both rode on `structural.lateral_racking`
    # the blocking "Fixed column base embedment" line went red on the ADVISORY half of the
    # pair as well — which is what `blocking=False` on "Freestanding deck lateral
    # resistance" was supposed to prevent and could not. The embedment findings are
    # `column_base_fixity`'s now, on `structural.column_base`, walking the same
    # `_moment_column_carriers` so the two cannot name different members.
    assert all((f.engineering_item or "").startswith("deck_post/")
               for f in catlin_findings)
    del KneeBrace


@pytest.mark.catlin
def test_catlin_fails_only_where_the_ground_cannot_fix_the_base(catlin_findings,
                                                               catlin_base_findings):
    """PASS, not UNKNOWN, and that is a change worth reading twice.

    While the lateral system was eight knee braces every finding here was UNKNOWN: the
    connector allowables were published but ``C_f`` was not, so the check inverted and
    reported a critical coefficient rather than a verdict. The four columns are graded by
    ``engineering/deck_post.py`` instead, which spends ``C_f`` at the Fig. 29.3-1 Case A/B
    ceiling and produces a real d/c — so ``engineered()`` returns the calculation's own
    result. It is still a DRAFT and still unsealed; ``haus print --sealed`` is the gate that
    says so.

    ** TWO WERE UNKNOWN FROM 2026-09-15 TO 2026-09-20, AND CLOSING THEM UNCOVERED A FAIL. **
    ``BM-BW-SCSILL`` was shortened to the canopy columns' faces and hung there, so its load
    reached the piers under them with no plan AREA to divide — no ``FloorSystem`` and no
    ``Roof`` stands over a screen sill — and ``deck_post`` declined to publish an axial ratio
    for PT-BW-W and PT-BW-GW. ``pier_basis.wall_line_loads`` closed it: a wall's dead load
    never needed an area, it is a plf times a run, and ``resolve/assembly_weight`` already
    derived the plf off the wall's own layer stack for a check that printed it in the same
    run this one called the load unknown.

    **What the UNKNOWN had been concealing is why it mattered.** Both piers then left
    ``deck_post._detailing_only``'s six load-independent states for ``_moment_column``'s
    twelve, and the twelfth is dowel ANCHORAGE into the base — which ``PT-BW-GW``, on an 8"
    pad with no base dowels at all, failed at 1.32. It was never the wall load (1.5% of
    factored axial): ``_MOMENT_PIERS`` covered the landing's EAST column and not its west,
    while ``_base_moments`` split the lateral case "over 4 fixed column(s)" and this very
    check named all four. The west pair joined that set in the same commit — 12" pads, tops
    unchanged, 0.073 cy and 8 dowels — and both land at 0.759, ``PT-BW-GE``'s own number.

    ** SO THE UNKNOWN SET IS EMPTY, AND IS ASSERTED EMPTY RATHER THAN DELETED ** — for the
    same reason the FAIL set below is. A check that went quiet would look exactly like this.

    ** THERE WAS A REAL FAIL HERE FROM 2026-09-18 TO 2026-09-20, AND THE NAME OF THIS TEST
    IS THE SCAR. ** ``engineering/column_base.py`` grades the IBC 1807.3.2.1 embedment a fixed
    base needs, which every ``deck_post`` record had been naming as an ungraded assumption
    since 2026-09-11 — and the north entry canopy's two cast columns did not have it.
    ``PT-BW-RNE`` wanted 7.74' against 3.50' (FAIL, 2.21) and ``PT-BW-RE`` 6.25' against 6.12'
    (UNKNOWN, inside §1806.3.4's band).

    ``notes/entry_column_base_fixity.md`` §6a closed both on 2026-09-20 by putting both bases
    on ONE plane at -10'-2". They had to move together: IBC §1604.4 splits the frame shear by
    ``3EI/h³`` on the FULL shaft, so deepening the short column softens it and sheds its share
    onto the other — deepening them independently pushed ``PT-BW-RE`` from 1.02 to 1.19.
    Equal shafts, 50/50, 7.07' needed against 7.33'. **The FAIL set is asserted EMPTY rather
    than deleted**: this check reporting a FAIL is the thing the test is here to notice.
    """
    fails = [f for f in catlin_findings if f.result is Result.FAIL]
    assert {f.engineering_item for f in fails} == set()

    unknown = [f for f in catlin_findings if f.result is Result.UNKNOWN]
    assert {f.engineering_item for f in unknown} == set()
    rest = [f for f in catlin_findings if f not in unknown and f not in fails]
    assert rest and all(f.result is Result.PASS for f in rest)

    # The embedment half, on its own id since 2026-09-20 and equally clean. The two landing
    # columns straddled §1806.3.4's band from 2026-09-18 — 3.39' needed at the isolated-pole
    # double, 4.45' at the table's own S1, and 3.50' in the ground — so the verdict turned on
    # a judgement about the STRUCTURE that this engine refuses to make. The owner made it:
    # `Post.isolated_pole_basis`, graded, with the citation naming the claim.
    base = catlin_base_findings
    assert base and not [f for f in base if f.result is not Result.PASS]


def test_a_deck_hung_in_a_shear_wall_is_not_reported_as_column_braced(catlin_model):
    """FS-SG-PORCH lands its four beams in W-SG-W1/E1 — two 12" concrete retaining walls.

    It is braced by shear walls in both directions and has no lateral question at all.
    Without the gate, its two cast columns would each be reported as "the lateral system",
    which is a false claim about a real structure — and one that would read as a PASS the
    moment their axial record came back OK.
    """
    named = {t for f in _findings_for(catlin_model) for t in f.element_tags}
    assert "FS-SG-PORCH" not in named
    assert "PT-SG-COL" not in named and "PT-SG-FCOL" not in named
    assert "FS-SG-BALCONY" in named


def _findings_for(catlin_model):
    """The check, with the ENGINEERING SUITE wired in.

    A bare ``CheckContext`` leaves ``ctx.engineering`` empty, and ``engineered()`` then
    reports "no calc registered for the kind" — an UNKNOWN that looks exactly like a real
    one. Since every finding this check now produces is a delegation, a fixture without the
    suite would assert nothing about the arithmetic behind them.
    """
    from typehaus.checks.registry import CheckContext
    from typehaus.engineering import EngineeringContext, EngineeringResults

    engineering = EngineeringResults(EngineeringContext(
        plan=catlin_model.plan, model=catlin_model, soil_class="GM",
        seismic_design_category=_catlin_profile().seismic_design_category,
        preferences=_catlin_preferences()))
    return lateral_racking(CheckContext(
        plan=catlin_model.plan, model=catlin_model,
        preferences=_catlin_preferences(), profile=_catlin_profile(),
        engineering=engineering))


def _base_findings_for(catlin_model):
    """``column_base_fixity`` with the same engineering suite wired in as ``_findings_for``."""
    from typehaus.checks.registry import CheckContext
    from typehaus.checks.structural.lateral_racking import column_base_fixity
    from typehaus.engineering import EngineeringContext, EngineeringResults

    engineering = EngineeringResults(EngineeringContext(
        plan=catlin_model.plan, model=catlin_model, soil_class="GM",
        seismic_design_category=_catlin_profile().seismic_design_category,
        preferences=_catlin_preferences()))
    return column_base_fixity(CheckContext(
        plan=catlin_model.plan, model=catlin_model,
        preferences=_catlin_preferences(), profile=_catlin_profile(),
        engineering=engineering))


def test_the_corner_columns_are_delegated_not_graded_here(catlin_findings,
                                                          catlin_base_findings):
    """The finding says what is engineered and names the item a seal can cover — it does not
    try to be the calculation. A base moment against a section's phi*Mn is
    ``engineering/deck_post.py``'s arithmetic, and duplicating it here would be two
    authorities on one number.

    The population doubled on 2026-09-10 and the second half is the north entry: FS-BW-FLOOR
    stands on cast piers, and the check reaches them the same way it reaches the balcony's
    corner pillars. It is the same delegation, so the item prefix is what is asserted rather
    than the tag — a finding that stopped naming a `deck_post/` item would mean this check
    had started grading the moment itself.
    """
    section = [f for f in catlin_findings
               if f.engineering_item.startswith("deck_post/")]
    for finding in section:
        assert "fixed at its base" in finding.message
        assert "no knee brace and no shear wall" in finding.message
    assert len(section) == len(catlin_findings)
    # FS-BW-FLOOR left on 2026-09-21: tied to the garage stem, its piers lean and the tie is
    # graded instead (`structural.deck_tie`, notes/north_entry_piers.md §10).
    decks = {t for f in catlin_findings for t in f.element_tags if t.startswith("FS-")}
    assert decks == {"FS-SG-BALCONY"}

    # The active KDAT canopy posts are pinned; their piers are short poles graded
    # prescriptively by IBC 1807.3.2.1 (decision 16) and name no item.
    ground = catlin_base_findings
    assert {f.element_tags[0] for f in ground} == {"PT-BW-PE", "PT-BW-PNE"}
    for finding in ground:
        assert finding.engineering_item is None
        assert "§1806.3.4" in finding.message
        assert "1807.3.2.1" in (finding.code_ref or "")


@pytest.mark.starter
@pytest.mark.parametrize("height_in, rated, carries, result, words", [
    (18, None, "EQ-M-HP-OD", "unknown", "rated_load_lb"),
    (72, None, "EQ-M-HP-OD", "unknown", "rated_load_lb"),
    (6, 500.0, "EQ-M-HP-OD", "unknown", "reaching"),
    (18, 100.0, "EQ-M-HP-OD", "unknown", "not 100 lb"),
    (18, 500.0, "EQ-M-HP-OD", "not_applicable", "rated 500 lb for its 171 lb"),
])
def test_a_stand_is_excused_only_where_the_plan_shows_it_carries_the_unit(
        starter_model, height_in, rated, carries, result, words):
    """The figures are made up: the starter states neither a rating nor a weight."""
    from typehaus.model import Product

    plan, library = starter_model.plan, starter_model.plan.library
    stand = Product(tag="PRD-TEST-STAND", brand="Test", rated_load_lb=rated)
    library = library.model_copy(update={
        "products": (*library.products, stand),
        "equipment_types": tuple(
            t.model_copy(update={"weight_lb": 171.0})
            if t.tag == "EQ-T-GOODMAN-GLZS5BA2410A" else t for t in library.equipment_types)})
    elements = {key: tuple(e.model_copy(update={"product_ref": stand.tag, "carries": carries})
                           if e.tag.startswith("PT-M-HP-L") else e for e in els)
                for key, els in plan.elements.items()}
    model = copy.copy(starter_model)
    model.plan = plan.model_copy(update={"library": library, "elements": elements})
    base = next(s for s in model.solids if s.tag == "PT-M-HP-L1").z0_m
    model.solids = [replace(s, z1_m=base + height_in * 0.0254)
                    if s.tag.startswith("PT-M-HP-L") else s for s in model.solids]
    findings = run_from_model(model, [], only="structural.lateral_racking").findings
    assert [f.result.value for f in findings] == [result]
    assert words in findings[0].message


@pytest.mark.starter
def test_a_stand_leg_that_carries_nothing_real_is_an_error(starter_model):
    plan = starter_model.plan
    model = copy.copy(starter_model)
    model.plan = plan.model_copy(update={"elements": {
        key: tuple(e.model_copy(update={"carries": "EQ-NONE"}) if e.tag == "PT-M-HP-L1" else e
                   for e in els) for key, els in plan.elements.items()}})
    [bad] = run_from_model(model, [], only="integrity.unknown_product_ref").findings
    assert bad.result.value == "fail" and "EQ-NONE" in bad.message
