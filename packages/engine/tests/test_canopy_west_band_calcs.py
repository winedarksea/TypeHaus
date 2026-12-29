"""The canopy's west band, heads, bases and open front, against ``notes/canopy_west_band.md``.

The note is hand-worked with plain arithmetic and no engine import; this module reproduces its
rows on the landed house (``kdat``), the band being ``SB-BW-BAND``'s corner-to-corner 6x6
knee braces, and pins the two
refusals: a band nothing bridges makes the record INCOMPLETE by name, and the drift limit's N/A
is earned only from SDC A.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.engineering.item import Status

_ITEM = "lateral_system/RF-BW-CANOPY"

#: §3, §4 and §6: ``row name -> (demand, capacity)``. §3 re-worked 2026-10-26 for one
#: corner-to-corner 6x6 per bay; §6 re-worked 2026-10-28 for the flush headers; every wind row
#: re-worked 2026-10-31 (16.661 psf, headers 23.4375' apart: the note's 10-31 amendment); and
#: 2026-11-18 (§10: 16.6622 psf, headers 23.46875' apart, V 1,034.57 lb; the panel's 7/16" row); and
#: 2026-12-25 (§11: 15.183 psf, V 958.34 lb).
_ROWS = {
    "W-BW-SCREEN unit shear": (176.247, 490.0),
    "W-BW-SCREEN aspect ratio": (0.751, 3.5),
    "SB-BW-BAND slat end, KBS1Z": (688.153, 1042.269),
    "SB-BW-BAND slat buckling": (688.153, 24904.1),
    "SB-BW-BAND clipped end bearing on a post": (22.060, 251.25),
    "SB-BW-BAND clipped end bearing on a plate": (23.438, 251.25),
    "SB-BW-BAND centre post bending": (31.441, 1360.0),
    "SB-BW-BAND centre post end ties": (441.510, 1390.0),
    "SB-BW-BAND top plate screws into BM-BW-RW": (172.038, 464.869),
    "SB-BW-BAND sill screws into W-BW-SCREEN's top plate": (119.793, 453.600),
    "W-BW-SCREEN top plate end bearing on a chord": (91.271, 251.25),
    "BM-BW-RW eave collector clips": (159.723, 450.0),
    # G5 (2026-11-23): the screen's shear leaves at its top plate through CN-BW-SCREEN-STRAP;
    # the chord hold-down and base shear rows carry no N-S (north_entry_piers.md §10p).
    # The deck row reads the SDPWS table allowable, 347.3 plf (canopy_garage_diaphragm.md §12a).
    "diaphragm unit shear at W-BW-SCREEN": (159.723, 347.3),
    "LSTA24 end straps, chord force + across share": (242.026, 823.3333333333334),
    "BM-BW-RW chord into CN-BW-JOINT-1's block": (200.875, 450.0),
    "BM-BW-RE chord into CN-BW-JOINT-7's block": (82.302, 450.0),
    "W-G-W joint couple, E-W case": (4.310, 182.5),
    "W-G-E joint couple, E-W case": (3.831, 182.5),
}


@pytest.fixture(scope="module")
def record(catlin_ctx):
    return catlin_ctx.engineering[_ITEM]


def test_the_band_rows_reproduce_the_note(record) -> None:
    assert record.status is Status.OK, record.summary
    assert not record.missing
    states = {s.name: s for s in record.limit_states}
    for name, (demand, capacity) in _ROWS.items():
        assert name in states, f"{name} is not on the record"
        assert states[name].demand == pytest.approx(demand, rel=2e-3, abs=0.01), name
        assert states[name].capacity == pytest.approx(capacity, rel=1e-3), name
    assert "NOMINAL ONLY" not in states["BM-BW-RW eave collector clips"].citation


def test_the_band_inputs_reproduce_section_1_and_4b(record) -> None:
    values = {q.name: q.value for q in record.inputs}
    assert values["band_height_W-BW-SCREEN"] == pytest.approx(2.34375, abs=1e-4)
    assert "overturning_height_W-BW-SCREEN" not in values
    assert values["joint_couple_lb_ft"] == pytest.approx(1931.5, abs=1.0)
    assert values["chord_force_open_front_lb"] == pytest.approx(82.302, abs=0.1)


def test_the_slat_band_reproduces_section_3a_and_3b(record) -> None:
    """§3a-b: 24.375" x 25.125" bays, one brace across mid-band, 688.15 lb a brace (§11)."""
    values = {q.name: q.value for q in record.inputs}
    assert values["slat_bay_width_SB-BW-BAND"] == pytest.approx(24.375, abs=1e-3)
    assert values["slat_bay_height_SB-BW-BAND"] == pytest.approx(25.125, abs=1e-3)
    assert values["slats_crossing_mid_SB-BW-BAND"] == 1
    assert values["slat_force_SB-BW-BAND"] == pytest.approx(688.153, abs=0.01)
    assert not any("band strap tension" in s.name for s in record.limit_states)


def test_the_old_anchor_rows_are_gone_with_the_bolt(record) -> None:
    """§4b: no ACI Ch. 17 row; since G5 the chord bases carry no N-S (§10p) at all."""
    assert not any("anchor tension" in s.name for s in record.limit_states)
    assert any("CN-BW-SCREEN-STRAP" in note for note in record.notes)


def test_the_drift_limit_is_not_applicable_on_evidence(record) -> None:
    assert any("DRIFT LIMIT — NOT APPLICABLE, earned" in note for note in record.notes)


def test_a_missing_seismic_category_does_not_earn_the_na(catlin_ctx) -> None:
    from typehaus.engineering.lateral_system import compute

    ctx = replace(catlin_ctx.engineering.context, seismic_design_category=None)
    found = next(r for r in compute(ctx) if r.item_id == _ITEM)
    assert found.status is Status.INCOMPLETE
    assert any("seismic design category" in text for text in found.missing)


class _WithoutStraps:
    """The plan with every band brace (slat or strap) removed — the ``_Swapped`` idiom."""

    def __init__(self, plan):
        self._plan = plan

    def all_elements(self):
        from typehaus.model.braces import SlatBrace, StrapBrace

        return [e for e in self._plan.all_elements()
                if not isinstance(e, (SlatBrace, StrapBrace))]

    def __getattr__(self, name):
        return getattr(self._plan, name)


def test_an_unbridged_band_is_incomplete_by_name(catlin_ctx) -> None:
    """§2: a panel under the roof in PLAN that stops short of its collector is not reached."""
    from typehaus.engineering.lateral_system import compute

    ctx = replace(catlin_ctx.engineering.context, plan=_WithoutStraps(catlin_ctx.plan))
    found = next(r for r in compute(ctx) if r.item_id == _ITEM)
    assert found.status is Status.INCOMPLETE
    assert any("band between W-BW-SCREEN's top" in text for text in found.missing)


class _Respecied(_WithoutStraps):
    """The plan with ``swaps`` (tag -> assembly tag) on the named posts and braces."""

    def __init__(self, plan, swaps):
        super().__init__(plan)
        self._new = {tag: plan.by_tag(tag).model_copy(update={"assembly": assembly})
                     for tag, assembly in swaps.items()}

    def all_elements(self):
        return [self._new.get(e.tag, e) for e in self._plan.all_elements()]

    def by_tag(self, tag):
        return self._new.get(tag) or self._plan.by_tag(tag)


@pytest.mark.parametrize("tag", ["SB-BW-BAND", "PT-BW-CW"])
def test_a_band_or_chord_of_another_species_is_not_graded_as_southern_pine(
        catlin_ctx, tag) -> None:
    """§3: 375 x 0.67 psi and the KBS1Z's wet DF/SP column are Southern Pine's."""
    from typehaus.engineering.lateral_system import compute

    ctx = replace(catlin_ctx.engineering.context,
                  plan=_Respecied(catlin_ctx.plan, {tag: "PIER_CONCRETE_12"}))
    found = next(r for r in compute(ctx) if r.item_id == _ITEM)
    assert found.status is Status.INCOMPLETE
    gaps = [text for text in found.missing if "species and grade" in text]
    assert len(gaps) == 1 and tag in gaps[0]
    assert not any(s.name.startswith("SB-BW-BAND") for s in found.limit_states)


def test_the_chords_wood_is_what_its_material_states_whatever_its_tag() -> None:
    from types import SimpleNamespace

    from typehaus.engineering.nds import fc_perp_of
    from typehaus.library import ALL_MATERIALS

    def read(tag, grade):
        assembly = SimpleNamespace(layers=(SimpleNamespace(material_ref=tag),),
                                   structure_index=lambda: 0)
        library = SimpleNamespace(resolve_assembly=lambda _: assembly,
                                  material=lambda _: SimpleNamespace(stress_grade=grade))
        missing: list[str] = []
        ctx = SimpleNamespace(plan=SimpleNamespace(library=library))
        return fc_perp_of(ctx, "PT-1", "POST", missing), missing

    kdat = next(m for m in ALL_MATERIALS if m.tag == "kdat")
    assert read("my-treated-pine", kdat.stress_grade) == ((375.0, 0.67), [])
    row, (gap,) = read("kdat", "Hem-Fir No. 2")
    assert row is None and "PT-1" in gap and "it is Hem-Fir No. 2" in gap
    row, (gap,) = read("my-post", None)
    assert row is None and "my-post, which states no stress_grade" in gap


def test_the_corner_band_is_graded_on_the_interpolated_open_knee(record) -> None:
    """§3b/§5d: the WET DF/SP column (C-C-2026 p. 324), 1,042.3 lb at 45.868°, 0.660 (§11);
    nothing about the corner left INCOMPLETE."""
    state = next(s for s in record.limit_states if s.name == "SB-BW-BAND slat end, KBS1Z")
    assert state.demand / state.capacity == pytest.approx(0.660, abs=5e-4)
    assert "45.868° interpolated" in state.citation and "MC > 19%" in state.citation


#: §5c and §11, ``post -> {row: ratio}``; a chord's along rows and its column carry the band push.
#: ACE6Z end caps at all four heads since 2026-10-28.
_POSTS = {
    "PT-BW-CW": {"ACE6Z head, uplift + lateral along the beam": 0.707,
                 "A35Z head, across the beam": 0.2125,
                 "A35Z panel top plate into the post": 0.2265,
                 "CBSTQ66Z-SDS2 base, uplift + lateral across the beam": 0.349,
                 "CBSTQ66Z-SDS2 base, uplift + lateral along the beam": 0.357,
                 "NDS combined axial and bending": 0.515},
    "PT-BW-CNW": {"ACE6Z head, uplift + lateral along the beam": 0.707,
                  "A35Z head, across the beam": 0.2125,
                  "NDS combined axial and bending": 0.515},
    "PT-BW-RE": {"ACE6Z head, uplift + lateral along the beam": 0.293,
                 "CBSTQ66Z-SDS2 base, uplift + lateral across the beam": 0.258,
                 "NDS combined axial and bending": 0.228},
    "PT-BW-RNE": {"ACE6Z head, uplift + lateral along the beam": 0.293,
                  "CBSTQ66Z-SDS2 base, uplift + lateral along the beam": 0.204},
}


@pytest.mark.parametrize("post", sorted(_POSTS))
def test_every_post_has_a_rated_head_and_base(catlin_ctx, post) -> None:
    found = catlin_ctx.engineering[f"wood_roof_post/{post}"]
    assert found.status is Status.OK, found.summary
    ratios = {s.name: s.demand / s.capacity for s in found.limit_states}
    for name, ratio in _POSTS[post].items():
        assert ratios[name] == pytest.approx(ratio, abs=0.002), (post, name)


def test_the_chord_heads_carry_the_band_couple(catlin_ctx) -> None:
    """§5b: 428.9 + max(206.4 header depth, 49.3 brace couple) = 635.3 lb at a chord's head,
    and the compression bay's 519.175 lb push across the band at the sill top; x 0.99628 for
    the 2026-10-31 pressure: 426.44 + 205.60 = 632.04, and 517.245; x 1.0166 for the east posts'
    7 1/2" jackets (11-23): 635.51 and 525.86. §11: 367.31 + 190.47 = 557.78, and 479.17."""
    found = catlin_ctx.engineering["wood_roof_post/PT-BW-CW"]
    values = {q.name: q.value for q in found.inputs}
    assert values["head_uplift_lb"] == pytest.approx(557.78, abs=0.2)
    assert values["plate_load_lb"] == pytest.approx(110.20, abs=0.05)
    assert values["band_push_lb"] == pytest.approx(479.170, abs=0.05)
    assert values["band_push_height_ft"] == pytest.approx(4 + 1.5 / 12, abs=1e-5)


def test_the_glulam_header_reproduces_section_7(catlin_ctx) -> None:
    found = catlin_ctx.engineering["roof_beam/BM-BW-RW"]
    assert found.status is Status.OK
    inputs = {q.name: q.value for q in found.inputs}
    assert inputs["tributary_area"] == pytest.approx(80.0)
    # §7, 2026-10-28: 80 sf over the 5.375' bearing run, 2" / 2 3/4" past the posts.
    assert inputs["uniform_load"] == pytest.approx(1245.77, abs=0.1)
    assert inputs["overhang_a"] == pytest.approx(2 / 12)
    assert inputs["overhang_b"] == pytest.approx(2.75 / 12)
    states = {s.name: s for s in found.limit_states}
    # §7c: each truss placed puts 3,476 lb on the south post, over the uniform 3,393.
    assert states["bearing on the post"].demand == pytest.approx(3_476 / 30.25, abs=0.1)
    assert states["bearing on the post"].capacity == pytest.approx(344.5, abs=0.1)
    assert states["bending"].demand / states["bending"].capacity == pytest.approx(0.162,
                                                                                abs=0.002)
    # §7c, 2026-11-23 (C-4): per truss, the drift triangle placed. Truss-001 (T2) governs:
    # (78.25 + 10) psf x 2.0' x 13.333' = 2,353 lb over 1.5" x 5.5" = 285.2 psi against
    # 650 x 0.53 x C_b 1.25 = 430.6 (it is over 3" from the beam end).
    assert inputs["truss_bearing_length"] == pytest.approx(5.5)
    assert inputs["truss_reaction_max"] == pytest.approx(2353.2, abs=1.0)
    assert states["truss bearing on the beam"].demand == pytest.approx(285.2, abs=0.2)
    assert states["truss bearing on the beam"].capacity == pytest.approx(430.6, abs=0.2)


def test_a_chord_stopped_at_the_header_centreline_is_over() -> None:
    """§7c, the pre-move geometry: 2 3/4" of chord on the header doubles the pressure."""
    from typehaus.engineering.truss_on_beam import TrussSeat, truss_bearing_state

    seat = TrussSeat("truss-001", 39.333, 2.0, 78.25, 2353.2, 10.0)
    before, _ = truss_bearing_state([seat], 1.5, 2.75, 650.0, 0.53)
    after, _ = truss_bearing_state([seat], 1.5, 5.5, 650.0, 0.53)
    assert before.ratio == pytest.approx(1.325, abs=0.002)
    assert after.ratio == pytest.approx(0.662, abs=0.002)
    # The end truss is flush with the beam end, so C_b does not apply: 1,464 lb, 0.515.
    end = TrussSeat("truss-000", 37.333, 1.1146, 88.51, 1464.0, 0.0)
    assert truss_bearing_state([end], 1.5, 5.5, 650.0, 0.53)[0].ratio == pytest.approx(
        0.515, abs=0.002)


def test_the_cbsq_piers_are_14_inches_for_the_side_cover(catlin_plan) -> None:
    """§5e: a 12" round leaves the straps 2 3/4" of cover against ESR-3050's 3"."""
    for tag in ("PT-BW-W", "PT-BW-GW", "PT-BW-PE", "PT-BW-PNE"):
        assert catlin_plan.by_tag(tag).size == "14 round", tag


def test_a_bearing_inset_does_not_move_the_post(monkeypatch) -> None:
    """Posts at 2 and 10 ft, the loaded run starting 1 ft in, one load P at 6 ft: each post
    takes P / 2. Read at the inset overhang, the first post took 0.375 P."""
    from types import SimpleNamespace as NS

    from typehaus.engineering import roof_beam_basis, roof_beam_glulam
    from typehaus.quantities import ft

    def at(y):
        return NS(position=NS(xy_m=(0.0, y * 0.3048)), size="6x6")

    plan = {"S": at(0.0), "N": at(12.0), "P1": at(2.0), "P2": at(10.0)}
    seen = []
    placed = roof_beam_glulam._placed_post_reactions
    monkeypatch.setattr(roof_beam_basis, "_design_load_psf", lambda _c: (50.0, 10.0))
    monkeypatch.setattr(roof_beam_glulam, "beam_bearing", lambda *_a: (1.5, 5.5))
    monkeypatch.setattr(roof_beam_glulam, "truss_seats",
                        lambda *_a: [NS(station_ft=6.0, reaction_lb=1_000.0)])
    monkeypatch.setattr(roof_beam_glulam, "half_span_ft", lambda *_a: 10.0)
    monkeypatch.setattr(roof_beam_glulam, "truss_bearing_state", lambda *_a: (
        roof_beam_glulam.LimitState("truss bearing", 0.0, 1.0, "psi", ""), ()))
    monkeypatch.setattr(roof_beam_glulam, "_placed_post_reactions",
                        lambda *a: seen.append(placed(*a)) or seen[-1])
    beam = NS(tag="BM", size="5.5x11.875", start_node="S", end_node="N",
              bearing_refs=("P1", "P2"), roof_bearing_insets=(ft(1), ft(0)))
    record = roof_beam_glulam.glulam(NS(plan=NS(by_tag=plan.get)), NS(tag="RF"), beam, 80.0, 12.0)
    assert seen == [pytest.approx((500.0, 500.0))]
    assert {q.name: q.value for q in record.inputs}["overhang_a"] == pytest.approx(1.0)
